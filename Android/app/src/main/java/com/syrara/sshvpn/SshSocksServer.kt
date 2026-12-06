package com.syrara.sshvpn

import com.jcraft.jsch.ChannelDirectTCPIP
import com.jcraft.jsch.JSch
import com.jcraft.jsch.Session
import org.json.JSONObject
import java.io.DataInputStream
import java.io.InputStream
import java.io.OutputStream
import java.net.HttpURLConnection
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Proxy
import java.net.ServerSocket
import java.net.Socket
import java.net.URL
import java.util.Properties
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicLong

class SshSocksServer {

    private var session: Session? = null
    private var serverSocket: ServerSocket? = null
    private var executor: ExecutorService? = null
    private val running = AtomicBoolean(false)

    val uploadBytes = AtomicLong(0L)
    val downloadBytes = AtomicLong(0L)
    var localPort: Int = 0
        private set

    fun isSshAlive(): Boolean {
        return running.get() && (session?.isConnected == true)
    }

    fun start(profile: SshProfile) {
        stop()
        uploadBytes.set(0L)
        downloadBytes.set(0L)

        val jsch = JSch()
        if (profile.usePrivateKey) {
            val keyBytes = profile.privateKey.trim().toByteArray(Charsets.UTF_8)
            val passBytes = if (profile.keyPassphrase.isNotEmpty()) {
                profile.keyPassphrase.toByteArray(Charsets.UTF_8)
            } else {
                null
            }
            jsch.addIdentity("syrara_key", keyBytes, null, passBytes)
        }

        val sshSession = jsch.getSession(profile.username, profile.host, profile.port)
        if (!profile.usePrivateKey) {
            sshSession.setPassword(profile.password)
        }

        val config = Properties()
        config["StrictHostKeyChecking"] = "no"
        config["PreferredAuthentications"] = "publickey,password,keyboard-interactive"
        sshSession.setConfig(config)
        sshSession.setServerAliveInterval(15000)
        sshSession.setServerAliveCountMax(3)
        sshSession.connect(12000)

        session = sshSession

        val srv = ServerSocket(0, 100, InetAddress.getByName("127.0.0.1"))
        localPort = srv.localPort
        serverSocket = srv
        running.set(true)

        val pool = Executors.newCachedThreadPool()
        executor = pool

        pool.execute {
            while (running.get() && !srv.isClosed) {
                try {
                    val client = srv.accept()
                    pool.execute { handleSocksClient(client, sshSession) }
                } catch (_: Exception) {
                    if (!running.get()) break
                }
            }
        }
    }

    private fun handleSocksClient(client: Socket, sshSession: Session) {
        var channel: ChannelDirectTCPIP? = null
        try {
            client.soTimeout = 15000
            client.tcpNoDelay = true
            val input = DataInputStream(client.getInputStream())
            val output = client.getOutputStream()

            // ۱. مرحله احراز هویت SOCKS5
            val ver = input.readUnsignedByte()
            if (ver != 0x05) {
                client.close()
                return
            }
            val nMethods = input.readUnsignedByte()
            val methods = ByteArray(nMethods)
            input.readFully(methods)
            output.write(byteArrayOf(0x05, 0x00))
            output.flush()

            // ۲. خواندن درخواست مقصد
            val reqVer = input.readUnsignedByte()
            val cmd = input.readUnsignedByte()
            input.readUnsignedByte() // reserved
            val atyp = input.readUnsignedByte()

            if (reqVer != 0x05 || cmd != 0x01) {
                output.write(byteArrayOf(0x05, 0x07, 0x00, 0x01, 0, 0, 0, 0, 0, 0))
                output.flush()
                client.close()
                return
            }

            val destHost: String = when (atyp) {
                0x01 -> {
                    val addr = ByteArray(4)
                    input.readFully(addr)
                    InetAddress.getByAddress(addr).hostAddress ?: ""
                }
                0x03 -> {
                    val len = input.readUnsignedByte()
                    val domain = ByteArray(len)
                    input.readFully(domain)
                    String(domain, Charsets.UTF_8)
                }
                0x04 -> {
                    val addr = ByteArray(16)
                    input.readFully(addr)
                    InetAddress.getByAddress(addr).hostAddress ?: ""
                }
                else -> {
                    output.write(byteArrayOf(0x05, 0x08, 0x00, 0x01, 0, 0, 0, 0, 0, 0))
                    output.flush()
                    client.close()
                    return
                }
            }

            val destPort = input.readUnsignedShort()
            client.soTimeout = 0

            // ۳. باز کردن کانال TCP مستقیم از داخل تانل SSH
            val ch = sshSession.openChannel("direct-tcpip") as ChannelDirectTCPIP
            channel = ch
            ch.setHost(destHost)
            ch.setPort(destPort)
            val chIn = ch.inputStream
            val chOut = ch.outputStream
            ch.connect(10000)

            // ۴. پاسخ موفقیت SOCKS5
            output.write(byteArrayOf(0x05, 0x00, 0x00, 0x01, 0, 0, 0, 0, 0, 0))
            output.flush()

            // ۵. انتقال دوطرفه داده‌ها و شمارش ترافیک
            val tUp = Thread {
                relayStream(input, chOut, uploadBytes)
                try { ch.disconnect() } catch (_: Exception) {}
                try { client.close() } catch (_: Exception) {}
            }
            tUp.start()

            relayStream(chIn, output, downloadBytes)
            try { ch.disconnect() } catch (_: Exception) {}
            try { client.close() } catch (_: Exception) {}
            tUp.join(500)
        } catch (_: Exception) {
            try { channel?.disconnect() } catch (_: Exception) {}
            try { client.close() } catch (_: Exception) {}
        }
    }

