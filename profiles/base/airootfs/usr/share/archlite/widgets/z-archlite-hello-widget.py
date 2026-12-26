#!/usr/bin/env python3
import gettext
import json
import locale
import os
import re
import shlex
import shutil
import subprocess
import threading
import urllib.parse
import urllib.request
import webbrowser
from typing import Any

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Graphene", "1.0")
from gi.repository import Gtk, Adw, GLib, Pango, Gdk, Graphene  # type: ignore # pylint: disable=import-error

APP_NAME = "archlite-hello"
LOCALE_DIR = os.path.abspath("/usr/share/locale")
try:
    locale.setlocale(locale.LC_ALL, "")
    locale.bindtextdomain(APP_NAME, LOCALE_DIR)
    gettext.bindtextdomain(APP_NAME, LOCALE_DIR)
    gettext.textdomain(APP_NAME)
except Exception:
    pass
_ = gettext.gettext

# Injected at runtime by archlite-center
sudo_manager: Any = None
translate_dialog: Any = None

HELLO_ICONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hello-icons")
COMPACT_BREAKPOINT = 760
EXPERIMENTAL_MARKERS = ("(beta)", "(alpha)", "(experimental)")
LOGO_BASE_SIZE = 80.0
LOGO_HOVER_SIZE = 88.0
LOGO_PRESS_SIZE = 72.0
LOGO_SHELL_SIZE = 100
LOGO_EASING = 0.20

QUICK_LINKS = [
    {
        "label": "Source Code",
        "description": "Browse and contribute to ArchLite on GitHub",
        "icon": "application-x-addon-symbolic",
        "url": "https://github.com/git2320/archlite",
    },
    {
        "label": "Chaotic-AUR",
        "description": "Prebuilt popular AUR packages repository",
        "icon": "system-software-install-symbolic",
        "url": "https://aur.chaotic.cx",
    },
    {
        "label": "Report a Bug",
        "description": "Help us improve by reporting issues",
        "icon": "dialog-warning-symbolic",
        "url": "https://github.com/git2320/archlite/issues/new",
    },
    {
        "label": "Arch Wiki",
        "description": "Official documentation for Arch-based systems",
        "icon": "help-browser-symbolic",
        "url": "https://wiki.archlinux.org",
    },
]

