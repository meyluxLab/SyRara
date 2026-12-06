package com.syrara.sshvpn

import android.Manifest
import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.VpnService
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat

data class SyRaraThemePalette(
    val name: String,
    val isLight: Boolean,
    val bg: Color,
    val card: Color,
    val cardAlt: Color,
    val border: Color,
    val text: Color,
    val muted: Color,
    val accent: Color,
    val accentBright: Color,
    val btnText: Color,
    val warning: Color,
    val danger: Color,
    val upload: Color,
    val download: Color,
    val grid: Color
)

val SyRaraThemes = listOf(
    SyRaraThemePalette(
        name = "Emerald",
        isLight = false,
        bg = Color(0xFF061214),
        card = Color(0xFF0B1D21),
        cardAlt = Color(0xFF112A30),
        border = Color(0xFF1B3B42),
        text = Color(0xFFECFDF5),
        muted = Color(0xFF7FA1A8),
        accent = Color(0xFF10B981),
        accentBright = Color(0xFF34D399),
        btnText = Color(0xFF041410),
        warning = Color(0xFFF59E0B),
        danger = Color(0xFFF43F5E),
        upload = Color(0xFF38BDF8),
        download = Color(0xFF10B981),
        grid = Color(0xFF122C32)
    ),
    SyRaraThemePalette(
        name = "Nord Frost",
        isLight = false,
        bg = Color(0xFF2E3440),
        card = Color(0xFF3B4252),
        cardAlt = Color(0xFF434C5E),
        border = Color(0xFF4C566A),
        text = Color(0xFFECEFF4),
        muted = Color(0xFFD8DEE9),
        accent = Color(0xFF88C0D0),
        accentBright = Color(0xFF8FBCBB),
        btnText = Color(0xFF2E3440),
        warning = Color(0xFFEBCB8B),
        danger = Color(0xFFBF616A),
        upload = Color(0xFFB48EAD),
        download = Color(0xFF88C0D0),
        grid = Color(0xFF434C5E)
    ),
    SyRaraThemePalette(
        name = "White & Gold",
        isLight = true,
        bg = Color(0xFFFAF7EE),
        card = Color(0xFFFFFFFF),
        cardAlt = Color(0xFFF6EED8),
        border = Color(0xFFE8D59C),
        text = Color(0xFF1C1917),
        muted = Color(0xFF78716C),
        accent = Color(0xFFE5A900),
        accentBright = Color(0xFFC88A00),
        btnText = Color(0xFF1A1405),
        warning = Color(0xFFD97706),
        danger = Color(0xFFE11D48),
        upload = Color(0xFF64748B),
        download = Color(0xFFE5A900),
        grid = Color(0xFFEDE2C4)
    ),
    SyRaraThemePalette(
        name = "Black & Gold",
        isLight = false,
        bg = Color(0xFF09090B),
        card = Color(0xFF131210),
        cardAlt = Color(0xFF201C12),
        border = Color(0xFF4D3C12),
        text = Color(0xFFFAF8F5),
        muted = Color(0xFFA1A1AA),
        accent = Color(0xFFF5BD1F),
        accentBright = Color(0xFFFFD24C),
        btnText = Color(0xFF09090B),
        warning = Color(0xFFF59E0B),
        danger = Color(0xFFF43F5E),
        upload = Color(0xFF94A3B8),
        download = Color(0xFFF5BD1F),
        grid = Color(0xFF262012)
    ),
    SyRaraThemePalette(
        name = "Dark",
        isLight = false,
        bg = Color(0xFF0B0F19),
        card = Color(0xFF131A2A),
        cardAlt = Color(0xFF1A2336),
        border = Color(0xFF243047),
        text = Color(0xFFF8FAFC),
        muted = Color(0xFF94A3B8),
        accent = Color(0xFF0891B2),
        accentBright = Color(0xFF22D3EE),
        btnText = Color(0xFFFFFFFF),
        warning = Color(0xFFF59E0B),
        danger = Color(0xFFE11D48),
        upload = Color(0xFFA855F7),
        download = Color(0xFF22D3EE),
        grid = Color(0xFF1B2436)
    ),
    SyRaraThemePalette(
        name = "Light",
        isLight = true,
        bg = Color(0xFFF1F5F9),
        card = Color(0xFFFFFFFF),
        cardAlt = Color(0xFFE2E8F0),
        border = Color(0xFFCBD5E1),
        text = Color(0xFF0F172A),
        muted = Color(0xFF64748B),
        accent = Color(0xFF0284C7),
        accentBright = Color(0xFF0284C7),
        btnText = Color(0xFFFFFFFF),
        warning = Color(0xFFD97706),
        danger = Color(0xFFE11D48),
        upload = Color(0xFF9333EA),
        download = Color(0xFF0284C7),
        grid = Color(0xFFCBD5E1)
    ),
    SyRaraThemePalette(
        name = "Rose & Pearl",
        isLight = true,
        bg = Color(0xFFFDF8F8),
        card = Color(0xFFFFFFFF),
        cardAlt = Color(0xFFF7ECEE),
        border = Color(0xFFEAD8DC),
        text = Color(0xFF2D1E22),
        muted = Color(0xFF8A7278),
        accent = Color(0xFFC87A82),
        accentBright = Color(0xFFB5656E),
        btnText = Color(0xFFFFFFFF),
        warning = Color(0xFFD97706),
        danger = Color(0xFFE11D48),
        upload = Color(0xFF9D5C63),
        download = Color(0xFFC87A82),
        grid = Color(0xFFF2E4E6)
    )
)

