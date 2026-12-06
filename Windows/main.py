import atexit
import ctypes
import ipaddress
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
import winreg
from collections import deque
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
import pystray
import requests
import websocket
from PIL import Image, ImageDraw, ImageTk

# ==========================================
# مسیرهای پایه و ثابت‌ها
# ==========================================
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(BASE_DIR, "syrara_config.json")
RUNTIME_CORE_CONFIG = os.path.join(BASE_DIR, "singbox_runtime.json")

PROXY_PORT = 20808
CLASH_API_PORT = 19095

# پالت ۷ تم مدرن و مینیمال
THEMES = {
    "White & Gold": {
        "ctk_mode": "light",
        "bg": "#FAF7EE",
        "card": "#FFFFFF",
        "card_alt": "#F6EED8",
        "border": "#E8D59C",
        "text": "#1C1917",
        "muted": "#78716C",
        "accent": "#E5A900",
        "accent_hover": "#CC9600",
        "btn_text": "#1A1405",
        "accent_label": "#B87E00",
        "seg_selected": "#EFE3B8",
        "seg_hover": "#E6D49A",
        "success": "#059669",
        "warning": "#D97706",
        "danger": "#E11D48",
        "danger_hover": "#BE123C",
        "upload": "#64748B",
        "download": "#E5A900",
        "grid": "#EDE2C4",
        "admin_bg": "#D1FAE5",
        "log_text": "#1E293B",
        "warn_bg": "#FFE4E6",
        "warn_hover": "#FECDD3",
        "warn_text": "#9F1239",
    },
    "Black & Gold": {
        "ctk_mode": "dark",
        "bg": "#09090B",
        "card": "#131210",
        "card_alt": "#201C12",
        "border": "#4D3C12",
        "text": "#FAF8F5",
        "muted": "#A1A1AA",
        "accent": "#F5BD1F",
        "accent_hover": "#D9A414",
        "btn_text": "#09090B",
        "accent_label": "#FFD24C",
        "seg_selected": "#F5BD1F",
        "seg_hover": "#D9A414",
        "success": "#10B981",
        "warning": "#F59E0B",
        "danger": "#F43F5E",
        "danger_hover": "#E11D48",
        "upload": "#94A3B8",
        "download": "#F5BD1F",
        "grid": "#262012",
        "admin_bg": "#064E3B",
        "log_text": "#E5E7EB",
        "warn_bg": "#4C0519",
        "warn_hover": "#881337",
        "warn_text": "#FDA4AF",
    },
    "Emerald Night": {
        "ctk_mode": "dark",
        "bg": "#061214",
        "card": "#0B1D21",
        "card_alt": "#112A30",
        "border": "#1B3B42",
        "text": "#ECFDF5",
        "muted": "#7FA1A8",
        "accent": "#10B981",
        "accent_hover": "#059669",
        "btn_text": "#041410",
        "accent_label": "#34D399",
        "seg_selected": "#059669",
        "seg_hover": "#10B981",
        "success": "#34D399",
        "warning": "#F59E0B",
        "danger": "#F43F5E",
        "danger_hover": "#E11D48",
        "upload": "#38BDF8",
        "download": "#10B981",
        "grid": "#122C32",
        "admin_bg": "#064E3B",
        "log_text": "#D1FAE5",
        "warn_bg": "#4C0519",
        "warn_hover": "#881337",
        "warn_text": "#FDA4AF",
    },
    "Nord Frost": {
        "ctk_mode": "dark",
        "bg": "#2E3440",
        "card": "#3B4252",
        "card_alt": "#434C5E",
        "border": "#4C566A",
        "text": "#ECEFF4",
        "muted": "#D8DEE9",
        "accent": "#88C0D0",
        "accent_hover": "#81A1C1",
        "btn_text": "#2E3440",
        "accent_label": "#88C0D0",
        "seg_selected": "#5E81AC",
        "seg_hover": "#81A1C1",
        "success": "#A3BE8C",
        "warning": "#EBCB8B",
        "danger": "#BF616A",
        "danger_hover": "#A54E56",
        "upload": "#B48EAD",
        "download": "#88C0D0",
        "grid": "#434C5E",
        "admin_bg": "#3A4E48",
        "log_text": "#E5E9F0",
        "warn_bg": "#4C262B",
        "warn_hover": "#693239",
        "warn_text": "#F2B8BD",
    },
    "Dark": {
        "ctk_mode": "dark",
        "bg": "#0B0F19",
        "card": "#131A2A",
        "card_alt": "#1A2336",
        "border": "#243047",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "accent": "#0891B2",
        "accent_hover": "#0E7490",
        "btn_text": "#FFFFFF",
        "accent_label": "#22D3EE",
        "seg_selected": "#0891B2",
        "seg_hover": "#0E7490",
        "success": "#10B981",
        "warning": "#F59E0B",
        "danger": "#E11D48",
        "danger_hover": "#BE123C",
        "upload": "#A855F7",
        "download": "#22D3EE",
        "grid": "#1B2436",
        "admin_bg": "#064E3B",
        "log_text": "#CBD5E1",
        "warn_bg": "#4C0519",
        "warn_hover": "#881337",
        "warn_text": "#FDA4AF",
    },
    "Light": {
        "ctk_mode": "light",
        "bg": "#F1F5F9",
        "card": "#FFFFFF",
        "card_alt": "#E2E8F0",
        "border": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#64748B",
        "accent": "#0284C7",
        "accent_hover": "#0369A1",
        "btn_text": "#FFFFFF",
        "accent_label": "#0284C7",
        "seg_selected": "#38BDF8",
        "seg_hover": "#7DD3FC",
        "success": "#059669",
        "warning": "#D97706",
        "danger": "#E11D48",
        "danger_hover": "#BE123C",
        "upload": "#9333EA",
        "download": "#0284C7",
        "grid": "#CBD5E1",
        "admin_bg": "#D1FAE5",
        "log_text": "#1E293B",
        "warn_bg": "#FFE4E6",
        "warn_hover": "#FECDD3",
        "warn_text": "#9F1239",
    },
    "Rose & Pearl": {
        "ctk_mode": "light",
        "bg": "#FDF8F8",
        "card": "#FFFFFF",
        "card_alt": "#F7ECEE",
        "border": "#EAD8DC",
        "text": "#2D1E22",
        "muted": "#8A7278",
        "accent": "#C87A82",
        "accent_hover": "#B5656E",
        "btn_text": "#FFFFFF",
        "accent_label": "#B5656E",
        "seg_selected": "#F3D5D8",
        "seg_hover": "#E9BFC4",
        "success": "#059669",
        "warning": "#D97706",
        "danger": "#E11D48",
        "danger_hover": "#BE123C",
        "upload": "#9D5C63",
        "download": "#C87A82",
        "grid": "#F2E4E6",
        "admin_bg": "#D1FAE5",
        "log_text": "#2D1E22",
        "warn_bg": "#FFE4E6",
        "warn_hover": "#FECDD3",
        "warn_text": "#9F1239",
    },
}

PALETTE = dict(THEMES["White & Gold"])


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def is_port_in_use(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            return True
    except Exception:
        return False


def format_speed(bytes_per_sec: float) -> str:
    if bytes_per_sec < 1024:
        return f"{bytes_per_sec:.0f} B/s"
    elif bytes_per_sec < 1024 * 1024:
        return f"{bytes_per_sec / 1024:.1f} KB/s"
    else:
        return f"{bytes_per_sec / (1024 * 1024):.2f} MB/s"


def format_bytes(total_bytes: float) -> str:
    if total_bytes < 1024:
        return f"{total_bytes:.0f} B"
    elif total_bytes < 1024 * 1024:
        return f"{total_bytes / 1024:.1f} KB"
    elif total_bytes < 1024 * 1024 * 1024:
        return f"{total_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{total_bytes / (1024 * 1024 * 1024):.2f} GB"


class WindowsSystemManager:
    """مدیریت رجیستری ویندوز برای پروکسی سیستم و اجرای خودکار"""

    INTERNET_SETTINGS = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
    RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_REG_NAME = "SyRaraClient"

    @classmethod
    def set_system_proxy(cls, enable: bool, host: str = "127.0.0.1", port: int = PROXY_PORT):
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, cls.INTERNET_SETTINGS, 0, winreg.KEY_ALL_ACCESS
            )
            if enable:
                winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, f"{host}:{port}")
                winreg.SetValueEx(
                    key,
                    "ProxyOverride",
                    0,
                    winreg.REG_SZ,
                    "localhost;127.*;10.*;172.16.*;192.168.*;*.local;<local>",
                )
            else:
                winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)

            wininet = ctypes.windll.wininet
            wininet.InternetSetOptionW(0, 39, 0, 0)
            wininet.InternetSetOptionW(0, 37, 0, 0)
            return True
        except Exception:
            return False

    @classmethod
    def set_startup(cls, enable: bool):
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, cls.RUN_KEY, 0, winreg.KEY_ALL_ACCESS
            )
            if enable:
                if getattr(sys, "frozen", False):
                    cmd = f'"{sys.executable}"'
                else:
                    pythonw = sys.executable.replace("python.exe", "pythonw.exe")
                    exe_path = pythonw if os.path.exists(pythonw) else sys.executable
                    cmd = f'"{exe_path}" "{os.path.abspath(__file__)}"'
                winreg.SetValueEx(key, cls.APP_REG_NAME, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, cls.APP_REG_NAME)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
            return True
        except Exception:
            return False