# Verified catalog spanning Official Arch repos, Chaotic-AUR/AUR, and Wi-Fi drivers.
# source: "official" | "chaotic" | "aur"
# category: "app" | "driver"
APP_CATALOG = [
    # --- Official Arch Repos (core / extra) ---
    {"name": "VLC Media Player", "description": "Play almost any video or audio format", "icon_name": "vlc", "package": "vlc", "source": "official", "category": "app"},
    {"name": "GIMP", "description": "Powerful open-source image editor", "icon_name": "gimp", "package": "gimp", "source": "official", "category": "app"},
    {"name": "LibreOffice Fresh", "description": "Full office suite (Writer, Calc, Impress)", "icon_name": "libreoffice-writer", "package": "libreoffice-fresh", "source": "official", "category": "app"},
    {"name": "OBS Studio", "description": "Screen recording and live streaming", "icon_name": "com.obsproject.Studio", "package": "obs-studio", "source": "official", "category": "app"},
    {"name": "Code - OSS", "description": "Open-source Visual Studio Code editor", "icon_name": "com.visualstudio.code.oss", "package": "code", "source": "official", "category": "app"},
    {"name": "Discord", "description": "Voice, video, and text chat platform", "icon_name": "discord", "package": "discord", "source": "official", "category": "app"},
    {"name": "Telegram Desktop", "description": "Fast, synced desktop messenger", "icon_name": "telegram", "package": "telegram-desktop", "source": "official", "category": "app"},
    {"name": "mpv", "description": "Lightweight hardware-accelerated media player", "icon_name": "mpv", "package": "mpv", "source": "official", "category": "app"},
    {"name": "Krita", "description": "Digital painting and illustration studio", "icon_name": "krita", "package": "krita", "source": "official", "category": "app"},
    {"name": "Blender", "description": "3D modeling, animation, and rendering suite", "icon_name": "blender", "package": "blender", "source": "official", "category": "app"},
    {"name": "Audacity", "description": "Multi-track audio editor and recorder", "icon_name": "audacity", "package": "audacity", "source": "official", "category": "app"},
    {"name": "qBittorrent", "description": "Clean open-source BitTorrent client", "icon_name": "qbittorrent", "package": "qbittorrent", "source": "official", "category": "app"},
    {"name": "Flameshot", "description": "Powerful screenshot & annotation tool", "icon_name": "flameshot", "package": "flameshot", "source": "official", "category": "app"},
    {"name": "Bitwarden", "description": "Open-source password manager", "icon_name": "bitwarden", "package": "bitwarden", "source": "official", "category": "app"},
    {"name": "Lutris", "description": "Open gaming platform for Linux & Wine", "icon_name": "lutris", "package": "lutris", "source": "official", "category": "app"},
    {"name": "Wine", "description": "Compatibility layer for Windows apps", "icon_name": "wine", "package": "wine", "source": "official", "category": "app"},
    {"name": "Steam", "description": "Gaming platform (requires [multilib])", "icon_file": "steam.png", "icon_name": "applications-games-symbolic", "package": "steam", "source": "official", "category": "app"},
    {"name": "BleachBit", "description": "Clean caches and temporary system files", "icon_name": "bleachbit", "package": "bleachbit", "source": "official", "category": "app"},
    {"name": "Timeshift", "description": "Simple system restore and backup snapshots", "icon_name": "timeshift", "package": "timeshift", "source": "official", "category": "app"},

    # --- Chaotic-AUR / AUR Popular Apps ---
    {"name": "Brave Browser", "description": "Privacy-focused Chromium browser", "icon_name": "brave-desktop", "package": "brave-bin", "source": "chaotic", "category": "app", "new": True},
    {"name": "Visual Studio Code", "description": "Official Microsoft VS Code binary build", "icon_name": "visual-studio-code", "package": "visual-studio-code-bin", "source": "chaotic", "category": "app", "new": True},
    {"name": "Google Chrome", "description": "Google Chrome stable desktop browser", "icon_name": "google-chrome", "package": "google-chrome", "source": "chaotic", "category": "app"},
    {"name": "ONLYOFFICE", "description": "Modern MS Office–compatible suite", "icon_name": "onlyoffice-desktopeditors", "package": "onlyoffice-bin", "source": "chaotic", "category": "app"},
    {"name": "Spotify", "description": "Desktop music streaming client", "icon_name": "spotify-client", "package": "spotify", "source": "chaotic", "category": "app"},
    {"name": "Heroic Games", "description": "Epic, GOG, and Amazon Games launcher", "icon_name": "heroic", "package": "heroic-games-launcher-bin", "source": "chaotic", "category": "app"},
    {"name": "LocalSend", "description": "Cross-platform LAN AirDrop alternative", "icon_name": "localsend_app", "package": "localsend-bin", "source": "chaotic", "category": "app"},
    {"name": "Bottles", "description": "Manage Windows prefixes easily", "icon_name": "com.usebottles.bottles", "package": "bottles", "source": "chaotic", "category": "app"},
    {"name": "Pamac GUI", "description": "Graphical Arch & AUR package manager", "icon_name": "system-software-install", "package": "pamac-aur", "source": "aur", "category": "app"},
    {"name": "yay (AUR Helper)", "description": "Fast Go-based AUR helper (prebuilt)", "icon_name": "utilities-terminal-symbolic", "package": "yay-bin", "source": "chaotic", "category": "app"},
    {"name": "paru (AUR Helper)", "description": "Feature-rich Rust AUR helper (prebuilt)", "icon_name": "utilities-terminal-symbolic", "package": "paru-bin", "source": "chaotic", "category": "app"},

    # --- Wi-Fi & Hardware Drivers (Realtek, MediaTek, Qualcomm, Broadcom, Marvell) ---
    {"name": "Realtek Firmware", "description": "Official firmware for Realtek Wi-Fi & BT", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-realtek", "source": "official", "category": "driver"},
    {"name": "MediaTek Firmware", "description": "Official firmware for MediaTek & Ralink Wi-Fi", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-mediatek", "source": "official", "category": "driver"},
    {"name": "Qualcomm Atheros FW", "description": "Official firmware for Qualcomm Atheros Wi-Fi/BT", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-atheros", "source": "official", "category": "driver"},
    {"name": "Qualcomm SoC FW", "description": "Official firmware for Qualcomm SoCs & Wi-Fi", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-qcom", "source": "official", "category": "driver"},
    {"name": "Broadcom Firmware", "description": "Official firmware for Broadcom & Cypress Wi-Fi", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-broadcom", "source": "official", "category": "driver"},
    {"name": "Marvell Firmware", "description": "Official firmware for Marvell Wi-Fi adapters", "icon_name": "network-wireless-symbolic", "package": "linux-firmware-marvell", "source": "official", "category": "driver"},
    {"name": "Broadcom WL DKMS", "description": "Proprietary BCM43xx Wi-Fi driver (DKMS)", "icon_name": "network-wireless-symbolic", "package": "broadcom-wl-dkms", "source": "official", "category": "driver"},
    {"name": "iwd Wi-Fi Backend", "description": "Modern Intel/Linux wireless daemon", "icon_name": "network-wireless-symbolic", "package": "iwd", "source": "official", "category": "driver"},
    {"name": "Realtek rtw89 DKMS", "description": "Wi-Fi 6/6E: RTL8851B/8852A/B/C/8922A (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtw89-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek rtw88 DKMS", "description": "RTL8821C/8822B/8822C/8723D/8812A (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtw88-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek 8188EU DKMS", "description": "USB Wi-Fi RTL8188EU / 0bda:8179 (AUR)", "icon_name": "network-wireless-symbolic", "package": "8188eu-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek 8821CE DKMS", "description": "PCIe Wi-Fi RTL8821CE driver (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtl8821ce-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek 8821CU DKMS", "description": "USB Wi-Fi RTL8821CU/8811CU driver (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtl8821cu-morrownr-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek 88x2BU DKMS", "description": "USB Wi-Fi RTL8812BU/8822BU driver (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtl88x2bu-dkms-git", "source": "aur", "category": "driver"},
    {"name": "Realtek 8812AU DKMS", "description": "USB Wi-Fi RTL8812AU/8821AU driver (AUR)", "icon_name": "network-wireless-symbolic", "package": "rtl8812au-dkms-git", "source": "aur", "category": "driver"},
]

FILTER_TABS = [
    ("all", "All"),
    ("official", "Official"),
    ("chaotic", "Chaotic-AUR"),
    ("aur", "AUR"),
    ("driver", "Wi-Fi Drivers"),
]

_CSS = """
.archlite-new-section {
    background-color: alpha(@accent_bg_color, 0.08);
    border: 1px solid alpha(@accent_bg_color, 0.30);
    border-radius: 14px;
    padding: 10px;
}
.archlite-new-card {
    border: 1px solid alpha(@accent_bg_color, 0.45);
}
.archlite-repo-banner {
    background-color: alpha(@accent_bg_color, 0.10);
    border: 1px solid alpha(@accent_bg_color, 0.35);
    border-radius: 12px;
    padding: 10px 14px;
}
.archlite-repo-banner-ok {
    background-color: alpha(#2ecc71, 0.10);
    border: 1px solid alpha(#2ecc71, 0.35);
    border-radius: 12px;
    padding: 8px 14px;
}
.archlite-app-grid > flowboxchild {
    border-radius: 12px;
    padding: 0;
}
.archlite-app-card {
    border-radius: 12px;
}
.archlite-new-badge {
    background-color: @accent_bg_color;
    color: @accent_fg_color;
    border-radius: 9999px;
    padding: 1px 9px;
    font-size: 0.68em;
    font-weight: 800;
}
.archlite-src-badge {
    border-radius: 6px;
    padding: 1px 6px;
    font-size: 0.66em;
    font-weight: 700;
}
.archlite-src-official {
    background-color: alpha(#3498db, 0.20);
    color: #5dade2;
}
.archlite-src-chaotic {
    background-color: alpha(#9b59b6, 0.22);
    color: #c39bd3;
}
.archlite-src-aur {
    background-color: alpha(#e67e22, 0.22);
    color: #f0b27a;
}
.archlite-src-driver {
    background-color: alpha(#2ecc71, 0.20);
    color: #58d68d;
}
.archlite-card-action {
    border-radius: 9999px;
    padding-left: 14px;
    padding-right: 14px;
}
.archlite-filter-pill {
    border-radius: 9999px;
    padding: 4px 12px;
    font-size: 0.85em;
}
"""
_CSS_LOADED = False


def _ensure_css():
    global _CSS_LOADED
    if _CSS_LOADED:
        return
    display = Gdk.Display.get_default()
    if display is None:
        return
    provider = Gtk.CssProvider()
    if hasattr(provider, "load_from_string"):
        provider.load_from_string(_CSS)
    else:
        provider.load_from_data(_CSS.encode("utf-8"))
    Gtk.StyleContext.add_provider_for_display(
        display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )
    _CSS_LOADED = True


def _is_experimental(app):
    name = app.get("name", "").lower()
    return any(marker in name for marker in EXPERIMENTAL_MARKERS)


def _get_installed_packages():
    try:
        result = subprocess.run(["pacman", "-Qq"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            return set(result.stdout.split())
    except Exception:
        pass
    return set()


def _is_chaotic_enabled():
    try:
        with open("/etc/pacman.conf", "r", encoding="utf-8", errors="ignore") as f:
            return bool(re.search(r"^\[chaotic-aur\]", f.read(), re.MULTILINE))
    except Exception:
        return False


def _find_aur_helper():
    for helper in ("yay", "paru"):
        path = shutil.which(helper)
        if path:
            return path
    return None


def _pkg_in_sync_db(pkg):
    try:
        r = subprocess.run(["pacman", "-Si", pkg], capture_output=True, text=True, timeout=8)
        return r.returncode == 0
    except Exception:
        return False


def _find_terminal():
    for term in ("xfce4-terminal", "gnome-terminal", "konsole", "xterm"):
        p = shutil.which(term)
        if p:
            return term, p
    return None, None


class _ScaleBin(Gtk.Widget):
    def __init__(self):
        super().__init__()
        self._child = None
        self._scale = 1.0

    def set_child(self, child):
        if child is self._child:
            return
        if self._child is not None:
            self._child.unparent()
        self._child = child
        if child is not None:
            child.set_parent(self)

    def set_scale(self, scale):
        if scale != self._scale:
            self._scale = scale
            self.queue_draw()

    def do_measure(self, orientation, for_size):
        if self._child is None:
            return (0, 0, -1, -1)
        return self._child.measure(orientation, for_size)

    def do_size_allocate(self, width, height, baseline):
        if self._child is not None:
            self._child.allocate(width, height, baseline, None)

    def do_snapshot(self, snapshot):
        if self._child is None:
            return
        if self._scale == 1.0:
            self.snapshot_child(self._child, snapshot)
            return
        cx = self.get_width() * 0.5
        cy = self.get_height() * 0.5
        snapshot.save()
        snapshot.translate(Graphene.Point().init(cx, cy))
        snapshot.scale(self._scale, self._scale)
        snapshot.translate(Graphene.Point().init(-cx, -cy))
        self.snapshot_child(self._child, snapshot)
        snapshot.restore()

    def do_dispose(self):
        if self._child is not None:
            self._child.unparent()
            self._child = None
        Gtk.Widget.do_dispose(self)


class ArchLiteHelloWidget(Gtk.Box):
    def __init__(self, hide_sidebar=False, window=None, **kwargs):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.widgetname = "ArchLite Home & Apps"
        self.widgeticon = "/usr/share/icons/archlite-hello.png"
        self.widget_id = "archlite_hello"
        self.set_margin_top(16)
        self.set_margin_bottom(24)
        self.set_margin_start(24)
        self.set_margin_end(24)
        self.window = window
        self.hide_sidebar = hide_sidebar
        self.user_password = None
        self._download_buttons = {}
        self._spinner_map = {}
        self._left_grids = []
        self._is_compact = False
        self._fade_anim = None
        self._relayout_pending = False
        self._map_handler_id = 0
        self._logo_shell = None
        self._logo_image = None
        self._logo_size = LOGO_BASE_SIZE
        self._logo_target_size = LOGO_BASE_SIZE
        self._logo_hovered = False
        self._logo_pressed = False
        self._logo_tick_id = 0
        self._active_filter = "all"
        self._search_text = ""
        self._aur_results = []
        self._aur_searching = False
        self._filter_buttons = {}
        _ensure_css()
        self._setup_ui()

    def _setup_ui(self):
        breakpoint_bin = Adw.BreakpointBin()
        breakpoint_bin.set_size_request(360, 360)
        breakpoint_bin.set_vexpand(True)
        self._breakpoint_bin = breakpoint_bin

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_vexpand(True)

        clamp = Adw.Clamp()
        clamp.set_maximum_size(1200)
        clamp.set_tightening_threshold(900)

        scroll_content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)

        # Hero header
        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.set_halign(Gtk.Align.CENTER)
        hero.set_margin_top(4)
        hero.set_margin_bottom(4)

        logo_path = os.path.join(HELLO_ICONS_DIR, "archlite-logo.png")
        if os.path.exists(logo_path):
            welcome_icon = Gtk.Image.new_from_file(logo_path)
        else:
            welcome_icon = Gtk.Image.new_from_icon_name("start-here-symbolic")
        welcome_icon.set_pixel_size(int(LOGO_BASE_SIZE))
        welcome_icon.set_halign(Gtk.Align.CENTER)
        welcome_icon.set_valign(Gtk.Align.CENTER)

        logo_shell = Gtk.Overlay()
        logo_shell.set_halign(Gtk.Align.CENTER)
        logo_shell.set_valign(Gtk.Align.CENTER)
        logo_shell.set_size_request(LOGO_SHELL_SIZE, LOGO_SHELL_SIZE)
        logo_shell.set_child(welcome_icon)
        self._setup_logo_interaction(logo_shell, welcome_icon)
        hero.append(logo_shell)

        title = Gtk.Label(label=_("Welcome to ArchLite"))
        title.add_css_class("title-1")
        hero.append(title)

        subtitle = Gtk.Label(label=_("Official, Chaotic-AUR, AUR apps & Wi-Fi drivers"))
        subtitle.add_css_class("dim-label")
        hero.append(subtitle)
        scroll_content.append(hero)

        # Chaotic-AUR Status Banner
        self._repo_banner_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self._rebuild_repo_banner()
        scroll_content.append(self._repo_banner_box)

        # Search + Live AUR query bar
        search_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self._search_entry = Gtk.SearchEntry()
        self._search_entry.set_placeholder_text(_("Filter apps/drivers or type a package to search AUR…"))
        self._search_entry.set_hexpand(True)
        self._search_entry.connect("search-changed", self._on_search_changed)
        self._search_entry.connect("activate", lambda e: self._on_aur_search_clicked(None))
        search_row.append(self._search_entry)

        self._aur_spinner = Gtk.Spinner()
        self._aur_spinner.set_visible(False)
        search_row.append(self._aur_spinner)

        self._aur_search_btn = Gtk.Button(label=_("Search AUR"))
        self._aur_search_btn.add_css_class("suggested-action")
        self._aur_search_btn.add_css_class("archlite-card-action")
        self._aur_search_btn.connect("clicked", self._on_aur_search_clicked)
        search_row.append(self._aur_search_btn)
        scroll_content.append(search_row)

        # Filter pills
        filter_scroll = Gtk.ScrolledWindow()
        filter_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.NEVER)
        filter_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for fid, flabel in FILTER_TABS:
            btn = Gtk.ToggleButton(label=_(flabel))
            btn.add_css_class("archlite-filter-pill")
            btn.set_active(fid == self._active_filter)
            btn.connect("toggled", self._on_filter_toggled, fid)
            filter_row.append(btn)
            self._filter_buttons[fid] = btn
        filter_scroll.set_child(filter_row)
        scroll_content.append(filter_scroll)

        # Responsive body
        self._body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        self._body.set_valign(Gtk.Align.START)

        self._left_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self._left_col.set_hexpand(True)
        self._left_col.set_valign(Gtk.Align.START)
        self._right_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self._right_col.set_size_request(290, -1)
        self._right_col.set_valign(Gtk.Align.START)
        self._right_col.set_hexpand(False)

        self._sections_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self._new_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self._links_container = self._build_quick_links()

        self._scale_bin = _ScaleBin()
        self._scale_bin.set_child(self._body)
        scroll_content.append(self._scale_bin)

        footer = Gtk.Label(label=_("Thank you for choosing ArchLite ❤️"))
        footer.add_css_class("dim-label")
        footer.set_halign(Gtk.Align.CENTER)
        footer.set_margin_top(16)
        footer.set_margin_bottom(8)
        scroll_content.append(footer)

        clamp.set_child(scroll_content)
        scrolled.set_child(clamp)
        breakpoint_bin.set_child(scrolled)

        compact = Adw.Breakpoint.new(
            Adw.BreakpointCondition.parse(f"max-width: {COMPACT_BREAKPOINT}px")
        )
        breakpoint_bin.add_breakpoint(compact)
        breakpoint_bin.connect("notify::current-breakpoint", self._on_breakpoint_changed)

        self.append(breakpoint_bin)
        self._layout_compact = None
        self._apply_layout()
        self._rebuild_app_sections()

    def _rebuild_repo_banner(self):
        child = self._repo_banner_box.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self._repo_banner_box.remove(child)
            child = nxt

        chaotic_on = _is_chaotic_enabled()
        aur_helper = _find_aur_helper()

        banner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        banner.set_valign(Gtk.Align.CENTER)
        if chaotic_on:
            banner.add_css_class("archlite-repo-banner-ok")
            icon = Gtk.Image.new_from_icon_name("emblem-ok-symbolic")
            banner.append(icon)
            helper_txt = f"AUR helper: {os.path.basename(aur_helper)}" if aur_helper else "no AUR helper (install yay-bin below)"
            lbl = Gtk.Label(label=f"Chaotic-AUR enabled · {helper_txt}")
            lbl.set_halign(Gtk.Align.START)
            lbl.set_hexpand(True)
            lbl.set_wrap(True)
            banner.append(lbl)
        else:
            banner.add_css_class("archlite-repo-banner")
            icon = Gtk.Image.new_from_icon_name("system-software-install-symbolic")
            banner.append(icon)
            tbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            tbox.set_hexpand(True)
            t1 = Gtk.Label(label=_("Enable Chaotic-AUR for fast prebuilt AUR apps"))
            t1.add_css_class("heading")
            t1.set_halign(Gtk.Align.START)
            t2 = Gtk.Label(label=_("Installs Brave, VS Code, Spotify, Wi-Fi DKMS helpers & yay without compiling"))
            t2.add_css_class("dim-label")
            t2.add_css_class("caption")
            t2.set_halign(Gtk.Align.START)
            t2.set_wrap(True)
            tbox.append(t1)
            tbox.append(t2)
            banner.append(tbox)

            btn = Gtk.Button(label=_("Enable Chaotic-AUR"))
            btn.add_css_class("suggested-action")
            btn.add_css_class("archlite-card-action")
            btn.connect("clicked", self._on_enable_chaotic_clicked)
            banner.append(btn)

        self._repo_banner_box.append(banner)

    def _on_enable_chaotic_clicked(self, button):
        script = "/usr/local/bin/archlite-enable-chaotic-aur"
        if not os.path.exists(script):
            self._show_message(_("Script Missing"), _("archlite-enable-chaotic-aur was not found in /usr/local/bin."))
            return

        if not self.user_password or not sudo_manager.user_password:
            self.user_password = None
            self._prompt_password(
                lambda: self._start_enable_chaotic(button),
                _("Enter your password to enable Chaotic-AUR and install yay."),
            )
        else:
            self._start_enable_chaotic(button)

    def _start_enable_chaotic(self, button):
        button.set_sensitive(False)
        button.set_label(_("Enabling…"))

        def worker():
            ok = False
            out = ""
            try:
                sudo_manager.start_privileged_session()
                env = sudo_manager.get_env()
                proc = subprocess.Popen(
                    [sudo_manager.wrapper_path, "/usr/local/bin/archlite-enable-chaotic-aur", "--install-yay"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                )
                assert proc.stdout is not None
                out = proc.stdout.read()
                proc.stdout.close()
                ok = proc.wait() == 0
            except Exception as e:
                out = str(e)
            finally:
                sudo_manager.stop_privileged_session()
            GLib.idle_add(self._finish_enable_chaotic, ok, out, button)

        threading.Thread(target=worker, daemon=True).start()

    def _finish_enable_chaotic(self, ok, out, button):
        self._rebuild_repo_banner()
        self._rebuild_app_sections()
        if ok:
            self._show_message(_("Chaotic-AUR Ready"), _("Chaotic-AUR has been enabled and databases refreshed."))
        else:
            button.set_sensitive(True)
            button.set_label(_("Retry"))
            self._show_error_dialog(_("Chaotic-AUR Setup Failed"), out.strip() or _("Unknown error"))
        return False

    # Search & Filter

    def _on_search_changed(self, entry):
        self._search_text = entry.get_text().strip().lower()
        self._rebuild_app_sections()

    def _on_filter_toggled(self, button, fid):
        if button.get_active():
            self._active_filter = fid
            for other_id, other_btn in self._filter_buttons.items():
                if other_id != fid and other_btn.get_active():
                    other_btn.set_active(False)
            self._rebuild_app_sections()
        elif self._active_filter == fid:
            button.set_active(True)

    def _on_aur_search_clicked(self, button):
        query = self._search_entry.get_text().strip()
        if len(query) < 2:
            self._show_message(_("Search Too Short"), _("Enter at least 2 characters to search the AUR."))
            return
        if self._aur_searching:
            return
        self._aur_searching = True
        self._aur_search_btn.set_sensitive(False)
        self._aur_spinner.set_visible(True)
        self._aur_spinner.start()

        def worker():
            results = []
            err = ""
            try:
                encoded = urllib.parse.quote(query)
                url = f"https://aur.archlinux.org/rpc/v5/search/{encoded}"
                req = urllib.request.Request(url, headers={"User-Agent": "ArchLiteCenter/1.0"})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))
                raw = data.get("results", [])
                raw.sort(key=lambda x: x.get("NumVotes", 0), reverse=True)
                for item in raw[:12]:
                    pkg = item.get("Name", "")
                    ver = item.get("Version", "")
                    votes = item.get("NumVotes", 0)
                    desc = item.get("Description") or "AUR package"
                    results.append({
                        "name": f"{pkg} ({ver})",
                        "description": f"{desc} · ★ {votes}",
                        "icon_name": "application-x-addon-symbolic",
                        "package": pkg,
                        "source": "aur",
                        "category": "driver" if any(k in pkg for k in ("dkms", "rtl", "rtw", "mt7", "ath", "qca", "wifi")) else "app",
                    })
            except Exception as e:
                err = str(e)
            GLib.idle_add(self._finish_aur_search, results, err, query)

        threading.Thread(target=worker, daemon=True).start()

    def _finish_aur_search(self, results, err, query):
        self._aur_searching = False
        self._aur_search_btn.set_sensitive(True)
        self._aur_spinner.stop()
        self._aur_spinner.set_visible(False)
        if err:
            self._show_error_dialog(_("AUR Search Failed"), err)
            return False
        self._aur_results = results
        if not results:
            self._show_message(_("No AUR Matches"), _("No AUR packages matched '{}'.").format(query))
        self._rebuild_app_sections()
        return False

    # Logo interaction

    def _setup_logo_interaction(self, logo_shell, logo_image):
        self._logo_shell = logo_shell
        self._logo_image = logo_image
        motion = Gtk.EventControllerMotion()
        motion.connect("enter", self._on_logo_enter)
        motion.connect("leave", self._on_logo_leave)
        logo_shell.add_controller(motion)

        click = Gtk.GestureClick()
        click.set_button(0)
        click.connect("pressed", self._on_logo_pressed)
        click.connect("released", self._on_logo_released)
        logo_shell.add_controller(click)
        self._start_logo_transition()

    def _start_logo_transition(self):
        if self._logo_tick_id or self._logo_shell is None:
            return
        self._logo_tick_id = self._logo_shell.add_tick_callback(self._animate_logo)

    def _set_logo_target(self):
        if self._logo_pressed:
            self._logo_target_size = LOGO_PRESS_SIZE
        elif self._logo_hovered:
            self._logo_target_size = LOGO_HOVER_SIZE
        else:
            self._logo_target_size = LOGO_BASE_SIZE

    def _on_logo_enter(self, controller, x, y):
        self._logo_hovered = True
        self._set_logo_target()
        self._start_logo_transition()

    def _on_logo_leave(self, controller):
        self._logo_hovered = False
        self._logo_pressed = False
        self._set_logo_target()
        self._start_logo_transition()

    def _on_logo_pressed(self, gesture, n_press, x, y):
        self._logo_pressed = True
        self._set_logo_target()
        self._start_logo_transition()

    def _on_logo_released(self, gesture, n_press, x, y):
        self._logo_pressed = False
        self._set_logo_target()
        self._start_logo_transition()

    def _animate_logo(self, widget, frame_clock, user_data=None):
        if self._logo_image is None:
            self._logo_tick_id = 0
            return False
        self._logo_size += (self._logo_target_size - self._logo_size) * LOGO_EASING
        self._logo_image.set_pixel_size(max(1, round(self._logo_size)))
        if abs(self._logo_target_size - self._logo_size) < 0.35:
            self._logo_size = self._logo_target_size
            self._logo_image.set_pixel_size(max(1, round(self._logo_size)))
            self._logo_tick_id = 0
            return False
        return True

    def _build_quick_links(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_valign(Gtk.Align.START)
        label = Gtk.Label(label=_("Quick Links"))
        label.add_css_class("title-3")
        label.set_halign(Gtk.Align.START)
        label.set_margin_top(4)
        box.append(label)

        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        listbox.add_css_class("boxed-list")
        for link in QUICK_LINKS:
            row = Adw.ActionRow(title=_(link["label"]), subtitle=_(link["description"]))
            row.set_activatable(True)
            row.set_subtitle_lines(2)
            row.add_prefix(Gtk.Image.new_from_icon_name(link["icon"]))
            row.add_suffix(Gtk.Image.new_from_icon_name("go-next-symbolic"))
            row.connect("activated", self._on_link_activated, link["url"])
            listbox.append(row)
        box.append(listbox)
        return box

    def _apply_layout(self):
        compact = self._is_compact
        if self._layout_compact == compact:
            return
        self._layout_compact = compact

        for widget in (self._new_box, self._sections_box, self._links_container,
                       self._left_col, self._right_col):
            parent = widget.get_parent()
            if parent is not None:
                parent.remove(widget)
        child = self._body.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self._body.remove(child)
            child = nxt

        if compact:
            self._body.set_orientation(Gtk.Orientation.VERTICAL)
            self._body.set_spacing(24)
            self._body.append(self._new_box)
            self._body.append(self._sections_box)
            self._body.append(self._links_container)
        else:
            self._body.set_orientation(Gtk.Orientation.HORIZONTAL)
            self._body.set_spacing(20)
            self._left_col.append(self._sections_box)
            self._right_col.append(self._new_box)
            self._right_col.append(self._links_container)
            self._body.append(self._left_col)
            self._body.append(self._right_col)

    def _on_breakpoint_changed(self, *args):
        self._is_compact = self._breakpoint_bin.get_current_breakpoint() is not None
        if not self._relayout_pending:
            self._relayout_pending = True
            GLib.idle_add(self._relayout_idle)

    def _relayout_idle(self):
        self._relayout_pending = False
        self._animate_relayout()
        return False

    def _animate_relayout(self):
        if self._layout_compact == self._is_compact:
            return
        if self._fade_anim is not None and self._fade_anim.get_state() == Adw.AnimationState.PLAYING:
            return
        if self._body.get_mapped():
            target = Adw.CallbackAnimationTarget.new(self._on_exit_value)
            anim = Adw.TimedAnimation.new(self._body, 1.0, 0.0, 110, target)
            anim.set_easing(Adw.Easing.EASE_IN_CUBIC)
            anim.connect("done", self._after_exit)
            self._fade_anim = anim
            anim.play()
        else:
            self._swap_layout()
            self._on_enter_value(0.0)
            if self._map_handler_id == 0:
                self._map_handler_id = self._body.connect("map", self._on_body_remapped)

    def _swap_layout(self):
        self._apply_layout()
        for grid in self._left_grids:
            self._apply_grid_columns(grid)

    def _after_exit(self, anim):
        self._swap_layout()
        self._play_spring_enter()

    def _play_spring_enter(self):
        target = Adw.CallbackAnimationTarget.new(self._on_enter_value)
        params = Adw.SpringParams.new(0.62, 1.0, 300.0)
        anim = Adw.SpringAnimation.new(self._body, 0.0, 1.0, params, target)
        anim.set_epsilon(0.001)
        anim.connect("done", self._after_enter)
        self._fade_anim = anim
        anim.play()

    def _after_enter(self, anim):
        self._fade_anim = None
        self._body.set_opacity(1.0)
        self._scale_bin.set_scale(1.0)
        if self._layout_compact != self._is_compact:
            self._animate_relayout()

    def _on_exit_value(self, value, *user_data):
        self._body.set_opacity(value)
        self._scale_bin.set_scale(0.96 + 0.04 * value)

    def _on_enter_value(self, value, *user_data):
        self._body.set_opacity(max(0.0, min(1.0, value)))
        self._scale_bin.set_scale(0.90 + 0.10 * value)

    def _on_body_remapped(self, *args):
        if self._map_handler_id:
            self._body.disconnect(self._map_handler_id)
            self._map_handler_id = 0
        GLib.idle_add(self._spring_enter_remapped)

    def _spring_enter_remapped(self):
        if self._body.get_mapped():
            self._play_spring_enter()
        else:
            self._body.set_opacity(1.0)
            self._scale_bin.set_scale(1.0)
        return False

    # Sections

    def _matches_filter(self, app):
        f = self._active_filter
        src = app.get("source", "official")
        cat = app.get("category", "app")
        if f == "official" and src != "official":
            return False
        if f == "chaotic" and src != "chaotic":
            return False
        if f == "aur" and src not in ("aur", "chaotic"):
            return False
        if f == "driver" and cat != "driver":
            return False
        q = self._search_text
        if q:
            hay = f"{app.get('name','')} {app.get('description','')} {app.get('package','')} {src}".lower()
            if q not in hay:
                return False
        return True

    def _rebuild_app_sections(self):
        for container in (self._sections_box, self._new_box):
            child = container.get_first_child()
            while child is not None:
                nxt = child.get_next_sibling()
                container.remove(child)
                child = nxt
        self._download_buttons.clear()
        self._spinner_map.clear()
        self._left_grids = []

        installed_set = _get_installed_packages()

        if self._aur_results:
            self._sections_box.append(self._create_section(
                _("AUR Search Results"),
                _("Live results from aur.archlinux.org (uses Chaotic-AUR if available, else yay/paru)"),
                self._aur_results,
                installed_set,
            ))

        new_apps, official_apps, chaotic_apps, driver_apps, installed_apps = [], [], [], [], []
        for app in APP_CATALOG:
            if not self._matches_filter(app):
                continue
            if app["package"] in installed_set:
                installed_apps.append(app)
            elif app.get("new") and not self._search_text and self._active_filter == "all":
                new_apps.append(app)
            elif app.get("category") == "driver":
                driver_apps.append(app)
            elif app.get("source") in ("chaotic", "aur"):
                chaotic_apps.append(app)
            else:
                official_apps.append(app)

        if len(new_apps) > 2:
            chaotic_apps = new_apps[2:] + chaotic_apps
            new_apps = new_apps[:2]

        if new_apps:
            self._new_box.append(self._create_section(
                _("Featured"),
                _("Popular Chaotic-AUR picks"),
                new_apps, installed_set, highlighted=True, sidebar=True,
            ))

        if driver_apps:
            self._sections_box.append(self._create_section(
                _("Wi-Fi & Hardware Drivers"),
                _("Realtek, MediaTek, Qualcomm, Broadcom & Marvell firmware and DKMS drivers"),
                driver_apps, installed_set,
            ))
        if chaotic_apps:
            self._sections_box.append(self._create_section(
                _("Chaotic-AUR & AUR Apps"),
                _("Fast prebuilt binaries with [chaotic-aur], or built via yay/paru"),
                chaotic_apps, installed_set,
            ))
        if official_apps:
            self._sections_box.append(self._create_section(
                _("Official Arch Apps"),
                _("Installed directly from [core] / [extra]"),
                official_apps, installed_set,
            ))
        if installed_apps:
            self._sections_box.append(self._create_section(
                _("Installed"),
                _("Packages already on your system"),
                installed_apps, installed_set,
            ))

        if not any((self._aur_results, new_apps, driver_apps, chaotic_apps, official_apps, installed_apps)):
            empty = Gtk.Label(label=_("No matches in catalog — click 'Search AUR' above to search online."))
            empty.add_css_class("dim-label")
            empty.set_margin_top(24)
            self._sections_box.append(empty)

    def _create_section(self, title, subtitle, apps, installed_set,
                        highlighted=False, sidebar=False):
        section = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        title_box.set_hexpand(True)
        title_label = Gtk.Label(label=title)
        title_label.add_css_class("title-3")
        title_label.set_halign(Gtk.Align.START)
        if highlighted:
            title_label.add_css_class("accent")
        title_box.append(title_label)

        if subtitle:
            sub = Gtk.Label(label=subtitle)
            sub.add_css_class("dim-label")
            sub.add_css_class("caption")
            sub.set_halign(Gtk.Align.START)
            sub.set_xalign(0)
            sub.set_ellipsize(Pango.EllipsizeMode.END)
            title_box.append(sub)
        header.append(title_box)

        if highlighted:
            badge = Gtk.Label(label=_("HOT"))
            badge.add_css_class("archlite-new-badge")
            badge.set_valign(Gtk.Align.CENTER)
            header.append(badge)

        section.append(header)
        grid = self._create_app_grid(apps, installed_set, highlighted, sidebar=sidebar)
        if highlighted:
            wrapper = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            wrapper.add_css_class("archlite-new-section")
            wrapper.append(grid)
            section.append(wrapper)
        else:
            section.append(grid)
        return section

    def _create_app_grid(self, apps, installed_set, highlighted=False, sidebar=False):
        grid = Gtk.FlowBox()
        grid.set_valign(Gtk.Align.START)
        grid.set_column_spacing(12)
        grid.set_row_spacing(12)
        grid.set_homogeneous(True)
        grid.set_selection_mode(Gtk.SelectionMode.NONE)
        grid.add_css_class("archlite-app-grid")
        for app in apps:
            card = self._create_app_card(app, app["package"] in installed_set, highlighted)
            grid.append(card)
        if sidebar:
            grid.set_max_children_per_line(1)
            grid.set_min_children_per_line(1)
        else:
            self._left_grids.append(grid)
            self._apply_grid_columns(grid)
        return grid

    def _apply_grid_columns(self, grid):
        count = 0
        child = grid.get_first_child()
        while child is not None:
            count += 1
            child = child.get_next_sibling()
        if count <= 1:
            grid.set_min_children_per_line(1)
            grid.set_max_children_per_line(1)
        elif self._is_compact:
            grid.set_min_children_per_line(1)
            grid.set_max_children_per_line(2)
        else:
            grid.set_min_children_per_line(2)
            grid.set_max_children_per_line(2)

    def _create_app_card(self, app_info, installed, highlighted=False):
        pkg = app_info["package"]
        src = app_info.get("source", "official")
        cat = app_info.get("category", "app")

        card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        card.add_css_class("card")
        card.add_css_class("archlite-app-card")
        card.set_margin_top(2)
        card.set_margin_bottom(2)
        card.set_tooltip_text(f"{app_info['name']} ({pkg})\n{app_info.get('description', '')}")
        if highlighted:
            card.add_css_class("archlite-new-card")

        icon_file = app_info.get("icon_file", "")
        icon_path = os.path.join(HELLO_ICONS_DIR, icon_file) if icon_file else ""
        if icon_path and os.path.exists(icon_path):
            icon = Gtk.Image.new_from_file(icon_path)
        else:
            icon = Gtk.Image.new_from_icon_name(
                app_info.get("icon_name", "application-x-addon-symbolic")
            )
        icon.set_pixel_size(34)
        icon.set_valign(Gtk.Align.CENTER)
        icon.set_margin_start(12)
        card.append(icon)

        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        text_box.set_hexpand(True)
        text_box.set_valign(Gtk.Align.CENTER)
        text_box.set_margin_top(10)
        text_box.set_margin_bottom(10)

        title_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        title_row.set_hexpand(True)
        name_label = Gtk.Label(label=app_info["name"])
        name_label.set_halign(Gtk.Align.START)
        name_label.set_hexpand(False)
        name_label.set_ellipsize(Pango.EllipsizeMode.END)
        name_label.add_css_class("heading")
        title_row.append(name_label)

        badge_text = "DRIVER" if cat == "driver" else (
            "CHAOTIC" if src == "chaotic" else ("AUR" if src == "aur" else "OFFICIAL")
        )
        badge_cls = "archlite-src-driver" if cat == "driver" else f"archlite-src-{src}"
        badge = Gtk.Label(label=badge_text)
        badge.add_css_class("archlite-src-badge")
        badge.add_css_class(badge_cls)
        badge.set_valign(Gtk.Align.CENTER)
        badge.set_halign(Gtk.Align.START)
        title_row.append(badge)
        text_box.append(title_row)

        desc_label = Gtk.Label(label=app_info.get("description", ""))
        desc_label.set_halign(Gtk.Align.START)
        desc_label.set_xalign(0)
        desc_label.add_css_class("dim-label")
        desc_label.add_css_class("caption")
        desc_label.set_ellipsize(Pango.EllipsizeMode.END)
        desc_label.set_lines(2)
        desc_label.set_wrap(True)
        desc_label.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        text_box.append(desc_label)
        card.append(text_box)

        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        btn_box.set_valign(Gtk.Align.CENTER)
        btn_box.set_margin_end(12)

        spinner = Gtk.Spinner()
        spinner.set_visible(False)
        btn_box.append(spinner)
        self._spinner_map[pkg] = spinner

        if installed:
            btn = Gtk.Button(label=_("Remove"))
            btn.add_css_class("destructive-action")
            btn.add_css_class("archlite-card-action")
            btn.connect("clicked", self._on_remove_clicked, app_info)
        else:
            btn = Gtk.Button(label=_("Install"))
            btn.add_css_class("suggested-action")
            btn.add_css_class("archlite-card-action")
            btn.connect("clicked", self._on_install_clicked, app_info)

        btn_box.append(btn)
        card.append(btn_box)
        self._download_buttons[pkg] = btn
        return card

    # Dialog helpers

    def _parent_window(self):
        if self.window is not None:
            return self.window
        w = self.get_root()
        return w if isinstance(w, Gtk.Window) else None

    def _show_message(self, heading, body):
        dlg = Adw.MessageDialog(heading=heading, body=body, transient_for=self._parent_window())
        dlg.add_response("ok", _("OK"))
        dlg.connect("response", lambda d, r: d.close())
        if translate_dialog:
            translate_dialog(dlg)
        dlg.present()

    def _show_error_dialog(self, heading, details):
        dlg = Adw.MessageDialog(
            heading=heading,
            body=_("Command output:"),
            transient_for=self._parent_window(),
        )
        sw = Gtk.ScrolledWindow()
        sw.set_min_content_width(420)
        sw.set_min_content_height(160)
        tv = Gtk.TextView()
        tv.set_editable(False)
        tv.set_monospace(True)
        tv.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        tv.get_buffer().set_text(details[-4000:])
        sw.set_child(tv)
        dlg.set_extra_child(sw)
        dlg.add_response("ok", _("Close"))
        dlg.connect("response", lambda d, r: d.close())
        dlg.present()

    def _on_link_activated(self, row, url):
        webbrowser.open(url)

    def _prompt_password(self, success_callback, message):
        dialog = Adw.MessageDialog(
            heading=_("Authentication Required"),
            body=message,
            transient_for=self._parent_window(),
        )
        dialog.add_response("cancel", _("Cancel"))
        dialog.add_response("authenticate", _("Authenticate"))
        dialog.set_response_appearance("authenticate", Adw.ResponseAppearance.SUGGESTED)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        entry = Gtk.PasswordEntry()
        entry.set_property("placeholder-text", _("Password"))
        box.append(entry)
        dialog.set_extra_child(box)

        def on_response(dlg, response):
            if response == "authenticate":
                pwd = entry.get_text()
                if pwd and sudo_manager.validate_password(pwd):
                    sudo_manager.set_password(pwd)
                    self.user_password = pwd
                    success_callback()
                else:
                    self._show_message(_("Authentication Failed"), _("Incorrect password."))
            dlg.close()

        dialog.connect("response", on_response)
        entry.connect("activate", lambda w: dialog.response("authenticate"))
        if translate_dialog:
            translate_dialog(dialog)
        dialog.present()

    # Installation engine (Official / Chaotic-AUR / AUR)

    def _on_install_clicked(self, button, app_info):
        pkg = app_info["package"]
        in_sync = _pkg_in_sync_db(pkg)

        if in_sync:
            if not self.user_password or not sudo_manager.user_password:
                self.user_password = None
                self._prompt_password(
                    lambda: self._start_pacman_install(button, app_info),
                    _("Enter your password to install {}.").format(app_info["name"]),
                )
            else:
                self._start_pacman_install(button, app_info)
            return

        # Package not in pacman sync DB — needs AUR helper or Chaotic-AUR
        aur_helper = _find_aur_helper()
        if aur_helper:
            self._launch_aur_in_terminal(aur_helper, pkg, app_info["name"])
            return

        dlg = Adw.MessageDialog(
            heading=_("Chaotic-AUR or AUR Helper Needed"),
            body=_(
                "'{}' is not in your enabled pacman repositories.\n\n"
                "Enable Chaotic-AUR (fast prebuilt binaries + yay) to install this package."
            ).format(pkg),
            transient_for=self._parent_window(),
        )
        dlg.add_response("cancel", _("Cancel"))
        dlg.add_response("enable", _("Enable Chaotic-AUR"))
        dlg.set_response_appearance("enable", Adw.ResponseAppearance.SUGGESTED)

        def on_resp(d, r):
            d.close()
            if r == "enable":
                self._on_enable_chaotic_clicked(button)

        dlg.connect("response", on_resp)
        dlg.present()

    def _launch_aur_in_terminal(self, helper, pkg, display_name):
        term_name, term_path = _find_terminal()
        q_pkg = shlex.quote(pkg)
        q_name = shlex.quote(display_name)
        q_helper = shlex.quote(helper)
        shell_cmd = (
            f"echo '==> Installing ' {q_name} ' (' {q_pkg} ')...'; "
            f"{q_helper} -S --needed {q_pkg}; "
            "rc=$?; echo; "
            "if [ $rc -eq 0 ]; then echo 'Done!'; else echo \"Failed (exit $rc)\"; fi; "
            "read -r -p 'Press Enter to close...' _"
        )
        if term_name == "xfce4-terminal":
            subprocess.Popen([term_path, "--title", f"Install {pkg}", "-x", "bash", "-c", shell_cmd])
        elif term_name == "gnome-terminal":
            subprocess.Popen([term_path, "--title", f"Install {pkg}", "--", "bash", "-c", shell_cmd])
        elif term_name == "konsole":
            subprocess.Popen([term_path, "-e", "bash", "-c", shell_cmd])
        elif term_name == "xterm":
            subprocess.Popen([term_path, "-T", f"Install {pkg}", "-e", "bash", "-c", shell_cmd])
        else:
            self._show_message(
                _("No Terminal Found"),
                _("Run this command in a terminal:\n\n{} -S {}").format(os.path.basename(helper), pkg),
            )

    def _start_pacman_install(self, button, app_info):
        pkg = app_info["package"]
        button.set_sensitive(False)
        button.set_label(_("Installing…"))
        spinner = self._spinner_map.get(pkg)
        if spinner:
            spinner.set_visible(True)
            spinner.start()

        threading.Thread(target=self._run_pacman_install, args=(pkg,), daemon=True).start()

    def _run_pacman_install(self, pkg):
        success = False
        error_msg = ""
        try:
            sudo_manager.start_privileged_session()
            env = sudo_manager.get_env()
            process = subprocess.Popen(
                [sudo_manager.wrapper_path, "pacman", "-Sy", "--needed", "--noconfirm", pkg],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
            assert process.stdout is not None
            output = process.stdout.read()
            process.stdout.close()
            success = process.wait() == 0
            if not success:
                error_msg = output.strip()
        except Exception as e:
            error_msg = str(e)
        finally:
            sudo_manager.stop_privileged_session()

        GLib.idle_add(self._finish_install, pkg, success, error_msg)

    def _finish_install(self, pkg, success, error_msg):
        spinner = self._spinner_map.get(pkg)
        if spinner:
            spinner.stop()
            spinner.set_visible(False)

        if success:
            if self.window and hasattr(self.window, "refresh_widgets"):
                self.window.refresh_widgets()
            self._rebuild_repo_banner()
            self._rebuild_app_sections()
        else:
            btn = self._download_buttons.get(pkg)
            if btn is not None:
                btn.set_label(_("Failed"))
                btn.add_css_class("destructive-action")
                btn.remove_css_class("suggested-action")
                GLib.timeout_add(3000, self._reset_failed_button, pkg, btn)
            if error_msg:
                self._show_error_dialog(_("Failed to install {}").format(pkg), error_msg)
        return False

    def _reset_failed_button(self, pkg, btn):
        btn.set_label(_("Install"))
        btn.set_sensitive(True)
        btn.remove_css_class("destructive-action")
        btn.add_css_class("suggested-action")
        return False

    # Removal logic

    def _on_remove_clicked(self, button, app_info):
        if not self.user_password or not sudo_manager.user_password:
            self.user_password = None
            self._prompt_password(
                lambda: self._start_remove(button, app_info),
                _("Enter your password to remove {}.").format(app_info["name"]),
            )
        else:
            self._start_remove(button, app_info)

    def _start_remove(self, button, app_info):
        pkg = app_info["package"]
        button.set_sensitive(False)
        button.set_label(_("Removing…"))
        spinner = self._spinner_map.get(pkg)
        if spinner:
            spinner.set_visible(True)
            spinner.start()

        threading.Thread(target=self._run_remove, args=(pkg,), daemon=True).start()

    def _run_remove(self, pkg):
        success = False
        error_msg = ""
        try:
            sudo_manager.start_privileged_session()
            env = sudo_manager.get_env()
            process = subprocess.Popen(
                [sudo_manager.wrapper_path, "pacman", "-R", "--noconfirm", pkg],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
            assert process.stdout is not None
            output = process.stdout.read()
            process.stdout.close()
            success = process.wait() == 0
            if not success:
                error_msg = output.strip()
        except Exception as e:
            error_msg = str(e)
        finally:
            sudo_manager.stop_privileged_session()

        GLib.idle_add(self._finish_remove, pkg, success, error_msg)

    def _finish_remove(self, pkg, success, error_msg):
        spinner = self._spinner_map.get(pkg)
        if spinner:
            spinner.stop()
            spinner.set_visible(False)

        if success:
            if self.window and hasattr(self.window, "refresh_widgets"):
                self.window.refresh_widgets()
            self._rebuild_app_sections()
        else:
            btn = self._download_buttons.get(pkg)
            if btn is not None:
                btn.set_label(_("Failed"))
                GLib.timeout_add(3000, self._reset_failed_remove_button, pkg, btn)
            if error_msg:
                self._show_error_dialog(_("Failed to remove {}").format(pkg), error_msg)
        return False

    def _reset_failed_remove_button(self, pkg, btn):
        btn.set_label(_("Remove"))
        btn.set_sensitive(True)
        return False


if __name__ == "__main__":
    class _DummySudo:
        user_password = None
        wrapper_path = "/bin/true"
        def validate_password(self, pwd): return True
        def set_password(self, pwd): self.user_password = pwd
        def start_privileged_session(self): pass
        def stop_privileged_session(self): pass
        def get_env(self): return os.environ.copy()

    sudo_manager = _DummySudo()

    class TestWindow(Gtk.ApplicationWindow):
        def __init__(self, app):
            super().__init__(application=app)
            self.set_title("ArchLite Home & Apps")
            self.set_default_size(1100, 820)
            self.set_child(ArchLiteHelloWidget(hide_sidebar=True, window=self))

    class TestApp(Adw.Application):
        def do_activate(self):
            TestWindow(self).present()

    TestApp().run()