val LocalTheme = compositionLocalOf { SyRaraThemes.first() }

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        VpnState.loadFromPrefs(this)

        val savedThemeName = getSharedPreferences("syrara_prefs", MODE_PRIVATE)
            .getString("ui_theme", "Emerald")

        setContent {
            var currentPalette by remember {
                mutableStateOf(
                    SyRaraThemes.firstOrNull { it.name == savedThemeName } ?: SyRaraThemes.first()
                )
            }

            LaunchedEffect(currentPalette) {
                val style = if (currentPalette.isLight) {
                    SystemBarStyle.light(
                        android.graphics.Color.TRANSPARENT,
                        android.graphics.Color.TRANSPARENT
                    )
                } else {
                    SystemBarStyle.dark(android.graphics.Color.TRANSPARENT)
                }
                enableEdgeToEdge(statusBarStyle = style, navigationBarStyle = style)
            }

            CompositionLocalProvider(LocalTheme provides currentPalette) {
                val scheme = if (currentPalette.isLight) {
                    lightColorScheme(
                        primary = currentPalette.accent,
                        background = currentPalette.bg,
                        surface = currentPalette.card,
                        onBackground = currentPalette.text,
                        onSurface = currentPalette.text
                    )
                } else {
                    darkColorScheme(
                        primary = currentPalette.accent,
                        background = currentPalette.bg,
                        surface = currentPalette.card,
                        onBackground = currentPalette.text,
                        onSurface = currentPalette.text
                    )
                }

                MaterialTheme(colorScheme = scheme) {
                    SyRaraRootScreen(
                        onSelectTheme = { chosen ->
                            currentPalette = chosen
                            getSharedPreferences("syrara_prefs", MODE_PRIVATE)
                                .edit()
                                .putString("ui_theme", chosen.name)
                                .apply()
                        }
                    )
                }
            }
        }
    }
}

