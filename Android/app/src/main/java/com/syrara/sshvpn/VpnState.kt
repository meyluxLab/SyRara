package com.syrara.sshvpn

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

enum class TunnelStatus {
    DISCONNECTED, CONNECTING, CONNECTED, ERROR
}

data class SshProfile(
    val name: String = "Default Server",
    val host: String = "",
    val port: Int = 22,
    val username: String = "root",
    val usePrivateKey: Boolean = false,
    val password: String = "",
    val privateKey: String = "",
    val keyPassphrase: String = ""
)

object VpnState {
    private const val PREF_NAME = "syrara_prefs"
    private const val KEY_DATA = "app_data"

    private val _status = MutableStateFlow(TunnelStatus.DISCONNECTED)
    val status = _status.asStateFlow()

    private val _statusMessage = MutableStateFlow("DISCONNECTED")
    val statusMessage = _statusMessage.asStateFlow()

    private val _downloadSpeed = MutableStateFlow(0L)
    val downloadSpeed = _downloadSpeed.asStateFlow()

    private val _uploadSpeed = MutableStateFlow(0L)
    val uploadSpeed = _uploadSpeed.asStateFlow()

    private val _totalDownload = MutableStateFlow(0L)
    val totalDownload = _totalDownload.asStateFlow()

    private val _totalUpload = MutableStateFlow(0L)
    val totalUpload = _totalUpload.asStateFlow()

    private val _downHistory = MutableStateFlow(List(40) { 0L })
    val downHistory = _downHistory.asStateFlow()

    private val _upHistory = MutableStateFlow(List(40) { 0L })
    val upHistory = _upHistory.asStateFlow()

    private val _publicIp = MutableStateFlow("--.--.--.--")
    val publicIp = _publicIp.asStateFlow()

    private val _pingMs = MutableStateFlow("-- ms")
    val pingMs = _pingMs.asStateFlow()

    private val _logs = MutableStateFlow<List<String>>(emptyList())
    val logs = _logs.asStateFlow()

    var autoReconnect: Boolean = true
    var bypassAppsList: String = ""
    var profiles: MutableList<SshProfile> = mutableListOf(SshProfile())
    var activeProfileName: String = "Default Server"

    fun setStatus(newStatus: TunnelStatus, msg: String? = null) {
        _status.value = newStatus
        _statusMessage.value = msg ?: when (newStatus) {
            TunnelStatus.DISCONNECTED -> "DISCONNECTED"
            TunnelStatus.CONNECTING -> "CONNECTING..."
            TunnelStatus.CONNECTED -> "CONNECTED"
            TunnelStatus.ERROR -> "CONNECTION FAILED"
        }
        if (newStatus == TunnelStatus.DISCONNECTED || newStatus == TunnelStatus.ERROR) {
            _downloadSpeed.value = 0L
            _uploadSpeed.value = 0L
            _publicIp.value = "--.--.--.--"
            _pingMs.value = "-- ms"
        }
    }

    fun updateTraffic(dlSpeed: Long, ulSpeed: Long, dlTotal: Long, ulTotal: Long) {
        _downloadSpeed.value = dlSpeed
        _uploadSpeed.value = ulSpeed
        _totalDownload.value = dlTotal
        _totalUpload.value = ulTotal
        _downHistory.value = (_downHistory.value.drop(1) + dlSpeed)
        _upHistory.value = (_upHistory.value.drop(1) + ulSpeed)
    }

    fun resetTraffic() {
        _downloadSpeed.value = 0L
        _uploadSpeed.value = 0L
        _totalDownload.value = 0L
        _totalUpload.value = 0L
        _downHistory.value = List(40) { 0L }
        _upHistory.value = List(40) { 0L }
    }

    fun setPublicIp(ip: String) {
        _publicIp.value = ip
    }

    fun setPing(ping: String) {
        _pingMs.value = ping
    }

    fun addLog(msg: String) {
        val time = SimpleDateFormat("HH:mm:ss", Locale.US).format(Date())
        val updated = (_logs.value + "[$time] $msg").takeLast(200)
        _logs.value = updated
    }

    fun clearLogs() {
        _logs.value = emptyList()
    }

    fun getActiveProfile(): SshProfile {
        return profiles.firstOrNull { it.name == activeProfileName } ?: profiles.first()
    }

    fun loadFromPrefs(context: Context) {
        try {
            val prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            val raw = prefs.getString(KEY_DATA, null) ?: return
            val root = JSONObject(raw)
            activeProfileName = root.optString("active", "Default Server")
            autoReconnect = root.optBoolean("autoReconnect", true)
            bypassAppsList = root.optString("bypassApps", "")

            val arr = root.optJSONArray("profiles")
            if (arr != null && arr.length() > 0) {
                val list = mutableListOf<SshProfile>()
                for (i in 0 until arr.length()) {
                    val o = arr.getJSONObject(i)
                    list.add(
                        SshProfile(
                            name = o.optString("name", "Server ${i + 1}"),
                            host = o.optString("host", ""),
                            port = o.optInt("port", 22),
                            username = o.optString("username", "root"),
                            usePrivateKey = o.optBoolean("useKey", false),
                            password = o.optString("password", ""),
                            privateKey = o.optString("privateKey", ""),
                            keyPassphrase = o.optString("keyPass", "")
                        )
                    )
                }
                profiles = list
            }
        } catch (_: Exception) {
        }
    }

    fun saveToPrefs(context: Context) {
        try {
            val root = JSONObject()
            root.put("active", activeProfileName)
            root.put("autoReconnect", autoReconnect)
            root.put("bypassApps", bypassAppsList)
            val arr = JSONArray()
            for (p in profiles) {
                val o = JSONObject()
                o.put("name", p.name)
                o.put("host", p.host)
                o.put("port", p.port)
                o.put("username", p.username)
                o.put("useKey", p.usePrivateKey)
                o.put("password", p.password)
                o.put("privateKey", p.privateKey)
                o.put("keyPass", p.keyPassphrase)
                arr.put(o)
            }
            root.put("profiles", arr)
            context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
                .edit()
                .putString(KEY_DATA, root.toString())
                .apply()
        } catch (_: Exception) {
        }
    }
}

fun formatBytesAndroid(bytes: Long): String {
    return when {
        bytes < 1024 -> "$bytes B"
        bytes < 1024 * 1024 -> String.format(Locale.US, "%.1f KB", bytes / 1024.0)
        bytes < 1024 * 1024 * 1024 -> String.format(Locale.US, "%.2f MB", bytes / (1024.0 * 1024.0))
        else -> String.format(Locale.US, "%.2f GB", bytes / (1024.0 * 1024.0 * 1024.0))
    }
}