class KillSwitchManager:
    """مدیریت فایروال ویندوز برای Kill Switch واقعی و ایمن"""

    RULE_V4 = "SyRara_KillSwitch_v4"
    RULE_V6 = "SyRara_KillSwitch_v6"

    @staticmethod
    def _run_netsh(args: list[str]) -> subprocess.CompletedProcess:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        return subprocess.run(
            ["netsh", "advfirewall", "firewall"] + args,
            capture_output=True,
            text=True,
            creationflags=flags,
            check=False,
        )

    @staticmethod
    def _exclude_cidrs(base_cidr: str, excluded_list: list[str]) -> str:
        nets = [ipaddress.ip_network(base_cidr)]
        for item in excluded_list:
            try:
                ex = ipaddress.ip_network(item, strict=False)
            except Exception:
                continue
            if ex.version != nets[0].version:
                continue
            updated = []
            for n in nets:
                if n.overlaps(ex):
                    if n == ex:
                        continue
                    if ex.subnet_of(n):
                        updated.extend(n.address_exclude(ex))
                else:
                    updated.append(n)
            nets = updated
        return ",".join(str(n) for n in nets)

    @classmethod
    def is_active(cls) -> bool:
        res = cls._run_netsh(["show", "rule", f"name={cls.RULE_V4}"])
        return res.returncode == 0

    @classmethod
    def enable(cls, allowed_server_ip: str | None = None) -> bool:
        if not is_admin():
            return False

        cls.disable()

        v4_excludes = [
            "127.0.0.0/8",
            "10.0.0.0/8",
            "172.16.0.0/12",
            "192.168.0.0/16",
        ]
        v6_excludes = ["::1/128", "fe80::/10"]

        if allowed_server_ip:
            try:
                ip_obj = ipaddress.ip_address(allowed_server_ip)
                if ip_obj.version == 4:
                    v4_excludes.append(f"{allowed_server_ip}/32")
                else:
                    v6_excludes.append(f"{allowed_server_ip}/128")
            except Exception:
                pass

        v4_block_ranges = cls._exclude_cidrs("0.0.0.0/0", v4_excludes)
        v6_block_ranges = cls._exclude_cidrs("::/0", v6_excludes)

        r1 = cls._run_netsh([
            "add", "rule",
            f"name={cls.RULE_V4}",
            "dir=out",
            "action=block",
            f"remoteip={v4_block_ranges}",
            "enable=yes",
        ])
        cls._run_netsh([
            "add", "rule",
            f"name={cls.RULE_V6}",
            "dir=out",
            "action=block",
            f"remoteip={v6_block_ranges}",
            "enable=yes",
        ])
        return r1.returncode == 0

    @classmethod
    def disable(cls):
        cls._run_netsh(["delete", "rule", f"name={cls.RULE_V4}"])
        cls._run_netsh(["delete", "rule", f"name={cls.RULE_V6}"])