@Composable
fun SyRaraRootScreen(onSelectTheme: (SyRaraThemePalette) -> Unit) {
    val context = LocalContext.current
    val theme = LocalTheme.current
    var selectedTab by remember { mutableIntStateOf(0) }
    var themeMenuExpanded by remember { mutableStateOf(false) }

    val notifLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) {}

    LaunchedEffect(Unit) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED
            ) {
                notifLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
            }
        }
    }

    val vpnPrepareLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { res ->
        if (res.resultCode == Activity.RESULT_OK) {
            startVpnService(context)
        } else {
            Toast.makeText(context, "VPN permission denied", Toast.LENGTH_SHORT).show()
        }
    }

    fun onConnectClick() {
        val status = VpnState.status.value
        if (status == TunnelStatus.CONNECTED || status == TunnelStatus.CONNECTING) {
            val stopIntent = Intent(context, SyRaraVpnService::class.java).apply {
                action = SyRaraVpnService.ACTION_STOP
            }
            context.startService(stopIntent)
            return
        }

        val profile = VpnState.getActiveProfile()
        if (profile.host.isBlank()) {
            Toast.makeText(context, "Please configure your SSH server first", Toast.LENGTH_SHORT).show()
            selectedTab = 1
            return
        }

        val prepare = VpnService.prepare(context)
        if (prepare != null) {
            vpnPrepareLauncher.launch(prepare)
        } else {
            startVpnService(context)
        }
    }

    Scaffold(
        containerColor = theme.bg,
        topBar = {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .statusBarsPadding()
                    .padding(horizontal = 20.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Row(verticalAlignment = Alignment.Bottom) {
                    Text(
                        text = "SyRara",
                        fontSize = 23.sp,
                        fontWeight = FontWeight.Bold,
                        color = theme.text
                    )
                    Text(
                        text = " SSH",
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                        color = theme.accentBright,
                        modifier = Modifier.padding(bottom = 3.dp)
                    )
                }

                Row(
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box {
                        Surface(
                            shape = RoundedCornerShape(8.dp),
                            color = theme.card,
                            border = BorderStroke(1.dp, theme.border),
                            modifier = Modifier.clickable { themeMenuExpanded = true }
                        ) {
                            Text(
                                text = "${theme.name} ▾",
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                color = theme.accentBright,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 5.dp)
                            )
                        }
                        DropdownMenu(
                            expanded = themeMenuExpanded,
                            onDismissRequest = { themeMenuExpanded = false },
                            modifier = Modifier.background(theme.card)
                        ) {
                            SyRaraThemes.forEach { itemTheme ->
                                DropdownMenuItem(
                                    text = {
                                        Text(
                                            text = itemTheme.name,
                                            color = if (itemTheme.name == theme.name) theme.accentBright else theme.text,
                                            fontWeight = if (itemTheme.name == theme.name) FontWeight.Bold else FontWeight.Normal
                                        )
                                    },
                                    onClick = {
                                        onSelectTheme(itemTheme)
                                        themeMenuExpanded = false
                                    }
                                )
                            }
                        }
                    }

                    val status by VpnState.status.collectAsState()
                    Surface(
                        shape = RoundedCornerShape(8.dp),
                        color = theme.card,
                        border = BorderStroke(1.dp, theme.border)
                    ) {
                        Text(
                            text = if (status == TunnelStatus.CONNECTED) "ACTIVE" else "TUN",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Bold,
                            color = if (status == TunnelStatus.CONNECTED) theme.accentBright else theme.muted,
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 5.dp)
                        )
                    }
                }
            }
        },
        bottomBar = {
            NavigationBar(
                containerColor = theme.card,
                tonalElevation = 0.dp
            ) {
                NavigationBarItem(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    icon = { SyRaraNavIcon(0, if (selectedTab == 0) theme.btnText else theme.muted) },
                    label = { Text("Dashboard") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = theme.btnText,
                        selectedTextColor = theme.accentBright,
                        indicatorColor = theme.accent,
                        unselectedIconColor = theme.muted,
                        unselectedTextColor = theme.muted
                    )
                )
                NavigationBarItem(
                    selected = selectedTab == 1,
                    onClick = { selectedTab = 1 },
                    icon = { SyRaraNavIcon(1, if (selectedTab == 1) theme.btnText else theme.muted) },
                    label = { Text("Servers") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = theme.btnText,
                        selectedTextColor = theme.accentBright,
                        indicatorColor = theme.accent,
                        unselectedIconColor = theme.muted,
                        unselectedTextColor = theme.muted
                    )
                )
                NavigationBarItem(
                    selected = selectedTab == 2,
                    onClick = { selectedTab = 2 },
                    icon = { SyRaraNavIcon(2, if (selectedTab == 2) theme.btnText else theme.muted) },
                    label = { Text("Logs") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = theme.btnText,
                        selectedTextColor = theme.accentBright,
                        indicatorColor = theme.accent,
                        unselectedIconColor = theme.muted,
                        unselectedTextColor = theme.muted
                    )
                )
            }
        }
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(horizontal = 16.dp)
        ) {
            when (selectedTab) {
                0 -> DashboardScreen(onConnectClick = { onConnectClick() })
                1 -> ServersScreen(onSaved = { selectedTab = 0 })
                2 -> LogsScreen()
            }
        }
    }
}

