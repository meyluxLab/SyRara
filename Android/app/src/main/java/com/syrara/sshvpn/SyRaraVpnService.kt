package com.syrara.sshvpn

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.VpnService
import android.os.Build
import android.os.ParcelFileDescriptor
import hev.htproxy.TProxyService
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.io.File

class SyRaraVpnService : VpnService() {

    companion object {
        const val ACTION_START = "com.syrara.sshvpn.START"
        const val ACTION_STOP = "com.syrara.sshvpn.STOP"
        const val ACTION_PING = "com.syrara.sshvpn.PING"
        private const val CHANNEL_ID = "syrara_vpn_channel"
        private const val NOTIF_ID = 1001
    }

    private val serviceScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private var monitorJob: Job? = null
    private var sshServer: SshSocksServer? = null
    private var tunInterface: ParcelFileDescriptor? = null
    private var manualStop = false

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> {
                manualStop = true
                stopTunnel()
                return START_NOT_STICKY
            }
            ACTION_PING -> {
                serviceScope.launch {
                    try {
                        VpnState.setPing("...")
                        val ms = sshServer?.measurePingMs() ?: -1
                        if (ms >= 0) VpnState.setPing("$ms ms") else VpnState.setPing("Timeout")
                    } catch (_: Exception) {
                        VpnState.setPing("Timeout")
                    }
                }
                return START_STICKY
            }
            ACTION_START -> {
                manualStop = false
                VpnState.loadFromPrefs(this)
                startForegroundWithNotification("Connecting to SSH...")
                startTunnel()
            }
        }
        return START_STICKY
    }

    private fun startTunnel() {
        monitorJob?.cancel()
        serviceScope.launch {
            try {
                VpnState.resetTraffic()
                VpnState.setStatus(TunnelStatus.CONNECTING)
                val profile = VpnState.getActiveProfile()
                VpnState.addLog("Connecting to ${profile.host}:${profile.port}...")

                val srv = SshSocksServer()
                srv.start(profile)
                sshServer = srv

                VpnState.addLog("SSH connected. Verifying tunnel...")
                val ping = srv.measurePingMs()
                VpnState.setPing("$ping ms")
                VpnState.addLog("Tunnel verified! Latency: $ping ms")

                // ساخت کارت شبکه مجازی TUN در اندروید
                val builder = Builder()
                    .setSession("SyRara")
                    .setMtu(1500)
                    .addAddress("198.18.0.1", 32)
                    .addAddress("fc00::1", 128)
                    .addRoute("0.0.0.0", 0)
                    .addRoute("::", 0)
                    .addDnsServer("198.18.0.2")
                    .addDisallowedApplication(packageName) // حیاتی: جلوگیری از لوپ ترافیک

                // دور زدن برنامه‌های دلخواه کاربر (مثل بانک‌ها)
                val bypassPkgs = VpnState.bypassAppsList
                    .split(",", "\n", " ")
                    .map { it.trim() }
                    .filter { it.isNotEmpty() }
                for (pkg in bypassPkgs) {
                    try {
                        builder.addDisallowedApplication(pkg)
                    } catch (_: Exception) {
                    }
                }

                val tun = builder.establish() ?: throw RuntimeException("Could not establish TUN interface")
                tunInterface = tun

                // نوشتن فایل پیکربندی hev-socks5-tunnel با mapdns
                val ymlFile = File(filesDir, "tunnel.yml")
                ymlFile.writeText(
                    """
                    tunnel:
                      name: tun0
                      mtu: 1500
                      multi-queue: false
                      ipv4: 198.18.0.1
                      ipv6: 'fc00::1'

                    socks5:
                      port: ${srv.localPort}
                      address: 127.0.0.1
                      udp: 'tcp'

                    mapdns:
                      address: 198.18.0.2
                      port: 53
                      network: 100.64.0.0
                      netmask: 255.192.0.0
                      cache-size: 10000

                    misc:
                      task-stack-size: 86016
                      tcp-buffer-size: 65536
                      connect-timeout: 10000
                      read-write-timeout: 60000
                      log-level: warn
                    """.trimIndent()
                )

                val started = TProxyService.TProxyStartService(ymlFile.absolutePath, tun.fd)
                if (!started) {
                    throw RuntimeException("Failed to start TProxyService")
                }

                VpnState.setStatus(TunnelStatus.CONNECTED)
                updateNotification("Connected • ${profile.host}")
                VpnState.addLog("SyRara VPN is active!")

                // دریافت IP عمومی
                launch {
                    val ip = srv.fetchPublicIp()
                    VpnState.setPublicIp(ip)
                }

                // حلقه مانیتورینگ زنده ترافیک و سلامت SSH
                startTrafficAndWatchdogLoop(srv)

            } catch (e: Exception) {
                VpnState.addLog("ERROR: ${e.message ?: "Connection failed"}")
                cleanupCoreOnly()
                VpnState.setStatus(TunnelStatus.ERROR, "CONNECTION FAILED")
                stopSelfClean()
            }
        }
    }

    private fun startTrafficAndWatchdogLoop(srv: SshSocksServer) {
        monitorJob?.cancel()
        monitorJob = serviceScope.launch {
            var prevDl = 0L
            var prevUl = 0L
            while (isActive && !manualStop) {
                delay(1000)
                if (!srv.isSshAlive()) {
                    VpnState.addLog("WARN: SSH tunnel dropped!")
                    cleanupCoreOnly()
                    if (VpnState.autoReconnect && !manualStop) {
                        VpnState.setStatus(TunnelStatus.CONNECTING, "RECONNECTING...")
                        updateNotification("Reconnecting...")
                        delay(2500)
                        if (!manualStop) startTunnel()
                    } else {
                        VpnState.setStatus(TunnelStatus.DISCONNECTED)
                        stopSelfClean()
                    }
                    break
                }

                val curDl = srv.downloadBytes.get()
                val curUl = srv.uploadBytes.get()
                val dlSpeed = (curDl - prevDl).coerceAtLeast(0L)
                val ulSpeed = (curUl - prevUl).coerceAtLeast(0L)
                prevDl = curDl
                prevUl = curUl

                VpnState.updateTraffic(dlSpeed, ulSpeed, curDl, curUl)
            }
        }
    }

    private fun cleanupCoreOnly() {
        try {
            if (TProxyService.TProxyIsRunning()) {
                TProxyService.TProxyStopService()
            }
        } catch (_: Exception) {
        }
        try { tunInterface?.close() } catch (_: Exception) {}
        tunInterface = null
        try { sshServer?.stop() } catch (_: Exception) {}
        sshServer = null
    }

    private fun stopTunnel() {
        monitorJob?.cancel()
        cleanupCoreOnly()
        VpnState.setStatus(TunnelStatus.DISCONNECTED)
        VpnState.addLog("Disconnected.")
        stopSelfClean()
    }

    private fun stopSelfClean() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            stopForeground(STOP_FOREGROUND_REMOVE)
        } else {
            @Suppress("DEPRECATION")
            stopForeground(true)
        }
        stopSelf()
    }

    override fun onRevoke() {
        manualStop = true
        stopTunnel()
        super.onRevoke()
    }

    override fun onDestroy() {
        manualStop = true
        cleanupCoreOnly()
        serviceScope.cancel()
        super.onDestroy()
    }

    private fun createNotification(text: String): Notification {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID, "SyRara VPN", NotificationManager.IMPORTANCE_LOW
            )
            getSystemService(NotificationManager::class.java)?.createNotificationChannel(channel)
        }

        val openIntent = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val stopIntent = PendingIntent.getService(
            this, 1, Intent(this, SyRaraVpnService::class.java).apply { action = ACTION_STOP },
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }

        return builder
            .setContentTitle("SyRara SSH")
            .setContentText(text)
            .setSmallIcon(android.R.drawable.ic_lock_lock)
            .setContentIntent(openIntent)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Disconnect", stopIntent)
            .setOngoing(true)
            .build()
    }

    private fun startForegroundWithNotification(text: String) {
        val notif = createNotification(text)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        } else {
            startForeground(NOTIF_ID, notif)
        }
    }

    private fun updateNotification(text: String) {
        getSystemService(NotificationManager::class.java)?.notify(NOTIF_ID, createNotification(text))
    }
}