class SyRaraApp(ctk.CTk):
    def __init__(self):
        self.app_data = self.load_config()
        legacy_map = {"dark": "Dark", "light": "Light"}
        saved_theme = self.app_data.get("theme", "White & Gold")
        saved_theme = legacy_map.get(saved_theme, saved_theme)
        if saved_theme not in THEMES:
            saved_theme = "White & Gold"
        self.app_data["theme"] = saved_theme

        PALETTE.clear()
        PALETTE.update(THEMES[saved_theme])
        ctk.set_appearance_mode(PALETTE["ctk_mode"])
        ctk.set_default_color_theme("blue")

        super().__init__()

        self.title("SyRara")
        win_w, win_h = 460, 765
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        pos_x = max(0, (sw - win_w) // 2)
        pos_y = max(10, (sh - win_h) // 2)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.resizable(False, False)

        self._is_minimized = False
        self._suppress_map_event = False
        self._drag_x = 0
        self._drag_y = 0

        self.overrideredirect(True)
        self._apply_transparent_key()

        # متغیرهای وضعیت هسته و ترافیک
        self.process = None
        self.ws_app = None
        self.is_connected = False
        self.is_connecting = False
        self.manual_disconnect = False
        self.system_proxy_active = False
        self.kill_switch_triggered = False
        self.last_resolved_server_ip = None
        self.connection_start_time = None

        self.total_down = 0
        self.total_up = 0
        self.down_history = deque([0] * 40, maxlen=40)
        self.up_history = deque([0] * 40, maxlen=40)
        self.log_buffer = []

        self.tray_icon = None
        self._win_icon_photo = None
        self.is_quitting = False

        # ساخت رابط کاربری
        self._build_ui()
        self._load_active_profile_to_ui()

        # ثبت در نوار وظیفه ویندوز
        self.bind("<Map>", self._on_map)
        self.after(20, self._apply_appwindow)

        # راه‌اندازی آیکون کنار ساعت و آیکون پنجره (پس از تاخیر CustomTkinter)
        self._init_tray()
        self.after(260, lambda: self._update_app_icons("idle"))

        self.protocol("WM_DELETE_WINDOW", self.on_window_close)
        atexit.register(self.emergency_cleanup)

        if not self.find_singbox_exe():
            self.log("[WARN] sing-box.exe not found in application folder!")

        if KillSwitchManager.is_active():
            self.kill_switch_triggered = True
            self._show_killswitch_banner(True)
            self.log("[WARN] Kill Switch firewall rule detected from previous session.")

    # ==========================================
    # مدیریت پنجره گوشه‌گرد، جابه‌جایی و Taskbar
    # ==========================================
    def _apply_transparent_key(self):
        self.transparent_key = (
            "#010102" if PALETTE["ctk_mode"] == "dark" else "#F2F2F4"
        )
        self.configure(fg_color=self.transparent_key)
        self.attributes("-transparentcolor", self.transparent_key)

    def _apply_appwindow(self):
        try:
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            if not hwnd:
                hwnd = self.winfo_id()
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = (style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            self._suppress_map_event = True
            self.wm_withdraw()
            self.after(10, self._finish_deiconify)
        except Exception:
            pass

    def _finish_deiconify(self):
        self.wm_deiconify()
        self.lift()
        try:
            self.attributes("-topmost", True)
            self.focus_force()
            self.after(80, lambda: self.winfo_exists() and self.attributes("-topmost", False))
        except Exception:
            pass
        self.after(40, lambda: setattr(self, "_suppress_map_event", False))

    def minimize_window(self):
        self._is_minimized = True
        self.overrideredirect(False)
        self.iconify()

    def _on_map(self, event):
        if event.widget is not self or self._suppress_map_event:
            return
        if self._is_minimized and self.state() == "normal":
            self._is_minimized = False
            self.overrideredirect(True)
            self.attributes("-transparentcolor", self.transparent_key)
            self.after(10, self._apply_appwindow)
            self.after(50, self._sync_icons_to_current_state)

    def _start_drag(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _on_drag(self, event):
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.geometry(f"+{x}+{y}")

    # ==========================================
    # مدیریت فایل تنظیمات (پروفایل‌ها و تم)
    # ==========================================
    def default_config(self):
        return {
            "active_profile": "Default Server",
            "theme": "White & Gold",
            "mode": "System Proxy",
            "fakeip_boost": True,
            "bypass_iran": True,
            "bypass_domains": ".ir, .local",
            "block_quic": True,
            "kill_switch": False,
            "auto_reconnect": True,
            "minimize_to_tray": True,
            "startup_windows": False,
            "profiles": {
                "Default Server": {
                    "host": "",
                    "port": "22",
                    "username": "root",
                    "auth_type": "Password",
                    "password": "",
                    "key_path": "",
                    "key_passphrase": "",
                }
            },
        }

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                default = self.default_config()
                for k, v in default.items():
                    if k not in data:
                        data[k] = v
                if not data.get("profiles"):
                    data["profiles"] = default["profiles"]
                return data
            except Exception:
                pass
        return self.default_config()

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.app_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.log(f"[ERROR] Failed to save config: {e}")

    def find_singbox_exe(self):
        candidates = [
            os.path.join(BASE_DIR, "sing-box.exe"),
            os.path.join(BASE_DIR, "bin", "sing-box.exe"),
            os.path.join(BASE_DIR, "core", "sing-box.exe"),
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        return None

    # ==========================================
    # ساخت رابط کاربری مدرن، گوشه‌گرد و چندتمی
    # ==========================================
    def _build_ui(self):
        self.shell_frame = ctk.CTkFrame(
            self,
            fg_color=PALETTE["bg"],
            corner_radius=20,
            border_width=1,
            border_color=PALETTE["border"],
            background_corner_colors=(
                self.transparent_key,
                self.transparent_key,
                self.transparent_key,
                self.transparent_key,
            ),
        )
        self.shell_frame.pack(fill="both", expand=True)

        header = ctk.CTkFrame(self.shell_frame, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(14, 8))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")

        lbl_brand = ctk.CTkLabel(
            title_frame,
            text="SyRara",
            font=ctk.CTkFont(family="Segoe UI", size=21, weight="bold"),
            text_color=PALETTE["text"],
        )
        lbl_brand.pack(side="left")

        lbl_sub = ctk.CTkLabel(
            title_frame,
            text=" SSH",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=PALETTE["accent_label"],
        )
        lbl_sub.pack(side="left", padx=(2, 0), pady=(5, 0))

        for drag_widget in (header, title_frame, lbl_brand, lbl_sub):
            drag_widget.bind("<Button-1>", self._start_drag)
            drag_widget.bind("<B1-Motion>", self._on_drag)

        right_hdr = ctk.CTkFrame(header, fg_color="transparent")
        right_hdr.pack(side="right")

        self.theme_menu = ctk.CTkOptionMenu(
            right_hdr,
            values=list(THEMES.keys()),
            command=self.change_theme,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=PALETTE["card"],
            button_color=PALETTE["card_alt"],
            button_hover_color=PALETTE["border"],
            dropdown_fg_color=PALETTE["card"],
            dropdown_hover_color=PALETTE["card_alt"],
            dropdown_text_color=PALETTE["text"],
            text_color=PALETTE["text"],
            height=26,
            width=112,
            corner_radius=8,
        )
        self.theme_menu.pack(side="left", padx=(0, 5))
        self.theme_menu.set(self.app_data.get("theme", "White & Gold"))

        if is_admin():
            self.admin_badge = ctk.CTkLabel(
                right_hdr,
                text="Admin ✓",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=PALETTE["success"],
                fg_color=PALETTE["admin_bg"],
                corner_radius=8,
                padx=8,
                pady=3,
            )
            self.admin_badge.pack(side="left", padx=(0, 6))
        else:
            self.admin_badge = ctk.CTkButton(
                right_hdr,
                text="Admin",
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=PALETTE["card"],
                hover_color=PALETTE["card_alt"],
                text_color=PALETTE["warning"],
                border_width=1,
                border_color=PALETTE["border"],
                height=26,
                width=58,
                corner_radius=8,
                command=self.restart_as_admin,
            )
            self.admin_badge.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            right_hdr,
            text="─",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=PALETTE["card"],
            hover_color=PALETTE["card_alt"],
            text_color=PALETTE["muted"],
            border_width=1,
            border_color=PALETTE["border"],
            height=26,
            width=26,
            corner_radius=8,
            command=self.minimize_window,
        ).pack(side="left", padx=(0, 4))

        ctk.CTkButton(
            right_hdr,
            text="✕",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=PALETTE["card"],
            hover_color=PALETTE["danger"],
            text_color=PALETTE["muted"],
            border_width=1,
            border_color=PALETTE["border"],
            height=26,
            width=26,
            corner_radius=8,
            command=self.on_window_close,
        ).pack(side="left")

        self.nav_seg = ctk.CTkSegmentedButton(
            self.shell_frame,
            values=["Dashboard", "Servers", "Logs"],
            command=self._switch_tab,
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color=PALETTE["card"],
            selected_color=PALETTE["seg_selected"],
            selected_hover_color=PALETTE["seg_hover"],
            unselected_color=PALETTE["card"],
            unselected_hover_color=PALETTE["card_alt"],
            text_color=PALETTE["text"],
        )
        self.nav_seg.pack(fill="x", padx=20, pady=(2, 12))
        self.nav_seg.set("Dashboard")

        self.container = ctk.CTkFrame(self.shell_frame, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.tab_dashboard = ctk.CTkFrame(self.container, fg_color="transparent")
        self.tab_servers = ctk.CTkScrollableFrame(
            self.container,
            fg_color="transparent",
            scrollbar_button_color=PALETTE["card_alt"],
            scrollbar_button_hover_color=PALETTE["border"],
        )
        self.tab_logs = ctk.CTkFrame(self.container, fg_color="transparent")

        self._build_dashboard_tab()
        self._build_servers_tab()
        self._build_logs_tab()

        self.tab_dashboard.pack(fill="both", expand=True)

    def change_theme(self, new_theme: str):
        if new_theme not in THEMES:
            return
        self.app_data["theme"] = new_theme
        self.save_config()

        cur_tab = self.nav_seg.get()
        cur_ip = self.ip_label.cget("text")
        cur_ping = self.ping_btn.cget("text")
        cur_total = self.session_total_label.cget("text")
        cur_timer = self.timer_label.cget("text")

        PALETTE.clear()
        PALETTE.update(THEMES[new_theme])
        ctk.set_appearance_mode(PALETTE["ctk_mode"])
        self._apply_transparent_key()

        for w in self.winfo_children():
            w.destroy()

        self._build_ui()
        self._load_active_profile_to_ui()
        self.nav_seg.set(cur_tab)
        self._switch_tab(cur_tab)

        if self.kill_switch_triggered:
            self._show_killswitch_banner(True)
        if self.is_connected:
            self._set_ui_state("connected")
            self.ip_label.configure(text=cur_ip)
            self.ping_btn.configure(text=cur_ping)
            self.session_total_label.configure(text=cur_total)
            self.timer_label.configure(text=cur_timer)
            self._draw_traffic_graph()
        elif self.is_connecting:
            self._set_ui_state("connecting")

    def _apply_canvas_theme(self):
        self.graph_canvas.configure(bg=PALETTE["bg"])

    def _switch_tab(self, value):
        for frame in (self.tab_dashboard, self.tab_servers, self.tab_logs):
            frame.pack_forget()
        if value == "Dashboard":
            self.tab_dashboard.pack(fill="both", expand=True)
        elif value == "Servers":
            self.tab_servers.pack(fill="both", expand=True)
        else:
            self.tab_logs.pack(fill="both", expand=True)

    # ------------------------------------------
    # تب اول: Dashboard
    # ------------------------------------------
    def _build_dashboard_tab(self):
        self.ks_banner = ctk.CTkFrame(
            self.tab_dashboard,
            fg_color=PALETTE["warn_bg"],
            corner_radius=12,
            border_width=1,
            border_color=PALETTE["danger"],
        )
        ctk.CTkLabel(
            self.ks_banner,
            text="🛡 KILL SWITCH: Internet Locked",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PALETTE["warn_text"],
        ).pack(side="left", padx=12, pady=8)

        ctk.CTkButton(
            self.ks_banner,
            text="Unlock",
            width=66,
            height=26,
            corner_radius=6,
            fg_color=PALETTE["danger"],
            hover_color=PALETTE["danger_hover"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._manual_unlock_killswitch,
        ).pack(side="right", padx=10, pady=6)

        self.hero_card = ctk.CTkFrame(
            self.tab_dashboard,
            fg_color=PALETTE["card"],
            corner_radius=16,
            border_width=1,
            border_color=PALETTE["border"],
        )
        self.hero_card.pack(fill="x", pady=(0, 14))

        self.active_server_label = ctk.CTkLabel(
            self.hero_card,
            text="Server: Not Configured",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["muted"],
        )
        self.active_server_label.pack(pady=(14, 2))

        status_row = ctk.CTkFrame(self.hero_card, fg_color="transparent")
        status_row.pack(pady=(0, 12))

        self.status_label = ctk.CTkLabel(
            status_row,
            text="DISCONNECTED",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=PALETTE["muted"],
        )
        self.status_label.pack(side="left")

        self.timer_label = ctk.CTkLabel(
            status_row,
            text="",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            text_color=PALETTE["accent_label"],
        )
        self.timer_label.pack(side="left", padx=(8, 0))

        self.connect_btn = ctk.CTkButton(
            self.hero_card,
            text="CONNECT",
            font=ctk.CTkFont(size=16, weight="bold"),
            width=195,
            height=54,
            corner_radius=27,
            fg_color=PALETTE["accent"],
            hover_color=PALETTE["accent_hover"],
            text_color=PALETTE["btn_text"],
            command=self.toggle_connection,
        )
        self.connect_btn.pack(pady=(0, 14))

        self.mode_seg = ctk.CTkSegmentedButton(
            self.hero_card,
            values=["System Proxy", "TUN Mode"],
            command=self._on_mode_change,
            font=ctk.CTkFont(size=12, weight="bold"),
            height=32,
            corner_radius=9,
            fg_color=PALETTE["bg"],
            selected_color=PALETTE["seg_selected"],
            selected_hover_color=PALETTE["seg_hover"],
            unselected_color=PALETTE["bg"],
            unselected_hover_color=PALETTE["card_alt"],
            text_color=PALETTE["text"],
        )
        self.mode_seg.pack(padx=35, fill="x", pady=(0, 14))
        self.mode_seg.set(self.app_data.get("mode", "System Proxy"))

        info_bar = ctk.CTkFrame(self.hero_card, fg_color=PALETTE["bg"], corner_radius=10)
        info_bar.pack(fill="x", padx=16, pady=(0, 16))

        self.ip_label = ctk.CTkLabel(
            info_bar,
            text="IPv4: --.--.--.--",
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["muted"],
        )
        self.ip_label.pack(side="left", padx=12, pady=8)

        self.ping_btn = ctk.CTkButton(
            info_bar,
            text="Ping: -- ms",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="transparent",
            hover_color=PALETTE["card_alt"],
            text_color=PALETTE["accent_label"],
            width=95,
            height=26,
            corner_radius=6,
            command=self.trigger_ping_test,
        )
        self.ping_btn.pack(side="right", padx=8, pady=5)

        traffic_card = ctk.CTkFrame(
            self.tab_dashboard,
            fg_color=PALETTE["card"],
            corner_radius=16,
            border_width=1,
            border_color=PALETTE["border"],
        )
        traffic_card.pack(fill="both", expand=True)

        t_header = ctk.CTkFrame(traffic_card, fg_color="transparent")
        t_header.pack(fill="x", padx=16, pady=(14, 6))

        ctk.CTkLabel(
            t_header,
            text="LIVE TRAFFIC",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["muted"],
        ).pack(side="left")

        self.session_total_label = ctk.CTkLabel(
            t_header,
            text="Total: ↓ 0 B  |  ↑ 0 B",
            font=ctk.CTkFont(size=11),
            text_color=PALETTE["muted"],
        )
        self.session_total_label.pack(side="right")

        speeds_row = ctk.CTkFrame(traffic_card, fg_color="transparent")
        speeds_row.pack(fill="x", padx=16, pady=(2, 10))

        dl_box = ctk.CTkFrame(speeds_row, fg_color=PALETTE["bg"], corner_radius=10)
        dl_box.pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkLabel(
            dl_box,
            text="↓ DOWNLOAD",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["download"],
        ).pack(anchor="w", padx=12, pady=(8, 0))
        self.dl_speed_label = ctk.CTkLabel(
            dl_box,
            text="0 B/s",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=PALETTE["text"],
        )
        self.dl_speed_label.pack(anchor="w", padx=12, pady=(2, 8))

        ul_box = ctk.CTkFrame(speeds_row, fg_color=PALETTE["bg"], corner_radius=10)
        ul_box.pack(side="right", fill="x", expand=True, padx=(6, 0))
        ctk.CTkLabel(
            ul_box,
            text="↑ UPLOAD",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=PALETTE["upload"],
        ).pack(anchor="w", padx=12, pady=(8, 0))
        self.ul_speed_label = ctk.CTkLabel(
            ul_box,
            text="0 B/s",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=PALETTE["text"],
        )
        self.ul_speed_label.pack(anchor="w", padx=12, pady=(2, 8))

        graph_frame = ctk.CTkFrame(traffic_card, fg_color=PALETTE["bg"], corner_radius=10)
        graph_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        self.graph_canvas = tk.Canvas(
            graph_frame,
            highlightthickness=0,
            height=115,
        )
        self.graph_canvas.pack(fill="both", expand=True, padx=8, pady=8)
        self._apply_canvas_theme()
        self.graph_canvas.bind("<Configure>", lambda e: self._draw_traffic_graph())

        self.core_warning_btn = ctk.CTkButton(
            self.tab_dashboard,
            text="⚠ sing-box.exe missing! Click to Download",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=PALETTE["warn_bg"],
            hover_color=PALETTE["warn_hover"],
            text_color=PALETTE["warn_text"],
            height=34,
            corner_radius=10,
            command=lambda: webbrowser.open("https://github.com/SagerNet/sing-box/releases"),
        )
        if not self.find_singbox_exe():
            self.core_warning_btn.pack(fill="x", pady=(10, 0))

    def _show_killswitch_banner(self, show: bool):
        if show:
            self.ks_banner.pack(fill="x", pady=(0, 10), before=self.hero_card)
        else:
            self.ks_banner.pack_forget()

    # ------------------------------------------
    # تب دوم: Servers & Settings
    # ------------------------------------------
    def _build_servers_tab(self):
        prof_card = ctk.CTkFrame(
            self.tab_servers,
            fg_color=PALETTE["card"],
            corner_radius=14,
            border_width=1,
            border_color=PALETTE["border"],
        )
        prof_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            prof_card,
            text="SERVER PROFILE",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["muted"],
        ).pack(anchor="w", padx=14, pady=(12, 6))

        prof_row = ctk.CTkFrame(prof_card, fg_color="transparent")
        prof_row.pack(fill="x", padx=14, pady=(0, 12))

        self.profile_menu = ctk.CTkOptionMenu(
            prof_row,
            values=list(self.app_data["profiles"].keys()),
            command=self._on_profile_selected,
            fg_color=PALETTE["bg"],
            button_color=PALETTE["card_alt"],
            button_hover_color=PALETTE["border"],
            dropdown_fg_color=PALETTE["card"],
            dropdown_hover_color=PALETTE["card_alt"],
            dropdown_text_color=PALETTE["text"],
            text_color=PALETTE["text"],
            height=34,
        )
        self.profile_menu.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            prof_row,
            text="+",
            width=36,
            height=34,
            fg_color=PALETTE["accent"],
            hover_color=PALETTE["accent_hover"],
            text_color=PALETTE["btn_text"],
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self._add_new_profile,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            prof_row,
            text="Del",
            width=44,
            height=34,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["danger"],
            text_color=PALETTE["text"],
            command=self._delete_current_profile,
        ).pack(side="left")

        ssh_card = ctk.CTkFrame(
            self.tab_servers,
            fg_color=PALETTE["card"],
            corner_radius=14,
            border_width=1,
            border_color=PALETTE["border"],
        )
        ssh_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            ssh_card,
            text="SSH CREDENTIALS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["muted"],
        ).pack(anchor="w", padx=14, pady=(12, 8))

        hp_row = ctk.CTkFrame(ssh_card, fg_color="transparent")
        hp_row.pack(fill="x", padx=14, pady=(0, 8))

        self.host_entry = ctk.CTkEntry(
            hp_row,
            placeholder_text="Server IP or Domain (e.g. 1.2.3.4)",
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.host_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.port_entry = ctk.CTkEntry(
            hp_row,
            placeholder_text="22",
            width=70,
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.port_entry.pack(side="right")

        self.user_entry = ctk.CTkEntry(
            ssh_card,
            placeholder_text="Username (e.g. root)",
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.user_entry.pack(fill="x", padx=14, pady=(0, 10))

        self.auth_seg = ctk.CTkSegmentedButton(
            ssh_card,
            values=["Password", "Private Key"],
            command=self._toggle_auth_fields,
            height=30,
            fg_color=PALETTE["bg"],
            selected_color=PALETTE["seg_selected"],
            selected_hover_color=PALETTE["seg_hover"],
            unselected_color=PALETTE["bg"],
            unselected_hover_color=PALETTE["card_alt"],
            text_color=PALETTE["text"],
        )
        self.auth_seg.pack(fill="x", padx=14, pady=(0, 10))

        self.pass_frame = ctk.CTkFrame(ssh_card, fg_color="transparent")
        self.pass_entry = ctk.CTkEntry(
            self.pass_frame,
            placeholder_text="SSH Password",
            show="•",
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.pass_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.show_pass_btn = ctk.CTkButton(
            self.pass_frame,
            text="Show",
            width=54,
            height=36,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text"],
            command=self._toggle_password_visibility,
        )
        self.show_pass_btn.pack(side="right")

        self.key_frame = ctk.CTkFrame(ssh_card, fg_color="transparent")
        key_row = ctk.CTkFrame(self.key_frame, fg_color="transparent")
        key_row.pack(fill="x", pady=(0, 8))

        self.key_path_entry = ctk.CTkEntry(
            key_row,
            placeholder_text="Path to private key (id_rsa / id_ed25519)",
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.key_path_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            key_row,
            text="Browse",
            width=68,
            height=36,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text"],
            command=self._browse_key_file,
        ).pack(side="right")

        self.key_pass_entry = ctk.CTkEntry(
            self.key_frame,
            placeholder_text="Key Passphrase (optional)",
            show="•",
            height=36,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.key_pass_entry.pack(fill="x")

        ctk.CTkFrame(ssh_card, fg_color="transparent", height=12).pack()

        opt_card = ctk.CTkFrame(
            self.tab_servers,
            fg_color=PALETTE["card"],
            corner_radius=14,
            border_width=1,
            border_color=PALETTE["border"],
        )
        opt_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            opt_card,
            text="SPEED, ROUTING & SECURITY",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["muted"],
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.fakeip_switch = ctk.CTkSwitch(
            opt_card,
            text="Speed Boost (FakeIP Instant DNS)",
            progress_color=PALETTE["success"],
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=PALETTE["text"],
        )
        self.fakeip_switch.pack(anchor="w", padx=14, pady=5)

        self.killswitch_switch = ctk.CTkSwitch(
            opt_card,
            text="Kill Switch (Block internet on drop - Needs Admin)",
            progress_color=PALETTE["danger"],
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PALETTE["text"],
            command=self._on_killswitch_toggle,
        )
        self.killswitch_switch.pack(anchor="w", padx=14, pady=5)

        self.bypass_switch = ctk.CTkSwitch(
            opt_card,
            text="Bypass Local & Iran Domains",
            progress_color=PALETTE["accent"],
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text"],
        )
        self.bypass_switch.pack(anchor="w", padx=14, pady=5)

        self.bypass_domains_entry = ctk.CTkEntry(
            opt_card,
            placeholder_text=".ir, .local",
            height=32,
            fg_color=PALETTE["bg"],
            border_color=PALETTE["border"],
            text_color=PALETTE["text"],
        )
        self.bypass_domains_entry.pack(fill="x", padx=14, pady=(2, 8))

        self.quic_switch = ctk.CTkSwitch(
            opt_card,
            text="Block QUIC / UDP 443 (Recommended for SSH TUN)",
            progress_color=PALETTE["accent"],
            font=ctk.CTkFont(size=12),
            text_color=PALETTE["text"],
        )
        self.quic_switch.pack(anchor="w", padx=14, pady=5)

        self.reconnect_switch = ctk.CTkSwitch(
            opt_card,
            text="Auto-Reconnect on Drop",
            progress_color=PALETTE["accent"],
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text"],
        )
        self.reconnect_switch.pack(anchor="w", padx=14, pady=5)

        self.tray_switch = ctk.CTkSwitch(
            opt_card,
            text="Minimize to System Tray on Close",
            progress_color=PALETTE["accent"],
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text"],
        )
        self.tray_switch.pack(anchor="w", padx=14, pady=5)

        self.startup_switch = ctk.CTkSwitch(
            opt_card,
            text="Run on Windows Startup",
            progress_color=PALETTE["accent"],
            font=ctk.CTkFont(size=13),
            text_color=PALETTE["text"],
        )
        self.startup_switch.pack(anchor="w", padx=14, pady=(5, 14))

        btn_row = ctk.CTkFrame(self.tab_servers, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, 12))

        ctk.CTkButton(
            btn_row,
            text="Save Settings",
            height=40,
            corner_radius=10,
            fg_color=PALETTE["accent"],
            hover_color=PALETTE["accent_hover"],
            text_color=PALETTE["btn_text"],
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.save_ui_to_config,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            btn_row,
            text="Reset Proxy & FW",
            height=40,
            width=128,
            corner_radius=10,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["danger"],
            text_color=PALETTE["text"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._manual_reset_network,
        ).pack(side="right")

    # ------------------------------------------
    # تب سوم: Logs
    # ------------------------------------------
    def _build_logs_tab(self):
        log_card = ctk.CTkFrame(
            self.tab_logs,
            fg_color=PALETTE["card"],
            corner_radius=14,
            border_width=1,
            border_color=PALETTE["border"],
        )
        log_card.pack(fill="both", expand=True)

        top = ctk.CTkFrame(log_card, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(12, 6))

        ctk.CTkLabel(
            top,
            text="SYSTEM & CORE LOGS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=PALETTE["muted"],
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="Clear",
            width=56,
            height=26,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text"],
            font=ctk.CTkFont(size=11),
            command=self._clear_logs,
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            top,
            text="Copy",
            width=56,
            height=26,
            fg_color=PALETTE["card_alt"],
            hover_color=PALETTE["border"],
            text_color=PALETTE["text"],
            font=ctk.CTkFont(size=11),
            command=self._copy_logs,
        ).pack(side="right")

        self.log_box = ctk.CTkTextbox(
            log_card,
            fg_color=PALETTE["bg"],
            text_color=PALETTE["log_text"],
            font=ctk.CTkFont(family="Consolas", size=11),
            corner_radius=10,
            wrap="word",
            state="disabled",
        )
        self.log_box.pack(fill="both", expand=True, padx=14, pady=(4, 14))

        if self.log_buffer:
            self.log_box.configure(state="normal")
            self.log_box.insert("end", "".join(self.log_buffer))
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

    # ==========================================
    # توابع کمکی UI و پروفایل
    # ==========================================
    def _load_active_profile_to_ui(self):
        active = self.app_data.get("active_profile", "Default Server")
        profiles = self.app_data["profiles"]
        if active not in profiles:
            active = list(profiles.keys())[0]
            self.app_data["active_profile"] = active

        self.profile_menu.configure(values=list(profiles.keys()))
        self.profile_menu.set(active)

        prof = profiles[active]
        self.host_entry.delete(0, "end")
        self.host_entry.insert(0, prof.get("host", ""))

        self.port_entry.delete(0, "end")
        self.port_entry.insert(0, str(prof.get("port", "22")))

        self.user_entry.delete(0, "end")
        self.user_entry.insert(0, prof.get("username", "root"))

        self.pass_entry.delete(0, "end")
        self.pass_entry.insert(0, prof.get("password", ""))

        self.key_path_entry.delete(0, "end")
        self.key_path_entry.insert(0, prof.get("key_path", ""))

        self.key_pass_entry.delete(0, "end")
        self.key_pass_entry.insert(0, prof.get("key_passphrase", ""))

        auth_type = prof.get("auth_type", "Password")
        self.auth_seg.set(auth_type)
        self._toggle_auth_fields(auth_type)

        if self.app_data.get("fakeip_boost", True):
            self.fakeip_switch.select()
        else:
            self.fakeip_switch.deselect()

        if self.app_data.get("kill_switch", False):
            self.killswitch_switch.select()
        else:
            self.killswitch_switch.deselect()

        if self.app_data.get("bypass_iran", True):
            self.bypass_switch.select()
        else:
            self.bypass_switch.deselect()

        self.bypass_domains_entry.delete(0, "end")
        self.bypass_domains_entry.insert(0, self.app_data.get("bypass_domains", ".ir, .local"))

        if self.app_data.get("block_quic", True):
            self.quic_switch.select()
        else:
            self.quic_switch.deselect()

        if self.app_data.get("auto_reconnect", True):
            self.reconnect_switch.select()
        else:
            self.reconnect_switch.deselect()

        if self.app_data.get("minimize_to_tray", True):
            self.tray_switch.select()
        else:
            self.tray_switch.deselect()

        if self.app_data.get("startup_windows", False):
            self.startup_switch.select()
        else:
            self.startup_switch.deselect()

        self._update_dashboard_server_text()

    def _on_killswitch_toggle(self):
        if self.killswitch_switch.get() and not is_admin():
            if messagebox.askyesno(
                "Admin Required",
                "Kill Switch modifies Windows Firewall rules and requires Administrator privileges.\nRestart SyRara as Administrator now?",
            ):
                self.app_data["kill_switch"] = True
                self.save_config()
                self.restart_as_admin()
            else:
                self.killswitch_switch.deselect()

    def _update_dashboard_server_text(self):
        active = self.app_data["active_profile"]
        host = self.app_data["profiles"][active].get("host", "").strip()
        if host:
            self.active_server_label.configure(text=f"Server: {active} ({host})")
        else:
            self.active_server_label.configure(text=f"Server: {active} (Not Configured)")

    def _toggle_auth_fields(self, value):
        self.pass_frame.pack_forget()
        self.key_frame.pack_forget()
        if value == "Password":
            self.pass_frame.pack(fill="x", padx=14)
        else:
            self.key_frame.pack(fill="x", padx=14)

    def _toggle_password_visibility(self):
        if self.pass_entry.cget("show") == "•":
            self.pass_entry.configure(show="")
            self.show_pass_btn.configure(text="Hide")
        else:
            self.pass_entry.configure(show="•")
            self.show_pass_btn.configure(text="Show")

    def _browse_key_file(self):
        path = filedialog.askopenfilename(title="Select SSH Private Key")
        if path:
            self.key_path_entry.delete(0, "end")
            self.key_path_entry.insert(0, path)

    def _on_profile_selected(self, name):
        self.app_data["active_profile"] = name
        self._load_active_profile_to_ui()
        self.save_config()

    def _add_new_profile(self):
        dialog = ctk.CTkInputDialog(text="Enter a name for the new server:", title="New Profile")
        name = dialog.get_input()
        if name and name.strip():
            name = name.strip()
            if name in self.app_data["profiles"]:
                messagebox.showwarning("Duplicate", "A profile with this name already exists.")
                return
            self.app_data["profiles"][name] = {
                "host": "",
                "port": "22",
                "username": "root",
                "auth_type": "Password",
                "password": "",
                "key_path": "",
                "key_passphrase": "",
            }
            self.app_data["active_profile"] = name
            self.save_config()
            self._load_active_profile_to_ui()

    def _delete_current_profile(self):
        if len(self.app_data["profiles"]) <= 1:
            messagebox.showinfo("Info", "At least one server profile is required.")
            return
        active = self.app_data["active_profile"]
        if messagebox.askyesno("Delete Profile", f"Delete '{active}'?"):
            del self.app_data["profiles"][active]
            self.app_data["active_profile"] = list(self.app_data["profiles"].keys())[0]
            self.save_config()
            self._load_active_profile_to_ui()

    def save_ui_to_config(self, silent=False):
        active = self.app_data["active_profile"]
        self.app_data["profiles"][active] = {
            "host": self.host_entry.get().strip(),
            "port": self.port_entry.get().strip() or "22",
            "username": self.user_entry.get().strip() or "root",
            "auth_type": self.auth_seg.get(),
            "password": self.pass_entry.get(),
            "key_path": self.key_path_entry.get().strip(),
            "key_passphrase": self.key_pass_entry.get(),
        }
        self.app_data["mode"] = self.mode_seg.get()
        self.app_data["fakeip_boost"] = bool(self.fakeip_switch.get())
        self.app_data["kill_switch"] = bool(self.killswitch_switch.get())
        self.app_data["bypass_iran"] = bool(self.bypass_switch.get())
        self.app_data["bypass_domains"] = self.bypass_domains_entry.get().strip()
        self.app_data["block_quic"] = bool(self.quic_switch.get())
        self.app_data["auto_reconnect"] = bool(self.reconnect_switch.get())
        self.app_data["minimize_to_tray"] = bool(self.tray_switch.get())

        startup_enabled = bool(self.startup_switch.get())
        if startup_enabled != self.app_data.get("startup_windows", False):
            WindowsSystemManager.set_startup(startup_enabled)
        self.app_data["startup_windows"] = startup_enabled

        self.save_config()
        self._update_dashboard_server_text()
        if not silent:
            self.log("[INFO] Settings saved.")
            messagebox.showinfo("Saved", "Settings saved successfully!")

    def _on_mode_change(self, value):
        self.app_data["mode"] = value
        self.save_config()
        if self.is_connected or self.is_connecting:
            messagebox.showinfo(
                "Mode Changed",
                "Mode changed. Please Disconnect and Connect again to apply the new mode.",
            )

    def _manual_unlock_killswitch(self):
        KillSwitchManager.disable()
        self.kill_switch_triggered = False
        self._show_killswitch_banner(False)
        self.log("[INFO] Kill Switch unlocked manually.")

    def _manual_reset_network(self):
        WindowsSystemManager.set_system_proxy(False)
        self.system_proxy_active = False
        KillSwitchManager.disable()
        self.kill_switch_triggered = False
        self._show_killswitch_banner(False)
        self.log("[INFO] Windows Proxy & Kill Switch Firewall rules have been reset.")
        messagebox.showinfo("Reset Complete", "Windows System Proxy and Firewall rules cleared.")

    def log(self, message: str):
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {message}\n"
        self.log_buffer.append(line)
        if len(self.log_buffer) > 300:
            self.log_buffer = self.log_buffer[-300:]

        def _append():
            try:
                self.log_box.configure(state="normal")
                self.log_box.insert("end", line)
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
            except tk.TclError:
                pass

        self.after(0, _append)

    def _clear_logs(self):
        self.log_buffer.clear()
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _copy_logs(self):
        content = self.log_box.get("1.0", "end")
        self.clipboard_clear()
        self.clipboard_append(content)
        messagebox.showinfo("Copied", "Logs copied to clipboard.")

    # ==========================================
    # تولید کانفیگ پرسرعت sing-box (با FakeIP و IPv6 TUN)
    # ==========================================
    def _generate_singbox_config(self):
        active = self.app_data["active_profile"]
        prof = self.app_data["profiles"][active]
        mode = self.app_data["mode"]
        use_fakeip = self.app_data.get("fakeip_boost", True)

        port_int = int(prof.get("port", "22") or 22)

        ssh_outbound = {
            "type": "ssh",
            "tag": "ssh-out",
            "server": prof["host"],
            "server_port": port_int,
            "user": prof.get("username", "root"),
            "tcp_keep_alive": "15s",
            "tcp_keep_alive_interval": "10s",
            "connect_timeout": "10s",
        }

        if prof.get("auth_type") == "Private Key":
            ssh_outbound["private_key_path"] = prof.get("key_path", "")
            if prof.get("key_passphrase"):
                ssh_outbound["private_key_passphrase"] = prof["key_passphrase"]
        else:
            ssh_outbound["password"] = prof.get("password", "")

        inbounds = [
            {
                "type": "mixed",
                "tag": "mixed-in",
                "listen": "127.0.0.1",
                "listen_port": PROXY_PORT,
            }
        ]

        if mode == "TUN Mode":
            inbounds.append(
                {
                    "type": "tun",
                    "tag": "tun-in",
                    "interface_name": "SyRaraTUN",
                    "address": ["172.19.0.1/30", "fdfe:dcba:9876::1/126"],
                    "mtu": 1500,
                    "stack": "gvisor",
                    "auto_route": True,
                    "strict_route": True,
                }
            )

        bypass_domains = []
        if self.app_data.get("bypass_iran", True):
            raw = self.app_data.get("bypass_domains", ".ir, .local")
            bypass_domains = [d.strip() for d in raw.split(",") if d.strip()]

        dns_servers = [
            {"type": "local", "tag": "dns-local"},
            {
                "type": "tcp",
                "tag": "dns-remote",
                "server": "1.1.1.1",
                "detour": "ssh-out",
            },
        ]
        dns_rules = []
        if bypass_domains:
            dns_rules.append(
                {"domain_suffix": bypass_domains, "action": "route", "server": "dns-local"}
            )

        if use_fakeip:
            dns_servers.append(
                {
                    "type": "fakeip",
                    "tag": "dns-fakeip",
                    "inet4_range": "198.18.0.0/15",
                    "inet6_range": "fc00::/18",
                }
            )
            dns_rules.append(
                {
                    "query_type": ["A", "AAAA"],
                    "action": "route",
                    "server": "dns-fakeip",
                }
            )

        route_rules = [
            {"action": "sniff"},
            {"protocol": "dns", "action": "hijack-dns"},
            {"ip_is_private": True, "action": "route", "outbound": "direct"},
        ]

        if bypass_domains:
            route_rules.append(
                {"domain_suffix": bypass_domains, "action": "route", "outbound": "direct"}
            )

        if self.app_data.get("block_quic", True):
            route_rules.append({"network": "udp", "port": 443, "action": "reject"})

        config = {
            "log": {"level": "info", "timestamp": True},
            "dns": {
                "servers": dns_servers,
                "rules": dns_rules,
                "final": "dns-remote",
                "strategy": "prefer_ipv4",
            },
            "inbounds": inbounds,
            "outbounds": [
                ssh_outbound,
                {"type": "direct", "tag": "direct"},
            ],
            "route": {
                "auto_detect_interface": True,
                "default_domain_resolver": "dns-local",
                "rules": route_rules,
                "final": "ssh-out",
            },
            "experimental": {
                "clash_api": {
                    "external_controller": f"127.0.0.1:{CLASH_API_PORT}"
                }
            },
        }

        with open(RUNTIME_CORE_CONFIG, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

    # ==========================================
    # منطق اتصال، پاکسازی پروسه‌های قفل‌شده و Kill Switch
    # ==========================================
    def restart_as_admin(self):
        if self.is_connected or self.is_connecting:
            self.disconnect()
        try:
            if getattr(sys, "frozen", False):
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, "", BASE_DIR, 1
                )
            else:
                ctypes.windll.shell32.ShellExecuteW(
                    None,
                    "runas",
                    sys.executable,
                    f'"{os.path.abspath(__file__)}"',
                    BASE_DIR,
                    1,
                )
            self.quit_app()
        except Exception as e:
            messagebox.showerror("Error", f"Could not elevate privileges: {e}")

    def toggle_connection(self):
        if self.is_connected or self.is_connecting:
            self.disconnect()
        else:
            self.connect(is_auto_retry=False)

    def _cleanup_orphan_core_if_needed(self):
        if is_port_in_use(PROXY_PORT) or is_port_in_use(CLASH_API_PORT):
            self.log("[INFO] Cleaning up leftover core process...")
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            subprocess.run(
                ["taskkill", "/F", "/IM", "sing-box.exe"],
                capture_output=True,
                creationflags=flags,
                check=False,
            )
            time.sleep(0.5)

    def connect(self, is_auto_retry: bool = False):
        if not is_auto_retry:
            self.save_ui_to_config(silent=True)

        singbox_exe = self.find_singbox_exe()
        if not singbox_exe:
            messagebox.showerror(
                "Core Missing",
                f"sing-box.exe was not found!\nPlease place sing-box.exe inside:\n{BASE_DIR}",
            )
            return

        active = self.app_data["active_profile"]
        prof = self.app_data["profiles"][active]
        host = prof.get("host", "").strip()
        if not host:
            messagebox.showwarning(
                "Missing Server", "Please enter your Server IP/Domain in the Servers tab."
            )
            self.nav_seg.set("Servers")
            self._switch_tab("Servers")
            return

        if prof.get("auth_type") == "Private Key" and not os.path.exists(prof.get("key_path", "")):
            messagebox.showwarning("Missing Key", "Selected Private Key file does not exist.")
            return

        mode = self.app_data["mode"]
        if mode == "TUN Mode" and not is_admin():
            if messagebox.askyesno(
                "Admin Required",
                "TUN Mode requires Administrator privileges on Windows.\nRestart SyRara as Administrator?",
            ):
                self.restart_as_admin()
            return

        if self.app_data.get("kill_switch", False) and not is_admin():
            self.log("[WARN] Kill Switch is enabled, but app is not Admin. Firewall lock disabled.")

        try:
            self.last_resolved_server_ip = socket.gethostbyname(host)
        except Exception:
            self.last_resolved_server_ip = None

        self.is_connecting = True
        self.manual_disconnect = False
        if not is_auto_retry:
            self.total_down = 0
            self.total_up = 0
            self.down_history = deque([0] * 40, maxlen=40)
            self.up_history = deque([0] * 40, maxlen=40)
            self._draw_traffic_graph()

        self._set_ui_state("connecting")
        self.log(f"[INFO] Starting connection to {host}:{prof['port']} ({mode})...")

        threading.Thread(
            target=self._connect_worker, args=(singbox_exe, mode, is_auto_retry), daemon=True
        ).start()

    def _connect_worker(self, singbox_exe, mode, is_auto_retry: bool):
        try:
            self._cleanup_orphan_core_if_needed()
            self._generate_singbox_config()

            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            self.process = subprocess.Popen(
                [singbox_exe, "run", "-c", RUNTIME_CORE_CONFIG],
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=creation_flags,
            )

            threading.Thread(target=self._read_core_logs, daemon=True).start()

            # انتظار هوشمندانه تا آماده شدن واقعی پورت و درایور TUN (تا ۸ ثانیه)
            port_ready = False
            for _ in range(32):
                if self.manual_disconnect or self.is_quitting:
                    return
                if self.process.poll() is not None:
                    self.after(
                        0,
                        lambda: self._on_connect_failed("Core exited unexpectedly. Check Logs.", is_auto_retry),
                    )
                    return
                if is_port_in_use(PROXY_PORT):
                    port_ready = True
                    break
                time.sleep(0.25)

            if not port_ready:
                raise RuntimeError("Local proxy port did not open in time.")

            # فرصت کوتاه برای کامل شدن روتینگ Wintun در حالت TUN
            if mode == "TUN Mode":
                time.sleep(0.6)

            self.log("[INFO] Verifying SSH tunnel handshake...")
            proxies = {
                "http": f"http://127.0.0.1:{PROXY_PORT}",
                "https": f"http://127.0.0.1:{PROXY_PORT}",
            }

            ping_ms = None
            last_err = None
            test_urls = [
                "http://cp.cloudflare.com/generate_204",
                "http://www.gstatic.com/generate_204",
            ]
            for url in test_urls:
                if self.manual_disconnect:
                    return
                try:
                    start_t = time.perf_counter()
                    resp = requests.get(url, proxies=proxies, timeout=10)
                    if resp.status_code in (200, 204):
                        ping_ms = int((time.perf_counter() - start_t) * 1000)
                        break
                except Exception as ex:
                    last_err = ex

            if ping_ms is None:
                raise RuntimeError(str(last_err or "SSH handshake verification failed"))

            if self.manual_disconnect:
                return

            if self.kill_switch_triggered or KillSwitchManager.is_active():
                KillSwitchManager.disable()
                self.kill_switch_triggered = False
                self.after(0, lambda: self._show_killswitch_banner(False))

            if mode == "System Proxy":
                WindowsSystemManager.set_system_proxy(True, "127.0.0.1", PROXY_PORT)
                self.system_proxy_active = True
            else:
                WindowsSystemManager.set_system_proxy(False)
                self.system_proxy_active = False

            self.is_connecting = False
            self.is_connected = True
            self.connection_start_time = time.time()

            self.after(0, lambda: self._on_connect_success(ping_ms, mode))

            threading.Thread(target=self._traffic_ws_worker, daemon=True).start()
            threading.Thread(target=self._fetch_public_ip_worker, daemon=True).start()

        except Exception as e:
            if not self.manual_disconnect:
                self.log(f"[ERROR] Connection test failed: {e}")
                self.after(
                    0,
                    lambda: self._on_connect_failed(
                        "SSH connection failed! Check host/credentials in Logs.", is_auto_retry
                    ),
                )

    def _on_connect_success(self, ping_ms: int, mode: str):
        self._set_ui_state("connected")
        self.ping_btn.configure(text=f"Ping: {ping_ms} ms", text_color=PALETTE["success"])
        icon_state = "tun" if mode == "TUN Mode" else "proxy"
        self._update_app_icons(icon_state)
        self._update_timer_tick()
        self.log(f"[SUCCESS] SyRara connected ({mode})! Latency: {ping_ms} ms")

    def _on_connect_failed(self, reason: str, is_auto_retry: bool):
        preserve_ks = self.kill_switch_triggered
        if is_auto_retry and not self.manual_disconnect and self.app_data.get("auto_reconnect", True):
            # بدون تغییر manual_disconnect پاکسازی موقت انجام بده و ۴ ثانیه بعد دوباره تلاش کن
            self._stop_core_processes_only(keep_killswitch=preserve_ks)
            self.status_label.configure(text="RECONNECTING...", text_color=PALETTE["warning"])
            self.log(f"[WARN] Reconnect retry failed ({reason}). Retrying in 4s...")
            self.after(4000, self._auto_reconnect_trigger)
        else:
            self.disconnect(silent_log=True, keep_killswitch=preserve_ks)
            self.status_label.configure(text="CONNECTION FAILED", text_color=PALETTE["danger"])
            self.log(f"[ERROR] {reason}")

    def _stop_core_processes_only(self, keep_killswitch: bool = False):
        self.is_connected = False
        self.is_connecting = False
        self.connection_start_time = None

        if self.ws_app:
            try:
                self.ws_app.close()
            except Exception:
                pass
            self.ws_app = None

        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=2.0)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None

        if self.system_proxy_active and not keep_killswitch:
            WindowsSystemManager.set_system_proxy(False)
            self.system_proxy_active = False

        if not keep_killswitch and (self.kill_switch_triggered or KillSwitchManager.is_active()):
            KillSwitchManager.disable()
            self.kill_switch_triggered = False
            self.after(0, lambda: self._show_killswitch_banner(False))

    def disconnect(self, silent_log=False, keep_killswitch=False):
        self.manual_disconnect = True
        self._stop_core_processes_only(keep_killswitch=keep_killswitch)

        if not silent_log:
            self.log("[INFO] Disconnected.")

        self.after(0, lambda: self._set_ui_state("disconnected"))
        self._update_app_icons("idle")

    def _set_ui_state(self, state: str):
        if state == "connecting":
            self.status_label.configure(text="CONNECTING...", text_color=PALETTE["warning"])
            self.timer_label.configure(text="")
            self.connect_btn.configure(
                text="CANCEL",
                fg_color=PALETTE["warning"],
                hover_color="#B45309",
                text_color="#FFFFFF",
            )
            self.ip_label.configure(text="IPv4: Checking...")
            self.ping_btn.configure(text="Ping: ...", text_color=PALETTE["muted"])
        elif state == "connected":
            self.status_label.configure(text="CONNECTED", text_color=PALETTE["success"])
            self.connect_btn.configure(
                text="DISCONNECT",
                fg_color=PALETTE["danger"],
                hover_color=PALETTE["danger_hover"],
                text_color="#FFFFFF",
            )
        else:
            self.status_label.configure(text="DISCONNECTED", text_color=PALETTE["muted"])
            self.timer_label.configure(text="")
            self.connect_btn.configure(
                text="CONNECT",
                fg_color=PALETTE["accent"],
                hover_color=PALETTE["accent_hover"],
                text_color=PALETTE["btn_text"],
            )
            self.ip_label.configure(text="IPv4: --.--.--.--")
            self.ping_btn.configure(text="Ping: -- ms", text_color=PALETTE["accent_label"])
            self.dl_speed_label.configure(text="0 B/s")
            self.ul_speed_label.configure(text="0 B/s")

    def _update_timer_tick(self):
        if not self.is_connected or not self.connection_start_time:
            return
        elapsed = int(time.time() - self.connection_start_time)
        hrs, rem = divmod(elapsed, 3600)
        mins, secs = divmod(rem, 60)
        try:
            self.timer_label.configure(text=f"{hrs:02d}:{mins:02d}:{secs:02d}")
        except tk.TclError:
            pass
        self.after(1000, self._update_timer_tick)

    def _read_core_logs(self):
        proc = self.process
        if not proc or not proc.stdout:
            return
        for line in proc.stdout:
            clean = line.strip()
            if clean:
                self.log(f"[CORE] {clean}")

        if not self.manual_disconnect and not self.is_quitting:
            was_connected = self.is_connected
            self.is_connected = False
            self.is_connecting = False
            self.connection_start_time = None

            if was_connected and self.app_data.get("kill_switch", False):
                if is_admin():
                    ok = KillSwitchManager.enable(self.last_resolved_server_ip)
                    if ok:
                        self.kill_switch_triggered = True
                        self.after(0, lambda: self._show_killswitch_banner(True))
                        self.log("[SEC] Kill Switch ENGAGED! Outbound internet blocked until reconnect.")
                elif self.system_proxy_active:
                    self.log("[SEC] Proxy locked on dead port to prevent browser leaks.")
            else:
                if self.system_proxy_active:
                    WindowsSystemManager.set_system_proxy(False)
                    self.system_proxy_active = False

            self.after(0, lambda: self._set_ui_state("disconnected"))
            self._update_app_icons("idle")

            if was_connected and self.app_data.get("auto_reconnect", True):
                self.log("[WARN] Tunnel dropped unexpectedly! Reconnecting in 3s...")
                self.after(3000, self._auto_reconnect_trigger)

    def _auto_reconnect_trigger(self):
        if not self.manual_disconnect and not self.is_connected and not self.is_connecting and not self.is_quitting:
            self.connect(is_auto_retry=True)

    # ==========================================
    # مانیتور زنده ترافیک + نمودار + تست پینگ و IPv4
    # ==========================================
    def _traffic_ws_worker(self):
        url = f"ws://127.0.0.1:{CLASH_API_PORT}/traffic"

        def on_message(ws, message):
            try:
                data = json.loads(message)
                up = int(data.get("up", 0))
                down = int(data.get("down", 0))
                self.total_up += up
                self.total_down += down
                self.down_history.append(down)
                self.up_history.append(up)
                self.after(0, lambda: self._update_traffic_ui(down, up))
            except Exception:
                pass

        while self.is_connected and not self.manual_disconnect:
            try:
                self.ws_app = websocket.WebSocketApp(url, on_message=on_message)
                self.ws_app.run_forever()
            except Exception:
                pass
            if self.is_connected and not self.manual_disconnect:
                time.sleep(1)

    def _update_traffic_ui(self, down: int, up: int):
        if not self.is_connected:
            return
        try:
            self.dl_speed_label.configure(text=format_speed(down))
            self.ul_speed_label.configure(text=format_speed(up))
            self.session_total_label.configure(
                text=f"Total: ↓ {format_bytes(self.total_down)}  |  ↑ {format_bytes(self.total_up)}"
            )
            self._draw_traffic_graph()
        except tk.TclError:
            pass

    def _draw_traffic_graph(self):
        c = self.graph_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 20 or h < 20:
            return

        grid_color = PALETTE["grid"]
        ul_color = PALETTE["upload"]
        dl_color = PALETTE["download"]

        for frac in (0.25, 0.5, 0.75):
            y = int(h * frac)
            c.create_line(0, y, w, y, fill=grid_color, dash=(2, 4))

        max_val = max(max(self.down_history), max(self.up_history), 10240)
        n = len(self.down_history)
        step_x = w / max(n - 1, 1)

        def build_points(series):
            pts = []
            for i, val in enumerate(series):
                x = i * step_x
                y = h - 6 - ((val / max_val) * (h - 14))
                pts.extend([x, y])
            return pts

        dl_pts = build_points(self.down_history)
        ul_pts = build_points(self.up_history)

        if len(ul_pts) >= 4:
            c.create_line(*ul_pts, fill=ul_color, width=2, smooth=True)
        if len(dl_pts) >= 4:
            c.create_line(*dl_pts, fill=dl_color, width=2.2, smooth=True)

    def _fetch_public_ip_worker(self):
        proxies = {
            "http": f"http://127.0.0.1:{PROXY_PORT}",
            "https": f"http://127.0.0.1:{PROXY_PORT}",
        }
        ipv4 = ""
        try:
            r = requests.get("https://api.ipify.org", proxies=proxies, timeout=8)
            ipv4 = r.text.strip()
        except Exception:
            pass

        if ipv4:
            try:
                r = requests.get(f"https://ipwho.is/{ipv4}", proxies=proxies, timeout=8)
                info = r.json()
                if info.get("success"):
                    country = info.get("country", "")
                    if country:
                        self.after(0, lambda: self.ip_label.configure(text=f"IPv4: {ipv4} • {country}"))
                        return
            except Exception:
                pass
            self.after(0, lambda: self.ip_label.configure(text=f"IPv4: {ipv4}"))
            return

        try:
            r = requests.get("https://ipwho.is/", proxies=proxies, timeout=8)
            info = r.json()
            if info.get("success"):
                ip = info.get("ip", "")
                country = info.get("country", "")
                self.after(0, lambda: self.ip_label.configure(text=f"IPv4: {ip} • {country}"))
                return
        except Exception:
            pass
        self.after(0, lambda: self.ip_label.configure(text="IPv4: Connected"))

    def trigger_ping_test(self):
        if not self.is_connected:
            return
        self.ping_btn.configure(text="Ping: ...", text_color=PALETTE["muted"])

        def _worker():
            proxies = {
                "http": f"http://127.0.0.1:{PROXY_PORT}",
                "https": f"http://127.0.0.1:{PROXY_PORT}",
            }
            try:
                t0 = time.perf_counter()
                requests.get("http://cp.cloudflare.com/generate_204", proxies=proxies, timeout=6)
                ms = int((time.perf_counter() - t0) * 1000)
                color = PALETTE["success"] if ms < 350 else PALETTE["warning"]
                self.after(0, lambda: self.ping_btn.configure(text=f"Ping: {ms} ms", text_color=color))
            except Exception:
                self.after(0, lambda: self.ping_btn.configure(text="Ping: Timeout", text_color=PALETTE["danger"]))

        threading.Thread(target=_worker, daemon=True).start()

    # ==========================================
    # رسم آیکون ترمینال و قفل با تغییر رنگ ۳ حالته
    # ==========================================
    def _create_terminal_lock_icon(self, state: str = "idle"):
        # state: "idle" (قطع)، "proxy" (طلایی)، "tun" (سبز زمردی)
        if state == "proxy":
            ring_color = "#F5BD1F"
            lock_color = "#F5BD1F"
            bg_color = "#081430"
        elif state == "tun":
            ring_color = "#10B981"
            lock_color = "#10B981"
            bg_color = "#061C1B"
        else:
            ring_color = "#64748B"
            lock_color = "#94A3B8"
            bg_color = "#0B1324"

        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        # بدنه گرد بیرونی آیکون
        d.rounded_rectangle((2, 2, 61, 61), radius=15, fill=bg_color, outline=ring_color, width=3)

        # کادر سفید ترمینال
        d.rounded_rectangle((10, 12, 46, 42), radius=5, fill="#081430", outline="#F8FAFC", width=3)

        # علامت > و _
        d.line((16, 21, 22, 26), fill="#F8FAFC", width=3)
        d.line((22, 26, 16, 31), fill="#F8FAFC", width=3)
        d.line((25, 31, 32, 31), fill=lock_color, width=3)

        # پس‌زمینه جداکننده قفل
        d.rounded_rectangle((33, 29, 55, 52), radius=5, fill=bg_color)

        # حلقه قفل
        d.arc((37, 21, 51, 35), start=180, end=0, fill="#E2E8F0", width=3)
        d.line((37, 28, 37, 33), fill="#E2E8F0", width=3)
        d.line((51, 28, 51, 33), fill="#E2E8F0", width=3)

        # بدنه قفل (تغییر رنگ در حالت‌های مختلف)
        d.rounded_rectangle((35, 32, 53, 50), radius=4, fill=lock_color)

        # سوراخ کلید
        d.ellipse((42, 37, 46, 41), fill="#081430")
        d.rectangle((43, 40, 45, 45), fill="#081430")

        return img

    def _init_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Show SyRara", self._show_window, default=True),
            pystray.MenuItem("Disconnect", lambda: self.after(0, self.disconnect)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", lambda: self.after(0, self.quit_app)),
        )
        self.tray_icon = pystray.Icon(
            "SyRara",
            self._create_terminal_lock_icon("idle"),
            "SyRara - Disconnected",
            menu,
        )
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _sync_icons_to_current_state(self):
        if self.is_connected:
            mode = self.app_data.get("mode", "System Proxy")
            self._update_app_icons("tun" if mode == "TUN Mode" else "proxy")
        else:
            self._update_app_icons("idle")

    def _update_app_icons(self, state: str):
        img = self._create_terminal_lock_icon(state)

        # ۱. به‌روزرسانی آیکون کنار ساعت ویندوز
        if self.tray_icon:
            try:
                self.tray_icon.icon = img
                if state == "proxy":
                    self.tray_icon.title = "SyRara - System Proxy Active"
                elif state == "tun":
                    self.tray_icon.title = "SyRara - TUN Mode Active"
                else:
                    self.tray_icon.title = "SyRara - Disconnected"
            except Exception:
                pass

        # ۲. به‌روزرسانی آیکون پنجره و Taskbar ویندوز
        def _set_win_icon():
            try:
                self._win_icon_photo = ImageTk.PhotoImage(img)
                self.iconphoto(True, self._win_icon_photo)
            except Exception:
                pass

        self.after(0, _set_win_icon)

    def _show_window(self, icon=None, item=None):
        def _restore():
            self.deiconify()
            self.overrideredirect(True)
            self.attributes("-transparentcolor", self.transparent_key)
            self.lift()
            self.after(15, self._apply_appwindow)
            self.after(50, self._sync_icons_to_current_state)

        self.after(0, _restore)

    def on_window_close(self):
        if self.app_data.get("minimize_to_tray", True):
            self.withdraw()
        else:
            self.quit_app()

    def emergency_cleanup(self):
        if self.process:
            try:
                self.process.kill()
            except Exception:
                pass
        if self.system_proxy_active:
            WindowsSystemManager.set_system_proxy(False)
        if self.kill_switch_triggered:
            KillSwitchManager.disable()

    def quit_app(self):
        self.is_quitting = True
        self.disconnect(silent_log=True, keep_killswitch=False)
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
        self.destroy()
        sys.exit(0)


if __name__ == "__main__":
    app = SyRaraApp()
    app.mainloop()