private fun startVpnService(context: Context) {
    val intent = Intent(context, SyRaraVpnService::class.java).apply {
        action = SyRaraVpnService.ACTION_START
    }
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
        context.startForegroundService(intent)
    } else {
        context.startService(intent)
    }
}

@Composable
fun DashboardScreen(onConnectClick: () -> Unit) {
    val context = LocalContext.current
    val theme = LocalTheme.current
    val status by VpnState.status.collectAsState()
    val statusMsg by VpnState.statusMessage.collectAsState()
    val dlSpeed by VpnState.downloadSpeed.collectAsState()
    val ulSpeed by VpnState.uploadSpeed.collectAsState()
    val dlTotal by VpnState.totalDownload.collectAsState()
    val ulTotal by VpnState.totalUpload.collectAsState()
    val downHist by VpnState.downHistory.collectAsState()
    val upHist by VpnState.upHistory.collectAsState()
    val publicIp by VpnState.publicIp.collectAsState()
    val pingMs by VpnState.pingMs.collectAsState()

    val activeProfile = VpnState.getActiveProfile()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(bottom = 12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Surface(
            shape = RoundedCornerShape(18.dp),
            color = theme.card,
            border = BorderStroke(1.dp, theme.border),
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = if (activeProfile.host.isNotBlank())
                        "Server: ${activeProfile.name} (${activeProfile.host})"
                    else "Server: Not Configured",
                    fontSize = 12.sp,
                    color = theme.muted,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )

                Spacer(Modifier.height(4.dp))

                Text(
                    text = statusMsg,
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Bold,
                    color = when (status) {
                        TunnelStatus.CONNECTED -> theme.accentBright
                        TunnelStatus.CONNECTING -> theme.warning
                        TunnelStatus.ERROR -> theme.danger
                        TunnelStatus.DISCONNECTED -> theme.muted
                    }
                )

                Spacer(Modifier.height(14.dp))

                val btnColor = when (status) {
                    TunnelStatus.CONNECTED -> theme.danger
                    TunnelStatus.CONNECTING -> theme.warning
                    else -> theme.accent
                }
                val btnTextColor = if (status == TunnelStatus.DISCONNECTED || status == TunnelStatus.ERROR)
                    theme.btnText else Color.White

                Box(
                    contentAlignment = Alignment.Center,
                    modifier = Modifier
                        .size(124.dp)
                        .clip(CircleShape)
                        .background(btnColor.copy(alpha = 0.16f))
                        .clickable { onConnectClick() }
                ) {
                    Box(
                        contentAlignment = Alignment.Center,
                        modifier = Modifier
                            .size(100.dp)
                            .clip(CircleShape)
                            .background(btnColor)
                    ) {
                        Text(
                            text = when (status) {
                                TunnelStatus.CONNECTED -> "STOP"
                                TunnelStatus.CONNECTING -> "CANCEL"
                                else -> "CONNECT"
                            },
                            fontSize = 15.sp,
                            fontWeight = FontWeight.ExtraBold,
                            color = btnTextColor
                        )
                    }
                }

                Spacer(Modifier.height(14.dp))

                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = theme.bg,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "IPv4: $publicIp",
                            fontSize = 12.sp,
                            color = theme.text,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier
                                .weight(1f)
                                .padding(end = 8.dp)
                        )
                        Surface(
                            shape = RoundedCornerShape(6.dp),
                            color = theme.cardAlt,
                            modifier = Modifier.clickable {
                                if (status == TunnelStatus.CONNECTED) {
                                    context.startService(
                                        Intent(context, SyRaraVpnService::class.java).apply {
                                            action = SyRaraVpnService.ACTION_PING
                                        }
                                    )
                                }
                            }
                        ) {
                            Text(
                                text = "Ping: $pingMs",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = theme.accentBright,
                                modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp)
                            )
                        }
                    }
                }
            }
        }

        Surface(
            shape = RoundedCornerShape(18.dp),
            color = theme.card,
            border = BorderStroke(1.dp, theme.border),
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(
                        text = "LIVE TRAFFIC",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        color = theme.muted
                    )
                    Text(
                        text = "Total: ↓ ${formatBytesAndroid(dlTotal)} | ↑ ${formatBytesAndroid(ulTotal)}",
                        fontSize = 11.sp,
                        color = theme.muted
                    )
                }

                Spacer(Modifier.height(10.dp))

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = theme.bg,
                        modifier = Modifier.weight(1f)
                    ) {
                        Column(modifier = Modifier.padding(10.dp)) {
                            Text("↓ DOWNLOAD", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = theme.download)
                            Spacer(Modifier.height(2.dp))
                            Text("${formatBytesAndroid(dlSpeed)}/s", fontSize = 15.sp, fontWeight = FontWeight.Bold, color = theme.text)
                        }
                    }
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = theme.bg,
                        modifier = Modifier.weight(1f)
                    ) {
                        Column(modifier = Modifier.padding(10.dp)) {
                            Text("↑ UPLOAD", fontSize = 10.sp, fontWeight = FontWeight.Bold, color = theme.upload)
                            Spacer(Modifier.height(2.dp))
                            Text("${formatBytesAndroid(ulSpeed)}/s", fontSize = 15.sp, fontWeight = FontWeight.Bold, color = theme.text)
                        }
                    }
                }

                Spacer(Modifier.height(10.dp))

                Surface(
                    shape = RoundedCornerShape(12.dp),
                    color = theme.bg,
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(125.dp)
                ) {
                    TrafficGraphCanvas(
                        downHistory = downHist,
                        upHistory = upHist,
                        theme = theme,
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(8.dp)
                    )
                }
            }
        }
    }
}