    private fun relayStream(src: InputStream, dst: OutputStream, counter: AtomicLong) {
        val buf = ByteArray(16384)
        try {
            while (running.get()) {
                val read = src.read(buf)
                if (read == -1) break
                dst.write(buf, 0, read)
                dst.flush()
                counter.addAndGet(read.toLong())
            }
        } catch (_: Exception) {
        }
    }

    fun measurePingMs(): Int {
        if (localPort == 0) return -1
        val proxy = Proxy(Proxy.Type.SOCKS, InetSocketAddress("127.0.0.1", localPort))
        val conn = URL("https://cp.cloudflare.com/generate_204").openConnection(proxy) as HttpURLConnection
        conn.connectTimeout = 8000
        conn.readTimeout = 8000
        val t0 = System.currentTimeMillis()
        val code = conn.responseCode
        val ms = (System.currentTimeMillis() - t0).toInt()
        conn.disconnect()
        if (code == 204 || code == 200) return ms
        throw RuntimeException("HTTP $code")
    }

    fun fetchPublicIp(): String {
        if (localPort == 0) return "--"
        val proxy = Proxy(Proxy.Type.SOCKS, InetSocketAddress("127.0.0.1", localPort))
        var ipv4 = ""
        try {
            // دریافت قطعی IPv4
            val conn = URL("https://api.ipify.org").openConnection(proxy) as HttpURLConnection
            conn.connectTimeout = 8000
            conn.readTimeout = 8000
            ipv4 = conn.inputStream.bufferedReader().use { it.readText().trim() }
            conn.disconnect()
        } catch (_: Exception) {
        }

        // دریافت نام کشور برای همان IPv4
        if (ipv4.isNotEmpty()) {
            try {
                val conn = URL("https://ipwho.is/$ipv4").openConnection(proxy) as HttpURLConnection
                conn.connectTimeout = 8000
                conn.readTimeout = 8000
                val text = conn.inputStream.bufferedReader().use { it.readText() }
                conn.disconnect()
                val json = JSONObject(text)
                if (json.optBoolean("success", false)) {
                    val country = json.optString("country", "")
                    if (country.isNotEmpty()) return "$ipv4 • $country"
                }
            } catch (_: Exception) {
            }
            try {
                val conn = URL("http://ip-api.com/json/$ipv4?fields=status,country").openConnection(proxy) as HttpURLConnection
                conn.connectTimeout = 8000
                conn.readTimeout = 8000
                val text = conn.inputStream.bufferedReader().use { it.readText() }
                conn.disconnect()
                val json = JSONObject(text)
                if (json.optString("status") == "success") {
                    val country = json.optString("country", "")
                    if (country.isNotEmpty()) return "$ipv4 • $country"
                }
            } catch (_: Exception) {
            }
            return ipv4
        }

        // روش پشتیبان اگر api.ipify در دسترس نبود
        return try {
            val conn = URL("https://ipwho.is/").openConnection(proxy) as HttpURLConnection
            conn.connectTimeout = 8000
            conn.readTimeout = 8000
            val text = conn.inputStream.bufferedReader().use { it.readText() }
            conn.disconnect()
            val json = JSONObject(text)
            if (json.optBoolean("success", false)) {
                "${json.optString("ip")} • ${json.optString("country")}"
            } else "Connected"
        } catch (_: Exception) {
            "Connected"
        }
    }
    fun stop() {
        running.set(false)
        try { serverSocket?.close() } catch (_: Exception) {}
        serverSocket = null
        try { session?.disconnect() } catch (_: Exception) {}
        session = null
        try { executor?.shutdownNow() } catch (_: Exception) {}
        executor = null
        localPort = 0
    }
}