@Composable
fun TrafficGraphCanvas(
    downHistory: List<Long>,
    upHistory: List<Long>,
    theme: SyRaraThemePalette,
    modifier: Modifier = Modifier
) {
    Canvas(modifier = modifier) {
        val w = size.width
        val h = size.height
        if (w < 10f || h < 10f) return@Canvas

        for (frac in listOf(0.25f, 0.5f, 0.75f)) {
            val y = h * frac
            drawLine(theme.grid, Offset(0f, y), Offset(w, y), strokeWidth = 2f)
        }

        val maxVal = maxOf(
            downHistory.maxOrNull() ?: 0L,
            upHistory.maxOrNull() ?: 0L,
            10240L
        ).toFloat()

        fun drawSeries(series: List<Long>, color: Color) {
            if (series.size < 2) return
            val path = Path()
            val stepX = w / (series.size - 1)
            series.forEachIndexed { idx, value ->
                val x = idx * stepX
                val y = h - 6f - ((value / maxVal) * (h - 14f))
                if (idx == 0) path.moveTo(x, y) else path.lineTo(x, y)
            }
            drawPath(path, color = color, style = Stroke(width = 4.5f, cap = StrokeCap.Round))
        }

        drawSeries(upHistory, theme.upload)
        drawSeries(downHistory, theme.download)
    }
}

@Composable
fun ServersScreen(onSaved: () -> Unit) {
    val context = LocalContext.current
    val theme = LocalTheme.current
    var activeName by remember { mutableStateOf(VpnState.activeProfileName) }
    var profileMenuExpanded by remember { mutableStateOf(false) }
    var showNewDialog by remember { mutableStateOf(false) }
    var newProfileName by remember { mutableStateOf("") }

    val currentProf = VpnState.profiles.firstOrNull { it.name == activeName } ?: VpnState.profiles.first()

    var host by remember(activeName) { mutableStateOf(currentProf.host) }
    var port by remember(activeName) { mutableStateOf(currentProf.port.toString()) }
    var username by remember(activeName) { mutableStateOf(currentProf.username) }
    var useKey by remember(activeName) { mutableStateOf(currentProf.usePrivateKey) }
    var password by remember(activeName) { mutableStateOf(currentProf.password) }
    var showPass by remember { mutableStateOf(false) }
    var privateKey by remember(activeName) { mutableStateOf(currentProf.privateKey) }
    var keyPass by remember(activeName) { mutableStateOf(currentProf.keyPassphrase) }
    var autoReconnect by remember { mutableStateOf(VpnState.autoReconnect) }
    var bypassApps by remember { mutableStateOf(VpnState.bypassAppsList) }

    val keyFilePicker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri != null) {
            try {
                val content = context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                if (!content.isNullOrBlank()) {
                    privateKey = content
                    Toast.makeText(context, "Key loaded!", Toast.LENGTH_SHORT).show()
                }
            } catch (_: Exception) {
                Toast.makeText(context, "Failed to read key", Toast.LENGTH_SHORT).show()
            }
        }
    }

    if (showNewDialog) {
        AlertDialog(
            onDismissRequest = { showNewDialog = false },
            containerColor = theme.card,
            title = { Text("New Profile", color = theme.text) },
            text = {
                OutlinedTextField(
                    value = newProfileName,
                    onValueChange = { newProfileName = it },
                    label = { Text("Server Name") },
                    singleLine = true
                )
            },
            confirmButton = {
                Button(
                    onClick = {
                        val trimmed = newProfileName.trim()
                        if (trimmed.isNotEmpty() && VpnState.profiles.none { it.name == trimmed }) {
                            VpnState.profiles.add(SshProfile(name = trimmed))
                            VpnState.activeProfileName = trimmed
                            activeName = trimmed
                            VpnState.saveToPrefs(context)
                        }
                        newProfileName = ""
                        showNewDialog = false
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = theme.accent)
                ) { Text("Create", color = theme.btnText) }
            },
            dismissButton = {
                TextButton(onClick = { showNewDialog = false }) { Text("Cancel", color = theme.muted) }
            }
        )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Surface(
            shape = RoundedCornerShape(14.dp),
            color = theme.card,
            border = BorderStroke(1.dp, theme.border)
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Text("SERVER PROFILE", fontSize = 11.sp, fontWeight = FontWeight.Bold, color = theme.muted)
                Spacer(Modifier.height(8.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(modifier = Modifier.weight(1f)) {
                        OutlinedButton(
                            onClick = { profileMenuExpanded = true },
                            modifier = Modifier.fillMaxWidth(),
                            border = BorderStroke(1.dp, theme.border)
                        ) {
                            Text(activeName, color = theme.text)
                        }
                        DropdownMenu(
                            expanded = profileMenuExpanded,
                            onDismissRequest = { profileMenuExpanded = false },
                            modifier = Modifier.background(theme.card)
                        ) {
                            VpnState.profiles.forEach { prof ->
                                DropdownMenuItem(
                                    text = { Text(prof.name, color = theme.text) },
                                    onClick = {
                                        activeName = prof.name
                                        VpnState.activeProfileName = prof.name
                                        VpnState.saveToPrefs(context)
                                        profileMenuExpanded = false
                                    }
                                )
                            }
                        }
                    }

                    Button(
                        onClick = { showNewDialog = true },
                        colors = ButtonDefaults.buttonColors(containerColor = theme.accent),
                        contentPadding = PaddingValues(horizontal = 14.dp)
                    ) { Text("+", fontSize = 18.sp, fontWeight = FontWeight.Bold, color = theme.btnText) }

                    Button(
                        onClick = {
                            if (VpnState.profiles.size > 1) {
                                VpnState.profiles.removeAll { it.name == activeName }
                                activeName = VpnState.profiles.first().name
                                VpnState.activeProfileName = activeName
                                VpnState.saveToPrefs(context)
                            }
                        },
                        colors = ButtonDefaults.buttonColors(containerColor = theme.cardAlt),
                        contentPadding = PaddingValues(horizontal = 12.dp)
                    ) { Text("Del", color = theme.danger) }
                }
            }
        }

        Surface(
            shape = RoundedCornerShape(14.dp),
            color = theme.card,
            border = BorderStroke(1.dp, theme.border)
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("SSH CREDENTIALS", fontSize = 11.sp, fontWeight = FontWeight.Bold, color = theme.muted)

                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = host,
                        onValueChange = { host = it },
                        label = { Text("Server IP / Domain") },
                        singleLine = true,
                        modifier = Modifier.weight(1f)
                    )
                    OutlinedTextField(
                        value = port,
                        onValueChange = { port = it.filter { c -> c.isDigit() } },
                        label = { Text("Port") },
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        modifier = Modifier.width(86.dp)
                    )
                }

                OutlinedTextField(
                    value = username,
                    onValueChange = { username = it },
                    label = { Text("Username") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )

                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                    Button(
                        onClick = { useKey = false },
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (!useKey) theme.accent else theme.bg
                        ),
                        modifier = Modifier.weight(1f)
                    ) { Text("Password", color = if (!useKey) theme.btnText else theme.muted) }

                    Button(
                        onClick = { useKey = true },
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (useKey) theme.accent else theme.bg
                        ),
                        modifier = Modifier.weight(1f)
                    ) { Text("Private Key", color = if (useKey) theme.btnText else theme.muted) }
                }

                if (!useKey) {
                    OutlinedTextField(
                        value = password,
                        onValueChange = { password = it },
                        label = { Text("SSH Password") },
                        singleLine = true,
                        visualTransformation = if (showPass) VisualTransformation.None else PasswordVisualTransformation(),
                        trailingIcon = {
                            TextButton(onClick = { showPass = !showPass }) {
                                Text(if (showPass) "Hide" else "Show", color = theme.accentBright)
                            }
                        },
                        modifier = Modifier.fillMaxWidth()
                    )
                } else {
                    OutlinedTextField(
                        value = privateKey,
                        onValueChange = { privateKey = it },
                        label = { Text("Paste Private Key (OpenSSH / PEM)") },
                        maxLines = 4,
                        modifier = Modifier.fillMaxWidth()
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(
                            onClick = { keyFilePicker.launch("*/*") },
                            border = BorderStroke(1.dp, theme.border)
                        ) { Text("Load Key File", color = theme.accentBright) }
                    }
                    OutlinedTextField(
                        value = keyPass,
                        onValueChange = { keyPass = it },
                        label = { Text("Key Passphrase (Optional)") },
                        singleLine = true,
                        visualTransformation = PasswordVisualTransformation(),
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            }
        }

        Surface(
            shape = RoundedCornerShape(14.dp),
            color = theme.card,
            border = BorderStroke(1.dp, theme.border)
        ) {
            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("OPTIONS & KILL SWITCH", fontSize = 11.sp, fontWeight = FontWeight.Bold, color = theme.muted)

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("Auto-Reconnect on Drop", color = theme.text, fontSize = 14.sp)
                    Switch(
                        checked = autoReconnect,
                        onCheckedChange = { autoReconnect = it },
                        colors = SwitchDefaults.colors(checkedThumbColor = theme.btnText, checkedTrackColor = theme.accent)
                    )
                }

                OutlinedTextField(
                    value = bypassApps,
                    onValueChange = { bypassApps = it },
                    label = { Text("Bypass App Packages (comma separated)") },
                    placeholder = { Text("e.g. com.bank.app, ir.melli") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )

                OutlinedButton(
                    onClick = {
                        try {
                            context.startActivity(Intent(Settings.ACTION_VPN_SETTINGS))
                        } catch (_: Exception) {
                        }
                    },
                    border = BorderStroke(1.dp, theme.border),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("Android Kill Switch (Always-On VPN)", color = theme.accentBright)
                }
            }
        }

        Button(
            onClick = {
                val idx = VpnState.profiles.indexOfFirst { it.name == activeName }
                val updated = SshProfile(
                    name = activeName,
                    host = host.trim(),
                    port = port.toIntOrNull() ?: 22,
                    username = username.trim().ifEmpty { "root" },
                    usePrivateKey = useKey,
                    password = password,
                    privateKey = privateKey,
                    keyPassphrase = keyPass
                )
                if (idx >= 0) VpnState.profiles[idx] = updated else VpnState.profiles.add(updated)
                VpnState.autoReconnect = autoReconnect
                VpnState.bypassAppsList = bypassApps.trim()
                VpnState.saveToPrefs(context)
                Toast.makeText(context, "Settings Saved!", Toast.LENGTH_SHORT).show()
                onSaved()
            },
            colors = ButtonDefaults.buttonColors(containerColor = theme.accent),
            shape = RoundedCornerShape(12.dp),
            modifier = Modifier
                .fillMaxWidth()
                .height(48.dp)
        ) {
            Text("Save Settings", fontWeight = FontWeight.Bold, fontSize = 15.sp, color = theme.btnText)
        }

        Spacer(Modifier.height(10.dp))
    }
}

@Composable
fun LogsScreen() {
    val logs by VpnState.logs.collectAsState()
    val theme = LocalTheme.current
    val clipboard = LocalClipboardManager.current
    val context = LocalContext.current

    Surface(
        shape = RoundedCornerShape(16.dp),
        color = theme.card,
        border = BorderStroke(1.dp, theme.border),
        modifier = Modifier
            .fillMaxSize()
            .padding(bottom = 12.dp)
    ) {
        Column(modifier = Modifier.padding(14.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text("SYSTEM & TUNNEL LOGS", fontSize = 11.sp, fontWeight = FontWeight.Bold, color = theme.muted)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TextButton(onClick = {
                        clipboard.setText(AnnotatedString(logs.joinToString("\n")))
                        Toast.makeText(context, "Copied!", Toast.LENGTH_SHORT).show()
                    }) { Text("Copy", color = theme.accentBright) }
                    TextButton(onClick = { VpnState.clearLogs() }) {
                        Text("Clear", color = theme.danger)
                    }
                }
            }

            Surface(
                shape = RoundedCornerShape(10.dp),
                color = theme.bg,
                modifier = Modifier.fillMaxSize()
            ) {
                LazyColumn(modifier = Modifier.padding(10.dp)) {
                    items(logs) { line ->
                        Text(
                            text = line,
                            fontSize = 11.sp,
                            fontFamily = FontFamily.Monospace,
                            color = theme.text
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun SyRaraNavIcon(tab: Int, color: Color) {
    Canvas(modifier = Modifier.size(20.dp)) {
        val w = size.width
        val h = size.height
        val stroke = Stroke(width = 2.dp.toPx(), cap = StrokeCap.Round)
        when (tab) {
            0 -> {
                val p = Path().apply {
                    moveTo(w * 0.5f, h * 0.08f)
                    lineTo(w * 0.9f, h * 0.25f)
                    lineTo(w * 0.9f, h * 0.52f)
                    cubicTo(w * 0.9f, h * 0.76f, w * 0.68f, h * 0.88f, w * 0.5f, h * 0.95f)
                    cubicTo(w * 0.32f, h * 0.88f, w * 0.1f, h * 0.76f, w * 0.1f, h * 0.52f)
                    lineTo(w * 0.1f, h * 0.25f)
                    close()
                }
                drawPath(p, color = color, style = stroke)
            }
            1 -> {
                drawLine(color, Offset(w * 0.1f, h * 0.24f), Offset(w * 0.9f, h * 0.24f), strokeWidth = 2.dp.toPx(), cap = StrokeCap.Round)
                drawLine(color, Offset(w * 0.1f, h * 0.5f), Offset(w * 0.9f, h * 0.5f), strokeWidth = 2.dp.toPx(), cap = StrokeCap.Round)
                drawLine(color, Offset(w * 0.1f, h * 0.76f), Offset(w * 0.9f, h * 0.76f), strokeWidth = 2.dp.toPx(), cap = StrokeCap.Round)
                drawCircle(color, radius = 2.5.dp.toPx(), center = Offset(w * 0.32f, h * 0.24f))
                drawCircle(color, radius = 2.5.dp.toPx(), center = Offset(w * 0.68f, h * 0.5f))
                drawCircle(color, radius = 2.5.dp.toPx(), center = Offset(w * 0.42f, h * 0.76f))
            }
            else -> {
                val p = Path().apply {
                    moveTo(w * 0.15f, h * 0.28f)
                    lineTo(w * 0.45f, h * 0.5f)
                    lineTo(w * 0.15f, h * 0.72f)
                }
                drawPath(p, color = color, style = stroke)
                drawLine(color, Offset(w * 0.52f, h * 0.72f), Offset(w * 0.88f, h * 0.72f), strokeWidth = 2.dp.toPx(), cap = StrokeCap.Round)
            }
        }
    }
}