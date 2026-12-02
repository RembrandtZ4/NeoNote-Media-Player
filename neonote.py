#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
# NeoNote Media Player – Copyright (C) 2026 RembrandtZ4
"""
NeoNote Media Player – Musik- und Videoplayer für Linux, angelehnt an Windows Media Player 12.
Flaches Design mit Transparenz, anpassbaren Farben und WMP12-Titelliste mit Albumcovern.

Abhängigkeiten:  PySide6, mutagen
Start:           python3 neonote.py
"""
import sys


def _boot_splash_pos():
    """Windows: Wo steht das Startbild des Programmstarters (PyInstaller, Tk-Fenster dieses Prozesses)?
    Das eigene Startbild legt sich genau darüber – sonst springt es beim Übergang."""
    if not getattr(sys, "frozen", False):
        return None
    try:
        from ctypes import wintypes
        u = ctypes.windll.user32
        pid, found = os.getpid(), []
        proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def cb(h, _l):
            p = wintypes.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p))
            if p.value == pid and u.IsWindowVisible(h):
                cls = ctypes.create_unicode_buffer(64); u.GetClassNameW(h, cls, 64)
                if cls.value.startswith("Tk"):
                    r = wintypes.RECT(); u.GetWindowRect(h, ctypes.byref(r))
                    if 300 < r.right - r.left < 1200:
                        found.append(r)
                        return False
            return True
        u.EnumWindows(proc(cb), 0)
        if found:
            r = found[0]
            dpr = QGuiApplication.primaryScreen().devicePixelRatio() or 1
            return QPoint(int(r.left / dpr), int(r.top / dpr))
    except Exception:
        pass
    return None


def close_boot_splash():
    """Startbild des Programmstarters (erscheint sofort beim Klick, noch vor Python) schließen."""
    if getattr(sys, "frozen", False):
        try:
            import pyi_splash
            pyi_splash.close()
        except Exception:
            pass


def _fast_handoff():
    """Windows: Läuft NeoNote schon (z. B. vorgeladen beim Anmelden), die Dateien bzw. „Fenster zeigen“ sofort an die
    laufende Instanz schicken – noch bevor Qt und der Rest geladen werden. Spart beim erneuten Öffnen Sekunden."""
    if sys.platform != "win32" or __name__ != "__main__" and not getattr(sys, "frozen", False):
        return
    args = sys.argv[1:]
    if any(a.startswith("-") for a in args):              # Setup, Neustart, Hintergrund … normal behandeln
        return
    import os, re, json, getpass, ctypes
    name = "neonote-" + re.sub(r"[^A-Za-z0-9_.-]", "_", getpass.getuser() or "user")
    try:
        files = [os.path.abspath(a) if os.path.exists(a) else a for a in args]
        with open("\\\\.\\pipe\\" + name, "r+b", buffering=0) as pipe:   # lesbar: für PeekNamedPipe
            close_boot_splash()
            try:   # die laufende Instanz darf ihr Fenster nach vorn holen (Klick kam ja vom Benutzer)
                ctypes.windll.user32.AllowSetForegroundWindow(-1)
            except Exception:
                pass
            pipe.write(json.dumps(files).encode("utf-8"))
            if not _handoff_answered(pipe):
                if not _handoff_hung(pipe):
                    sys.exit(0)
                return                                    # hängende Instanz beendet: selbst normal starten
    except OSError:
        return                                            # keine laufende Instanz: normal starten
    sys.exit(0)


def _handoff_answered(pipe, timeout=10.0):
    """Die laufende Instanz trennt die Verbindung, sobald sie die Nachricht gelesen hat. Passiert das nicht
    innerhalb von ein paar Sekunden, hängt sie – sonst würde jeder Klick aufs Symbol ins Leere laufen."""
    import ctypes, msvcrt, time
    from ctypes import wintypes
    try:
        h = msvcrt.get_osfhandle(pipe.fileno())
        peek = ctypes.windll.kernel32.PeekNamedPipe
        peek.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p,
                         ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            avail = wintypes.DWORD(0)
            if not peek(h, None, 0, None, ctypes.byref(avail), None) or avail.value:
                return True                               # getrennt (= gelesen) oder Antwort da
            time.sleep(0.05)
        return False
    except Exception:
        return True                                       # im Zweifel wie bisher verhalten


def _handoff_hung(pipe):
    """Hängende Instanz: fragen, ob sie beendet werden soll. True = beendet, jetzt selbst starten."""
    import ctypes, msvcrt
    from ctypes import wintypes
    k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
    try:
        de = (k32.GetUserDefaultUILanguage() & 0x3FF) == 0x07
    except Exception:
        de = False
    text = ("NeoNote läuft bereits, reagiert aber nicht.\n\nDie hängende Instanz beenden und NeoNote neu starten?"
            if de else "NeoNote is already running but not responding.\n\nEnd the frozen instance and restart NeoNote?")
    if u32.MessageBoxW(None, text, "NeoNote", 0x04 | 0x30 | 0x40000) != 6:      # Ja/Nein, Warnung, im Vordergrund
        return False
    try:
        pid = wintypes.ULONG(0)
        k32.GetNamedPipeServerProcessId.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.ULONG)]
        if not k32.GetNamedPipeServerProcessId(msvcrt.get_osfhandle(pipe.fileno()), ctypes.byref(pid)):
            return False
        k32.OpenProcess.restype = wintypes.HANDLE
        hp = k32.OpenProcess(0x0001 | 0x00100000, False, pid.value)            # TERMINATE | SYNCHRONIZE
        if not hp:
            return False
        k32.TerminateProcess(wintypes.HANDLE(hp), 1)
        k32.WaitForSingleObject(wintypes.HANDLE(hp), 5000)
        k32.CloseHandle(wintypes.HANDLE(hp))
        return True
    except Exception:
        return False


_fast_handoff()
import base64
import bisect
import glob as globmod
import mimetypes
import re
import shlex
import shutil
import ctypes
import ctypes.util
import hashlib
import html
import json
import locale
import calendar
import math
import os
import platform
import random
import subprocess
import sys
import queue
from datetime import timedelta
import threading
import time
import unicodedata
import http.client
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from collections import OrderedDict, defaultdict, deque
from pathlib import Path

import mutagen
from PySide6.QtCore import (QParallelAnimationGroup, QDate, QMimeData, QTime, QPropertyAnimation, QEasingCurve, QProcess, QAbstractItemModel, QBuffer, QEvent, QFileSystemWatcher, QLocale, QObject, QItemSelection,
                            QItemSelectionModel, QModelIndex, QPoint, QPointF, QRect,
                            QRectF, QSettings, QSize, Qt, QThread, QTimer,
                            QUrl, Signal, qVersion)
from PySide6.QtGui import (QCursor, QOpenGLContext, QOffscreenSurface, QSurfaceFormat, QRegion, QAction, QDrag, QHoverEvent, QActionGroup, QColor, QFont, QFontMetrics, QGuiApplication, QLinearGradient, QRadialGradient, QTransform,
                           QIcon, QImage, QImageReader, QKeySequence, QPainter,
                           QPainterPath, QPalette, QPen, QPixmap, QPolygonF,
                           QShortcut, QStandardItem, QStandardItemModel, QDesktopServices, QFontDatabase)
from PySide6.QtMultimedia import QAudioOutput, QMediaMetaData, QMediaPlayer, QVideoSink
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtOpenGL import QOpenGLFramebufferObject
from PySide6.QtWidgets import (QSizePolicy, QPlainTextEdit, QProxyStyle, QStyleFactory, QScrollArea, QTextBrowser, QAbstractButton, QAbstractItemView, QGraphicsOpacityEffect,
                               QApplication, QButtonGroup, QCheckBox,
                               QColorDialog, QComboBox, QDialog,
                               QDialogButtonBox, QFileDialog, QFormLayout,
                               QFrame, QGridLayout, QHBoxLayout, QHeaderView, QInputDialog, QLabel,
                               QLineEdit, QListView, QListWidget, QSpinBox,
                               QListWidgetItem, QMainWindow, QMenu,
                               QMessageBox, QProgressBar, QPushButton,
                               QSlider, QSplitter, QSplitterHandle, QStackedWidget, QStyle, QSystemTrayIcon,
                               QStyledItemDelegate, QStyleOptionSlider,
                               QStyleOptionViewItem, QTabWidget, QToolButton,
                               QTreeView, QRadioButton,
                               QTreeWidget, QTreeWidgetItem, QVBoxLayout,
                               QWidget)

IS_WIN = sys.platform == "win32"
APP_NAME = "NeoNote"
APP_TITLE = "NeoNote Media Player"
OLD_NAME = "DarkPlayer"
if IS_WIN:
    DATA_DIR = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming")) / APP_NAME
    COVER_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / APP_NAME / "covers"
    MPV_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / APP_NAME / "mpv"
else:
    DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "neonote"
    COVER_DIR = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "neonote" / "covers"
    MPV_DIR = None
def atomic_write_text(path, text, backup=True):
    """Sicher speichern: erst in eine Hilfsdatei schreiben, dann tauschen; die vorige Fassung bleibt als .bak.
    Ein Absturz mitten im Schreiben hinterlässt so nie eine halbe Datei."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass
    if backup and path.exists():
        try:
            os.replace(path, path.with_name(path.name + ".bak"))
        except OSError:
            pass
    os.replace(tmp, path)


def read_json_file(path, default=None):
    """JSON laden; ist die Datei kaputt oder fehlt sie (Absturz beim Speichern), die Sicherung .bak nehmen."""
    path = Path(path)
    for f in (path, path.with_name(path.name + ".bak")):
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return default


LIB_FILE = DATA_DIR / "library.json"
STATS_FILE = DATA_DIR / "stats.json"
OVERRIDES_FILE = DATA_DIR / "overrides.json"
HIDDEN_FILE = DATA_DIR / "hidden.json"
JF_CACHE_FILE = DATA_DIR / "jellyfin.json"
SMART_FILE = DATA_DIR / "smart_playlists.json"
JF_OFFLINE_DIR = DATA_DIR / "jellyfin-offline"
PLAYLIST_DIR = DATA_DIR / "playlists"
APP_VERSION = "1.3.3"
APP_DATE = "2026-11-27"
APP_BUILD = ""          # automatische Testbauten tragen hier „Test <Datum> <Stand>“ (setzt der Workflow)
APP_AUTHOR = "RembrandtZ4"

# ── Sprache ───────────────────────────────────────────────────────────────
LANGUAGES = [("auto", "Automatisch (Systemsprache)"), ("de", "Deutsch"), ("en", "English"), ("es", "Español"),
             ("fr", "Français"), ("it", "Italiano"), ("nl", "Nederlands"), ("pl", "Polski"), ("pt", "Português (Brasil)"),
             ("ru", "Русский"), ("tr", "Türkçe")]


def _lang_dirs():
    here = Path(__file__).resolve().parent
    return [Path(getattr(sys, "_MEIPASS", here)) / "i18n", here / "i18n", Path("/usr/share/neonote/i18n")]


def _tr_init():
    """Sprache beim Start festlegen (Wechsel wirkt nach einem Neustart)."""
    try:
        choice = QSettings("NeoNote", "NeoNote").value("ui/lang", "auto") or "auto"
    except Exception:
        choice = "auto"
    if choice == "auto":
        from PySide6.QtCore import QLocale
        sys_lang = QLocale.system().name().lower()[:2]
        choice = sys_lang if any(c == sys_lang for c, _ in LANGUAGES[1:]) else "en"
    table = {}
    if choice != "de":
        for d in _lang_dirs():
            f = d / f"{choice}.json"
            if f.exists():
                try:
                    table = json.loads(f.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    table = {}
                break
    return choice, table


LANG, _TR = _tr_init()


def tr_(text):
    """Übersetzt einen Oberflächentext (Schlüssel ist der deutsche Text)."""
    t = _TR.get(text)
    if t:
        return t
    return text.split("@", 1)[0] if "@" in text else text    # „Titel@nav“: Kontext nur für die Übersetzung


_PLACEHOLDERS = {"Verschiedene Interpreten", "Unbekannter Interpret", "Unbekanntes Album", "Unbekanntes Genre", "Unbekannter Titel", "Videos",
                 "Datei fehlt", "Internetradio"}


def disp(text):
    """Platzhalter aus der Bibliothek („Unbekanntes Album“ …) in der eingestellten Sprache anzeigen."""
    return tr_(text) if text in _PLACEHOLDERS else text


def fmt_int(n):
    """Zahl mit Tausendertrennzeichen in der Schreibweise der Sprache (1.234 bzw. 1,234)."""
    s = f"{int(n):,}"
    return s.replace(",", ".") if LANG == "de" else s

LIB_VERSION = 3
AUDIO_EXT = {".mp3", ".flac", ".ogg", ".oga", ".opus", ".m4a", ".m4b", ".mp4", ".aac", ".wav", ".wma",
             ".ape", ".wv", ".aiff", ".aif", ".dsf", ".dff", ".mpc", ".tta", ".mka", ".ac3", ".dts", ".spx",
             ".mp2", ".amr", ".au"}
VIDEO_EXT = {".mkv", ".mp4", ".m4v", ".avi", ".webm", ".mov", ".wmv", ".flv", ".mpg", ".mpeg", ".ts",
             ".m2ts", ".mts", ".3gp", ".ogv", ".vob", ".divx", ".asf"}
MEDIA_EXT = AUDIO_EXT | VIDEO_EXT
ASSOC_AUDIO = sorted(AUDIO_EXT - VIDEO_EXT)        # für die Formatauswahl (Dateizuordnung)
ASSOC_VIDEO = sorted(VIDEO_EXT)
if IS_WIN:
    import getpass
    SERVER_NAME = "neonote-" + re.sub(r"[^A-Za-z0-9_.-]", "_", getpass.getuser() or "user")
    # Keine Windows-Fehlerfenster, wenn eine DLL nicht passt (z. B. veralteter Vulkan-Treiber) –
    # NeoNote fällt dann still auf Qt Multimedia zurück
    try:
        ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x8000)   # SEM_FAILCRITICALERRORS | SEM_NOOPENFILEERRORBOX
    except Exception:
        pass
    # libmpv-2.dll: liegt seit 1.1.8 dem Installer bei (Programmordner hat Vorrang), sonst von NeoNote
    # heruntergeladen. Sie braucht vulkan-1.dll; NeoNote bringt einen aktuellen Vulkan-Loader mit,
    # der vor System32 gefunden wird.
    _APP_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.argv[0]).resolve().parent))
    _dll_dirs = [_APP_DIR, Path(sys.executable).resolve().parent, MPV_DIR]
    if (_APP_DIR / "libmpv-2.dll").is_file() and (MPV_DIR / "libmpv-2.dll").is_file():
        try:   # früher heruntergeladene Kopie wird nicht mehr gebraucht
            (MPV_DIR / "libmpv-2.dll").unlink()
        except OSError:
            pass
    os.environ["PATH"] = os.pathsep.join(str(d) for d in _dll_dirs) + os.pathsep + os.environ.get("PATH", "")
    for _d in _dll_dirs:
        try:
            if Path(_d).is_dir():
                os.add_dll_directory(str(_d))
        except (OSError, AttributeError):
            pass
else:
    SERVER_NAME = f"neonote-{os.getuid()}"
FOLDER_COVER_NAMES = ("cover", "folder", "front", "album", "albumart", "albumartsmall")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

ROLE_KIND = Qt.UserRole + 1
ROLE_COVERS = Qt.UserRole + 2
ROLE_SUB = Qt.UserRole + 3
ROLE_KEY = Qt.UserRole + 4

TILE_W, TILE_H, ART = 262, 128, 92
ROLE_RATING = Qt.UserRole + 5
ROWH = 24


# ════════════════════════════════════════════════════════════════════════════
#  Farbschema
# ════════════════════════════════════════════════════════════════════════════
DEFAULT_THEME = {"accent": "#3d8fe0", "bg": "#14171c", "opacity": 80, "blur": True, "cover": 1, "navsel": 0,
                 "seamless": True, "cmdbar": True}
ACCENTS = [(tr_("Blau"), "#3d8fe0"), (tr_("Türkis"), "#1fb5ad"), (tr_("Grün"), "#43b05c"), (tr_("Gold"), "#d4a72c"),
           (tr_("Orange"), "#f08a24"), (tr_("Rot"), "#e5484d"), (tr_("Pink"), "#e84393"), (tr_("Violett"), "#8e6cf0"),
           (tr_("Silber"), "#b8bec7"), (tr_("Weiß"), "#eef0f3")]
BACKGROUNDS = [(tr_("Graphit"), "#14171c"), (tr_("Anthrazit"), "#1f2023"), (tr_("Mitternacht"), "#0e1322"), (tr_("Schiefer"), "#252a33"),
               (tr_("Schwarz"), "#030303"), (tr_("Aubergine"), "#1d1520"), (tr_("Wald"), "#0f1a15"),
               (tr_("Hell"), "#eef0f3")]
COVER_SIZES = [(tr_("Klein"), 96), (tr_("Mittel"), 140), (tr_("Groß"), 200)]


def mix(a, b, t):
    a, b = QColor(a), QColor(b)
    return QColor(round(a.red() + (b.red() - a.red()) * t), round(a.green() + (b.green() - a.green()) * t),
                  round(a.blue() + (b.blue() - a.blue()) * t))


def glass_supported():
    """Durchscheinende Fenster nur, wo der Desktop sie sauber darstellt und dahinter weichzeichnen kann:
    Windows und KDE Plasma. Anderswo (GNOME, XFCE, Cinnamon …) war das Fenster teils komplett durchsichtig
    statt leicht durchscheinend – dort bleibt es deckend. NEONOTE_GLASS=1 erlaubt es trotzdem."""
    if IS_WIN or os.environ.get("NEONOTE_GLASS") == "1":
        return True
    return "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "").upper()


class Theme:
    def __init__(self, d):
        self.update(d)

    def update(self, d):
        self.d = dict(d)
        self.accent = QColor(d["accent"])
        self.bg = QColor(d["bg"])
        self.alpha = max(0.2, min(1.0, d["opacity"] / 100.0)) if glass_supported() else 1.0
        self.dark = self.bg.lightnessF() < 0.5
        self.fg = QColor("#e9ecf1") if self.dark else QColor("#1b1e24")
        self.dim = QColor("#97a0ae") if self.dark else QColor("#5d6471")
        self.ovc = QColor(255, 255, 255) if self.dark else QColor(0, 0, 0)
        self.solid = mix(self.bg, self.ovc, 0.06)          # für Menüs / Dialoge (deckend)
        self.cover = COVER_SIZES[max(0, min(2, int(d["cover"])))][1]
        self.navsel = int(d.get("navsel", 0))
        self.seamless = bool(d.get("seamless", True))      # eine durchgehende Fläche ohne Trennlinien
        # Schrift auf Akzentflächen: dunkel bei hellen Akzentfarben (z. B. Silber, Gold)
        self.on_acc = QColor("#15171a") if self.accent.lightnessF() > 0.66 else QColor("white")

    def ov(self, a):
        c = QColor(self.ovc); c.setAlphaF(a); return c

    def acc(self, a):
        c = QColor(self.accent); c.setAlphaF(a); return c

    def bga(self):
        c = QColor(self.bg); c.setAlphaF(self.alpha); return c


T = Theme(DEFAULT_THEME)


def css(c):
    c = QColor(c)
    return f"rgba({c.red()},{c.green()},{c.blue()},{c.alphaF():.3f})"


# ════════════════════════════════════════════════════════════════════════════
#  Hilfsfunktionen
# ════════════════════════════════════════════════════════════════════════════
def fmt_time(sec):
    sec = int(sec or 0)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def fmt_size(b):
    if not b:
        return ""
    return (f"{b / 1048576:.1f} MB" if b < 1024 ** 3 else f"{b / 1024 ** 3:.2f} GB").replace(".", ",")


def to_num(v):
    try:
        return int(str(v).split("/")[0].strip())
    except (ValueError, TypeError):
        return 0


def first_tag(tags, *keys):
    if not tags:
        return ""
    for k in keys:
        try:
            v = tags.get(k)
        except Exception:
            v = None
        if v:
            if isinstance(v, (list, tuple)):
                v = v[0] if v else ""
            v = str(v).strip()
            if v:
                return v
    return ""


def sort_name(name):
    """Sortiername wie in WMP12: führendes „The“ wird ignoriert."""
    s = (name or "").strip()
    if s.lower().startswith("the ") and len(s) > 4:
        s = s[4:]
    return s.lower()


_SEARCH_DROP = re.compile(r"[\u2019'`´]")
_SEARCH_SPLIT = re.compile(r"[^\w]+")


def search_norm(s):
    """Text für die Suche vereinheitlichen: Groß/klein, Akzente (Beyoncé = Beyonce, Motörhead = Motorhead),
    ß = ss, Apostrophe weg (Don't = Dont), übrige Satzzeichen wie Leerzeichen (AC/DC = AC DC)."""
    s = unicodedata.normalize("NFKD", (s or "").casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(_SEARCH_SPLIT.sub(" ", _SEARCH_DROP.sub("", s)).split())


def search_words(q):
    return search_norm(q).split()


_HAY = {}


def track_matches(t, words):
    """Alle Suchwörter müssen vorkommen – egal ob im Titel, Interpreten, Album oder Komponisten
    („queen bohemian“ findet „Bohemian Rhapsody“ von Queen)."""
    if not words:
        return True
    raw = (t.get("title") or "", t.get("artist") or "", t.get("albumartist") or "", t.get("album") or "",
           t.get("composer") or "")
    hit = _HAY.get(id(t))
    if hit is None or hit[0] != raw:
        if len(_HAY) > 300000:                      # nach vielen Neu-Einlesungen alte Einträge verwerfen
            _HAY.clear()
        hay = " " + search_norm(" ".join(raw)) + " "
        hay2 = hay.replace(" ", "")                 # „acdc“ findet „AC/DC“, „pinkfloyd“ findet „Pink Floyd“
        hit = _HAY[id(t)] = (raw, hay, hay2)
    return all(w in hit[1] or w in hit[2] for w in words)


def text_matches(texts, words):
    hay = " ".join(search_norm(x) for x in texts)
    hay2 = hay.replace(" ", "")
    return all(w in hay or w in hay2 for w in words)


def index_letter(name):
    s = sort_name(name)
    c = unicodedata.normalize("NFKD", s[:1]).encode("ascii", "ignore").decode().upper() if s else ""
    return c if c.isalpha() else "#"


def show_in_file_manager(path):
    """Öffnet den Dateimanager (Dolphin bzw. Explorer) und markiert die Datei."""
    if IS_WIN:
        subprocess.Popen(f'explorer /select,"{os.path.normpath(path)}"')
        return
    try:
        from PySide6.QtDBus import QDBusConnection, QDBusInterface, QDBusMessage
        iface = QDBusInterface("org.freedesktop.FileManager1", "/org/freedesktop/FileManager1",
                               "org.freedesktop.FileManager1", QDBusConnection.sessionBus())
        if iface.isValid():
            r = iface.call("ShowItems", [QUrl.fromLocalFile(path).toString()], "")
            if r.type() != QDBusMessage.ErrorMessage:
                return
    except Exception:
        pass
    subprocess.Popen(["xdg-open", os.path.dirname(path)])


def album_key(artist, album):
    return hashlib.md5(f"{artist.lower()}|{album.lower()}".encode()).hexdigest()


def cover_path(key):
    """Cover-Datei zu einem Album-Schlüssel. Getrennte Ausgaben desselben Albums (z. B. FLAC und MP3 in eigenen
    Ordnern) heißen „<schlüssel>~2“ usw. und teilen sich das Cover."""
    return COVER_DIR / f"{str(key).split('~', 1)[0]}.jpg"


VARIOUS = "Verschiedene Interpreten"
FLATPAK_ID = os.environ.get("FLATPAK_ID", "")          # gesetzt, wenn NeoNote als Flatpak läuft


def read_track(path):
    try:
        f = mutagen.File(path, easy=True)
    except Exception:
        f = None
    if f is None:
        return basic_track(path)
    tags = f.tags or {}
    title = first_tag(tags, "title", "Title") or Path(path).stem
    artist = first_tag(tags, "artist", "Author") or "Unbekannter Interpret"
    aa_tag = first_tag(tags, "albumartist", "album artist", "WM/AlbumArtist")
    comp = str(first_tag(tags, "compilation", "WM/IsCompilation", "cpil")).strip().lower() in ("1", "true", "yes")
    # Sampler ohne Albuminterpret: unter „Verschiedene Interpreten“ statt bei jedem einzelnen Interpreten
    albumartist = aa_tag or (VARIOUS if comp else artist)
    album = first_tag(tags, "album", "WM/AlbumTitle") or "Unbekanntes Album"
    info = getattr(f, "info", None)
    try:
        size = os.path.getsize(path)
    except OSError:
        size = 0
    return {
        "path": path, "title": title, "artist": artist, "albumartist": albumartist, "album": album,
        "year": first_tag(tags, "date", "year", "WM/Year")[:4],
        "genre": first_tag(tags, "genre", "WM/Genre") or "Unbekanntes Genre",
        "composer": first_tag(tags, "composer", "WM/Composer"),
        "track": to_num(first_tag(tags, "tracknumber", "WM/TrackNumber")),
        "disc": to_num(first_tag(tags, "discnumber")) or 1,
        "length": float(getattr(info, "length", 0) or 0),
        "bitrate": int((getattr(info, "bitrate", 0) or 0) // 1000),
        "size": size, "type": Path(path).suffix.lower().lstrip("."),
        "cover": album_key(albumartist, album),
        **({"aa_auto": True} if not aa_tag else {}),
        **({"wr": wr} if (wr := read_rating(path)) else {}),
    }


def read_rating(path):
    """Sternbewertung (1–5) aus den Tags, wie sie Windows Media Player schreibt – sonst 0."""
    ext = Path(path).suffix.lower()
    try:
        if ext in (".mp3", ".mp2", ".aiff", ".aif", ".wav"):
            _f = mutagen.File(path)                   # MP3, WAV, AIFF
            frames = _f.tags.getall("POPM") if _f is not None and _f.tags is not None and hasattr(_f.tags, "getall") else []
            if not frames:
                return 0
            frames.sort(key=lambda fr: "windows media player" not in (fr.email or "").lower())
            r = frames[0].rating
            return 0 if r <= 0 else 1 if r < 32 else 2 if r < 96 else 3 if r < 160 else 4 if r < 224 else 5
        if ext in (".wma", ".asf", ".wmv"):
            from mutagen.asf import ASF
            v = ASF(path).tags.get("WM/SharedUserRating")
            if not v:
                return 0
            r = int(str(v[0]))
            return 0 if r <= 0 else 1 if r < 25 else 2 if r < 50 else 3 if r < 75 else 4 if r < 99 else 5
        if ext in RATING_VORBIS_EXT:
            tags = mutagen.File(path).tags or {}
            keys = {str(k).lower(): k for k in tags.keys()}
            if "fmps_rating" in keys:                 # freier Standard (Strawberry, Clementine, Amarok): 0.0–1.0
                v = float(str(tags[keys["fmps_rating"]][0]).replace(",", "."))
                return max(0, min(5, round(v * 5)))
            if "rating" in keys:                      # foobar2000 u. a.: 1–5, manche Programme 0–100
                v = float(str(tags[keys["rating"]][0]).replace(",", "."))
                return max(0, min(5, round(v / 20) if v > 5 else round(v)))
    except Exception:
        return 0
    return 0


RATING_ID3_EXT = (".mp3", ".mp2", ".aiff", ".aif", ".wav")
RATING_ASF_EXT = (".wma", ".asf")
RATING_VORBIS_EXT = (".flac", ".ogg", ".oga", ".opus")
WMP_POPM = "Windows Media Player 9 Series"


def rating_writable(path):
    return Path(str(path)).suffix.lower() in RATING_ID3_EXT + RATING_ASF_EXT + RATING_VORBIS_EXT


def write_rating(path, stars):
    """Sterne (0–5) so in die Datei schreiben, wie es Windows Media Player tut (MP3: POPM, WMA: WM/SharedUserRating),
    bei FLAC/Ogg/Opus als FMPS_RATING. 0 entfernt die Bewertung. Änderungszeit der Datei bleibt erhalten,
    damit Sicherungs- und Sync-Programme die Datei nicht für neu halten."""
    ext = Path(path).suffix.lower()
    stars = max(0, min(5, int(stars)))
    st = os.stat(path)
    if ext in RATING_ID3_EXT:
        from mutagen.id3 import POPM
        f = mutagen.File(path)                        # MP3, aber auch WAV/AIFF (ID3 steckt dort in einem eigenen Block)
        if f is None:
            raise ValueError("Unbekanntes Dateiformat")
        if f.tags is None:
            f.add_tags()
        old = [fr for fr in f.tags.getall("POPM") if fr.email == WMP_POPM]
        count = getattr(old[0], "count", 0) if old else 0
        f.tags.delall(f"POPM:{WMP_POPM}")
        if stars:
            f.tags.add(POPM(email=WMP_POPM, rating=(0, 1, 64, 128, 196, 255)[stars], count=count))
        f.save()
    elif ext in RATING_ASF_EXT:
        from mutagen.asf import ASF
        f = ASF(path)
        if stars:
            f.tags["WM/SharedUserRating"] = [(0, 1, 25, 50, 75, 99)[stars]]
        elif "WM/SharedUserRating" in f.tags:
            del f.tags["WM/SharedUserRating"]
        f.save()
    elif ext in RATING_VORBIS_EXT:
        f = mutagen.File(path)
        if f.tags is None:
            f.add_tags()
        for k in [k for k in f.tags.keys() if str(k).lower() == "fmps_rating"]:
            del f.tags[k]
        if stars:
            f.tags["FMPS_RATING"] = [f"{stars / 5:.1f}"]
        f.save()
    else:
        raise ValueError("Format ohne Sternbewertung")
    try:
        os.utime(path, (st.st_atime, st.st_mtime))
    except OSError:
        pass


def basic_track(path):
    """Eintrag nur aus dem Dateinamen – für Formate ohne lesbare Tags (z. B. Videos)."""
    ext = Path(path).suffix.lower()
    if ext not in MEDIA_EXT:
        return None
    video = ext in VIDEO_EXT and ext != ".mp4"
    artist = "Unbekannter Interpret"
    album = "Videos" if video else "Unbekanntes Album"
    try:
        size = os.path.getsize(path)
    except OSError:
        size = 0
    return {"path": path, "title": Path(path).stem, "artist": artist, "albumartist": artist, "album": album,
            "year": "", "genre": "Unbekanntes Genre", "composer": "", "track": 0, "disc": 1, "length": 0.0,
            "bitrate": 0, "size": size, "type": ext.lstrip("."), "cover": album_key(artist, album)}


def arg_to_path(a):
    return QUrl(a).toLocalFile() if a.startswith("file:") else os.path.abspath(a)


def write_m3u(path, tracks):
    lines = ["#EXTM3U"]
    for t in tracks:
        lines.append(f"#EXTINF:{int(t.get('length') or -1)},{t.get('artist', '')} - {t.get('title', '')}")
        lines.append(t["path"])
    atomic_write_text(path, "\n".join(lines) + "\n", backup=False)


def read_playlist_file(path):
    """Liest M3U/M3U8/PLS/WPL. Gibt Liste von (Pfad oder URL, Titel) zurück."""
    base = Path(path).parent
    raw = Path(path).read_bytes()
    if Path(path).suffix.lower() in (".wpl", ".zpl"):
        # Windows-Media-Player-Wiedergabeliste (SMIL-XML): <media src="..."/>
        import xml.etree.ElementTree as ET
        try:
            root = ET.fromstring(raw)
        except ET.ParseError:
            return []
        res = []
        for el in root.iter():
            if el.tag.split("}")[-1].lower() == "media" and el.get("src"):
                src = el.get("src")
                if src.startswith(("http://", "https://")):
                    res.append((src, ""))
                    continue
                src = src.replace("\\", "/")
                pth = Path(src) if (Path(src).is_absolute() or re.match(r"^[A-Za-z]:/", src)) else base / src
                res.append((os.path.normpath(str(pth)), ""))
        return res
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    out, title = [], ""
    if Path(path).suffix.lower() == ".pls":
        titles = {}
        for line in text.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                k = k.strip().lower()
                if k.startswith("file"):
                    out.append([v.strip(), k[4:]])
                elif k.startswith("title"):
                    titles[k[5:]] = v.strip()
        return [(u, titles.get(n, "")) for u, n in out]
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            title = line.split(",", 1)[1].strip() if "," in line else ""
            continue
        if line.startswith("#"):
            continue
        if line.startswith(("http://", "https://")):
            out.append((line, title))
        else:
            if line.startswith("file:"):
                line = QUrl(line).toLocalFile()
            line = line.replace("\\", "/")
            pth = Path(line) if Path(line).is_absolute() else (base / line)
            out.append((os.path.normpath(str(pth)), title))
        title = ""
    return out


def stream_track(url, name=""):
    name = name or url
    return {"path": url, "title": name, "artist": "Internetradio", "albumartist": "Internetradio",
            "album": "Internetradio", "year": "", "genre": "Radio", "composer": "", "track": 0, "disc": 1,
            "length": 0.0, "bitrate": 0, "size": 0, "type": "stream", "stream": True,
            "cover": album_key("Internetradio", name)}


# ── Untertitel-Arten in MKV-Dateien (ohne FFmpeg) ─────────────────────────
# Qt Multimedia stürzt bei Bild-Untertiteln (Blu-ray-PGS, DVD-VobSub, DVB) ab. NeoNote liest deshalb die
# Spurtabelle der Matroska-Datei selbst und sperrt diese Spuren.
BITMAP_SUB_CODECS = ("S_HDMV/PGS", "S_VOBSUB", "S_DVBSUB")
_SUB_CODEC_CACHE = {}


def _ebml_vint(f, keep_marker):
    b = f.read(1)
    if not b:
        raise EOFError
    first = b[0]
    n = 1
    while n <= 8 and not first & (0x80 >> (n - 1)):
        n += 1
    if n > 8:
        raise ValueError("EBML")
    val = first if keep_marker else first & (0xFF >> n)
    rest = f.read(n - 1)
    if len(rest) != n - 1:
        raise EOFError
    for c in rest:
        val = (val << 8) | c
    unknown = not keep_marker and val == (1 << (7 * n)) - 1
    return val, unknown


def mkv_subtitle_codecs(path):
    """CodecIDs der Untertitelspuren einer MKV/WebM-Datei in Dateireihenfolge, z. B. ["S_HDMV/PGS", "S_TEXT/UTF8"].
    Leere Liste bei anderen Formaten oder Fehlern."""
    path = str(path)
    if path in _SUB_CODEC_CACHE:
        return _SUB_CODEC_CACHE[path]
    res = []
    try:
        with open(path, "rb") as f:
            eid, _u = _ebml_vint(f, True)
            if eid != 0x1A45DFA3:                      # kein EBML/Matroska
                raise ValueError
            size, _u = _ebml_vint(f, False); f.seek(size, 1)
            eid, _u = _ebml_vint(f, True)
            if eid != 0x18538067:                      # Segment
                raise ValueError
            _ebml_vint(f, False)
            while f.tell() < 64 * 1024 * 1024:         # Spurtabelle steht am Anfang, vor den Clustern
                eid, _u = _ebml_vint(f, True)
                size, unknown = _ebml_vint(f, False)
                if eid == 0x1F43B675 or unknown:       # Cluster erreicht: keine Spurtabelle davor
                    break
                if eid != 0x1654AE6B:                  # nicht „Tracks“: überspringen
                    f.seek(size, 1)
                    continue
                end = f.tell() + size
                while f.tell() < end:
                    tid, _u = _ebml_vint(f, True); tsz, _u = _ebml_vint(f, False)
                    tend = f.tell() + tsz
                    if tid != 0xAE:                    # TrackEntry
                        f.seek(tend)
                        continue
                    ttype, codec = 0, ""
                    while f.tell() < tend:
                        cid, _u = _ebml_vint(f, True); csz, _u = _ebml_vint(f, False)
                        data = f.read(csz)
                        if cid == 0x83:
                            ttype = int.from_bytes(data, "big")
                        elif cid == 0x86:
                            codec = data.decode("ascii", "replace").rstrip("\0")
                    if ttype == 17:                    # Untertitel
                        res.append(codec)
                break
    except (OSError, ValueError, EOFError):
        pass
    _SUB_CODEC_CACHE[path] = res
    return res


def parse_srt(path):
    raw = Path(path).read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    cues = []
    tm = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        lines = block.strip().split("\n")
        for i, line in enumerate(lines):
            mm = tm.search(line)
            if mm:
                g = [int(x) for x in mm.groups()]
                start = ((g[0] * 60 + g[1]) * 60 + g[2]) * 1000 + g[3]
                end = ((g[4] * 60 + g[5]) * 60 + g[6]) * 1000 + g[7]
                body = re.sub(r"<[^>]+>|\{[^}]+\}", "", "\n".join(lines[i + 1:])).strip()
                if body:
                    cues.append((start, end, body))
                break
    cues.sort()
    return cues


def app_icon():
    icon = QIcon()
    for size in (16, 22, 24, 32, 48, 64, 128, 256):
        src = CoverCache.placeholder(size)
        pm = QPixmap(size, size); pm.fill(Qt.transparent)
        p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, size, size), size * 0.2, size * 0.2)
        p.setClipPath(path); p.drawPixmap(0, 0, src); p.end()
        icon.addPixmap(pm)
    return icon


def embedded_cover(path):
    try:
        f = mutagen.File(path)
    except Exception:
        return None
    if f is None:
        return None
    try:
        if getattr(f, "pictures", None):
            return sorted(f.pictures, key=lambda p: p.type != 3)[0].data
        tags = f.tags
        if not tags:
            return None
        for k in list(tags.keys()):
            if str(k).startswith("APIC"):
                return tags[k].data
        if "covr" in tags:
            return bytes(tags["covr"][0])
        if "metadata_block_picture" in tags:
            from mutagen.flac import Picture
            return Picture(base64.b64decode(tags["metadata_block_picture"][0])).data
    except Exception:
        return None
    return None


def folder_cover(path):
    try:
        imgs = [p for p in Path(path).parent.iterdir() if p.suffix.lower() in IMG_EXT]
    except OSError:
        return None
    for name in FOLDER_COVER_NAMES:
        for p in imgs:
            if p.stem.lower() == name or p.stem.lower().startswith(name + "_"):
                return p.read_bytes()
    return imgs[0].read_bytes() if imgs else None


def save_cover(path, key):
    data = embedded_cover(path) or folder_cover(path)
    if not data:
        return False
    img = QImage()
    if not img.loadFromData(data):
        return False
    img = img.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    COVER_DIR.mkdir(parents=True, exist_ok=True)
    return img.save(str(cover_path(key)), "JPG", 90)


def rounded_region(w, h, r):
    """Annäherung eines abgerundeten Rechtecks durch Rechtecke (x, y, b, h) – für die KWin-Blur-Region."""
    if r <= 0:
        return []
    rects = []
    for y in range(r):
        dy = r - y - 0.5
        inset = int(math.ceil(r - math.sqrt(max(0.0, r * r - dy * dy))))
        rects.append((inset, y, w - 2 * inset, 1))
        rects.append((inset, h - 1 - y, w - 2 * inset, 1))
    rects.append((0, r, w, h - 2 * r))
    return rects


class GlassTitle(QFrame):
    """Titelleiste eines durchscheinenden Dialogs: Titel links, Schließen rechts, Ziehen verschiebt."""
    H = 36

    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        self.setObjectName("glassTitle")
        lay = QHBoxLayout(self); lay.setContentsMargins(14, 0, 4, 0); lay.setSpacing(6)
        self.lbl = QLabel(dlg.windowTitle()); self.lbl.setObjectName("glassTitleText")
        self.lbl.setTextFormat(Qt.PlainText)
        self.btn = QToolButton(); self.btn.setObjectName("glassClose"); self.btn.setIconSize(QSize(14, 14))
        self.btn.setIcon(make_icon("close", 14)); self.btn.setToolTip(tr_("Schließen"))
        self.btn.setFocusPolicy(Qt.NoFocus)
        self.btn.clicked.connect(dlg.close)
        lay.addWidget(self.lbl, 1); lay.addWidget(self.btn)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.dlg.windowHandle():
            self.dlg.windowHandle().startSystemMove()
            return
        super().mousePressEvent(e)



class NeoStyle(QProxyStyle):
    """Fusion ohne Symbole auf Dialogknöpfen (KDE setzt sie sonst im Flatpak)."""
    def __init__(self):
        super().__init__(QStyleFactory.create("Fusion"))

    def styleHint(self, hint, opt=None, widget=None, ret=None):
        if hint == QStyle.StyleHint.SH_DialogButtonBox_ButtonsHaveIcons:
            return 0
        return super().styleHint(hint, opt, widget, ret)


def win_topmost(w, on):
    """Windows: Fenster ganz nach oben legen (oder zurück), ohne es neu anzulegen. True bei Erfolg."""
    if not IS_WIN:
        return False
    try:
        import ctypes.wintypes as wt
        swp = ctypes.windll.user32.SetWindowPos
        swp.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
        swp.restype = wt.BOOL
        after = ctypes.c_void_p(-1 if on else -2)          # HWND_TOPMOST / HWND_NOTOPMOST als 64-Bit-Zeiger
        return bool(swp(wt.HWND(int(w.winId())), after, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010))
    except Exception:
        return False


class GlassDialogs(QObject):
    """Dialoge im Look des Hauptfensters (bei eigener Fensterleiste): ohne Systemrahmen, mit eigener Titelleiste,
    durchscheinend mit Weichzeichner und runden Ecken. Gilt für alle Dialoge, auch Rückfragen (QMessageBox)."""
    RADIUS = 10
    EDGE = 6

    def __init__(self, win):
        super().__init__(win)
        self.win = win

    def active(self):
        return (bool(getattr(self.win, "frameless", False)) and os.environ.get("NEONOTE_PLAIN_DIALOGS") != "1"
                and self.win.settings.value("ui/glass_dialogs", True, type=bool))

    def animations(self):
        return self.win.settings.value("ui/animations", True, type=bool)

    def animate_in(self, d):
        """Dialog weich einblenden und dabei ein Stück nach oben gleiten lassen (ca. 0,18 s)."""
        if not self.animations() or getattr(d, "_nn_anim_in", None):
            return
        target = d.pos()
        d.setWindowOpacity(0.35)                # sofort sichtbar, dann kurz aufblenden – wirkt flotter
        grp = QParallelAnimationGroup(d)
        fade = QPropertyAnimation(d, b"windowOpacity", d); fade.setDuration(110)
        fade.setStartValue(0.35); fade.setEndValue(1.0); fade.setEasingCurve(QEasingCurve.OutCubic)
        grp.addAnimation(fade)
        if not d.isMaximized():
            slide = QPropertyAnimation(d, b"pos", d); slide.setDuration(130)
            slide.setStartValue(target + QPoint(0, 8)); slide.setEndValue(target)
            slide.setEasingCurve(QEasingCurve.OutCubic)
            grp.addAnimation(slide)
        d._nn_anim_in = grp
        grp.finished.connect(lambda: (d.setWindowOpacity(1.0), setattr(d, "_nn_anim_in", None)))
        QTimer.singleShot(0, grp.start)       # erst wenn das Fenster seine endgültige Position hat

    def animate_out(self, d, then):
        """Vor dem Schließen kurz ausblenden; then() schließt den Dialog danach wirklich."""
        if not self.animations() or d.property("nnGlass") is not True or not d.isVisible():
            then(); return
        fade = QPropertyAnimation(d, b"windowOpacity", d); fade.setDuration(90)
        fade.setStartValue(d.windowOpacity()); fade.setEndValue(0.0); fade.setEasingCurve(QEasingCurve.InCubic)
        state = {"done": False}

        def finish():
            if state["done"]:
                return
            state["done"] = True
            fade.stop()
            then(); d.setWindowOpacity(1.0)
        fade.finished.connect(finish)
        d._nn_anim_out = fade
        fade.start()
        QTimer.singleShot(400, finish)          # falls die Animation (z. B. verdecktes Fenster, VM) nie endet

    def tips_active(self):
        return (bool(getattr(self.win, "frameless", False))
                and self.win.settings.value("ui/glass_tooltips", True, type=bool))

    @staticmethod
    def radius():
        return 0 if IS_WIN else GlassDialogs.RADIUS        # Windows 11 rundet selbst

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == QEvent.ToolTip and obj.isWidgetType():
            # Kurzinfos getrennt schaltbar: über Knöpfen (Standard an) und über Titeln/Alben in Listen (Standard aus)
            in_list = isinstance(obj, QAbstractItemView) or isinstance(obj.parent(), QAbstractItemView)
            key, default = ("ui/tips_lists", False) if in_list else ("ui/tips_buttons", True)
            if not self.win.settings.value(key, default, type=bool):
                return True                         # abgeschaltet (Einstellungen ▸ Darstellung)
        if (t == QEvent.Show and IS_WIN and obj.isWidgetType() and obj.isWindow() and obj is not self.win
                and getattr(self.win, "on_top", False) and not getattr(self.win, "_ontop_suspended", False)
                and obj.windowType() in (Qt.Dialog, Qt.Window, Qt.Sheet) and not obj.property("nnNoTop")):
            # sonst öffnet sich das Fenster HINTER dem Hauptfenster – ist es modal, wirkt NeoNote eingefroren
            QTimer.singleShot(0, lambda o=obj: win_topmost(o, True))
        if t in (QEvent.Polish, QEvent.Show, QEvent.Resize) and obj.isWidgetType() and (obj.inherits("QTipLabel") or isinstance(obj, QMenu)):
            if t == QEvent.Resize:
                if obj.property("nnTip") is True and obj.isVisible() and self.tips_active():
                    win_popup_shape(obj, (obj.property("nnR") or 0))
                return False
            self.tooltip(obj, t)
            if t == QEvent.Show and not IS_WIN and obj.property("nnTip") is True and self.tips_active():
                win_popup_shape(obj, (obj.property("nnR") or 0))
            return False
        if t == QEvent.Polish:
            if (isinstance(obj, QDialog) and obj.isWindow() and obj.property("nnGlass") is None
                    and not isinstance(obj, (QFileDialog, QColorDialog)) and self.active()):
                self.convert(obj)
            return False
        if not isinstance(obj, QDialog) or obj.property("nnGlass") is not True:
            return False
        if t == QEvent.Paint:
            self.paint(obj)
        elif t in (QEvent.Resize, QEvent.Show):
            tb = getattr(obj, "_nn_title", None)
            if tb is not None:
                tb.setGeometry(0, 0, obj.width(), GlassTitle.H); tb.raise_()
            if t == QEvent.Show and not ev.spontaneous():
                self.animate_in(obj)
            if t == QEvent.Show or not getattr(obj, "_nn_blur_t", None):
                QTimer.singleShot(0, lambda o=obj: self.blur(o))
            else:
                obj._nn_blur_t.start()
        elif t == QEvent.WindowTitleChange and getattr(obj, "_nn_title", None):
            obj._nn_title.lbl.setText(obj.windowTitle())
        elif t in (QEvent.HoverMove, QEvent.MouseButtonPress, QEvent.HoverLeave) and self.resizable(obj):
            if t == QEvent.HoverLeave:
                obj.unsetCursor()
                return False
            e = self.edges(obj, ev.position().toPoint())
            if t == QEvent.HoverMove:
                L, R, Tp, B = Qt.LeftEdge, Qt.RightEdge, Qt.TopEdge, Qt.BottomEdge
                cur = (Qt.SizeFDiagCursor if e in (L | Tp, R | B) else Qt.SizeBDiagCursor if e in (R | Tp, L | B)
                       else Qt.SizeHorCursor if e & (L | R) else Qt.SizeVerCursor if e & (Tp | B) else None)
                obj.setCursor(cur) if cur is not None else obj.unsetCursor()
            elif ev.button() == Qt.LeftButton and e and obj.windowHandle():
                obj.windowHandle().startSystemResize(e)
                return True
        return False

    def tooltip(self, tip, t):
        """Kurzinfos (Tooltips) und Menüs im Glas-Look: durchscheinend, runde Ecken, Weichzeichner."""
        if t == QEvent.Polish:
            if tip.property("nnTip") is not None or not self.tips_active():
                return
            tip.setProperty("nnTip", True)
            created = tip.testAttribute(Qt.WA_WState_Created)
            tip.setAttribute(Qt.WA_TranslucentBackground)
            if created:
                tip.windowHandle().destroy()      # neu anlegen, damit das Fenster einen Alphakanal bekommt
            # Stil schon jetzt setzen: Qt misst die Kurzinfo vor dem Anzeigen – mit dem Glas-Stil (mehr Innenabstand)
            # erst beim Anzeigen wäre sie ein paar Pixel zu schmal und lange Texte abgeschnitten
        if tip.property("nnTip") is not True:
            return
        if not self.tips_active():                 # abgeschaltet: wieder der schlichte, deckende Kasten
            tip.setStyleSheet("")
            return
        blur = bool(self.win.theme_dict.get("blur")) and glass_supported()
        glass = glass_supported()
        bg = QColor(T.solid)
        if isinstance(tip, QMenu):
            r = GlassDialogs.RADIUS
            bg.setAlphaF(T.alpha if blur else max(T.alpha, 0.9))
            ss = (f"QMenu {{ background: {css(bg)}; color: {css(T.fg)}; border: 1px solid {css(T.ov(0.16))};"
                  f" border-radius: {r}px; padding: 5px; }}")
        else:
            # Kurzinfos fast deckend: gut lesbar und überall gleich hell – je nach Zeitpunkt bekommt das Fenster
            # unter KDE/XWayland mal keinen Alphakanal, dann würde eine stark durchscheinende Farbe auf einem hellen
            # Grund landen und die Kurzinfo heller wirken als sonst
            # Windows: eckig – runde Kurzinfos zeigten dort je nach Fenster graue Ecken oder einen Systemrahmen
            r = 0 if IS_WIN else max(GlassDialogs.RADIUS - 4, 4)
            bg.setAlphaF(0.93 if glass else 1.0)
            pal = tip.palette()                    # Untergrund ohne Alphakanal: dieselbe dunkle Farbe statt Hellgrau
            for role in (QPalette.ToolTipBase, QPalette.Window, QPalette.Base):
                pal.setColor(role, QColor(T.solid))
            pal.setColor(QPalette.ToolTipText, QColor(T.fg))
            tip.setPalette(pal)
            ss = (f"QToolTip {{ background: {css(bg)}; color: {css(T.fg)}; border: 1px solid {css(T.ov(0.05 if IS_WIN else 0.09))};"
                  f" border-radius: {r}px; padding: 1px 4px; }}")
        if tip.styleSheet() != ss:                 # nur bei Änderung – ein neuer Stil löst sonst wieder ein Polish aus
            tip.setStyleSheet(ss)
        tip._nn_r = r
        tip.setProperty("nnR", r)                  # Qt-Eigenschaft: bleibt, auch wenn PySide ein neues Python-Objekt liefert
        if isinstance(tip, QLabel) and not tip.alignment() & Qt.AlignHCenter:
            tip.setAlignment(Qt.AlignCenter)       # gleicher Abstand links und rechts, auch wenn Qt großzügig misst
        if t == QEvent.Show and not isinstance(tip, QMenu):
            hint = tip.sizeHint()
            if tip.width() < hint.width() or tip.height() < hint.height():
                g = tip.geometry()
                g.setSize(g.size().expandedTo(hint))
                scr = QGuiApplication.screenAt(g.center()) or tip.screen()
                if scr is not None:                # nicht über den Bildschirmrand hinausragen
                    a = scr.availableGeometry()
                    g.moveRight(min(g.right(), a.right())); g.moveBottom(min(g.bottom(), a.bottom()))
                    g.moveLeft(max(g.left(), a.left())); g.moveTop(max(g.top(), a.top()))
                tip.setGeometry(g)

        if t != QEvent.Show:                       # Form und Weichzeichner erst, wenn das Fenster wirklich erscheint
            return

        def shape():
            try:
                if tip.isVisible():
                    set_window_blur(tip, blur, r)
                    win_popup_shape(tip, r)
            except RuntimeError:                   # Menü/Kurzinfo inzwischen gelöscht
                pass
        QTimer.singleShot(0, shape)

    @staticmethod
    def resizable(d):
        return d.minimumSize() != d.maximumSize() and not isinstance(d, QMessageBox)

    def edges(self, d, pos):
        m, e = self.EDGE, Qt.Edges()
        if pos.x() <= m: e |= Qt.LeftEdge
        if pos.x() >= d.width() - m: e |= Qt.RightEdge
        if pos.y() <= m: e |= Qt.TopEdge
        if pos.y() >= d.height() - m: e |= Qt.BottomEdge
        return e

    def convert(self, d):
        d.setProperty("nnGlass", True)
        created = d.testAttribute(Qt.WA_WState_Created)
        d.setAttribute(Qt.WA_TranslucentBackground)
        d.setAttribute(Qt.WA_Hover)
        d.setWindowFlags(d.windowFlags() | Qt.FramelessWindowHint)
        if created and not IS_WIN:
            # X11 wählt die Farbtiefe (mit/ohne Alphakanal) nur beim Anlegen des Fensters: schon angelegte
            # Dialoge neu anlegen, sonst bleiben sie deckend und die runden Ecken schwarz
            d.windowHandle().destroy()
        d.style().unpolish(d); d.style().polish(d)
        tb = GlassTitle(d)
        d._nn_title = tb
        lay = d.layout()
        if lay is not None:
            m = lay.contentsMargins()
            lay.setContentsMargins(max(m.left(), 4), m.top() + GlassTitle.H, max(m.right(), 4), max(m.bottom(), 4))
        tb.setGeometry(0, 0, max(d.width(), 100), GlassTitle.H)
        d._nn_blur_t = QTimer(d, singleShot=True, interval=120)
        d._nn_blur_t.timeout.connect(lambda: self.blur(d))

    def blur(self, d):
        if d.isVisible():
            set_window_blur(d, bool(self.win.theme_dict.get("blur")), self.radius())

    def paint(self, d):
        p = QPainter(d)
        p.setRenderHint(QPainter.Antialiasing)
        bg = QColor(T.solid)
        bg.setAlphaF(T.alpha)              # gleiche Deckkraft wie das Hauptfenster (Regler in den Einstellungen)
        r = self.radius()
        rect = QRectF(d.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(T.ov(0.16), 1)); p.setBrush(bg)
        if r:
            p.setCompositionMode(QPainter.CompositionMode_Source)
            p.drawRoundedRect(rect, r, r)
        else:
            p.setCompositionMode(QPainter.CompositionMode_Source)
            p.drawRect(rect)
        p.end()


def win_popup_shape(widget, radius):
    """Windows: Kurzinfo/Menü selbst abrunden – eigener runder Fensterbereich statt der DWM-Ecken (die bei
    durchscheinenden Fenstern eckig bleiben) und ohne den harten Klassen-Schatten (CS_DROPSHADOW).
    Linux: zusätzlich in die runde Form zuschneiden – kommt das Fenster einmal ohne Durchsichtigkeit an
    (KDE über XWayland, je nach Zeitpunkt), bleiben die Ecken trotzdem rund statt eckig gefüllt."""
    if not IS_WIN:
        if radius <= 0 or widget.width() < 4:
            return
        key = f"{widget.width()}x{widget.height()}r{radius}"
        if widget.property("nnMaskKey") != key:
            path = QPainterPath()
            path.addRoundedRect(QRectF(0, 0, widget.width(), widget.height()), radius, radius)
            widget.setMask(QRegion(path.toFillPolygon().toPolygon()))
            widget.setProperty("nnMaskKey", key)
        return
    try:
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        hwnd = wintypes.HWND(int(widget.winId()))
        pref = ctypes.c_int(1)                                   # DWMWCP_DONOTROUND
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
        # Windows 11 zieht um jedes Fenster einen eckigen 1-px-Rahmen; in den durchsichtigen Ecken sah man ihn als
        # kleine graue Ecken. DWMWA_BORDER_COLOR = 34, DWMWA_COLOR_NONE = 0xFFFFFFFE (Windows 10 ignoriert das)
        nob = ctypes.c_uint(0xFFFFFFFE)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(nob), ctypes.sizeof(nob))
        get = user32.GetClassLongPtrW; get.restype = ctypes.c_size_t; get.argtypes = [wintypes.HWND, ctypes.c_int]
        put = user32.SetClassLongPtrW; put.restype = ctypes.c_size_t
        put.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_size_t]
        style = get(hwnd, -26)                                   # GCL_STYLE
        if style & 0x00020000:                                   # CS_DROPSHADOW
            put(hwnd, -26, style & ~0x00020000)
        dpr = widget.devicePixelRatioF()
        w, h, r = int(widget.width() * dpr), int(widget.height() * dpr), int(round(radius * dpr))
        key = f"{int(widget.winId())}:{w}x{h}r{r}"
        if widget.property("nnRgnKey") != key:
            rgn = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, w + 1, h + 1, 2 * r, 2 * r)
            user32.SetWindowRgn(hwnd, rgn, True)
            widget.setProperty("nnRgnKey", key)
    except Exception:
        pass


def set_window_blur(widget, on, radius=0):
    """Weichzeichner hinter dem Fenster: KWin unter Linux, DWM unter Windows 10/11."""
    on = on and not SAFE_MODE and glass_supported()   # sicherer Modus: keine Effekte des Fenstermanagers
    if IS_WIN:
        return set_win_blur(widget, on, radius)
    return set_kde_blur(widget, on, radius)


def win_titlebar_color(widget):
    """Windows 11: Titelleiste eines Fensters mit Systemrahmen in der Farbe der Fensterfläche (durchgehende Fläche).
    DWMWA_USE_IMMERSIVE_DARK_MODE = 20, BORDER_COLOR = 34, CAPTION_COLOR = 35, TEXT_COLOR = 36.
    Windows 10 kennt nur den dunklen Modus, die Farben ignoriert es."""
    if not IS_WIN:
        return
    try:
        hwnd = ctypes.c_void_p(int(widget.winId()))
        bg, fg = QColor(T.solid), QColor(T.fg)
        dwm = ctypes.windll.dwmapi
        dark = ctypes.c_int(1 if bg.lightness() < 128 else 0)
        dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))
        for attr, col in ((35, bg), (34, bg), (36, fg)):
            ref = ctypes.c_uint(col.red() | (col.green() << 8) | (col.blue() << 16))
            dwm.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(ref), ctypes.sizeof(ref))
    except Exception:
        pass


class DialogTitleStyler(QObject):
    """Gibt jedem Dialog beim Anzeigen die passende Titelleiste (nur Windows)."""

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Show and isinstance(obj, QDialog) and obj.isWindow() and not obj.property("nnGlass"):
            win_titlebar_color(obj)
        return False


def set_win_blur(widget, on, radius=0):
    try:
        from ctypes import wintypes
        hwnd = wintypes.HWND(int(widget.winId()))
        user32 = ctypes.windll.user32

        class ACCENT(ctypes.Structure):
            _fields_ = [("AccentState", ctypes.c_int), ("AccentFlags", ctypes.c_int),
                        ("GradientColor", ctypes.c_uint), ("AnimationId", ctypes.c_int)]

        class WCAD(ctypes.Structure):
            _fields_ = [("Attribute", ctypes.c_int), ("Data", ctypes.c_void_p), ("SizeOfData", ctypes.c_size_t)]

        # Windows 11: runde Ecken vom System (DWMWA_WINDOW_CORNER_PREFERENCE = 33, DWMWCP_ROUND = 2)
        # Nicht für Kurzinfos und Menüs: die rundet win_popup_shape selbst – mit DWM-Rundung kämen
        # dort graue Ecken und ein Systemrahmen dazu
        try:
            if widget.windowType() in (Qt.ToolTip, Qt.Popup):
                raise StopIteration
            win = widget.window()
            rounded = not (win.isMaximized() or win.isFullScreen() or getattr(win, "_fs", False))
            corner = 2 if rounded else 1
            want = f"{int(widget.winId())}:{corner}"
            if widget.property("nnCorner") != want:
                pref = ctypes.c_int(corner)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
                widget.setProperty("nnCorner", want)
        except (Exception, StopIteration):
            pass
        # Nur ändern, was sich wirklich geändert hat: jedes erneute Setzen (vor allem SetWindowRgn)
        # zeichnet das ganze Fenster neu – beim Ziehen der Fenstergröße sah man das als Flackern.
        dpr = widget.devicePixelRatioF()
        w, h = int(widget.width() * dpr), int(widget.height() * dpr)
        r = int(round(radius * dpr))
        rgn_key = (w, h, r) if (on and r > 0) else None
        last = widget.property("nnWinBlur")         # Qt-Eigenschaft: bleibt, auch wenn PySide ein neues Python-Objekt liefert
        last = tuple(json.loads(last)) if last else None
        if last and last[2] is not None:
            last = (last[0], last[1], tuple(last[2]))
        key = (int(widget.winId()), bool(on), rgn_key)
        if last == key:
            return True
        if last is None or last[0] != key[0] or last[1] != key[1]:
            accent = ACCENT(3 if on else 0, 0, 0, 0)            # 3 = ACCENT_ENABLE_BLURBEHIND
            data = WCAD(19, ctypes.cast(ctypes.pointer(accent), ctypes.c_void_p), ctypes.sizeof(accent))
            user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))
        # Weichzeichner nur innerhalb der runden Ecken: Fensterbereich abrunden
        if rgn_key is not None:
            rgn = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, w + 1, h + 1, 2 * r, 2 * r)
            user32.SetWindowRgn(hwnd, rgn, True)
            widget.setProperty("nnRgnKey", None)       # Bereich neu gesetzt: win_popup_shape soll seinen wieder setzen
        elif last is None or last[0] != key[0] or last[2] is not None:
            user32.SetWindowRgn(hwnd, None, True)
            widget.setProperty("nnRgnKey", None)
        widget.setProperty("nnWinBlur", json.dumps(key))
        return True
    except Exception:
        return False


def x11_normal_window(widget):
    """Qt kennzeichnet rahmenlose Fenster unter X11 zusätzlich als _KDE_NET_WM_WINDOW_TYPE_OVERRIDE.
    KWin zeigt solche Fenster nicht in der Fensterleiste. Vor dem Anzeigen nur „normales Fenster“ eintragen."""
    if IS_WIN or QGuiApplication.platformName() != "xcb":
        return False
    try:
        lib = ctypes.util.find_library("X11")
        if not lib:
            return False
        x = ctypes.cdll.LoadLibrary(lib)
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XInternAtom.restype = ctypes.c_ulong
        x.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        x.XChangeProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong,
                                      ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
        x.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        x.XCloseDisplay.argtypes = [ctypes.c_void_p]
        dpy = x.XOpenDisplay(None)
        if not dpy:
            return False
        prop = x.XInternAtom(dpy, b"_NET_WM_WINDOW_TYPE", 0)
        normal = x.XInternAtom(dpy, b"_NET_WM_WINDOW_TYPE_NORMAL", 0)
        data = (ctypes.c_long * 1)(normal)
        x.XChangeProperty(dpy, int(widget.winId()), prop, 4, 32, 0, data, 1)     # 4 = XA_ATOM, 0 = Replace
        x.XSync(dpy, 0)
        x.XCloseDisplay(dpy)
        return True
    except Exception:
        return False


def x11_keep_above(widget, on):
    """X11/XWayland: „Immer im Vordergrund“ über _NET_WM_STATE beim Fenstermanager anfragen – ohne die Qt-Fensterflags
    zu ändern (das legt das Fenster neu an und verliert Durchsichtigkeit, Weichzeichner und Fenstertyp)."""
    if IS_WIN or QGuiApplication.platformName() != "xcb":
        return False
    try:
        lib = ctypes.util.find_library("X11")
        if not lib:
            return False
        x = ctypes.cdll.LoadLibrary(lib)
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XInternAtom.restype = ctypes.c_ulong
        x.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        x.XDefaultRootWindow.restype = ctypes.c_ulong
        x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        x.XCloseDisplay.argtypes = [ctypes.c_void_p]

        class XClientMessageEvent(ctypes.Structure):
            _fields_ = [("type", ctypes.c_int), ("serial", ctypes.c_ulong), ("send_event", ctypes.c_int),
                        ("display", ctypes.c_void_p), ("window", ctypes.c_ulong), ("message_type", ctypes.c_ulong),
                        ("format", ctypes.c_int), ("data", ctypes.c_long * 5)]

        class XEvent(ctypes.Union):
            _fields_ = [("xclient", XClientMessageEvent), ("pad", ctypes.c_long * 24)]

        x.XSendEvent.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_long, ctypes.POINTER(XEvent)]
        dpy = x.XOpenDisplay(None)
        if not dpy:
            return False
        ev = XEvent()
        ev.xclient.type = 33                                   # ClientMessage
        ev.xclient.send_event = 1
        ev.xclient.display = dpy
        ev.xclient.window = int(widget.winId())
        ev.xclient.message_type = x.XInternAtom(dpy, b"_NET_WM_STATE", 0)
        ev.xclient.format = 32
        ev.xclient.data[0] = 1 if on else 0                    # _NET_WM_STATE_ADD / _REMOVE
        ev.xclient.data[1] = x.XInternAtom(dpy, b"_NET_WM_STATE_ABOVE", 0)
        ev.xclient.data[3] = 1                                 # Quelle: normales Programm
        x.XSendEvent(dpy, x.XDefaultRootWindow(dpy), 0, (1 << 19) | (1 << 20), ctypes.byref(ev))
        x.XSync(dpy, 0)
        x.XCloseDisplay(dpy)
        return True
    except Exception:
        return False


def set_kde_blur(widget, on, radius=0):
    """Weichzeichner hinter dem Fenster (KWin). Funktioniert für X11/XWayland-Fenster."""
    if QGuiApplication.platformName() != "xcb":
        if on and not getattr(set_kde_blur, "_noted", False):
            set_kde_blur._noted = True
            crash_note(f"Weichzeichner nicht möglich: Anzeige läuft über {QGuiApplication.platformName()} statt xcb")
        return False
    try:
        lib = ctypes.util.find_library("X11")
        if not lib:
            return False
        x = ctypes.cdll.LoadLibrary(lib)
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XInternAtom.restype = ctypes.c_ulong
        x.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        x.XChangeProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong,
                                      ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
        x.XDeleteProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
        x.XFlush.argtypes = [ctypes.c_void_p]
        x.XCloseDisplay.argtypes = [ctypes.c_void_p]
        dpy = x.XOpenDisplay(None)
        if not dpy:
            return False
        atom = x.XInternAtom(dpy, b"_KDE_NET_WM_BLUR_BEHIND_REGION", 0)
        wid = int(widget.winId())
        if on:
            dpr = widget.devicePixelRatioF()
            rects = rounded_region(int(widget.width() * dpr), int(widget.height() * dpr), int(round(radius * dpr)))
            if rects:
                flat = [int(v) for rc in rects for v in rc]
                data = (ctypes.c_long * len(flat))(*flat)
                x.XChangeProperty(dpy, wid, atom, 6, 32, 0, data, len(flat))
            else:
                data = (ctypes.c_long * 1)(0)
                x.XChangeProperty(dpy, wid, atom, 6, 32, 0, data, 0)   # leere Region = ganzes Fenster
        else:
            x.XDeleteProperty(dpy, wid, atom)
        x.XFlush(dpy)
        x.XCloseDisplay(dpy)
        return True
    except Exception:
        return False


# ════════════════════════════════════════════════════════════════════════════
#  Online-Informationen: MusicBrainz + Cover Art Archive
# ════════════════════════════════════════════════════════════════════════════
def _setup_tls():
    """Zertifikate für alle HTTPS-Abfragen: die des Systems plus die mitgelieferte certifi-Liste.
    Hintergrund: Python liest unter Windows nur die schon vorhandenen Stammzertifikate. Frische Systeme
    (z. B. Windows-Sandbox) laden fehlende erst nach, wenn ein Browser sie braucht – NeoNote bekam dann
    „certificate verify failed“ und meldete „Keine Verbindung zu GitHub“."""
    try:
        import ssl
        import certifi
        where = certifi.where()

        def ctx_factory(*a, **kw):
            ctx = ssl.create_default_context(*a, **kw)
            try:
                ctx.load_verify_locations(cafile=where)
            except Exception:
                pass
            return ctx
        ssl._create_default_https_context = ctx_factory
    except Exception:
        pass


_setup_tls()

MB_URL = "https://musicbrainz.org/ws/2/"
CAA_URL = "https://coverartarchive.org/"
USER_AGENT = f"NeoNote/{APP_VERSION} ( Linux-Musikplayer )"
_mb_lock = threading.Lock()
_mb_last = [0.0]
UNKNOWN = ("", "Unbekanntes Genre", "Unbekanntes Album", "Unbekannter Interpret")


class OnlineError(Exception):
    pass


def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def mb_get(path, **params):
    """Anfrage an MusicBrainz – höchstens eine pro Sekunde, wie von MusicBrainz verlangt."""
    params["fmt"] = "json"
    url = MB_URL + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        with _mb_lock:
            wait = 1.1 - (time.monotonic() - _mb_last[0])
            if wait > 0:
                time.sleep(wait)
            _mb_last[0] = time.monotonic()
        try:
            return json.loads(http_get(url))
        except urllib.error.HTTPError as e:
            if e.code in (503, 429) and attempt < 3:
                time.sleep(2 + attempt * 2)
                continue
            if e.code == 404:
                return None
            raise OnlineError(tr_("MusicBrainz antwortet mit Fehler {0}.").format(e.code))
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise OnlineError(tr_("Keine Verbindung zu MusicBrainz ({0}).").format(getattr(e, 'reason', e)))
    raise OnlineError(tr_("MusicBrainz ist gerade ausgelastet. Bitte später noch einmal versuchen."))


def _phrase(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _words(s):
    special = set('+-&|!(){}[]^"~*?:\\/')
    return "".join("\\" + c if c in special else c for c in s).strip()


def _credit(ac):
    return "".join(c.get("name", "") + c.get("joinphrase", "") for c in (ac or [])) or ""


def _summary(r):
    media = r.get("media") or []
    fmts = []
    for m in media:
        f = m.get("format") or "?"
        if f not in fmts:
            fmts.append(f)
    labels = [li.get("label", {}).get("name", "") for li in (r.get("label-info") or []) if li.get("label")]
    return {
        "id": r["id"], "title": r.get("title", ""), "artist": _credit(r.get("artist-credit")),
        "year": (r.get("date") or "")[:4], "country": r.get("country") or "",
        "tracks": r.get("track-count") or sum(m.get("track-count", 0) for m in media),
        "format": (f"{len(media)}× " if len(media) > 1 else "") + ", ".join(fmts),
        "label": labels[0] if labels else "", "score": int(r.get("score", 0) or 0),
        "rgid": (r.get("release-group") or {}).get("id", ""),
        "type": (r.get("release-group") or {}).get("primary-type") or "",
    }


def mb_search(album, artist, fuzzy=False):
    a = _words(album) if fuzzy else _phrase(album)
    q = f"release:({a})" if fuzzy else f"release:{a}"
    if artist and artist not in UNKNOWN:
        q += f" AND artist:{_phrase(artist)}"
    data = mb_get("release/", query=q, limit=25) or {}
    res = [_summary(r) for r in data.get("releases", [])]
    res.sort(key=lambda r: -r["score"])
    return res


def _genre_name(g):
    return " ".join("-".join(p[:1].upper() + p[1:] for p in w.split("-")) for w in g.split())


def mb_release(mbid):
    r = mb_get(f"release/{mbid}", inc="recordings+release-groups+labels+artist-credits+genres")
    if not r:
        raise OnlineError(tr_("Album bei MusicBrainz nicht gefunden."))
    rg = r.get("release-group") or {}
    genres = sorted(r.get("genres") or [], key=lambda g: -g.get("count", 0))
    if not genres and rg.get("id"):
        g2 = mb_get(f"release-group/{rg['id']}", inc="genres") or {}
        genres = sorted(g2.get("genres") or [], key=lambda g: -g.get("count", 0))
    tracks = []
    for m in r.get("media") or []:
        for t in m.get("tracks") or []:
            try:
                pos = int(t.get("number") or t.get("position") or 0)
            except ValueError:
                pos = int(t.get("position") or 0)
            tracks.append({"disc": int(m.get("position") or 1), "pos": pos,
                           "title": t.get("title") or (t.get("recording") or {}).get("title", ""),
                           "length": (t.get("length") or 0) / 1000.0})
    labels = [li.get("label", {}).get("name", "") for li in (r.get("label-info") or []) if li.get("label")]
    return {
        "id": r["id"], "rgid": rg.get("id", ""), "title": r.get("title", ""),
        "artist": _credit(r.get("artist-credit")),
        "year": (r.get("date") or rg.get("first-release-date") or "")[:4],
        "genre": _genre_name(genres[0]["name"]) if genres else "",
        "label": labels[0] if labels else "", "tracks": tracks,
    }


def caa_cover(mbid, rgid="", size=500):
    """Lädt das Frontcover aus dem Cover Art Archive (erst Release, dann Release-Gruppe)."""
    urls = [f"{CAA_URL}release/{mbid}/front-{size}"]
    if rgid:
        urls.append(f"{CAA_URL}release-group/{rgid}/front-{size}")
    for url in urls:
        try:
            return http_get(url, timeout=30)
        except urllib.error.HTTPError as e:
            if e.code in (404, 400):
                continue
            raise OnlineError(tr_("Cover Art Archive antwortet mit Fehler {0}.").format(e.code))
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise OnlineError(tr_("Keine Verbindung zum Cover Art Archive ({0}).").format(getattr(e, 'reason', e)))
    return None


def pick_match(results, n_tracks):
    """Automatische Auswahl: guter Treffer mit gleicher Titelanzahl, sonst nur sehr sichere Treffer."""
    for r in results:
        if r["score"] >= 85 and r["tracks"] == n_tracks:
            return r
    for r in results:
        if r["score"] >= 95 and abs(r["tracks"] - n_tracks) <= 2:
            return r
    return None


def plan_changes(album, rel, overwrite=False):
    """Vergleicht die lokalen Titel mit dem MusicBrainz-Album. Ergebnis: {pfad: {feld: wert}}."""
    flat = rel["tracks"]
    local = album["tracks"]
    multi = len({r["disc"] for r in flat}) > 1
    changes = {}
    for i, t in enumerate(local):
        r = None
        if t.get("track"):
            r = next((x for x in flat if x["pos"] == t["track"] and (x["disc"] == t.get("disc", 1) or not multi)), None)
            if r and not overwrite and SequenceMatcher(None, r["title"].lower(), t["title"].lower()).ratio() < 0.35 \
                    and t["title"] != Path(t["path"]).stem:
                r = None   # Nummer passt, Titel aber gar nicht – lieber über den Namen suchen
        if r is None and len(flat) == len(local) and not any(x.get("track") for x in local):
            r = flat[i]
        if r is None:
            best = max(flat, key=lambda x: SequenceMatcher(None, x["title"].lower(), t["title"].lower()).ratio(),
                       default=None)
            if best and SequenceMatcher(None, best["title"].lower(), t["title"].lower()).ratio() >= 0.6:
                r = best
        ch = {}

        def want(field, new, missing):
            if new and (overwrite or missing) and str(t.get(field, "")) != str(new):
                ch[field] = new

        want("year", rel["year"], not t.get("year"))
        want("genre", rel["genre"], t.get("genre") in UNKNOWN)
        if r:
            want("track", r["pos"], not t.get("track"))
            if multi:
                want("disc", r["disc"], t.get("disc", 1) == 1 and r["disc"] != 1)
            want("title", r["title"], t["title"] == Path(t["path"]).stem)
        if ch:
            changes[t["path"]] = ch
    return changes


def image_from_mime(md):
    """Bilddaten aus Drag & Drop oder Zwischenablage: Bilddatei, Bild aus dem Browser oder Bild-URL."""
    if md is None:
        return None
    if md.hasUrls():
        for u in md.urls():
            if u.isLocalFile() and Path(u.toLocalFile()).suffix.lower() in IMG_EXT:
                try:
                    return Path(u.toLocalFile()).read_bytes()
                except OSError:
                    continue
    if md.hasImage():
        img = QImage(md.imageData())
        if not img.isNull():
            buf = QBuffer(); buf.open(QBuffer.WriteOnly); img.save(buf, "PNG")
            return bytes(buf.data())
    if md.hasUrls():
        for u in md.urls():
            if u.scheme() in ("http", "https"):
                try:
                    import urllib.request
                    req = urllib.request.Request(u.toString(), headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"})
                    with urllib.request.urlopen(req, timeout=10) as r:
                        data = r.read(15 * 1024 * 1024)
                    if QImage.fromData(data).isNull():
                        continue
                    return data
                except Exception:
                    continue
    return None


def mime_has_image(md):
    if md is None:
        return False
    if md.hasImage():
        return True
    for u in md.urls() if md.hasUrls() else []:
        if u.isLocalFile() and Path(u.toLocalFile()).suffix.lower() in IMG_EXT:
            return True
        if u.scheme() in ("http", "https") and re.search(r"\.(jpe?g|png|webp|bmp)(\?|$)", u.path() + "?", re.I):
            return True
    return False


def normalize_jpeg(data, max_size=1200):
    img = QImage()
    if not data or not img.loadFromData(data):
        return None
    if max(img.width(), img.height()) > max_size:
        img = img.scaled(max_size, max_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    buf = QBuffer()
    buf.open(QBuffer.WriteOnly)
    img.convertToFormat(QImage.Format_RGB32).save(buf, "JPG", 92)
    return bytes(buf.data())


def write_tags(path, ch):
    from mutagen.asf import ASF
    from mutagen.id3 import ID3, TALB, TCOM, TCON, TDRC, TIT2, TPE1, TPE2, TPOS, TRCK
    f = mutagen.File(path)
    if f is None:
        raise ValueError(tr_("Unbekanntes Dateiformat"))
    if isinstance(f, ASF):
        m = {"year": "WM/Year", "genre": "WM/Genre", "track": "WM/TrackNumber", "disc": "WM/PartOfSet", "title": "Title",
             "artist": "Author", "albumartist": "WM/AlbumArtist", "album": "WM/AlbumTitle", "composer": "WM/Composer"}
        for k, v in ch.items():
            f.tags[m[k]] = [str(v)]
        f.save()
        return
    if f.tags is None:
        f.add_tags()
    if isinstance(f.tags, ID3):                                       # MP3, WAV, AIFF
        frames = {"year": TDRC, "genre": TCON, "track": TRCK, "disc": TPOS, "title": TIT2,
                  "artist": TPE1, "albumartist": TPE2, "album": TALB, "composer": TCOM}
        for k, v in ch.items():
            cls = frames[k]
            f.tags.setall(cls.__name__, [cls(encoding=3, text=[str(v)])])
        f.save()
        return
    e = mutagen.File(path, easy=True)                                 # FLAC, Ogg, Opus, M4A …
    if e.tags is None:
        e.add_tags()
    m = {"year": "date", "genre": "genre", "track": "tracknumber", "disc": "discnumber", "title": "title",
         "artist": "artist", "albumartist": "albumartist", "album": "album", "composer": "composer"}
    for k, v in ch.items():
        if v in ("", 0) and k in ("year", "track", "disc", "composer", "genre"):
            try:
                del e[m[k]]
            except KeyError:
                pass
        else:
            e[m[k]] = [str(v)]
    e.save()


def embed_cover(path, jpg):
    from mutagen.flac import FLAC, Picture
    from mutagen.id3 import APIC, ID3
    from mutagen.mp4 import MP4, MP4Cover
    from mutagen.oggopus import OggOpus
    from mutagen.oggvorbis import OggVorbis
    f = mutagen.File(path)
    if f is None:
        raise ValueError(tr_("Unbekanntes Dateiformat"))

    def picture():
        pic = Picture()
        pic.type, pic.mime, pic.desc, pic.data = 3, "image/jpeg", tr_("Cover"), jpg
        return pic

    if isinstance(f, FLAC):
        f.clear_pictures(); f.add_picture(picture())
    elif isinstance(f, MP4):
        if f.tags is None:
            f.add_tags()
        f.tags["covr"] = [MP4Cover(jpg, imageformat=MP4Cover.FORMAT_JPEG)]
    elif isinstance(f, (OggVorbis, OggOpus)):
        f["metadata_block_picture"] = [base64.b64encode(picture().write()).decode("ascii")]
    else:
        if f.tags is None:
            f.add_tags()
        if not isinstance(f.tags, ID3):
            raise ValueError(tr_("Dieses Format unterstützt keine eingebetteten Cover"))
        f.tags.delall("APIC")
        f.tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc=tr_("Cover"), data=jpg))
    f.save()


def with_pending(album, changes, pending):
    """Ergänzt die Änderungen um Angaben, die bisher nur in der Bibliothek gespeichert waren."""
    out = {p: dict(c) for p, c in changes.items()}
    for t in album["tracks"]:
        pend = pending.get(t["path"])
        if pend:
            out[t["path"]] = {**pend, **out.get(t["path"], {})}
    return out


def write_album(album, changes, cover_bytes, opts, replace_cover):
    """Schreibt Änderungen (läuft im Hintergrund-Thread). Gibt Pfade zurück, deren Tags nicht geschrieben werden konnten."""
    failed = []
    if opts.get("write_tags"):
        for path, ch in changes.items():
            try:
                write_tags(path, ch)
            except Exception:
                failed.append(path)
    if cover_bytes:
        jpg = normalize_jpeg(cover_bytes)
        if jpg:
            img = QImage(); img.loadFromData(jpg)
            COVER_DIR.mkdir(parents=True, exist_ok=True)
            img.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation).save(
                str(cover_path(album['key'])), "JPG", 90)
            if opts.get("embed_cover"):
                for t in album["tracks"]:
                    try:
                        embed_cover(t["path"], jpg)
                    except Exception:
                        pass
            if opts.get("folder_cover") and album["tracks"]:
                target = Path(album["tracks"][0]["path"]).parent / "cover.jpg"
                if replace_cover or not target.exists():
                    try:
                        target.write_bytes(jpg)
                    except OSError:
                        pass
    return failed


# ---------------------------------------------------------------------------------------------------------------
# Songtexte: .lrc neben der Datei → in der Datei gespeicherter Text → LRCLIB (online, abschaltbar)
LYRICS_DIR = DATA_DIR / "lyrics"
LRCLIB_URL = "https://lrclib.net/api/"
_LRC_TS = re.compile(r"\[(\d{1,3}):(\d{1,2})(?:[.:](\d{1,3}))?\]")
_LRC_TAG = re.compile(r"^\[([a-zA-Z#]+):(.*)\]\s*$")
_LRC_WORD = re.compile(r"<\d{1,3}:\d{1,2}(?:[.:]\d{1,3})?>")


def parse_lyrics(text):
    """Zerlegt einen Songtext. Mit Zeitstempeln (LRC) → {"synced": [(ms, zeile), …]}, sonst {"plain": [zeilen]}."""
    if not text:
        return None
    text = str(text).replace("\r\n", "\n").replace("\r", "\n").strip("﻿ \n")
    if not text.strip():
        return None
    offset, synced, plain = 0, [], []
    for raw in text.split("\n"):
        line = raw.strip()
        stamps = list(_LRC_TS.finditer(line))
        if stamps and stamps[0].start() == 0:
            end, times = 0, []
            for m in stamps:                          # mehrere Zeitstempel vor einer Zeile: „[00:12.00][01:30.00]Refrain“
                if m.start() != end:
                    break
                frac = m.group(3) or "0"
                ms = int(frac.ljust(3, "0")[:3]) if len(frac) != 2 else int(frac) * 10
                times.append((int(m.group(1)) * 60 + int(m.group(2))) * 1000 + ms)
                end = m.end()
            words = _LRC_WORD.sub("", line[end:]).strip()   # erweitertes LRC: Zeitstempel pro Wort weglassen
            synced += [(t, words) for t in times]
            continue
        tag = _LRC_TAG.match(line)
        if tag:
            if tag.group(1).lower() == "offset":
                try:
                    offset = int(tag.group(2).strip())
                except ValueError:
                    pass
            continue                                  # [ar:…], [ti:…], [length:…] … nicht anzeigen
        plain.append(line)
    if len(synced) >= 3:
        synced.sort(key=lambda x: x[0])
        # positiver Versatz = Text kommt früher (so beschreibt es das LRC-Format)
        synced = [(max(0, t - offset), s) for t, s in synced]
        while synced and not synced[-1][1]:
            synced.pop()
        return {"synced": synced} if synced else None
    while plain and not plain[0]:
        plain.pop(0)
    while plain and not plain[-1]:
        plain.pop()
    out = []
    for s in plain:                                   # höchstens eine Leerzeile am Stück
        if s or (out and out[-1]):
            out.append(s)
    return {"plain": out} if out else None


def _read_text_file(p):
    data = Path(p).read_bytes()[:2_000_000]
    for enc in ("utf-8-sig", "utf-16") if data[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", "replace")


def lrc_file_for(path):
    """Passende .lrc-Datei neben dem Titel: „Lied.lrc“ oder „Lied.flac.lrc“, Groß/klein egal."""
    p = Path(path)
    for cand in (p.with_suffix(".lrc"), p.with_suffix(".LRC"), Path(str(p) + ".lrc")):
        if cand.is_file():
            return cand
    try:
        want = p.stem.lower() + ".lrc"
        for f in p.parent.iterdir():
            if f.name.lower() == want and f.is_file():
                return f
    except OSError:
        pass
    return None


def embedded_lyrics(path):
    """Songtext aus den Tags: ID3 SYLT/USLT, Vorbis/FLAC LYRICS, MP4 ©lyr, WMA WM/Lyrics, APE Lyrics."""
    try:
        f = mutagen.File(path)
    except Exception:
        return None
    tags = getattr(f, "tags", None) if f is not None else None
    if not tags:
        return None
    try:
        if hasattr(tags, "getall"):                   # ID3
            for fr in tags.getall("SYLT"):
                if getattr(fr, "format", 2) == 2 and fr.text:      # Zeitangaben in Millisekunden
                    res = parse_lyrics("\n".join(f"[{ms // 60000:02d}:{ms // 1000 % 60:02d}.{ms % 1000 // 10:02d}]{s.strip()}"
                                                 for s, ms in fr.text))
                    if res:
                        return res
            fr = tags.getall("USLT")
            fr.sort(key=lambda x: len(str(x.text or "")), reverse=True)
            for x in fr:
                res = parse_lyrics(x.text)
                if res:
                    return res
            return None
        keys = {str(k).lower(): k for k in tags.keys()}
        for name in ("syncedlyrics", "lyrics", "unsyncedlyrics", "unsynced lyrics", "\xa9lyr", "wm/lyrics",
                     "lyrics-eng", "lyric"):
            k = keys.get(name)
            if k is None:
                continue
            v = tags[k]
            if isinstance(v, (list, tuple)):
                v = "\n".join(str(getattr(x, "value", x)) for x in v)
            res = parse_lyrics(str(getattr(v, "value", v)))
            if res:
                return res
    except Exception:
        return None
    return None


def _lyrics_key(t):
    base = f"{_norm(t.get('artist', ''))}|{_norm(t.get('title', ''))}|{int(round(t.get('length') or 0))}"
    return hashlib.sha1(base.encode("utf-8")).hexdigest()[:20]


def lyrics_cache_clear():
    try:
        for f in LYRICS_DIR.glob("*.json"):
            f.unlink()
    except OSError:
        pass


def lrclib_lookup(t):
    """Fragt LRCLIB. Liefert {"synced"/"plain": …}, {"instrumental": True} oder None (nichts gefunden).
    Netzwerkfehler werfen OnlineError, damit „nicht gefunden“ nicht fälschlich gemerkt wird."""
    artist = "" if t.get("artist") in UNKNOWN else str(t.get("artist") or "")
    title, album = str(t.get("title") or ""), "" if t.get("album") in UNKNOWN else str(t.get("album") or "")
    dur = float(t.get("length") or 0)
    if not title or not artist:
        return None

    def get(path, **params):
        url = LRCLIB_URL + path + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in ("", None)})
        try:
            return json.loads(http_get(url, timeout=12))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise OnlineError(f"LRCLIB: HTTP {e.code}")
        except Exception as e:
            raise OnlineError(f"LRCLIB: {e}")

    def usable(hit):
        if not isinstance(hit, dict):
            return None
        if hit.get("instrumental"):
            return {"instrumental": True}
        return parse_lyrics(hit.get("syncedLyrics")) or parse_lyrics(hit.get("plainLyrics"))

    hit = get("get", artist_name=artist, track_name=title, album_name=album, duration=int(round(dur)) or None)
    res = usable(hit)
    if res:
        return res
    hits = get("search", artist_name=artist, track_name=title) or []
    if not isinstance(hits, list):
        return None
    best = []
    for h in hits[:20]:
        hd = float(h.get("duration") or 0)
        if dur and hd and abs(hd - dur) > 4:          # andere Fassung (Live, Remix …)
            continue
        if _norm(h.get("artistName", "")) != _norm(artist) and _norm(artist) not in _norm(h.get("artistName", "")):
            continue
        best.append((0 if h.get("syncedLyrics") else 1, abs(hd - dur) if dur and hd else 9, h))
    best.sort(key=lambda x: x[:2])
    for *_r, h in best:
        res = usable(h)
        if res:
            return res
    return None


def find_lyrics(t, online=True):
    """Songtext zu einem Titel suchen – läuft im Hintergrund. Ergebnis mit "src": lrc / tag / lrclib."""
    path = t.get("path") or ""
    local = bool(path) and not t.get("stream") and not t.get("remote") and "://" not in path
    plain = None                                      # einfacher Text ohne Zeitstempel: nur, wenn es nichts Besseres gibt
    if local:
        try:
            f = lrc_file_for(path)
            if f:
                res = parse_lyrics(_read_text_file(f))
                if res and res.get("synced"):
                    return {**res, "src": "lrc", "file": str(f)}
                if res:
                    plain = {**res, "src": "lrc", "file": str(f)}
        except OSError:
            pass
        res = embedded_lyrics(path)
        if res and res.get("synced"):
            return {**res, "src": "tag"}
        if res and not plain:
            plain = {**res, "src": "tag"}
    if t.get("stream"):
        return plain
    try:
        online_res = _find_lyrics_online(t, online)
    except OnlineError:
        if plain:
            return plain                              # offline: der Text aus der Datei reicht
        raise
    if online_res and (online_res.get("synced") or not plain):
        return online_res                             # zeitgesteuert von LRCLIB schlägt einfachen Text aus der Datei
    return plain or online_res


def _find_lyrics_online(t, online):
    """Zwischenspeicher bzw. LRCLIB."""
    cf = LYRICS_DIR / f"{_lyrics_key(t)}.json"
    cached = read_json_file(cf) if cf.exists() else None
    if isinstance(cached, dict):
        if cached.get("none"):
            if time.time() - cached.get("ts", 0) < 14 * 86400 or not online:
                return None                           # vor Kurzem nichts gefunden: nicht ständig nachfragen
        elif cached.get("synced") or cached.get("plain") or cached.get("instrumental"):
            if cached.get("synced"):
                cached["synced"] = [tuple(x) for x in cached["synced"]]
            return cached
    if not online:
        return None
    res = lrclib_lookup(t)
    try:
        LYRICS_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(cf, json.dumps({**res, "src": "lrclib"} if res else {"none": True, "ts": int(time.time())},
                                         ensure_ascii=False), backup=False)
    except Exception:
        pass
    return {**res, "src": "lrclib"} if res else None


# ---------------------------------------------------------------------------------------------------------------
# Dateien umbenennen und einsortieren
ORGANIZE_LOG = DATA_DIR / "organize-last.json"
ORGANIZE_PRESETS = ["{albumartist}/{album}/{track} {title}",
                    "{albumartist}/{year} - {album}/{track} - {title}",
                    "{albumartist}/{album}/{disc}-{track} {title}",
                    "{genre}/{albumartist}/{album}/{track} {title}",
                    "{artist} - {title}"]
_BAD_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _clean_component(x, limit=120):
    x = _BAD_CHARS.sub("_", str(x)).strip().rstrip(". ")
    if x.upper().split(".")[0] in ("CON", "PRN", "AUX", "NUL", "COM1", "COM2", "COM3", "LPT1", "LPT2"):
        x = "_" + x
    return x[:limit] or "_"


def organize_name(t, pattern):
    """Relativer Zielpfad (ohne Endung) für einen Titel nach Muster, Teile durch „/“ getrennt."""
    vals = {"artist": disp(t.get("artist", "")), "albumartist": disp(t.get("albumartist") or t.get("artist", "")),
            "album": disp(t.get("album", "")), "title": t.get("title", "") or Path(t["path"]).stem,
            "genre": disp(t.get("genre", "")), "year": str(t.get("year") or ""),
            "track": f"{int(t.get('track') or 0):02d}" if t.get("track") else "",
            "disc": str(int(t.get("disc") or 1))}
    out = []
    for part in pattern.replace("\\", "/").split("/"):
        txt = re.sub(r"\{(\w+)\}", lambda m: vals.get(m.group(1).lower(), m.group(0)), part)
        txt = re.sub(r"\s{2,}", " ", txt).strip(" -_")
        if txt:
            out.append(_clean_component(txt))
    return out


def organize_plan(tracks, pattern, root=None):
    """[(titel, neuer_pfad)] – root None = jeder Titel bleibt in seinem Musikordner bzw. nur Dateiname ändert sich."""
    plan, taken = [], set()
    for t in tracks:
        old = t["path"]
        parts = organize_name(t, pattern)
        if not parts:
            continue
        ext = Path(old).suffix
        if root is None and len(parts) == 1:
            base = os.path.dirname(old)
        else:
            base = root if root else os.path.dirname(old)
        new = os.path.join(base, *parts[:-1], parts[-1] + ext)
        n = 2
        stem = new[:-len(ext)] if ext else new
        while (os.path.normcase(new) in taken or (os.path.exists(new) and os.path.normcase(os.path.abspath(new))
                                                     != os.path.normcase(os.path.abspath(old)))):
            new = f"{stem} ({n}){ext}"; n += 1
        taken.add(os.path.normcase(new))
        plan.append((t, new))
    return plan


def move_with_sidecars(old, new):
    """Datei verschieben, gleichnamige .lrc mitnehmen. Gibt die verschobenen Paare zurück."""
    moved = []
    os.makedirs(os.path.dirname(new) or ".", exist_ok=True)
    shutil.move(old, new)
    moved.append((old, new))
    for ext in (".lrc", ".LRC"):
        so = os.path.splitext(old)[0] + ext
        if os.path.isfile(so):
            sn = os.path.splitext(new)[0] + ".lrc"
            try:
                if not os.path.exists(sn):
                    shutil.move(so, sn)
            except OSError:
                pass
    return moved


# ---------------------------------------------------------------------------------------------------------------
# Scrobbeln: ListenBrainz (Token) und Last.fm (eigener API-Schlüssel, Sitzung statt Passwort)
SCROBBLE_FILE = DATA_DIR / "scrobble_queue.json"
LB_API = "https://api.listenbrainz.org/1/"
LASTFM_API = "https://ws.audioscrobbler.com/2.0/"


def http_post(url, data, headers=None, timeout=20):
    h = {"User-Agent": USER_AGENT}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def lastfm_call(params, secret, post=True):
    """Signierter Aufruf der Last.fm-API (api_sig = md5 aller Parameter + Geheimnis)."""
    p = {k: str(v) for k, v in params.items() if v not in (None, "")}
    sig = "".join(k + p[k] for k in sorted(p) if k not in ("format", "callback")) + secret
    p["api_sig"] = hashlib.md5(sig.encode("utf-8")).hexdigest()
    p["format"] = "json"
    body = urllib.parse.urlencode(p).encode("utf-8")
    try:
        raw = http_post(LASTFM_API, body, {"Content-Type": "application/x-www-form-urlencoded"}) if post else \
            http_get(LASTFM_API + "?" + body.decode())
    except urllib.error.HTTPError as e:
        raw = e.read()
    res = json.loads(raw or b"{}")
    if isinstance(res, dict) and res.get("error"):
        raise OnlineError(f"Last.fm: {res.get('message') or res.get('error')}")
    return res


def listenbrainz_call(path, token, payload=None):
    try:
        if payload is None:
            req = urllib.request.Request(LB_API + path, headers={"User-Agent": USER_AGENT, "Authorization": f"Token {token}"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read() or b"{}")
        return json.loads(http_post(LB_API + path, json.dumps(payload).encode("utf-8"),
                                    {"Authorization": f"Token {token}", "Content-Type": "application/json"}) or b"{}")
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read()).get("error", "")
        except Exception:
            msg = ""
        raise OnlineError(f"ListenBrainz: HTTP {e.code} {msg}".strip())


class Scrobbler:
    """Meldet gehörte Titel im Hintergrund. Was ohne Verbindung nicht rausgeht, wird gespeichert und nachgereicht."""

    def __init__(self):
        self.cfg = {}
        self.status = {"lb": "", "lfm": ""}
        self._lock = threading.Lock()
        q = read_json_file(SCROBBLE_FILE, [])
        self.queue = q if isinstance(q, list) else []
        self._np = None
        self._ev = threading.Event()
        threading.Thread(target=self._run, name="scrobbler", daemon=True).start()

    def configure(self, cfg):
        with self._lock:
            self.cfg = dict(cfg)
        self._ev.set()

    def services(self):
        c = self.cfg
        out = []
        if c.get("lb_on") and c.get("lb_token"):
            out.append("lb")
        if c.get("lfm_on") and c.get("lfm_sk") and c.get("lfm_key") and c.get("lfm_secret"):
            out.append("lfm")
        return out

    def now_playing(self, meta):
        if self.services():
            with self._lock:
                self._np = meta
            self._ev.set()

    def scrobble(self, meta, ts):
        sv = self.services()
        if not sv:
            return
        with self._lock:
            self.queue.append({**meta, "ts": int(ts), "todo": sv})
            self.queue = self.queue[-3000:]                   # nicht endlos wachsen, falls ein Dienst ewig fehlt
            self._save()
        self._ev.set()

    def _save(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            atomic_write_text(SCROBBLE_FILE, json.dumps(self.queue, ensure_ascii=False), backup=False)
        except Exception:
            pass

    def _run(self):
        while True:
            self._ev.wait(300)
            self._ev.clear()
            with self._lock:
                cfg, np, self._np = dict(self.cfg), self._np, None
            if np:
                for sv in self.services():
                    try:
                        self._send_np(sv, cfg, np)
                    except Exception:
                        pass
            self._flush(cfg)

    def _send_np(self, sv, c, m):
        if sv == "lb":
            listenbrainz_call("submit-listens", c["lb_token"], {"listen_type": "playing_now",
                                                               "payload": [{"track_metadata": self._lb_meta(m)}]})
        else:
            lastfm_call({"method": "track.updateNowPlaying", "artist": m["artist"], "track": m["title"],
                         "album": m.get("album"), "duration": m.get("duration"), "api_key": c["lfm_key"],
                         "sk": c["lfm_sk"]}, c["lfm_secret"])

    @staticmethod
    def _lb_meta(m):
        info = {"media_player": APP_NAME, "submission_client": APP_NAME, "submission_client_version": APP_VERSION}
        if m.get("duration"):
            info["duration_ms"] = int(m["duration"] * 1000)
        if m.get("track"):
            info["tracknumber"] = m["track"]
        md = {"artist_name": m["artist"], "track_name": m["title"], "additional_info": info}
        if m.get("album"):
            md["release_name"] = m["album"]
        return md

    def _flush(self, c):
        for sv in ("lb", "lfm"):
            with self._lock:
                items = [x for x in self.queue if sv in x.get("todo", [])][:50]
            if not items or sv not in self.services():
                continue
            try:
                if sv == "lb":
                    listenbrainz_call("submit-listens", c["lb_token"], {"listen_type": "import" if len(items) > 1 else "single",
                                      "payload": [{"listened_at": x["ts"], "track_metadata": self._lb_meta(x)} for x in items]})
                else:
                    p = {"method": "track.scrobble", "api_key": c["lfm_key"], "sk": c["lfm_sk"]}
                    for i, x in enumerate(items):
                        p.update({f"artist[{i}]": x["artist"], f"track[{i}]": x["title"], f"timestamp[{i}]": x["ts"],
                                  f"album[{i}]": x.get("album"), f"duration[{i}]": x.get("duration")})
                    lastfm_call(p, c["lfm_secret"])
                self.status[sv] = "ok"
            except Exception as e:
                self.status[sv] = str(e)
                continue
            with self._lock:
                for x in items:
                    x["todo"] = [y for y in x.get("todo", []) if y != sv]
                self.queue = [x for x in self.queue if x.get("todo")]
                self._save()
            if len(items) == 50:
                self._ev.set()                                  # weitere warten noch


# ---------------------------------------------------------------------------------------------------------------
# Infos zum Interpreten: MusicBrainz → Wikidata → Wikipedia, ähnliche Künstler von ListenBrainz
ARTIST_DIR = DATA_DIR / "artistinfo"
LB_SIMILAR = ("https://labs.api.listenbrainz.org/similar-artists/json?artist_mbids={0}&algorithm="
              "session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30")


def main_artist(name):
    """„A feat. B“, „A & B“ → A (für die Suche nach Infos)."""
    n = re.split(r"\s+(?:feat\.?|ft\.?|featuring|vs\.?|x)\s+|\s*[;/]\s*", str(name or ""), flags=re.I)[0]
    return n.strip() or str(name or "")


def cached_artist_info(name, lang="de"):
    """Nur aus dem Zwischenspeicher, ohne Netz (für den Auto-DJ)."""
    key = hashlib.sha1(f"{_norm(name)}|{lang}".encode()).hexdigest()[:20]
    c = read_json_file(ARTIST_DIR / f"{key}.json")
    return c if isinstance(c, dict) else None


def fetch_artist_info(name, lang="de"):
    key = hashlib.sha1(f"{_norm(name)}|{lang}".encode()).hexdigest()[:20]
    cf = ARTIST_DIR / f"{key}.json"
    c = read_json_file(cf) if cf.exists() else None
    if isinstance(c, dict) and time.time() - c.get("ts", 0) < 30 * 86400:
        return c
    info = {"name": name, "ts": int(time.time())}
    res = mb_get("artist", query=f"artist:{_phrase(name)}", limit=5) or {}
    cands = res.get("artists") or []
    best = next((a for a in cands if _norm(a.get("name", "")) == _norm(name)), None) or \
        next((a for a in cands if int(a.get("score", 0)) >= 95), None)
    if best is None:
        info["none"] = True
    else:
        mbid = best["id"]
        info.update(mbid=mbid, name=best.get("name", name))
        d = mb_get(f"artist/{mbid}", inc="url-rels+genres") or {}
        ls = d.get("life-span") or {}
        info.update(type=d.get("type") or "", begin=(ls.get("begin") or "")[:4], end=(ls.get("end") or "")[:4],
                    area=(d.get("area") or {}).get("name", ""), disambiguation=d.get("disambiguation", ""),
                    genres=[g["name"] for g in sorted(d.get("genres") or [], key=lambda g: -g.get("count", 0))][:5])
        wd = next((r.get("url", {}).get("resource", "") for r in d.get("relations") or [] if r.get("type") == "wikidata"), "")
        qid = wd.rstrip("/").rsplit("/", 1)[-1] if wd else ""
        if qid.startswith("Q"):
            try:
                ent = json.loads(http_get(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"))["entities"][qid]
                links = ent.get("sitelinks") or {}
                for wl in (lang, "en"):
                    title = (links.get(f"{wl}wiki") or {}).get("title")
                    if title:
                        sm = json.loads(http_get(f"https://{wl}.wikipedia.org/api/rest_v1/page/summary/"
                                                 + urllib.parse.quote(title.replace(" ", "_"))))
                        info.update(bio=sm.get("extract", ""), bio_lang=wl,
                                    bio_url=((sm.get("content_urls") or {}).get("desktop") or {}).get("page", ""))
                        img = (sm.get("thumbnail") or {}).get("source")
                        if img:
                            try:
                                ARTIST_DIR.mkdir(parents=True, exist_ok=True)
                                ip = ARTIST_DIR / f"{key}.img"
                                ip.write_bytes(http_get(img))
                                info["image"] = str(ip)
                            except Exception:
                                pass
                        break
            except Exception:
                pass
        try:
            sim = json.loads(http_get(LB_SIMILAR.format(mbid)))
            rows = sim if isinstance(sim, list) else []
            if rows and isinstance(rows[0], dict) and "data" in rows[0]:      # ältere Antwortform
                rows = [r for blk in rows for r in blk.get("data", [])]
            info["similar"] = [r.get("artist_name") or r.get("name") for r in rows if r.get("artist_name") or r.get("name")][:14]
        except Exception:
            info["similar"] = []
    try:
        ARTIST_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(cf, json.dumps(info, ensure_ascii=False), backup=False)
    except Exception:
        pass
    return info


class Job(QThread):
    """Führt eine Funktion im Hintergrund aus."""
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, fn, parent):
        super().__init__(parent)
        self.fn = fn

    def run(self):
        try:
            self.done.emit(self.fn())
        except OnlineError as e:
            self.failed.emit(str(e))
        except Exception as e:
            self.failed.emit(tr_("Fehler: {0}").format(e))


class BatchLookup(QThread):
    """Sucht für viele Alben automatisch fehlende Infos und Cover."""
    progress = Signal(int, int, str)
    album_done = Signal(str, object, bool, object)
    finished_batch = Signal(int, int, int, str)

    def __init__(self, albums, opts, parent, pending=None):
        super().__init__(parent)
        self.albums, self.opts = albums, opts
        self.pending = pending or {}

    def run(self):
        ok = missing = errors = 0
        conn_errors = 0
        msg, last_err = "", ""
        for i, a in enumerate(self.albums):
            if self.isInterruptionRequested():
                msg = "abgebrochen"
                break
            self.progress.emit(i, len(self.albums), a["title"])
            try:
                n = len(a["tracks"])
                hit = pick_match(mb_search(a["title"], a["artist"]), n)
                if hit is None:
                    hit = pick_match(mb_search(a["title"], a["artist"], fuzzy=True), n)
                if hit is None:
                    missing += 1
                    continue
                rel = mb_release(hit["id"])
                cover = None
                if not (cover_path(a['key'])).exists():
                    cover = caa_cover(rel["id"], rel["rgid"])
                changes = plan_changes(a, rel)
                if self.opts.get("write_tags"):
                    changes = with_pending(a, changes, self.pending)
                if changes or cover:
                    failed = write_album(a, changes, cover, self.opts, replace_cover=False)
                    self.album_done.emit(a["key"], changes, cover is not None, failed)
                    ok += 1
                conn_errors = 0
            except OnlineError as e:
                errors += 1; conn_errors += 1; last_err = str(e)
                if conn_errors >= 3:
                    msg = "stop"
                    break
            except Exception as e:
                errors += 1; last_err = tr_("Fehler: {0}").format(e)
        self.progress.emit(len(self.albums), len(self.albums), "")
        self.finished_batch.emit(ok, missing, errors, msg or last_err)


# ════════════════════════════════════════════════════════════════════════════
#  MPRIS – Anbindung an KDE (Medien-Widget, Sperrbildschirm, globale Medientasten)
# ════════════════════════════════════════════════════════════════════════════
MPRIS_NAME = "org.mpris.MediaPlayer2.neonote"
MPRIS_PATH = "/org/mpris/MediaPlayer2"
MPRIS_ROOT = "org.mpris.MediaPlayer2"
MPRIS_PLAYER = "org.mpris.MediaPlayer2.Player"
DBUS_PROPS = "org.freedesktop.DBus.Properties"
MPRIS_XML = """<!DOCTYPE node PUBLIC "-//freedesktop//DTD D-BUS Object Introspection 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd">
<node>
 <interface name="org.freedesktop.DBus.Introspectable"><method name="Introspect"><arg direction="out" type="s"/></method></interface>
 <interface name="org.freedesktop.DBus.Peer"><method name="Ping"/></interface>
 <interface name="org.freedesktop.DBus.Properties">
  <method name="Get"><arg direction="in" type="s"/><arg direction="in" type="s"/><arg direction="out" type="v"/></method>
  <method name="GetAll"><arg direction="in" type="s"/><arg direction="out" type="a{sv}"/></method>
  <method name="Set"><arg direction="in" type="s"/><arg direction="in" type="s"/><arg direction="in" type="v"/></method>
  <signal name="PropertiesChanged"><arg type="s"/><arg type="a{sv}"/><arg type="as"/></signal>
 </interface>
 <interface name="org.mpris.MediaPlayer2">
  <method name="Raise"/><method name="Quit"/>
  <property name="CanQuit" type="b" access="read"/><property name="CanRaise" type="b" access="read"/>
  <property name="Fullscreen" type="b" access="readwrite"/><property name="CanSetFullscreen" type="b" access="read"/>
  <property name="HasTrackList" type="b" access="read"/><property name="Identity" type="s" access="read"/>
  <property name="DesktopEntry" type="s" access="read"/>
  <property name="SupportedUriSchemes" type="as" access="read"/><property name="SupportedMimeTypes" type="as" access="read"/>
 </interface>
 <interface name="org.mpris.MediaPlayer2.Player">
  <method name="Next"/><method name="Previous"/><method name="Pause"/><method name="PlayPause"/>
  <method name="Stop"/><method name="Play"/>
  <method name="Seek"><arg direction="in" type="x"/></method>
  <method name="SetPosition"><arg direction="in" type="o"/><arg direction="in" type="x"/></method>
  <method name="OpenUri"><arg direction="in" type="s"/></method>
  <signal name="Seeked"><arg type="x"/></signal>
  <property name="PlaybackStatus" type="s" access="read"/><property name="LoopStatus" type="s" access="readwrite"/>
  <property name="Rate" type="d" access="readwrite"/><property name="Shuffle" type="b" access="readwrite"/>
  <property name="Metadata" type="a{sv}" access="read"/><property name="Volume" type="d" access="readwrite"/>
  <property name="Position" type="x" access="read"/><property name="MinimumRate" type="d" access="read"/>
  <property name="MaximumRate" type="d" access="read"/><property name="CanGoNext" type="b" access="read"/>
  <property name="CanGoPrevious" type="b" access="read"/><property name="CanPlay" type="b" access="read"/>
  <property name="CanPause" type="b" access="read"/><property name="CanSeek" type="b" access="read"/>
  <property name="CanControl" type="b" access="read"/>
 </interface>
</node>"""
MPRIS_MIMES = ["audio/mpeg", "audio/flac", "audio/ogg", "audio/opus", "audio/mp4", "audio/x-m4a", "audio/aac",
               "audio/x-wav", "audio/x-ms-wma", "audio/x-ape", "audio/x-wavpack", "audio/x-aiff", "video/mp4",
               "video/x-matroska", "video/webm", "video/x-msvideo", "video/quicktime", "video/x-ms-wmv"]


def smtc_available():
    if not IS_WIN:
        return False
    try:
        import winrt.windows.media.playback  # noqa: F401
        import winrt.windows.media  # noqa: F401
        return True
    except Exception:
        return False


class SleepGuard:
    """Hält den Rechner wach, solange etwas läuft – wie im Windows Media Player.
    Musik: kein Standby (Bildschirm darf aus). Video: zusätzlich bleibt der Bildschirm an.
    Windows: SetThreadExecutionState. Linux: D-Bus-Sperre bei KDE (PowerManagement) bzw. GNOME (SessionManager)."""

    REASON = "Wiedergabe läuft"

    def __init__(self):
        self.mode = None
        self._conn = None
        self._pm = None          # (Art, Cookie) der Standby-Sperre
        self._ss = None          # Cookie der Bildschirmschoner-Sperre

    def set(self, mode):
        if mode == self.mode:
            return
        self.mode = mode
        try:
            if IS_WIN:
                ES_CONTINUOUS, ES_SYSTEM, ES_DISPLAY = 0x80000000, 0x00000001, 0x00000002
                flags = ES_CONTINUOUS
                if mode:
                    flags |= ES_SYSTEM
                if mode == "video":
                    flags |= ES_DISPLAY
                ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(flags))
            else:
                self._linux(mode)
        except Exception:
            pass

    def _call(self, path, bus, iface, method, sig, args):
        from jeepney import DBusAddress, MessageType, new_method_call
        if self._conn is None:
            from jeepney.io.blocking import open_dbus_connection
            self._conn = open_dbus_connection(bus="SESSION")
        addr = DBusAddress(path, bus_name=bus, interface=iface)
        reply = self._conn.send_and_get_reply(new_method_call(addr, method, sig, args), timeout=2)
        if reply.header.message_type != MessageType.method_return:
            raise RuntimeError(reply.body)
        return reply.body

    def _portal(self, mode):
        """Flatpak: Sperre über das Desktop-Portal – die einzige, die aus der Sandbox auf jedem Desktop geht.
        4 = Standby verhindern, 8 = Bildschirm/Sperre verhindern."""
        flags = 0 if not mode else (4 | 8 if mode == "video" else 4)
        cur = getattr(self, "_portal_h", None)
        if cur and cur[1] == flags:
            return
        if cur:
            self._portal_h = None
            try:
                self._call(cur[0], "org.freedesktop.portal.Desktop", "org.freedesktop.portal.Request", "Close", "", ())
            except Exception:
                pass
        if flags:
            try:
                h = self._call("/org/freedesktop/portal/desktop", "org.freedesktop.portal.Desktop",
                               "org.freedesktop.portal.Inhibit", "Inhibit", "sua{sv}",
                               ("", flags, {"reason": ("s", self.REASON)}))[0]
                self._portal_h = (h, flags)
                if not getattr(self, "_portal_noted", False):
                    self._portal_noted = True
                    crash_note("Standby-Sperre über das Desktop-Portal aktiv")
            except Exception as e:
                crash_note(f"Standby-Sperre über das Portal nicht möglich: {e}")

    def _linux(self, mode):
        if FLATPAK_ID:
            self._portal(mode)
            return
        if mode and self._pm is None:
            try:
                ck = self._call("/org/freedesktop/PowerManagement/Inhibit", "org.freedesktop.PowerManagement",
                                "org.freedesktop.PowerManagement.Inhibit", "Inhibit", "ss", (APP_NAME, self.REASON))[0]
                self._pm = ("kde", ck)
            except Exception:
                try:     # GNOME u. a.: 4 = Standby verhindern
                    ck = self._call("/org/gnome/SessionManager", "org.gnome.SessionManager",
                                    "org.gnome.SessionManager", "Inhibit", "susu", ("neonote", 0, self.REASON, 4))[0]
                    self._pm = ("gnome", ck)
                except Exception:
                    self._pm = None
        elif not mode and self._pm is not None:
            kind, ck = self._pm
            self._pm = None
            if kind == "kde":
                self._call("/org/freedesktop/PowerManagement/Inhibit", "org.freedesktop.PowerManagement",
                           "org.freedesktop.PowerManagement.Inhibit", "UnInhibit", "u", (ck,))
            else:
                self._call("/org/gnome/SessionManager", "org.gnome.SessionManager",
                           "org.gnome.SessionManager", "Uninhibit", "u", (ck,))
        if mode == "video" and self._ss is None:
            try:
                self._ss = self._call("/org/freedesktop/ScreenSaver", "org.freedesktop.ScreenSaver",
                                      "org.freedesktop.ScreenSaver", "Inhibit", "ss", (APP_NAME, self.REASON))[0]
            except Exception:
                self._ss = None
        elif mode != "video" and self._ss is not None:
            ck, self._ss = self._ss, None
            self._call("/org/freedesktop/ScreenSaver", "org.freedesktop.ScreenSaver",
                       "org.freedesktop.ScreenSaver", "UnInhibit", "u", (ck,))


def media_control_available():
    return smtc_available() if IS_WIN else jeepney_available()


def jeepney_available():
    try:
        import jeepney  # noqa: F401
        return True
    except ImportError:
        return False


def _media_command(self, cmd, arg):
    """Befehle von MPRIS/SMTC (Hauptthread)."""
    if True:
        w = self.win
        st = w.player.playbackState()
        if cmd == "PlayPause":
            w.toggle_play()
        elif cmd == "Play":
            if st != QMediaPlayer.PlayingState:
                w.toggle_play()
        elif cmd == "Pause":
            if st == QMediaPlayer.PlayingState:
                w.player.pause()
        elif cmd == "Stop":
            w.stop()
        elif cmd == "Next":
            w.next_track()
        elif cmd == "Previous":
            w.prev_track()
        elif cmd == "Seek":
            target = w.player.position() + int(arg) // 1000
            if target >= w.player.duration() > 0:
                w.next_track()
            else:
                w.player.setPosition(max(0, target)); self.set_position(max(0, target), seeked=True)
        elif cmd == "SetPosition":
            track_id, pos = arg
            if w.cur and track_id == f"/org/neonote/track/{w.cur['id']}" and 0 <= pos // 1000 <= w.player.duration():
                w.player.setPosition(pos // 1000); self.set_position(pos // 1000, seeked=True)
        elif cmd == "Raise":
            w.show_window()
        elif cmd == "Quit":
            w.quit_app("Mediensteuerung des Systems (MPRIS „Quit“)")
        elif cmd == "OpenUri":
            w.open_files([arg_to_path(arg)] if not arg.startswith("http") else [])
            if arg.startswith("http"):
                w.play_tracks([stream_track(arg)], 0)
        elif cmd == "set:Volume":
            w.vol.setValue(int(round(max(0.0, min(1.0, float(arg))) * 100)))
        elif cmd == "set:Shuffle":
            w.btn_shuffle.setChecked(bool(arg)); w.toggle_shuffle()
        elif cmd == "set:LoopStatus":
            w.repeat = {"None": 0, "Playlist": 1, "Track": 2}.get(arg, 0)
            w.settings.setValue("repeat", w.repeat); w._update_repeat_btn()
        elif cmd == "set:Fullscreen":
            if bool(arg) != w._fs:
                w.toggle_fullscreen()
        self.update_all()


class Smtc(QObject):
    """Windows-Mediensteuerung (Lautstärke-Overlay, Sperrbildschirm, Medientasten) über WinRT.
    Bietet dieselbe Schnittstelle wie Mpris."""
    command = Signal(str, object)

    def __init__(self, win):
        super().__init__(win)
        from winrt.windows.media.playback import MediaPlayer
        import winrt.windows.media as wm
        self.win, self.wm = win, wm
        self.pos_us, self.pos_time, self.playing = 0, time.monotonic(), False
        self._mp = MediaPlayer()
        self._mp.command_manager.is_enabled = False         # eigene Wiedergabe, nur die Steuerung nutzen
        self.smtc = self._mp.system_media_transport_controls
        for k in ("is_play_enabled", "is_pause_enabled", "is_next_enabled", "is_previous_enabled", "is_stop_enabled"):
            setattr(self.smtc, k, True)
        self.smtc.is_enabled = True
        B = wm.SystemMediaTransportControlsButton
        self._map = {B.PLAY: "Play", B.PAUSE: "Pause", B.STOP: "Stop", B.NEXT: "Next", B.PREVIOUS: "Previous"}
        self.command.connect(self._on_command)
        self._token = self.smtc.add_button_pressed(self._pressed)
        self._last_meta = None
        self.update_all()

    def _pressed(self, _sender, args):                      # läuft in einem WinRT-Thread
        cmd = self._map.get(args.button)
        if cmd:
            self.command.emit(cmd, None)

    def _on_command(self, cmd, arg):
        _media_command(self, cmd, arg)

    def update_all(self, emit=True):
        w, wm = self.win, self.wm
        try:
            st = w.player.playbackState()
            self.playing = st == QMediaPlayer.PlayingState
            self.smtc.playback_status = (wm.MediaPlaybackStatus.PLAYING if self.playing else
                                         wm.MediaPlaybackStatus.PAUSED if st == QMediaPlayer.PausedState
                                         else wm.MediaPlaybackStatus.STOPPED)
            t = w.cur["t"] if w.cur else None
            meta = None if not t else (w.stream_title or t["title"] if t.get("stream") else t["title"],
                                       t["title"] if t.get("stream") else t["artist"], t.get("album", ""),
                                       t.get("cover"), w.cur["id"])
            if meta != self._last_meta:
                self._last_meta = meta
                du = self.smtc.display_updater
                if not meta:
                    du.clear_all(); du.update()
                else:
                    du.type = wm.MediaPlaybackType.MUSIC
                    mp = du.music_properties
                    mp.title, mp.artist, mp.album_title = meta[0], meta[1], meta[2] or ""
                    du.update()
                    self._set_thumb(t)
            d = w.player.duration()
            if d > 0:
                tp = wm.SystemMediaTransportControlsTimelineProperties()
                tp.start_time = timedelta(0); tp.min_seek_time = timedelta(0)
                tp.end_time = tp.max_seek_time = timedelta(milliseconds=d)
                tp.position = timedelta(milliseconds=max(0, w.player.position()))
                self.smtc.update_timeline_properties(tp)
        except Exception:
            pass

    def _set_thumb(self, t):
        f = cover_path(t['cover'])
        if not f.exists():
            f = COVER_DIR / f"platzhalter-{T.accent.name().lstrip('#')}.png"
            if not f.exists():
                COVER_DIR.mkdir(parents=True, exist_ok=True)
                CoverCache.placeholder(300).save(str(f), "PNG")
        path, du = str(f), self.smtc.display_updater

        def work():
            try:
                import asyncio
                from winrt.windows.storage import StorageFile
                from winrt.windows.storage.streams import RandomAccessStreamReference
                sf = asyncio.run(StorageFile.get_file_from_path_async(path))
                du.thumbnail = RandomAccessStreamReference.create_from_file(sf)
                du.update()
            except Exception:
                pass
        threading.Thread(target=work, daemon=True).start()

    def set_position(self, ms, seeked=False):
        self.pos_us, self.pos_time = int(ms) * 1000, time.monotonic()
        if seeked:
            self.update_all()

    def update_track(self):
        self.update_all()

    def stop(self):
        try:
            self.smtc.remove_button_pressed(self._token)
            self.smtc.is_enabled = False
        except Exception:
            pass


class Mpris(QObject):
    """Stellt NeoNote über D-Bus als MPRIS-Player bereit (benötigt python-jeepney)."""
    command = Signal(str, object)

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.lock = threading.Lock()
        self.outq = queue.Queue()
        self.stop_ev = threading.Event()
        self.root_props, self.player_props = {}, {}
        self.pos_us, self.pos_time, self.playing = 0, time.monotonic(), False
        self.command.connect(self._on_command)
        self.update_all(emit=False)
        self.thread = threading.Thread(target=self._run, name="mpris", daemon=True)
        self.thread.start()

    # ── Zustand (Hauptthread) ─────────────────────────────────────────────
    def _art_url(self, t):
        f = cover_path(t['cover'])
        if not f.exists():
            f = COVER_DIR / f"platzhalter-{T.accent.name().lstrip('#')}.png"
            if not f.exists():
                COVER_DIR.mkdir(parents=True, exist_ok=True)
                CoverCache.placeholder(300).save(str(f), "PNG")
        return QUrl.fromLocalFile(str(f)).toString()

    def _metadata(self):
        w = self.win
        if not w.cur:
            return {"mpris:trackid": ("o", "/org/mpris/MediaPlayer2/TrackList/NoTrack")}
        t = w.cur["t"]
        dur_ms = w.player.duration() or int((t.get("length") or 0) * 1000)
        md = {"mpris:trackid": ("o", f"/org/neonote/track/{w.cur['id']}"),
              "mpris:length": ("x", int(dur_ms) * 1000),
              "mpris:artUrl": ("s", self._art_url(t))}
        if t.get("stream"):
            md["xesam:title"] = ("s", w.stream_title or t["title"])
            md["xesam:artist"] = ("as", [t["title"]])
            md["xesam:url"] = ("s", t["path"])
        else:
            md["xesam:title"] = ("s", t["title"])
            md["xesam:artist"] = ("as", [t["artist"]])
            md["xesam:album"] = ("s", t["album"])
            md["xesam:albumArtist"] = ("as", [t.get("albumartist") or t["artist"]])
            md["xesam:url"] = ("s", QUrl.fromLocalFile(t["path"]).toString())
            if t.get("track"):
                md["xesam:trackNumber"] = ("i", int(t["track"]))
            if t.get("genre") and t["genre"] not in UNKNOWN:
                md["xesam:genre"] = ("as", [t["genre"]])
            r = w.stats.rating(t["path"])
            if r:
                md["xesam:userRating"] = ("d", r / 5.0)
        return md

    def update_all(self, emit=True):
        w = self.win
        st = w.player.playbackState()
        status = {QMediaPlayer.PlayingState: "Playing", QMediaPlayer.PausedState: "Paused"}.get(st, "Stopped")
        has = w.cur is not None
        player = {
            "PlaybackStatus": ("s", status),
            "LoopStatus": ("s", ["None", "Playlist", "Track"][w.repeat]),
            "Rate": ("d", 1.0), "MinimumRate": ("d", 1.0), "MaximumRate": ("d", 1.0),
            "Shuffle": ("b", bool(w.shuffle)),
            "Metadata": ("a{sv}", self._metadata()),
            "Volume": ("d", w.vol.value() / 100.0),
            "CanGoNext": ("b", len(w.queue) > 1 or w.repeat > 0),
            "CanGoPrevious": ("b", has),
            "CanPlay": ("b", has or bool(w.queue)),
            "CanPause": ("b", has),
            "CanSeek": ("b", has and w.player.duration() > 0),
            "CanControl": ("b", True),
        }
        root = {
            "CanQuit": ("b", True), "CanRaise": ("b", True), "HasTrackList": ("b", False),
            "Fullscreen": ("b", bool(w._fs)), "CanSetFullscreen": ("b", True),
            "Identity": ("s", APP_TITLE), "DesktopEntry": ("s", FLATPAK_ID or "neonote"),
            "SupportedUriSchemes": ("as", ["file", "http", "https"]),
            "SupportedMimeTypes": ("as", MPRIS_MIMES),
        }
        with self.lock:
            changed_p = {k: v for k, v in player.items() if self.player_props.get(k) != v}
            changed_r = {k: v for k, v in root.items() if self.root_props.get(k) != v}
            self.player_props, self.root_props = player, root
            self.playing = status == "Playing"
        if emit:
            from jeepney import DBusAddress, new_signal
            addr = DBusAddress(MPRIS_PATH, interface=DBUS_PROPS)
            if changed_p:
                self.outq.put(new_signal(addr, "PropertiesChanged", "sa{sv}as", (MPRIS_PLAYER, changed_p, [])))
            if changed_r:
                self.outq.put(new_signal(addr, "PropertiesChanged", "sa{sv}as", (MPRIS_ROOT, changed_r, [])))

    def set_position(self, ms, seeked=False):
        with self.lock:
            self.pos_us, self.pos_time = int(ms) * 1000, time.monotonic()
        if seeked:
            from jeepney import DBusAddress, new_signal
            self.outq.put(new_signal(DBusAddress(MPRIS_PATH, interface=MPRIS_PLAYER), "Seeked", "x",
                                     (int(ms) * 1000,)))

    def update_track(self):
        self.update_all()

    def stop(self):
        self.stop_ev.set()
        self.thread.join(1.5)

    # ── Befehle (Hauptthread) ─────────────────────────────────────────────
    def _on_command(self, cmd, arg):
        _media_command(self, cmd, arg)



    # ── D-Bus-Thread ──────────────────────────────────────────────────────
    def _props(self, iface):
        with self.lock:
            if iface == MPRIS_ROOT:
                return dict(self.root_props)
            if iface == MPRIS_PLAYER:
                props = dict(self.player_props)
                pos = self.pos_us + (int((time.monotonic() - self.pos_time) * 1e6) if self.playing else 0)
                props["Position"] = ("x", int(pos))
                return props
        return None

    def _handle(self, msg):
        from jeepney import HeaderFields, new_error, new_method_return
        h = msg.header.fields
        path = h.get(HeaderFields.path, "")
        iface = h.get(HeaderFields.interface, "")
        member = h.get(HeaderFields.member, "")
        if iface == "org.freedesktop.DBus.Introspectable" or member == "Introspect" and not iface:
            nodes = {"/": "org", "/org": "mpris", "/org/mpris": "MediaPlayer2"}
            if path in nodes:
                return new_method_return(msg, "s", (f'<node><node name="{nodes[path]}"/></node>',))
            return new_method_return(msg, "s", (MPRIS_XML,))
        if iface == "org.freedesktop.DBus.Peer":
            return new_method_return(msg)
        if path != MPRIS_PATH:
            return new_error(msg, "org.freedesktop.DBus.Error.UnknownObject", "s", (f"Kein Objekt {path}",))
        if iface == DBUS_PROPS:
            if member == "Get":
                i, name = msg.body
                props = self._props(i)
                if props is None or name not in props:
                    return new_error(msg, "org.freedesktop.DBus.Error.InvalidArgs", "s", (f"Unbekannt: {name}",))
                return new_method_return(msg, "v", (props[name],))
            if member == "GetAll":
                props = self._props(msg.body[0])
                return new_method_return(msg, "a{sv}", (props or {},))
            if member == "Set":
                _i, name, (_sig, val) = msg.body
                if name in ("Volume", "Shuffle", "LoopStatus", "Fullscreen"):
                    self.command.emit("set:" + name, val)
                    return new_method_return(msg)
                return new_error(msg, "org.freedesktop.DBus.Error.PropertyReadOnly", "s", (name,))
        if member in ("Raise", "Quit", "Next", "Previous", "Pause", "PlayPause", "Stop", "Play"):
            self.command.emit(member, None)
            return new_method_return(msg)
        if member == "Seek":
            self.command.emit("Seek", int(msg.body[0]))
            return new_method_return(msg)
        if member == "SetPosition":
            self.command.emit("SetPosition", (str(msg.body[0]), int(msg.body[1])))
            return new_method_return(msg)
        if member == "OpenUri":
            self.command.emit("OpenUri", str(msg.body[0]))
            return new_method_return(msg)
        return new_error(msg, "org.freedesktop.DBus.Error.UnknownMethod", "s", (f"Unbekannte Methode {member}",))

    def _run(self):
        try:
            from jeepney import MessageType, new_error
            from jeepney.bus_messages import message_bus
            from jeepney.io.blocking import open_dbus_connection
            conn = open_dbus_connection(bus="SESSION")
            r = conn.send_and_get_reply(message_bus.RequestName(MPRIS_NAME), timeout=3)
            code = r.body[0] if r.body else None
            crash_note("Mediensteuerung (MPRIS) verbunden" if code in (1, 4) else
                       f"Mediensteuerung (MPRIS): Name nicht erhalten (Antwort {code})")
        except Exception as e:
            crash_note(f"Mediensteuerung (MPRIS) nicht verfügbar: {e}")
            return
        while not self.stop_ev.is_set():
            try:
                while True:
                    conn.send(self.outq.get_nowait())
            except queue.Empty:
                pass
            except Exception:
                break
            try:
                msg = conn.receive(timeout=0.1)
            except TimeoutError:
                continue
            except Exception:
                break
            if msg.header.message_type != MessageType.method_call:
                continue
            try:
                reply = self._handle(msg)
            except Exception as e:
                reply = new_error(msg, "org.freedesktop.DBus.Error.Failed", "s", (str(e),))
            if reply is not None:
                try:
                    conn.send(reply)
                except Exception:
                    break
        try:
            conn.close()
        except Exception:
            pass


# ════════════════════════════════════════════════════════════════════════════
#  Wiedergabe: mpv für Musik/Radio (Gapless, Equalizer), Qt Multimedia für Videos
# ════════════════════════════════════════════════════════════════════════════
EQ_BANDS = [31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
EQ_PRESETS = OrderedDict([
    ("Neutral", [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("Rock", [5, 4, 3, 1, -1, -1, 1, 3, 4, 5]),
    ("Pop", [-1, 1, 3, 4, 3, 0, -1, -1, 1, 2]),
    ("Dance", [6, 5, 2, 0, 0, -2, -2, 0, 4, 5]),
    ("Techno", [5, 4, 1, -1, -2, 0, 2, 4, 4, 5]),
    ("Jazz", [3, 2, 1, 2, -1, -1, 0, 1, 2, 3]),
    ("Klassik", [4, 3, 2, 1, -1, -1, 0, 2, 3, 4]),
    ("Bassverstärkung", [7, 6, 5, 3, 1, 0, 0, 0, 0, 0]),
    ("Höhenverstärkung", [0, 0, 0, 0, 0, 1, 3, 5, 6, 7]),
    ("Sprache", [-3, -2, -1, 1, 4, 4, 3, 1, 0, -2]),
    ("Loudness (leise hören)", [5, 4, 1, 0, -1, 0, 0, 1, 4, 5]),
])


def mpv_available():
    first = "mpv" not in sys.modules
    if first and FLATPAK_ID and Path("/app/lib/libmpv.so.2").exists():
        # Flatpak: libmpv liegt unter /app/lib – direkt angeben, falls find_library sie nicht findet
        import ctypes.util as _cu
        _orig = _cu.find_library
        _cu.find_library = lambda name: "/app/lib/libmpv.so.2" if name == "mpv" else _orig(name)
    try:
        import mpv  # noqa: F401  (lädt libmpv)
        ok = True
    except Exception as e:
        ok = False
        if first and "crash_note" in globals():
            crash_note(f"libmpv nicht ladbar: {type(e).__name__}: {e}")
    if first and "_start_mark" in globals():
        _start_mark("libmpv geladen" if ok else "libmpv nicht gefunden")
    return ok


def eq_filter(enabled, gains, preamp, limiter_level=True):
    if not enabled:
        return ""
    parts = []
    if preamp:
        parts.append(f"volume=volume={preamp}dB")
    parts += [f"equalizer=f={f}:t=o:w=1:g={g}" for f, g in zip(EQ_BANDS, gains) if g]
    if parts and (preamp > 0 or any(g > 0 for g in gains)):
        parts.append("alimiter=limit=0.95" + (":level=false" if limiter_level else ""))
    return f"lavfi=[{','.join(parts)}]" if parts else ""


class _MpvMeta:
    """Ahmt QMediaMetaData.stringValue() für mpv-Metadaten nach (z. B. Streamtitel)."""

    def __init__(self, d):
        self.d = {str(k).lower(): v for k, v in (d or {}).items()}

    def stringValue(self, key):
        if key == QMediaMetaData.Key.Title:
            return str(self.d.get("icy-title") or self.d.get("title") or "")
        if key == QMediaMetaData.Key.Description:
            return str(self.d.get("icy-description") or "")
        return ""

    def value(self, key):
        return self.stringValue(key) or None


# mpv liefert Sprachen als ISO-639-Codes; einige Dateien nutzen die bibliografischen Varianten (ger statt deu)
_ISO639_B = {"ger": "deu", "fre": "fra", "dut": "nld", "chi": "zho", "cze": "ces", "gre": "ell", "per": "fas",
             "rum": "ron", "slo": "slk", "alb": "sqi", "arm": "hye", "baq": "eus", "bur": "mya", "geo": "kat",
             "ice": "isl", "mac": "mkd", "mao": "mri", "may": "msa", "tib": "bod", "wel": "cym"}


def mpv_lang_to_qlocale(code):
    if not code:
        return None
    code = _ISO639_B.get(str(code).lower(), str(code).lower())
    lang = QLocale(code).language()
    return None if lang in (QLocale.Language.AnyLanguage, QLocale.Language.C) else lang


def mpv_hwdec(setting):
    """Einstellung „Videos decodieren mit“ → mpv-Option hwdec.
    Windows: nur Kopier-Modi. Die direkte Übergabe von D3D11-Bildern an OpenGL (WGL_NV_DX_interop) ist je nach
    Grafiktreiber instabil und hat bei 4K-HDR zu Abstürzen geführt; kopiert decodiert trotzdem die Grafikkarte."""
    if IS_WIN:
        return {"auto": "auto-copy-safe", "off": "no", "d3d11va": "d3d11va-copy", "d3d12va": "d3d12va-copy",
                "dxva2": "dxva2-copy", "cuda": "nvdec-copy", "qsv": "auto-copy-safe"}.get(setting, "auto-copy-safe")
    return {"auto": "auto-safe", "off": "no", "vaapi": "vaapi,vaapi-copy", "vdpau": "vdpau,vdpau-copy",
            "cuda": "nvdec,nvdec-copy", "vulkan": "vulkan,vulkan-copy"}.get(setting, "auto-safe")


# libmpv-Instanzen nicht gleichzeitig anlegen und beenden – unter Windows kann das abstürzen (Songwechsel bei AirPlay)
_MPV_LIFE = threading.RLock()


# Eingebaute Lua-Skripte von mpv (Statistik, Konsole, Menüs …) – braucht NeoNote nicht. Neuere mpv-Versionen kennen
# mehr dieser Schalter; ältere lehnen unbekannte Optionen ab, deshalb in Stufen versuchen.
_MPV_NO_SCRIPTS = [
    dict(load_stats_overlay="no", load_osd_console="no", load_auto_profiles="no", load_select="no",
         load_positioning="no", load_commands="no", load_context_menu="no"),
    dict(load_stats_overlay="no", load_osd_console="no", load_auto_profiles="no", load_select="no"),
    dict(load_stats_overlay="no", load_osd_console="no", load_auto_profiles="no"),
    {},
]


class MpvBackend(QObject):
    """mpv (libmpv) mit derselben Schnittstelle wie QMediaPlayer, soweit NeoNote sie nutzt."""
    positionChanged = Signal(int)
    durationChanged = Signal(int)
    playbackStateChanged = Signal(object)
    mediaStatusChanged = Signal(object)
    errorOccurred = Signal(object, str)
    hasVideoChanged = Signal(bool)
    metaDataChanged = Signal()
    tracksChanged = Signal()
    advanced = Signal()
    _ev = Signal(str, object)

    def __init__(self, parent, video=False, hwdec="auto-safe"):
        super().__init__(parent)
        import mpv
        self._mpv = mpv
        self.video = video
        opts = dict(vid="no", idle="yes", load_scripts="no", ytdl="no", gapless_audio="yes",
                    prefetch_playlist="yes", audio_client_name=APP_NAME, input_default_bindings=False,
                    input_vo_keyboard=False, osc=False, replaygain="no", volume=100)
        if video:
            # Videos: mpv zeichnet über seine Render-Schnittstelle in eine unsichtbare OpenGL-Fläche (MpvVideoRenderer).
            # Untertitel (auch Bild-Untertitel von Blu-rays) und HDR-Umrechnung erledigt mpv selbst.
            opts.update(vid="auto", vo="libmpv", hwdec=hwdec, gapless_audio="no", prefetch_playlist="no",
                        sub_auto="no", hr_seek="yes", keep_open="no", audio_client_name=APP_NAME + " Video",
                        # Mehrkanal-Ton (5.1/7.1) selbst auf Stereo mischen – sonst fehlt an Stereo-Lautsprechern oder
                        # Kopfhörern oft der Mittenkanal und damit die Stimmen
                        audio_channels="stereo")
        if os.environ.get("NEONOTE_AO"):
            opts["ao"] = os.environ["NEONOTE_AO"]
            if os.environ.get("NEONOTE_PCM"):
                opts["ao_pcm_file"] = os.environ["NEONOTE_PCM"]
                opts["audio_format"] = "s16"
        if video and os.environ.get("NEONOTE_MPV_LOG"):          # Fehlersuche: mpv-Meldungen auf die Konsole
            opts.update(log_handler=lambda lvl, comp, msg: print(f"[mpv {lvl} {comp}] {msg.rstrip()}"),
                        loglevel=os.environ["NEONOTE_MPV_LOG"])
        self.m = None
        for attempt in range(2):
            for extra in _MPV_NO_SCRIPTS:
                try:
                    with _MPV_LIFE:
                        self.m = mpv.MPV(**opts, **extra)
                    for k, v in (("network-timeout", "15"), ("audio-fallback-to-null", "yes")):
                        try:        # Radio/Netz: nicht ewig auf einen Sender warten; ohne Tonausgabe weiterlaufen
                            self.m[k] = v       # (sonst springt jeder Titel sofort weiter – wirkt wie ein Hänger)
                        except Exception:
                            pass
                    break
                except Exception:
                    if not extra and attempt:
                        raise
            if self.m is not None:
                break
            # mpv ohne Lua (z. B. im Flatpak) kennt „ytdl“ und „osc“ nicht – ohne diese Optionen erneut versuchen
            for k in ("ytdl", "osc"):
                opts.pop(k, None)
        self._state = QMediaPlayer.StoppedState
        self._status = QMediaPlayer.NoMedia
        self._pos = self._dur = 0
        self._last_pos_emit = -10000
        self._meta = {}
        self._src = ""
        self._started = False
        self._explicit = False
        self._next = None
        self._paused = True
        self._idle = True
        self._limiter_level = True
        self._vis_ok = True
        self._tracks = []
        self._has_vid = False
        self._chapters = []
        self.render = None            # mpv-Render-Kontext (nur Video), gesetzt von MpvVideoRenderer
        self._pending_load = None     # Video wartet, bis der Render-Kontext steht
        self._ev.connect(self._on_ev)
        props = [("time-pos", "pos"), ("duration", "dur"), ("pause", "pause"),
                 ("idle-active", "idle"), ("metadata", "meta")]
        if video:
            props += [("track-list", "tracks"), ("video-params", "vparams"), ("chapter-list", "chapters")]
        for prop, tag in props:
            self.m.observe_property(prop, lambda _n, v, tag=tag: self._ev.emit(tag, v))
        self.m.register_event_callback(self._mpv_event)

    # ── mpv-Thread → Hauptthread ──────────────────────────────────────────
    def _mpv_event(self, e):
        eid = e.event_id.value
        E = self._mpv.MpvEventID
        if eid == E.FILE_LOADED:
            self._ev.emit("loaded", None)
        elif eid == E.END_FILE:
            d = getattr(e, "data", None)
            self._ev.emit("end", (getattr(d, "reason", -1), getattr(d, "error", 0)))

    def _on_ev(self, tag, v):
        if tag == "pos":
            if v is None:
                return
            ms = int(v * 1000)
            self._pos = ms
            if abs(ms - self._last_pos_emit) >= 100 or ms < self._last_pos_emit:
                self._last_pos_emit = ms
                self.positionChanged.emit(ms)
        elif tag == "dur":
            self._dur = int((v or 0) * 1000)
            self.durationChanged.emit(self._dur)
        elif tag == "pause":
            self._paused = bool(v); self._update_state()
        elif tag == "idle":
            self._idle = bool(v); self._update_state()
        elif tag == "meta":
            self._meta = v or {}
            self.metaDataChanged.emit()
        elif tag == "tracks":
            self._tracks = list(v or [])
            self.tracksChanged.emit()
        elif tag == "vparams":
            self._vparams = v if isinstance(v, dict) else None
            hv = bool(v) and bool(v.get("w")) if isinstance(v, dict) else bool(v)
            if hv != self._has_vid:
                self._has_vid = hv
                self.hasVideoChanged.emit(hv)
        elif tag == "chapters":
            self._chapters = list(v or [])
            self.tracksChanged.emit()
        elif tag == "loaded":
            if self._explicit:
                self._explicit = False
            else:                                   # lückenloser Übergang zum vorgeladenen Titel
                self._next = None
                try:
                    self.m.command("playlist-remove", 0)
                except Exception:
                    pass
                self.advanced.emit()
            self._set_status(QMediaPlayer.LoadedMedia)
        elif tag == "end":
            reason, err = v
            EF = self._mpv.MpvEventEndFile
            if reason == EF.ERROR:
                self.errorOccurred.emit(None, tr_("Datei konnte nicht abgespielt werden"))
                if not self._next:
                    self._set_status(QMediaPlayer.EndOfMedia)
            elif reason == EF.EOF and not self._next:
                self._set_status(QMediaPlayer.EndOfMedia)

    def _set_status(self, st):
        self._status = st
        self.mediaStatusChanged.emit(st)

    def _update_state(self):
        if self._idle or not self._started:
            st = QMediaPlayer.StoppedState
        elif self._paused:
            st = QMediaPlayer.PausedState
        else:
            st = QMediaPlayer.PlayingState
        if st != self._state:
            self._state = st
            self.playbackStateChanged.emit(st)

    # ── QMediaPlayer-Schnittstelle ────────────────────────────────────────
    def setSource(self, url):
        src = url.toLocalFile() if url.isLocalFile() else url.toString()
        if self._mpv_gone():
            return
        self._next = None
        self._started = False
        self._pos = 0; self._dur = 0; self._meta = {}
        if not src:
            self.stop(); return
        self._src = src
        if self.video and self.render is None:      # erst laden, wenn mpv zeichnen kann (sonst nur Ton)
            self._pending_load = src
            self._set_status(QMediaPlayer.LoadingMedia)
            self.positionChanged.emit(0)
            return
        self._explicit = True
        self.m.pause = True
        try:
            self.m.command("playlist-clear")
        except Exception:
            pass
        self.m.loadfile(src, "replace")
        self._set_status(QMediaPlayer.LoadingMedia)
        self._update_state()
        self.positionChanged.emit(0)

    def render_ready(self, ctx):
        """MpvVideoRenderer hat den Render-Kontext angelegt – wartendes Video jetzt laden."""
        self.render = ctx
        src, self._pending_load = self._pending_load, None
        if src:
            started = self._started
            self.setSource(QUrl.fromLocalFile(src) if "://" not in src else QUrl(src))
            if started:
                self.play()

    def play(self):
        if self._pending_load:                        # Video wartet noch auf den Render-Kontext
            self._started = True
            return
        if self._idle and self._src:
            self._explicit = True
            self.m.loadfile(self._src, "replace")
        self._started = True
        self.m.pause = False
        self._paused = False
        self._update_state()

    def pause(self):
        self.m.pause = True

    def stop(self):
        self._started = False
        self._next = None
        try:
            self.m.command("stop")
        except Exception:
            pass
        self._pos = 0
        self._update_state()
        self.positionChanged.emit(0)

    def setPosition(self, ms):
        try:
            self.m.command("seek", max(0, ms) / 1000.0, "absolute+exact")
        except Exception:
            return
        self._pos = int(ms)
        self.positionChanged.emit(int(ms))

    def position(self):
        return self._pos

    def duration(self):
        return self._dur

    def playbackState(self):
        return self._state

    def mediaStatus(self):
        return self._status

    def metaData(self):
        return _MpvMeta(self._meta)

    def hasVideo(self):
        return self._has_vid

    # Spuren im Stil von QMediaPlayer: Listen von QMediaMetaData mit Sprache und Titel
    def _of(self, kind):
        return [t for t in self._tracks if t.get("type") == kind]

    @staticmethod
    def _md(t):
        md = QMediaMetaData()
        lang = mpv_lang_to_qlocale(t.get("lang"))
        if lang is not None:
            md.insert(QMediaMetaData.Key.Language, lang)
        title = t.get("title") or ""
        if not title and t.get("external"):
            title = Path(str(t.get("external-filename") or "")).name
        if title:
            md.insert(QMediaMetaData.Key.Title, title)
        return md

    def audioTracks(self):
        return [self._md(t) for t in self._of("audio")]

    def subtitleTracks(self):
        return [self._md(t) for t in self._of("sub")]

    def _active(self, kind):
        for i, t in enumerate(self._of(kind)):
            if t.get("selected"):
                return i
        return -1

    def activeAudioTrack(self):
        return max(0, self._active("audio"))

    def activeSubtitleTrack(self):
        return self._active("sub")

    def setActiveAudioTrack(self, i):
        tl = self._of("audio")
        if 0 <= i < len(tl):
            try:
                self.m.aid = tl[i]["id"]
            except Exception:
                pass

    def setActiveSubtitleTrack(self, i):
        tl = self._of("sub")
        try:
            self.m.sid = tl[i]["id"] if 0 <= i < len(tl) else "no"
        except Exception:
            pass

    def add_subtitle_file(self, path):
        """Externe Untertiteldatei laden und einschalten (mpv zeichnet sie selbst)."""
        self.m.command("sub-add", str(path), "select")

    def chapters(self):
        """[(Startzeit in ms, Titel), …]"""
        return [(int(float(c.get("time", 0)) * 1000), c.get("title") or "") for c in self._chapters]

    def current_chapter(self):
        try:
            return int(self.m.chapter if self.m.chapter is not None else -1)
        except Exception:
            return -1

    # ── mpv-spezifisch ────────────────────────────────────────────────────
    def set_next(self, src):
        """Nächsten Titel vorladen (lückenlose Wiedergabe)."""
        if (src or None) == self._next:
            return
        try:
            self.m.command("playlist-clear")
            if src:
                self.m.loadfile(src, "append")
        except Exception:
            src = None
        self._next = src or None

    def _mpv_gone(self):
        try:
            self.m.check_core_alive()
            return False
        except Exception:                                 # mpv wird gerade beendet (NeoNote schließt)
            return True

    def set_volume(self, gain, muted):
        self._gain, self._muted = gain, muted
        if self._mpv_gone():
            return
        amp = max(0.0, gain) * getattr(self, "_fade", 1.0)      # mpv-Lautstärke ist kubisch: Amplitude = (v/100)³
        self.m.volume = 100.0 * amp ** (1 / 3)
        self.m.mute = bool(muted)

    def set_fade(self, f):
        """Blendfaktor (0…1, Amplitude) beim Überblenden."""
        self._fade = max(0.0, min(1.0, f))
        self.set_volume(getattr(self, "_gain", 1.0), getattr(self, "_muted", False))

    def set_output(self, device, exclusive):
        """Ausgabegerät (mpv-Name, „auto“ = Systemstandard) und exklusiver Zugriff (bitgenau)."""
        changed = False
        try:
            if (self.m.audio_device or "auto") != (device or "auto"):
                self.m.audio_device = device or "auto"; changed = True
        except Exception:
            pass
        try:
            if bool(self.m.audio_exclusive) != bool(exclusive):
                self.m.audio_exclusive = bool(exclusive); changed = True
        except Exception:
            pass
        if changed:
            try:
                self.m.command("ao-reload")
            except Exception:
                pass

    def set_surround(self, on):
        """Videos: Mehrkanal-Ton unverändert ans Gerät (Surround-Anlage) statt auf Stereo zu mischen."""
        try:
            self.m.audio_channels = "auto-safe" if on else "stereo"
        except Exception:
            pass

    # „Bildqualität: Hoch“ – entspricht mpvs Profil „high-quality“: schärfere Skalierfilter, Debanding gegen
    # Streifen in Verläufen, genauere HDR-Umrechnung. Kostet Grafikleistung, darum nur auf Wunsch.
    QUALITY_HIGH = (("scale", "ewa_lanczossharp"), ("cscale", "ewa_lanczossharp"), ("dscale", "mitchell"),
                    ("deband", "yes"), ("hdr_peak_percentile", "99.995"), ("hdr_contrast_recovery", "0.30"))

    def set_video_quality(self, level):
        defaults = getattr(self, "_q_defaults", None)
        if defaults is None:
            defaults = {}
            for name, _v in self.QUALITY_HIGH:
                try:
                    defaults[name] = self.m[name.replace("_", "-")]
                except Exception:
                    pass
            self._q_defaults = defaults
        for name, val in self.QUALITY_HIGH:
            if name not in defaults:
                continue                       # ältere mpv-Version kennt die Option nicht
            try:
                self.m[name.replace("_", "-")] = val if level == "high" else defaults[name]
            except Exception:
                pass

    def set_speed(self, x):
        try:
            self.m.speed = float(x)
        except Exception:
            pass

    def audio_devices(self):
        try:
            return [(d.get("name"), d.get("description") or d.get("name")) for d in (self.m.audio_device_list or [])]
        except Exception:
            return []

    VIS_AF = "@nnvis:lavfi=[astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=RMS_level+Peak_level]"
    VIS_BANDS = (55, 110, 220, 440, 880, 1760, 3500, 7000, 12000)

    @classmethod
    def vis_band_graph(cls):
        """Stereo-Signal + je Frequenzband ein Mono-Messkanal → astats pro Kanal → wieder nur Stereo heraus.
        Die Messwerte hängen als Metadaten am (unveränderten) Stereo-Signal."""
        n = len(cls.VIS_BANDS)
        g = ["aformat=channel_layouts=stereo,asplit=2[m][a]", f"[a]asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
        for i, f in enumerate(cls.VIS_BANDS):
            g.append(f"[s{i}]bandpass=f={f}:width_type=q:w=1.4,pan=mono|c0=0.5*c0+0.5*c1[b{i}]")
        g.append("[m]" + "".join(f"[b{i}]" for i in range(n)) + f"amerge=inputs={n + 1},"
                 "astats=metadata=1:reset=1:measure_overall=none:measure_perchannel=RMS_level+Peak_level,"
                 "pan=stereo|c0=c0|c1=c1")
        return "@nnvis:lavfi=[" + ";".join(g) + "]"

    def set_bands(self, on):
        if bool(on) != getattr(self, "_bands_on", False):
            self._bands_on = bool(on)
            if hasattr(self, "_filter_args"):
                self.set_filter(*self._filter_args, bitperfect=getattr(self, "_bitperfect", False))

    def bands(self):
        """Pegel je Frequenzband 0…1 (für die Visualisierung) oder None."""
        if not getattr(self, "_bands_on", False) or not self._vis_ok:
            return None
        try:
            md = self.m._get_property("af-metadata/nnvis") or {}
        except Exception:
            return None
        n = len(self.VIS_BANDS)
        vals = []
        for i in range(n):
            try:
                db = float(md.get(f"lavfi.astats.{i + 3}.RMS_level", "-inf"))
            except ValueError:
                db = float("-inf")
            db += i * 1.2                                   # Höhen haben weniger Energie – etwas anheben
            vals.append(0.0 if db != db or db < -62 else max(0.0, min(1.0, (db + 58) / 46)))
        return vals

    def level(self):
        """Aktueller Pegel 0…1 (für die Waveform unten links) oder None."""
        if not self._vis_ok:
            return None
        try:
            md = self.m._get_property("af-metadata/nnvis") or {}
            if getattr(self, "_bands_on", False):           # Messung pro Kanal: Stereo-Kanäle 1 und 2
                db = max(float(md.get("lavfi.astats.1.RMS_level", "-inf")), float(md.get("lavfi.astats.2.RMS_level", "-inf")))
                pk = max(float(md.get("lavfi.astats.1.Peak_level", "-inf")), float(md.get("lavfi.astats.2.Peak_level", "-inf")))
            else:
                db = float(md.get("lavfi.astats.Overall.RMS_level", "-inf"))
                pk = float(md.get("lavfi.astats.Overall.Peak_level", "-inf"))
        except Exception:
            return None
        db = max(db, pk - 6)
        return 0.0 if db != db or db < -60 else max(0.0, min(1.0, (db + 48) / 44))

    def set_filter(self, enabled, gains, preamp, bitperfect=False):
        self._filter_args = (enabled, gains, preamp)
        self._bitperfect = bitperfect
        if bitperfect:                             # nichts darf die Samples anfassen
            try:
                self.m.command("af", "clr", "")
            except Exception:
                pass
            return
        af = eq_filter(enabled, gains, preamp, self._limiter_level)
        if self._vis_ok:
            vis = self.vis_band_graph() if getattr(self, "_bands_on", False) else self.VIS_AF
            af = f"{af},{vis}" if af else vis
        try:
            self.m.command("af", "set", af) if af else self.m.command("af", "clr", "")
        except Exception:
            if self._limiter_level:                # ältere FFmpeg-Versionen kennen „level“ nicht
                self._limiter_level = False
                self.set_filter(enabled, gains, preamp)
            elif getattr(self, "_bands_on", False):    # Bänder-Messung nicht möglich → nur Gesamtpegel
                self._bands_on = False
                self.set_filter(enabled, gains, preamp)
            elif self._vis_ok:                     # astats nicht verfügbar → ohne Waveform weiter
                self._vis_ok = False
                self.set_filter(enabled, gains, preamp)

    def set_replaygain(self, mode):
        try:
            self.m.replaygain = mode if mode in ("track", "album") else "no"
        except Exception:
            pass

    def shutdown(self):
        try:
            with _MPV_LIFE:
                self.m.terminate()
        except Exception:
            pass


# ── Casting: Musik und Videos an Geräte im Heimnetz schicken (DLNA/UPnP) ─────────────────────────────────────
# NeoNote stellt die Datei über einen kleinen HTTP-Server bereit, das Gerät (Fernseher, AV-Receiver, Yamaha
# MusicCast, Sonos …) holt sie sich und spielt sie selbst ab. NeoNote wird dabei zur Fernbedienung.
CAST_HTTP_PORT = 47900          # feste Ports, damit man sie in einer Firewall freigeben kann
CAST_SSDP_PORT = 47901           # Antworten der DLNA-Suche
CAST_MDNS_PORT = 47902           # Antworten der Chromecast-/AirPlay-Suche
CAST_AP_CONTROL_PORT = 47903     # AirPlay: Steuerung und Zeitabgleich (das Gerät schickt Anfragen hierher)
CAST_AP_TIMING_PORT = 47904


CAST_FW_NAME = "NeoNote Casting"


def cast_firewall_status():
    """Welche Firewall ist aktiv und lässt sie Casting durch? → (art, ok). art: windows/ufw/firewalld/None;
    ok: True/False, None = unbekannt (ufw verrät seine Regeln nur dem Administrator)."""
    if IS_WIN:
        try:
            r = subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", f"name={CAST_FW_NAME}"],
                               capture_output=True, timeout=8, creationflags=0x08000000)
            return "windows", r.returncode == 0
        except Exception:
            return "windows", None
    fw = shutil.which("firewall-cmd")
    if fw and not FLATPAK_ID:
        try:
            r = subprocess.run([fw, "--state"], capture_output=True, text=True, timeout=5)
            if r.returncode == 0:
                ports = subprocess.run([fw, "--list-ports"], capture_output=True, text=True, timeout=5).stdout
                return "firewalld", ("47900/tcp" in ports and "47901-47904/udp" in ports)
        except Exception:
            pass
    for etc in ((Path("/run/host/etc"), Path("/etc")) if FLATPAK_ID else (Path("/etc"),)):
        try:
            conf = (etc / "ufw" / "ufw.conf").read_text(errors="replace")
        except OSError:
            continue
        if re.search(r"^\s*ENABLED\s*=\s*yes", conf, re.M):
            return "ufw", None
    if FLATPAK_ID:
        for etc in (Path("/run/host/etc"),):
            if (etc / "firewalld" / "firewalld.conf").exists():
                return "firewalld", None
    return None, True


def cast_firewall_commands(kind):
    if kind == "ufw":
        return ["sudo ufw allow 47900/tcp comment 'NeoNote Casting'",
                "sudo ufw allow 47901:47904/udp comment 'NeoNote Casting'"]
    if kind == "firewalld":
        return ["sudo firewall-cmd --permanent --add-port=47900/tcp --add-port=47901-47904/udp",
                "sudo firewall-cmd --reload"]
    return []


def _bind_udp(sock, port):
    """Festen Port nehmen (für Firewall-Freigaben), sonst irgendeinen freien. Beim Neuverbinden ist der Port der
    vorigen Verbindung evtl. noch kurz belegt – darum ein paar Mal versuchen statt auf einen zufälligen
    (von der Firewall blockierten) Port auszuweichen."""
    import socket
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except OSError:
        pass
    for _ in range(20):
        try:
            sock.bind(("", port))
            return
        except OSError:
            time.sleep(0.1)
    crash_note(f"Streamen: Port {port} belegt – nehme einen anderen (Firewall-Freigabe greift dann nicht)")
    sock.bind(("", 0))
_UPNP_RENDERER = "urn:schemas-upnp-org:device:MediaRenderer:1"
_DLNA_FLAGS = "DLNA.ORG_OP=01;DLNA.ORG_CI=0;DLNA.ORG_FLAGS=01700000000000000000000000000000"
_CAST_MIME = {
    ".mp3": "audio/mpeg", ".flac": "audio/flac", ".m4a": "audio/mp4", ".aac": "audio/aac", ".alac": "audio/mp4",
    ".ogg": "audio/ogg", ".oga": "audio/ogg", ".opus": "audio/ogg", ".wav": "audio/wav", ".wma": "audio/x-ms-wma",
    ".aif": "audio/aiff", ".aiff": "audio/aiff", ".dsf": "audio/x-dsf", ".dff": "audio/x-dff", ".ape": "audio/x-ape",
    ".wv": "audio/x-wavpack", ".mka": "audio/x-matroska",
    ".mp4": "video/mp4", ".m4v": "video/mp4", ".mkv": "video/x-matroska", ".webm": "video/webm",
    ".avi": "video/x-msvideo", ".mov": "video/quicktime", ".wmv": "video/x-ms-wmv", ".mpg": "video/mpeg",
    ".mpeg": "video/mpeg", ".ts": "video/mp2t", ".m2ts": "video/mp2t", ".3gp": "video/3gpp",
}
# Geräte im Heimnetz nie über einen Proxy ansprechen (HTTP_PROXY u. ä.)
_LAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _cast_xml(data):
    """XML aus dem Heimnetz lesen – ohne DTD und Entitäten (Schutz vor manipulierten Antworten)."""
    import xml.etree.ElementTree as ET
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ValueError("XML mit DTD abgelehnt")
    return ET.fromstring(data)


def _xtag(el):
    return str(el.tag).rsplit("}", 1)[-1]


def _xfind(el, name):
    for e in el.iter():
        if _xtag(e) == name:
            return e
    return None


def _xtext(el, name):
    e = _xfind(el, name)
    return (e.text or "").strip() if e is not None and e.text else ""


def _hms(ms):
    sec = max(0, int(ms // 1000))
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}"


def _hms_ms(t):
    """„1:02:03.500“ → Millisekunden (0 bei „NOT_IMPLEMENTED“ u. ä.)."""
    try:
        parts = [float(x) for x in str(t).strip().split(":")]
    except ValueError:
        return 0
    ms = 0.0
    for x in parts:
        ms = ms * 60 + x
    return int(ms * 1000)


class CastDevice:
    kind = "dlna"

    def __init__(self, name, host, location, av_url, av_type, rc_url="", rc_type="", model="", udn=""):
        self.name, self.host, self.location = name, host, location
        self.av_url, self.av_type, self.rc_url, self.rc_type = av_url, av_type, rc_url, rc_type
        self.model, self.udn = model, udn

    @property
    def key(self):
        return self.udn or self.location


def dlna_describe(location, host, timeout=3.0):
    """Gerätebeschreibung laden: Name und Steuer-Adressen für Wiedergabe (AVTransport) und Lautstärke."""
    u = urllib.parse.urlsplit(location)
    if u.scheme != "http" or u.hostname != host:         # nur das Gerät selbst, das geantwortet hat
        return None
    with _LAN.open(location, timeout=timeout) as r:
        data = r.read(512 * 1024)
    root = _cast_xml(data)
    dev = None
    for e in root.iter():
        if _xtag(e) == "device" and "MediaRenderer" in _xtext(e, "deviceType"):
            dev = e
            break
    dev = dev if dev is not None else _xfind(root, "device")
    if dev is None:
        return None
    base = _xtext(root, "URLBase") or location
    av = rc = ("", "")
    for e in dev.iter():
        if _xtag(e) != "service":
            continue
        st, cu = _xtext(e, "serviceType"), _xtext(e, "controlURL")
        if not cu:
            continue
        url = urllib.parse.urljoin(base, cu)
        if urllib.parse.urlsplit(url).hostname != host:   # Steuerung nur beim Gerät selbst
            continue
        if ":AVTransport:" in st and not av[0]:
            av = (url, st)
        elif ":RenderingControl:" in st and not rc[0]:
            rc = (url, st)
    if not av[0]:
        return None
    name = _xtext(dev, "friendlyName") or host
    model = " ".join(x for x in (_xtext(dev, "manufacturer"), _xtext(dev, "modelName")) if x)
    return CastDevice(name, host, location, av[0], av[1], rc[0], rc[1], model, _xtext(dev, "UDN"))


def lan_ipv4s():
    """Eigene IPv4-Adressen im Heimnetz (alle Adapter) – ohne Loopback und ohne „169.254“ (kein DHCP)."""
    import socket
    ips = []

    def add(ip):
        if ip and not ip.startswith(("127.", "169.254.")) and ip not in ips:
            ips.append(ip)
    try:
        add(lan_ip_for("239.255.255.250"))            # der Adapter, den das System für Multicast nimmt
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            add(info[4][0])
    except OSError:
        pass
    return ips


def _multicast_send(s, pkt, group, ips):
    """Über jeden Adapter einzeln senden: Windows nimmt sonst nur einen – mit WSL, Hyper-V, VirtualBox oder
    VPN oft den falschen, und die Geräte im Heimnetz hören die Anfrage nie."""
    import socket
    sent = False
    for ip in ips or [None]:
        try:
            if ip:
                s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
            s.sendto(pkt, group)
            sent = True
        except OSError:
            pass
    return sent


def dlna_discover(timeout=3.0):
    """Geräte im Heimnetz suchen, die Medien abspielen können (SSDP: „MediaRenderer“)."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("", CAST_SSDP_PORT))
        except OSError:
            s.bind(("", 0))
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        ips = lan_ipv4s()
        for st in (_UPNP_RENDERER, "urn:schemas-upnp-org:service:AVTransport:1"):
            msg = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\n"
                   f"MX: 2\r\nST: {st}\r\nUSER-AGENT: NeoNote/{APP_VERSION} UPnP/1.1\r\n\r\n").encode()
            for _ in range(2):
                _multicast_send(s, msg, ("239.255.255.250", 1900), ips)
        s.settimeout(0.3)
        locs, end = {}, time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                data, addr = s.recvfrom(65507)
            except (socket.timeout, OSError):
                continue
            for line in data.decode("latin-1", "replace").split("\r\n"):
                k, _, v = line.partition(":")
                if k.strip().lower() == "location" and v.strip():
                    locs.setdefault(v.strip(), addr[0])
    finally:
        port = s.getsockname()[1] if s.fileno() != -1 else "?"
        s.close()
    crash_note(f"Streamen: DLNA-Suche über {', '.join(ips) or 'Standard'} (Port {port}) – "
               f"{len(set(locs.values()))} Gerät(e) antworten: {', '.join(sorted(set(locs.values()))) or '–'}")
    devs = {}
    for loc, host in locs.items():
        try:
            d = dlna_describe(loc, host)
        except Exception as e:
            crash_note(f"Casting: {host} – Beschreibung nicht lesbar: {type(e).__name__}: {e}")
            continue
        if d is not None:
            devs.setdefault(d.key, d)
    return sorted(devs.values(), key=lambda d: d.name.lower())


def _soap_error(action, code, data):
    desc = ""
    try:
        err = _cast_xml(data)
        desc = " ".join(x for x in (_xtext(err, "errorCode"), _xtext(err, "errorDescription")) if x)
    except Exception:
        pass
    return RuntimeError(f"{action}: {desc or code}")


def dlna_soap(url, stype, action, args=(), timeout=6.0, pool=None):
    """UPnP-Befehl senden. Mit pool (dict) bleibt die Verbindung zum Gerät offen: Bei der sekündlichen
    Statusabfrage öffnet NeoNote sonst Hunderte Verbindungen, und manche Receiver (z. B. Yamaha) bleiben
    dann nach ein paar Minuten mitten im Titel hängen."""
    body = "".join(f"<{k}>{html.escape(str(v), quote=False)}</{k}>" for k, v in args)
    env = ('<?xml version="1.0" encoding="utf-8"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
           's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body>'
           f'<u:{action} xmlns:u="{stype}">{body}</u:{action}></s:Body></s:Envelope>').encode("utf-8")
    hdrs = {"Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": f'"{stype}#{action}"',
            "User-Agent": f"NeoNote/{APP_VERSION} UPnP/1.1"}
    if pool is not None:
        import http.client
        u = urllib.parse.urlsplit(url)
        key = (u.hostname, u.port or 80)
        path = (u.path or "/") + ("?" + u.query if u.query else "")
        for attempt in (0, 1):
            conn = pool.get(key)
            fresh = conn is None
            if fresh:
                conn = pool[key] = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout)
            try:
                conn.request("POST", path, body=env, headers=hdrs)
                r = conn.getresponse()
                data = r.read()
                if r.will_close:
                    conn.close(); pool.pop(key, None)
                break
            except (http.client.HTTPException, OSError):
                conn.close(); pool.pop(key, None)
                if attempt or fresh:         # frische Verbindung klappt auch nicht → wirklich ein Fehler
                    raise
        if r.status >= 400:
            raise _soap_error(action, r.status, data) from None
        resp = _xfind(_cast_xml(data), action + "Response")
        return {_xtag(c): (c.text or "") for c in resp} if resp is not None else {}
    req = urllib.request.Request(url, data=env, method="POST", headers=hdrs)
    try:
        with _LAN.open(req, timeout=timeout) as r:
            data = r.read(256 * 1024)
    except urllib.error.HTTPError as e:
        desc = ""
        try:
            err = _cast_xml(e.read(64 * 1024))
            desc = " ".join(x for x in (_xtext(err, "errorCode"), _xtext(err, "errorDescription")) if x)
        except Exception:
            pass
        raise RuntimeError(f"{action}: {desc or e.code}") from None
    resp = _xfind(_cast_xml(data), action + "Response")
    return {_xtag(c): (c.text or "") for c in resp} if resp is not None else {}


def lan_ip_for(host):
    """Eigene Adresse im Heimnetz, über die das Gerät NeoNote erreicht."""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect((host, 9))                 # kein Paket wird gesendet – nur die Route wird bestimmt
        return s.getsockname()[0]
    finally:
        s.close()


class _FastStartFile:
    """MP4/M4A, deren Inhaltsverzeichnis (moov) hinter den Tondaten (mdat) steht, so ausliefern, als stünde es
    vorne („faststart“). Manche Geräte (z. B. Yamaha-Receiver) können solche Dateien sonst nicht nachladen und
    nicht springen. Die Datei selbst bleibt unverändert – umgestellt wird nur beim Senden."""

    CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl"}

    @staticmethod
    def _atoms(f, start, end):
        import struct
        out, pos = [], start
        while pos + 8 <= end:
            f.seek(pos)
            hdr = f.read(16)
            if len(hdr) < 8:
                break
            size, typ = struct.unpack(">I4s", hdr[:8])
            head = 8
            if size == 1:
                if len(hdr) < 16:
                    break
                size, head = struct.unpack(">Q", hdr[8:16])[0], 16
            elif size == 0:
                size = end - pos
            if size < head or pos + size > end:
                break
            out.append((typ, pos, size, head))
            pos += size
        return out

    @classmethod
    def make(cls, path):
        """Gibt ein _FastStartFile zurück – oder None, wenn nichts umzustellen ist (oder es nicht geht)."""
        import struct
        try:
            total = os.path.getsize(path)
            with open(path, "rb") as f:
                top = cls._atoms(f, 0, total)
                types = [t for t, *_ in top]
                if b"moov" not in types or b"mdat" not in types or types.index(b"moov") < types.index(b"mdat"):
                    return None
                if types.count(b"mdat") != 1 or types.count(b"moov") != 1:
                    return None                       # mehrere Datenblöcke: Verschieben wäre nicht eindeutig
                if sum(sz for _, _, sz, _ in top) != total:
                    return None                       # Datei unvollständig/ungewöhnlich → lieber unverändert
                _, mpos, msize, _ = top[types.index(b"moov")]
                if msize > 64 * 1024 * 1024:
                    return None
                f.seek(mpos)
                moov = bytearray(f.read(msize))
        except OSError:
            return None
        delta = msize                                 # alles hinter dem neuen moov rückt um seine Größe nach hinten

        def patch(buf, start, end):
            pos = start
            while pos + 8 <= end:
                size, typ = struct.unpack_from(">I4s", buf, pos)
                head = 8
                if size == 1:
                    size, head = struct.unpack_from(">Q", buf, pos + 8)[0], 16
                if size < head or pos + size > end:
                    raise ValueError("kaputtes Atom")
                if typ in cls.CONTAINERS:
                    patch(buf, pos + head, pos + size)
                elif typ == b"stco":
                    n = struct.unpack_from(">I", buf, pos + head + 4)[0]
                    for i in range(n):
                        o = pos + head + 8 + 4 * i
                        v = struct.unpack_from(">I", buf, o)[0] + delta
                        if v > 0xFFFFFFFF:
                            raise ValueError("zu groß für stco")
                        struct.pack_into(">I", buf, o, v)
                elif typ == b"co64":
                    n = struct.unpack_from(">I", buf, pos + head + 4)[0]
                    for i in range(n):
                        o = pos + head + 8 + 8 * i
                        struct.pack_into(">Q", buf, o, struct.unpack_from(">Q", buf, o)[0] + delta)
                pos += size
        try:
            patch(moov, 8 if struct.unpack_from(">I", moov, 0)[0] != 1 else 16, len(moov))
        except (ValueError, struct.error):
            return None
        segs = []                                     # (Bytes) oder (Startbyte in der Datei, Länge)
        for typ, pos, size, _ in top:
            if typ == b"moov":
                continue
            if typ == b"mdat" and moov is not None:
                segs.append(bytes(moov)); moov = None
            segs.append((pos, size))
        return cls(path, segs)

    def __init__(self, path, segs):
        self.path, self.segs = path, segs
        self.size = sum(len(s) if isinstance(s, bytes) else s[1] for s in segs)

    def chunks(self, start, end):
        """Bytes start…end (einschließlich) in Stücken liefern."""
        pos = 0
        with open(self.path, "rb") as f:
            for s in self.segs:
                n = len(s) if isinstance(s, bytes) else s[1]
                a, b = max(start, pos), min(end + 1, pos + n)
                if a < b:
                    if isinstance(s, bytes):
                        yield s[a - pos:b - pos]
                    else:
                        f.seek(s[0] + a - pos)
                        left = b - a
                        while left > 0:
                            c = f.read(min(65536, left))
                            if not c:
                                return
                            yield c
                            left -= len(c)
                pos += n
                if pos > end:
                    return


class CastServer:
    """Kleiner HTTP-Server: liefert nur die Dateien, die gerade gecastet werden (zufällige, geheime Pfade)."""

    def __init__(self):
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        import secrets
        self._secrets = secrets
        self.files = {}                     # Token → (Pfad oder Bytes, MIME-Typ)
        self.last_write = 0.0               # zuletzt Musik/Video ans Gerät geschickt (monotonic)
        srv = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def do_HEAD(self):
                self._serve(True)

            def do_GET(self):
                self._serve(False)

            def _serve(self, head):
                parts = self.path.split("?", 1)[0].split("/")
                entry = srv.files.get(parts[2]) if len(parts) >= 3 and parts[1] == "m" else None
                if entry is None:
                    self.send_error(404); return
                src, mime = entry
                if not mime.startswith("image/"):
                    srv.note(f"Gerät {self.client_address[0]} holt {self.command} {self.headers.get('Range') or 'alles'}")
                try:
                    size = (len(src) if isinstance(src, bytes) else src.size if isinstance(src, _FastStartFile)
                            else os.path.getsize(src))
                except OSError:
                    self.send_error(404); return
                start, end, code = 0, size - 1, 200
                m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
                if m and (m.group(1) or m.group(2)):
                    if m.group(1):
                        start = int(m.group(1))
                        end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
                    else:
                        start = max(0, size - int(m.group(2)))
                    if start > end or start >= size:
                        self.send_response(416); self.send_header("Content-Range", f"bytes */{size}")
                        self.send_header("Content-Length", "0"); self.end_headers(); return
                    code = 206
                self.close_connection = True
                self.send_response(code)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(end - start + 1))
                self.send_header("Accept-Ranges", "bytes")
                if code == 206:
                    self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("transferMode.dlna.org", "Interactive" if mime.startswith("image/") else "Streaming")
                self.send_header("contentFeatures.dlna.org", _DLNA_FLAGS)
                self.send_header("Connection", "close")
                self.end_headers()
                if head:
                    return
                try:
                    left = end - start + 1
                    if isinstance(src, bytes):
                        self.wfile.write(src[start:end + 1])
                        return
                    if isinstance(src, _FastStartFile):
                        for chunk in src.chunks(start, end):
                            self.wfile.write(chunk)
                            left -= len(chunk)
                            srv.last_write = time.monotonic()
                        return
                    with open(src, "rb") as f:
                        f.seek(start)
                        left = end - start + 1
                        while left > 0:
                            chunk = f.read(min(65536, left))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            left -= len(chunk)
                            srv.last_write = time.monotonic()
                except (BrokenPipeError, ConnectionResetError, OSError) as e:
                    if not mime.startswith("image/"):       # Gerät hat abgebrochen (z. B. beim Springen)
                        srv.note(f"Gerät {self.client_address[0]} bricht ab ({type(e).__name__}), "
                                 f"{end - start + 1 - left} von {end - start + 1} Bytes gesendet")

        try:
            self.httpd = ThreadingHTTPServer(("0.0.0.0", CAST_HTTP_PORT), Handler)
        except OSError:
            self.httpd = ThreadingHTTPServer(("0.0.0.0", 0), Handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, name="NeoNote-Cast-HTTP", daemon=True).start()

    @property
    def port(self):
        return self.httpd.server_address[1]

    _notes = 0

    def note(self, text):
        """Fürs Protokoll – höchstens 200 Einträge pro Sitzung, damit es nicht überläuft."""
        if self._notes < 200:
            self._notes += 1
            crash_note(f"Streamen: {text}")

    _fast = {}

    def publish(self, src, mime, name):
        """Datei (Pfad) oder Bytes freigeben → Pfad auf dem Server. Ältere Freigaben verfallen."""
        if isinstance(src, str) and Path(src).suffix.lower() in (".m4a", ".mp4", ".m4b", ".m4v", ".mov", ".alac"):
            key = (src, os.path.getmtime(src) if os.path.exists(src) else 0)
            if key not in self._fast:
                fs = _FastStartFile.make(src)
                self._fast = {key: fs}                # nur die letzte merken (Inhaltsverzeichnis im Speicher)
                if fs is not None:
                    crash_note(f"Streamen: {Path(src).name} – Inhaltsverzeichnis wird nach vorn gestellt")
            src = self._fast[key] or src
        token = self._secrets.token_urlsafe(16)
        self.files[token] = (src, mime)
        while len(self.files) > 8:
            self.files.pop(next(iter(self.files)))
        return f"/m/{token}/{urllib.parse.quote(name)}"

    def url(self, ip, rel):
        return f"http://{ip}:{self.port}{rel}"

    def shutdown(self):
        self.files.clear()
        try:
            self.httpd.shutdown(); self.httpd.server_close()
        except Exception:
            pass


class _CastBase(QObject):
    """Gemeinsame Grundlage der Cast-Wege: dieselbe Schnittstelle wie QMediaPlayer/MpvBackend,
    damit Wiedergabeleiste, Fortschritt und „nächster Titel“ ohne Sonderfälle funktionieren."""
    positionChanged = Signal(int)
    durationChanged = Signal(int)
    playbackStateChanged = Signal(object)
    mediaStatusChanged = Signal(object)
    errorOccurred = Signal(object, str)
    hasVideoChanged = Signal(bool)
    metaDataChanged = Signal()
    tracksChanged = Signal()
    advanced = Signal()
    lost = Signal(str)                       # Gerät antwortet nicht mehr
    deviceVolume = Signal(int)               # Lautstärke des Geräts (0–100) beim Verbinden
    _res = Signal(str, object)

    def __init__(self, parent, device, server, meta_cb=None):
        super().__init__(parent)
        from concurrent.futures import ThreadPoolExecutor
        self.dev, self.server, self.meta_cb = device, server, meta_cb
        self._ex = ThreadPoolExecutor(max_workers=1, thread_name_prefix="NeoNote-Cast")
        self._res.connect(self._on_res)
        self._src, self._state, self._status = "", QMediaPlayer.StoppedState, QMediaPlayer.NoMedia
        self._pos = self._dur = 0
        self._pos_t = time.monotonic()
        self._started = self._paused = self._seen_playing = self._ended = False
        self._polling, self._fails, self._gen = False, 0, 0
        self._vol_pending = self._seek_pending = None
        self._seek_check = None                      # [Ziel, gesendet, Versuche]: Sprung nach Neustart prüfen
        self._stale_noted = False
        self._closed = False
        self._poll = QTimer(self, interval=1000); self._poll.timeout.connect(self._poll_tick)
        self._tick = QTimer(self, interval=250); self._tick.timeout.connect(self._interp)
        self._vol_timer = QTimer(self, singleShot=True, interval=150); self._vol_timer.timeout.connect(self._send_volume)
        try:
            self.ip = lan_ip_for(device.host)
        except OSError:
            self.ip = ""

    # ── Hilfen ─────────────────────────────────────────────────────────────
    def _call(self, tag, fn, *a):
        gen = self._gen

        def run():
            try:
                r = fn(*a)
                self._res.emit(tag, (gen, r))
            except Exception as e:
                self._res.emit("error:" + tag, (gen, e))
        try:
            self._ex.submit(run)
        except RuntimeError:
            pass                                    # schon beendet

    def _set_status(self, st):
        self._status = st
        self.mediaStatusChanged.emit(st)

    def _update_state(self):
        st = (QMediaPlayer.StoppedState if not self._started else
              QMediaPlayer.PausedState if self._paused else QMediaPlayer.PlayingState)
        if st != self._state:
            self._state = st
            self.playbackStateChanged.emit(st)
        if self._started and not self._paused:
            self._poll.start(); self._tick.start()
        elif self._started:
            self._tick.stop(); self._poll.start()
        else:
            self._tick.stop(); self._poll.stop()

    def _media(self, src):
        """Gemeinsame Vorbereitung: Adresse fürs Gerät, MIME-Typ, Video?, Metadaten, Cover-Adresse."""
        meta = {}
        if self.meta_cb:
            try:
                meta = self.meta_cb(src) or {}
            except Exception:
                meta = {}
        if src.startswith(("http://", "https://")):
            uri, mime, video = src, meta.get("mime") or "audio/mpeg", False
        else:
            if not self.ip:
                raise RuntimeError(tr_("Keine Verbindung ins Heimnetz"))
            ext = Path(src).suffix.lower()
            mime = _CAST_MIME.get(ext) or mimetypes.guess_type(src)[0] or "application/octet-stream"
            video = mime.startswith("video/")
            uri = self.server.url(self.ip, self.server.publish(src, mime, "media" + ext)) if self.server else ""
        art = ""
        if meta.get("cover") and self.server and self.ip:
            art = self.server.url(self.ip, self.server.publish(meta["cover"], "image/jpeg", "cover.jpg"))
        return uri, mime, video, meta, art

    def _interp(self):
        if self._started and not self._paused and self._seen_playing:
            now = time.monotonic()
            pos = self._pos + (now - self._pos_t) * 1000
            if self._dur:
                pos = min(pos, self._dur)
            self._pos, self._pos_t = int(pos), now
            self.positionChanged.emit(self._pos)

    def _finished(self):
        """Titel ist am Gerät zu Ende – MainWindow schaltet dann weiter."""
        if self._ended:
            return
        self._ended, self._started = True, False
        if self._dur:
            self._pos = self._dur
            self.positionChanged.emit(self._pos)
        self._update_state()
        self._set_status(QMediaPlayer.EndOfMedia)

    def _failed(self, what, err):
        crash_note(f"Casting ({self.dev.name}, {self.dev.kind}): {what}: {err}")
        if what in ("load", "play"):
            self._started = False
            self._update_state()
            self._set_status(QMediaPlayer.InvalidMedia)
        self.errorOccurred.emit(QMediaPlayer.ResourceError,
                                tr_("{0} kann das nicht abspielen ({1})").format(self.dev.name, err))

    # ── QMediaPlayer-Schnittstelle (gemeinsam) ────────────────────────────
    def position(self):
        return int(self._pos)

    def duration(self):
        return int(self._dur)

    def playbackState(self):
        return self._state

    def mediaStatus(self):
        return self._status

    def source(self):
        return QUrl.fromLocalFile(self._src) if self._src and "://" not in self._src else QUrl(self._src)

    def metaData(self):
        return _MpvMeta({})

    def hasVideo(self):
        return False                                 # das Bild zeigt das Gerät

    def audioTracks(self):
        return []

    def subtitleTracks(self):
        return []

    def activeAudioTrack(self):
        return 0

    def activeSubtitleTrack(self):
        return -1

    def setActiveAudioTrack(self, i):
        pass

    def setActiveSubtitleTrack(self, i):
        pass

    def add_subtitle_file(self, path):
        pass

    def chapters(self):
        return []

    def current_chapter(self):
        return -1

    def set_next(self, src):
        pass

    def set_fade(self, f):
        pass

    def set_output(self, *a):
        pass

    def set_surround(self, on):
        pass

    def set_speed(self, x):
        pass

    def set_bands(self, on):
        pass

    def bands(self):
        return None

    def level(self):
        return None

    def set_volume(self, gain, muted):
        """NeoNotes Lautstärkeregler steuert die Lautstärke des Geräts (gebremst, damit es nicht ruckelt)."""
        lin = max(0.0, gain) ** 0.5                 # NeoNote regelt quadratisch, Geräte erwarten linear
        self._vol_pending = (0 if muted else max(0, min(100, int(round(lin * 100)))), muted)
        self._vol_timer.start()

    def _send_volume(self):
        if self._vol_pending is None:
            return
        vol, muted = self._vol_pending
        self._vol_pending = None
        self._apply_volume(vol, muted)

    def _apply_volume(self, vol, muted):
        pass

    def _poll_tick(self):
        pass

    def _on_res(self, tag, payload):
        pass

    def shutdown(self, stop_device=True):
        self._closed = True
        self._poll.stop(); self._tick.stop(); self._vol_timer.stop()
        self._gen += 1
        self._ex.shutdown(wait=False)


class CastBackend(_CastBase):
    """Wiedergabe auf einem DLNA/UPnP-Gerät (Fernseher, AV-Receiver, Netzwerklautsprecher)."""

    def __init__(self, parent, device, server, meta_cb=None):
        super().__init__(parent, device, server, meta_cb)
        self._pool = {}
        self._poll.setInterval(2000)                 # halb so viele Anfragen; die Anzeige läuft dazwischen weiter
        self._play_t = None                          # seit wann das Gerät ununterbrochen spielt
        self._cur = None                             # (Adresse, Beschreibung) des laufenden Titels
        self._dev_state = None
        self._rel_last, self._rel_t, self._rel_moved = -1, 0.0, False
        self._trans_t = None
        self._recover_n, self._recover_t = 0, 0.0
        if device.rc_url:
            self._call("volume?", self._rc, "GetVolume", [("Channel", "Master")])

    def _av(self, action, args=()):
        return dlna_soap(self.dev.av_url, self.dev.av_type, action, [("InstanceID", 0)] + list(args))

    def _rc(self, action, args=()):
        return dlna_soap(self.dev.rc_url, self.dev.rc_type, action, [("InstanceID", 0)] + list(args))

    def _reload(self, uri, didl, pos_ms):
        """Nach einem Hänger: Titel neu ans Gerät geben und weiterspielen (die Stelle setzt die Statusabfrage)."""
        self._load(uri, didl)
        self._play_ready(self._gen)
        return pos_ms

    def _play_ready(self, gen):
        """Play – mit etwas Geduld: Manche Geräte (z. B. Yamaha-Receiver) sind direkt nach dem Laden
        eines neuen Titels noch nicht bereit und lehnen Play mit „501 Action Failed“ ab."""
        for _ in range(8):                           # bis zu 2 s warten, bis der neue Titel angenommen ist
            if gen != self._gen:
                return None
            try:
                st = (self._av("GetTransportInfo").get("CurrentTransportState") or "").upper()
            except Exception:
                break
            if st and st != "TRANSITIONING":
                break
            time.sleep(0.25)
        for attempt in range(3):
            if gen != self._gen:                     # inzwischen anderer Titel gewählt
                return None
            try:
                return self._av("Play", [("Speed", "1")])
            except Exception as e:
                if attempt == 2 or not re.search(r"\b(501|701|705|714|716)\b|Action Failed|Transition", str(e)):
                    raise
                crash_note(f"Streamen ({self.dev.name}): Play abgelehnt ({e}) – neuer Versuch in 1,5 s")
                time.sleep(1.5)

    def _recover(self, reason):
        """Gerät hat mitten im Titel aufgehört: neu laden und an derselben Stelle weiterspielen –
        aber nicht endlos (z. B. wenn am Gerät selbst gestoppt wurde)."""
        now = time.monotonic()
        if not self._cur or self._recover_n >= 2 or (self._recover_n and now - self._recover_t < 60):
            crash_note(f"Streamen ({self.dev.name}): {reason} – gebe auf")
            self._started = False
            self._update_state()
            self.lost.emit(reason)
            return
        self._recover_n += 1
        self._recover_t = now
        pos = int(self._rel_last if self._rel_last > 0 else self._pos)   # zuletzt am Gerät gehörte Stelle
        crash_note(f"Streamen ({self.dev.name}): {reason} bei {fmt_time(pos / 1000)} → neu starten "
                   f"({self._recover_n}. Versuch)")
        self._gen += 1                               # alte Statusantworten verwerfen
        self._seen_playing = False
        self._play_t = None
        self._seek_pending = pos if pos > 2000 else None
        self._seek_check = None
        self._rel_last, self._rel_moved, self._trans_t = -1, False, None
        uri, didl = self._cur
        self._call("play", self._reload, uri, didl, pos)

    def _check_seek(self, rel, now):
        """Nach einem Neustart: Ist das Gerät wirklich an die alte Stelle gesprungen? Manche Geräte überhören
        den ersten Sprung gleich nach dem Start und spielen ab 0:00. Dann nach wenigen Sekunden erneut
        springen. Steht die Zeit dagegen schon an der Stelle, wird nichts wiederholt (wäre hörbar).
        Gibt True zurück, wenn der Poll hier enden soll."""
        tgt, t, n = self._seek_check
        if rel >= tgt - 3000:                        # angekommen
            if n:
                crash_note(f"Streamen ({self.dev.name}): spielt wieder bei {fmt_time(rel / 1000)}")
            self._seek_check = None
            return False
        if now - t < 5:
            return False
        if n >= 3:
            crash_note(f"Streamen ({self.dev.name}): Sprung zu {fmt_time(tgt / 1000)} klappt nicht – spielt ab "
                       f"{fmt_time(rel / 1000)} weiter")
            self._seek_check = None
            return False
        crash_note(f"Streamen ({self.dev.name}): ist bei {fmt_time(rel / 1000)} statt "
                   f"{fmt_time(tgt / 1000)} → springe erneut ({n + 1}. Mal)")
        self._seek_check = [tgt, now, n + 1]
        self._call("seek", self._av, "Seek", [("Unit", "REL_TIME"), ("Target", _hms(tgt))])
        return False

    def _prepare(self, src):
        """Adresse fürs Gerät und Beschreibung (DIDL-Lite) mit Titel, Interpret, Album und Cover."""
        uri, mime, video, meta, art = self._media(src)
        if src.startswith(("http://", "https://")):
            cls = "object.item.audioItem.audioBroadcast"
        else:
            cls = "object.item.videoItem" if video else "object.item.audioItem.musicTrack"
        e = lambda x: html.escape(str(x or ""), quote=True)
        dur = f' duration="{_hms(meta["duration"])}.000"' if meta.get("duration") else ""
        didl = ('<DIDL-Lite xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/" '
                'xmlns:dlna="urn:schemas-dlna-org:metadata-1-0/">'
                f'<item id="0" parentID="-1" restricted="1"><dc:title>{e(meta.get("title") or Path(src).stem)}</dc:title>'
                + (f'<upnp:artist>{e(meta["artist"])}</upnp:artist><dc:creator>{e(meta["artist"])}</dc:creator>'
                   if meta.get("artist") else "")
                + (f'<upnp:album>{e(meta["album"])}</upnp:album>' if meta.get("album") else "")
                + (f'<upnp:albumArtURI dlna:profileID="JPEG_TN">{e(art)}</upnp:albumArtURI>' if art else "")
                + f'<upnp:class>{cls}</upnp:class>'
                f'<res protocolInfo="http-get:*:{e(mime)}:{_DLNA_FLAGS}"{dur}>{e(uri)}</res></item></DIDL-Lite>')
        return uri, didl, meta

    def _load(self, uri, didl):
        try:
            self._av("Stop")
        except Exception:
            pass
        self._av("SetAVTransportURI", [("CurrentURI", uri), ("CurrentURIMetaData", didl)])
        return True

    def setSource(self, url):
        src = url.toLocalFile() if url.isLocalFile() else url.toString()
        self._gen += 1                               # Antworten zum vorigen Titel verwerfen
        self._src, self._pos, self._dur = src, 0, 0
        self._started = self._paused = self._seen_playing = self._ended = False
        self._seek_pending = self._seek_check = None
        self._update_state()
        self.positionChanged.emit(0)
        if not src:
            self._set_status(QMediaPlayer.NoMedia)
            self._call("stop", self._av, "Stop")
            return
        try:
            uri, didl, meta = self._prepare(src)
        except Exception as e:
            self._set_status(QMediaPlayer.InvalidMedia)
            self.errorOccurred.emit(QMediaPlayer.ResourceError, str(e))
            return
        self._file_dur = int(meta.get("duration") or 0)    # Dauer laut Datei – verlässlicher als die Angabe des Geräts
        if self._file_dur:
            self._dur = self._file_dur
            self.durationChanged.emit(self._dur)
        self._cur = (uri, didl)
        self._recover_n = 0
        self._play_t = None
        self._rel_last, self._rel_moved, self._trans_t = -1, False, None
        self._set_status(QMediaPlayer.LoadingMedia)
        self._call("load", self._load, uri, didl)

    def play(self):
        if not self._src:
            return
        if self._ended:                              # zu Ende: von vorn
            self.setSource(self.source())
        self._started, self._paused = True, False
        self._pos_t = time.monotonic()
        self._update_state()
        self._call("play", self._play_ready, self._gen)

    def pause(self):
        if not self._started:
            return
        self._interp()
        self._paused = True
        self._update_state()
        self._call("pause", self._av, "Pause")

    def stop(self):
        self._gen += 1
        self._started = self._paused = False
        self._pos = 0
        self._update_state()
        self.positionChanged.emit(0)
        self._call("stop", self._av, "Stop")

    def setPosition(self, ms):
        ms = max(0, int(ms))
        self._pos, self._pos_t = ms, time.monotonic()
        self.positionChanged.emit(ms)
        self._seek_check = None                            # selbst gesprungen: nichts mehr nachprüfen
        if self._started and not self._seen_playing:      # Gerät lädt noch: springen, sobald es spielt
            self._seek_pending = ms
            return
        self._call("seek", self._av, "Seek", [("Unit", "REL_TIME"), ("Target", _hms(ms))])

    def _apply_volume(self, vol, muted):
        if self.dev.rc_url:
            self._call("volume", self._rc, "SetVolume", [("Channel", "Master"), ("DesiredVolume", vol)])

    def _poll_tick(self):
        if self._polling:
            return
        self._polling = True
        self._call("poll", lambda: (self._av("GetPositionInfo"), self._av("GetTransportInfo")))

    def _on_res(self, tag, payload):
        gen, r = payload
        if tag in ("poll", "error:poll"):
            self._polling = False
        if tag.startswith("error:"):
            what = tag[6:]
            if what == "poll":
                self._fails += 1
                if self._fails == 6 and self._started:
                    self.lost.emit(str(r))
                return
            if what in ("volume", "volume?", "stop") or gen != self._gen:
                return
            self._failed(what, r)
            return
        self._fails = 0 if tag == "poll" else self._fails
        if tag == "volume?":
            try:
                self.deviceVolume.emit(int(r.get("CurrentVolume", "")))
            except (ValueError, TypeError):
                pass
            return
        if gen != self._gen:
            return
        if tag == "load":
            self._set_status(QMediaPlayer.LoadedMedia)
        elif tag == "poll":
            pi, ti = r
            state = (ti.get("CurrentTransportState") or "").upper()
            now = time.monotonic()
            if state != self._dev_state:
                crash_note(f"Streamen ({self.dev.name}): Gerät meldet {state or '?'} bei {pi.get('RelTime', '?')}")
                self._dev_state = state
            if state == "PLAYING":
                self._play_t = self._play_t or now
            steady = self._play_t is not None and now - self._play_t >= 60      # lief mindestens 1 Minute
            if state == "TRANSITIONING" and self._seen_playing and self._started and not self._paused:
                self._trans_t = self._trans_t or now
                if now - self._trans_t > 20 and steady:    # lädt seit 20 s nach: hängt
                    self._recover(f"{self.dev.name} lädt nicht weiter")
                    return
            else:
                self._trans_t = None
            dur = _hms_ms(pi.get("TrackDuration", ""))
            if dur > 0 and not getattr(self, "_file_dur", 0) and abs(dur - self._dur) > 1000:
                self._dur = dur
                self.durationChanged.emit(dur)
            if state == "PLAYING":
                first = not self._seen_playing
                self._seen_playing = True
                rel = _hms_ms(pi.get("RelTime", ""))
                if rel != self._rel_last:
                    self._stale_noted = False
                    if self._rel_last >= 0 and rel > self._rel_last:
                        self._rel_moved = True
                    self._rel_last, self._rel_t = rel, now
                    if self._recover_n and now - self._recover_t > 60:
                        self._recover_n = 0                  # läuft wieder stabil
                elif (steady and self._rel_moved and not first and not self._paused and now - self._rel_t > 12
                      and (not self._dur or rel < self._dur - 3000)):
                    if now - getattr(self.server, "last_write", 0) < 8:
                        # Holt noch Daten, spielt also – meldet nur eine stehende Zeit (Yamaha nach einem
                        # WLAN-Aussetzer). Kein Neustart, der wäre hörbar.
                        if not self._stale_noted:
                            self._stale_noted = True
                            crash_note(f"Streamen ({self.dev.name}): Zeitangabe steht bei {fmt_time(rel / 1000)}, "
                                       f"Gerät holt aber weiter Daten – kein Neustart")
                    else:
                        self._recover(f"{self.dev.name} spielt nicht weiter")   # „spielt“, steht aber
                        return
                if self._seek_check and not first and self._check_seek(rel, now):
                    return
                if rel or first:
                    self._pos, self._pos_t = rel, time.monotonic()
                    self.positionChanged.emit(self._pos)
                if first:
                    self._set_status(QMediaPlayer.BufferedMedia)
                    if self._seek_pending:
                        ms, self._seek_pending = self._seek_pending, None
                        self.setPosition(ms)
                        self._seek_check = [ms, now, 0]   # nachsehen, ob das Gerät wirklich dort weiterspielt
                if self._paused and self._started:           # am Gerät fortgesetzt
                    self._paused = False; self._update_state()
            elif state == "PAUSED_PLAYBACK" and self._started and not self._paused and self._seen_playing:
                self._paused = True; self._update_state()     # am Gerät pausiert
            elif (state in ("STOPPED", "NO_MEDIA_PRESENT") and self._started and not self._paused
                  and self._seen_playing):
                played = now - self._play_t if self._play_t else 0
                self._play_t = None
                last = int(self._rel_last if self._rel_last > 0 else self._pos)   # zuletzt am Gerät gehörte Stelle
                crash_note(f"Streamen ({self.dev.name}): Gerät stoppt bei {fmt_time(last / 1000)} von "
                           f"{fmt_time(self._dur / 1000) if self._dur else '?'}")
                # Mitten im Titel von selbst aufgehört (z. B. Yamaha): an derselben Stelle weiterspielen –
                # schon nach 10 s Laufzeit, nicht erst nach einer Minute. _recover gibt nach 2 Versuchen auf.
                if played >= 10 and self._dur and last < self._dur - 10000:
                    self._recover(f"{self.dev.name} hat mitten im Titel aufgehört")
                else:
                    self._finished()                          # Titel zu Ende (oder am Gerät beendet)

    def shutdown(self, stop_device=True):
        if stop_device and not self._closed:
            self._call("stop", self._av, "Stop")
        pool = self._pool

        def close_pool():
            for c in list(pool.values()):
                try:
                    c.close()
                except Exception:
                    pass
            pool.clear()
        self._call("bye", close_pool)
        super().shutdown(stop_device)


DlnaBackend = CastBackend


# ── mDNS: Chromecast- und AirPlay-Geräte finden (ohne zusätzliche Bibliotheken) ──────────────────────────
_MDNS_SERVICES = ("_googlecast._tcp.local", "_raop._tcp.local")


def _dns_name(data, off):
    labels, jumps, end = [], 0, None
    while True:
        if off >= len(data):
            raise ValueError("DNS-Name abgeschnitten")
        n = data[off]
        if n == 0:
            off += 1
            break
        if n & 0xC0 == 0xC0:                        # Zeiger (Namenskompression)
            if end is None:
                end = off + 2
            off = ((n & 0x3F) << 8) | data[off + 1]
            jumps += 1
            if jumps > 30:
                raise ValueError("DNS-Zeigerschleife")
            continue
        labels.append(data[off + 1:off + 1 + n].decode("utf-8", "replace"))
        off += 1 + n
    return ".".join(labels), (end if end is not None else off)


def _dns_encode(name):
    out = b""
    for part in name.rstrip(".").split("."):
        b = part.encode("utf-8")
        out += bytes([len(b)]) + b
    return out + b"\x00"


def _dns_records(data):
    """Antwort-, Autoritäts- und Zusatzeinträge einer mDNS-Antwort: [(name, typ, wert)]."""
    import socket
    import struct
    _id, flags, qd, an, ns, ar = struct.unpack("!HHHHHH", data[:12])
    off, out = 12, []
    for _ in range(qd):
        _n, off = _dns_name(data, off)
        off += 4
    for _ in range(an + ns + ar):
        name, off = _dns_name(data, off)
        t, _cls, _ttl, rdl = struct.unpack("!HHIH", data[off:off + 10])
        off += 10
        rd, rdo = data[off:off + rdl], off
        off += rdl
        if t == 12:
            out.append((name, t, _dns_name(data, rdo)[0]))
        elif t == 33 and rdl >= 7:
            port = struct.unpack("!H", rd[4:6])[0]
            out.append((name, t, (_dns_name(data, rdo + 6)[0], port)))
        elif t == 16:
            txt, i = {}, 0
            while i < len(rd):
                n = rd[i]
                k, _, v = rd[i + 1:i + 1 + n].decode("utf-8", "replace").partition("=")
                if k:
                    txt[k.lower()] = v
                i += 1 + n
            out.append((name, t, txt))
        elif t == 1 and rdl == 4:
            out.append((name, t, socket.inet_ntoa(rd)))
    return out


def mdns_browse(services=_MDNS_SERVICES, timeout=2.5):
    """Geräte per mDNS suchen. Rückgabe: [{service, instance, host, ip, port, txt}]."""
    import socket
    import struct
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    ptr, srv, txt, addr, src_ip = {}, {}, {}, {}, {}
    try:
        _bind_udp(s, CAST_MDNS_PORT)                 # „Legacy Unicast“: Geräte antworten direkt an diesen Port
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
        s.settimeout(0.25)

        def query(qs):
            if not qs:
                return
            pkt = struct.pack("!HHHHHH", 0, 0, len(qs), 0, 0, 0)
            pkt += b"".join(_dns_encode(n) + struct.pack("!HH", t, 0x8001) for n, t in qs)
            _multicast_send(s, pkt, ("224.0.0.251", 5353), ips)

        ips = lan_ipv4s()
        query([(svc, 12) for svc in services])
        start, asked = time.monotonic(), False
        while time.monotonic() - start < timeout:
            if not asked and time.monotonic() - start > 1.0:
                asked = True                         # fehlende Angaben gezielt nachfragen
                missing = [(i, 33) for il in ptr.values() for i in il if i.lower() not in srv]
                missing += [(i, 16) for il in ptr.values() for i in il if i.lower() not in txt]
                missing += [(h, 1) for h, _p in srv.values() if h.lower() not in addr]
                query(missing[:30] or [(svc, 12) for svc in services])
            try:
                data, (ip, _port) = s.recvfrom(9000)
            except (socket.timeout, OSError):
                continue
            try:
                recs = _dns_records(data)
            except Exception:
                continue
            for name, t, val in recs:
                key = name.lower()
                if t == 12 and key in [x.lower() for x in services]:
                    ptr.setdefault(key, [])
                    if val not in ptr[key]:
                        ptr[key].append(val)
                elif t == 33:
                    srv[key] = val
                    src_ip[key] = ip
                elif t == 16:
                    txt[key] = val
                elif t == 1:
                    addr[key] = val
    finally:
        s.close()
    found = []
    for svc, insts in ptr.items():
        for inst in insts:
            k = inst.lower()
            if k not in srv:
                continue
            host, port = srv[k]
            ip = addr.get(host.lower()) or src_ip.get(k)
            if not ip:
                continue
            found.append({"service": svc, "instance": inst[:-len(svc) - 1] if inst.lower().endswith(svc) else inst,
                          "host": host, "ip": ip, "port": port, "txt": txt.get(k, {})})
    return found


def mdns_devices(timeout=2.5):
    """Chromecast- und AirPlay-Geräte als CastDevice."""
    devs = []
    for r in mdns_browse(timeout=timeout):
        t = r["txt"]
        if r["service"].startswith("_googlecast"):
            d = CastDevice(t.get("fn") or r["instance"], r["ip"], "", "", "", model=t.get("md", ""),
                           udn="cc:" + (t.get("id") or r["instance"]))
            d.kind, d.port = "chromecast", r["port"]
            devs.append(d)
        elif r["service"].startswith("_raop"):
            name = r["instance"].split("@", 1)[-1]
            et = [x.strip() for x in t.get("et", "0").split(",")]
            cn = [x.strip() for x in t.get("cn", "0,1").split(",")]
            d = CastDevice(name, r["ip"], "", "", "", model=t.get("am") or t.get("md", ""),
                           udn="ap:" + r["instance"].split("@", 1)[0])
            d.kind, d.port, d.txt = "airplay", r["port"], t
            # unterstützt: unverschlüsselt (et=0), Audio als ALAC (cn=1) oder PCM (cn=0), ohne Passwort
            d.supported = "0" in et and ("1" in cn or "0" in cn) and t.get("pw", "false").lower() != "true"
            devs.append(d)
    return devs


# ── Chromecast (Google Cast, Protokoll CASTV2) ─────────────────────────────────────────────────────────
_CC_CONN = "urn:x-cast:com.google.cast.tp.connection"
_CC_HEART = "urn:x-cast:com.google.cast.tp.heartbeat"
_CC_RECV = "urn:x-cast:com.google.cast.receiver"
_CC_MEDIA = "urn:x-cast:com.google.cast.media"
_CC_APP = "CC1AD845"                     # „Default Media Receiver“ von Google


def _pb_varint(n):
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out += bytes([b | 0x80])
        else:
            return out + bytes([b])


def _cc_encode(src, dst, ns, payload):
    def s(field, text):
        b = text.encode("utf-8")
        return bytes([(field << 3) | 2]) + _pb_varint(len(b)) + b
    msg = b"\x08\x00" + s(2, src) + s(3, dst) + s(4, ns) + b"\x28\x00" + s(6, payload)
    return len(msg).to_bytes(4, "big") + msg


def _cc_decode(buf):
    out, i = {}, 0
    while i < len(buf):
        key, shift = 0, 0
        while True:
            b = buf[i]; i += 1
            key |= (b & 0x7F) << shift; shift += 7
            if not b & 0x80:
                break
        field, wt = key >> 3, key & 7
        if wt == 0:
            v, shift = 0, 0
            while True:
                b = buf[i]; i += 1
                v |= (b & 0x7F) << shift; shift += 7
                if not b & 0x80:
                    break
            out[field] = v
        elif wt == 2:
            n, shift = 0, 0
            while True:
                b = buf[i]; i += 1
                n |= (b & 0x7F) << shift; shift += 7
                if not b & 0x80:
                    break
            out[field] = buf[i:i + n]; i += n
        else:
            raise ValueError("unbekannter Protobuf-Typ")
    return {"src": out.get(2, b"").decode(), "dst": out.get(3, b"").decode(), "ns": out.get(4, b"").decode(),
            "payload": out.get(6, b"").decode("utf-8", "replace")}


class _CastV2:
    """TLS-Verbindung zum Chromecast mit Herzschlag und Anfrage/Antwort-Zuordnung."""

    def __init__(self, host, port, on_message):
        import socket
        import ssl
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE              # Chromecasts nutzen selbstsignierte Zertifikate
        raw = socket.create_connection((host, port), timeout=6)
        self.sock = ctx.wrap_socket(raw)
        # Lesen und Schreiben nie gleichzeitig: eine TLS-Verbindung verträgt keinen parallelen Zugriff
        self.sock.settimeout(0.1)
        self._buf = b""
        self.on_message = on_message
        self._lock = threading.Lock()
        self._req, self._waiting, self.alive = 0, {}, True
        self.last_rx = time.monotonic()
        threading.Thread(target=self._reader, name="NeoNote-Cast-RX", daemon=True).start()
        threading.Thread(target=self._heartbeat, name="NeoNote-Cast-HB", daemon=True).start()
        self.send("receiver-0", _CC_CONN, {"type": "CONNECT"})

    def send(self, dst, ns, obj, src="sender-0"):
        data = _cc_encode(src, dst, ns, json.dumps(obj))
        with self._lock:
            self.sock.settimeout(6)
            try:
                self.sock.sendall(data)
            finally:
                self.sock.settimeout(0.1)

    def request(self, dst, ns, obj, timeout=8.0):
        with self._lock:
            self._req += 1
            rid = self._req
        ev = threading.Event()
        self._waiting[rid] = [ev, None]
        obj = dict(obj, requestId=rid)
        self.send(dst, ns, obj)
        if not ev.wait(timeout):
            self._waiting.pop(rid, None)
            raise TimeoutError(f"{obj.get('type')}: keine Antwort")
        return self._waiting.pop(rid)[1]

    def _recv_exact(self, n):
        import socket
        while len(self._buf) < n:
            if not self.alive:
                raise ConnectionError("Verbindung geschlossen")
            with self._lock:
                try:
                    chunk = self.sock.recv(65536)
                except (socket.timeout, TimeoutError):
                    chunk = None
            if chunk is None:
                time.sleep(0.01)                    # Senden kurz Vorrang geben
                continue
            if not chunk:
                raise ConnectionError("Verbindung geschlossen")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def _reader(self):
        try:
            while self.alive:
                n = int.from_bytes(self._recv_exact(4), "big")
                if n > 1_000_000:
                    raise ValueError("Nachricht zu groß")
                m = _cc_decode(self._recv_exact(n))
                self.last_rx = time.monotonic()
                try:
                    p = json.loads(m["payload"]) if m["payload"] else {}
                except ValueError:
                    continue
                if m["ns"] == _CC_HEART and p.get("type") == "PING":
                    self.send(m["src"], _CC_HEART, {"type": "PONG"})
                    continue
                rid = p.get("requestId")
                if rid in self._waiting:
                    self._waiting[rid][1] = p
                    self._waiting[rid][0].set()
                self.on_message(m["ns"], m["src"], p)
        except Exception as e:
            if self.alive:
                self.alive = False
                self.on_message("closed", "", {"error": str(e)})

    def _heartbeat(self):
        while self.alive:
            time.sleep(5)
            try:
                self.send("receiver-0", _CC_HEART, {"type": "PING"})
            except Exception:
                break

    def close(self):
        self.alive = False
        try:
            self.sock.close()
        except Exception:
            pass


class ChromecastBackend(_CastBase):
    """Wiedergabe auf einem Chromecast bzw. Google-Cast-Gerät (Fernseher, Lautsprecher)."""
    _msg = Signal(str, str, object)

    def __init__(self, parent, device, server, meta_cb=None):
        super().__init__(parent, device, server, meta_cb)
        self._msg.connect(self._on_msg)
        self.conn, self.transport, self.session, self.msid = None, None, None, None
        self._call("connect", self._connect)

    def _connect(self):
        def relay(ns, src, p):
            if self._closed:
                return
            try:                                      # Empfangszeit mitgeben: alte Meldungen erkennen
                self._msg.emit(ns, src, dict(p, _t=time.monotonic()))
            except RuntimeError:
                pass                                  # Backend schon gelöscht
        self.conn = _CastV2(self.dev.host, getattr(self.dev, "port", 8009) or 8009, relay)
        st = self.conn.request("receiver-0", _CC_RECV, {"type": "GET_STATUS"})
        self._recv_status(st, emit=True)
        return True

    def _recv_status(self, p, emit=False):
        st = p.get("status") or {}
        vol = st.get("volume") or {}
        if emit and "level" in vol:
            lvl = 0 if vol.get("muted") else float(vol.get("level") or 0)
            self.deviceVolume.emit(int(round(lvl * 100)))
        for app in st.get("applications") or []:
            if app.get("appId") == _CC_APP:
                return app
        return None

    def _ensure_app(self):
        if self.transport and self.conn and self.conn.alive:
            return
        app = self._recv_status(self.conn.request("receiver-0", _CC_RECV, {"type": "GET_STATUS"}))
        if app is None:
            r = self.conn.request("receiver-0", _CC_RECV, {"type": "LAUNCH", "appId": _CC_APP}, timeout=20)
            app = self._recv_status(r)
            t0 = time.monotonic()
            while app is None and time.monotonic() - t0 < 15:        # manche melden die App erst später
                time.sleep(0.5)
                app = self._recv_status(self.conn.request("receiver-0", _CC_RECV, {"type": "GET_STATUS"}))
            if app is None:
                raise RuntimeError(tr_("Cast-Empfänger startet nicht"))
        self.transport, self.session = app.get("transportId"), app.get("sessionId")
        self._session_t = time.monotonic()
        self.conn.send(self.transport, _CC_CONN, {"type": "CONNECT"})

    def _media_cmd(self, kind, **extra):
        if not self.msid:
            return None
        return self.conn.request(self.transport, _CC_MEDIA, dict(type=kind, mediaSessionId=self.msid, **extra))

    def _load(self, uri, mime, meta, art, autoplay, start_s):
        self._ensure_app()
        md = {"metadataType": 3, "title": meta.get("title") or ""}
        if meta.get("artist"):
            md["artist"] = meta["artist"]
        if meta.get("album"):
            md["albumName"] = meta["album"]
        if art:
            md["images"] = [{"url": art}]
        media = {"contentId": uri, "contentType": mime, "metadata": md,
                 "streamType": "LIVE" if uri == self._src and "://" in self._src else "BUFFERED"}
        r = self.conn.request(self.transport, _CC_MEDIA, {"type": "LOAD", "media": media, "autoplay": autoplay,
                                                          "currentTime": start_s}, timeout=20)
        if r.get("type") in ("LOAD_FAILED", "LOAD_CANCELLED", "INVALID_REQUEST"):
            raise RuntimeError(r.get("type"))
        return r

    def setSource(self, url):
        src = url.toLocalFile() if url.isLocalFile() else url.toString()
        self._gen += 1
        self._src, self._pos, self._dur = src, 0, 0
        self._started = self._paused = self._seen_playing = self._ended = False
        self._seek_pending, self.msid, self._loaded = None, None, None
        self._update_state()
        self.positionChanged.emit(0)
        if not src:
            self._set_status(QMediaPlayer.NoMedia)
            return
        try:
            uri, mime, video, meta, art = self._media(src)
        except Exception as e:
            self._set_status(QMediaPlayer.InvalidMedia)
            self.errorOccurred.emit(QMediaPlayer.ResourceError, str(e))
            return
        if meta.get("duration"):
            self._dur = int(meta["duration"])
            self.durationChanged.emit(self._dur)
        self._loaded = (uri, mime, meta, art)
        self._set_status(QMediaPlayer.LoadedMedia)

    def play(self):
        if not self._src:
            return
        if self._ended:
            self.setSource(self.source())
        self._started, self._paused = True, False
        self._pos_t = time.monotonic()
        self._update_state()
        if self.msid is None and self._loaded:
            start = (self._seek_pending or 0) / 1000.0
            self._seek_pending = None
            self._call("load", self._load, *self._loaded, True, start)
        else:
            self._call("play", self._media_cmd, "PLAY")

    def pause(self):
        if not self._started:
            return
        self._interp()
        self._paused = True
        self._update_state()
        self._call("pause", self._media_cmd, "PAUSE")

    def stop(self):
        self._gen += 1
        self._started = self._paused = False
        self._pos = 0
        self._update_state()
        self.positionChanged.emit(0)
        self._call("stop", self._media_cmd, "STOP")

    def setPosition(self, ms):
        ms = max(0, int(ms))
        self._pos, self._pos_t = ms, time.monotonic()
        self.positionChanged.emit(ms)
        if self.msid is None:                         # noch nicht geladen: beim Laden gleich dort beginnen
            self._seek_pending = ms
            return
        self._call("seek", lambda: self._media_cmd("SEEK", currentTime=ms / 1000.0))

    def _apply_volume(self, vol, muted):
        if self.conn is not None:
            self._call("volume", self.conn.request, "receiver-0", _CC_RECV,
                       {"type": "SET_VOLUME", "volume": {"level": vol / 100.0}})

    def _poll_tick(self):
        if self._polling or not self.msid or self.conn is None:
            return
        self._polling = True
        self._call("poll", self.conn.request, self.transport, _CC_MEDIA, {"type": "GET_STATUS"})

    def _on_msg(self, ns, src, p):
        """Nachrichten vom Gerät (auch unaufgefordert, z. B. bei Bedienung am Fernseher)."""
        if self._closed:
            return
        if ns == "closed":
            if self._started:
                self.lost.emit(p.get("error", ""))
            return
        if ns == _CC_MEDIA and p.get("type") == "MEDIA_STATUS":
            self._media_status(p)
        elif (ns == _CC_RECV and p.get("type") == "RECEIVER_STATUS" and self.session
              and p.get("_t", 0) > getattr(self, "_session_t", 0) + 0.5 and self._seen_playing):
            apps = (p.get("status") or {}).get("applications") or []
            if not any(a.get("sessionId") == self.session for a in apps) and self._started:
                self.session = self.transport = None          # andere App hat übernommen
                self.lost.emit(tr_("Ein anderes Gerät hat die Wiedergabe übernommen"))

    def _media_status(self, p):
        sts = p.get("status") or []
        if not sts:
            return
        st = sts[0]
        if self.msid is None and st.get("mediaSessionId"):
            self.msid = st["mediaSessionId"]
        elif st.get("mediaSessionId") and st["mediaSessionId"] != self.msid:
            return                                    # Status zu einem anderen Titel
        dur = int(float((st.get("media") or {}).get("duration") or 0) * 1000)
        if dur > 0 and abs(dur - self._dur) > 1000:
            self._dur = dur
            self.durationChanged.emit(dur)
        state = st.get("playerState", "")
        if "currentTime" in st and state in ("PLAYING", "PAUSED", "BUFFERING"):
            self._pos, self._pos_t = int(float(st["currentTime"]) * 1000), time.monotonic()
            self.positionChanged.emit(self._pos)
        if state == "PLAYING":
            if not self._seen_playing:
                self._seen_playing = True
                self._set_status(QMediaPlayer.BufferedMedia)
            if self._paused and self._started:
                self._paused = False; self._update_state()
        elif state == "PAUSED" and self._started and not self._paused and self._seen_playing:
            self._paused = True; self._update_state()
        elif state == "IDLE" and self._started and self._seen_playing:
            reason = st.get("idleReason", "")
            if reason == "ERROR":
                self._failed("play", "ERROR")
            elif reason in ("FINISHED", ""):
                self._finished()
            else:                                      # am Gerät beendet oder unterbrochen
                self._started = False; self._update_state()

    def _on_res(self, tag, payload):
        gen, r = payload
        if tag in ("poll", "error:poll"):
            self._polling = False
        if tag.startswith("error:"):
            what = tag[6:]
            if what == "connect":
                self.lost.emit(str(r)); return
            if what == "poll":
                self._fails += 1
                if self._fails == 6 and self._started:
                    self.lost.emit(str(r))
                return
            if what in ("volume", "stop") or gen != self._gen:
                return
            self._failed(what, r)
            return
        if tag == "poll":
            self._fails = 0
            if isinstance(r, dict) and r.get("type") == "MEDIA_STATUS":
                self._media_status(r)
        elif tag == "load" and gen == self._gen and isinstance(r, dict):
            self._media_status(r)

    def shutdown(self, stop_device=True):
        conn, sess = self.conn, self.session
        self._closed = True
        if conn is not None:
            def bye():
                try:
                    if stop_device and sess:
                        conn.send("receiver-0", _CC_RECV, {"type": "STOP", "sessionId": sess, "requestId": 0})
                finally:
                    conn.close()
            self._call("bye", bye)
        super().shutdown(stop_device)


# ── AirPlay (Audio, Protokoll RAOP) ───────────────────────────────────────────────────────────────────
# NeoNote dekodiert den Titel mit mpv zu rohem Ton (44,1 kHz, 16 Bit, Stereo) und schickt ihn in
# ALAC-Rahmen per RTP an das Gerät – so wie früher iTunes. Unterstützt werden Geräte, die unverschlüsselte
# Übertragung annehmen (et=0); Geräte mit Kopplung/Passwort (reines AirPlay 2) lehnen ab.
_AP_RATE, _AP_FRAMES = 44100, 352
_AP_BYTES = _AP_FRAMES * 4                     # 352 Stereo-Abtastwerte à 2 × 16 Bit
_AP_LATENCY = 88200                            # 2 s Puffer im Gerät (Standard bei RAOP)


def _ntp_now():
    t = time.time() + 2208988800               # NTP zählt ab 1900
    sec = int(t)
    return sec, int((t - sec) * 4294967296)


def _alac_frame(pcm):
    """Unkomprimierter ALAC-Rahmen aus 16-Bit-Stereo-PCM (Little Endian) – 23 Kopfbits, dann Big Endian."""
    import array
    a = array.array("h", pcm)
    if sys.byteorder == "little":
        a.byteswap()
    body = a.tobytes()
    head = (1 << 20) | 1                       # Kanäle-1 = 1 (Stereo) … „nicht komprimiert“ = 1
    total = 23 + len(body) * 8
    pad = (-total) % 8
    val = ((head << (len(body) * 8)) | int.from_bytes(body, "big")) << pad
    return val.to_bytes((total + pad) // 8, "big")


class _PcmDecoder:
    """Titel per libmpv in eine temporäre Rohdatei dekodieren (schneller als Echtzeit) und stückweise lesen."""

    def __init__(self, src, start_s=0.0):
        import mpv
        import tempfile
        fd, self.path = tempfile.mkstemp(prefix="neonote-airplay-", suffix=".pcm")
        os.close(fd)
        self.done = False
        self.m = None
        opts = dict(ao="pcm", ao_pcm_file=self.path, ao_pcm_waveheader=False, audio_format="s16",
                    audio_samplerate=_AP_RATE, audio_channels="stereo", vid="no", video=False, terminal=False,
                    input_default_bindings=False, ytdl=False, load_scripts="no", osc=False, config=False)
        err = None
        for extra in _MPV_NO_SCRIPTS:               # ohne mpvs eingebaute Skripte – die braucht das Dekodieren nicht
            try:
                with _MPV_LIFE:
                    self.m = mpv.MPV(**opts, **extra)
                break
            except Exception as e:
                err = e
        if self.m is None:
            try:
                os.unlink(self.path)
            except OSError:
                pass
            raise err or RuntimeError("mpv")
        if start_s > 0:
            self.m["start"] = f"{start_s:.3f}"

        @self.m.event_callback("end-file")
        def _end(ev):
            self.done = True
        self.m.play(src)
        self.f = open(self.path, "rb")

    def read(self, n, stop):
        """n Bytes lesen; wartet, solange mpv noch schreibt. Am Ende: Rest (evtl. kürzer) oder b""."""
        buf = b""
        while len(buf) < n and not stop.is_set():
            chunk = self.f.read(n - len(buf))
            if chunk:
                buf += chunk
                continue
            if self.done:
                chunk = self.f.read(n - len(buf))
                if not chunk:
                    break
                buf += chunk
                continue
            time.sleep(0.01)
        return buf

    def close(self):
        try:
            with _MPV_LIFE:
                self.m.terminate()
        except Exception:
            pass
        try:
            self.f.close()
        except Exception:
            pass
        try:
            os.unlink(self.path)
        except OSError:
            pass


class _Rtsp:
    def __init__(self, host, port, local_ip):
        import socket
        import secrets
        self.sock = socket.create_connection((host, port), timeout=8)
        self.cseq, self.session = 0, None
        self.local_ip = local_ip
        self.sid = str(secrets.randbelow(2 ** 31))
        self.uri = f"rtsp://{local_ip}/{self.sid}"
        self.instance = secrets.token_hex(8).upper()
        self.active_remote = str(secrets.randbelow(2 ** 31))
        self._rx = b""
        self.lock = threading.Lock()

    def request(self, method, uri=None, headers=None, body=b""):
        with self.lock:
            return self._request(method, uri, headers, body)

    def _request(self, method, uri=None, headers=None, body=b""):
        self.cseq += 1
        h = {"CSeq": str(self.cseq), "User-Agent": f"NeoNote/{APP_VERSION}", "Client-Instance": self.instance,
             "DACP-ID": self.instance, "Active-Remote": self.active_remote}
        if self.session:
            h["Session"] = self.session
        h.update(headers or {})
        if body:
            h["Content-Length"] = str(len(body))
        msg = f"{method} {uri or self.uri} RTSP/1.0\r\n" + "".join(f"{k}: {v}\r\n" for k, v in h.items()) + "\r\n"
        self.sock.sendall(msg.encode() + body)
        while b"\r\n\r\n" not in self._rx:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError(f"{method}: Verbindung geschlossen")
            self._rx += chunk
        head, self._rx = self._rx.split(b"\r\n\r\n", 1)
        lines = head.decode("latin-1").split("\r\n")
        parts = lines[0].split(" ", 2)
        code = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        rh = {}
        for line in lines[1:]:
            k, _, v = line.partition(":")
            rh[k.strip().lower()] = v.strip()
        n = int(rh.get("content-length", "0") or 0)
        while len(self._rx) < n:
            chunk = self.sock.recv(4096)
            if not chunk:
                break
            self._rx += chunk
        rbody, self._rx = self._rx[:n], self._rx[n:]
        if code >= 400 or code == 0:
            raise RuntimeError(f"{method}: {code} {parts[2] if len(parts) > 2 else ''}".strip())
        return code, rh, rbody

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


class _RaopSession:
    """Eine Übertragung: RTSP-Aufbau, RTP-Ton, Zeitabgleich, Nachsenden verlorener Pakete."""

    def __init__(self, host, port, local_ip):
        import socket
        import secrets
        self.host = host
        self.rtsp = _Rtsp(host, port, local_ip)
        self.audio = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.control = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.timing = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.audio.bind(("", 0))
        _bind_udp(self.control, CAST_AP_CONTROL_PORT)
        _bind_udp(self.timing, CAST_AP_TIMING_PORT)
        self.seq = secrets.randbelow(65536)
        self.rtptime = secrets.randbelow(2 ** 32)
        self.ssrc = secrets.randbelow(2 ** 32)
        self.latency = _AP_LATENCY
        self.sent = {}                          # seq → Paket (zum Nachsenden)
        self.closed = threading.Event()
        self._threads = [threading.Thread(target=self._timing_loop, name="NeoNote-AirPlay-Timing", daemon=True),
                         threading.Thread(target=self._control_loop, name="NeoNote-AirPlay-Control", daemon=True)]
        for t in self._threads:
            t.start()
        r = self.rtsp
        r.request("OPTIONS", "*")
        sdp = (f"v=0\r\no=iTunes {r.sid} 0 IN IP4 {local_ip}\r\ns=iTunes\r\nc=IN IP4 {host}\r\nt=0 0\r\n"
               "m=audio 0 RTP/AVP 96\r\na=rtpmap:96 AppleLossless\r\n"
               f"a=fmtp:96 {_AP_FRAMES} 0 16 40 10 14 2 255 0 0 {_AP_RATE}\r\n").encode()
        r.request("ANNOUNCE", headers={"Content-Type": "application/sdp"}, body=sdp)
        cport, tport = self.control.getsockname()[1], self.timing.getsockname()[1]
        _c, h, _b = r.request("SETUP", headers={
            "Transport": f"RTP/AVP/UDP;unicast;interleaved=0-1;mode=record;control_port={cport};timing_port={tport}"})
        tr = dict(p.split("=", 1) for p in h.get("transport", "").split(";") if "=" in p)
        self.server_port = int(tr.get("server_port", 0) or 0)
        self.remote_control = int(tr.get("control_port", 0) or 0)
        if not self.server_port:
            raise RuntimeError("SETUP: kein Audio-Port")
        r.session = (h.get("session") or "1").split(";")[0]
        _c, h, _b = r.request("RECORD", headers={"Range": "npt=0-",
                                                 "RTP-Info": f"seq={self.seq};rtptime={self.rtptime}"})
        try:
            dev_lat = int(h.get("audio-latency") or 0)
        except ValueError:
            dev_lat = 0
        # „Audio-Latency“ ist die Eigenverzögerung des Geräts, nicht der Puffer – den legt der Sender fest.
        # Mit nur 0,1 s (Yamaha) laufen Lücken sofort leer und der Receiver hängt sich auf.
        self.latency = max(_AP_LATENCY, dev_lat)
        self.dev_latency = dev_lat
        self.first = True
        self.broken = None                      # Fehler, falls das Gerät die Verbindung geschlossen hat
        ka = threading.Thread(target=self._keepalive_loop, name="NeoNote-AirPlay-Keepalive", daemon=True)
        self._threads.append(ka)
        ka.start()
        crash_note(f"Streamen (AirPlay {host}): verbunden, Ports {self.control.getsockname()[1]}/"
                   f"{self.timing.getsockname()[1]}, Puffer {self.latency / _AP_RATE:.1f} s"
                   f"{f' (Gerät meldet {self.dev_latency / _AP_RATE:.2f} s)' if self.dev_latency else ''}")

    progress_cb = None                          # liefert (Anfang, jetzt, Ende) in RTP-Zeit, solange ein Titel läuft

    def _keepalive_loop(self):
        """Lebenszeichen: Ohne regelmäßige RTSP-Nachricht legen manche Receiver (z. B. Yamaha) nach ein paar
        Minuten auf. Wie iTunes melden wir dabei den Fortschritt des Titels; sonst (Pause) ein einfaches OPTIONS."""
        n, logged = 0, False
        while not self.closed.wait(5):
            n += 1
            prog = None
            if self.progress_cb is not None:
                try:
                    prog = self.progress_cb()
                except Exception:
                    prog = None
            try:
                if prog:
                    try:
                        self.rtsp.request("SET_PARAMETER", headers={"Content-Type": "text/parameters"},
                                          body=("progress: %d/%d/%d\r\n" % prog).encode())
                        if not logged:
                            logged = True
                            crash_note(f"Streamen (AirPlay {self.host}): Fortschritt wird gemeldet")
                    except RuntimeError as e:            # Gerät kennt das nicht → wieder nur OPTIONS
                        crash_note(f"Streamen (AirPlay {self.host}): Fortschritt abgelehnt ({e})")
                        self.progress_cb = None
                elif n % 3 == 0:
                    self.rtsp.request("OPTIONS", "*")
            except Exception as e:
                if not self.closed.is_set():
                    self.broken = e
                    crash_note(f"Streamen (AirPlay {self.host}): Verbindung weg: {type(e).__name__}: {e}")
                return

    def _timing_loop(self):
        import struct
        self.timing.settimeout(0.5)
        while not self.closed.is_set():
            try:
                data, addr = self.timing.recvfrom(128)
            except OSError:
                continue
            if len(data) >= 32 and data[1] & 0x7F == 0x52:         # Zeitanfrage → Antwort mit unserer Uhr
                rs, rf = _ntp_now()
                ts, tf = _ntp_now()
                reply = b"\x80\xd3\x00\x07" + b"\x00" * 4 + data[24:32] + struct.pack("!IIII", rs, rf, ts, tf)
                try:
                    self.timing.sendto(reply, addr)
                except OSError:
                    pass

    def _control_loop(self):
        import struct
        self.control.settimeout(0.5)
        while not self.closed.is_set():
            try:
                data, addr = self.control.recvfrom(128)
            except OSError:
                continue
            if len(data) >= 8 and data[1] & 0x7F == 0x55:          # Nachsendewunsch für verlorene Pakete
                first, count = struct.unpack("!HH", data[4:8])
                for i in range(min(count, 64)):
                    pkt = self.sent.get((first + i) & 0xFFFF)
                    if pkt:
                        try:
                            self.control.sendto(b"\x80\xd6" + pkt[2:4] + pkt, addr)
                        except OSError:
                            pass

    def send_sync(self):
        import struct
        if not self.remote_control:
            return
        s, f = _ntp_now()
        head = b"\x90\xd4\x00\x07" if self.first_sync else b"\x80\xd4\x00\x07"
        self.first_sync = False
        pkt = head + struct.pack("!IIII", (self.rtptime - self.latency) & 0xFFFFFFFF, s, f, self.rtptime)
        try:
            self.control.sendto(pkt, (self.host, self.remote_control))
        except OSError:
            pass

    def send_frame(self, pcm):
        import struct
        if len(pcm) < _AP_BYTES:
            pcm += b"\x00" * (_AP_BYTES - len(pcm))
        mark = 0xE0 if self.first else 0x60
        self.first = False
        pkt = struct.pack("!BBHII", 0x80, mark, self.seq, self.rtptime, self.ssrc) + _alac_frame(pcm)
        self.audio.sendto(pkt, (self.host, self.server_port))
        self.sent[self.seq] = pkt
        if len(self.sent) > 1000:
            self.sent.pop(next(iter(self.sent)))
        self.seq = (self.seq + 1) & 0xFFFF
        self.rtptime = (self.rtptime + _AP_FRAMES) & 0xFFFFFFFF

    def flush(self):
        """Puffer im Gerät leeren (Pause/Springen) – danach geht es mit neuer Folge weiter."""
        self.rtsp.request("FLUSH", headers={"RTP-Info": f"seq={self.seq};rtptime={self.rtptime}"})
        self.first = True
        self.first_sync = True

    def set_volume(self, vol, muted):
        db = -144.0 if muted or vol <= 0 else -30.0 + 30.0 * (vol / 100.0)
        self.rtsp.request("SET_PARAMETER", headers={"Content-Type": "text/parameters"},
                          body=f"volume: {db:.6f}\r\n".encode())

    def set_progress(self, start_rtp, now_rtp, end_rtp):
        try:
            self.rtsp.request("SET_PARAMETER", headers={"Content-Type": "text/parameters"},
                              body=f"progress: {start_rtp}/{now_rtp}/{end_rtp}\r\n".encode())
        except Exception:
            pass

    def close(self):
        self.closed.set()
        if self.broken is None:                       # tote Verbindung: nicht 8 s auf eine Antwort warten
            try:
                self.rtsp.sock.settimeout(1.5)
                self.rtsp.request("TEARDOWN")
            except Exception:
                pass
        self.rtsp.close()
        for t in getattr(self, "_threads", []):     # erst warten, bis niemand mehr auf den Ports lauscht …
            if t is not threading.current_thread():
                t.join(timeout=2)
        for s in (self.audio, self.control, self.timing):   # … dann sind sie fürs Neuverbinden sofort frei
            try:
                s.close()
            except Exception:
                pass

    first_sync = True
    broken = None
    dev_latency = 0


class AirPlayBackend(_CastBase):
    """Wiedergabe auf einem AirPlay-Gerät (nur Ton; Videos laufen weiter am PC nicht – NeoNote meldet das)."""
    _evt = Signal(str, object)

    def __init__(self, parent, device, server, meta_cb=None):
        super().__init__(parent, device, server, meta_cb)
        self._evt.connect(self._on_evt)
        self.sess = None
        self._stream_stop = threading.Event()
        self._stream_thread = None
        self._frames = 0                        # gesendete Abtastwerte seit Beginn dieses Abschnitts
        self._base_ms = 0                       # Titelposition, an der der Abschnitt begann
        self._t0 = None
        self._vol = None
        self._call("connect", self._connect)

    def _connect(self):
        self.sess = _RaopSession(self.dev.host, getattr(self.dev, "port", 7000) or 7000, self.ip)
        self.sess.progress_cb = self._progress
        return True

    def _progress(self):
        """(Anfang, jetzt, Ende) des Titels in RTP-Zeit fürs Gerät – None, wenn gerade nichts läuft."""
        rtp0 = getattr(self, "_rtp0", None)
        if (rtp0 is None or not self._started or self._paused or not self._seen_playing or not self._dur
                or self._closed):
            return None
        k = _AP_RATE / 1000.0
        start = (rtp0 - int(self._base_ms * k)) & 0xFFFFFFFF
        now = (start + int(self._played_ms() * k)) & 0xFFFFFFFF
        end = (start + int(self._dur * k)) & 0xFFFFFFFF
        return start, now, end

    # ── Übertragung ───────────────────────────────────────────────────────
    def _stop_stream(self):
        self._stream_stop.set()
        t = self._stream_thread
        if t is not None and t is not threading.current_thread():
            t.join(timeout=3)
        self._stream_thread = None

    def _start_stream(self, start_ms):
        """In einem eigenen Thread: dekodieren und in Echtzeit senden (erste 0,5 s schneller als Vorrat)."""
        prev = self._stream_thread
        self._stop_stream()
        self._stream_stop = threading.Event()
        stop, gen, src = self._stream_stop, self._gen, self._src
        self._base_ms, self._frames = start_ms, 0

        def run():
            dec = None
            try:
                if prev is not None and prev.is_alive():   # erst, wenn der alte Decoder ganz beendet ist
                    prev.join(timeout=15)
                if stop.is_set():
                    return
                dec = _PcmDecoder(src, start_ms / 1000.0)
                sess = self.sess
                if sess is None:
                    raise RuntimeError(tr_("Keine Verbindung zum Gerät"))
                if self._vol is not None:
                    sess.set_volume(*self._vol)
                t0 = time.monotonic()
                self._t0 = t0
                self._rtp0 = sess.rtptime                  # RTP-Zeit des ersten Pakets dieses Abschnitts
                next_sync = 0
                self._evt.emit("started", gen)
                while not stop.is_set():
                    pcm = dec.read(_AP_BYTES, stop)
                    if not pcm or stop.is_set():
                        break
                    if sess.broken is not None:
                        raise ConnectionError(str(sess.broken))
                    try:
                        sess.send_frame(pcm)
                    except OSError as e:                  # kurzer Netzfehler: Paket fällt aus, Ton läuft weiter
                        if not getattr(sess, "_send_err", False):
                            sess._send_err = True
                            crash_note(f"Streamen (AirPlay): Senden: {e}")
                    self._frames += _AP_FRAMES
                    now = time.monotonic()
                    if now >= next_sync:
                        sess.send_sync(); next_sync = now + 1.0
                    ahead = self._frames / _AP_RATE - (now - t0) - 0.5        # 0,5 s Vorsprung
                    if ahead > 0:
                        stop.wait(ahead)
                if not stop.is_set():                                    # Datei zu Ende → Rest abspielen lassen
                    left = self._frames / _AP_RATE - (time.monotonic() - t0) + sess.latency / _AP_RATE
                    if not stop.wait(max(0.0, left)):
                        self._evt.emit("finished", gen)
            except Exception as e:
                self._evt.emit("error", (gen, e))
            finally:
                if dec is not None:
                    dec.close()

        self._stream_thread = threading.Thread(target=run, name="NeoNote-AirPlay-Stream", daemon=True)
        self._stream_thread.start()

    def _played_ms(self):
        """Was am Gerät schon zu hören war: gesendet minus Pufferzeit."""
        if self._t0 is None or self.sess is None:
            return self._base_ms
        heard = (time.monotonic() - self._t0) - self.sess.latency / _AP_RATE + 0.5
        heard = min(heard, self._frames / _AP_RATE)
        return int(self._base_ms + max(0.0, heard) * 1000)

    def _on_evt(self, kind, data):
        if self._closed:
            return
        if kind == "started" and data == self._gen:
            self._seen_playing = True
            self._set_status(QMediaPlayer.BufferedMedia)
        elif kind == "finished" and data == self._gen:
            self._finished()
        elif kind == "error":
            gen, err = data
            if gen == self._gen:
                if isinstance(err, OSError) and self._started and not self._paused:   # ConnectionError ⊂ OSError
                    self._reconnect(err)
                else:
                    self._failed("play", err)

    def _reconnect(self, err):
        """Gerät hat aufgelegt: neu verbinden und an derselben Stelle weiterspielen (nicht endlos)."""
        now = time.monotonic()
        n, t = getattr(self, "_rc_n", 0), getattr(self, "_rc_t", 0.0)
        if n and now - t > 120:
            n = 0                                         # lief zwischendurch lange stabil
        if n >= 3 or (n and now - t < 15):
            crash_note(f"Streamen ({self.dev.name}, AirPlay): {err} – gebe auf")
            self._started = False
            self._update_state()
            self.lost.emit(str(err))
            return
        self._rc_n, self._rc_t = n + 1, now
        pos = self._played_ms()
        crash_note(f"Streamen ({self.dev.name}, AirPlay): {err} bei {fmt_time(pos / 1000)} → neu verbinden "
                   f"({n + 1}. Versuch)")
        self._gen += 1
        self._seen_playing = False
        self._pos = pos
        self._call("play", self._reconnect_and_start, pos)

    def _reconnect_and_start(self, pos):
        self._stop_stream()
        old, self.sess = self.sess, None
        if old is not None:
            try:
                old.close()
            except Exception:
                pass
        gen, last = self._gen, None
        for i, wait in enumerate((0, 3, 6, 10, 15)):    # Receiver startet evtl. gerade neu (bis ~35 s)
            if wait:
                crash_note(f"Streamen ({self.dev.name}, AirPlay): keine Antwort ({last}) – "
                           f"neuer Versuch in {wait} s")
                time.sleep(wait)
            if gen != self._gen or self._closed:
                return None
            try:
                self._connect()
                break
            except OSError as e:
                last = f"{type(e).__name__}: {e}"
                self.sess = None
        else:
            raise ConnectionError(tr_("{0} antwortet nicht mehr – bitte das Gerät prüfen").format(self.dev.name))
        if i:
            crash_note(f"Streamen ({self.dev.name}, AirPlay): wieder verbunden nach {i + 1}. Versuch")
        self._needs_flush = False
        self._start_stream(pos)
        return True

    # ── QMediaPlayer-Schnittstelle ────────────────────────────────────────
    def setSource(self, url):
        src = url.toLocalFile() if url.isLocalFile() else url.toString()
        self._needs_flush = self._started and not self._ended   # Titel per Hand gewechselt: alten Ton verwerfen
        self._stop_stream()
        self._gen += 1
        self._src, self._pos, self._dur = src, 0, 0
        self._started = self._paused = self._seen_playing = self._ended = False
        self._t0, self._base_ms, self._frames = None, 0, 0
        self._update_state()
        self.positionChanged.emit(0)
        if not src:
            self._set_status(QMediaPlayer.NoMedia)
            return
        if src.startswith(("http://", "https://")) or Path(src).suffix.lower() in VIDEO_EXT:
            self._set_status(QMediaPlayer.InvalidMedia)
            self.errorOccurred.emit(QMediaPlayer.ResourceError,
                                    tr_("Über AirPlay kann NeoNote nur Musikdateien abspielen"))
            return
        meta = {}
        try:
            meta = self.meta_cb(src) or {} if self.meta_cb else {}
        except Exception:
            pass
        if meta.get("duration"):
            self._dur = int(meta["duration"])
            self.durationChanged.emit(self._dur)
        self._set_status(QMediaPlayer.LoadedMedia)

    def play(self):
        if not self._src or self._status == QMediaPlayer.InvalidMedia:
            return
        if self._ended:
            self.setSource(self.source())
        start = self._seek_pending if self._seek_pending is not None else (self._pos if self._paused else self._base_ms)
        self._seek_pending = None
        self._started, self._paused = True, False
        self._pos_t = time.monotonic()
        self._update_state()
        self._call("play", self._flush_and_start, start)

    def _flush_and_start(self, start_ms):
        if self.sess is None:                             # letzter Verbindungsversuch scheiterte → neu
            crash_note(f"Streamen ({self.dev.name}, AirPlay): keine Verbindung → neu verbinden")
            return self._reconnect_and_start(start_ms)
        if self.sess.broken is not None:                  # Gerät hat inzwischen aufgelegt (z. B. lange Pause)
            crash_note(f"Streamen ({self.dev.name}, AirPlay): Verbindung war weg → neu verbinden")
            return self._reconnect_and_start(start_ms)
        try:
            if getattr(self, "_needs_flush", False):
                self._needs_flush = False
                self.sess.flush()
        except OSError as e:
            crash_note(f"Streamen ({self.dev.name}, AirPlay): {e} → neu verbinden")
            return self._reconnect_and_start(start_ms)
        self._start_stream(start_ms)
        return True

    def pause(self):
        if not self._started:
            return
        self._pos = self._played_ms()
        self._paused = True
        self._update_state()
        self.positionChanged.emit(self._pos)
        self._call("pause", self._pause_stream)

    def _pause_stream(self):
        self._stop_stream()
        if self.sess is not None:
            self.sess.flush()
        return True

    def stop(self):
        self._gen += 1
        self._started = self._paused = False
        self._pos, self._base_ms = 0, 0
        self._update_state()
        self.positionChanged.emit(0)
        self._call("stop", self._pause_stream)

    def setPosition(self, ms):
        ms = max(0, int(ms))
        self._pos, self._pos_t = ms, time.monotonic()
        self.positionChanged.emit(ms)
        if not self._started or self._paused:
            self._seek_pending = ms
            return
        self._gen += 1                                   # Meldungen des alten Abschnitts verwerfen
        self._seen_playing = False
        self._call("seek", lambda: (self._pause_stream(), self._start_stream(ms)))

    def _interp(self):
        if self._started and not self._paused and self._seen_playing:
            p = self._played_ms()
            if self._dur:
                p = min(p, self._dur)
            self._pos = p
            self.positionChanged.emit(p)

    def _apply_volume(self, vol, muted):
        self._vol = (vol, muted)
        if self.sess is not None:
            self._call("volume", self.sess.set_volume, vol, muted)

    def _on_res(self, tag, payload):
        gen, r = payload
        if tag.startswith("error:"):
            what = tag[6:]
            if what == "connect":
                msg = str(r)
                if any(c in msg for c in ("401", "403", "453", "470")):
                    msg = tr_("{0} verlangt eine Kopplung oder ein Passwort (AirPlay 2) – das unterstützt "
                              "NeoNote noch nicht").format(self.dev.name)
                self.lost.emit(msg)
                return
            if what in ("volume", "stop", "pause"):
                return
            self._failed(what, r)

    def shutdown(self, stop_device=True):
        self._stream_stop.set()
        sess = self.sess

        def bye():
            self._stop_stream()
            if sess is not None:
                sess.close()
        self._call("bye", bye)
        super().shutdown(stop_device)


def cast_backend_for(device):
    return {"chromecast": ChromecastBackend, "airplay": AirPlayBackend}.get(device.kind, CastBackend)


class CastDiscovery(QThread):
    found = Signal(list)

    def run(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as ex:
            jobs = {"DLNA": ex.submit(dlna_discover), "mDNS": ex.submit(mdns_devices)}
            devs = []
            for what, job in jobs.items():
                try:
                    devs += job.result()
                except Exception as e:
                    crash_note(f"Casting: Suche ({what}) fehlgeschlagen: {type(e).__name__}: {e}")
        devs.sort(key=lambda d: (d.name.lower(), d.kind))
        self.found.emit(devs)


class EngineAudio:
    """Lautstärke für beide Wiedergabewege."""

    def __init__(self, engine):
        self.e, self.gain, self.muted = engine, 1.0, False

    def apply(self, be):
        if be is not None:
            be.set_volume(1.0 if self.e.bitperfect and not self.e.bp_volume else self.gain, self.muted)

    def apply_all(self):
        for be in self.e.mpv_backends():
            self.apply(be)
        if getattr(self.e, "cast", None) is not None:
            self.e.cast.set_volume(self.gain, self.muted)

    def setVolume(self, g):
        self.gain = g
        self.e.qt_audio.setVolume(g)
        self.apply_all()

    def setMuted(self, m):
        self.muted = m
        self.e.qt_audio.setMuted(m)
        self.apply_all()

    def isMuted(self):
        return self.muted


class Engine(QObject):
    """Weiche: Musik und Radio über mpv; Videos über eine zweite mpv-Instanz, die auf der Grafikkarte zeichnet
    (MpvVideoRenderer) – oder über Qt Multimedia, wenn mpv fehlt oder abgeschaltet ist."""
    video_needed = Signal()           # gleich kommt ein Video über mpv: Videofläche zeigen, damit OpenGL startet
    positionChanged = Signal(int)
    durationChanged = Signal(int)
    playbackStateChanged = Signal(object)
    mediaStatusChanged = Signal(object)
    errorOccurred = Signal(object, str)
    hasVideoChanged = Signal(bool)
    metaDataChanged = Signal()
    tracksChanged = Signal()
    advanced = Signal()
    SIGNALS = ("positionChanged", "durationChanged", "playbackStateChanged", "mediaStatusChanged",
               "errorOccurred", "hasVideoChanged", "metaDataChanged", "tracksChanged")

    def __init__(self, parent, use_mpv=True):
        super().__init__(parent)
        self.qt = QMediaPlayer(self)
        self.qt_audio = QAudioOutput(self)
        self.qt.setAudioOutput(self.qt_audio)
        self.mp, self.mpv_error = None, ""
        self.mv = None                  # mpv für Videos (wird beim ersten Video angelegt)
        self.video_widget = None        # MpvVideoRenderer, setzt MainWindow
        self.video_mpv = False          # Videos über mpv abspielen?
        self.video_hwdec = "auto-safe"
        self.video_quality = "standard"
        self._mv_failed = False
        self.mp2 = None                 # zweites mpv für Musik: Überblenden
        self.cast = None                # CastBackend, solange auf ein Gerät im Heimnetz gestreamt wird
        self.vis_mp = None              # stummes mpv, das beim Streamen nur für Waveform/Visualisierung mitläuft
        self._vis_bands = False
        self._vis_sync = QTimer(self, interval=500)
        self._vis_sync.timeout.connect(self._vis_sync_tick)
        self.crossfade_ms = 0
        self.speed = 1.0
        self.device, self.bitperfect = "auto", False
        self.bp_volume = False          # im exklusiven Modus trotzdem in NeoNote regeln
        self._filter = (False, [0] * 10, 0)
        self._rg = "no"
        self._xf_next = None            # nächster Titel zum Überblenden (statt lückenlos)
        self._xf_ready = False          # mp2 hat ihn geladen und wartet
        self._xf_old = None             # Instanz, die gerade ausgeblendet wird
        self._xf_t0 = 0.0
        self._xf_len = 0
        self._xf_timer = QTimer(self, interval=30)
        self._xf_timer.timeout.connect(self._xf_tick)
        if use_mpv:
            try:
                self.mp = MpvBackend(self)
            except Exception as e:
                self.mp, self.mpv_error = None, str(e)
                crash_note(f"mpv startet nicht → Qt Multimedia: {type(e).__name__}: {e}")
        self.b = self.qt
        for be in (self.qt, self.mp):
            if be is not None:
                self._connect(be)
        if self.mp:
            self.mp.advanced.connect(self.advanced)
            self.mp.positionChanged.connect(lambda ms, be=self.mp: self._xf_check(be, ms))
        self.audio = EngineAudio(self)

    def _connect(self, be):
        for name in self.SIGNALS:
            getattr(be, name).connect(lambda *a, be=be, name=name: be is self.b and getattr(self, name).emit(*a))

    # ── Ausgabe, Tempo, Filter für alle mpv-Instanzen ─────────────────────
    def mpv_backends(self):
        return [be for be in (self.mp, self.mp2, self.mv) if be is not None]

    def _setup_backend(self, be, video=False):
        """Aktuelle Einstellungen auf eine (neue) mpv-Instanz übertragen."""
        be.set_output(self.device, self.bitperfect)
        be.set_speed(1.0 if self.bitperfect else self.speed)
        be.set_filter(*self._filter, bitperfect=self.bitperfect)
        be.set_replaygain("no" if self.bitperfect else self._rg)
        self.audio.apply(be)

    def set_audio_filter(self, enabled, gains, preamp, replaygain):
        self._filter, self._rg = (enabled, list(gains), preamp), replaygain
        for be in self.mpv_backends():
            be.set_filter(*self._filter, bitperfect=self.bitperfect)
            be.set_replaygain("no" if self.bitperfect else replaygain)

    def set_output(self, device, bitperfect, bp_volume=False):
        self.device, self.bitperfect, self.bp_volume = device or "auto", bool(bitperfect), bool(bp_volume)
        for be in self.mpv_backends():
            self._setup_backend(be)
        if self.bitperfect:
            self._xf_cancel()
        # Qt Multimedia (Videos ohne mpv): Gerät nach Namen suchen – nur wenn wirklich eins gewählt ist
        if self.device == "auto" and not getattr(self, "_qt_dev_set", False):
            return
        self._qt_dev_set = self.device != "auto"
        try:
            from PySide6.QtMultimedia import QMediaDevices
            want = None
            for d in QMediaDevices.audioOutputs():
                if device and device != "auto" and d.description() and d.description() in self.device_label(device):
                    want = d
            self.qt_audio.setDevice(want or QMediaDevices.defaultAudioOutput())
        except Exception:
            pass

    def device_label(self, name):
        for n, desc in self.audio_devices():
            if n == name:
                return desc
        return name or ""

    def audio_devices(self):
        """[(mpv-Name, Beschreibung)] – „auto“ ist der Systemstandard."""
        if self.mp is not None:
            return self.mp.audio_devices()
        try:
            from PySide6.QtMultimedia import QMediaDevices
            return [(d.description(), d.description()) for d in QMediaDevices.audioOutputs()]
        except Exception:
            return []

    def set_speed(self, x):
        self.speed = float(x)
        for be in self.mpv_backends():
            be.set_speed(1.0 if self.bitperfect else self.speed)
        try:
            self.qt.setPlaybackRate(self.speed)
        except Exception:
            pass

    def set_vis_bands(self, on):
        self._vis_bands = bool(on)
        for be in (self.mp, self.mp2):
            if be is not None:
                be.set_bands(on and not self.bitperfect)
        if self.vis_mp is not None:
            self.vis_mp.set_bands(on)

    def bands(self):
        if self.cast is not None:
            return self.vis_mp.bands() if self.vis_mp is not None else None
        return self.mp.bands() if self.on_mpv() else None

    def set_crossfade(self, seconds):
        self.crossfade_ms = max(0, int(seconds * 1000))
        if not self.crossfade_ms:
            self._xf_cancel()

    # ── Überblenden: zweite mpv-Instanz übernimmt kurz vor dem Ende ───────
    def _spare(self):
        if self.mp2 is None and self.mp is not None:
            try:
                self.mp2 = MpvBackend(self)
                self._connect(self.mp2)
                self.mp2.advanced.connect(self.advanced)
                self.mp2.positionChanged.connect(lambda ms, be=self.mp2: self._xf_check(be, ms))
                self._setup_backend(self.mp2)
            except Exception:
                self.mp2 = None
        return self.mp2

    def _xf_cancel(self):
        """Vorbereitetes oder laufendes Überblenden abbrechen (Sprung, Pause, Stopp …)."""
        self._xf_next, self._xf_ready = None, False
        if self._xf_old is not None:
            old, self._xf_old = self._xf_old, None
            self._xf_timer.stop()
            old.stop(); old.set_fade(1.0)
            if self.b is not None and hasattr(self.b, "set_fade"):
                self.b.set_fade(1.0)
        elif self.mp2 is not None and self.mp2 is not self.b and self.mp2._src:
            self.mp2.stop()

    def _xf_check(self, be, ms):
        if be is not self.b or not self._xf_next or self._xf_old is not None or self.bitperfect:
            return
        dur = be.duration()
        if dur <= 0:
            return
        L = min(self.crossfade_ms, dur // 3)
        rem = (dur - ms) / max(0.25, self.speed)
        spare = self._spare() if rem <= L + 2500 else None
        if spare is None:
            return
        if not self._xf_ready:
            spare.set_fade(0.0)
            src = self._xf_next
            spare.setSource(QUrl.fromLocalFile(src) if "://" not in src else QUrl(src))
            self._xf_ready = True
            return
        if rem <= L and spare._status == QMediaPlayer.LoadedMedia:
            self._xf_start(L)

    def _xf_start(self, L):
        old, new = self.b, self.mp2
        old.set_next(None)                        # alter Titel soll nicht noch lückenlos weiterspielen
        new.set_fade(0.0)
        new.play()
        self.mp, self.mp2 = new, old
        self.b = new
        self._xf_old, self._xf_len, self._xf_t0 = old, max(1, L), time.monotonic()
        self._xf_next, self._xf_ready = None, False
        self.durationChanged.emit(new.duration())
        self.positionChanged.emit(new.position())
        self.playbackStateChanged.emit(new.playbackState())
        self.advanced.emit()
        self._xf_timer.start()

    def _xf_tick(self):
        old = self._xf_old
        if old is None:
            self._xf_timer.stop(); return
        x = min(1.0, (time.monotonic() - self._xf_t0) * 1000 / self._xf_len)
        self.b.set_fade(math.sin(x * math.pi / 2))      # gleiche Lautheit über den ganzen Übergang
        old.set_fade(math.cos(x * math.pi / 2))
        if x >= 1.0:
            self._xf_timer.stop()
            self._xf_old = None
            old.stop(); old.set_fade(1.0)

    def pause(self):
        if self._xf_old is not None:              # mitten im Überblenden: alten Titel gleich beenden
            self._xf_old.stop(); self._xf_old.set_fade(1.0); self._xf_old = None
            self._xf_timer.stop(); self.b.set_fade(1.0)
        self.b.pause()

    def stop(self):
        self._xf_cancel()
        self.b.stop()

    def _video_backend(self):
        if self.mv is None and not self._mv_failed:
            try:
                self.mv = MpvBackend(self, video=True, hwdec=self.video_hwdec)
                self._connect(self.mv)
                self._setup_backend(self.mv, video=True)
                self.mv.set_surround(getattr(self, "surround", False))
                self.mv.set_video_quality(self.video_quality)
                if self.video_widget is not None:
                    self.video_widget.attach(self.mv)
            except Exception as e:
                self.mv, self._mv_failed, self.mpv_error = None, True, str(e)
                crash_note(f"mpv-Video: Einrichten fehlgeschlagen → Qt Multimedia: {type(e).__name__}: {e}")
        return self.mv

    def video_failed(self):
        """OpenGL ließ sich nicht einrichten → Videos ab jetzt über Qt Multimedia."""
        self._mv_failed = True
        mv, src, started = self.mv, self.mv._src if self.mv else "", self.mv and self.mv._started
        self.mv = None
        if mv is not None:
            if self.b is mv:
                self.b = self.qt
                if src:
                    self.qt.setSource(QUrl.fromLocalFile(src))
                    if started:
                        self.qt.play()
            mv.shutdown()

    def on_mpv_video(self):
        return self.mv is not None and self.b is self.mv

    def audio_output(self):
        """Name der Tonausgabe von mpv („pipewire“, „pulse“, „wasapi“ …) – „null“: keine gefunden. None: unbekannt."""
        b = self.b
        m = getattr(b, "m", None)
        if m is None:
            return None
        try:
            return m.current_ao
        except Exception:
            return None

    def video_dims(self):
        """Anzeigegröße des laufenden Videos in Pixeln (mit nicht-quadratischen Pixeln verrechnet) – oder None."""
        if self.on_mpv_video():
            v = getattr(self.mv, "_vparams", None) or {}
            w, h = v.get("dw") or v.get("w"), v.get("dh") or v.get("h")
            return (int(w), int(h)) if w and h else None
        if self.b is self.qt:
            try:
                r = self.qt.metaData().value(QMediaMetaData.Key.Resolution)
                if r is not None and r.isValid():
                    return (r.width(), r.height())
            except Exception:
                pass
        return None

    def set_video_aspect(self, ratio):
        """Seitenverhältnis erzwingen („16:9“ …) oder mit „-1“ wieder automatisch. Nur mit mpv."""
        if self.on_mpv_video():
            try:
                self.mv.m["video-aspect-override"] = ratio
                return True
            except Exception as e:
                crash_note(f"mpv: Seitenverhältnis {ratio}: {e}")
        return False

    def uses_mpv_for(self, src):
        if not self.mp or self.cast is not None:
            return False
        if src.startswith(("http://", "https://")):
            return True
        return Path(src).suffix.lower() not in VIDEO_EXT

    def _target_for(self, src):
        if self.cast is not None:
            return self.cast
        if self.uses_mpv_for(src):
            return self.mp
        is_video = not src.startswith(("http://", "https://")) and Path(src).suffix.lower() in VIDEO_EXT
        if is_video and self.video_mpv and self.mp is not None and self.video_widget is not None:
            mv = self._video_backend()
            if mv is not None:
                return mv
        return self.qt

    def on_mpv(self):
        return self.mp is not None and self.b is self.mp

    def start_cast(self, device, server, meta_cb):
        """Ab jetzt auf dem Gerät abspielen. Den aktuellen Titel startet MainWindow danach neu."""
        self._xf_cancel()
        old = self.b
        old.stop()
        if old is self.qt:
            self.qt.setSource(QUrl())
        elif old is self.mp:
            self.mp.set_next(None)
        if old is self.qt or (old is not None and old is self.mv):
            self.hasVideoChanged.emit(False)
        if self.cast is not None:
            self.cast.shutdown()
        self.cast = cast_backend_for(device)(self, device, server, meta_cb)
        self._connect(self.cast)
        self.b = self.cast
        self._vis_sync.start()
        return self.cast

    # ── Beim Streamen: Pegel lokal messen (das Gerät liefert keine) ──────────
    def _vis_backend(self):
        if self.vis_mp is None and self.mp is not None:
            try:
                be = MpvBackend(self)
                be.m["ao"] = "null"                  # kein Ton am PC – nur messen
                be.set_filter(False, [0] * 10, 0)
                be.set_volume(0.0, True)
                be.set_bands(self._vis_bands)
                self.vis_mp = be
            except Exception as e:
                crash_note(f"Streamen: Messung für die Waveform nicht möglich: {e}")
                self.vis_mp = None
        return self.vis_mp

    def _vis_sync_tick(self):
        """Das stumme mpv im Gleichschritt mit dem Gerät halten (Titel, Spielen/Pause, Stelle)."""
        c = self.cast
        if c is None:
            self._vis_sync.stop()
            return
        src = getattr(c, "_src", "") or ""
        want = (c.playbackState() == QMediaPlayer.PlayingState and src and "://" not in src
                and getattr(c, "_seen_playing", False))
        v = self.vis_mp
        if not want:
            if v is not None and v.playbackState() == QMediaPlayer.PlayingState:
                v.pause()
            return
        v = self._vis_backend()
        if v is None:
            return
        if getattr(v, "_src", "") != src:
            v.setSource(QUrl.fromLocalFile(src))
            v.play()
            return
        if v.playbackState() != QMediaPlayer.PlayingState:
            v.play()
        if abs(v.position() - c.position()) > 1500:
            v.setPosition(c.position())

    def _vis_stop(self):
        self._vis_sync.stop()
        v, self.vis_mp = self.vis_mp, None
        if v is not None:
            try:
                v.stop(); v.shutdown()
            except Exception:
                pass

    def stop_cast(self):
        self._vis_stop()
        c, self.cast = self.cast, None
        if c is None:
            return
        if self.b is c:
            self.b = self.mp or self.qt
        c.shutdown()
        c.deleteLater()

    def setSource(self, url):
        src = url.toLocalFile() if url.isLocalFile() else url.toString()
        self._xf_cancel()
        target = self._target_for(src)
        if target is not self.b:
            old = self.b
            old.stop()
            if old is self.qt:
                self.qt.setSource(QUrl())
            elif old is self.mp:
                self.mp.set_next(None)
            self.b = target          # erst umschalten, dann melden – sonst fragt NeoNote noch die Spuren des Films ab
            if old is self.qt or (old is not None and old is self.mv):
                self.hasVideoChanged.emit(False)
        if target is self.mv and target is not None:
            self.video_needed.emit()
        target.setSource(url)

    def set_next(self, src, fade=True):
        """Nächsten Titel vormerken: überblenden (falls eingestellt und erlaubt), sonst lückenlos vorladen."""
        if not self.on_mpv():
            return
        if src and fade and self.crossfade_ms and not self.bitperfect:
            if src != self._xf_next:
                if self._xf_ready and self.mp2 is not None:
                    self.mp2.stop()
                self._xf_next, self._xf_ready = src, False
            self.mp.set_next(None)
        else:
            if self._xf_next and self._xf_old is None:
                self._xf_next, self._xf_ready = None, False
            self.mp.set_next(src)

    def level(self):
        """Pegel für die Waveform – nur über mpv messbar, sonst None."""
        if self.cast is not None:
            return self.vis_mp.level() if self.vis_mp is not None else None
        if self.on_mpv_video():
            return self.mv.level()
        return self.mp.level() if self.on_mpv() else None

    def setVideoSink(self, sink):
        self.qt.setVideoSink(sink)

    def setAudioOutput(self, _a):
        pass

    def __getattr__(self, name):
        # play, pause, stop, position, duration, setPosition, playbackState, mediaStatus, metaData,
        # audioTracks, subtitleTracks, activeAudioTrack, setActiveAudioTrack, … → aktiver Wiedergabeweg
        if name in ("qt", "mp", "b", "mv", "mp2"):
            raise AttributeError(name)
        return getattr(self.b, name)

    def shutdown(self):
        self._vis_stop()
        if self.cast is not None:
            self.cast.shutdown()
        if self.mv:
            if self.video_widget is not None:
                self.video_widget.release()
            self.mv.shutdown()
        if self.mp:
            self.mp.shutdown()
        if self.mp2:
            self.mp2.shutdown()


# ════════════════════════════════════════════════════════════════════════════
#  Windows: libmpv einmalig herunterladen (für Gapless und Equalizer)
# ════════════════════════════════════════════════════════════════════════════
MPV_REPO_API = "https://api.github.com/repos/shinchiro/mpv-winbuild-cmake/releases/latest"


class MpvDownloader(QThread):
    progress = Signal(int, int)          # empfangen, gesamt
    status = Signal(str)
    done = Signal(bool, str)

    def run(self):
        import urllib.request
        try:
            self.status.emit(tr_("Suche die aktuelle mpv-Version …"))
            req = urllib.request.Request(MPV_REPO_API, headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}",
                                                                "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                rel = json.loads(r.read().decode("utf-8"))
            assets = [a for a in rel.get("assets", [])
                      if re.match(r"^mpv-dev-x86_64-(?:gcc-|clang-)?\d{8}-git-[0-9a-f]+\.7z$", a.get("name", ""))]
            if not assets:
                raise RuntimeError(tr_("In der aktuellen mpv-Version wurde keine passende Datei gefunden."))
            a = assets[0]
            self.status.emit(tr_("Lade {0} …").format(a['name']))
            MPV_DIR.mkdir(parents=True, exist_ok=True)
            tmp = MPV_DIR / "download.7z"
            req = urllib.request.Request(a["browser_download_url"], headers={"User-Agent": APP_NAME})
            with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as out:
                total = int(r.headers.get("Content-Length") or a.get("size") or 0)
                got = 0
                while True:
                    if self.isInterruptionRequested():
                        raise RuntimeError(tr_("Abgebrochen."))
                    chunk = r.read(256 * 1024)
                    if not chunk:
                        break
                    out.write(chunk); got += len(chunk)
                    self.progress.emit(got, total)
            self.status.emit(tr_("Entpacke …"))
            import shutil
            import tempfile
            work = Path(tempfile.mkdtemp(prefix="neonote-mpv-"))
            try:
                # Die Archive nutzen den BCJ2-Filter – den kann das in Windows eingebaute tar (libarchive)
                tar = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
                ok = False
                if tar.exists():
                    r = subprocess.run([str(tar), "-xf", str(tmp), "-C", str(work)], capture_output=True,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    ok = r.returncode == 0
                if not ok:
                    import py7zr
                    with py7zr.SevenZipFile(tmp, "r") as z:
                        z.extractall(path=work)
                found = [p for p in work.rglob("*.dll") if p.name.lower() in ("libmpv-2.dll", "mpv-2.dll")]
                if not found:
                    raise RuntimeError(tr_("Im Archiv fehlt libmpv-2.dll."))
                shutil.copy2(found[0], MPV_DIR / found[0].name)
            finally:
                shutil.rmtree(work, ignore_errors=True)
            tmp.unlink(missing_ok=True)
            self.done.emit(True, "")
        except Exception as e:
            self.done.emit(False, str(e))


class MpvDownloadDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle(tr_("mpv herunterladen"))
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 14); lay.setSpacing(10)
        info = QLabel(tr_("Für lückenlose Wiedergabe (Gapless), den Equalizer und die Waveform nutzt NeoNote "
                      "<b>mpv</b>. NeoNote lädt die Bibliothek <code>libmpv-2.dll</code> (ca. 30 MB) einmalig "
                      "von GitHub (Projekt shinchiro/mpv-winbuild-cmake) herunter und legt sie in deinem "
                      "Benutzerordner ab. Danach startet der Player neu."))
        info.setWordWrap(True); info.setTextFormat(Qt.RichText)
        lay.addWidget(info)
        self.lbl = QLabel(""); self.lbl.setObjectName("hint")
        self.bar = QProgressBar(); self.bar.setRange(0, 100); self.bar.setValue(0); self.bar.hide()
        lay.addWidget(self.lbl); lay.addWidget(self.bar)
        self.bb = QDialogButtonBox()
        self.go = self.bb.addButton("Herunterladen", QDialogButtonBox.AcceptRole)
        self.cancel = self.bb.addButton(tr_("Abbrechen"), QDialogButtonBox.RejectRole)
        self.go.clicked.connect(self.start); self.cancel.clicked.connect(self.reject)
        lay.addWidget(self.bb)
        self.th = None

    def start(self):
        self.go.setEnabled(False); self.bar.show(); self.bar.setRange(0, 0)
        self.th = MpvDownloader(self)
        self.th.status.connect(self.lbl.setText)
        self.th.progress.connect(self._prog)
        self.th.done.connect(self._done)
        self.th.start()

    def _prog(self, got, total):
        if total:
            self.bar.setRange(0, 100); self.bar.setValue(int(got * 100 / total))
        self.lbl.setText(tr_("Lade … {0:.1f} MB").format(got / 1048576) + (tr_(" von {0:.1f} MB").format(total / 1048576) if total else ""))

    def _done(self, ok, err):
        self.th.wait(); self.th = None
        if not ok:
            self.bar.hide(); self.go.setEnabled(True); self.go.setText(tr_("Erneut versuchen"))
            self.lbl.setText(tr_("Das hat nicht geklappt: {0}").format(err))
            return
        self.bar.setRange(0, 100); self.bar.setValue(100)
        self.lbl.setText(tr_("Fertig. NeoNote startet jetzt neu."))
        self.win.settings.setValue("audio/mpv", True)
        QTimer.singleShot(700, self.win.restart_app)
        self.accept()

    def reject(self):
        if self.th:
            self.th.requestInterruption(); self.th.wait(3000)
        super().reject()





# ════════════════════════════════════════════════════════════════════════════
#  Jellyfin: eigener Musikserver (z. B. auf dem Raspberry Pi) als zweite Bibliothek
# ════════════════════════════════════════════════════════════════════════════
class JellyfinError(OnlineError):
    pass


def url_is_public(url):
    """Zeigt die Adresse ins Internet (nicht Heimnetz, VPN oder dieser Rechner)? Löst den Namen dafür auf."""
    import ipaddress
    import socket
    host = (urllib.parse.urlsplit(url).hostname or "").strip("[]").lower()
    if not host or "." not in host and ":" not in host:          # „raspberrypi“, „localhost“: Heimnetz
        return False
    if host.endswith((".local", ".lan", ".home", ".internal", ".home.arpa", ".fritz.box", ".localdomain", ".box")):
        return False
    try:
        addrs = [ipaddress.ip_address(host)]
    except ValueError:
        try:
            addrs = [ipaddress.ip_address(a[4][0].split("%")[0]) for a in socket.getaddrinfo(host, None)]
        except (OSError, ValueError):
            return False                                          # nicht auflösbar: Verbinden scheitert ohnehin
    return any(a.is_global for a in addrs)


# ── Passwortspeicher des Systems ──────────────────────────────────────────
class SecretStore:
    """Zugangsdaten im Passwortspeicher des Systems ablegen statt in den Einstellungen: unter Windows in der
    Anmeldeinformationsverwaltung, unter Linux über die Secret-Service-Schnittstelle (KWallet, GNOME-Schlüsselbund,
    KeePassXC …). Alle Methoden blockieren (evtl. fragt das System nach dem Passwort) – nur im Hintergrund aufrufen.
    Ist kein Passwortspeicher da, werfen sie SecretStore.Unavailable."""

    class Unavailable(Exception):
        pass

    APP = "neonote"
    _lock = threading.Lock()

    @classmethod
    def get(cls, key):
        with cls._lock:
            return cls._win_get(key) if IS_WIN else cls._ss("get", key)

    @classmethod
    def set(cls, key, value, label=""):
        with cls._lock:
            return cls._win_set(key, value, label) if IS_WIN else cls._ss("set", key, value, label)

    @classmethod
    def delete(cls, key):
        with cls._lock:
            return cls._win_delete(key) if IS_WIN else cls._ss("delete", key)

    # ── Windows: Anmeldeinformationsverwaltung ─────────────────────────────
    @staticmethod
    def _win_api():
        import ctypes
        from ctypes import wintypes

        class CRED(ctypes.Structure):
            _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
                        ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME),
                        ("CredentialBlobSize", wintypes.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
                        ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD),
                        ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
                        ("UserName", wintypes.LPWSTR)]
        adv = ctypes.WinDLL("advapi32", use_last_error=True)
        adv.CredWriteW.argtypes = [ctypes.POINTER(CRED), wintypes.DWORD]
        adv.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                  ctypes.POINTER(ctypes.POINTER(CRED))]
        adv.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
        adv.CredFree.argtypes = [ctypes.c_void_p]
        return ctypes, CRED, adv

    @classmethod
    def _win_target(cls, key):
        return f"{APP_NAME}/{key}"

    @classmethod
    def _win_set(cls, key, value, label):
        ctypes, CRED, adv = cls._win_api()
        data = value.encode("utf-8")
        buf = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
        c = CRED()
        c.Type = 1                                    # CRED_TYPE_GENERIC
        c.TargetName = cls._win_target(key)
        c.Comment = label or APP_NAME
        c.CredentialBlobSize = len(data)
        c.CredentialBlob = ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
        c.Persist = 2                                 # CRED_PERSIST_LOCAL_MACHINE: nur für diesen Benutzer, bleibt
        c.UserName = APP_NAME
        if not adv.CredWriteW(ctypes.byref(c), 0):
            raise SecretStore.Unavailable(f"CredWrite: {ctypes.get_last_error()}")
        return True

    @classmethod
    def _win_get(cls, key):
        ctypes, CRED, adv = cls._win_api()
        p = ctypes.POINTER(CRED)()
        if not adv.CredReadW(cls._win_target(key), 1, 0, ctypes.byref(p)):
            if ctypes.get_last_error() == 1168:       # ERROR_NOT_FOUND
                return None
            raise SecretStore.Unavailable(f"CredRead: {ctypes.get_last_error()}")
        try:
            n = p.contents.CredentialBlobSize
            return ctypes.string_at(p.contents.CredentialBlob, n).decode("utf-8") if n else ""
        finally:
            adv.CredFree(p)

    @classmethod
    def _win_delete(cls, key):
        ctypes, _CRED, adv = cls._win_api()
        if not adv.CredDeleteW(cls._win_target(key), 1, 0) and ctypes.get_last_error() != 1168:
            raise SecretStore.Unavailable(f"CredDelete: {ctypes.get_last_error()}")
        return True

    # ── Linux: Secret Service über D-Bus ───────────────────────────────────
    @classmethod
    def _ss(cls, op, key, value=None, label=""):
        try:
            from jeepney import DBusAddress, MatchRule, MessageType, new_method_call
            from jeepney.bus_messages import message_bus
            from jeepney.io.blocking import open_dbus_connection
        except ImportError as e:
            raise SecretStore.Unavailable(str(e))
        BUS = "org.freedesktop.secrets"
        try:
            conn = open_dbus_connection(bus="SESSION")
        except Exception as e:
            raise SecretStore.Unavailable(str(e))

        def call(path, iface, method, sig=None, body=(), timeout=10):
            msg = new_method_call(DBusAddress(path, bus_name=BUS, interface=iface), method, sig, body)
            r = conn.send_and_get_reply(msg, timeout=timeout)
            if r.header.message_type == MessageType.error:
                raise SecretStore.Unavailable(str(r.body[0]) if r.body else "D-Bus")
            return r.body

        def prompt(path):
            """Fragt der Passwortspeicher nach (z. B. KWallet entsperren), auf die Antwort warten."""
            if path == "/":
                return None
            rule = MatchRule(type="signal", interface="org.freedesktop.Secret.Prompt", member="Completed", path=path)
            conn.send_and_get_reply(message_bus.AddMatch(rule), timeout=5)
            with conn.filter(rule) as q:
                call(path, "org.freedesktop.Secret.Prompt", "Prompt", "s", ("",))
                sig = conn.recv_until_filtered(q, timeout=120)
            dismissed, result = sig.body
            if dismissed:
                raise SecretStore.Unavailable("abgelehnt")
            return result[1] if isinstance(result, tuple) else result

        SVC, ITEM = "org.freedesktop.Secret.Service", "org.freedesktop.Secret.Item"
        attrs = {"application": cls.APP, "key": key}
        session = None
        try:
            try:
                _out, session = call("/org/freedesktop/secrets", SVC, "OpenSession", "sv", ("plain", ("s", "")))
            except (SecretStore.Unavailable, TimeoutError) as e:
                raise SecretStore.Unavailable(f"kein Passwortspeicher ({e})")
            unlocked, locked = call("/org/freedesktop/secrets", SVC, "SearchItems", "a{ss}", (attrs,))
            items = list(unlocked) + list(locked)
            if op == "get":
                if not items:
                    return None
                if locked:
                    done, p = call("/org/freedesktop/secrets", SVC, "Unlock", "ao", (list(locked),))
                    prompt(p)
                sec = call(items[0], ITEM, "GetSecret", "o", (session,))[0]
                return bytes(sec[2]).decode("utf-8")
            if op == "delete":
                for it in items:
                    prompt(call(it, ITEM, "Delete")[0])
                return True
            # set: in die Standard-Sammlung (bei KDE: das KWallet „kdewallet“)
            coll = call("/org/freedesktop/secrets", SVC, "ReadAlias", "s", ("default",))[0]
            if coll == "/":
                coll = "/org/freedesktop/secrets/aliases/default"
            done, p = call("/org/freedesktop/secrets", SVC, "Unlock", "ao", ([coll],))
            prompt(p)
            props = {"org.freedesktop.Secret.Item.Label": ("s", label or f"{APP_NAME} – {key}"),
                     "org.freedesktop.Secret.Item.Attributes": ("a{ss}", attrs)}
            item, p = call(coll, "org.freedesktop.Secret.Collection", "CreateItem", "a{sv}(oayays)b",
                           (props, (session, b"", value.encode("utf-8"), "text/plain"), True))
            if item == "/":
                prompt(p)
            return True
        except TimeoutError as e:
            raise SecretStore.Unavailable(f"keine Antwort ({e})")
        finally:
            if session:
                try:
                    call(session, "org.freedesktop.Secret.Session", "Close", timeout=3)
                except Exception:
                    pass
            try:
                conn.close()
            except Exception:
                pass

    @staticmethod
    def system_name():
        if IS_WIN:
            return tr_("Windows-Anmeldeinformationsverwaltung")
        de = (os.environ.get("XDG_CURRENT_DESKTOP", "") + os.environ.get("DESKTOP_SESSION", "")).lower()
        return "KWallet" if "kde" in de or "plasma" in de else tr_("Schlüsselbund des Systems")


class Jellyfin:
    """Schlanker Jellyfin-Client (nur das, was NeoNote braucht). Läuft in Hintergrund-Threads."""
    QUALITIES = [("orig", tr_("Original (verlustfrei, für zu Hause)")), ("320", tr_("320 kbit/s")),
                 ("192", tr_("192 kbit/s (unterwegs)")), ("128", tr_("128 kbit/s (sparsam)"))]

    def __init__(self, url="", token="", user_id="", device_id="", quality="orig"):
        self.url = (url or "").rstrip("/")
        self.token, self.user_id, self.device_id, self.quality = token, user_id, device_id, quality

    # ── HTTP ──
    def _auth_header(self):
        import platform
        dev = re.sub(r'[^A-Za-z0-9 ._-]', "", platform.node() or "PC")[:40] or "PC"
        h = (f'MediaBrowser Client="{APP_NAME}", Device="{dev}", DeviceId="{self.device_id}", '
             f'Version="{APP_VERSION}"')
        if self.token:
            h += f', Token="{self.token}"'
        return h

    def _req(self, method, path, body=None, params=None, timeout=30, raw=False):
        import urllib.error
        import urllib.parse
        import urllib.request
        if not self.url.startswith(("http://", "https://")):
            raise JellyfinError(tr_("Die Adresse muss mit http:// oder https:// beginnen."))
        url = self.url + path
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", self._auth_header())
        req.add_header("X-Emby-Authorization", self._auth_header())
        if self.token:
            req.add_header("X-Emby-Token", self.token)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                payload = r.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise JellyfinError(tr_("Anmeldung abgelehnt – Benutzer oder Passwort stimmen nicht.")) from None
            raise JellyfinError(tr_("Der Server meldet Fehler {0}.").format(e.code)) from None
        except urllib.error.URLError as e:
            raise JellyfinError(tr_("Server nicht erreichbar ({0}).").format(getattr(e, 'reason', e))) from None
        except OSError as e:
            raise JellyfinError(tr_("Server nicht erreichbar ({0}).").format(e)) from None
        if raw:
            return payload
        try:
            return json.loads(payload.decode("utf-8")) if payload else {}
        except ValueError:
            raise JellyfinError(tr_("Das ist kein Jellyfin-Server (unerwartete Antwort).")) from None

    def _try(self, *calls):
        """Erst den neuen Weg (Jellyfin 10.9+), sonst den älteren probieren."""
        err = None
        for method, path, params in calls:
            try:
                return self._req(method, path, params=params)
            except JellyfinError as e:
                err = e
        raise err

    # ── Anmeldung ──
    def login(self, user, password):
        info = self._req("GET", "/System/Info/Public", timeout=10)
        r = self._req("POST", "/Users/AuthenticateByName", body={"Username": user, "Pw": password})
        self.token = r.get("AccessToken", "")
        self.user_id = (r.get("User") or {}).get("Id", "")
        if not self.token or not self.user_id:
            raise JellyfinError(tr_("Anmeldung fehlgeschlagen."))
        return {"server": info.get("ServerName") or "Jellyfin", "version": info.get("Version", ""),
                "user": (r.get("User") or {}).get("Name", user)}

    def logout(self):
        try:
            self._req("POST", "/Sessions/Logout", timeout=5)
        except JellyfinError:
            pass

    # ── Bibliothek ──
    def _items(self, params):
        params = dict(params); params.setdefault("Recursive", "true")
        out, start = [], 0
        while True:
            p = dict(params, StartIndex=start, Limit=2000)
            try:
                r = self._req("GET", "/Items", params=dict(p, userId=self.user_id), timeout=60)
            except JellyfinError:
                r = self._req("GET", f"/Users/{self.user_id}/Items", params=p, timeout=60)
            items = r.get("Items", [])
            out += items
            start += len(items)
            if not items or start >= r.get("TotalRecordCount", start):
                break
        return out

    def fetch_tracks(self):
        items = self._items({"IncludeItemTypes": "Audio", "Fields": "Genres,DateCreated,MediaSources,ProductionYear,Path",
                             "EnableUserData": "true"})
        return [self.to_track(it) for it in items if it.get("Id")]

    def fetch_playlists(self):
        pls = []
        for p in self._items({"IncludeItemTypes": "Playlist"}):
            if (p.get("MediaType") or "Audio") not in ("Audio", "Unknown"):
                continue
            try:
                r = self._req("GET", f"/Playlists/{p['Id']}/Items", params={"userId": self.user_id, "Fields": "MediaSources"})
            except JellyfinError:
                continue
            ids = [it["Id"] for it in r.get("Items", []) if it.get("Type") == "Audio"]
            if ids:
                pls.append({"id": p["Id"], "name": p.get("Name", "Wiedergabeliste"), "items": ids})
        return pls

    def to_track(self, it):
        ms = (it.get("MediaSources") or [{}])[0]
        artists = it.get("Artists") or ([it["AlbumArtist"]] if it.get("AlbumArtist") else [])
        artist = ", ".join(artists) or "Unbekannter Interpret"
        aa = it.get("AlbumArtist") or artist
        album_id = it.get("AlbumId") or ""
        ud = it.get("UserData") or {}
        try:
            added = int(datetime_ts(it.get("DateCreated")))
        except Exception:
            added = 0
        return {
            "path": f"jf:{it['Id']}", "remote": True, "jf_id": it["Id"],
            "title": it.get("Name") or "Unbekannter Titel", "artist": artist, "albumartist": aa,
            "album": it.get("Album") or "Unbekanntes Album", "composer": "",
            "genre": (it.get("Genres") or [""])[0], "year": str(it.get("ProductionYear") or ""),
            "track": int(it.get("IndexNumber") or 0), "disc": int(it.get("ParentIndexNumber") or 1),
            "length": (it.get("RunTimeTicks") or 0) / 1e7,
            "bitrate": int((ms.get("Bitrate") or 0) / 1000), "size": int(ms.get("Size") or 0),
            "container": (ms.get("Container") or it.get("Container") or "").split(",")[0],
            "cover": f"jf-{album_id}" if album_id else f"jf-x-{album_key(aa, it.get('Album') or '')}",
            "jf_album": album_id, "jf_fav": bool(ud.get("IsFavorite")), "jf_plays": int(ud.get("PlayCount") or 0),
            "mtime": added,
        }

    # ── Wiedergabe ──
    def stream_url(self, item_id):
        import urllib.parse
        q = {"api_key": self.token, "DeviceId": self.device_id}
        if self.quality == "orig":
            q["static"] = "true"
            return f"{self.url}/Audio/{item_id}/stream?{urllib.parse.urlencode(q)}"
        q["audioBitRate"] = int(self.quality) * 1000
        q["audioCodec"] = "mp3"
        return f"{self.url}/Audio/{item_id}/stream.mp3?{urllib.parse.urlencode(q)}"

    def cover(self, album_id, size=600):
        return self._req("GET", f"/Items/{album_id}/Images/Primary", params={"maxHeight": size, "quality": 90},
                         raw=True, timeout=20)

    def download(self, item_id, dest, progress=None):
        import urllib.request
        url = f"{self.url}/Items/{item_id}/Download?api_key={self.token}"
        req = urllib.request.Request(url); req.add_header("Authorization", self._auth_header())
        try:
            r = urllib.request.urlopen(req, timeout=60)
        except Exception:
            req = urllib.request.Request(self.stream_url_orig(item_id)); r = urllib.request.urlopen(req, timeout=60)
        tmp = Path(str(dest) + ".part")
        with r, open(tmp, "wb") as f:
            while True:
                b = r.read(256 * 1024)
                if not b:
                    break
                f.write(b)
        tmp.replace(dest)

    def stream_url_orig(self, item_id):
        return f"{self.url}/Audio/{item_id}/stream?static=true&api_key={self.token}"

    def mark_played(self, item_id):
        self._try(("POST", f"/UserPlayedItems/{item_id}", {"userId": self.user_id}),
                  ("POST", f"/Users/{self.user_id}/PlayedItems/{item_id}", None))

    def set_favorite(self, item_id, on):
        m = "POST" if on else "DELETE"
        self._try((m, f"/UserFavoriteItems/{item_id}", {"userId": self.user_id}),
                  (m, f"/Users/{self.user_id}/FavoriteItems/{item_id}", None))


def datetime_ts(s):
    from datetime import datetime
    if not s:
        return 0
    s = s.rstrip("Z").split(".")[0]
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S").timestamp()


class JfCoverFetcher(QThread):
    """Lädt Cover vom Jellyfin-Server nach, sobald eine Ansicht sie braucht."""
    loaded = Signal(str)

    def __init__(self, parent):
        super().__init__(parent)
        self.client = None
        self.q = queue.Queue()
        self.asked = set()

    def want(self, key):
        if key in self.asked or not self.client or not key.startswith("jf-") or key.startswith("jf-x-"):
            return
        self.asked.add(key)
        self.q.put(key)
        if not self.isRunning():
            self.start()

    def run(self):
        while True:
            try:
                key = self.q.get(timeout=3)
            except queue.Empty:
                return
            try:
                data = self.client.cover(key[3:])
                img = QImage.fromData(data)
                if not img.isNull():
                    COVER_DIR.mkdir(parents=True, exist_ok=True)
                    img.save(str(cover_path(key)), "JPG", 90)
                    self.loaded.emit(key)
            except Exception:
                pass


JF_FETCHER = None     # wird vom Hauptfenster gesetzt; CoverCache fragt hier fehlende Jellyfin-Cover an

# ════════════════════════════════════════════════════════════════════════════
#  Bibliothek prüfen: doppelte Titel, fehlende Cover, lückenhafte Tags, fehlende Dateien
# ════════════════════════════════════════════════════════════════════════════
LOSSLESS = {".flac", ".wav", ".ape", ".wv", ".aiff", ".aif", ".dsf", ".dff", ".tta", ".alac"}


def _norm(txt):
    t = (txt or "").lower()
    t = re.sub(r"\s*[\(\[][^)\]]*(remaster|version|edit|mono|stereo|live)[^)\]]*[\)\]]", "", t)
    return re.sub(r"[^0-9a-zäöüß]+", "", t)


def quality_score(t, stats):
    ext = Path(t["path"]).suffix.lower()
    br = int(t.get("bitrate") or 0)
    return ((1 if ext in LOSSLESS else 0), br, stats.rating(t["path"]), stats.plays(t["path"]))


def quality_text(t):
    ext = Path(t["path"]).suffix.lower().lstrip(".").upper()
    br = t.get("bitrate")
    return f"{ext} · {br} kbit/s" if br else ext


class CheckWorker(QThread):
    done = Signal(object)

    def __init__(self, tracks, albums, stats, playlists):
        super().__init__()
        self.tracks, self.albums, self.stats, self.playlists = tracks, albums, stats, playlists

    def run(self):
        res = {"dups": [], "nocover": [], "tags": [], "missing": [], "count": len(self.tracks)}
        # doppelte Titel: gleicher Titel und Interpret (bereinigt), Länge ± 3 s
        groups = defaultdict(list)
        for t in self.tracks:
            if t.get("stream") or t.get("remote"):
                continue
            groups[(_norm(t["title"]), _norm(t["artist"]))].append(t)
        for (nt, _na), tl in groups.items():
            if len(tl) < 2 or not nt:
                continue
            tl = sorted(tl, key=lambda t: t.get("length") or 0)
            cluster = [tl[0]]
            for t in tl[1:]:
                if abs((t.get("length") or 0) - (cluster[-1].get("length") or 0)) <= 3:
                    cluster.append(t)
                else:
                    if len(cluster) > 1:
                        res["dups"].append(cluster)
                    cluster = [t]
            if len(cluster) > 1:
                res["dups"].append(cluster)
        for c in res["dups"]:
            c.sort(key=lambda t: quality_score(t, self.stats), reverse=True)
        res["dups"].sort(key=lambda c: (sort_name(c[0]["artist"]), c[0]["title"].lower()))
        # Alben ohne Cover
        for a in self.albums.values():
            if a["tracks"] and not a["tracks"][0].get("remote") and not (cover_path(a['key'])).exists():
                res["nocover"].append(a)
        # lückenhafte Tags
        for t in self.tracks:
            if t.get("stream") or t.get("remote"):
                continue
            miss = []
            if not t.get("artist") or t["artist"].startswith("Unbekannt"):
                miss.append(tr_("Interpret"))
            if not t.get("album") or t["album"].startswith("Unbekannt"):
                miss.append(tr_("Album"))
            if not t.get("year"):
                miss.append(tr_("Jahr"))
            if not t.get("track"):
                miss.append(tr_("Nr."))
            if not t.get("genre"):
                miss.append(tr_("Genre"))
            if miss:
                res["tags"].append((t, miss))
        # fehlende Dateien: Bewertungen/Zähler und Wiedergabelisten, deren Datei nicht mehr existiert
        known = {t["path"] for t in self.tracks}
        by_name = defaultdict(list)
        for t in self.tracks:
            by_name[Path(t["path"]).name.lower()].append(t["path"])
        refs = defaultdict(set)
        for pth in list(self.stats.data.keys()):
            refs[pth].add(tr_("Bewertung/Zähler"))
        for name, paths in self.playlists.items():
            for pth in paths:
                refs[pth].add(tr_("Liste „{0}“").format(name))
        for pth, where in refs.items():
            if pth in known or pth.startswith(("http://", "https://", "jf:")) or os.path.exists(pth):
                continue
            cands = [c for c in by_name.get(Path(pth).name.lower(), []) if c not in self.stats.data]
            res["missing"].append((pth, sorted(where), cands[0] if len(cands) == 1 else None))
        self.done.emit(res)


class CheckPage(QWidget):
    """Ansicht „Bibliothek prüfen“."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.res = None
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        from PySide6.QtWidgets import QScrollArea
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setFrameShape(QFrame.NoFrame)
        outer.addWidget(sa)
        body = QWidget(); sa.setWidget(body)
        self.sa = sa
        lay = QVBoxLayout(body); lay.setContentsMargins(22, 16, 22, 22); lay.setSpacing(10)
        head = QHBoxLayout()
        t = QLabel(tr_("Bibliothek prüfen")); t.setObjectName("checkTitle")
        self.sub = QLabel(""); self.sub.setObjectName("dim")
        self.btn_run = QPushButton(tr_("Neu prüfen")); self.btn_run.clicked.connect(self.run)
        head.addWidget(t); head.addSpacing(10); head.addWidget(self.sub); head.addStretch(); head.addWidget(self.btn_run)
        lay.addLayout(head)
        cards = QHBoxLayout(); cards.setSpacing(10)
        self.cards = {}
        for key, label in (("dups", tr_("Doppelte Titel")), ("nocover", tr_("Alben ohne Cover")),
                           ("tags", tr_("Lückenhafte Tags")), ("missing", tr_("Fehlende Dateien"))):
            b = QToolButton(); b.setObjectName("checkCard"); b.setToolButtonStyle(Qt.ToolButtonTextOnly)
            b.setSizePolicy(b.sizePolicy().horizontalPolicy().Expanding, b.sizePolicy().verticalPolicy())
            b.setText(f"{label}\n–"); b.setMinimumHeight(64)
            b.clicked.connect(lambda _=False, k=key: self._jump(k))
            self.cards[key] = (b, label)
            cards.addWidget(b, 1)
        lay.addLayout(cards)
        # doppelte Titel
        self.h_dups = self._section(lay, tr_("Doppelte Titel"),
                                    tr_("Die beste Fassung ist vorausgewählt (verlustfrei, höhere Bitrate, mehr Sterne, "
                                    "öfter gespielt). Häkchen bei allen, die du behalten willst."))
        self.dups = QTreeWidget(); self.dups.setColumnCount(4)
        self.dups.setHeaderLabels([tr_("Behalten"), tr_("Qualität"), tr_("Bewertung · gespielt"), tr_("Datei")])
        self.dups.setRootIsDecorated(False); self.dups.setUniformRowHeights(True)
        self.dups.setMinimumHeight(220)
        self.box_dups = self._box(lay, self.dups)
        row = QHBoxLayout()
        b1 = QPushButton(tr_("Nicht behaltene ausblenden")); b1.clicked.connect(lambda: self._dups_apply(False))
        b2 = QPushButton(tr_("Nicht behaltene in den Papierkorb")); b2.clicked.connect(lambda: self._dups_apply(True))
        row.addWidget(b1); row.addWidget(b2); row.addStretch(); self.box_dups.layout().addLayout(row)
        # Alben ohne Cover
        self.h_nocover = self._section(lay, tr_("Alben ohne Cover"),
                                       tr_("Doppelklick öffnet die Online-Suche für ein Album. Du kannst auch ein Bild "
                                       "auf das Album in der Bibliothek ziehen."))
        self.nocover = QListWidget(); self.nocover.setViewMode(QListView.IconMode)
        self.nocover.setIconSize(QSize(96, 96)); self.nocover.setGridSize(QSize(124, 136))
        self.nocover.setResizeMode(QListView.Adjust); self.nocover.setMovement(QListView.Static)
        self.nocover.setWordWrap(True); self.nocover.setMinimumHeight(160)
        self.nocover.itemDoubleClicked.connect(lambda it: self.win.lookup_album(it.data(Qt.UserRole)))
        self.box_nocover = self._box(lay, self.nocover)
        row = QHBoxLayout()
        b3 = QPushButton(tr_("Alle online suchen")); b3.clicked.connect(self._covers_online)
        row.addWidget(b3); row.addStretch(); self.box_nocover.layout().addLayout(row)
        # lückenhafte Tags
        self.h_tags = self._section(lay, tr_("Lückenhafte Tags"),
                                    tr_("Doppelklick zeigt den Titel in seinem Album – dort kannst du die Felder direkt "
                                    "bearbeiten (F2) oder per Rechtsklick online ergänzen."))
        self.tags = QTreeWidget(); self.tags.setColumnCount(4)
        self.tags.setHeaderLabels([tr_("Titel"), tr_("Interpret"), tr_("Es fehlt"), tr_("Datei")])
        self.tags.setRootIsDecorated(False); self.tags.setUniformRowHeights(True); self.tags.setMinimumHeight(200)
        self.tags.itemDoubleClicked.connect(self._tag_open)
        self.box_tags = self._box(lay, self.tags)
        row = QHBoxLayout()
        b4 = QPushButton(tr_("Fehlendes online ergänzen")); b4.clicked.connect(self._tags_online)
        row.addWidget(b4); row.addStretch(); self.box_tags.layout().addLayout(row)
        # fehlende Dateien
        self.h_missing = self._section(lay, tr_("Fehlende Dateien"),
                                       tr_("Dateien, auf die Bewertungen, Zähler oder Wiedergabelisten verweisen, die es aber "
                                       "nicht mehr gibt. Wurde eine verschoben, findet NeoNote sie oft wieder."))
        self.missing = QTreeWidget(); self.missing.setColumnCount(3)
        self.missing.setHeaderLabels([tr_("Datei"), tr_("Benutzt in"), tr_("Neu gefunden")])
        self.missing.setRootIsDecorated(False); self.missing.setUniformRowHeights(True)
        self.missing.setMinimumHeight(160)
        self.box_missing = self._box(lay, self.missing)
        row = QHBoxLayout()
        b5 = QPushButton(tr_("Gefundene neu zuordnen")); b5.clicked.connect(self._missing_relink)
        b6 = QPushButton(tr_("Nicht gefundene vergessen")); b6.clicked.connect(self._missing_forget)
        row.addWidget(b5); row.addWidget(b6); row.addStretch(); self.box_missing.layout().addLayout(row)
        lay.addStretch()
        for tv in (self.dups, self.tags, self.missing):
            tv.header().setStretchLastSection(True)
        self.th = None

    def _section(self, lay, title, hint):
        lay.addSpacing(10)
        h = QLabel(f"<b>{title}</b>"); lay.addWidget(h)
        d = QLabel(hint); d.setObjectName("hint"); d.setWordWrap(True); lay.addWidget(d)
        ok = QLabel(tr_("✓  Nichts gefunden – alles in Ordnung.")); ok.setObjectName("checkOk"); ok.hide(); lay.addWidget(ok)
        h._hint, h._ok = d, ok
        return h

    def _box(self, lay, widget):
        box = QWidget(); bl = QVBoxLayout(box); bl.setContentsMargins(0, 0, 0, 0); bl.setSpacing(8)
        bl.addWidget(widget); lay.addWidget(box)
        return box

    def _set_empty(self, head, box, empty):
        box.setVisible(not empty); head._hint.setVisible(not empty); head._ok.setVisible(empty)

    def _jump(self, key):
        w = {"dups": self.h_dups, "nocover": self.h_nocover, "tags": self.h_tags, "missing": self.h_missing}[key]
        self.sa.verticalScrollBar().setValue(max(0, w.y() - 10))

    def run(self):
        if self.th:
            return
        w = self.win
        pls = {}
        for name in w.playlist_names():
            try:
                pls[name] = [p for p, _t in read_playlist_file(w._pl_path(name))]
            except Exception:
                pass
        self.sub.setText(tr_("Prüfe …")); self.btn_run.setEnabled(False)
        self.th = CheckWorker(list(w.local_lib.tracks), w.local_lib.albums, w.stats, pls)
        self.th.done.connect(self._show)
        self.th.start()

    def _show(self, res):
        self.th.wait(); self.th = None
        self.btn_run.setEnabled(True)
        self.res = res
        self.sub.setText(tr_("· {0} Titel geprüft").format(fmt_int(res['count'])))
        counts = {"dups": sum(len(c) - 1 for c in res["dups"]), "nocover": len(res["nocover"]),
                  "tags": len(res["tags"]), "missing": len(res["missing"])}
        for k, (b, label) in self.cards.items():
            b.setText(f"{label}\n{counts[k]}")
        for k, head, box in (("dups", self.h_dups, self.box_dups), ("nocover", self.h_nocover, self.box_nocover),
                             ("tags", self.h_tags, self.box_tags), ("missing", self.h_missing, self.box_missing)):
            self._set_empty(head, box, counts[k] == 0)
        st = self.win.stats
        self.dups.clear()
        for cluster in res["dups"]:
            head = QTreeWidgetItem([f"{cluster[0]['title']}  ·  {cluster[0]['artist']}  ·  "
                                    f"{fmt_time(cluster[0].get('length'))}", "", "", ""])
            f = head.font(0); f.setBold(True); head.setFont(0, f)
            head.setFlags(Qt.ItemIsEnabled); head.setFirstColumnSpanned(True)
            self.dups.addTopLevelItem(head); head.setFirstColumnSpanned(True)
            for i, t in enumerate(cluster):
                r, n = st.rating(t["path"]), st.plays(t["path"])
                it = QTreeWidgetItem(["", quality_text(t), f"{'★' * r or '–'} · {n}×", t["path"]])
                it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable | Qt.ItemIsSelectable)
                it.setCheckState(0, Qt.Checked if i == 0 else Qt.Unchecked)
                it.setData(0, Qt.UserRole, t)
                it.setToolTip(3, t["path"])
                self.dups.addTopLevelItem(it)
        self.dups.resizeColumnToContents(0); self.dups.resizeColumnToContents(1); self.dups.resizeColumnToContents(2)
        self.nocover.clear()
        ph = QIcon(CoverCache.placeholder(96))
        for a in res["nocover"]:
            it = QListWidgetItem(ph, f"{disp(a['title'])}\n{disp(a['artist'])}"); it.setData(Qt.UserRole, a)
            self.nocover.addItem(it)
        self.tags.clear()
        for t, miss in res["tags"][:2000]:
            it = QTreeWidgetItem([t["title"], t["artist"], ", ".join(miss), t["path"]])
            it.setData(0, Qt.UserRole, t); self.tags.addTopLevelItem(it)
        self.tags.resizeColumnToContents(2)
        self.missing.clear()
        for pth, where, found in res["missing"]:
            it = QTreeWidgetItem([pth, ", ".join(where), found or tr_("– nicht gefunden –")])
            it.setData(0, Qt.UserRole, (pth, found)); self.missing.addTopLevelItem(it)
        self.missing.resizeColumnToContents(1)
        for tv in (self.dups, self.tags, self.missing):          # so hoch wie nötig, höchstens 360 px
            n = tv.topLevelItemCount()
            tv.setFixedHeight(min(360, tv.header().sizeHint().height() + 6 + n * max(20, tv.sizeHintForRow(0))))

    def _dups_apply(self, trash):
        drop = []
        for i in range(self.dups.topLevelItemCount()):
            it = self.dups.topLevelItem(i)
            t = it.data(0, Qt.UserRole)
            if t and it.checkState(0) == Qt.Unchecked:
                drop.append(t)
        if not drop:
            self.win.flash(tr_("Alles ist zum Behalten markiert."))
            return
        if trash:
            if QMessageBox.question(self, tr_("In den Papierkorb"),
                                    tr_("{0} Dateien in den Papierkorb verschieben?\n\nBewertungen und Zähler werden auf die behaltene Fassung übertragen.").format(len(drop))) \
                    != QMessageBox.Yes:
                return
        self._merge_stats(drop)
        failed = 0
        for t in drop:
            self.win.local_lib.hidden.add(t["path"])
            if trash:
                from PySide6.QtCore import QFile
                if not QFile.moveToTrash(t["path"]):
                    failed += 1
        self.win.local_lib.save_hidden()
        self.win.local_lib.set_tracks(list(self.win.local_lib.tracks)); self.win.local_lib.save()
        self.win.stats.save()
        self.win.flash(tr_("{0} Doppelte entfernt").format(len(drop) - failed) + (tr_(", {0} nicht möglich").format(failed) if failed else ""))
        self.run()

    def _merge_stats(self, drop):
        """Zähler der entfernten Fassung auf die behaltene übertragen, bessere Bewertung übernehmen."""
        st = self.win.stats
        for cluster in (self.res or {}).get("dups", []):
            kept = [t for t in cluster if t not in drop]
            if not kept:
                continue
            k = kept[0]["path"]
            for t in cluster:
                if t in drop:
                    d = st.data.get(t["path"], {})
                    e = st.data.setdefault(k, {})
                    e["p"] = e.get("p", 0) + d.get("p", 0)
                    e["r"] = max(e.get("r", 0), d.get("r", 0))
                    e["l"] = max(e.get("l", 0), d.get("l", 0))

    def _covers_online(self):
        albums = [self.nocover.item(i).data(Qt.UserRole) for i in range(self.nocover.count())]
        if albums:
            self.win.start_batch(albums)

    def _tags_online(self):
        keys, albums = set(), []
        for t, _m in (self.res or {}).get("tags", []):
            a = self.win.local_lib.albums.get(t.get("akey") or t.get("cover"))
            if a and a["key"] not in keys:
                keys.add(a["key"]); albums.append(a)
        if albums:
            self.win.start_batch(albums)

    def _tag_open(self, it, _c):
        t = it.data(0, Qt.UserRole)
        if t:
            self.win.navigate(f"album:{t['cover']}")
            self.win.reveal_track(t)

    def _missing_relink(self):
        w, n = self.win, 0
        mapping = {}
        for i in range(self.missing.topLevelItemCount()):
            old, new = self.missing.topLevelItem(i).data(0, Qt.UserRole)
            if new:
                mapping[old] = new
        for old, new in mapping.items():
            if old in w.stats.data and new not in w.stats.data:
                w.stats.data[new] = w.stats.data.pop(old)
            n += 1
        for name in w.playlist_names():
            tr = w.playlist_tracks(name)
            if any(t["path"] in mapping for t in tr):
                w.save_playlist(name, w.tracks_from_paths([(mapping.get(t["path"], t["path"]), t["title"]) for t in tr]))
        w.stats.save()
        w.flash(tr_("{0} Dateien neu zugeordnet").format(n))
        self.run()

    def _missing_forget(self):
        w, n = self.win, 0
        for i in range(self.missing.topLevelItemCount()):
            old, new = self.missing.topLevelItem(i).data(0, Qt.UserRole)
            if not new and old in w.stats.data:
                del w.stats.data[old]; n += 1
        w.stats.save()
        w.flash(tr_("{0} Einträge vergessen (Wiedergabelisten bleiben unverändert)").format(n))
        self.run()


# ════════════════════════════════════════════════════════════════════════════
#  Updates (Release-Seite auf GitHub)
# ════════════════════════════════════════════════════════════════════════════
GITHUB_REPO = "RembrandtZ4/NeoNote-Media-Player"
RELEASES_URL = f"https://github.com/{GITHUB_REPO}/releases/latest"
UPDATE_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"


def version_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4]) or (0,)


def is_beta(v=None):
    """Testversionen tragen eine vierte Stelle ab 90 (z. B. 1.3.1.94 vor 1.3.2)."""
    t = version_tuple(v or APP_VERSION)
    return len(t) >= 4 and t[3] >= 90


def version_label(v=None):
    own = v is None or v == APP_VERSION
    v = v or APP_VERSION
    lbl = f"{v} Beta" if is_beta(v) else v
    return f"{lbl} ({APP_BUILD})" if own and APP_BUILD else lbl


def is_newer(v):
    return version_tuple(v) > version_tuple(APP_VERSION)


def real_folder(d):
    """Pfad aus dem Dokumentenportal (/run/user/…/doc/…) auf den echten Ordner zurückführen."""
    if d and "/doc/" in d and d.startswith("/run/"):
        try:
            host = os.getxattr(d, "user.document-portal.host-path").decode().rstrip("\0")
            if host and os.path.isdir(host):
                return host
        except (OSError, AttributeError):
            pass
    return d


def pick_folder(parent, title, start=""):
    d = QFileDialog.getExistingDirectory(parent, title, start)
    if not d:
        return ""
    d = real_folder(d)
    if not os.access(d, os.R_OK | os.X_OK):
        crash_note(f"Ordner nicht lesbar: {d}")
        QMessageBox.warning(parent, title, tr_(
            "Auf den Ordner „{0}“ hat NeoNote keinen Zugriff.\n\n"
            "Ist das Laufwerk eingehängt? Öffne es sonst einmal im Dateimanager und versuche es erneut.").format(d))
        return ""
    return d


def arch_package_install():
    """Linux: als Arch-Paket installiert (Arch-Zip bzw. makepkg) – dann kann der Updater die neue Zip holen."""
    return (not IS_WIN and not FLATPAK_ID and str(Path(__file__).resolve()).startswith("/usr/share/neonote/")
            and shutil.which("pacman") is not None and shutil.which("makepkg") is not None)


def arch_package_source():
    """„zip“ (Arch-Zip/makepkg) oder „aur“ – steht in /usr/share/neonote/package-source (ältere Zips: keine Datei)."""
    try:
        return (Path(__file__).resolve().parent / "package-source").read_text().strip() or "zip"
    except OSError:
        return "zip"


def linux_terminal(script):
    """Befehl für ein Terminalfenster, das „script“ (bash) ausführt – None, wenn keins gefunden wird."""
    cands = []
    if os.environ.get("TERMINAL"):
        cands.append((os.environ["TERMINAL"], "-e"))
    cands += [("konsole", "-e"), ("gnome-terminal", "--"), ("kgx", "--"), ("ptyxis", "--"),
              ("xfce4-terminal", "-x"), ("alacritty", "-e"), ("kitty", "--"), ("foot", "--"),
              ("wezterm", "start --"), ("xterm", "-e")]
    for exe, flag in cands:
        path = shutil.which(exe)
        if path:
            return [path] + flag.split() + ["bash", "-c", script]
    return None


def linux_run_update(zip_path, version):
    """Arch-Zip entpacken und install.sh in einem Terminal ausführen (makepkg fragt dort nach dem Passwort).
    Danach startet das Skript NeoNote neu."""
    import zipfile
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "neonote-update"
    target = base / version
    if target.exists():
        shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for m in z.namelist():                         # keine Pfade außerhalb des Zielordners
            dest = (target / m).resolve()
            if not str(dest).startswith(str(target.resolve()) + os.sep) and dest != target.resolve():
                raise ValueError("unsafe path in archive: " + m)
        z.extractall(target)
    inst = next(iter(sorted(target.glob("*/install.sh"))), None) or (target / "install.sh")
    if not inst.exists():
        raise FileNotFoundError("install.sh")
    inst.chmod(0o755)
    q = shlex.quote
    title = tr_("NeoNote wird auf {0} aktualisiert").format(version)
    fail = tr_("Das Update hat nicht geklappt. Enter schließt dieses Fenster.")
    ok = tr_("Fertig – NeoNote startet neu.")
    script = (f"printf '\\033]0;%s\\007' {q(title)}; echo {q(title)}; echo; cd {q(str(inst.parent))} && ./install.sh && "
              f"{{ echo; echo {q(ok)}; neonote --quit >/dev/null 2>&1; "
              f"setsid -f neonote --restart >/dev/null 2>&1; sleep 1.5; exit 0; }}; echo; read -r -p {q(fail)} _")
    cmd = linux_terminal(script)
    if not cmd:
        raise RuntimeError(tr_("Kein Terminal gefunden. Bitte von Hand ausführen: {0}").format(str(inst)))
    subprocess.Popen(cmd, start_new_session=True)


def installed_by_package():
    """Linux: über pacman/AUR oder als Flatpak installiert (dann kümmert sich die Paketverwaltung um Updates)."""
    return not IS_WIN and (bool(FLATPAK_ID) or str(Path(__file__).resolve()).startswith("/usr/"))


NOTES_SECTIONS = [  # Überschriften der Release-Texte → Abschnitt im Fenster „Was ist neu?“
    (("Neu", "New", "Neue Funktionen", "New features"), "new"),
    (("Verbessert", "Improved", "Verbesserungen", "Improvements", "Schneller", "Faster"), "improved"),
    (("Behoben", "Fixes", "Fehlerbehebungen", "Fixed", "Behobene Fehler", "Bug fixes"), "fixed"),
]


def notes_heading(line):
    """Abschnittsüberschrift im Release-Text („**Neu**“ oder „### ✨ Neue Funktionen“) → reiner Name, sonst None."""
    st = line.strip()
    m = re.fullmatch(r"\*\*([^*]+?)\*\*:?", st) or re.fullmatch(r"#{2,4}\s+(.+?)\s*#*", st)
    if not m:
        return None
    return re.sub(r"^[^\w]+", "", m.group(1)).strip() or None      # Emoji vorne weglassen


def release_notes_for_lang(body):
    """Die Release-Texte sind zweisprachig (oben Englisch, nach „---“ Deutsch): passenden Teil wählen."""
    body = (body or "").replace("\r\n", "\n")
    parts = [x.strip() for x in re.split(r"\n-{3,}\n", body) if x.strip()]
    if len(parts) >= 2:
        txt = parts[1] if LANG == "de" else parts[0]
    else:
        txt = body.strip()
    lines = txt.splitlines()
    if lines and ("English" in lines[0] and "Deutsch" in lines[0]):
        lines = lines[1:]
    # Download-Tabelle und Hinweise zum Herunterladen weglassen – im Player interessiert nur, was neu ist
    known = {h for hs, _k in NOTES_SECTIONS for h in hs}
    first = next((i for i, l in enumerate(lines) if notes_heading(l) in known), None)
    if first is None:
        first = next((i for i, l in enumerate(lines) if notes_heading(l)), None)
    if first is not None:
        lines = lines[first:]
    return "\n".join(lines).strip()


class ReleaseNotesFetch(QThread):
    """Holt die Release-Notizen einer bestimmten Version (für „Neu in dieser Version“ nach einem Update)."""
    result = Signal(dict)

    def __init__(self, version, parent=None):
        super().__init__(parent)
        self.version = version

    def run(self):
        try:
            d = UpdateCheck._api(UPDATE_API.rsplit("/", 1)[0] + f"/tags/v{self.version}")
            if d.get("body"):
                self.result.emit({"version": self.version, "notes": d["body"], "url": d.get("html_url") or RELEASES_URL})
        except Exception:
            pass


class UpdateCheck(QThread):
    """Fragt die neueste Release-Seite ab. Es werden keine Daten übertragen, nur diese eine Seite gelesen."""
    result = Signal(dict)
    failed = Signal(str)

    def __init__(self, parent=None, beta=False):
        super().__init__(parent)
        self.beta = beta

    @staticmethod
    def _api(url):
        req = urllib.request.Request(url, headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}",
                                                  "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))

    def _newest(self):
        """Stabil: die als „neueste“ markierte Release. Beta: die höchste Version unter allen Releases
        einschließlich Vorabversionen (Testversionen) – nur solche mit Versionsnummer im Tag."""
        if not self.beta:
            return self._api(UPDATE_API)
        best = None
        for d in self._api(UPDATE_API.rsplit("/", 1)[0] + "?per_page=20"):
            if d.get("draft"):
                continue
            ver = (d.get("tag_name") or "").lstrip("vV")
            if not re.match(r"^\d+(\.\d+)*$", ver):
                continue                                      # z. B. die Vorabversion „test“ (Linux-Testpaket)
            if best is None or version_tuple(ver) > version_tuple(best["tag_name"].lstrip("vV")):
                best = d
        if best is None:
            raise ValueError("no release")
        return best

    def run(self):
        try:
            d = self._newest()
            assets = {}
            for a in d.get("assets") or []:
                assets[a.get("name", "")] = {"url": a.get("browser_download_url", ""), "size": int(a.get("size") or 0),
                                             "digest": a.get("digest") or ""}
            ver = (d.get("tag_name") or "").lstrip("vV")
            if not ver:
                raise ValueError("no version")
            self.result.emit({"version": ver, "notes": d.get("body") or "", "url": d.get("html_url") or RELEASES_URL,
                              "assets": assets, "beta": bool(d.get("prerelease"))})
        except Exception as e:
            crash_note(f"Update-Prüfung über die GitHub-API fehlgeschlagen: {e!r}")
            try:                                          # z. B. API-Limit (403) oder gesperrte API: Release-Seite
                ver = self._from_release_page()
                name = f"NeoNote-Setup-{ver}.exe"
                url = f"https://github.com/{GITHUB_REPO}/releases/download/v{ver}/{name}"
                self.result.emit({"version": ver, "notes": "", "url": f"https://github.com/{GITHUB_REPO}/releases/tag/v{ver}",
                                  "assets": {name: {"url": url, "size": 0, "digest": ""}}})
            except Exception as e2:
                crash_note(f"Update-Prüfung über die Release-Seite fehlgeschlagen: {e2!r}")
                self.failed.emit(str(e2) or str(e))

    @staticmethod
    def _from_release_page():
        """github.com/…/releases/latest leitet auf …/tag/vX.Y weiter – daraus die Version lesen."""
        req = urllib.request.Request(RELEASES_URL, method="HEAD", headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"})
        with urllib.request.urlopen(req, timeout=15) as r:
            final = r.geturl()
        m = re.search(r"/releases/tag/v?([0-9][0-9A-Za-z.\-]*)$", final)
        if not m:
            raise ValueError(f"unerwartete Adresse: {final}")
        return m.group(1)


class UpdateDownload(QThread):
    """Lädt den Windows-Installer herunter und prüft Größe und – falls GitHub sie liefert – die SHA-256-Prüfsumme."""
    progress = Signal(int, int)
    done = Signal(str)
    failed = Signal(str)

    def __init__(self, url, name, size, digest):
        super().__init__()
        self.url, self.name, self.size, self.digest = url, name, size, digest

    def run(self):
        import tempfile
        try:
            if not self.url.startswith("https://github.com/") and not self.url.startswith("https://objects.githubusercontent.com/"):
                raise ValueError("unexpected download address")
            d = Path(tempfile.gettempdir()) / "NeoNote-Update"
            d.mkdir(parents=True, exist_ok=True)
            out = d / os.path.basename(self.name)
            part = out.with_suffix(out.suffix + ".part")
            h = hashlib.sha256()
            req = urllib.request.Request(self.url, headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"})
            got = 0
            with urllib.request.urlopen(req, timeout=30) as r, open(part, "wb") as f:
                total = int(r.headers.get("Content-Length") or self.size or 0)
                while True:
                    if self.isInterruptionRequested():
                        raise RuntimeError("cancelled")
                    chunk = r.read(256 * 1024)
                    if not chunk:
                        break
                    f.write(chunk); h.update(chunk); got += len(chunk)
                    self.progress.emit(got, total)
            if self.size and got != self.size:
                raise ValueError(tr_("Die Datei ist unvollständig."))
            if self.digest.startswith("sha256:") and h.hexdigest() != self.digest.split(":", 1)[1].lower():
                raise ValueError(tr_("Die Prüfsumme stimmt nicht."))
            part.replace(out)
            self.done.emit(str(out))
        except Exception as e:
            self.failed.emit(str(e))


def win_run_update(setup, restart):
    """Startet den Installer still mit Administratorrechten. Ein unsichtbarer, normaler PowerShell-Prozess
    wartet, bis er fertig ist, und startet NeoNote danach wieder – ohne Administratorrechte."""
    def q(x):
        return "'" + str(x).replace("'", "''") + "'"
    ps = f"try {{ Start-Process -FilePath {q(setup)} -ArgumentList '/S','/UPDATE' -Verb RunAs -Wait }} catch {{ }}"
    if restart:
        ps += f"; Start-Sleep -Milliseconds 600; Start-Process -FilePath {q(sys.executable)}"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))




def release_notes_sections(body):
    """Release-Text in Abschnitte zerlegen: [(art, [Punkt, …]), …] – art ist new / improved / fixed / other."""
    kinds = {h: k for hs, k in NOTES_SECTIONS for h in hs}
    out, cur = [], None
    for line in release_notes_for_lang(body).splitlines():
        st = line.strip()
        head = notes_heading(st)
        if head:
            cur = (kinds.get(head, "other"), [])
            out.append(cur)
        elif st.startswith(("- ", "* ")):
            if cur is None:
                cur = ("other", []); out.append(cur)
            cur[1].append(st[2:].strip())
        elif st and cur is not None and cur[1]:
            cur[1][-1] += " " + st                    # umbrochene Zeile gehört zum vorigen Punkt
    return [(k, items) for k, items in out if items]


def _notes_inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)


def release_notes_html(body):
    """Abschnitte „Neue Funktionen“, „Verbesserungen“, „Behobene Fehler“ als HTML mit Akzentfarbe."""
    titles = {"new": tr_("Neue Funktionen"), "improved": tr_("Verbesserungen"),
              "fixed": tr_("Behobene Fehler"), "other": tr_("Weitere Änderungen")}
    acc = T.accent.name()
    parts = []
    for kind, items in release_notes_sections(body):
        parts.append(f'<h3 style="color:{acc}; margin-top:14px; margin-bottom:4px;">{titles[kind]}'
                     f' <span style="font-weight:normal; color:gray;">({len(items)})</span></h3>')
        parts.append('<ul style="margin-left:-12px;">' +
                     "".join(f'<li style="margin-bottom:5px;">{_notes_inline(i)}</li>' for i in items) + "</ul>")
    return "".join(parts)


class CrashReportDialog(QDialog):
    """Nach einem unerwarteten Ende: Bericht zum Kopieren, Melden auf GitHub, sicheren Modus festlegen."""
    def __init__(self, parent, report, safe):
        super().__init__(parent)
        self.setWindowTitle(tr_("NeoNote wurde unerwartet beendet"))
        self.resize(640, 520)
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 14); lay.setSpacing(10)
        t = QLabel(tr_("NeoNote wurde beim letzten Mal unerwartet beendet."))
        f = t.font(); f.setPointSizeF(f.pointSizeF() + 3); f.setWeight(QFont.DemiBold); t.setFont(f)
        lay.addWidget(t)
        txt = tr_("Mit dem Bericht unten lässt sich der Fehler finden. Am einfachsten: „Bericht kopieren“ und "
                  "auf GitHub oder im Forum einfügen.")
        if safe:
            txt = tr_("NeoNote läuft deshalb jetzt im sicheren Modus: ohne Hardware-Videodecodierung, "
                      "Weichzeichner und Mediensteuerung. Beim nächsten Start ist wieder alles wie gewohnt.") + "\n\n" + txt
        hint = QLabel(txt); hint.setWordWrap(True); lay.addWidget(hint)
        box = QPlainTextEdit(report); box.setReadOnly(True)
        box.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
        lay.addWidget(box, 1)
        self.always = QCheckBox(tr_("Immer im sicheren Modus starten"))
        self.always.setChecked(parent.settings.value("system/safe_mode", False, type=bool))
        self.always.toggled.connect(lambda v: parent.settings.setValue("system/safe_mode", v))
        lay.addWidget(self.always)
        bb = QDialogButtonBox()
        copy = bb.addButton(tr_("Bericht kopieren"), QDialogButtonBox.ActionRole)
        gh = bb.addButton(tr_("Auf GitHub melden"), QDialogButtonBox.ActionRole)
        bb.addButton(tr_("Schließen"), QDialogButtonBox.RejectRole).clicked.connect(self.reject)

        def do_copy():
            QApplication.clipboard().setText(report)
            copy.setText(tr_("Kopiert ✓"))
        copy.clicked.connect(do_copy)

        def do_gh():
            QApplication.clipboard().setText(report)
            body = tr_("Bitte den Bericht hier einfügen (er ist schon in der Zwischenablage):") + "\n\n"
            q = urllib.parse.urlencode({"title": f"Absturz {APP_VERSION}", "body": body})
            QDesktopServices.openUrl(QUrl(f"https://github.com/RembrandtZ4/NeoNote-Media-Player/issues/new?{q}"))
        gh.clicked.connect(do_gh)
        lay.addWidget(bb)


class LogDialog(QDialog):
    """Protokoll live mitlesen (z. B. beim Streamen) – ohne Terminal. Neue Zeilen erscheinen von selbst.
    Eigenständiges Fenster (ohne Elternfenster): Es darf hinter den Player rutschen, statt immer obenauf zu liegen."""
    def __init__(self, parent=None):
        super().__init__(None)
        self.setWindowFlags(Qt.Window | Qt.WindowMinMaxButtonsHint | Qt.WindowCloseButtonHint)
        self.setProperty("nnNoTop", True)
        self.setWindowIcon(app_icon())
        self.setWindowTitle(tr_("NeoNote-Protokoll"))
        self.resize(760, 520)
        self.path = DATA_DIR / "crash-current.log"
        self._pos = 0
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 14); lay.setSpacing(10)
        hint = QLabel(tr_("Hier schreibt NeoNote mit, was beim Abspielen und Streamen passiert – hilfreich, um "
                          "Fehler zu finden. Neue Einträge erscheinen automatisch."))
        hint.setObjectName("hint"); hint.setWordWrap(True); lay.addWidget(hint)
        self.box = QPlainTextEdit(); self.box.setReadOnly(True)
        self.box.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.box.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
        lay.addWidget(self.box, 1)
        bb = QDialogButtonBox()
        self.copy = bb.addButton(tr_("Alles kopieren"), QDialogButtonBox.ActionRole)
        folder = bb.addButton(tr_("Ordner öffnen"), QDialogButtonBox.ActionRole)
        bb.addButton(tr_("Schließen"), QDialogButtonBox.RejectRole).clicked.connect(self.close)
        self.copy.clicked.connect(self._copy)
        folder.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(DATA_DIR))))
        lay.addWidget(bb)
        self._timer = QTimer(self, interval=1000)
        self._timer.timeout.connect(self._refresh)
        self._timer.start()
        self._refresh()

    def _refresh(self):
        try:
            with open(self.path, "rb") as f:
                f.seek(0, 2)
                size = f.tell()
                if size < self._pos:                     # Datei neu angelegt → von vorn
                    self._pos = 0
                    self.box.clear()
                if size == self._pos:
                    return
                f.seek(self._pos)
                new = f.read(size - self._pos)
        except OSError:
            if not self.box.toPlainText():
                self.box.setPlainText(tr_("Noch keine Einträge."))
            return
        cut = new.rfind(b"\n") + 1                      # nur ganze Zeilen; der Rest kommt beim nächsten Mal
        if cut == 0:
            return
        self._pos += cut
        text = new[:cut].decode("utf-8", "replace").rstrip("\n")
        sb = self.box.verticalScrollBar()
        at_end = sb.value() >= sb.maximum() - 4         # nur mitlaufen, wenn man unten ist
        if self.box.toPlainText() == tr_("Noch keine Einträge."):
            self.box.clear()
        self.box.appendPlainText(text)
        if at_end:
            sb.setValue(sb.maximum())

    def _copy(self):
        QApplication.clipboard().setText(self.box.toPlainText())
        self.copy.setText(tr_("Kopiert ✓"))
        QTimer.singleShot(2000, lambda: self.copy.setText(tr_("Alles kopieren")))

    def closeEvent(self, e):
        self._timer.stop()
        super().closeEvent(e)


class WhatsNewDialog(QDialog):
    def __init__(self, parent, info):
        super().__init__(parent)
        self.setWindowTitle(tr_("Neu in NeoNote {0}").format(info["version"]))
        self.resize(640, 560)
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 14); lay.setSpacing(8)
        head = QHBoxLayout(); head.setSpacing(12)
        ic = QLabel(); ic.setPixmap(app_icon().pixmap(40, 40)); head.addWidget(ic, 0, Qt.AlignVCenter)
        t = QLabel(tr_("Neu in NeoNote {0}").format(version_label(info["version"])))
        f = t.font(); f.setPointSizeF(f.pointSizeF() + 5); f.setWeight(QFont.DemiBold); t.setFont(f)
        head.addWidget(t, 1); lay.addLayout(head)
        tb = QTextBrowser(); tb.setOpenExternalLinks(True)
        page = release_notes_html(info.get("notes", ""))
        if page:
            tb.setHtml(page)
        else:                                          # unbekannter Aufbau: Text so zeigen, wie er ist
            tb.setMarkdown(release_notes_for_lang(info.get("notes", "")))
        lay.addWidget(tb, 1)
        if info.get("url"):
            more = QLabel(f'<a href="{html.escape(info["url"])}">{tr_("Alle Details auf GitHub")}</a>')
            more.setOpenExternalLinks(True); lay.addWidget(more)
        bb = QDialogButtonBox(QDialogButtonBox.Close); bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.Close).setText(tr_("Schließen"))
        lay.addWidget(bb)


class AboutPage(QWidget):
    """Über NeoNote: Version, Credits, verwendete Bausteine mit Versionen und Lizenzen, Datenordner."""

    def __init__(self, win, parent=None):
        super().__init__(parent)
        self.win = win
        lay = QVBoxLayout(self); lay.setContentsMargins(16, 16, 16, 12); lay.setSpacing(10)
        head = QHBoxLayout(); head.setSpacing(16)
        ic = QLabel(); ic.setPixmap(app_icon().pixmap(72, 72)); head.addWidget(ic, 0, Qt.AlignTop)
        tv = QVBoxLayout(); tv.setSpacing(2)
        t1 = QLabel(APP_TITLE); f = t1.font(); f.setPointSizeF(f.pointSizeF() + 6); f.setWeight(QFont.DemiBold); t1.setFont(f)
        t2 = QLabel(tr_("Version {0} vom {1}").format(version_label(), app_date_text())); t2.setObjectName("hint")
        t3 = QLabel(tr_("Musik und Videos im Stil des Windows Media Player 12 – für Linux und Windows."))
        t3.setWordWrap(True)
        tv.addWidget(t1); tv.addWidget(t2); tv.addSpacing(4); tv.addWidget(t3)
        head.addLayout(tv, 1); lay.addLayout(head)
        lay.addSpacing(4)
        lay.addWidget(QLabel(tr_("<b>Credits</b>")))
        url = f"https://github.com/{GITHUB_REPO}"
        cr = QLabel(tr_("Idee, Gestaltung und Tests: <b>{0}</b><br>Programmiert gemeinsam mit Claude (Anthropic)<br>"
                        "© {1} {0} · Lizenz: GPL-3.0 · <a href=\"{2}\">{3}</a>").format(
                            APP_AUTHOR, APP_DATE[:4], url, url.removeprefix("https://")))
        cr.setTextFormat(Qt.RichText); cr.setOpenExternalLinks(True); cr.setWordWrap(True)
        lay.addWidget(cr)
        th = QLabel(tr_("Danke an alle Projekte unten – ohne sie gäbe es NeoNote nicht."))
        th.setObjectName("hint"); th.setWordWrap(True); lay.addWidget(th)
        lay.addSpacing(4)
        lay.addWidget(QLabel(tr_("<b>Verwendete Bausteine</b>")))
        mpv_v, mpv_ff = mpv_versions(win)
        rows = [("Python", platform_version(), tr_("PSF-Lizenz")),
                ("Qt / PySide6", f"{qVersion()} / {_pyside_version()}", "LGPL-3.0"),
                (tr_("FFmpeg (Videos, Qt Multimedia)"), ffmpeg_version_qt() or tr_("unbekannt"), "LGPL-2.1+"),
                ("mpv / libmpv", mpv_v, "LGPL-2.1+ / GPL-2.0+")]
        if mpv_ff:
            rows.append((tr_("FFmpeg (Musik, in mpv)"), mpv_ff, "LGPL-2.1+ / GPL-2.0+"))
        rows += [("mutagen", _mod_version("mutagen", "version_string"), "GPL-2.0+"),
                 ("python-mpv", _dist_version("mpv"), "LGPL-2.1+ / GPL-2.0+")]
        rows.append(("WinRT-Anbindung (pywinrt)", "", "MIT") if IS_WIN else ("jeepney (D-Bus)", _mod_version("jeepney", "__version__"), "MIT"))
        rows.append((tr_("Albumdaten"), "MusicBrainz", "CC0"))
        rows.append((tr_("Cover"), tr_("Cover Art Archive"), tr_("je nach Bild")))
        grid = QGridLayout(); grid.setHorizontalSpacing(18); grid.setVerticalSpacing(3)
        for i, (n, v, l) in enumerate(rows):
            a = QLabel(n); b = QLabel(v); c = QLabel(l)
            b.setObjectName("hint"); c.setObjectName("hint")
            for w in (a, b, c):
                w.setTextFormat(Qt.PlainText)
            b.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(a, i, 0); grid.addWidget(b, i, 1); grid.addWidget(c, i, 2)
        grid.setColumnStretch(3, 1)
        lay.addLayout(grid)
        copy = QPushButton(tr_("Versionen kopieren")); copy.setObjectName("ghost")
        copy.setToolTip(tr_("Für Fehlermeldungen auf GitHub"))
        txt = f"{APP_NAME} {version_label()} ({APP_DATE}), {platform.system()} {platform.release()}\n" + \
              "\n".join(f"{n}: {v}" for n, v, _l in rows[:6] if v)
        copy.clicked.connect(lambda: (QApplication.clipboard().setText(txt), copy.setText(tr_("Kopiert"))))
        lay.addWidget(copy, 0, Qt.AlignLeft)
        lay.addSpacing(4)
        lay.addWidget(QLabel(tr_("<b>Deine Daten</b>")))
        brow = QHBoxLayout(); brow.setSpacing(8)
        for label, path in ((tr_("Bibliothek und Wiedergabelisten"), DATA_DIR), (tr_("Cover"), COVER_DIR.parent if IS_WIN else COVER_DIR)):
            b = QPushButton(label); b.setToolTip(str(path))
            b.clicked.connect(lambda _=False, p=path: (Path(p).mkdir(parents=True, exist_ok=True),
                                                         QDesktopServices.openUrl(QUrl.fromLocalFile(str(p)))))
            brow.addWidget(b)
        brow.addStretch(); lay.addLayout(brow)
        sp = QSettings(APP_NAME, APP_NAME).fileName()
        sl = QLabel(tr_("Einstellungen: {0}").format(sp)); sl.setObjectName("hint"); sl.setWordWrap(True)
        sl.setTextFormat(Qt.PlainText); sl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(sl)
        urow = QHBoxLayout(); urow.setSpacing(10)
        ub = QPushButton(tr_("Nach Updates suchen"))
        self.ulbl = QLabel(""); self.ulbl.setObjectName("hint"); self.ulbl.setWordWrap(True)
        ub.clicked.connect(lambda: win.check_updates(manual=True, report=self.ulbl.setText))
        urow.addWidget(ub); urow.addWidget(self.ulbl, 1); lay.addLayout(urow)
        self.beta = QCheckBox(tr_("Auch Testversionen (Beta) anbieten"))
        self.beta.setChecked(win.settings.value("update/beta", False, type=bool))
        self.beta.setToolTip(tr_("Testversionen enthalten die neuesten Funktionen und Korrekturen, bevor sie offiziell "
                                 "erscheinen – können aber noch Fehler haben."))
        self.beta.toggled.connect(lambda v: win.settings.setValue("update/beta", v))
        lay.addWidget(self.beta)
        self.whatsnew = QCheckBox(tr_("Nach einem Update zeigen, was neu ist"))
        self.whatsnew.setChecked(win.settings.value("ui/whats_new", True, type=bool))
        self.whatsnew.toggled.connect(lambda v: win.settings.setValue("ui/whats_new", v))
        lay.addWidget(self.whatsnew)
        self.safe = QCheckBox(tr_("Immer im sicheren Modus starten (ohne Hardware-Video, Weichzeichner und "
                                  "Mediensteuerung)"))
        self.safe.setChecked(win.settings.value("system/safe_mode", False, type=bool))
        self.safe.toggled.connect(lambda v: win.settings.setValue("system/safe_mode", v))
        lay.addWidget(self.safe)
        lay.addStretch()


class AboutDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.setWindowTitle(tr_("Über {0}").format(APP_NAME))
        self.setMinimumWidth(580)
        lay = QVBoxLayout(self); lay.setContentsMargins(10, 8, 10, 12)
        lay.addWidget(AboutPage(win, self))
        bb = QDialogButtonBox(QDialogButtonBox.Close); bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.Close).setText(tr_("Schließen"))
        lay.addWidget(bb)


def app_date_text():
    try:
        d = QDate.fromString(APP_DATE, "yyyy-MM-dd")
        return QLocale(QLocale.German if LANG == "de" else QLocale.English).toString(d, "d. MMMM yyyy" if LANG == "de" else "MMMM d, yyyy")
    except Exception:
        return APP_DATE


def _av_version(lib):
    try:
        lib.av_version_info.restype = ctypes.c_char_p
        v = (lib.av_version_info() or b"").decode("ascii", "replace")
        return v[1:] if re.match(r"n\d", v) else v
    except Exception:
        return ""


def ffmpeg_version_qt():
    """Version des FFmpeg, mit dem Qt Multimedia Videos abspielt."""
    try:
        import PySide6
        base = Path(PySide6.__file__).parent       # bringt PySide6 ein eigenes FFmpeg mit (Windows, pip)?
        own = sorted(base.glob("avutil-*.dll")) if IS_WIN else sorted(base.glob("Qt/lib/libavutil.so*"))
        if own:
            try:
                v = _av_version(ctypes.CDLL(str(own[0])))
            except OSError:      # lässt sich allein nicht laden (Abhängigkeiten) → Kennung in der Datei suchen
                v = ""
            return v or _av_version_in_file(own[0].parent, "avcodec-*.dll" if IS_WIN else "libavcodec.so.*")
        if IS_WIN:
            return ""
        path = None
        try:     # schon geladen (Qt-FFmpeg-Plugin)? Dann genau diese Bibliothek
            with open("/proc/self/maps", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if "/libavutil.so" in line:
                        path = line.split(None, 5)[-1].strip(); break
        except OSError:
            pass
        path = path or ctypes.util.find_library("avutil")
        return _av_version(ctypes.CDLL(path)) if path else ""
    except Exception:
        return ""


def _av_version_in_file(folder, pattern):
    import mmap
    for f in sorted(Path(folder).glob(pattern)):
        try:
            with open(f, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                m = re.search(rb"FFmpeg version n?([0-9][0-9A-Za-z.~+_-]{0,40})", mm)
                if m:
                    return m.group(1).decode("ascii", "replace")
        except (OSError, ValueError):
            pass
    return ""


def mpv_versions(win=None):
    """(mpv-Version, FFmpeg-Version in mpv) – aus der laufenden mpv-Instanz, sonst nur die API-Version."""
    be = getattr(getattr(win, "player", None), "mp", None)
    m = getattr(be, "m", None)
    if m is not None:
        try:
            mv = str(m.mpv_version or "").removeprefix("mpv ").removeprefix("v")
            fv = str(m.ffmpeg_version or "")
            if re.match(r"n\d", fv):
                fv = fv[1:]
            elif fv.startswith("N-"):        # Git-Stand von FFmpeg (z. B. in den Windows-Builds von mpv)
                fv = tr_("Entwicklungsstand {0}").format(fv)
            return mv or _mpv_version(), fv
        except Exception:
            pass
    return _mpv_version(), ""


def _dist_version(name):
    try:
        from importlib.metadata import version
        return version("python-mpv" if name == "mpv" else name)
    except Exception:
        return ""


def platform_version():
    return ".".join(map(str, sys.version_info[:3]))


def _pyside_version():
    try:
        import PySide6
        return PySide6.__version__
    except Exception:
        return ""


def _mod_version(mod, attr):
    try:
        return str(getattr(__import__(mod), attr))
    except Exception:
        return ""


def _mpv_version():
    try:
        import mpv
        v = mpv._mpv_client_api_version()
        return f"API {v[0]}.{v[1]}"
    except Exception:
        return tr_("nicht installiert")


class EqualizerDialog(QDialog):
    """Grafischer Equalizer (10 Bänder) mit Presets, Vorverstärkung und Lautstärkeangleichung."""

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.setWindowTitle(tr_("Equalizer"))
        self.setMinimumWidth(620)
        st = win.settings
        self.enabled = st.value("eq/enabled", False, type=bool)
        try:
            self.gains = [int(x) for x in json.loads(st.value("eq/gains", "[]") or "[]")] or [0] * 10
        except ValueError:
            self.gains = [0] * 10
        self.preamp = st.value("eq/preamp", 0, type=int)
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 14); lay.setSpacing(12)
        top = QHBoxLayout()
        self.c_on = QCheckBox(tr_("Equalizer aktiv")); self.c_on.setChecked(self.enabled)
        self.c_on.toggled.connect(self._changed)
        self.preset = QComboBox()
        for n in list(EQ_PRESETS) + ["Eigene Einstellung"]:
            self.preset.addItem(tr_(n + "@eq" if n == "Sprache" else n), n)
        self.preset.setCurrentIndex(max(0, self.preset.findData(st.value("eq/preset", "Neutral"))))
        self.preset.currentIndexChanged.connect(lambda _i: self._preset(self.preset.currentData()))
        top.addWidget(self.c_on); top.addStretch(); top.addWidget(QLabel(tr_("Voreinstellung"))); top.addWidget(self.preset)
        lay.addLayout(top)

        bands = QHBoxLayout(); bands.setSpacing(4)
        self.sliders, self.vals = [], []
        for i, f in enumerate(EQ_BANDS):
            col = QVBoxLayout(); col.setSpacing(4)
            val = QLabel(); val.setAlignment(Qt.AlignCenter); val.setObjectName("hint")
            sl = QSlider(Qt.Vertical); sl.setRange(-12, 12); sl.setValue(self.gains[i]); sl.setFixedHeight(170)
            sl.setTickPosition(QSlider.TicksBothSides); sl.setTickInterval(6); sl.setPageStep(3)
            sl.valueChanged.connect(self._slider)
            lab = QLabel(f"{f // 1000}k" if f >= 1000 else str(f)); lab.setAlignment(Qt.AlignCenter)
            col.addWidget(val); col.addWidget(sl, 0, Qt.AlignHCenter); col.addWidget(lab)
            bands.addLayout(col)
            self.sliders.append(sl); self.vals.append(val)
        lay.addLayout(bands)
        hz = QLabel(tr_("Hz")); hz.setObjectName("hint"); hz.setAlignment(Qt.AlignRight)
        lay.addWidget(hz)

        pre = QHBoxLayout()
        self.pre = QSlider(Qt.Horizontal); self.pre.setRange(-12, 12); self.pre.setValue(self.preamp)
        self.pre_lbl = QLabel(); self.pre_lbl.setFixedWidth(52)
        self.pre.valueChanged.connect(self._changed)
        pre.addWidget(QLabel(tr_("Vorverstärkung"))); pre.addWidget(self.pre, 1); pre.addWidget(self.pre_lbl)
        lay.addLayout(pre)
        rg = QHBoxLayout()
        self.rg = QComboBox(); self.rg.addItems([tr_("Aus"), tr_("Pro Titel"), tr_("Pro Album")])
        self.rg.setCurrentIndex(["no", "track", "album"].index(st.value("eq/replaygain", "no"))
                                if st.value("eq/replaygain", "no") in ("no", "track", "album") else 0)
        self.rg.currentIndexChanged.connect(self._changed)
        rg.addWidget(QLabel(tr_("Lautstärke angleichen (ReplayGain)"))); rg.addWidget(self.rg); rg.addStretch()
        reset = QPushButton(tr_("Zurücksetzen")); reset.setAutoDefault(False)
        reset.clicked.connect(lambda: self.preset.setCurrentIndex(self.preset.findData("Neutral")))
        rg.addWidget(reset)
        lay.addLayout(rg)
        self.info = QLabel(); self.info.setObjectName("hint"); self.info.setWordWrap(True); self.info.setTextFormat(Qt.RichText)
        lay.addWidget(self.info)
        bb = QDialogButtonBox(QDialogButtonBox.Close); bb.button(QDialogButtonBox.Close).setText(tr_("Schließen"))
        bb.rejected.connect(self.close)
        lay.addWidget(bb)
        if not win.player.mp:
            for w in (self.c_on, self.preset, self.pre, self.rg, reset, *self.sliders):
                w.setEnabled(False)
            self.info.setText(tr_("Der Equalizer braucht mpv. Unter Einstellungen → System kann NeoNote es herunterladen.")
                              if IS_WIN else
                              tr_("Der Equalizer braucht mpv. Installieren mit <code>sudo pacman -S mpv python-mpv</code> "
                              "und den Player neu starten."))
        else:
            self.info.setText(tr_("Gilt für Musik und Internetradio, nicht für Videos. ReplayGain wirkt nur bei Dateien, "
                              "die ReplayGain-Angaben enthalten (z. B. mit foobar2000, rsgain oder MusicBrainz Picard "
                              "erzeugt). Positive Werte werden automatisch vor Übersteuerung geschützt."))
        self._labels()

    def _labels(self):
        for sl, v in zip(self.sliders, self.vals):
            v.setText(f"{sl.value():+d}" if sl.value() else "0")
        self.pre_lbl.setText(tr_("{0:+d} dB").format(self.pre.value()) if self.pre.value() else tr_("0 dB"))

    def _preset(self, name):
        if name in EQ_PRESETS:
            for sl, g in zip(self.sliders, EQ_PRESETS[name]):
                sl.blockSignals(True); sl.setValue(g); sl.blockSignals(False)
            if name != "Neutral" and not self.c_on.isChecked():
                self.c_on.blockSignals(True); self.c_on.setChecked(True); self.c_on.blockSignals(False)
        self._changed()

    def _slider(self, _v):
        gains = [sl.value() for sl in self.sliders]
        match = next((n for n, g in EQ_PRESETS.items() if g == gains), "Eigene Einstellung")
        self.preset.blockSignals(True); self.preset.setCurrentIndex(self.preset.findData(match)); self.preset.blockSignals(False)
        if not self.c_on.isChecked():
            self.c_on.blockSignals(True); self.c_on.setChecked(True); self.c_on.blockSignals(False)
        self._changed()

    def _changed(self, *_):
        st = self.win.settings
        st.setValue("eq/enabled", self.c_on.isChecked())
        st.setValue("eq/gains", json.dumps([sl.value() for sl in self.sliders]))
        st.setValue("eq/preamp", self.pre.value())
        st.setValue("eq/preset", self.preset.currentData())
        st.setValue("eq/replaygain", ["no", "track", "album"][self.rg.currentIndex()])
        self._labels()
        self.win.apply_audio_settings()


# ════════════════════════════════════════════════════════════════════════════
#  Bibliothek & Statistik
# ════════════════════════════════════════════════════════════════════════════
_NET_FS = {"cifs", "smb3", "smbfs", "nfs", "nfs4", "fuse.sshfs", "fuse.gvfsd-fuse", "fuse.rclone", "davfs",
           "fuse.davfs2", "afs", "ceph", "glusterfs", "fuse.glusterfs", "9p", "fuse.smbnetfs", "fuse.curlftpfs"}


def is_network_path(path):
    """Liegt der Ordner auf einem Netzlaufwerk (NAS, Samba, NFS …)? Dort meldet Linux Änderungen nicht von selbst."""
    try:
        if IS_WIN:
            if str(path).startswith(("\\\\", "//")):
                return True
            drive = os.path.splitdrive(os.path.abspath(path))[0]
            return bool(drive) and ctypes.windll.kernel32.GetDriveTypeW(drive + "\\") == 4    # DRIVE_REMOTE
        real = os.path.realpath(path)
        if "/gvfs/" in real:
            return True
        best, fs = "", ""
        with open("/proc/mounts", encoding="utf-8", errors="replace") as f:
            for line in f:
                parts = line.split()
                if len(parts) < 3:
                    continue
                mp = parts[1].replace("\\040", " ")
                if (real == mp or real.startswith(mp.rstrip("/") + "/")) and len(mp) > len(best):
                    best, fs = mp, parts[2]
        return fs in _NET_FS
    except Exception:
        return False


class Scanner(QThread):
    progress = Signal(int, int)
    finished_scan = Signal(list)
    dirs_found = Signal(list)

    def __init__(self, folders, parent=None, extra=(), known=None):
        super().__init__(parent)
        self.folders = folders
        self.extra = list(extra)
        self.known = known or {}
        self.changed = 0
        self.unreachable = []                   # Musikordner, die gerade nicht erreichbar sind (NAS aus, Platte ab)

    def _walk(self, folder, files, dirs):
        """Ordner rekursiv durchgehen. os.scandir liefert unter Windows Größe und Änderungszeit gleich mit –
        bei tausenden Dateien spart das einen Großteil der Zeit beim Prüfen auf Änderungen."""
        try:                                        # Musikordner selbst nicht lesbar: nicht erreichbar
            with os.scandir(folder) as it0:
                empty = next(it0, None) is None
        except OSError:
            return False
        stack = [folder]
        n = 0
        seen = self.__dict__.setdefault("_seen_dirs", set())
        while stack:
            d = stack.pop()
            try:                                    # Ordner-Verknüpfungen (Symlinks) nur einmal – sonst Endlosschleife
                real = os.path.realpath(d)
            except OSError:
                continue
            if real in seen:
                continue
            seen.add(real)
            dirs.append(d)
            try:
                it = os.scandir(d)
            except OSError:
                continue
            with it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=True):
                            stack.append(e.path)
                        elif os.path.splitext(e.name)[1].lower() in AUDIO_EXT:
                            st = e.stat()
                            files[e.path] = (st.st_mtime, st.st_size)
                    except OSError:
                        continue
            n += 1
            if n % 50 == 0:
                time.sleep(0)                   # Oberfläche nicht ausbremsen
        return not empty

    def _known_under(self, folder):
        base = os.path.normcase(os.path.join(folder, ""))
        return {p: t for p, t in self.known.items() if os.path.normcase(p).startswith(base)}

    def run(self):
        found, dirs, kept = {}, [], {}
        for folder in self.folders:
            before = len(found)
            if not self._walk(folder, found, dirs) and len(found) == before:
                # Nicht erreichbar oder leer (z. B. NAS aus, Freigabe nicht eingehängt): bisherige Titel behalten,
                # statt sie aus der Bibliothek zu werfen. Wirklich gelöschte Musik verschwindet beim nächsten Einlesen,
                # sobald der Ordner wieder etwas enthält – oder wenn er aus der Liste genommen wird.
                old = self._known_under(folder)
                if old:
                    kept.update(old)
                    self.unreachable.append(folder)
        self.dirs_found.emit(dirs)
        for f in self.extra:
            if f not in found:
                try:
                    st = os.stat(f)
                    found[f] = (st.st_mtime, st.st_size)
                except OSError:
                    pass
        files = sorted(found)
        tracks, attempts, have = [], defaultdict(int), set()
        for i, p in enumerate(files):
            if self.isInterruptionRequested():
                return
            mtime, size = found[p]
            old = self.known.get(p)
            if old and old.get("mtime") == mtime and old.get("size") == size:
                tracks.append(old)              # unverändert – Tags nicht neu lesen
                continue
            try:
                stt = os.stat(p)
            except OSError:
                continue
            self.changed += 1
            t = read_track(p)
            if t:
                t["mtime"] = stt.st_mtime
                k = t["cover"]
                if k not in have:
                    if (cover_path(k)).exists():
                        have.add(k)
                    elif attempts[k] < 3:
                        attempts[k] += 1
                        if save_cover(p, k):
                            have.add(k)
                tracks.append(t)
            if i % 20 == 0:
                self.progress.emit(i, len(files))
        for p, t in kept.items():
            if p not in found:
                tracks.append(t)
        self.changed += len(set(self.known) - set(files) - set(kept))
        self.progress.emit(len(files), len(files))
        self.finished_scan.emit(tracks)


class Library:
    def __init__(self):
        self.tracks, self.albums = [], OrderedDict()
        self.outdated = False
        self.overrides = read_json_file(OVERRIDES_FILE, {})
        if not isinstance(self.overrides, dict):
            self.overrides = {}
        try:
            self.hidden = set(read_json_file(HIDDEN_FILE, []))
        except TypeError:
            self.hidden = set()

    def save_hidden(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(HIDDEN_FILE, json.dumps(sorted(self.hidden), ensure_ascii=False))

    def save_overrides(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(OVERRIDES_FILE, json.dumps(self.overrides, ensure_ascii=False))

    CACHE_FILE = DATA_DIR / "library.cache"
    CACHE_VER = 1

    def _cache_key(self):
        """Schnellstart-Cache gilt nur, solange Bibliothek, Bearbeitungen und Ausgeblendete unverändert sind."""
        def sig(f):
            try:
                st = os.stat(f)
                return (st.st_size, st.st_mtime_ns)
            except OSError:
                return None
        return (self.CACHE_VER, LIB_VERSION, VARIOUS, APP_VERSION, sig(LIB_FILE), sig(OVERRIDES_FILE), sig(HIDDEN_FILE))

    def _load_cache(self):
        import marshal
        import gc
        gc_on = gc.isenabled()
        gc.disable()                      # zehntausende neue Objekte: die Speicherbereinigung dabei nicht ständig anwerfen
        try:
            return self._load_cache_inner(marshal)
        finally:
            if gc_on:
                gc.enable()

    def _load_cache_inner(self, marshal):
        try:
            c = marshal.loads(self.CACHE_FILE.read_bytes())    # loads(Bytes) ist um ein Vielfaches schneller als load(Datei)
            if c.get("key") != list(self._cache_key()):
                return False
            tracks = c["tracks"]
            albums = OrderedDict()
            for key, meta, idx in c["albums"]:
                a = dict(meta); a["tracks"] = [tracks[i] for i in idx]
                albums[key] = a
            self.tracks, self.albums = tracks, albums
            return True
        except Exception:
            return False

    def _save_cache(self):
        import marshal
        try:
            pos = {id(t): i for i, t in enumerate(self.tracks)}
            albums = [(k, {kk: vv for kk, vv in a.items() if kk != "tracks"}, [pos[id(t)] for t in a["tracks"]])
                      for k, a in self.albums.items()]
            blob = marshal.dumps({"key": list(self._cache_key()), "tracks": self.tracks, "albums": albums})
            tmp = self.CACHE_FILE.with_suffix(".tmp")
            tmp.write_bytes(blob)
            os.replace(tmp, self.CACHE_FILE)
        except Exception:
            pass

    def load(self):
        # Schnellstart: fertig sortierte Bibliothek (Alben, Sampler, Editionen) aus dem Cache – spart das
        # Einlesen der JSON-Datei und das Neuberechnen bei jedem Start
        if self._load_cache():
            return
        data = read_json_file(LIB_FILE, {"version": LIB_VERSION, "tracks": []})
        if isinstance(data, list) or data.get("version") != LIB_VERSION:
            self.outdated = True
            data = {"tracks": data if isinstance(data, list) else data.get("tracks", [])}
        self.set_tracks(data["tracks"])
        if not self.outdated and self.tracks:
            self._save_cache()

    def save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(LIB_FILE, json.dumps({"version": LIB_VERSION, "tracks": self.tracks}, ensure_ascii=False))
        if type(self) is Library and self.tracks:
            self._save_cache()

    def set_tracks(self, tracks):
        if self.hidden:                                  # in „Bibliothek prüfen“ ausgeblendete Doppelte
            tracks = [t for t in tracks if t["path"] not in self.hidden]
        self.tracks = tracks
        albums = {}
        for t in tracks:
            if t["path"] in self.overrides:
                t.update(self.overrides[t["path"]])
                if "albumartist" in self.overrides[t["path"]]:
                    t["aa_manual"] = True
        self._detect_compilations(tracks)
        for t in tracks:
            if not t.get("stream") and not t.get("remote"):
                t["cover"] = album_key(t.get("albumartist") or t["artist"], t["album"])
            t["akey"] = t["cover"]
            a = albums.setdefault(t["cover"], {"key": t["cover"], "title": t["album"], "artist": t["albumartist"],
                                               "year": t.get("year", ""), "genre": t.get("genre", ""), "tracks": []})
            a["tracks"].append(t)
            if not a["year"] and t.get("year"):
                a["year"] = t["year"]
        albums = self._split_editions(albums)
        for a in albums.values():
            a["tracks"].sort(key=lambda t: (t.get("disc", 1), t.get("track", 0), t["title"].lower()))
        self.albums = OrderedDict(sorted(albums.items(), key=lambda kv: (
            sort_name(kv[1]["artist"]), kv[1]["year"] or "9999", kv[1]["title"].lower())))

    @staticmethod
    def _detect_compilations(tracks):
        """Sampler ohne Albuminterpreten erkennen: gleicher Albumtitel im selben Ordner, mindestens drei
        verschiedene Interpreten → als ein Album unter „Verschiedene Interpreten“ (nur in der Bibliothek)."""
        groups = defaultdict(list)
        for t in tracks:
            if t.get("stream") or t.get("remote") or t.get("aa_manual"):
                continue
            auto = t.get("aa_auto", t.get("albumartist") == t.get("artist")) or t.get("aa_va")
            if auto and t.get("album") and t["album"] != "Unbekanntes Album":
                groups[(os.path.dirname(t["path"]), t["album"].casefold())].append(t)
        for ts in groups.values():
            if len({t["artist"].casefold() for t in ts}) >= 3:
                for t in ts:
                    t["albumartist"] = VARIOUS
                    t["aa_va"] = True
            else:
                for t in ts:
                    if t.pop("aa_va", None):
                        t["albumartist"] = t["artist"]

    @staticmethod
    def _split_editions(albums):
        """Liegt dasselbe Album mehrfach vor (z. B. einmal als FLAC, einmal als MP3 in eigenen Ordnern), zeigt
        NeoNote es wie WMP12 als getrennte Alben. Ein Album, das nur auf mehrere Ordner verteilt ist (CD1/CD2),
        bleibt zusammen: getrennt wird nur, wenn derselbe Titel (CD, Nr., Name) doppelt vorkommt."""
        out = {}
        for key, a in albums.items():
            tracks = a["tracks"]
            if len(tracks) < 2 or tracks[0].get("remote") or tracks[0].get("stream"):
                out[key] = a
                continue
            seen, dup = set(), False
            for t in tracks:
                sig = (t.get("disc", 1), t.get("track", 0), t["title"].strip().lower())
                if sig in seen:
                    dup = True
                    break
                seen.add(sig)
            dirs = OrderedDict()
            for t in tracks:
                dirs.setdefault(os.path.dirname(t["path"]), []).append(t)
            if not dup or len(dirs) < 2:
                out[key] = a
                continue
            # Ordner mit gleichem Elternordner + „CD1“/„Disc 2“ … gehören zusammen; sonst je Ordner eine Ausgabe
            groups = OrderedDict()
            for d, ts in dirs.items():
                base = d
                if re.fullmatch(r"(?i)(cd|disc|disk)\s*\d+", os.path.basename(d) or ""):
                    base = os.path.dirname(d)
                groups.setdefault(base, []).extend(ts)
            if len(groups) < 2:
                out[key] = a
                continue
            # die Ausgabe mit der besten Qualität behält den ursprünglichen Schlüssel
            order = sorted(groups.values(), key=lambda ts: -sum((t.get("bitrate") or 0) for t in ts) / max(1, len(ts)))
            for i, ts in enumerate(order):
                k = key if i == 0 else f"{key}~{i + 1}"
                types = sorted({(t.get("type") or os.path.splitext(t["path"])[1][1:]).upper() for t in ts if t.get("type") or t["path"]})
                b = dict(a, key=k, tracks=ts, edition=" / ".join(x for x in types if x))
                for t in ts:
                    t["akey"] = k
                out[k] = b
        return out

    def group_albums(self, field):
        groups = defaultdict(list)
        for a in self.albums.values():
            groups[a[field]].append(a)
        return OrderedDict(sorted(groups.items(), key=lambda kv: sort_name(kv[0])))


class JellyfinLibrary(Library):
    """Die Jellyfin-Musik als zweite Bibliothek – zwischengespeichert, damit sie sofort (auch offline) da ist."""

    def __init__(self):
        self.tracks, self.albums = [], OrderedDict()
        self.outdated = False
        self.overrides, self.hidden = {}, set()
        self.playlists = []
        self.offline = {}

    def load(self):
        d = read_json_file(JF_CACHE_FILE, {})
        if not isinstance(d, dict):
            d = {}
        self.playlists = d.get("playlists", [])
        self.offline = d.get("offline", {})
        self.set_tracks(d.get("tracks", []))

    def save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(JF_CACHE_FILE, json.dumps({"tracks": self.tracks, "playlists": self.playlists,
                                                     "offline": self.offline}, ensure_ascii=False))

    def clear(self):
        self.set_tracks([]); self.playlists = []
        try:
            JF_CACHE_FILE.unlink()
        except OSError:
            pass

    def by_id(self):
        return {t["jf_id"]: t for t in self.tracks}

    def offline_path(self, t):
        p = self.offline.get(t.get("jf_id", ""))
        return p if p and os.path.exists(p) else None


class Stats:
    """Bewertungen und Wiedergabeanzahl, gespeichert pro Dateipfad."""

    def __init__(self):
        self.data = read_json_file(STATS_FILE, {})
        if not isinstance(self.data, dict):
            self.data = {}
        self._timer = QTimer(singleShot=True, interval=1500)
        self._timer.timeout.connect(self.save)

    def rating(self, path):
        return self.data.get(path, {}).get("r", 0)

    def has_rating(self, path):
        """Auch „bewusst ohne Sterne“ (0) zählt – dann keine Sterne aus den Dateien übernehmen."""
        return "r" in self.data.get(path, {})

    def plays(self, path):
        return self.data.get(path, {}).get("p", 0)

    def set_rating(self, path, r):
        self.data.setdefault(path, {})["r"] = r
        self._timer.start()

    def add_play(self, path):
        d = self.data.setdefault(path, {})
        d["p"] = d.get("p", 0) + 1
        d["l"] = int(time.time())
        self._timer.start()

    def last(self, path):
        return self.data.get(path, {}).get("l", 0)

    def resume(self, path):
        """Gemerkte Stelle (ms) eines langen Videos oder Hörbuchs, sonst 0."""
        return self.data.get(path, {}).get("res", 0)

    def set_resume(self, path, ms):
        d = self.data.get(path)
        if ms:
            self.data.setdefault(path, {})["res"] = int(ms)
        elif d and "res" in d:
            del d["res"]
        else:
            return
        self._timer.start()

    def save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        atomic_write_text(STATS_FILE, json.dumps(self.data))


# ════════════════════════════════════════════════════════════════════════════
#  Cover-Cache
# ════════════════════════════════════════════════════════════════════════════
def load_cover_image(key, size):
    """Cover als quadratisches QImage in Zielgröße laden (thread-sicher).
    Der JPEG-Decoder verkleinert schon beim Entpacken – viel schneller als erst groß laden und dann skalieren."""
    path = cover_path(key)
    if not key or not path.exists():
        return None
    r = QImageReader(str(path))
    r.setAutoTransform(True)
    src = r.size()
    if src.isValid() and src.width() > 0 and src.height() > 0:
        k = size / min(src.width(), src.height())
        if k < 1:
            r.setScaledSize(QSize(max(size, round(src.width() * k)), max(size, round(src.height() * k))))
    img = r.read()
    if img.isNull():
        return None
    if img.width() != size or img.height() != size:
        img = img.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        if img.width() != size or img.height() != size:
            img = img.copy((img.width() - size) // 2, (img.height() - size) // 2, size, size)
    return img.convertToFormat(QImage.Format_ARGB32_Premultiplied)


class CoverLoader(QThread):
    """Lädt Cover im Hintergrund. Was gerade sichtbar ist, kommt zuerst dran."""
    loaded = Signal(str, int, QImage)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._q, self._pending = deque(), set()
        self._cv = threading.Condition()
        self._stop = False

    def want(self, key, size, urgent=True):
        ck = (key, size)
        with self._cv:
            if ck in self._pending:
                if urgent and self._q and self._q[0] != ck:
                    try:
                        self._q.remove(ck)
                    except ValueError:
                        return
                    self._q.appendleft(ck)
                return
            self._pending.add(ck)
            (self._q.appendleft if urgent else self._q.append)(ck)
            self._cv.notify()
        if not self.isRunning():
            self.start(QThread.LowPriority)

    def drop_background(self):
        with self._cv:
            self._q.clear(); self._pending.clear()

    def stop(self):
        with self._cv:
            self._stop = True; self._cv.notify()
        self.wait(2000)

    def run(self):
        while True:
            with self._cv:
                while not self._q and not self._stop:
                    self._cv.wait()
                if self._stop:
                    return
                ck = self._q.popleft()
            try:
                img = load_cover_image(*ck)
            except Exception:
                img = None
            with self._cv:
                if ck not in self._pending:          # zwischendurch verworfen (Cache geleert)
                    continue
                self._pending.discard(ck)
            self.loaded.emit(ck[0], ck[1], img if img is not None else QImage())


class CoverCache:
    BUDGET = 192 * 1024 * 1024          # Bytes für fertig skalierte Cover

    def __init__(self, limit=None):
        self._ph_keys = set()           # Einträge, die nur einen Platzhalter enthalten
        self.cache = OrderedDict()
        self.bytes = 0
        self.gen = 0                    # steigt bei clear(); daran erkennen abgeleitete Caches veraltete Bilder
        self.loader = None
        self.on_loaded = []             # Rückrufe, wenn ein Cover im Hintergrund fertig wurde
        self._missing = set()
        self.sync_mode = False          # True: sofort laden (z. B. hinter dem Ladebildschirm)

    def _put(self, ck, pm):
        old = self.cache.pop(ck, None)
        if old is not None:
            self.bytes -= old.width() * old.height() * 4
        self.cache[ck] = pm
        self.bytes += pm.width() * pm.height() * 4
        while self.bytes > self.BUDGET and len(self.cache) > 1:
            _k, v = self.cache.popitem(last=False)
            self.bytes -= v.width() * v.height() * 4

    def get(self, key, size):
        ck = (key, size)
        if ck in self.cache:
            self.cache.move_to_end(ck)
            return self.cache[ck]
        img = load_cover_image(key, size) if key else None
        if img is None:
            if key and key.startswith("jf-") and JF_FETCHER is not None:
                JF_FETCHER.want(key)                      # wird nachgeladen; Platzhalter nicht merken
                return self.placeholder(size)
            pm = self.placeholder(size)
            self._ph_keys.add(ck)
        else:
            pm = QPixmap.fromImage(img)
        self._put(ck, pm)
        return pm

    def peek(self, key, size, urgent=True):
        """Wie get(), lädt aber nicht im Vordergrund: None = wird gerade geladen."""
        ck = (key, size)
        if ck in self.cache:
            self.cache.move_to_end(ck)
            return self.cache[ck]
        if not key or key in self._missing or self.loader is None or self.sync_mode:
            return self.get(key, size)
        if key.startswith("jf-") and not (cover_path(key)).exists():
            return self.get(key, size)
        self.loader.want(key, size, urgent)
        return None

    def prefetch(self, keys, size):
        if self.loader is None:
            return
        for k in keys:
            if k and k not in self._missing and (k, size) not in self.cache:
                self.loader.want(k, size, urgent=False)

    def _loaded(self, key, size, img):
        if img.isNull():
            if key.startswith("jf-") and JF_FETCHER is not None:
                JF_FETCHER.want(key)
                return
            self._missing.add(key)
            pm = self.placeholder(size)
            self._ph_keys.add((key, size))
        else:
            pm = QPixmap.fromImage(img)
        self._put((key, size), pm)
        for cb in self.on_loaded:
            cb(key)

    def attach_loader(self, parent):
        self.loader = CoverLoader(parent)
        self.loader.loaded.connect(self._loaded)

    def forget(self, key):
        for ck in [k for k in self.cache if k[0] == key]:
            v = self.cache.pop(ck)
            self.bytes -= v.width() * v.height() * 4
        self._missing.discard(key)
        self.gen += 1

    def clear_placeholders(self):
        """Nach einem Farbwechsel: nur die Platzhalter (Neon-Note in der Akzentfarbe) verwerfen – echte Cover
        bleiben im Speicher und müssen nicht neu von der Platte gelesen werden."""
        for ck in self._ph_keys:
            v = self.cache.pop(ck, None)
            if v is not None:
                self.bytes -= v.width() * v.height() * 4
        self._ph_keys.clear()
        self.gen += 1

    def clear(self):
        self.cache.clear(); self.bytes = 0; self._missing.clear(); self._ph_keys.clear()
        self.gen += 1
        if self.loader is not None:
            self.loader.drop_background()

    _ph_cache = {}

    @staticmethod
    def _note_shape(s, ox=0.0, oy=0.0, k=1.0):
        """Umriss einer Doppelnote (♫) als eine zusammenhängende Fläche."""
        def P(x, y):
            return QPointF(ox + x * s * k, oy + y * s * k)
        shape = QPainterPath()
        for cx, cy in ((33, 74), (67, 66)):                      # Notenköpfe, leicht schräg
            e = QPainterPath()
            e.addEllipse(QPointF(0, 0), 13 * s * k, 9 * s * k)
            tf = QTransform().translate(P(cx, cy).x(), P(cx, cy).y()).rotate(-24)
            shape.addPath(tf.map(e))
        shape.addRect(QRectF(P(42.5, 30), P(47, 72)))          # Hälse
        shape.addRect(QRectF(P(76.5, 22), P(81, 64)))
        shape.addPolygon(QPolygonF([P(42.5, 29), P(81, 20), P(81, 31), P(42.5, 40)]))   # Balken
        shape.setFillRule(Qt.WindingFill)
        outline = shape.simplified()
        inner = QPainterPath(P(46, 34.5)); inner.lineTo(P(77.5, 27))                # zweiter Balken
        return outline, inner

    @staticmethod
    def _neon(p, paths, color, s, strength=1.0):
        """Zeichnet Pfade als leuchtende Neonröhre: weicher Schein, farbige Röhre, heller Kern."""
        for w, a in ((11.0, 0.05), (7.5, 0.09), (5.0, 0.15), (3.2, 0.26)):
            c = QColor(color); c.setAlphaF(a * strength)
            pen = QPen(c, max(1.0, w * s)); pen.setJoinStyle(Qt.RoundJoin); pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            for path in paths:
                p.drawPath(path)
        c = QColor(color); c.setAlphaF(min(1.0, 0.95 * strength))
        pen = QPen(c, max(0.8, 1.7 * s)); pen.setJoinStyle(Qt.RoundJoin); pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        for path in paths:
            p.drawPath(path)
        core = mix(color, QColor("white"), 0.65); core.setAlphaF(min(1.0, 0.9 * strength))
        pen = QPen(core, max(0.5, 0.6 * s)); pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        for path in paths:
            p.drawPath(path)

    @classmethod
    def placeholder(cls, size):
        """Platzhalter-Cover: Doppelnote als Neonröhre in der Akzentfarbe."""
        ck = (size, T.accent.name())
        if ck in cls._ph_cache:
            return cls._ph_cache[ck]
        acc = QColor(T.accent)
        pm = QPixmap(size, size)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        bg = QRadialGradient(QPointF(size * 0.45, size * 0.55), size * 0.85)
        bg.setColorAt(0, mix(QColor("#05070b"), acc, 0.16))
        bg.setColorAt(0.6, QColor("#06080c"))
        bg.setColorAt(1, QColor("#020304"))
        p.fillRect(0, 0, size, size, bg)
        s = size / 100.0
        # kleine, unscharfe Note oben rechts (Tiefe)
        o2, i2 = cls._note_shape(s, ox=69 * s, oy=-5 * s, k=0.34)
        cls._neon(p, [o2, i2], acc, s * 0.6, strength=0.45)
        # Hauptnote mit leichtem 3D-Versatz
        o, i = cls._note_shape(s, ox=-2 * s, oy=4 * s, k=0.98)
        depth = o.translated(2.6 * s, 2.0 * s)
        dc = QColor(acc); dc.setAlphaF(0.35)
        p.setPen(QPen(dc, max(0.8, 1.2 * s))); p.drawPath(depth)
        cls._neon(p, [o, i], acc, s)
        p.end()
        cls._ph_cache[ck] = pm
        if len(cls._ph_cache) > 40:
            cls._ph_cache.pop(next(iter(cls._ph_cache)))
        return pm


# ════════════════════════════════════════════════════════════════════════════
#  Icons
# ════════════════════════════════════════════════════════════════════════════
def make_icon(name, size=20, color=None):
    scale = 3
    pm = QPixmap(size * scale, size * scale)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(scale, scale)
    c = QColor(color) if color else QColor(T.fg)
    s = float(size)
    pen = QPen(c, 1.6); pen.setCapStyle(Qt.RoundCap); pen.setJoinStyle(Qt.RoundJoin)

    def P(x, y):
        return QPointF(x * s, y * s)

    def fill_poly(*pts):
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawPolygon(QPolygonF([P(*pt) for pt in pts]))

    def head(tip, dx):
        fill_poly(tip, (tip[0] - dx, tip[1] - abs(dx) * .6), (tip[0] - dx, tip[1] + abs(dx) * .6))

    if name == "play":
        fill_poly((.32, .2), (.82, .5), (.32, .8))
    elif name == "pause":
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawRect(QRectF(.27 * s, .22 * s, .15 * s, .56 * s)); p.drawRect(QRectF(.58 * s, .22 * s, .15 * s, .56 * s))
    elif name == "stop":
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawRect(QRectF(.29 * s, .29 * s, .42 * s, .42 * s))
    elif name == "prev":
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawRect(QRectF(.2 * s, .3 * s, .07 * s, .4 * s))
        fill_poly((.52, .3), (.29, .5), (.52, .7)); fill_poly((.78, .3), (.55, .5), (.78, .7))
    elif name == "next":
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawRect(QRectF(.73 * s, .3 * s, .07 * s, .4 * s))
        fill_poly((.48, .3), (.71, .5), (.48, .7)); fill_poly((.22, .3), (.45, .5), (.22, .7))
    elif name == "shuffle":
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        a = QPainterPath(P(.12, .32)); a.cubicTo(P(.45, .32), P(.45, .68), P(.78, .68))
        b = QPainterPath(P(.12, .68)); b.cubicTo(P(.45, .68), P(.45, .32), P(.78, .32))
        p.drawPath(a); p.drawPath(b); head((.9, .32), .12); head((.9, .68), .12)
    elif name in ("repeat", "repeat1"):
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        a = QPainterPath(P(.72, .3)); a.lineTo(P(.25, .3)); a.quadTo(P(.12, .3), P(.12, .45)); a.lineTo(P(.12, .52))
        b = QPainterPath(P(.28, .7)); b.lineTo(P(.75, .7)); b.quadTo(P(.88, .7), P(.88, .55)); b.lineTo(P(.88, .48))
        p.drawPath(a); p.drawPath(b); head((.82, .3), .11); head((.18, .7), -.11)
        if name == "repeat1":
            f = QFont(); f.setPixelSize(int(s * .34)); f.setBold(True)
            p.setFont(f); p.setPen(c); p.drawText(QRectF(0, .33 * s, s, .34 * s), Qt.AlignCenter, "1")
    elif name in ("eye", "eye_off"):
        # Auge (Passwort zeigen) bzw. durchgestrichenes Auge (verbergen)
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        path = QPainterPath(P(.08, .5))
        path.quadTo(P(.5, .12), P(.92, .5)); path.quadTo(P(.5, .88), P(.08, .5))
        p.drawPath(path)
        p.setBrush(c); p.drawEllipse(QRectF(.38 * s, .38 * s, .24 * s, .24 * s))
        if name == "eye_off":
            p.setBrush(Qt.NoBrush); p.drawLine(P(.16, .84), P(.84, .16))
    elif name in ("volume", "mute", "vol1", "vol2", "vol3"):
        # Lautsprecher mit 1–3 Schallbögen je nach Lautstärke, „mute“: durchgestrichen (stumm oder 0 %)
        fill_poly((.10, .38), (.26, .38), (.46, .2), (.46, .8), (.26, .62), (.10, .62))
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        if name == "mute":
            p.drawLine(P(.58, .36), P(.84, .64)); p.drawLine(P(.84, .36), P(.58, .64))
        else:
            n = {"vol1": 1, "vol2": 2, "vol3": 3}.get(name, 2)
            arcs = ((.38, .34, .20, .32), (.36, .22, .38, .56), (.34, .10, .56, .80))
            for x, y, w, h in arcs[:n]:
                p.drawArc(QRectF(x * s, y * s, w * s, h * s), -60 * 16, 120 * 16)
    elif name == "back":
        p.setPen(pen); p.drawLine(P(.75, .5), P(.28, .5)); p.drawLine(P(.28, .5), P(.47, .31)); p.drawLine(P(.28, .5), P(.47, .69))
    elif name == "forward":
        p.setPen(pen); p.drawLine(P(.25, .5), P(.72, .5)); p.drawLine(P(.72, .5), P(.53, .31)); p.drawLine(P(.72, .5), P(.53, .69))
    elif name == "chev_left":
        cp = QPen(c, 2.0); cp.setCapStyle(Qt.RoundCap); cp.setJoinStyle(Qt.RoundJoin); p.setPen(cp)
        p.drawPolyline(QPolygonF([P(.6, .24), P(.36, .5), P(.6, .76)]))
    elif name == "chev_right":
        cp = QPen(c, 2.0); cp.setCapStyle(Qt.RoundCap); cp.setJoinStyle(Qt.RoundJoin); p.setPen(cp)
        p.drawPolyline(QPolygonF([P(.4, .24), P(.64, .5), P(.4, .76)]))
    elif name == "library":                      # Raster + Pfeil (wie WMP12)
        p.setPen(Qt.NoPen); p.setBrush(c)
        for x, y in ((.14, .18), (.38, .18), (.14, .42)):
            p.drawRect(QRectF(x * s, y * s, .18 * s, .18 * s))
        p.drawRect(QRectF(.14 * s, .66 * s, .18 * s, .18 * s))
        lp = QPen(c, 1.6); lp.setCapStyle(Qt.RoundCap); lp.setJoinStyle(Qt.RoundJoin); p.setPen(lp)
        p.drawLine(P(.86, .58), P(.46, .58)); p.drawPolyline(QPolygonF([P(.6, .44), P(.46, .58), P(.6, .72)]))
    elif name == "nowplaying":                   # Rahmen mit Pfeil nach oben rechts
        lp = QPen(c, 1.5); lp.setJoinStyle(Qt.RoundJoin); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        p.setBrush(Qt.NoBrush)
        p.drawPolyline(QPolygonF([P(.5, .18), P(.18, .18), P(.18, .82), P(.82, .82), P(.82, .5)]))
        p.drawLine(P(.42, .58), P(.82, .18)); p.drawPolyline(QPolygonF([P(.56, .18), P(.82, .18), P(.82, .44)]))
    elif name == "replay":
        lp = QPen(c, 1.7); lp.setCapStyle(Qt.RoundCap); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(.2 * s, .2 * s, .6 * s, .6 * s), 100 * 16, 300 * 16)
        fill_poly((.42, .1), (.6, .2), (.42, .32))
    elif name == "mini":
        lp = QPen(c, 1.4); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(.14 * s, .2 * s, .72 * s, .6 * s))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawRect(QRectF(.48 * s, .52 * s, .32 * s, .22 * s))
    elif name == "eq":
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        for x, y in ((.25, .62), (.5, .36), (.75, .55)):
            p.drawLine(P(x, .16), P(x, .84))
        p.setPen(Qt.NoPen); p.setBrush(c)
        for x, y in ((.25, .62), (.5, .36), (.75, .55)):
            p.drawRoundedRect(QRectF((x - .1) * s, (y - .06) * s, .2 * s, .12 * s), 1, 1)
    elif name == "smart":                              # Blitz: intelligente Wiedergabeliste
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawPolygon(QPolygonF([P(.58, .1), P(.24, .56), P(.47, .56), P(.4, .9), P(.76, .42), P(.53, .42)]))
    elif name == "artistinfo":                         # Kreis mit „i“: Infos zum Interpreten
        lp = QPen(c, 1.5); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawEllipse(P(.5, .5), .38 * s, .38 * s)
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawEllipse(P(.5, .31), .055 * s, .055 * s)
        p.drawRoundedRect(QRectF(.455 * s, .42 * s, .09 * s, .32 * s), .04 * s, .04 * s)
    elif name == "folder":                             # Ordner
        p.setPen(Qt.NoPen); p.setBrush(c)
        pp = QPainterPath(P(.12, .3)); pp.lineTo(P(.12, .24)); pp.lineTo(P(.38, .24)); pp.lineTo(P(.46, .32))
        pp.lineTo(P(.88, .32)); pp.lineTo(P(.88, .38)); pp.lineTo(P(.12, .38)); pp.closeSubpath()
        p.drawPath(pp)
        p.drawRoundedRect(QRectF(.12 * s, .4 * s, .76 * s, .4 * s), .05 * s, .05 * s)
    elif name == "lyrics":                             # Textzeilen mit Note: Songtext
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        for y, x2 in ((.26, .66), (.44, .56), (.62, .44), (.8, .4)):
            p.drawLine(P(.12, y), P(x2, y))
        p.drawLine(P(.8, .3), P(.8, .74)); p.drawLine(P(.8, .3), P(.92, .38))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(P(.72, .76), .1 * s, .08 * s)
    elif name == "moon":
        a = QPainterPath(); a.addEllipse(P(.47, .53), .33 * s, .33 * s)
        b = QPainterPath(); b.addEllipse(P(.66, .36), .27 * s, .27 * s)
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawPath(a.subtracted(b))
    elif name == "clock":
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawEllipse(P(.5, .5), .34 * s, .34 * s)
        p.drawPolyline(QPolygonF([P(.5, .3), P(.5, .52), P(.64, .62)]))
    elif name == "person":
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawEllipse(P(.5, .32), .15 * s, .15 * s)
        pp = QPainterPath(P(.2, .84)); pp.cubicTo(P(.22, .55), P(.78, .55), P(.8, .84)); pp.closeSubpath()
        p.drawPath(pp)
    elif name == "disc":
        lp = QPen(c, 1.5); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(.16 * s, .16 * s, .68 * s, .68 * s), 2, 2)
        p.drawEllipse(P(.5, .5), .2 * s, .2 * s)
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(P(.5, .5), .05 * s, .05 * s)
    elif name == "tag":
        lp = QPen(c, 1.5); lp.setJoinStyle(Qt.RoundJoin); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawPolygon(QPolygonF([P(.18, .18), P(.52, .18), P(.84, .5), P(.5, .84), P(.18, .52)]))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(P(.34, .34), .06 * s, .06 * s)
    elif name == "note":
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.save(); p.translate(P(.36, .72)); p.rotate(-20)
        p.drawEllipse(QPointF(0, 0), .14 * s, .1 * s); p.restore()
        p.drawRect(QRectF(.44 * s, .18 * s, .07 * s, .55 * s))
        p.drawPolygon(QPolygonF([P(.44, .18), P(.76, .26), P(.76, .38), P(.51, .31)]))
    elif name == "menu":
        lp = QPen(c, 1.7); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        for y in (.3, .5, .7):
            p.drawLine(P(.2, y), P(.8, y))
    elif name in ("list", "queue"):
        lp = QPen(c, 1.6); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        for y in (.28, .5, .72):
            p.drawLine(P(.18 if name == "list" else .42, y), P(.84, y))
        if name == "queue":
            fill_poly((.14, .2), (.32, .32), (.14, .44))
    elif name == "auto":
        lp = QPen(c, 1.6); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        for y in (.3, .52):
            p.drawLine(P(.16, y), P(.56, y))
        p.drawLine(P(.16, .74), P(.44, .74))
        star = star_polygon(.74 * s, .66 * s, .17 * s)
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawPolygon(star)
    elif name == "radio":
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(.14 * s, .36 * s, .72 * s, .46 * s), 2, 2)
        p.drawLine(P(.3, .36), P(.66, .16))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(P(.64, .59), .1 * s, .1 * s)
        p.drawRect(QRectF(.24 * s, .52 * s, .18 * s, .04 * s)); p.drawRect(QRectF(.24 * s, .62 * s, .18 * s, .04 * s))
    elif name == "check":                  # Bibliothek prüfen: Klemmbrett mit Haken
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); lp.setJoinStyle(Qt.RoundJoin); p.setPen(lp)
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(.22 * s, .18 * s, .56 * s, .66 * s), 2, 2)
        p.drawLine(P(.4, .18), P(.6, .18))
        ck = QPainterPath(P(.34, .52)); ck.lineTo(P(.46, .64)); ck.lineTo(P(.67, .4)); p.drawPath(ck)
    elif name == "server":                 # Jellyfin / Server
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(.16 * s, .2 * s, .68 * s, .26 * s), 2, 2)
        p.drawRoundedRect(QRectF(.16 * s, .54 * s, .68 * s, .26 * s), 2, 2)
        p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawEllipse(P(.3, .33), .035 * s, .035 * s); p.drawEllipse(P(.3, .67), .035 * s, .035 * s)
    elif name == "cloud":
        lp = QPen(c, 1.5); lp.setCapStyle(Qt.RoundCap); p.setPen(lp); p.setBrush(Qt.NoBrush)
        cl = QPainterPath(P(.28, .72)); cl.cubicTo(P(.1, .72), P(.1, .48), P(.28, .48))
        cl.cubicTo(P(.3, .3), P(.55, .26), P(.62, .42)); cl.cubicTo(P(.82, .38), P(.92, .72), P(.72, .72))
        cl.closeSubpath(); p.drawPath(cl)
    elif name == "download":
        lp = QPen(c, 1.6); lp.setCapStyle(Qt.RoundCap); lp.setJoinStyle(Qt.RoundJoin); p.setPen(lp)
        p.drawLine(P(.5, .18), P(.5, .62))
        ar = QPainterPath(P(.32, .46)); ar.lineTo(P(.5, .64)); ar.lineTo(P(.68, .46)); p.drawPath(ar)
        p.drawLine(P(.22, .8), P(.78, .8))
    elif name == "plus":
        lp = QPen(c, 1.6); lp.setCapStyle(Qt.RoundCap); p.setPen(lp)
        p.drawLine(P(.5, .24), P(.5, .76)); p.drawLine(P(.24, .5), P(.76, .5))
    elif name in ("cast", "casting"):                     # Bildschirm mit Funkwellen: auf ein Gerät streamen
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        frame = QPainterPath(P(.14, .36)); frame.lineTo(P(.14, .24)); frame.lineTo(P(.86, .24))
        frame.lineTo(P(.86, .76)); frame.lineTo(P(.56, .76)); p.drawPath(frame)
        if name == "casting":                              # aktiv: Bildschirm gefüllt
            p.setPen(Qt.NoPen); p.setBrush(QColor(T.accent))
            p.drawRect(QRectF(.24 * s, .32 * s, .54 * s, .36 * s)); p.setPen(pen); p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(-.02 * s, .5 * s, .52 * s, .52 * s), 0, 90 * 16)
        p.drawArc(QRectF(.06 * s, .58 * s, .36 * s, .36 * s), 0, 90 * 16)
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(P(.15, .85), .05 * s, .05 * s)
    elif name in ("pin", "pinned"):                       # Stecknadel: immer im Vordergrund
        p.save(); p.translate(.5 * s, .5 * s); p.rotate(40); p.translate(-.5 * s, -.5 * s)
        p.setPen(QPen(c, 1.2)); p.setBrush(c if name == "pinned" else Qt.NoBrush)
        body = QPainterPath(P(.38, .2)); body.lineTo(P(.62, .2)); body.lineTo(P(.58, .46)); body.lineTo(P(.68, .58))
        body.lineTo(P(.32, .58)); body.lineTo(P(.42, .46)); body.closeSubpath(); p.drawPath(body)
        p.drawLine(P(.5, .58), P(.5, .84)); p.restore()
    elif name == "minimize":
        p.setPen(QPen(c, 1.2)); p.drawLine(P(.28, .5), P(.72, .5))
    elif name == "maximize":
        p.setPen(QPen(c, 1.2)); p.setBrush(Qt.NoBrush); p.drawRect(QRectF(.3 * s, .3 * s, .4 * s, .4 * s))
    elif name == "restore":
        p.setPen(QPen(c, 1.2)); p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(.28 * s, .36 * s, .34 * s, .34 * s))
        p.drawPolyline(QPolygonF([P(.38, .36), P(.38, .28), P(.72, .28), P(.72, .62), P(.62, .62)]))
    elif name == "close":
        p.setPen(QPen(c, 1.3)); p.drawLine(P(.3, .3), P(.7, .7)); p.drawLine(P(.7, .3), P(.3, .7))
    elif name == "clear":
        p.setPen(pen); p.drawLine(P(.3, .3), P(.7, .7)); p.drawLine(P(.7, .3), P(.3, .7))
    elif name == "search":
        p.setPen(pen); p.setBrush(Qt.NoBrush)
        p.drawEllipse(QRectF(.18 * s, .18 * s, .45 * s, .45 * s)); p.drawLine(P(.56, .56), P(.82, .82))
    elif name == "gear":
        gp = QPen(c, 2.2); gp.setCapStyle(Qt.FlatCap); p.setPen(gp)
        for i in range(8):
            ang = i * math.pi / 4
            p.drawLine(P(.5 + .22 * math.cos(ang), .5 + .22 * math.sin(ang)),
                       P(.5 + .37 * math.cos(ang), .5 + .37 * math.sin(ang)))
        p.setPen(QPen(c, 1.6)); p.setBrush(Qt.NoBrush)
        p.drawEllipse(P(.5, .5), .23 * s, .23 * s); p.drawEllipse(P(.5, .5), .08 * s, .08 * s)
    p.end()
    pm.setDevicePixelRatio(scale)
    return QIcon(pm)


def star_polygon(cx, cy, r):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(QPointF(cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return QPolygonF(pts)


_STAR_CACHE = {}


def draw_stars(p, rect, rating):
    """Sterne als zwischengespeichertes Bild – die Titelliste zeichnet sie bei jedem Scroll-Schritt."""
    dpr = p.device().devicePixelRatioF() if p.device() else 1.0
    key = (int(rating or 0), T.accent.rgba(), T.ov(0.28).rgba(), dpr)
    pm = _STAR_CACHE.get(key)
    if pm is None:
        if len(_STAR_CACHE) > 64:
            _STAR_CACHE.clear()
        pm = QPixmap(int(92 * dpr), int(20 * dpr)); pm.setDevicePixelRatio(dpr); pm.fill(Qt.transparent)
        q = QPainter(pm)
        _draw_stars_raw(q, QRectF(0, 0, 92, 20), rating)
        q.end()
        _STAR_CACHE[key] = pm
    p.drawPixmap(QPointF(rect.left(), rect.center().y() + 0.5 - 10), pm)


def _draw_stars_raw(p, rect, rating):
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    cy = rect.center().y() + 0.5
    for i in range(5):
        poly = star_polygon(rect.left() + 10 + i * 16, cy, 6.5)
        if i < rating:
            p.setPen(Qt.NoPen); p.setBrush(T.accent)
        else:
            p.setPen(QPen(T.ov(0.28), 1)); p.setBrush(Qt.NoBrush)
        p.drawPolygon(poly)
    p.restore()


# ════════════════════════════════════════════════════════════════════════════
#  Kleine Widgets
# ════════════════════════════════════════════════════════════════════════════
class JumpSlider(QSlider):
    seeked = Signal(int)

    def __init__(self, *a):
        super().__init__(*a)
        self.setCursor(Qt.PointingHandCursor)       # Hand wie bei Links: man kann überall hinklicken
        self.sliderReleased.connect(lambda: self.seeked.emit(self.value()))

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            opt = QStyleOptionSlider(); self.initStyleOption(opt)
            groove = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderGroove, self)
            handle = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self)
            pos = e.position().toPoint()
            if not handle.contains(pos):
                span = max(1, groove.width() - handle.width())
                v = QStyle.sliderValueFromPosition(self.minimum(), self.maximum(),
                                                   pos.x() - groove.x() - handle.width() // 2, span)
                self.setValue(v); self.sliderMoved.emit(v); self.seeked.emit(v)
        super().mousePressEvent(e)


class WaveView(QWidget):
    """Kleine Pegel-Waveform unten links (wie die WMP12-Visualisierung bei Radio ohne Cover)."""
    clicked = Signal()

    def __init__(self, w=64, h=42):
        super().__init__()
        self.setFixedSize(w, h)
        self.levels = [0.0] * 40
        self.live = False
        self.phase = 0
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(tr_("Klicken: Cover / Waveform"))

    def push(self, lv):
        if lv is None:
            if self.live:
                self.live = False; self.levels = [0.0] * len(self.levels); self.update()
            return
        self.live = True
        self.phase += 1
        prev = self.levels[-1]
        self.levels = self.levels[1:] + [prev * 0.35 + lv * 0.65]
        self.update()

    def reset(self):
        self.live = False; self.levels = [0.0] * len(self.levels); self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 4, -2, -4)
        mid = r.center().y()
        if not self.live or max(self.levels) < 0.01:
            # Ruhezustand: gestrichelte Linie wie im WMP
            pen = QPen(T.dim, 1, Qt.DashLine); pen.setDashPattern([2, 2])
            p.setPen(pen); p.drawLine(QPointF(r.left(), mid), QPointF(r.right(), mid))
            return
        n = len(self.levels)
        step = r.width() / (n - 1)
        amp = r.height() / 2
        top, bot = [], []
        for i, lv in enumerate(self.levels):
            # leichte Wellenform: Pegel moduliert eine Schwingung, damit es lebendig aussieht
            wob = 0.6 + 0.4 * math.sin((i + self.phase) * 1.9)
            a = max(0.5, lv * amp * wob)
            x = r.left() + i * step
            top.append(QPointF(x, mid - a)); bot.append(QPointF(x, mid + a))
        path = QPainterPath(top[0])
        for pt in top[1:]:
            path.lineTo(pt)
        for pt in reversed(bot):
            path.lineTo(pt)
        path.closeSubpath()
        g = QLinearGradient(r.left(), 0, r.right(), 0)
        c0 = T.acc(0.15); c1 = T.acc(0.95)
        g.setColorAt(0, c0); g.setColorAt(1, c1)
        p.setPen(Qt.NoPen); p.setBrush(g); p.drawPath(path)
        p.setPen(QPen(T.acc(0.9), 1)); p.drawLine(QPointF(r.left(), mid), QPointF(r.right(), mid))


class Splash(QWidget):
    """Ladebildschirm beim Start: Logo, Name, Version, Fortschrittsbalken und was gerade passiert."""

    def __init__(self):
        super().__init__(None, Qt.SplashScreen | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(460, 270)
        self.pct, self.shown_pct, self.text = 0, 0.0, tr_("Starte …")
        self.icon = app_icon().pixmap(84, 84)
        scr = QGuiApplication.primaryScreen().availableGeometry()
        pos = _boot_splash_pos() if IS_WIN else None
        self.move(pos if pos is not None else scr.center() - self.rect().center())   # genau über das Startbild des Starters
        self._anim = QTimer(self, interval=16); self._anim.timeout.connect(self._tick)
        self._anim.start()

    def step(self, text, pct):
        self.text, self.pct = text, max(self.pct, pct)
        self.update()
        QApplication.processEvents()

    def _tick(self):
        if abs(self.pct - self.shown_pct) > 0.2:
            self.shown_pct += (self.pct - self.shown_pct) * 0.25
            self.update()

    def finish(self, win):
        self.step(tr_("Fertig"), 100)
        self._anim.stop()
        eff = QGraphicsOpacityEffect(self); self.setGraphicsEffect(eff)
        a = QPropertyAnimation(eff, b"opacity", self); a.setDuration(220)
        a.setStartValue(1.0); a.setEndValue(0.0)
        a.finished.connect(self.close)
        self._fade = a
        a.start()

    def paintEvent(self, _e):
        t = Theme(DEFAULT_THEME)                   # immer NeoNote-Blau – wie das Startbild des Starters davor
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        bg = mix(t.bg, QColor("#000000"), 0.15) if t.dark else QColor(t.bg)
        bg.setAlphaF(0.97)
        p.setPen(QPen(t.ov(0.12), 1)); p.setBrush(bg)
        p.drawRoundedRect(r, 14, 14)
        # Neon-Schimmer hinter dem Symbol
        g = QRadialGradient(QPointF(r.center().x(), 92), 90)
        g.setColorAt(0, t.acc(0.28)); g.setColorAt(1, t.acc(0.0))
        p.setPen(Qt.NoPen); p.setBrush(g); p.drawEllipse(QPointF(r.center().x(), 92), 90, 70)
        p.drawPixmap(int(r.center().x() - 42), 36, self.icon)
        f = QFont(self.font()); f.setPointSizeF(19); f.setWeight(QFont.DemiBold)
        p.setFont(f); p.setPen(t.fg)
        p.drawText(QRectF(0, 128, self.width(), 34), Qt.AlignCenter, APP_NAME)
        f2 = QFont(self.font()); f2.setPointSizeF(9.5)
        p.setFont(f2); p.setPen(t.dim)
        p.drawText(QRectF(0, 160, self.width(), 20), Qt.AlignCenter, tr_("Media Player  ·  Version {0}").format(version_label()))
        # Fortschrittsbalken
        bar = QRectF(48, 206, self.width() - 96, 4)
        p.setBrush(t.ov(0.10)); p.drawRoundedRect(bar, 2, 2)
        done = QRectF(bar.left(), bar.top(), bar.width() * min(100, self.shown_pct) / 100, bar.height())
        if done.width() > 0:
            gl = QRectF(done).adjusted(-2, -3, 2, 3)
            p.setBrush(t.acc(0.25)); p.drawRoundedRect(gl, 4, 4)
            p.setBrush(t.accent); p.drawRoundedRect(done, 2, 2)
        p.setFont(f2); p.setPen(t.dim)
        p.drawText(QRectF(48, 220, self.width() - 96, 22), Qt.AlignLeft | Qt.AlignVCenter, self.text)
        p.drawText(QRectF(48, 220, self.width() - 96, 22), Qt.AlignRight | Qt.AlignVCenter, f"{int(round(self.shown_pct))} %")


_SPLASH = None


_START_T0 = time.perf_counter()          # für startup.log: wie lange dauert welcher Startschritt?
_START_LOG = []


def _start_mark(text):
    _START_LOG.append((time.perf_counter() - _START_T0, text))


def _process_age():
    """Sekunden seit dem Start des Prozesses (vor PyInstaller, Python und dem Laden der DLLs)."""
    try:
        if IS_WIN:
            k = ctypes.windll.kernel32
            k.GetCurrentProcess.restype = ctypes.c_void_p        # Pseudo-Handle −1 – als 64-Bit-Wert übergeben
            k.GetProcessTimes.argtypes = [ctypes.c_void_p] + [ctypes.c_void_p] * 4
            c, e, kt, ut, now = (ctypes.c_ulonglong() for _ in range(5))
            if not k.GetProcessTimes(k.GetCurrentProcess(), ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut)):
                return None
            k.GetSystemTimeAsFileTime(ctypes.byref(now))
            return (now.value - c.value) / 1e7
        with open("/proc/self/stat") as f:
            start = int(f.read().rsplit(")", 1)[1].split()[19]) / os.sysconf("SC_CLK_TCK")
        with open("/proc/uptime") as f:
            return float(f.read().split()[0]) - start
    except Exception:
        return None


_START_AGE = _process_age()               # wie lange lief der Prozess schon, als dieses Modul geladen wurde


def set_autostart(on):
    """„Beim Anmelden im Hintergrund starten“: Windows über den Run-Schlüssel, Linux über ~/.config/autostart."""
    try:
        if IS_WIN:
            import winreg
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                                    winreg.KEY_SET_VALUE) as k:
                if on:
                    exe = sys.executable if getattr(sys, "frozen", False) else f'{sys.executable}" "{os.path.abspath(__file__)}'
                    winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, f'"{exe}" --background')
                else:
                    try:
                        winreg.DeleteValue(k, APP_NAME)
                    except OSError:
                        pass
            return True
        f = Path.home() / ".config" / "autostart" / "neonote.desktop"
        if not on:
            f.unlink(missing_ok=True)
            return True
        if FLATPAK_ID:
            cmd = f"flatpak run {FLATPAK_ID} --background"
        else:
            cmd = (shutil.which("neonote") or f"{sys.executable} {os.path.abspath(__file__)}") + " --background"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("[Desktop Entry]\nType=Application\nName=NeoNote\n"
                     f"Exec={cmd}\nIcon={FLATPAK_ID or 'neonote'}\nX-GNOME-Autostart-enabled=true\n"
                     "NoDisplay=true\n", encoding="utf-8")
        return True
    except Exception as e:
        crash_note(f"Autostart: {e!r}")
        return False


def write_startup_log():
    """Dauer der Startschritte nach DATA_DIR/startup.log – hilft, langsame Starts zu finden."""
    try:
        _start_mark("Fenster bereit")
        lines, prev = [f"{APP_NAME} {version_label()} – Start am {time.strftime('%Y-%m-%d %H:%M:%S')}"], 0.0
        if _START_AGE is not None and 0 <= _START_AGE < 600:
            lines.append(f"{-_START_AGE * 1000:7.0f} ms  Programmstart (Python, Qt und mpv laden)")
        for t, text in _START_LOG:
            lines.append(f"{t * 1000:7.0f} ms  (+{(t - prev) * 1000:5.0f})  {text}")
            prev = t
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        (DATA_DIR / "startup.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    except Exception:
        pass


def splash_step(text, pct):
    _start_mark(text)
    if _SPLASH is not None:
        _SPLASH.step(text, pct)


class RootWidget(QWidget):
    """Fensterfläche: Hintergrund mit Deckkraft und runden Ecken selbst gezeichnet –
    so wirkt der Deckkraft-Regler sofort, ohne alle Stylesheets neu zu setzen."""

    def paintEvent(self, _e):
        p = QPainter(self)
        w = self.window()
        if getattr(w, "_fs", False):
            p.fillRect(self.rect(), QColor(0, 0, 0))
            return
        r = w.corner_radius() if hasattr(w, "corner_radius") else 0
        if not w.testAttribute(Qt.WA_TranslucentBackground):
            p.fillRect(self.rect(), T.bg)                 # deckendes Fenster (Windows mit Systemrahmen)
            return
        bg = T.bga()
        if not r:                                           # eckig (Windows, maximiert): schnelle Füllung
            p.fillRect(self.rect(), bg)
            return
        # Großteil ohne Kantenglättung füllen (schnell), nur die vier Ecken geglättet zeichnen
        W, H = self.width(), self.height()
        p.fillRect(QRect(r, 0, W - 2 * r, H), bg)
        p.fillRect(QRect(0, r, r, H - 2 * r), bg)
        p.fillRect(QRect(W - r, r, r, H - 2 * r), bg)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen); p.setBrush(bg)
        for cx, cy, a0 in ((r, r, 90), (W - r, r, 0), (W - r, H - r, 270), (r, H - r, 180)):
            p.drawPie(QRectF(cx - r, cy - r, 2 * r, 2 * r), a0 * 16, 90 * 16)
        p.setPen(QPen(T.ov(0.14), 1)); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), r, r)


class MouseNavFilter(QObject):
    """Daumentasten der Maus (Zurück/Vor) überall im Fenster."""

    def __init__(self, win):
        super().__init__(win)
        self.win = win

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Enter:
            # Größenpfeil vom Fensterrand zurücksetzen, sobald die Maus ins Fensterinnere wandert
            # (das Innere erbt sonst den Pfeil, weil der Rand kein „Verlassen“ meldet)
            c = getattr(self.win, "central", None)
            if c is not None and obj is not c and c.testAttribute(Qt.WA_SetCursor) \
                    and isinstance(obj, QWidget) and obj.window() is self.win:
                c.unsetCursor()
            return False
        if ev.type() == QEvent.MouseButtonPress and ev.button() in (Qt.BackButton, Qt.ForwardButton) \
                and isinstance(obj, QWidget) and obj.window() is self.win:
            w = self.win
            if ev.button() == Qt.BackButton:
                w.exit_np_mode() if w.np_mode else w.go_back()
            else:
                w.go_forward()
            return True
        return False


class SmoothScroll(QObject):
    """Weiches Scrollen mit dem Mausrad: der Bildlauf gleitet zum Ziel statt zu springen."""

    def __init__(self, view, step=None):
        super().__init__(view)
        self.view = view
        self.bar = view.verticalScrollBar()
        self.step = step
        self.target = None
        self.anim = QPropertyAnimation(self.bar, b"value", self)
        self.anim.setDuration(220)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.finished.connect(lambda: setattr(self, "target", None))
        self.bar.sliderPressed.connect(self.anim.stop)
        view.viewport().installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() != QEvent.Wheel or ev.modifiers() & (Qt.ControlModifier | Qt.ShiftModifier):
            return False
        if not ev.pixelDelta().isNull() and ev.phase() != Qt.NoScrollPhase:
            return False                     # Touchpad: liefert schon weiche Pixelschritte
        dy = ev.angleDelta().y()
        if not dy or self.bar.maximum() <= 0:
            return False
        step = self.step or max(40, self.bar.singleStep()) * 3 // 2
        base = self.target if self.anim.state() == QPropertyAnimation.Running and self.target is not None \
            else self.bar.value()
        self.target = max(self.bar.minimum(), min(self.bar.maximum(), int(base - dy / 120 * step)))
        self.anim.stop()
        self.anim.setStartValue(self.bar.value()); self.anim.setEndValue(self.target)
        self.anim.start()
        ev.accept()
        return True


class DragBar(QFrame):
    """Leiste, an der sich ein rahmenloses Fenster verschieben lässt (Doppelklick = maximieren)."""

    def __init__(self, win):
        super().__init__()
        self.win = win

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.win.frameless and self.win.windowHandle():
            self.win.windowHandle().startSystemMove()
            return
        super().mousePressEvent(e)

    def mouseDoubleClickEvent(self, e):
        if self.win.frameless and e.button() == Qt.LeftButton:
            self.win.toggle_maximize()
            return
        super().mouseDoubleClickEvent(e)


def _mpv_render_params(mpv, kwargs):
    """Parameterliste für die Render-Schnittstelle von libmpv. Ersatz für kwargs_to_render_param_array aus
    python-mpv: Dort werden die Hilfsobjekte, auf die die Liste zeigt, schon vor dem Aufruf wieder freigegeben –
    mpv liest dann Puffer, Größe und flip_y aus freigegebenem Speicher (zufällig schwarzes oder kein Bild).
    Hier bleiben sie in `keep`, solange der Aufrufer die Liste hält."""
    keep = [mpv.MpvRenderParam(k, v) for k, v in kwargs.items()] + [mpv.MpvRenderParam("invalid")]
    arr = (mpv.MpvRenderParam * len(keep))(*keep)
    return arr, keep


def mpv_render_context_create(m, api_type, **kwargs):
    import mpv
    kwargs["api_type"] = api_type
    arr, keep = _mpv_render_params(mpv, kwargs)
    buf = ctypes.cast(ctypes.create_string_buffer(ctypes.sizeof(mpv.MpvRenderCtxHandle)),
                      ctypes.POINTER(mpv.MpvRenderCtxHandle))
    rc = mpv._mpv_render_context_create(buf, m.handle, arr)
    del keep
    ctx = object.__new__(mpv.MpvRenderContext)
    object.__setattr__(ctx, "_mpv", m)
    object.__setattr__(ctx, "_handle", buf.contents)
    object.__setattr__(ctx, "_buf", buf)            # Speicher des Handles am Leben halten
    if rc is not None and isinstance(rc, int) and rc < 0:
        raise RuntimeError(f"mpv_render_context_create: {rc}")
    return ctx


def mpv_render(ctx, **kwargs):
    import mpv
    arr, keep = _mpv_render_params(mpv, kwargs)
    mpv._mpv_render_context_render(ctx._handle, arr)
    del keep


class MpvVideoRenderer(QObject):
    """mpv zeichnet über seine Render-Schnittstelle in eine unsichtbare OpenGL-Fläche (Decodieren, Skalieren,
    HDR-Umrechnung und Untertitel laufen auf der Grafikkarte). NeoNote holt nur das fertige Bild in Fenstergröße
    ab und zeichnet es wie jedes andere Element. So funktioniert es auch in transparenten Fenstern mit
    Weichzeichner, wo ein OpenGL-Element unter Windows nur ein gespiegeltes Abbild zeigt."""
    frame = Signal()
    _req = Signal()

    GL_BGRA, GL_UNSIGNED_BYTE = 0x80E1, 0x1401

    def __init__(self, parent, on_fail=None):
        super().__init__(parent)
        self.backend = None
        self.ctx = None              # mpv-Render-Kontext
        self.gl = None               # QOpenGLContext
        self.surf = None
        self.fbo = None
        self.size = QSize(0, 0)      # Zielgröße in Gerätepixeln
        self.dpr = 1.0
        self.img = None
        self.on_fail = on_fail
        self._queued = False
        self._gpa = None
        self._read = None
        self._req.connect(self._render, Qt.QueuedConnection)

    def attach(self, backend):
        self.backend = backend
        self._create()

    def _create(self):
        if self.backend is None or self.ctx is not None:
            return
        try:
            import mpv
            gl = QOpenGLContext(self)
            if os.environ.get("NEONOTE_GL_CORE"):
                fmt = QSurfaceFormat(); fmt.setVersion(3, 3); fmt.setProfile(QSurfaceFormat.CoreProfile)
                gl.setFormat(fmt)
            if not gl.create():
                raise RuntimeError("kein OpenGL-Kontext")
            surf = QOffscreenSurface()
            surf.setFormat(gl.format())
            surf.create()
            if not surf.isValid() or not gl.makeCurrent(surf):
                raise RuntimeError("keine OpenGL-Fläche")
            self.gl, self.surf = gl, surf
            self._gpa = mpv.MpvGlGetProcAddressFn(lambda _u, name: int(gl.getProcAddress(name) or 0))
            self.ctx = mpv_render_context_create(self.backend.m, "opengl",
                                                 opengl_init_params={"get_proc_address": self._gpa})
            addr = int(gl.getProcAddress(b"glReadPixels") or 0)
            if not addr:
                raise RuntimeError("glReadPixels fehlt")
            self._read = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                          ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p)(addr)
            self.ctx.update_cb = self._on_update
            # Ausrichtung: Mesa (Linux, Wine) hat GL_MESA_framebuffer_flip_y – damit dreht mpv den Puffer selbst um,
            # und das gilt auch fürs Auslesen. Andere Treiber (NVIDIA, AMD, Intel unter Windows) haben das nicht;
            # dort kommt mit flip_y=True das Bild auf dem Kopf an.
            self._flip = gl.hasExtension(b"GL_MESA_framebuffer_flip_y")
            if os.environ.get("NEONOTE_VIDEO_FLIP") in ("0", "1"):
                self._flip = os.environ["NEONOTE_VIDEO_FLIP"] == "1"
            try:
                f = gl.functions()
                renderer = f.glGetString(0x1F01) or ""          # GL_RENDERER
            except Exception:
                renderer = ""
            gl.doneCurrent()
            crash_note(f"mpv-Video: OpenGL bereit ({gl.format().majorVersion()}.{gl.format().minorVersion()}, "
                       f"{renderer}, flip_y={self._flip})")
        except Exception as e:
            crash_note(f"mpv-Video: OpenGL fehlgeschlagen: {e}")
            self.ctx = None
            if self.on_fail:
                QTimer.singleShot(0, self.on_fail)
            return
        self.backend.render_ready(self.ctx)

    def _on_update(self):
        # kommt aus einem mpv-Thread: nur einen Zeichenauftrag gleichzeitig einreihen
        if not self._queued:
            self._queued = True
            self._req.emit()

    def set_size(self, w, h, dpr):
        size = QSize(max(1, int(w * dpr)), max(1, int(h * dpr)))
        self.dpr = dpr
        if size != self.size:
            self.size = size
            self._force = True      # auch pausiert neu zeichnen
            self._on_update()

    def _render(self):
        self._queued = False
        if self.ctx is None or self.size.isEmpty():
            return
        w, h = self.size.width(), self.size.height()
        try:
            self.gl.makeCurrent(self.surf)
            # Laut mpv-Schnittstelle nach jeder Benachrichtigung abfragen, ob ein neues Bild ansteht
            new_frame = self.ctx.update()
            if not new_frame and not getattr(self, "_force", False) and self.img is not None:
                self.gl.doneCurrent()
                return
            self._force = False
            if self.fbo is None or self.fbo.size() != self.size:
                self.fbo = QOpenGLFramebufferObject(self.size)
            # Puffer vor dem Zeichnen binden und leeren: Ohne diesen Schritt lieferte mpv mal ein Bild, mal nur
            # Schwarz (je nachdem, was beim Anlegen gerade gebunden war)
            self.fbo.bind()
            f0 = self.gl.functions()
            f0.glViewport(0, 0, w, h)
            f0.glClearColor(0, 0, 0, 1)
            f0.glClear(0x00004000)                 # GL_COLOR_BUFFER_BIT
            # nicht auf den Anzeigezeitpunkt warten – das würde die Oberfläche blockieren
            mpv_render(self.ctx, flip_y=self._flip, opengl_fbo={"w": w, "h": h, "fbo": self.fbo.handle(),
                                                          "internal_format": 0x8058},     # GL_RGBA8
                       block_for_target_time=False)
            img = QImage(w, h, QImage.Format_RGB32)
            self.fbo.bind()
            # mpv kann einen eigenen Pixelpuffer gebunden lassen – dann landete das Bild dort statt bei uns
            f = self.gl.functions()
            f.glBindBuffer(0x88EB, 0)              # GL_PIXEL_PACK_BUFFER
            f.glPixelStorei(0x0D05, 4)             # GL_PACK_ALIGNMENT
            if self.gl.format().majorVersion() >= 2 and not self.gl.isOpenGLES():
                f.glPixelStorei(0x0D02, 0)         # GL_PACK_ROW_LENGTH
            buf = (ctypes.c_char * img.sizeInBytes()).from_buffer(img.bits())
            self._read(0, 0, w, h, self.GL_BGRA, self.GL_UNSIGNED_BYTE, ctypes.addressof(buf))
            del buf
            self.fbo.release()
            self.ctx.report_swap()                 # mpv braucht das für seine Bildtaktung
            self.gl.doneCurrent()
        except Exception as e:
            if not getattr(self, "_render_err", False):
                self._render_err = True
                crash_note(f"mpv-Video: Zeichnen fehlgeschlagen: {e}")
            return
        img.setDevicePixelRatio(self.dpr)
        self.img = img
        if not getattr(self, "_render_ok", False):
            self._render_ok = True
            crash_note("mpv-Video: erstes Bild gezeichnet")
        self.frame.emit()

    def release(self):
        """Render-Kontext freigeben – muss vor dem Beenden von mpv passieren."""
        if self.ctx is not None:
            try:
                self.gl.makeCurrent(self.surf)
                self.ctx.free()
                self.fbo = None
                self.gl.doneCurrent()
            except Exception:
                pass
            self.ctx = None
            if self.backend is not None:
                self.backend.render = None


class LyricsPainter:
    """Gemeinsame Songtext-Darstellung für „Wird gespielt“ und die Spalte unter der Wiedergabeliste:
    weiches Mitscrollen, Mausrad, Klick auf eine Zeile springt dorthin."""

    def _ly_init(self, fg, pt=None):
        self._ly_fg, self._ly_pt = QColor(fg), pt
        self._ly_dim = (80, 105) if pt is None else (120, 155)    # vergangene / kommende Zeilen
        self._ly_scroll = self._ly_target = 0.0
        self._ly_user = 0.0                    # Zeitpunkt des letzten Scrollens von Hand
        self._ly_idx = -1
        self._ly_snap = True
        self._ly_hits = []                     # (Rechteck, ms) der zuletzt gezeichneten Zeilen
        self._ly_cache = None
        self._ly_area = None
        self._ly_anim = QTimer(self, interval=16)
        self._ly_anim.timeout.connect(self._ly_step)
        self._ly_resume = QTimer(self, singleShot=True, interval=4000)
        self._ly_resume.timeout.connect(self.update)

    def _ly_col(self, alpha):
        c = QColor(self._ly_fg); c.setAlpha(alpha)
        return c

    def _ly_click(self, e):
        """Linksklick auf eine Zeile: dorthin springen. True, wenn behandelt."""
        if e.button() != Qt.LeftButton:
            return False
        ms = self._ly_line_at(e.position().toPoint())
        if ms is None:
            return False
        self._ly_user = 0.0
        self.win.player.setPosition(int(ms))
        if self.win.player.playbackState() == QMediaPlayer.PausedState:
            self.win.player.play()
        return True

    def _ly_hover(self, e):
        on_line = self._ly_line_at(e.position().toPoint()) is not None
        if on_line != (self.cursor().shape() == Qt.PointingHandCursor):
            self.setCursor(Qt.PointingHandCursor) if on_line else self.unsetCursor()

    def lyrics_reset(self):
        self._ly_idx = -1
        self._ly_snap = True
        self._ly_user = 0.0
        self._ly_cache = None
        self._ly_anim.stop()
        self.update()

    def lyrics_pos(self, pos):
        """Abspielposition für zeitgesteuerte Texte – neu gezeichnet wird nur, wenn die Zeile wechselt."""
        ly = self.win.lyrics
        if not ly or ly.get("instrumental"):
            return
        if not ly.get("synced"):                      # einfacher Text: im Halbsekundentakt dem Fortschritt folgen
            step = int(pos // 500)
            if step != self._ly_idx:
                self._ly_idx = step
                self.update()
            return
        idx = bisect.bisect_right(ly["_times"], pos + 200) - 1
        if idx != self._ly_idx:
            self._ly_idx = idx
            self.update()

    def _ly_step(self):
        d = self._ly_target - self._ly_scroll
        if abs(d) < 0.6:
            self._ly_scroll = self._ly_target
            self._ly_anim.stop()
        else:
            self._ly_scroll += d * 0.16
        self.update()

    def _ly_layout(self, a, ly, centered):
        """Zeilenhöhen (mit Umbruch) – zwischengespeichert, solange Breite und Text gleich bleiben."""
        f = QFont(self.font())
        f.setPointSizeF(self._ly_pt or max(13.0, min(22.0, a.height() / 26)))
        if ly.get("plain"):                           # ohne Zeitstempel: ruhiger, etwas kleiner
            f.setPointSizeF(f.pointSizeF() * 0.86); f.setWeight(QFont.DemiBold)
        else:
            f.setWeight(QFont.Bold)
        key = (id(ly), a.width(), f.pointSizeF(), centered)
        if self._ly_cache and self._ly_cache[0] == key:
            return self._ly_cache[1]
        fm = QFontMetrics(f)
        flags = int(Qt.TextWordWrap | (Qt.AlignHCenter if centered else Qt.AlignLeft))
        gap = int(fm.height() * 0.62)
        lines = [(ms, txt) for ms, txt in ly["synced"]] if ly.get("synced") else [(None, x) for x in ly["plain"]]
        y, rows = 0, []
        for ms, txt in lines:
            shown = txt if txt else ("♪" if ms is not None else "")
            h = fm.height() // 2 if not shown else fm.boundingRect(QRect(0, 0, a.width(), 100000), flags, shown).height()
            rows.append((y, h, ms, shown))
            y += h + (gap if shown else 0)
        res = {"font": f, "flags": flags, "rows": rows, "total": max(0, y - gap)}
        self._ly_cache = (key, res)
        return res

    def _paint_lyrics(self, p, a, centered):
        ly, state = self.win.lyrics, self.win.lyrics_state
        if not ly or ly.get("instrumental"):
            f = QFont(self.font()); f.setPointSizeF(f.pointSizeF() + (1 if self._ly_pt else 4)); f.setWeight(QFont.DemiBold)
            p.setFont(f); p.setPen(self._ly_col(190))
            msg = {"loading": tr_("Songtext wird gesucht …"), "error": tr_("Songtext konnte nicht geladen werden")}.get(
                state, tr_("Instrumental") if ly else tr_("Kein Songtext gefunden"))
            fm = QFontMetrics(f)
            box = QRect(a.left(), a.center().y() - fm.height(), a.width(), fm.height() + 4)
            al = Qt.AlignHCenter if centered else Qt.AlignLeft
            p.drawText(box, al | Qt.AlignVCenter, msg)
            if state in ("none", "error") and not ly:
                f2 = QFont(self.font()); p.setFont(f2); p.setPen(self._ly_col(120))
                hint = (tr_("Keine Verbindung zu LRCLIB.") if state == "error" else
                        tr_("Tipp: Lege eine .lrc-Datei mit gleichem Namen neben den Titel."))
                p.drawText(QRect(a.left(), box.bottom() + 8, a.width(), 200), int(al | Qt.TextWordWrap), hint)
            return
        L = self._ly_layout(a, ly, centered)
        rows, total = L["rows"], L["total"]
        synced = bool(ly.get("synced"))
        anchor = a.height() * 0.38
        lo, hi = -anchor, max(-anchor, total - anchor)
        follow = synced and time.monotonic() - self._ly_user > 4.0
        if synced and follow:
            i = max(0, self._ly_idx)
            y, h = rows[min(i, len(rows) - 1)][:2]
            want = -anchor if self._ly_idx < 0 else y + h / 2 - anchor
            want = min(max(want, lo), hi)
            if abs(want - self._ly_target) > 0.5 or self._ly_snap:
                self._ly_target = want
                if self._ly_snap:
                    self._ly_scroll = want
                elif not self._ly_anim.isActive():
                    self._ly_anim.start()
        elif not synced:
            lo, hi = (-(a.height() - total) / 2, -(a.height() - total) / 2) if total < a.height() * 0.9 else \
                     (-a.height() * 0.06, total - a.height() * 0.85)
            if self._ly_snap:
                self._ly_scroll = self._ly_target = lo
            # ohne Zeitstempel langsam mitwandern: Anfang und Ende des Lieds (je 10 %) bleiben stehen
            dur = self.win.player.duration() if hasattr(self.win, "player") else 0
            if hi > lo and dur > 0 and time.monotonic() - self._ly_user > 4.0:
                frac = min(1.0, max(0.0, (self.win.player.position() - dur * 0.1) / (dur * 0.8)))
                want = lo + frac * (hi - lo)
                if abs(want - self._ly_target) > 0.5:
                    self._ly_target = want
                    if not self._ly_anim.isActive():
                        self._ly_anim.start()
        self._ly_snap = False
        self._ly_lo, self._ly_hi = lo, hi
        # in ein eigenes Bild zeichnen, damit oben und unten weich ausgeblendet werden kann
        dpr = self.devicePixelRatioF()
        img = QImage(int(a.width() * dpr), int(a.height() * dpr), QImage.Format_ARGB32_Premultiplied)
        img.setDevicePixelRatio(dpr); img.fill(Qt.transparent)
        ip = QPainter(img); ip.setRenderHint(QPainter.Antialiasing); ip.setRenderHint(QPainter.TextAntialiasing)
        ip.setFont(L["font"])
        cur = self._ly_idx
        for i, (y, h, ms, txt) in enumerate(rows):
            top = y - self._ly_scroll
            if top + h < 0 or top > a.height() or not txt:
                continue
            if synced:
                alpha = 255 if i == cur else self._ly_dim[1] if i > cur else self._ly_dim[0]
            else:
                alpha = 225
            ip.setPen(self._ly_col(alpha))
            rr = QRect(0, int(top), a.width(), h)
            ip.drawText(rr, L["flags"], txt)
            if synced and ms is not None:
                self._ly_hits.append((QRect(rr).translated(a.topLeft()), ms))
        ip.setCompositionMode(QPainter.CompositionMode_DestinationIn)
        g = QLinearGradient(0, 0, 0, a.height())
        fade = min(0.14, 60 / max(1, a.height()))
        g.setColorAt(0, QColor(0, 0, 0, 0)); g.setColorAt(fade, QColor(0, 0, 0, 255))
        g.setColorAt(1 - fade, QColor(0, 0, 0, 255)); g.setColorAt(1, QColor(0, 0, 0, 0))
        ip.fillRect(QRect(0, 0, a.width(), a.height()), g)
        ip.end()
        p.drawImage(a.topLeft(), img)
        src = {"lrc": tr_("Songtext aus .lrc-Datei"), "tag": tr_("Songtext aus der Musikdatei"),
               "lrclib": tr_("Songtext von LRCLIB")}.get(ly.get("src"), "")
        if src:
            f3 = QFont(self.font()); f3.setPointSizeF(max(7.5, f3.pointSizeF() - 1.5)); p.setFont(f3)
            p.setPen(self._ly_col(95))
            p.drawText(QRect(a.left(), a.bottom() + 6, a.width(), QFontMetrics(f3).height() + 2),
                       Qt.AlignHCenter if centered else Qt.AlignLeft, src)

    def _ly_line_at(self, pt):
        for rr, ms in self._ly_hits:
            if rr.contains(pt):
                return ms
        return None

    def _ly_wheel(self, e):
        if self._ly_area is not None and self.win.lyrics and not self.win.lyrics.get("instrumental"):
            L = self._ly_cache[1] if self._ly_cache else None
            step = QFontMetrics(L["font"]).height() * 2.2 if L else 60
            self._ly_user = time.monotonic()
            self._ly_resume.start()
            self._ly_anim.stop()
            self._ly_scroll = min(max(self._ly_scroll - e.angleDelta().y() / 120 * step,
                                      getattr(self, "_ly_lo", 0)), getattr(self, "_ly_hi", 0))
            self._ly_target = self._ly_scroll
            self.update()
            e.accept()
            return True
        return False



class LyricsPanel(QWidget, LyricsPainter):
    """Songtext unter der Wiedergabeliste (Bibliotheksansicht)."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self._ly_init(T.fg, self.font().pointSizeF() + 2)
        self.setMouseTracking(True)
        self.setMinimumHeight(80)

    def refresh_colors(self):
        self._ly_fg = QColor(T.fg)
        self._ly_cache = None
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self._ly_hits = []
        r = self.rect()
        self._ly_area = QRect(r.left() + 14, r.top() + 8, r.width() - 28, r.height() - 30)
        if self._ly_area.width() > 40 and self._ly_area.height() > 30:
            self._paint_lyrics(p, self._ly_area, True)

    def resizeEvent(self, e):
        self._ly_snap = True
        super().resizeEvent(e)

    def wheelEvent(self, e):
        if not self._ly_wheel(e):
            super().wheelEvent(e)

    def mousePressEvent(self, e):
        if not self._ly_click(e):
            super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        self._ly_hover(e)
        super().mouseMoveEvent(e)

    def contextMenuEvent(self, e):
        self.win.video.contextMenuEvent(e)


class ArtistInfoView(QTextBrowser):
    """Infos zum Interpreten (Biografie, Daten, ähnliche Künstler) – in „Wird gespielt“ und rechts unter der Liste."""

    def __init__(self, win, on_dark=False):
        super().__init__()
        self.win, self.on_dark = win, on_dark
        self.setOpenLinks(False)
        self.setFrameShape(QFrame.NoFrame)
        self.anchorClicked.connect(self._link)
        self.viewport().setAutoFillBackground(False)
        self.setStyleSheet("QTextBrowser { background: transparent; border: none; }")
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    def _link(self, url):
        u = url.toString()
        if u.startswith("nnartist:"):
            name = urllib.parse.unquote(u[9:])
            if self.win.np_mode:
                self.win.exit_np_mode()
            self.win.navigate("artist:" + name)
        else:
            QDesktopServices.openUrl(url)

    def show_info(self, info, state):
        fg = QColor("white") if self.on_dark else QColor(T.fg)
        dim = QColor(255, 255, 255, 150) if self.on_dark else QColor(T.dim)
        acc = T.accent.lighter(135) if self.on_dark else T.accent
        e = html.escape
        css = (f"<style>body{{color:{fg.name()};}} a{{color:{acc.name()};text-decoration:none;}} "
               f".dim{{color:{dim.name()};}} h2{{margin:0 0 4px 0;}} h3{{margin:14px 0 4px 0;}}</style>")
        if state == "loading" or info is None:
            msg = {"loading": tr_("Infos zum Interpreten werden geladen …"),
                   "error": tr_("Keine Verbindung – Infos zum Interpreten konnten nicht geladen werden."),
                   "stream": tr_("Bei Radiosendern gibt es keine Infos zum Interpreten.")}.get(state, "")
            self.setHtml(css + f'<p class="dim">{e(msg)}</p>')
            return
        lib_artists = {_norm(a["artist"]): a["artist"] for a in self.win.local_lib.albums.values()}
        out = [css]
        if info.get("image") and os.path.exists(info["image"]):
            out.append(f'<img src="{QUrl.fromLocalFile(info["image"]).toString()}" width="{110 if self.on_dark else 64}" align="right">')
        out.append(f"<h2>{e(info.get('name', ''))}</h2>")
        if info.get("none"):
            out.append(f'<p class="dim">{e(tr_("Zu diesem Interpreten wurden keine Infos gefunden."))}</p>')
        else:
            kind = {"Group": tr_("Band"), "Person": tr_("Künstler"), "Orchestra": tr_("Orchester"),
                    "Choir": tr_("Chor")}.get(info.get("type"), "")
            span = info.get("begin", "")
            if span and info.get("end"):
                span += "–" + info["end"]
            elif span:
                span = (tr_("seit {0}") if info.get("type") == "Group" else tr_("geb. {0}")).format(span)
            meta = [x for x in (kind, span, info.get("area", "")) if x]
            if meta:
                out.append(f'<p class="dim">{e(" · ".join(meta))}</p>')
            if info.get("genres"):
                out.append(f'<p class="dim">{e(", ".join(info["genres"]))}</p>')
            if info.get("bio"):
                out.append(f"<p>{e(info['bio'])}</p>")
                if info.get("bio_url"):
                    out.append(f'<p><a href="{e(info["bio_url"], quote=True)}">{e(tr_("Weiterlesen bei Wikipedia"))}</a></p>')
            own = lib_artists.get(_norm(info.get("name", "")))
            if own:
                n = sum(1 for a in self.win.local_lib.albums.values() if a["artist"] == own)
                label = tr_("In deiner Sammlung: {0} Alben").format(n) if n != 1 else tr_("In deiner Sammlung: 1 Album")
                out.append(f'<p><a href="nnartist:{urllib.parse.quote(own)}">{e(label)}</a></p>')
            sim = info.get("similar") or []
            if sim:
                out.append(f"<h3>{e(tr_('Ähnliche Interpreten'))}</h3><p>")
                parts = []
                for name in sim:
                    hit = lib_artists.get(_norm(name))
                    parts.append(f'<a href="nnartist:{urllib.parse.quote(hit)}">{e(name)}</a>' if hit
                                 else f'<span class="dim">{e(name)}</span>')
                out.append(" · ".join(parts) + "</p>")
                out.append(f'<p class="dim"><small>{e(tr_("Verlinkt: in deiner Sammlung vorhanden."))}</small></p>')
            out.append(f'<p class="dim"><small>{e(tr_("Quellen: MusicBrainz, Wikipedia (CC BY-SA), ListenBrainz"))}</small></p>')
        self.setHtml("".join(out))


class VideoView(QWidget, LyricsPainter):
    """„Wird gespielt“: zeigt das Video oder – bei Musik – groß das Cover vor leuchtendem Hintergrund."""
    double_clicked = Signal()
    activity = Signal()

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.sink = QVideoSink(self)
        self.sink.videoFrameChanged.connect(self._frame)
        self.sink.subtitleTextChanged.connect(self._embedded_sub)
        # Videos über mpv: unsichtbarer OpenGL-Zeichner, liefert fertige Bilder in Fenstergröße
        self.gl = MpvVideoRenderer(self, on_fail=lambda: self.win.player.video_failed())
        self.gl.frame.connect(self.update)
        self._mpv_on = False
        self.img = None
        self.has_video = False
        self.ended = False
        self.subtitle = ""
        self._ly_init(QColor("white"))
        self.setMouseTracking(True)
        self.setMinimumSize(200, 150)
        # Button oben rechts: zurück zur Bibliothek
        self.lib_btn = QToolButton(self); self.lib_btn.setObjectName("overlayBtn")
        self.lib_btn.setToolTip(tr_("Zur Bibliothek wechseln")); self.lib_btn.setIconSize(QSize(20, 20))
        self.lib_btn.clicked.connect(lambda: self.win.exit_np_mode())
        # Auswahl am Ende der Wiedergabe
        self.end_box = QFrame(self); self.end_box.setObjectName("endBox")
        ev = QVBoxLayout(self.end_box); ev.setContentsMargins(26, 22, 26, 22); ev.setSpacing(8)
        self.btn_replay = QToolButton(); self.btn_replay.setText(tr_("  Erneut wiedergeben"))
        self.btn_tolib = QToolButton(); self.btn_tolib.setText(tr_("  Zur Bibliothek wechseln"))
        for b in (self.btn_replay, self.btn_tolib):
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon); b.setIconSize(QSize(18, 18)); b.setObjectName("endBtn")
            b.setCursor(Qt.PointingHandCursor)
            ev.addWidget(b)
        self.btn_replay.clicked.connect(lambda: self.win.replay())
        self.btn_tolib.clicked.connect(lambda: self.win.exit_np_mode())
        self.end_box.hide()
        self.info = ArtistInfoView(win, on_dark=True)
        self.info.setParent(self); self.info.hide()
        self.refresh_icons()

    def refresh_icons(self):
        self.lib_btn.setIcon(make_icon("library", 20, "#ffffff"))
        self.btn_replay.setIcon(make_icon("replay", 18, "#ffffff"))
        self.btn_tolib.setIcon(make_icon("library", 18, "#ffffff"))

    def _frame(self, frame):
        # Nur das neueste Bild merken und erst beim Zeichnen umwandeln: Kommen Bilder schneller, als sie
        # gezeichnet werden (4K, HDR), fallen die Zwischenbilder weg, statt sich aufzustauen.
        if self.has_video and frame.isValid():
            self._pending = frame
            self.update()

    def _embedded_sub(self, text):
        if self.win.sub_mode == "embedded":
            self.subtitle = text
            self.update()

    def set_subtitle(self, text):
        if text != self.subtitle:
            self.subtitle = text
            self.update()

    def set_has_video(self, v):
        self.has_video = v
        if not v:
            self.img = None
            self._pending = None
        player = getattr(self.win, "player", None)
        self.show_gl(bool(v and player is not None and player.on_mpv_video()))
        self.update()

    def show_gl(self, on):
        self._mpv_on = bool(on)
        if on:
            self.gl.set_size(self.width(), self.height(), self.devicePixelRatioF())
        else:
            self.gl.img = None
        self.update()

    def show_end(self, on):
        self.ended = on
        self.end_box.setVisible(on)
        if on:
            self.end_box.adjustSize(); self._place(); self.end_box.raise_()
        self.update()

    def set_np_mode(self, on):
        self.lib_btn.setVisible(False)    # „Zur Bibliothek“ gibt es unten rechts in der Steuerleiste
        self._place()

    def resizeEvent(self, e):
        self._place()
        super().resizeEvent(e)

    def _place(self):
        if self._mpv_on:
            self.gl.set_size(self.width(), self.height(), self.devicePixelRatioF())
        self.lib_btn.adjustSize()
        self.lib_btn.move(self.width() - self.lib_btn.width() - 12, 12)
        self.end_box.adjustSize()
        self.end_box.move((self.width() - self.end_box.width()) // 2, (self.height() - self.end_box.height()) // 2)

    def _background(self, p, r):
        p.fillRect(r, QColor(0, 0, 0))
        acc = QColor(T.accent)
        band = QLinearGradient(0, r.top(), 0, r.bottom())
        for pos, a in ((0.0, 0.0), (0.38, 0.10), (0.55, 0.42), (0.68, 0.16), (1.0, 0.0)):
            c = mix(QColor("#000000"), acc, 0.55); c.setAlphaF(a); band.setColorAt(pos, c)
        p.fillRect(r, band)
        glow = QRadialGradient(QPointF(r.center().x(), r.height() * 0.55), max(r.width(), r.height()) * 0.55)
        c1 = QColor(acc); c1.setAlphaF(0.18); glow.setColorAt(0, c1)
        c2 = QColor(acc); c2.setAlphaF(0.0); glow.setColorAt(1, c2)
        p.fillRect(r, glow)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect()
        if self._mpv_on and not self.ended:
            img = self.gl.img
            if img is not None and img.size() == self.gl.size:
                p.drawImage(r.topLeft(), img)     # mpv hat schon passend skaliert und mit Rändern versehen
            else:
                p.fillRect(r, QColor(0, 0, 0))
                if img is not None:
                    p.drawImage(r, img)
            return
        if self.has_video and not self.ended:
            fr = getattr(self, "_pending", None)
            if fr is not None:
                self._pending = None
                self.img = fr.toImage()
            p.fillRect(r, QColor(0, 0, 0))
            if self.img is not None and not self.img.isNull():
                sz = self.img.size().scaled(r.size(), Qt.KeepAspectRatio)
                tgt = QRect(r.left() + (r.width() - sz.width()) // 2, r.top() + (r.height() - sz.height()) // 2,
                            sz.width(), sz.height())
                p.drawImage(tgt, self.img)
            self._paint_subtitle(p, r)
            return
        self._background(p, r)
        if getattr(self.win, "_overlay", False):       # Musik: Steuerung schwebt unten, Titelzeile oben – frei halten
            top = self.win.winbox.height() if self.win._winbox_on else 0
            r = r.adjusted(0, top, 0, -self.win.controls.height())
        t = self.win.cur["t"] if self.win.cur else None
        self._ly_hits = []
        self._ly_area = None
        show_info = self.win.info_visible() and not self.ended
        if show_info:
            if r.width() >= 620:
                left = QRect(r.left(), r.top(), int(r.width() * 0.44), r.height())
                area = QRect(left.right() + 10, r.top() + 40, r.right() - left.right() - 50, r.height() - 70)
                r = left
            else:
                area = QRect(r.left() + 24, r.top() + 40, r.width() - 48, r.height() - 70)
            if self.info.geometry() != area:
                self.info.setGeometry(area)
            if self.info.isHidden():
                self.info.show()
            if r.width() >= self.width() - 1:              # schmales Fenster: nur die Infos
                return
        elif not self.info.isHidden():
            self.info.hide()
        if self.win.lyrics_visible() and not self.ended and not show_info:
            if r.width() >= 620:
                left = QRect(r.left(), r.top(), int(r.width() * 0.44), r.height())
                self._ly_area = QRect(left.right() + 10, r.top() + 40, r.right() - left.right() - 50, r.height() - 70)
                self._paint_lyrics(p, self._ly_area, False)
                r = left
            else:                                       # schmales Fenster: nur der Text
                self._ly_area = QRect(r.left() + 24, r.top() + 40, r.width() - 48, r.height() - 70)
                self._paint_lyrics(p, self._ly_area, True)
                return
        if self.win.vis_style != "off" and getattr(self, "_vis_vals", None) and not self.ended:
            self._paint_vis(p, r, t)
            return
        small = r.height() < 300                     # kompaktes „Wird gespielt“-Fenster: nur das Cover, wie im WMP12
        if small:
            S = int(max(40, min(r.height() * 0.86, r.width() * 0.8)))
            cr = QRect(r.center().x() - S // 2, r.center().y() - S // 2, S, S)
        else:
            S = int(max(110, min(r.height() * 0.42, r.width() * 0.4 if r.width() == self.width() else r.width() * 0.62, 380)))
            cr = QRect(r.center().x() - S // 2, r.top() + int(r.height() * 0.46) - S // 2, S, S)
        pm = self.win.covers.get(t["cover"] if t else "", S)
        if self.ended:
            p.setOpacity(0.25)
        p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, 120)); p.drawRect(QRectF(cr).translated(0, 8))
        p.drawPixmap(cr, pm)
        if small:
            p.setOpacity(1.0)
            return
        # Spiegelung unter dem Cover
        refl = QImage(S, S // 3, QImage.Format_ARGB32_Premultiplied); refl.fill(Qt.transparent)
        rp = QPainter(refl)
        rp.drawImage(0, 0, pm.toImage().mirrored(False, True).copy(0, 0, S, S // 3))
        rp.setCompositionMode(QPainter.CompositionMode_DestinationIn)
        g = QLinearGradient(0, 0, 0, S // 3); g.setColorAt(0, QColor(0, 0, 0, 90)); g.setColorAt(1, QColor(0, 0, 0, 0))
        rp.fillRect(refl.rect(), g); rp.end()
        p.drawImage(cr.left(), cr.bottom() + 3, refl)
        p.setOpacity(1.0)
        if self.ended:
            return
        f = QFont(self.font()); f.setPointSizeF(f.pointSizeF() + 5); f.setWeight(QFont.DemiBold)
        p.setFont(f); p.setPen(QColor("white"))
        ty = cr.bottom() + S // 3 + 6
        tr = QRect(r.left() + 20, ty, r.width() - 40, QFontMetrics(f).height() + 4)
        p.drawText(tr, Qt.AlignCenter, QFontMetrics(f).elidedText(t["title"] if t else tr_("Keine Wiedergabe"),
                                                                  Qt.ElideRight, tr.width()))
        if t:
            f2 = QFont(self.font()); f2.setPointSizeF(f2.pointSizeF() + 1)
            p.setFont(f2); p.setPen(QColor(255, 255, 255, 170))
            sub = self.win.stream_title if t.get("stream") and self.win.stream_title else f"{disp(t['artist'])} – {disp(t['album'])}"
            tr2 = QRect(tr.left(), tr.bottom() + 4, tr.width(), QFontMetrics(f2).height() + 4)
            p.drawText(tr2, Qt.AlignCenter, QFontMetrics(f2).elidedText(sub, Qt.ElideRight, tr2.width()))

    def wheelEvent(self, e):
        if not self._ly_wheel(e):
            super().wheelEvent(e)

    def _menu_tail(self, m):
        if not m.isEmpty():
            m.addSeparator()
        if self.win.np_mode:
            m.addAction(tr_("Zur Bibliothek"), self.win.exit_np_mode)
        m.addAction(make_icon("gear", 14), tr_("Einstellungen…"), lambda: self.win.open_settings())

    def contextMenuEvent(self, e):
        if self.has_video or not self.win.cur:
            m = QMenu(self)
            if self.has_video:
                self.win.video_menu(m)
            self._menu_tail(m)
            m.exec(e.globalPos())
            return
        m = QMenu(self)
        vm = m.addMenu(tr_("Visualisierung"))
        g = QActionGroup(vm)
        for key, label in (("off", tr_("Aus (Cover)")), ("bars", tr_("Balken")), ("waves", tr_("Wellen"))):
            va = vm.addAction(label); va.setCheckable(True); va.setChecked(self.win.vis_style == key); g.addAction(va)
            va.triggered.connect(lambda _=False, key=key: self.win.set_vis_style(key))
        if self.win.player.bitperfect:
            vm.setEnabled(False); vm.setTitle(tr_("Visualisierung (im bitgenauen Modus aus)"))
        if self.win.feat("lyrics"):
            a = m.addAction(tr_("Songtext anzeigen")); a.setCheckable(True); a.setChecked(self.win.lyrics_on)
            a.triggered.connect(self.win.toggle_lyrics)
        if self.win.lyrics_on:
            m.addAction(tr_("Songtext neu suchen"), lambda: self.win.load_lyrics(self.win.cur["t"], force=True))
            ly = self.win.lyrics
            if ly and (ly.get("synced") or ly.get("plain")):
                m.addAction(tr_("Songtext kopieren"), lambda: QApplication.clipboard().setText(
                    "\n".join(x for _ms, x in ly["synced"]) if ly.get("synced") else "\n".join(ly["plain"])))
                if ly.get("src") == "lrclib" and ly.get("synced") and self.win.cur["t"].get("path") \
                        and os.path.isfile(self.win.cur["t"]["path"]):
                    m.addAction(tr_("Als .lrc-Datei neben dem Titel speichern"), self.win.save_lyrics_lrc)
        self._menu_tail(m)
        m.exec(e.globalPos())

    # ── Visualisierung ───────────────────────────────────────────────────
    def vis_push(self, bands):
        """Neue Bandpegel (0…1) – schnell hoch, langsam runter; Spitzen fallen langsam nach."""
        if bands is None:
            self._vis_vals = None
            return
        n = 48
        nb = len(bands)
        tgt = []
        for i in range(n):                                       # 9 Bänder weich auf 48 Balken verteilen
            x = i / (n - 1) * (nb - 1)
            k = min(nb - 2, int(x)); f = x - k
            f = f * f * (3 - 2 * f)
            v = bands[k] * (1 - f) + bands[k + 1] * f
            v *= 0.88 + 0.12 * math.sin(i * 2.3 + time.monotonic() * 1.7)   # etwas Leben zwischen den Bändern
            tgt.append(max(0.0, min(1.0, v)))
        cur = getattr(self, "_vis_vals", None) or [0.0] * n
        pk = getattr(self, "_vis_peaks", None) or [0.0] * n
        cur = [c + (t - c) * (0.55 if t > c else 0.14) for c, t in zip(cur, tgt)]
        pk = [max(c, p_ - 0.012) for c, p_ in zip(cur, pk)]
        self._vis_vals, self._vis_peaks = cur, pk
        self._vis_t = time.monotonic()
        self.update()

    def _paint_vis(self, p, r, t):
        vals, peaks = self._vis_vals, self._vis_peaks
        acc = QColor(T.accent)
        V = QRectF(r.left() + 40, r.top() + r.height() * 0.12, r.width() - 80, r.height() * 0.5)
        base = V.bottom()
        n = len(vals)
        if self.win.vis_style == "bars":
            gap = max(2.0, V.width() / n * 0.22)
            bw = (V.width() - gap * (n - 1)) / n
            for i, v in enumerate(vals):
                h = max(2.0, v * V.height())
                x = V.left() + i * (bw + gap)
                g = QLinearGradient(0, base - h, 0, base)
                top = QColor(acc).lighter(165); top.setAlpha(250)
                bot = QColor(acc); bot.setAlpha(200)
                g.setColorAt(0, top); g.setColorAt(1, bot)
                p.fillRect(QRectF(x, base - h, bw, h), g)
                rg = QLinearGradient(0, base + 3, 0, base + 3 + h * 0.35)          # Spiegelung darunter
                c1 = QColor(acc); c1.setAlpha(70); c2 = QColor(acc); c2.setAlpha(0)
                rg.setColorAt(0, c1); rg.setColorAt(1, c2)
                p.fillRect(QRectF(x, base + 3, bw, h * 0.35), rg)
                ph = peaks[i] * V.height()
                p.fillRect(QRectF(x, base - ph - 4, bw, 2.5), QColor(255, 255, 255, 200))
        else:                                                    # Wellen: fließende, leuchtende Flächen
            tt = time.monotonic()
            mid = V.center().y() + V.height() * 0.15
            for layer, (alpha, speed, amp) in enumerate(((60, 0.7, 1.0), (90, 1.1, 0.75), (170, 1.6, 0.5))):
                path = QPainterPath()
                pts = []
                for i, v in enumerate(vals):
                    x = V.left() + i / (n - 1) * V.width()
                    wob = math.sin(i * 0.35 + tt * speed + layer) * 0.25 + 0.75
                    pts.append(QPointF(x, mid - v * V.height() * 0.55 * amp * wob))
                path.moveTo(V.left(), mid)
                path.lineTo(pts[0])
                for a, b in zip(pts, pts[1:]):
                    cx = (a.x() + b.x()) / 2
                    path.cubicTo(QPointF(cx, a.y()), QPointF(cx, b.y()), b)
                path.lineTo(V.right(), mid)
                for a, b in zip(reversed(pts), list(reversed(pts))[1:]):          # gespiegelt nach unten
                    ma, mb = QPointF(a.x(), 2 * mid - a.y()), QPointF(b.x(), 2 * mid - b.y())
                    cx = (ma.x() + mb.x()) / 2
                    path.cubicTo(QPointF(cx, ma.y()), QPointF(cx, mb.y()), mb)
                path.closeSubpath()
                c = QColor(acc).lighter(100 + layer * 30); c.setAlpha(alpha)
                g = QRadialGradient(QPointF(V.center().x(), mid), V.width() * 0.6)
                g.setColorAt(0, c); c2 = QColor(c); c2.setAlpha(0); g.setColorAt(1, c2)
                p.setPen(Qt.NoPen); p.setBrush(g); p.drawPath(path)
        # Titel darunter, kleines Cover links daneben
        f = QFont(self.font()); f.setPointSizeF(f.pointSizeF() + 5); f.setWeight(QFont.DemiBold)
        fm = QFontMetrics(f)
        ty = int(V.bottom() + V.height() * 0.38 + 10)
        S = 56
        title = t["title"] if t else tr_("Keine Wiedergabe")
        sub = (self.win.stream_title if t and t.get("stream") and self.win.stream_title
               else f"{disp(t['artist'])} – {disp(t['album'])}" if t else "")
        f2 = QFont(self.font()); f2.setPointSizeF(f2.pointSizeF() + 1)
        tw = min(r.width() - 120, max(fm.horizontalAdvance(title), QFontMetrics(f2).horizontalAdvance(sub)) + 12)
        x0 = r.center().x() - (S + 16 + tw) // 2
        p.drawPixmap(QRect(x0, ty, S, S), self.win.covers.get(t["cover"] if t else "", S))
        p.setFont(f); p.setPen(QColor("white"))
        p.drawText(QRect(x0 + S + 16, ty + 2, tw, fm.height()), Qt.AlignLeft | Qt.AlignVCenter,
                   fm.elidedText(title, Qt.ElideRight, tw))
        p.setFont(f2); p.setPen(QColor(255, 255, 255, 170))
        p.drawText(QRect(x0 + S + 16, ty + fm.height() + 4, tw, QFontMetrics(f2).height()), Qt.AlignLeft | Qt.AlignVCenter,
                   QFontMetrics(f2).elidedText(sub, Qt.ElideRight, tw))

    def _paint_subtitle(self, p, r):
        if not self.subtitle:
            return
        f = QFont(self.font()); f.setPointSizeF(max(12.0, r.height() / 32)); f.setWeight(QFont.DemiBold)
        p.setFont(f)
        fm = QFontMetrics(f)
        lines = self.subtitle.strip().split("\n")
        lh = fm.height()
        y = r.bottom() - 30 - lh * len(lines)
        for line in lines:
            rect = QRect(r.left() + 20, y, r.width() - 40, lh)
            path = QPainterPath()
            x = rect.center().x() - fm.horizontalAdvance(line) / 2
            path.addText(QPointF(x, y + fm.ascent()), f, line)
            p.setPen(QPen(QColor(0, 0, 0, 220), 4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            p.setPen(Qt.NoPen); p.setBrush(QColor("white")); p.drawPath(path)
            y += lh

    def mousePressEvent(self, e):
        self.activity.emit()
        if not self.has_video and self._ly_click(e):
            self._press = None
            return
        self._press = e.position() if e.button() == Qt.LeftButton else None
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._press = None
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self, e):
        self._press = None
        if e.button() == Qt.LeftButton:
            self.double_clicked.emit()

    def mouseMoveEvent(self, e):
        self.activity.emit()
        if not self.has_video:
            self._ly_hover(e)
        # ohne Titelleiste (Video): Fenster durch Ziehen im Bild verschieben
        press = getattr(self, "_press", None)
        if (press is not None and e.buttons() & Qt.LeftButton and getattr(self.win, "_winbox_on", False)
                and (e.position() - press).manhattanLength() > 6 and self.win.windowHandle()):
            self._press = None
            self.win.windowHandle().startSystemMove()
            return
        super().mouseMoveEvent(e)


class StatusLabel(QLabel):
    """Zählung/Meldungen unten rechts in der Befehlsleiste. Meldungen (show_msg) gibt sie zusätzlich weiter –
    bei ausgeblendeter Befehlsleiste zeigt die Titelleiste sie an; die Zählung bleibt dort weg."""
    changed = Signal(str, bool)

    def setText(self, text):
        super().setText(text); self.changed.emit(text, False)

    def show_msg(self, text):
        super().setText(text); self.changed.emit(text, True)


class MiniPlayer(QWidget):
    """Kleiner Player, der über anderen Fenstern liegt."""

    def __init__(self, win):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_AlwaysShowToolTips)      # Windows: Kurzinfos auch, wenn das Fenster nicht aktiv ist
        self.win = win
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(tr_("{0} – Mini-Player").format(APP_NAME))
        self.setFixedSize(420, 100)
        lay = QHBoxLayout(self); lay.setContentsMargins(10, 10, 10, 10); lay.setSpacing(12)
        self.cover = QLabel(); self.cover.setFixedSize(80, 80)
        mid = QVBoxLayout(); mid.setSpacing(2)
        self.title = QLabel(); self.title.setObjectName("miniTitle"); self.title.setTextFormat(Qt.PlainText)
        self.artist = QLabel(); self.artist.setObjectName("miniDim"); self.artist.setTextFormat(Qt.PlainText)
        self.seek = JumpSlider(Qt.Horizontal); self.seek.setObjectName("seek")
        self.seek.seeked.connect(lambda v: self.win._user_seek(v))
        btns = QHBoxLayout(); btns.setSpacing(2)
        self.b_prev = QToolButton(); self.b_prev.clicked.connect(win.prev_track)
        self.play = PlayButton(size=34); self.play.clicked.connect(win.toggle_play)
        self.b_next = QToolButton(); self.b_next.clicked.connect(win.next_track)
        self.b_full = QToolButton(); self.b_full.setToolTip(tr_("Zurück zur Vollansicht")); self.b_full.clicked.connect(win.leave_mini)
        for b in (self.b_prev, self.b_next, self.b_full):
            b.setIconSize(QSize(18, 18))
        btns.addWidget(self.b_prev); btns.addWidget(self.play); btns.addWidget(self.b_next); btns.addStretch()
        btns.addWidget(self.b_full)
        mid.addWidget(self.title); mid.addWidget(self.artist); mid.addWidget(self.seek); mid.addLayout(btns)
        lay.addWidget(self.cover); lay.addLayout(mid, 1)
        self.refresh_style()

    def refresh_style(self):
        self.b_prev.setIcon(make_icon("prev", 18)); self.b_next.setIcon(make_icon("next", 18))
        self.b_full.setIcon(make_icon("nowplaying", 16))
        self.setStyleSheet(f"""
            QLabel#miniTitle {{ color: {css(T.fg)}; font-weight: 600; }}
            QLabel#miniDim {{ color: {css(T.dim)}; }}
            QToolButton {{ background: transparent; border: none; border-radius: 4px; padding: 3px; }}
            QToolButton:hover {{ background: {css(T.ov(0.1))}; }}
        """ + common_rules())
        self.update()

    def refresh(self):
        w = self.win
        t = w.cur["t"] if w.cur else None
        fm = self.title.fontMetrics()
        self.title.setText(fm.elidedText(t["title"] if t else tr_("Keine Wiedergabe"), Qt.ElideRight, 290))
        sub = (w.stream_title or tr_("Internetradio")) if t and t.get("stream") else (f"{disp(t['artist'])} – {disp(t['album'])}" if t else "")
        self.artist.setText(self.artist.fontMetrics().elidedText(sub, Qt.ElideRight, 290))
        self.cover.setPixmap(w.covers.get(t["cover"] if t else "", 80))
        self.play.set_playing(w.player.playbackState() == QMediaPlayer.PlayingState)
        live = bool(t and t.get("stream"))
        self.seek.setRange(0, 0 if live else w.player.duration()); self.seek.setEnabled(w.player.duration() > 0 and not live)

    def set_pos(self, pos):
        if not self.seek.isSliderDown():
            self.seek.setValue(pos)

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        c = QColor(T.solid); c.setAlphaF(max(0.85, T.alpha))
        p.setPen(QPen(T.ov(0.16), 1)); p.setBrush(c)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), 8, 8)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.windowHandle():
            self.windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self, e):
        self.win.leave_mini()


NAV_ICON, NAV_KIND, NAV_COUNT = Qt.UserRole + 10, Qt.UserRole + 11, Qt.UserRole + 12
AUTO_LISTS = OrderedDict([("favs", tr_("Lieblingstitel")), ("top", tr_("Meistgespielt")), ("new", tr_("Zuletzt hinzugefügt"))])


# id: (Standardname, Symbol, Art)
NAV_DEF = OrderedDict([
    ("auto:recent", (tr_("Zuletzt gespielt"), "clock", "item")),
    ("artists", (tr_("Interpret"), "person", "item")),
    ("albums", (tr_("Album"), "disc", "item")),
    ("genres", (tr_("Genre"), "tag", "item")),
    ("songs", (tr_("Titel@nav"), "note", "item")),
    ("folders", (tr_("Ordner"), "folder", "item")),
    ("autohead", (tr_("Automatische Listen"), "auto", "header")),
    ("auto:favs", (tr_("Lieblingstitel"), "auto", "item")),
    ("auto:top", (tr_("Meistgespielt"), "auto", "item")),
    ("auto:new", (tr_("Zuletzt hinzugefügt"), "auto", "item")),
    ("playlists", (tr_("Wiedergabelisten"), "list", "header")),
    ("radio", (tr_("Internetradio"), "radio", "item")),
    ("check", (tr_("Bibliothek prüfen"), "check", "item")),
    ("jellyfin", (tr_("Jellyfin"), "server", "header")),
    ("playing", (tr_("Wird gespielt"), "nowplaying", "item")),
    ("queue", (tr_("Wiedergabeliste"), "queue", "item")),
])
DEFAULT_NAV = ["auto:recent", "artists", "albums", "genres", "songs", "folders", "sep", "autohead", "auto:favs", "auto:top",
               "auto:new", "sep", "playlists", "sep", "jellyfin", "sep", "radio", "playing", "check", "sep", "queue"]


# Funktionen, die sich unter Einstellungen ▸ Funktionen ganz ausschalten lassen: (Schlüssel, Name, Beschreibung)
FEATURES = [
    ("jellyfin", tr_("Jellyfin"), tr_("Musik von deinem Jellyfin-Server – Eintrag in der Navigation und eigener Reiter "
                                     "in den Einstellungen.")),
    ("radio", tr_("Internetradio"), tr_("Radiosender hören – Eintrag in der Navigation.")),
    ("cast", tr_("Streamen"), tr_("Button neben der Lautstärke: Musik und Videos auf Fernseher, AV-Receiver und "
                                 "Lautsprecher im Heimnetz abspielen (DLNA, Chromecast, AirPlay).")),
    ("lyrics", tr_("Songtexte"), tr_("Button „Songtext“ (Strg+T) und mitlaufende Texte, auch in „Wird gespielt“.")),
    ("artistinfo", tr_("Infos zum Interpreten"), tr_("Button „Infos zum Interpreten“ (Strg+I) mit Biografie und "
                                                    "ähnlichen Künstlern.")),
]
NAV_FEATURE = {"jellyfin": "jellyfin", "radio": "radio"}     # Navigationseintrag → Funktion


def add_reveal(le):
    """Passwortfeld: Auge rechts im Feld blendet das Passwort ein und wieder aus."""
    act = le.addAction(make_icon("eye", 16), QLineEdit.TrailingPosition)
    act.setToolTip(tr_("Passwort anzeigen"))

    def toggle():
        show = le.echoMode() == QLineEdit.Password
        le.setEchoMode(QLineEdit.Normal if show else QLineEdit.Password)
        act.setIcon(make_icon("eye_off" if show else "eye", 16))
        act.setToolTip(tr_("Passwort verbergen") if show else tr_("Passwort anzeigen"))
    act.triggered.connect(toggle)
    return act


class _EnterFilter(QObject):
    """Enter in einem Anmeldefeld: anmelden, statt das Fenster (über den Standard-Button OK) zu schließen."""

    def __init__(self, parent, fn):
        super().__init__(parent)
        self.fn = fn

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.KeyPress and ev.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.fn()
            return True
        if ev.type() == QEvent.ShortcutOverride and ev.key() in (Qt.Key_Return, Qt.Key_Enter):
            ev.accept()
            return True
        return False


def on_enter(widgets, fn):
    f = _EnterFilter(widgets[0], fn)
    for w in widgets:
        w.installEventFilter(f)
    return f


def default_nav_layout():
    return [{"id": i, "show": True} for i in DEFAULT_NAV]


class NavDelegate(QStyledItemDelegate):
    """Navigationsleiste: Symbole, Abschnitte, Punkte, Trennlinien, abgerundete Markierung."""

    HEIGHTS = {"sep": 13, "header": 32, "child": 28, "item": 32}

    def __init__(self, win, parent=None):
        super().__init__(parent)
        self.win = win
        self._icons = {}

    def icon(self, name, color):
        key = (name, color.name(QColor.HexArgb))
        if key not in self._icons:
            self._icons[key] = make_icon(name, 16, color).pixmap(16, 16)
        return self._icons[key]

    def sizeHint(self, opt, idx):
        return QSize(opt.rect.width(), self.HEIGHTS.get(idx.data(NAV_KIND) or "item", 32))

    def paint(self, p, opt, idx):
        kind = idx.data(NAV_KIND) or "item"
        r = opt.rect
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        if kind == "sep":
            p.setPen(QPen(T.ov(0.10), 1))
            y = r.center().y()
            p.drawLine(r.left() + 12, y, r.right() - 12, y)
            p.restore()
            return
        sel = bool(opt.state & QStyle.State_Selected) and kind != "header"
        hov = bool(opt.state & QStyle.State_MouseOver) and kind != "header"
        box = QRectF(r).adjusted(6, 2, -6, -2)
        win = self.parent().window() if self.parent() is not None else None
        drop = getattr(win, "_nav_drop", None)
        if drop is not None and drop.data(0, Qt.UserRole) == idx.data(Qt.UserRole):   # Titel werden hierher gezogen
            p.setPen(QPen(T.accent, 1.5)); p.setBrush(T.acc(0.22))
            p.drawRoundedRect(box, 6, 6)
        elif sel:
            p.setPen(Qt.NoPen)
            p.setBrush(T.acc(0.30) if T.navsel == 1 else T.ov(0.11))
            p.drawRoundedRect(box, 6, 6)
        elif hov:
            p.setPen(Qt.NoPen); p.setBrush(T.ov(0.05)); p.drawRoundedRect(box, 6, 6)
        text = idx.data(Qt.DisplayRole) or ""
        f = QFont(opt.font)
        if kind == "header":
            f.setWeight(QFont.DemiBold)
        elif sel:
            f.setWeight(QFont.Medium)
        p.setFont(f)
        fm = p.fontMetrics()
        x = r.left() + 16
        icon = idx.data(NAV_ICON)
        if kind == "child" and icon:
            col = T.accent if sel else T.ov(0.70)
            p.drawPixmap(x, r.center().y() - 8, self.icon(icon, col))
            x += 22
        elif kind == "child":
            p.setPen(Qt.NoPen)
            p.setBrush(T.accent if sel else T.ov(0.55))
            p.drawEllipse(QPointF(x + 7, r.center().y() + 0.5), 2.6, 2.6)
            x += 20
        elif icon:
            col = T.accent if sel else (T.ov(0.70) if kind == "header" else T.ov(0.80))
            p.drawPixmap(x, r.center().y() - 8, self.icon(icon, col))
            x += 26
        right = r.right() - 14
        count = idx.data(NAV_COUNT)
        if count:
            p.setPen(T.dim)
            cw = fm.horizontalAdvance(count)
            p.drawText(QRect(right - cw, r.top(), cw, r.height()), Qt.AlignRight | Qt.AlignVCenter, count)
            right -= cw + 10
        if kind == "header" and idx.data(Qt.UserRole) == "playlists":
            p.drawPixmap(right - 16, r.center().y() - 8, self.icon("plus", T.ov(0.55)))
            right -= 24
        p.setPen(T.fg if (sel or kind != "header") else mix(T.fg, T.dim, 0.35))
        tr = QRect(x, r.top(), max(10, right - x), r.height())
        p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, fm.elidedText(text, Qt.ElideRight, tr.width()))
        p.restore()


def probe_stream(url, timeout=6):
    """Kurz nachsehen, ob unter der Adresse ein Radiostream liegt. → ("ok"|"web"|"error"|"unreachable", Detail).
    Liest nur die Kopfzeilen, nichts vom Ton."""
    u = urllib.parse.urlsplit(url)
    if u.scheme.lower() not in ("http", "https"):
        return ("ok", "") if u.scheme else ("scheme", "")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Icy-MetaData": "1", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            h = {k.lower(): v for k, v in r.headers.items()}
            ctype = h.get("content-type", "").split(";")[0].strip().lower()
            if any(k.startswith("icy-") for k in h):
                return "ok", ctype
            if (ctype.startswith(("audio/", "video/")) or "mpegurl" in ctype or "scpls" in ctype
                    or ctype in ("application/ogg", "application/octet-stream", "application/dash+xml",
                                 "application/pls+xml", "application/xspf+xml")):
                return "ok", ctype
            path = u.path.lower()
            if ctype == "text/html" and not path.endswith((".m3u", ".m3u8", ".pls", ".xspf")):
                return "web", ctype
            return "ok", ctype
    except urllib.error.HTTPError as e:
        return "error", f"HTTP {e.code}"
    except http.client.BadStatusLine as e:          # alte Shoutcast-Server antworten mit „ICY 200 OK“
        return ("ok", "icy") if "ICY" in str(e).upper() else ("unreachable", str(e))
    except Exception as e:
        if "ICY" in str(getattr(e, "reason", e)).upper():
            return "ok", "icy"
        return "unreachable", str(getattr(e, "reason", e))


class StationDialog(QDialog):
    def __init__(self, parent, name="", url=""):
        super().__init__(parent)
        self.setWindowTitle(tr_("Radiosender"))
        self.setMinimumWidth(480)
        form = QFormLayout(self); form.setContentsMargins(18, 18, 18, 14); form.setSpacing(10)
        self.e_name = QLineEdit(name); self.e_url = QLineEdit(url)
        self.e_url.setPlaceholderText(tr_("https://… (Stream-Adresse, .mp3/.aac/.m3u/.pls)"))
        form.addRow(tr_("Name"), self.e_name); form.addRow(tr_("Adresse"), self.e_url)
        hint = QLabel(tr_("Die Stream-Adresse steht meist auf der Website des Senders, viele Sender findest du auch "
                      "auf radio-browser.info."))
        hint.setObjectName("hint"); hint.setWordWrap(True)
        form.addRow("", hint)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(tr_("Speichern")); bb.button(QDialogButtonBox.Cancel).setText(tr_("Abbrechen"))
        bb.accepted.connect(self._check); bb.rejected.connect(self.reject)
        self.bb, self._orig_url = bb, url
        self.status = QLabel(""); self.status.setObjectName("hint"); self.status.setWordWrap(True)
        form.addRow("", self.status)
        form.addRow(bb)

    def values(self):
        url = self.e_url.text().strip()
        return (self.e_name.text().strip() or url), url

    def _check(self):
        """Vor dem Speichern prüfen, ob die Adresse ein Stream ist – sonst nachfragen."""
        url = self.values()[1]
        if not url or url == self._orig_url:
            self.accept(); return
        self.bb.setEnabled(False); self.status.setText(tr_("Prüfe die Adresse …"))
        win = self.parent().win if hasattr(self.parent(), "win") else None

        def done(res):
            try:
                self.bb.setEnabled(True); self.status.setText("")
            except RuntimeError:
                return
            kind, detail = res
            if kind == "ok":
                self.accept(); return
            text = {"web": tr_("Unter dieser Adresse liegt eine Webseite, kein Radiostream. Die Stream-Adresse "
                               "steht meist auf der Website des Senders (oft endet sie auf .mp3, .aac, .m3u oder .pls)."),
                    "scheme": tr_("Die Adresse muss mit http:// oder https:// beginnen."),
                    "error": tr_("Der Sender antwortet mit einem Fehler ({0}).").format(detail),
                    "unreachable": tr_("Die Adresse ist gerade nicht erreichbar ({0}).").format(detail)}[kind]
            q = QMessageBox(QMessageBox.Warning, tr_("Radiosender"), text + "\n\n" + tr_("Trotzdem speichern?"),
                            QMessageBox.NoButton, self)
            keep = q.addButton(tr_("Trotzdem speichern"), QMessageBox.AcceptRole)
            q.addButton(tr_("Adresse ändern"), QMessageBox.RejectRole)
            q.exec()
            if q.clickedButton() is keep:
                self.accept()
            else:
                self.e_url.setFocus(); self.e_url.selectAll()
        if win is None:
            done(probe_stream(url)); return
        win.run_job(lambda: probe_stream(url), done, lambda m: done(("unreachable", m)))


class RadioPage(QWidget):
    """Internetradio: eigene Senderliste."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 14, 18, 10); lay.setSpacing(10)
        top = QHBoxLayout()
        badd = QPushButton(tr_("Sender hinzufügen…")); badd.clicked.connect(self.add_station)
        bimp = QPushButton(tr_("Aus Datei importieren (PLS/M3U)…")); bimp.clicked.connect(self.import_file)
        top.addWidget(badd); top.addWidget(bimp); top.addStretch()
        lay.addLayout(top)
        self.list = QListWidget(); self.list.setObjectName("radioList")
        self.list.setIconSize(QSize(44, 44))
        self.list.itemActivated.connect(lambda it: self.play(self.list.row(it)))
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._menu)
        lay.addWidget(self.list, 1)
        self.empty = QLabel(tr_("Noch keine Sender gespeichert.\nFüge einen über „Sender hinzufügen…“ hinzu "
                            "oder importiere eine .pls/.m3u-Datei."))
        self.empty.setObjectName("dim"); self.empty.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.empty)

    def stations(self):
        try:
            return json.loads(self.win.settings.value("radio/stations", "[]") or "[]")
        except ValueError:
            return []

    def _save(self, st):
        self.win.settings.setValue("radio/stations", json.dumps(st))
        self.reload()
        self.win._update_count()

    def count(self):
        return len(self.stations())

    def mark_current(self, url):
        """Den gerade spielenden Sender in der Liste markieren (auch nach „Weiter“/„Zurück“)."""
        for i, stn in enumerate(self.stations()):
            if stn["url"] == url:
                if self.list.currentRow() != i:
                    self.list.setCurrentRow(i)
                    self.list.scrollToItem(self.list.item(i))
                return

    def reload(self):
        self.list.clear()
        icon = QIcon(CoverCache.placeholder(44))
        for stn in self.stations():
            key = album_key("Internetradio", stn["name"])
            pm = QPixmap(str(cover_path(key)))
            it = QListWidgetItem(QIcon(pm) if not pm.isNull() else icon, f"{stn['name']}\n{stn['url']}")
            it.setToolTip(stn["url"])
            self.list.addItem(it)
        self.empty.setVisible(self.list.count() == 0)

    def add_station(self):
        d = StationDialog(self)
        if d.exec() and d.values()[1]:
            name, url = d.values()
            self._save(self.stations() + [{"name": name, "url": url}])

    def edit_station(self, i):
        st = self.stations()
        d = StationDialog(self, st[i]["name"], st[i]["url"])
        if d.exec() and d.values()[1]:
            st[i] = dict(zip(("name", "url"), d.values()))
            self._save(st)

    def delete_station(self, i):
        st = self.stations()
        if QMessageBox.question(self, APP_NAME, tr_("Sender „{0}“ entfernen?").format(st[i]['name'])) == QMessageBox.Yes:
            del st[i]
            self._save(st)

    def import_file(self):
        fn, _ = QFileDialog.getOpenFileName(self, tr_("Senderliste importieren"), str(Path.home()),
                                            tr_("Wiedergabelisten (*.pls *.m3u *.m3u8)"))
        if not fn:
            return
        new = [{"name": title or Path(fn).stem, "url": url} for url, title in read_playlist_file(fn)
               if url.startswith(("http://", "https://"))]
        if not new:
            QMessageBox.information(self, APP_NAME, tr_("In der Datei wurden keine Stream-Adressen gefunden."))
            return
        self._save(self.stations() + new)

    def play(self, i):
        st = self.stations()
        if 0 <= i < len(st):
            # alle Sender in die Wiedergabeliste: „Weiter“/„Zurück“ wechseln dann den Sender wie am Autoradio
            self.win.play_tracks([stream_track(s["url"], s["name"]) for s in st], i)

    def _menu(self, pos):
        it = self.list.itemAt(pos)
        if not it:
            return
        i = self.list.row(it)
        m = QMenu(self.win)
        m.addAction(make_icon("play", 14), tr_("Wiedergeben"), lambda: self.play(i))
        m.addAction(tr_("Bearbeiten…"), lambda: self.edit_station(i))
        m.addAction(tr_("Entfernen"), lambda: self.delete_station(i))
        m.addSeparator()
        m.addAction(tr_("Adresse kopieren"), lambda: QApplication.clipboard().setText(self.stations()[i]["url"]))
        m.exec(self.list.viewport().mapToGlobal(pos))


class GripHandle(QSplitterHandle):
    """Gut greifbarer Teiler: feine Linie, beim Drüberfahren in der Akzentfarbe."""

    def __init__(self, o, parent):
        super().__init__(o, parent)
        self._hover = False
        self.setMouseTracking(True)

    def enterEvent(self, e):
        self._hover = True; self.update(); super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover = False; self.update(); super().leaveEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        x = self.width() // 2
        if self._hover or self.splitter().property("dragging"):
            p.fillRect(QRect(x - 1, 0, 3, self.height()), T.acc(0.75))
        elif not T.seamless:
            p.fillRect(QRect(x, 0, 1, self.height()), T.ov(0.08))
        p.end()

    def mousePressEvent(self, e):
        self.splitter().setProperty("dragging", True); self.update()
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self.splitter().setProperty("dragging", False); self.update()
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self, e):
        self.splitter().parent_win.reset_panel_sizes()


class GripSplitter(QSplitter):
    def __init__(self, win):
        super().__init__(Qt.Horizontal)
        self.parent_win = win
        self.setHandleWidth(7)
        self.setChildrenCollapsible(False)

    def createHandle(self):
        return GripHandle(self.orientation(), self)


class PlayButton(QAbstractButton):
    """Flacher, runder Play-Button in Akzentfarbe."""

    def __init__(self, parent=None, size=46):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        self.playing, self._hover = False, False

    def set_playing(self, v):
        self.playing = v; self.update()

    def enterEvent(self, e):
        self._hover = True; self.update(); super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover = False; self.update(); super().leaveEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        c = QColor(T.accent)
        if self.isDown():
            c = c.darker(120)
        elif self._hover:
            c = c.lighter(115)
            p.setPen(Qt.NoPen); p.setBrush(T.acc(0.25)); p.drawEllipse(QRectF(self.rect()))
        p.setPen(Qt.NoPen); p.setBrush(c); p.drawEllipse(r)
        p.setBrush(T.on_acc)
        cx, cy = r.center().x(), r.center().y()
        k = r.width() / 42.0
        if self.playing:
            p.drawRect(QRectF(cx - 6.5 * k, cy - 7.5 * k, 4.5 * k, 15 * k)); p.drawRect(QRectF(cx + 2 * k, cy - 7.5 * k, 4.5 * k, 15 * k))
        else:
            p.drawPolygon(QPolygonF([QPointF(cx - 4.5 * k, cy - 8.5 * k), QPointF(cx + 8.5 * k, cy),
                                     QPointF(cx - 4.5 * k, cy + 8.5 * k)]))
        p.end()


# ════════════════════════════════════════════════════════════════════════════
#  Kachelansicht (Interpret / Album / Genre)
# ════════════════════════════════════════════════════════════════════════════
ARTIST_MIME = "application/x-neonote-artists"
TRACKS_MIME = "application/x-neonote-tracks"     # Titel ziehen (auf Wiedergabelisten links) – die Titel selbst liegen in
_DRAG_TRACKS = []                                # _DRAG_TRACKS, solange gezogen wird (nur innerhalb von NeoNote)


def start_track_drag(view, tracks, extra=None, pixmap=None):
    """Titel ziehen: auf eine Wiedergabeliste oder „Wiedergabeliste“ (Warteschlange) in der Navigation."""
    global _DRAG_TRACKS
    if not tracks and not extra:
        return
    md = QMimeData()
    if tracks:
        md.setData(TRACKS_MIME, str(len(tracks)).encode())
    for k, v in (extra or {}).items():
        md.setData(k, v)
    drag = QDrag(view); drag.setMimeData(md)
    if pixmap is None and tracks:
        t = tracks[0]
        text = (t.get("title") or Path(str(t.get("path", ""))).stem) if len(tracks) == 1 else \
            tr_("{0} Titel").format(len(tracks))
        f = QFont(view.font()); fm = QFontMetrics(f)
        text = fm.elidedText("♪  " + text, Qt.ElideRight, 320)
        pixmap = QPixmap(fm.horizontalAdvance(text) + 20, fm.height() + 12)
        pixmap.fill(Qt.transparent)
        p = QPainter(pixmap); p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen); p.setBrush(T.accent); p.drawRoundedRect(QRectF(pixmap.rect()), 6, 6)
        p.setFont(f); p.setPen(QColor("#ffffff")); p.drawText(pixmap.rect(), Qt.AlignCenter, text); p.end()
    if pixmap is not None:
        drag.setPixmap(pixmap); drag.setHotSpot(QPoint(-12, -8) if tracks and extra is None else
                                                 QPoint(pixmap.width() // 2, pixmap.height() // 2))
    _DRAG_TRACKS = list(tracks)
    try:
        drag.exec(Qt.CopyAction | Qt.MoveAction, Qt.CopyAction)
    finally:
        _DRAG_TRACKS = []


class GridView(QListView):
    """Kachelansicht. Tippen springt wie im WMP12 zum Eintrag und zeigt ihn oben statt am unteren Rand."""

    can_drag = None          # Funktion: dürfen gerade Interpreten gezogen werden?
    tracks_of = None         # Funktion: Titel der markierten Kacheln (zum Ziehen auf Wiedergabelisten)

    def startDrag(self, actions):
        extra = None
        if self.can_drag and self.can_drag():
            keys = [i.data(ROLE_KEY) for i in self.selectedIndexes()
                    if i.data(ROLE_KIND) == "artist" and i.data(ROLE_KEY) != VARIOUS]
            if keys:
                extra = {ARTIST_MIME: json.dumps(keys).encode("utf-8")}
        tracks = self.tracks_of() if self.tracks_of else []
        if not tracks and not extra:
            return
        pm = None
        idx = self.currentIndex()
        if idx.isValid():
            r = self.visualRect(idx)
            pm = self.viewport().grab(r)
            pm = pm.scaledToWidth(max(60, int(r.width() * 0.6)), Qt.SmoothTransformation)
        start_track_drag(self, tracks, extra or {}, pm)

    def keyboardSearch(self, text):
        before = self.currentIndex()
        super().keyboardSearch(text)
        idx = self.currentIndex()
        if not idx.isValid() or idx == before:
            return
        # Bei einem Buchstaben zur Überschrift dieses Buchstabens, damit der ganze Abschnitt sichtbar ist
        m = self.model()
        r = idx.row()
        if r > 0 and m.index(r - 1, 0).data(ROLE_KIND) == "sep":
            self.scrollTo(m.index(r - 1, 0), QAbstractItemView.PositionAtTop)
        else:
            self.scrollTo(idx, QAbstractItemView.PositionAtTop)


class TileDelegate(QStyledItemDelegate):
    STACK_M = 24            # Rand um das Cover für gedrehte Hintergrund-Cover und Schatten

    def __init__(self, covers, parent=None):
        super().__init__(parent)
        self.covers = covers
        self._stacks = OrderedDict()     # fertig gezeichnete Coverstapel – beim Scrollen nur noch ein drawPixmap
        self._tiles = OrderedDict()      # fertig gezeichnete Kacheln

    # Größe steht als SizeHintRole direkt im Modell (siehe render_grid) – Qt liest sie dann selbst,
    # ohne für jede Kachel Python aufzurufen. Das macht das Ziehen der Fenstergröße deutlich flüssiger.

    def _paint_sep(self, p, opt, idx):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = opt.rect
        f = QFont(opt.font); f.setWeight(QFont.DemiBold)
        p.setFont(f)
        txt = idx.data(Qt.DisplayRole) or ""
        tw = p.fontMetrics().horizontalAdvance(txt)
        tr = QRect(r.left() + 12, r.top() + 10, tw + 2, r.height() - 12)
        p.setPen(T.accent)
        p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, txt)
        y = tr.center().y() + 1
        p.setPen(QPen(T.ov(0.14), 1))
        p.drawLine(tr.right() + 10, y, r.right() - 12, y)
        p.restore()

    def _stack(self, kind, keys, dpr):
        """Coverstapel als Bild aus dem Cache; None, solange noch Cover im Hintergrund laden."""
        keys = tuple(keys[:5]) if kind in ("artist", "genre", "folder", "folderfiles") else tuple(keys[:1])
        ck = (keys, round(dpr * 100), T.accent.name(), self.covers.gen)
        pm = self._stacks.get(ck)
        if pm is not None:
            self._stacks.move_to_end(ck)
            return pm
        pms = [self.covers.peek(k, ART) for k in keys]
        if any(x is None for x in pms):
            return None
        M = self.STACK_M
        pm = QPixmap(round((ART + 2 * M) * dpr), round((ART + 2 * M) * dpr))
        pm.setDevicePixelRatio(dpr); pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        cr = QRect(M, M, ART, ART)
        if len(pms) > 1:
            # Aufgefächerter Stapel wie in WMP12: hintere Cover leicht gedreht
            angles = [-9, 8, -16, 14][:min(4, len(pms) - 1)]
            c = QPointF(cr.center()) + QPointF(0.5, 0.5)
            for i in reversed(range(len(angles))):
                p.save()
                p.translate(c); p.rotate(angles[i]); p.translate(-c)
                self._cover(p, cr, pms[i + 1], dim=0.25 + 0.08 * i)
                p.restore()
        self._cover(p, cr, pms[0])
        p.end()
        self._stacks[ck] = pm
        while len(self._stacks) > 700:
            self._stacks.popitem(last=False)
        return pm

    def _cover(self, p, rect, key, dim=0.0, shadow=True):
        p.setPen(Qt.NoPen)
        if shadow:
            p.setBrush(QColor(0, 0, 0, 80)); p.drawRect(QRectF(rect).translated(2, 3))
        p.drawPixmap(rect, key if isinstance(key, QPixmap) else self.covers.get(key, rect.width()))
        if dim:
            p.fillRect(rect, QColor(0, 0, 0, int(255 * dim)))
        p.setPen(QPen(QColor(255, 255, 255, 50), 1)); p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5))

    @staticmethod
    def _wrap2(fm, text, width):
        """Bricht einen Namen auf höchstens zwei Zeilen um (zweite Zeile mit „…“)."""
        if fm.horizontalAdvance(text) <= width:
            return [text]
        words, line = text.split(), ""
        for i, w in enumerate(words):
            test = (line + " " + w).strip()
            if fm.horizontalAdvance(test) > width and line:
                rest = " ".join(words[i:])
                return [line, fm.elidedText(rest, Qt.ElideRight, width)]
            line = test
        return [fm.elidedText(text, Qt.ElideRight, width)]

    def paint(self, p, opt, idx):
        if idx.data(ROLE_KIND) == "sep":
            self._paint_sep(p, opt, idx)
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = opt.rect.adjusted(3, 3, -3, -3)
        sel, hov = bool(opt.state & QStyle.State_Selected), bool(opt.state & QStyle.State_MouseOver)
        if sel or hov:
            p.setPen(QPen(T.acc(0.6), 1) if sel else Qt.NoPen)
            p.setBrush(T.acc(0.22) if sel else T.ov(0.06))
            p.drawRoundedRect(QRectF(r).adjusted(.5, .5, -.5, -.5), 4, 4)
        kind, keys = idx.data(ROLE_KIND), idx.data(ROLE_COVERS) or [""]
        dpr = p.device().devicePixelRatioF() if p.device() else 1.0
        # Ganze Kachel (Coverstapel, Texte, Sterne) als fertiges Bild – beim Scrollen und beim
        # Ziehen der Fenstergröße wird dann nur noch kopiert statt neu gesetzt.
        text, subs, rating = idx.data(Qt.DisplayRole) or "", tuple(idx.data(ROLE_SUB) or ()), idx.data(ROLE_RATING) or 0
        tk = (kind, tuple(keys[:5]), text, subs, rating, r.width(), r.height(), round(dpr * 100), opt.font.key(),
              T.fg.name(), T.dim.name(), T.accent.name(), self.covers.gen)
        tile = self._tiles.get(tk)
        if tile is None and self._stack(kind, keys, dpr) is not None:
            tile = QPixmap(round(r.width() * dpr), round(r.height() * dpr))
            tile.setDevicePixelRatio(dpr); tile.fill(Qt.transparent)
            q = QPainter(tile)
            q.setRenderHint(QPainter.Antialiasing); q.setRenderHint(QPainter.SmoothPixmapTransform)
            self._paint_content(q, QRect(0, 0, r.width(), r.height()), opt, idx, kind, keys, dpr)
            q.end()
            self._tiles[tk] = tile
            while len(self._tiles) > 600:
                self._tiles.popitem(last=False)
        elif tile is not None:
            self._tiles.move_to_end(tk)
        if tile is not None:
            p.drawPixmap(r.topLeft(), tile)
        else:
            self._paint_content(p, r, opt, idx, kind, keys, dpr)
        p.restore()

    def _paint_content(self, p, r, opt, idx, kind, keys, dpr):
        cr = QRect(r.left() + 16, r.top() + (r.height() - ART) // 2, ART, ART)
        stack = self._stack(kind, keys, dpr)
        if stack is not None:
            p.drawPixmap(cr.topLeft() - QPoint(self.STACK_M, self.STACK_M), stack)
        else:                                            # lädt noch – ruhige Fläche statt Ruckeln
            p.setPen(Qt.NoPen); p.setBrush(T.ov(0.07)); p.drawRect(cr)
        if keys[0].startswith("jf-"):                    # vom Jellyfin-Server: kleines Wolken-Zeichen
            br = QRectF(cr.right() - 22, cr.bottom() - 20, 20, 17)
            p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, 140)); p.drawRoundedRect(br, 4, 4)
            if getattr(self, "_cloud", None) is None:
                self._cloud = make_icon("cloud", 16, QColor("white")).pixmap(16, 16)
            p.drawPixmap(br.adjusted(2, 0, -2, 0).toRect(), self._cloud)
        # Texte rechts neben dem Cover
        tx = cr.right() + 22
        tw = r.right() - tx - 6
        f = QFont(opt.font); f.setWeight(QFont.DemiBold)
        fm = QFontMetrics(f)
        lh = fm.height() + 1
        y = cr.top() - 2
        p.setFont(f); p.setPen(T.fg)
        for line in self._wrap2(fm, idx.data(Qt.DisplayRole) or "", tw):
            p.drawText(QRect(tx, y, tw, lh), Qt.AlignLeft | Qt.AlignVCenter, line)
            y += lh
        f2 = QFont(opt.font)
        fm2 = QFontMetrics(f2)
        p.setFont(f2); p.setPen(T.dim)
        for line in idx.data(ROLE_SUB) or []:
            if y + lh > r.bottom():
                break
            p.drawText(QRect(tx, y, tw, lh), Qt.AlignLeft | Qt.AlignVCenter, fm2.elidedText(line, Qt.ElideRight, tw))
            y += lh
        rating = idx.data(ROLE_RATING) or 0
        if rating and y + lh <= r.bottom() + 2:
            p.setRenderHint(QPainter.Antialiasing)
            for i in range(5):
                poly = star_polygon(tx + 6 + i * 13, y + lh / 2, 5.2)
                fill = max(0.0, min(1.0, rating - i))
                p.setPen(QPen(T.ov(0.3), 0.8)); p.setBrush(Qt.NoBrush); p.drawPolygon(poly)
                if fill > 0:
                    p.save()
                    p.setClipRect(QRectF(tx + 6 + i * 13 - 6, y, 12 * fill, lh))
                    p.setPen(Qt.NoPen); p.setBrush(T.accent); p.drawPolygon(poly)
                    p.restore()


# ════════════════════════════════════════════════════════════════════════════
#  Titelliste im WMP12-Stil (gruppiert nach Album, mit Cover)
# ════════════════════════════════════════════════════════════════════════════
L_, R_ = Qt.AlignLeft | Qt.AlignVCenter, Qt.AlignRight | Qt.AlignVCenter
# key, Überschrift, Standardbreite, Ausrichtung, standardmäßig sichtbar
COLUMNS = [
    ("cover", tr_("Album"), 300, L_, True),
    ("track", tr_("Nr."), 44, R_, True),
    ("title", tr_("Titel"), 280, L_, True),
    ("length", tr_("Länge"), 60, R_, True),
    ("rating", tr_("Bewertung"), 96, L_, True),
    ("artist", tr_("Mitwirkender Interpret"), 190, L_, True),
    ("albumartist", tr_("Albuminterpret"), 170, L_, False),
    ("album", tr_("Albumtitel"), 180, L_, False),
    ("composer", tr_("Komponist"), 150, L_, False),
    ("year", tr_("Jahr"), 55, L_, False),
    ("genre", tr_("Genre"), 120, L_, True),
    ("size", tr_("Größe"), 75, R_, False),
    ("plays", tr_("Wiedergabeanzahl"), 120, R_, False),
    ("type", tr_("Typ"), 50, L_, False),
    ("bitrate", tr_("Bitrate"), 85, R_, False),
    ("disc", tr_("CD"), 40, R_, False),
    ("path", tr_("Dateipfad"), 320, L_, False),
]
COL = {c[0]: i for i, c in enumerate(COLUMNS)}


class TrackModel(QAbstractItemModel):
    """Flache Liste: Kopfzeile pro Album, Titelzeilen, Füllzeilen (damit das Cover ganz sichtbar ist)."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.rows = []      # (art, album, track, k, gruppe, pos)
        self._bold = None
        self.tracks = []
        self.groups = []    # (erste, letzte Titelzeile)
        self.flat = False
        self.orig = []      # bei Wiedergabelisten: Position in der Liste
        self.block_h = None   # Höhe des Albumblocks in px (Cover schrumpft mit der Spalte, Infos ggf. darunter)
        self._src_groups = []

    def set_flat(self, tracks, orig=None):
        """Ungruppierte Liste (sortiert oder Wiedergabeliste)."""
        self.beginResetModel()
        self.flat = True
        la, ja = self.win.local_lib.albums, self.win.jf_lib.albums
        self.rows = [("track", (ja if t.get("remote") else la).get(t.get("akey") or t["cover"]) or {"key": t["cover"], "title": t["album"],
                                                           "artist": t["albumartist"], "year": t.get("year", ""),
                                                           "genre": t.get("genre", "")}, t, 0, -1, i)
                     for i, t in enumerate(tracks)]
        self.tracks, self.groups = list(tracks), []
        self.orig = list(orig) if orig is not None else list(range(len(tracks)))
        self.endResetModel()

    def set_groups(self, groups):
        self.beginResetModel()
        self.flat = False
        rows, tracks, gr = [], [], []
        self._src_groups = groups
        min_rows = math.ceil((self.block_h or (T.cover + 14)) / ROWH)
        for g, (a, tl) in enumerate(groups):
            rows.append(("head", a, None, 0, g, -1))
            first = len(rows)
            for k, t in enumerate(tl):
                rows.append(("track", a, t, k, g, len(tracks)))
                tracks.append(t)
            gr.append((first, len(rows) - 1))
            for k in range(len(tl), max(min_rows, len(tl))):
                rows.append(("pad", a, None, k, g, -1))
        self.rows, self.tracks, self.groups = rows, tracks, gr
        self.endResetModel()

    def refresh(self):
        if self.rows:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self.rows) - 1, len(COLUMNS) - 1))

    def index(self, row, col, parent=QModelIndex()):
        if parent.isValid() or not (0 <= row < len(self.rows)) or not (0 <= col < len(COLUMNS)):
            return QModelIndex()
        return self.createIndex(row, col)

    def parent(self, _idx=QModelIndex()):
        return QModelIndex()

    def hasChildren(self, parent=QModelIndex()):
        return not parent.isValid() and bool(self.rows)

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, _parent=QModelIndex()):
        return len(COLUMNS)

    def headerData(self, section, orient, role=Qt.DisplayRole):
        if orient == Qt.Horizontal:
            if role == Qt.DisplayRole:
                return COLUMNS[section][1]
            if role == Qt.TextAlignmentRole:
                return COLUMNS[section][3]
        return None

    EDITABLE = {"title", "artist", "albumartist", "album", "composer", "year", "genre", "track", "disc"}

    # ItemNeverHasChildren: QTreeView fragt dann beim Layout nicht jede Zeile nach Kindern (große Bibliotheken)
    _F_ON = Qt.ItemIsEnabled | Qt.ItemNeverHasChildren
    _F_SEL = Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsDragEnabled | Qt.ItemNeverHasChildren
    _F_EDIT = Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable | Qt.ItemIsDragEnabled | Qt.ItemNeverHasChildren
    _EDIT_COLS = frozenset(i for i, c in enumerate(COLUMNS) if c[0] in {"title", "artist", "albumartist", "album", "composer", "year", "genre", "track", "disc"})

    def flags(self, idx):
        if idx.isValid():
            r = self.rows[idx.row()]
            if r[0] == "track":
                t = r[2]
                if idx.column() in self._EDIT_COLS and not (t.get("stream") or t.get("missing") or t.get("remote")):
                    return self._F_EDIT
                return self._F_SEL
        return self._F_ON

    def setData(self, idx, value, role=Qt.EditRole):
        if role != Qt.EditRole or not idx.isValid():
            return False
        key = COLUMNS[idx.column()][0]
        row = self.rows[idx.row()]
        if row[0] != "track" or key not in self.EDITABLE:
            return False
        view = self.win.tracks
        sel_rows = sorted({i.row() for i in view.selectionModel().selectedIndexes()})
        targets = [row[2]]
        if key not in ("title", "track") and idx.row() in sel_rows and len(sel_rows) > 1:
            targets = [self.rows[r][2] for r in sel_rows if self.rows[r][0] == "track"]
        QTimer.singleShot(0, lambda: self.win.edit_tags(targets, key, str(value)))
        return True

    def text(self, t, key):
        st = self.win.stats
        if key == "track":
            return str(t.get("track") or "")
        if key == "length":
            return fmt_time(t.get("length"))
        if key == "size":
            return fmt_size(t.get("size"))
        if key == "plays":
            return str(st.plays(t["path"]))
        if key == "bitrate":
            return f"{t['bitrate']} kBit/s" if t.get("bitrate") else ""
        if key in ("rating", "cover"):
            return ""
        return disp(str(t.get(key, "") or ""))

    _ROLES = {int(Qt.DisplayRole), int(Qt.EditRole), int(Qt.TextAlignmentRole), int(Qt.ForegroundRole),
              int(Qt.FontRole), int(Qt.ToolTipRole)}

    def data(self, idx, role=Qt.DisplayRole):
        if int(role) not in self._ROLES or not idx.isValid():   # schnell raus: Qt fragt viele Rollen ab
            return None
        row = self.rows[idx.row()]
        if row[0] != "track":
            return None
        t = row[2]
        key = COLUMNS[idx.column()][0]
        if role == Qt.DisplayRole:
            return self.text(t, key)
        if role == Qt.EditRole:
            v = t.get(key, "")
            return "" if v in (0, None) else str(v)
        if role == Qt.TextAlignmentRole:
            return COLUMNS[idx.column()][3]
        if role in (Qt.ForegroundRole, Qt.FontRole):
            if self.win.cur is None or self.win.cur["t"] is not t:
                return None
            if role == Qt.ForegroundRole:
                return T.accent
            if self._bold is None:
                self._bold = QFont(self.win.tracks.font()); self._bold.setBold(True)
            return self._bold
        if role == Qt.ToolTipRole and key in ("path", "title"):
            return t["path"] if key == "path" else t["title"]
        return None


class TrackDelegate(QStyledItemDelegate):
    def __init__(self, win, parent=None):
        super().__init__(parent)
        self.win = win
        self._blocks = OrderedDict()     # Album-Block (Cover + Infos) einmal zeichnen, beim Scrollen nur ausschneiden

    def sizeHint(self, opt, idx):
        return QSize(super().sizeHint(opt, idx).width(), ROWH)

    def paint(self, p, opt, idx):
        m = idx.model()
        kind, a, t, k, _g, _pos = m.rows[idx.row()]
        key = COLUMNS[idx.column()][0]
        if kind == "head":
            if idx.column() == 0:
                self._paint_head(p, opt.rect, a, opt.font)
            return
        if key == "cover":
            if m.flat:
                self._bg(p, opt, t, idx)
                r = opt.rect
                cs = r.height() - 6
                p.save(); p.setRenderHint(QPainter.SmoothPixmapTransform)
                p.drawPixmap(QRect(r.left() + 6, r.top() + 3, cs, cs), self.win.covers.get(a["key"], cs))
                p.setPen(T.fg); p.setFont(opt.font)
                tr = QRect(r.left() + cs + 14, r.top(), r.width() - cs - 18, r.height())
                p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(a["title"], Qt.ElideRight, tr.width()))
                p.restore()
                return
            self._paint_cover_slice(p, opt.rect, a, k, opt.font)
            return
        if kind == "pad":
            return
        if key == "rating":
            self._bg(p, opt, t, idx)
            draw_stars(p, opt.rect, self.win.stats.rating(t["path"]))
            return
        # Normale Textzelle – selbst gezeichnet (deutlich schneller als der Stylesheet-Weg, wichtig fürs Scrollen)
        cur = self._bg(p, opt, t, idx)
        txt = m.text(t, key)
        if txt:
            if cur:
                if self._bold is None or self._bold.pointSizeF() != opt.font.pointSizeF():
                    self._bold = QFont(opt.font); self._bold.setWeight(QFont.DemiBold)
                p.setFont(self._bold)
            else:
                p.setFont(opt.font)
            p.setPen(T.accent if cur and not opt.state & QStyle.State_Selected else T.fg if not t.get("missing") else T.dim)
            tr = opt.rect.adjusted(6, 0, -6, 0)
            p.drawText(tr, int(COLUMNS[idx.column()][3]) | int(Qt.AlignVCenter),
                       p.fontMetrics().elidedText(txt, Qt.ElideRight, tr.width()))

    _bold = None

    def _bg(self, p, opt, t, idx):
        """Zellhintergrund: Auswahl, Hover und der gerade laufende Titel (deutlich hervorgehoben)."""
        cur = self.win.cur is not None and self.win.cur["t"] is t
        r = opt.rect
        if opt.state & QStyle.State_Selected:
            p.fillRect(r, T.acc(0.34 if cur else 0.28))
        elif cur:
            p.fillRect(r, T.acc(0.12))
        elif opt.state & QStyle.State_MouseOver and not getattr(self.win.tracks, "_hover_cover", False):
            p.fillRect(r, T.ov(0.06))      # nicht, solange die Maus über dem Album-Block (Cover + Infos) steht
        if cur:
            view = self.win.tracks
            hh = view.header()
            first = -1
            for v in range(0 if idx.model().flat else 1, hh.count()):
                li = hh.logicalIndex(v)
                if not hh.isSectionHidden(li):
                    first = li
                    break
            if idx.column() == first:                       # Akzentbalken am Zeilenanfang
                p.fillRect(QRect(r.left(), r.top() + 3, 3, r.height() - 6), T.accent)
        return cur

    def _paint_head(self, p, r, a, font):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        f = QFont(font); f.setWeight(QFont.DemiBold)
        p.setFont(f)
        txt = a["title"]
        tw = min(p.fontMetrics().horizontalAdvance(txt), r.width() - 60)
        txt = p.fontMetrics().elidedText(txt, Qt.ElideRight, tw + 1)
        tr = QRect(r.left() + 10, r.top() + 4, tw + 4, r.height() - 4)
        p.setPen(T.accent)
        p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, txt)
        y = tr.center().y() + 1
        p.setPen(QPen(T.ov(0.12), 1))
        p.drawLine(tr.right() + 10, y, r.right() - 8, y)
        p.restore()

    def _paint_cover_slice(self, p, rect, a, k, font):
        """Zeichnet den Teil des Album-Blocks (Cover + Infos), der in diese Zeile fällt."""
        dpr = p.device().devicePixelRatioF() if p.device() else 1.0
        W, H = rect.width(), rect.height()
        S, beside, bh = album_block(W)
        bh = max(bh, S + 14, 4 * 20 + 8) + H
        ck = (a["key"], W, H, round(dpr * 100), font.key(), self.win.covers.gen, a["title"], a["artist"], a["genre"], a["year"], a.get("edition"))
        pm = self._blocks.get(ck)
        if pm is None:
            cov = self.win.covers.peek(a["key"], S)
            if cov is None:                              # Cover lädt noch: ohne Cache zeichnen, Platzhalterfläche
                p.save(); p.setClipRect(rect); p.translate(rect.left(), rect.top() - k * H)
                self._draw_block(p, W, S, beside, a, font, None)
                p.restore()
                return
            pm = QPixmap(max(1, round(W * dpr)), max(1, round(bh * dpr)))
            pm.setDevicePixelRatio(dpr); pm.fill(Qt.transparent)
            q = QPainter(pm)
            self._draw_block(q, W, S, beside, a, font, cov)
            q.end()
            self._blocks[ck] = pm
            while len(self._blocks) > 160:
                self._blocks.popitem(last=False)
        src = QRectF(0, k * H * dpr, W * dpr, H * dpr)
        if src.top() < pm.height():
            p.drawPixmap(QRectF(rect), pm, src)

    def _draw_block(self, p, W, S, beside, a, font, cov):
        p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        cr = QRect(10, 6, S, S)
        p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, 60)); p.drawRect(QRectF(cr).translated(2, 2))
        if cov is not None:
            p.drawPixmap(cr, cov)
        else:
            p.setBrush(T.ov(0.07)); p.drawRect(cr)
        p.setPen(QPen(T.ov(0.12), 1)); p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(cr).adjusted(.5, .5, -.5, -.5))
        tx, ty, tw, lh = block_text_geom(W, S, beside)
        if tw > 30:
            for i, (txt, fnt, col) in enumerate(block_lines(a, font)):
                p.setFont(fnt); p.setPen(col)
                lr = QRect(tx, ty + i * lh, tw, lh)
                p.drawText(lr, Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(fnt).elidedText(txt, Qt.ElideRight, tw))

    def editorEvent(self, event, model, opt, idx):
        if (COLUMNS[idx.column()][0] == "rating" and event.type() == QEvent.MouseButtonRelease
                and model.rows[idx.row()][0] == "track"):
            t = model.rows[idx.row()][2]
            x = event.position().x() - opt.rect.left() - 2
            n = max(0, min(5, int(x // 16) + 1)) if x >= 0 else 0
            self.win.set_rating([t], 0 if n == self.win.stats.rating(t["path"]) else n)
            return True
        return super().editorEvent(event, model, opt, idx)


def cover_size_for(col_width):
    return int(max(40, min(T.cover, col_width - 20)))


def block_text_geom(W, S, beside):
    """Lage der Infozeilen im Album-Block: x, y der ersten Zeile, Breite, Zeilenhöhe."""
    cr = QRect(10, 6, S, S)
    if beside:
        return cr.right() + 14, 4, W - cr.right() - 20, 20
    return cr.left(), cr.bottom() + 6, W - cr.left() - 6, 18     # schmale Spalte: Infos unter dem Cover


def block_lines(a, font):
    """Die vier Infozeilen neben dem Cover: (Text, Schrift, Farbe). Album, Interpret, Genre, Jahr."""
    f = QFont(font)
    fb = QFont(f); fb.setWeight(QFont.DemiBold)
    return [(disp(a["title"]), fb, T.fg), (disp(a["artist"]), f, T.fg),
            (disp(a["genre"]) or tr_("Unbekanntes Genre"), f, T.dim),
            ((a["year"] or tr_("Unbekanntes Jahr")) + (f" · {a['edition']}" if a.get("edition") else ""), f, T.dim)]


def album_block(col_width):
    """Covergröße, ob die Albuminfos daneben oder darunter stehen, und die Höhe des ganzen Blocks."""
    S = cover_size_for(col_width)
    beside = col_width - S - 30 >= 110
    return S, beside, (S + 14 if beside else S + 14 + 4 * 18 + 4)


class TrackView(QTreeView):
    play_album = Signal(object)

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setRootIsDecorated(False)
        self.setUniformRowHeights(True)
        self.setItemsExpandable(False)
        # kein Fokusrahmen über die ganze Zeile (sah aus wie eine hängengebliebene Markierung)
        self.setAllColumnsShowFocus(False)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setMouseTracking(True)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(ROWH * 2)
        self.setEditTriggers(QAbstractItemView.EditKeyPressed | QAbstractItemView.SelectedClicked)
        self.setItemDelegate(TrackDelegate(win, self))
        hh = self.header()
        hh.setSectionsMovable(True)
        hh.setStretchLastSection(False)
        hh.setMinimumSectionSize(30)
        hh.setContextMenuPolicy(Qt.CustomContextMenu)
        hh.customContextMenuRequested.connect(self._header_menu)
        hh.setSectionsClickable(True)
        hh.sectionClicked.connect(lambda c: self.win.sort_by(c))
        hh.sectionMoved.connect(self._keep_cover_first)
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setDropIndicatorShown(False)
        self.setDragEnabled(True)              # Titel auf Wiedergabelisten links ziehen
        self._drop_row = -1

    def startDrag(self, actions):
        start_track_drag(self, self.selected_tracks())

    # ── Cover per Drag & Drop ändern (wie im WMP12) ───────────────────────
    def _album_at(self, pos):
        idx = self.indexAt(pos)
        if not idx.isValid():
            return None
        row = self.model().rows[idx.row()]
        a = row[1]
        return a if isinstance(a, dict) and a.get("tracks") else None

    def dragEnterEvent(self, e):
        if mime_has_image(e.mimeData()):
            e.acceptProposedAction()
            return
        e.ignore()

    def dragMoveEvent(self, e):
        if mime_has_image(e.mimeData()) and self._album_at(e.position().toPoint()):
            e.acceptProposedAction()
            return
        e.ignore()

    def dropEvent(self, e):
        a = self._album_at(e.position().toPoint())
        data = image_from_mime(e.mimeData()) if a else None
        if a and data:
            e.acceptProposedAction()
            self.win.set_album_cover(a, data)
            return
        e.ignore()

    def setup_columns(self, settings):
        hh = self.header()
        state = settings.value("trackview/header")
        if not (state and hh.restoreState(state)):
            for i, (_k, _t, w, _al, vis) in enumerate(COLUMNS):
                hh.resizeSection(i, w)
                hh.setSectionHidden(i, not vis)
        hh.setSectionHidden(0, False)
        self._keep_cover_first()

    def _keep_cover_first(self, *_):
        hh = self.header()
        if hh.visualIndex(0) != 0:
            hh.moveSection(hh.visualIndex(0), 0)

    def _header_menu(self, pos):
        hh = self.header()
        m = QMenu(self)
        m.addSection(tr_("Spalten auswählen"))
        for i, (_k, title, *_r) in enumerate(COLUMNS):
            if i == 0:
                continue
            a = m.addAction(title)
            a.setCheckable(True)
            a.setChecked(not hh.isSectionHidden(i))
            a.toggled.connect(lambda on, i=i: self._toggle_col(i, on))
        m.addSeparator()
        m.addAction(tr_("Standardspalten wiederherstellen"), self._reset_cols)
        m.exec(hh.mapToGlobal(pos))

    def _toggle_col(self, i, on):
        hh = self.header()
        hh.setSectionHidden(i, not on)
        if on and hh.sectionSize(i) < 30:
            hh.resizeSection(i, COLUMNS[i][2])
        self.win.settings.setValue("trackview/header", hh.saveState())

    def _reset_cols(self):
        hh = self.header()
        for i, (_k, _t, w, _al, vis) in enumerate(COLUMNS):
            hh.moveSection(hh.visualIndex(i), i)
            hh.resizeSection(i, w if i else T.cover + 170)
            hh.setSectionHidden(i, not vis)
        self.win.settings.setValue("trackview/header", hh.saveState())

    def apply_spans(self):
        """Album-Überschriften zeichnet drawRow über die ganze Zeilenbreite selbst. Echte Qt-Spans
        (setFirstColumnSpanned) sind bei großen Bibliotheken sehr langsam – daher keine."""
        return

    def drawRow(self, p, opt, idx):
        # Füllzeilen unter dem Cover und Album-Überschriften: keine Hover-/Auswahl-/Fokusfläche
        m = self.model()
        kind = m.rows[idx.row()][0] if not m.flat and 0 <= idx.row() < len(m.rows) else None
        if kind in ("pad", "head"):
            i0 = m.index(idx.row(), 0)
            o = QStyleOptionViewItem(opt)
            if kind == "pad":
                o.rect = QRect(self.columnViewportPosition(0), opt.rect.top(), self.columnWidth(0), opt.rect.height())
            o.state &= ~(QStyle.State_Selected | QStyle.State_MouseOver | QStyle.State_HasFocus)
            self.itemDelegate().paint(p, o, i0)
            return
        if kind == "track":
            # Hover- und Auswahlfläche nur über den Titelspalten, nicht über dem Albumcover-Block
            ci = COL.get("cover", 0)
            if not self.header().isSectionHidden(ci):
                x, cw = self.columnViewportPosition(ci), self.columnWidth(ci)
                cover = QRect(x, opt.rect.top(), cw, opt.rect.height())
                p.save()
                p.setClipRegion(QRegion(opt.rect) - QRegion(cover))
                super().drawRow(p, opt, idx)
                p.restore()
                o = QStyleOptionViewItem(opt)
                o.rect = cover
                o.state &= ~(QStyle.State_Selected | QStyle.State_MouseOver | QStyle.State_HasFocus)
                self.itemDelegate().paint(p, o, m.index(idx.row(), ci))
                return
        super().drawRow(p, opt, idx)

    def _group_at(self, idx):
        if idx.isValid() and idx.column() == 0 and not self.model().flat:
            row = self.model().rows[idx.row()]
            if row[0] in ("track", "pad"):
                return row
        return None

    def info_line_at(self, pos):
        """Index der Infozeile neben dem Cover unter der Maus (0 Album, 1 Interpret, 2 Genre, 3 Jahr) oder None."""
        idx = self.indexAt(pos)
        row = self._group_at(idx)
        if not row:
            return None
        rect = self.visualRect(idx)
        W, H = self.columnWidth(idx.column()), rect.height()
        S, beside, _bh = album_block(W)
        tx, ty, tw, lh = block_text_geom(W, S, beside)
        x, y = pos.x() - rect.left(), row[3] * H + pos.y() - rect.top()
        i = int((y - ty) // lh) if y >= ty else -1
        return i if 0 <= i < 4 and tx <= x <= tx + tw else None

    def _info_link_at(self, pos):
        """Welche Infozeile neben dem Cover liegt unter der Maus? → Ansicht, die ein Klick öffnet, sonst None."""
        idx = self.indexAt(pos)
        row = self._group_at(idx)
        if not row:
            return None
        a, k = row[1], row[3]
        rect = self.visualRect(idx)
        W, H = self.columnWidth(idx.column()), rect.height()
        S, beside, _bh = album_block(W)
        tx, ty, tw, lh = block_text_geom(W, S, beside)
        x, y = pos.x() - rect.left(), k * H + pos.y() - rect.top()
        i = int((y - ty) // lh) if y >= ty else -1
        if not 0 <= i < 4 or x < tx:
            return None
        txt, fnt, _col = block_lines(a, self.font())[i]
        if x > tx + min(tw, QFontMetrics(fnt).horizontalAdvance(txt)):
            return None
        pre = "jf:" if self.win._src == "jf" else ""
        if i == 0:
            return pre + "album:" + a["key"]
        if i == 1:
            return pre + "artist:" + a["artist"]
        if i == 2:
            return (pre + "genre:" + a["genre"]) if a["genre"] else None
        return (pre + "year:" + a["year"]) if a["year"] else None

    def viewportEvent(self, e):
        # Über dem Album-Block keine Zeile als „unter der Maus“ melden – sonst leuchten rechts die Titel mit auf
        if e.type() in (QEvent.HoverMove, QEvent.HoverEnter) and not self.model().flat and \
                self.columnAt(int(e.position().x())) == COL.get("cover", 0):
            fake = QHoverEvent(e.type(), QPointF(-10, -10), e.globalPosition(), e.oldPosF(), e.modifiers())
            return super().viewportEvent(fake)
        return super().viewportEvent(e)

    def mouseMoveEvent(self, e):
        pos = e.position().toPoint()
        in_cover = not self.model().flat and self.columnAt(pos.x()) == COL.get("cover", 0)
        if in_cover != getattr(self, "_hover_cover", False):
            self._hover_cover = in_cover
            self.viewport().update()
        link = self._info_link_at(pos)
        if link and link != self.win.state:
            if not getattr(self, "_link_cursor", False):
                self.viewport().setCursor(Qt.PointingHandCursor); self._link_cursor = True
        elif getattr(self, "_link_cursor", False):
            self.viewport().unsetCursor(); self._link_cursor = False
        super().mouseMoveEvent(e)

    def leaveEvent(self, e):
        if getattr(self, "_link_cursor", False):
            self.viewport().unsetCursor(); self._link_cursor = False
        self._hover_cover = False
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and not e.modifiers():
            link = self._info_link_at(e.position().toPoint())
            if link and link != self.win.state:
                self.viewport().unsetCursor(); self._link_cursor = False
                QTimer.singleShot(0, lambda: self.win.navigate(link))
                return
        row = self._group_at(self.indexAt(e.position().toPoint()))
        if row and e.button() in (Qt.LeftButton, Qt.RightButton):
            first, last = self.model().groups[row[4]]
            if last >= first:
                m = self.model()
                sel = QItemSelection(m.index(first, 0), m.index(last, len(COLUMNS) - 1))
                self.selectionModel().select(sel, QItemSelectionModel.ClearAndSelect)
                self.selectionModel().setCurrentIndex(m.index(first, 1), QItemSelectionModel.NoUpdate)
            if e.button() == Qt.RightButton:
                super().mousePressEvent(e)
            return
        super().mousePressEvent(e)

    def mouseDoubleClickEvent(self, e):
        row = self._group_at(self.indexAt(e.position().toPoint()))
        if row:
            self.play_album.emit(row[1])
            return
        super().mouseDoubleClickEvent(e)

    def selected_tracks(self):
        m = self.model()
        rows = sorted({i.row() for i in self.selectionModel().selectedIndexes()})
        return [m.rows[r][2] for r in rows if m.rows[r][0] == "track"]


# ════════════════════════════════════════════════════════════════════════════
#  Wiedergabeliste
# ════════════════════════════════════════════════════════════════════════════
class QueueDelegate(QStyledItemDelegate):
    def __init__(self, win, parent=None):
        super().__init__(parent)
        self.win = win

    def sizeHint(self, opt, _idx):
        return QSize(opt.rect.width(), 44)

    def paint(self, p, opt, idx):
        e = self.win.entry_of(idx.data(Qt.UserRole))
        if e is None:
            return
        p.save()
        t, r = e["t"], opt.rect
        cur = e is self.win.cur
        if opt.state & QStyle.State_Selected:
            p.fillRect(r, T.acc(0.28))
        elif opt.state & QStyle.State_MouseOver:
            p.fillRect(r, T.ov(0.06))
        if cur:
            p.fillRect(QRect(r.left(), r.top() + 6, 3, r.height() - 12), T.accent)
        f = QFont(opt.font); f.setBold(cur)
        tr = QRect(r.left() + 12, r.top() + 5, r.width() - 66, 18)
        p.setFont(f); p.setPen(T.accent if cur else T.fg)
        p.drawText(tr, L_, QFontMetrics(f).elidedText(t["title"], Qt.ElideRight, tr.width()))
        f2 = QFont(opt.font); f2.setPointSizeF(max(7.0, f2.pointSizeF() - 1))
        p.setFont(f2); p.setPen(T.dim)
        ar = tr.translated(0, 18)
        p.drawText(ar, L_, QFontMetrics(f2).elidedText(disp(t["artist"]), Qt.ElideRight, ar.width()))
        p.drawText(QRect(r.right() - 54, r.top() + 5, 44, 18), R_, fmt_time(t["length"]))
        p.restore()


# ════════════════════════════════════════════════════════════════════════════
#  Einstellungsdialog „Darstellung“
# ════════════════════════════════════════════════════════════════════════════
class ThemePage(QWidget):
    """Reiter „Darstellung“ – Änderungen werden sofort als Vorschau übernommen."""

    def __init__(self, win, theme):
        super().__init__()
        self.win = win
        self.t = dict(theme)
        form = QFormLayout(self)
        form.setSpacing(12)
        form.setContentsMargins(16, 16, 16, 16)
        self.acc_row, self.acc_btns = self._swatches(ACCENTS, "accent")
        form.addRow(tr_("Akzentfarbe"), self.acc_row)
        self.bg_row, self.bg_btns = self._swatches(BACKGROUNDS, "bg")
        form.addRow(tr_("Hintergrund"), self.bg_row)
        orow = QHBoxLayout()
        self.op = QSlider(Qt.Horizontal); self.op.setRange(35, 100); self.op.setValue(self.t["opacity"])
        self.op_lbl = QLabel(f"{self.t['opacity']} %"); self.op_lbl.setFixedWidth(44)
        self.op.valueChanged.connect(self._opacity)
        orow.addWidget(self.op, 1); orow.addWidget(self.op_lbl)
        form.addRow(tr_("Deckkraft"), orow)
        self.blur = QCheckBox(tr_("Hintergrund weichzeichnen") + ("" if IS_WIN else tr_(" (KDE Plasma)")))
        self.blur.setChecked(self.t["blur"])
        self.blur.toggled.connect(lambda v: self._set("blur", v))
        self.blur_hint = QLabel(); self.blur_hint.setWordWrap(True); self.blur_hint.setObjectName("hint")
        form.addRow("", self.blur)
        form.addRow("", self.blur_hint)
        if not glass_supported():                 # GNOME & Co.: deckend, Regler und Häkchen ohne Wirkung
            self.op.setEnabled(False); self.op_lbl.setEnabled(False); self.blur.setEnabled(False)
        if IS_WIN:
            self.blurmove = QCheckBox(tr_("Weichzeichner beim Verschieben pausieren (für ältere Rechner)"))
            self.blurmove.setChecked(win.settings.value("ui/blur_pause_move", False, type=bool))
            self.blurmove.setToolTip(tr_("Verschiebt sich das Fenster ruckelig, schaltet NeoNote den Weichzeichner nur "
                                         "während des Verschiebens und Größenänderns kurz aus."))
            self.blurmove.toggled.connect(lambda v: win.settings.setValue("ui/blur_pause_move", v))
            self.blurmove.setEnabled(self.t["blur"])
            self.blur.toggled.connect(self.blurmove.setEnabled)
            form.addRow("", self.blurmove)
        self.cov = QComboBox()
        self.cov.addItems([n for n, _ in COVER_SIZES]); self.cov.setCurrentIndex(self.t["cover"])
        self.cov.currentIndexChanged.connect(lambda i: self._set("cover", i))
        form.addRow(tr_("Covergröße in Titellisten"), self.cov)
        self.navsel = QComboBox(); self.navsel.addItems([tr_("Neutral (grau)"), tr_("Akzentfarbe")])
        self.navsel.setCurrentIndex(int(self.t.get("navsel", 0)))
        self.navsel.currentIndexChanged.connect(lambda i: self._set("navsel", i))
        form.addRow(tr_("Markierung in der Navigation"), self.navsel)
        self.seam = QCheckBox(tr_("Eine durchgehende Fläche (keine Trennlinien zwischen den Bereichen)"))
        self.seam.setChecked(bool(self.t.get("seamless", True)))
        self.seam.toggled.connect(lambda v: self._set("seamless", v))
        form.addRow("", self.seam)
        self.cmdb = QCheckBox(tr_("Befehlsleiste anzeigen (Organisieren, Alle wiedergeben …)"))
        self.cmdb.setChecked(bool(self.t.get("cmdbar", True)))
        self.cmdb.toggled.connect(lambda v: self._set("cmdbar", v))
        form.addRow("", self.cmdb)
        self.frameless = QCheckBox(tr_("Eigene Fensterleiste (ohne Systemrahmen)"))
        self.frameless.setChecked(win.frameless)
        self.frameless.toggled.connect(lambda v: win.set_frameless(v))
        fh = QLabel(tr_("Verschieben über die obere Leiste, Doppelklick maximiert, Größe ändern an den Fensterrändern."))
        fh.setObjectName("hint"); fh.setWordWrap(True)
        form.addRow(tr_("Fenster"), self.frameless)
        form.addRow("", fh)
        self.glassdlg = QCheckBox(tr_("Dialoge im selben Look (durchscheinend, eigene Titelleiste)"))
        self.glassdlg.setChecked(win.settings.value("ui/glass_dialogs", True, type=bool))
        self.glassdlg.setEnabled(win.frameless)
        self.frameless.toggled.connect(self.glassdlg.setEnabled)
        self.glassdlg.toggled.connect(lambda v: win.settings.setValue("ui/glass_dialogs", v))
        gh = QLabel(tr_("Gilt für Einstellungen, Equalizer, Rückfragen und alle anderen Dialoge, ab dem nächsten Öffnen."))
        gh.setObjectName("hint"); gh.setWordWrap(True)
        form.addRow("", self.glassdlg)
        form.addRow("", gh)
        self.np_hide = QCheckBox(tr_("Steuerung und Titelleiste ausblenden, wenn die Maus das Fenster verlässt"))
        self.np_hide.setChecked(win.settings.value("ui/np_autohide", True, type=bool))
        self.np_hide.toggled.connect(lambda v: (win.settings.setValue("ui/np_autohide", v), win._sync_overlay()))
        self.np_size = QCheckBox(tr_("Eigene Fenstergröße für „Wird gespielt“ merken (wie im WMP12)"))
        self.np_size.setChecked(win.settings.value("ui/np_own_size", True, type=bool))
        self.np_size.toggled.connect(lambda v: win.settings.setValue("ui/np_own_size", v))
        form.addRow(tr_("„Wird gespielt“"), self.np_hide)
        form.addRow("", self.np_size)
        self.tips = QCheckBox(tr_("Kurzinfos über Buttons und Symbolen anzeigen"))
        self.tips.setChecked(win.settings.value("ui/tips_buttons", True, type=bool))
        self.tips.toggled.connect(lambda v: win.settings.setValue("ui/tips_buttons", v))
        form.addRow("", self.tips)
        self.tipslist = QCheckBox(tr_("Kurzinfos über Titeln und Alben in Listen anzeigen"))
        self.tipslist.setChecked(win.settings.value("ui/tips_lists", False, type=bool))
        self.tipslist.toggled.connect(lambda v: win.settings.setValue("ui/tips_lists", v))
        form.addRow("", self.tipslist)
        self.glasstip = QCheckBox(tr_("Kurzinfos und Menüs im selben Look (durchscheinend, runde Ecken)"))
        self.glasstip.setChecked(win.settings.value("ui/glass_tooltips", True, type=bool))
        self.glasstip.setEnabled(win.frameless)
        self.frameless.toggled.connect(self.glasstip.setEnabled)
        self.glasstip.toggled.connect(lambda v: win.settings.setValue("ui/glass_tooltips", v))
        form.addRow("", self.glasstip)
        self.anim = QCheckBox(tr_("Fenster beim Öffnen und Schließen animieren"))
        self.anim.setChecked(win.settings.value("ui/animations", True, type=bool))
        self.anim.toggled.connect(lambda v: win.settings.setValue("ui/animations", v))
        form.addRow("", self.anim)
        # Sprache (wirkt nach einem Neustart)
        self.lang = QComboBox()
        for code, name in LANGUAGES:
            self.lang.addItem(tr_(name) if code == "auto" else name, code)
        cur = win.settings.value("ui/lang", "auto") or "auto"
        self.lang.setCurrentIndex(max(0, self.lang.findData(cur)))
        lrow = QHBoxLayout(); lrow.addWidget(self.lang, 1)
        self.lang_restart = QPushButton(tr_("Jetzt neu starten")); self.lang_restart.hide()
        self.lang_restart.clicked.connect(win.restart_app)
        lrow.addWidget(self.lang_restart)

        def lang_changed(_i):
            win.settings.setValue("ui/lang", self.lang.currentData())
            self.lang_restart.show()
            self.lang_hint.setText(tr_("Die neue Sprache gilt nach einem Neustart von NeoNote."))
        self.lang.currentIndexChanged.connect(lang_changed)
        form.addRow(tr_("Sprache"), lrow)
        self.lang_hint = QLabel(""); self.lang_hint.setObjectName("hint"); self.lang_hint.setWordWrap(True)
        form.addRow("", self.lang_hint)
        reset = QPushButton(tr_("Standardfarben"))
        reset.clicked.connect(self._defaults)
        form.addRow("", reset)
        self._sync()

    def _swatches(self, items, key):
        w = QWidget(); lay = QHBoxLayout(w); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(6)
        btns = []
        for name, col in items:
            b = QToolButton(); b.setFixedSize(26, 26); b.setToolTip(name); b.setProperty("col", col)
            b.clicked.connect(lambda _=False, c=col: self._set(key, c))
            lay.addWidget(b); btns.append(b)
        more = QToolButton(); more.setText("…"); more.setToolTip(tr_("Eigene Farbe wählen")); more.setFixedSize(26, 26)
        more.clicked.connect(lambda: self._pick(key))
        lay.addWidget(more); lay.addStretch()
        return w, btns

    def _pick(self, key):
        c = QColorDialog.getColor(QColor(self.t[key]), self, tr_("Farbe wählen"))
        if c.isValid():
            self._set(key, c.name())

    def _opacity(self, v):
        self.op_lbl.setText(f"{v} %")
        self.t["opacity"] = v
        self.win.apply_theme(self.t)             # nur Deckkraft geändert → nur neu zeichnen (schnell)

    def _set(self, key, val):
        self.t[key] = val
        self.win.apply_theme(self.t)
        self._sync()

    def _defaults(self):
        self.t = dict(DEFAULT_THEME)
        for w in (self.op, self.cov, self.blur, self.navsel, self.seam, self.cmdb):
            w.blockSignals(True)
        self.op.setValue(self.t["opacity"]); self.cov.setCurrentIndex(self.t["cover"]); self.blur.setChecked(self.t["blur"])
        self.navsel.setCurrentIndex(self.t["navsel"])
        self.seam.setChecked(self.t["seamless"]); self.cmdb.setChecked(self.t["cmdbar"])
        for w in (self.op, self.cov, self.blur, self.navsel, self.seam, self.cmdb):
            w.blockSignals(False)
        self.op_lbl.setText(f"{self.t['opacity']} %")
        self.win.apply_theme(self.t)
        self._sync()

    def _sync(self):
        for btns, key in ((self.acc_btns, "accent"), (self.bg_btns, "bg")):
            for b in btns:
                col = b.property("col")
                on = col.lower() == str(self.t[key]).lower()
                ring = css(T.fg) if on else css(T.ov(0.15))
                b.setStyleSheet(f"QToolButton {{ background: {col}; border: 2px solid {ring}; border-radius: 13px; }}")
        if not glass_supported():
            self.blur_hint.setText(tr_("Dein Desktop unterstützt keine durchscheinenden Fenster mit Weichzeichner – "
                                       "NeoNote bleibt deshalb deckend. Das geht unter KDE Plasma und Windows."))
        elif not self.t["blur"]:
            self.blur_hint.setText("")
        elif IS_WIN:
            self.blur_hint.setText(tr_("Aktiv. Wirkt, wenn die Deckkraft unter 100 % liegt und in Windows "
                                   "„Transparenzeffekte“ eingeschaltet sind."))
        elif QGuiApplication.platformName() == "xcb":
            self.blur_hint.setText(tr_("Aktiv. Wirkt, wenn die Deckkraft unter 100 % liegt und der KWin-Effekt "
                                   "„Unschärfe“ eingeschaltet ist."))
        else:
            self.blur_hint.setText(tr_("Wird beim nächsten Start des Players aktiviert (läuft dann über XWayland)."))


# ── Intelligente Wiedergabelisten ────────────────────────────────────────
# Regeln wie im WMP12 („Genre enthält Rock“, „Bewertung mindestens 4“, „nicht gespielt in den letzten 30 Tagen“).
# Gespeichert in smart_playlists.json; die Titel werden bei jedem Öffnen neu ermittelt.
def smart_fields():
    return [("artist", tr_("Interpret"), "text"), ("albumartist", tr_("Albuminterpret"), "text"),
            ("album", tr_("Album"), "text"), ("title", tr_("Titel"), "text"), ("genre", tr_("Genre"), "text"),
            ("year", tr_("Jahr"), "num"), ("rating", tr_("Bewertung (Sterne)"), "num"),
            ("plays", tr_("Wiedergaben"), "num"), ("last", tr_("Zuletzt gespielt"), "days"),
            ("added", tr_("Hinzugefügt"), "days"), ("length", tr_("Länge (Minuten)"), "num"),
            ("ext", tr_("Dateityp"), "text"), ("folder", tr_("Ordner"), "text")]


def smart_ops(kind):
    if kind == "text":
        return [("contains", tr_("enthält")), ("not_contains", tr_("enthält nicht")), ("is", tr_("ist")),
                ("is_not", tr_("ist nicht")), ("starts", tr_("beginnt mit"))]
    if kind == "num":
        return [("ge", tr_("mindestens")), ("le", tr_("höchstens")), ("eq", tr_("gleich")),
                ("ne", tr_("ungleich")), ("between", tr_("zwischen"))]
    return [("within", tr_("in den letzten … Tagen")), ("not_within", tr_("nicht in den letzten … Tagen")),
            ("never", tr_("noch nie"))]


SMART_SORTS = ["random", "plays", "last", "rating", "added", "artist", "title", "year"]


def smart_sort_label(k):
    return {"random": tr_("Zufällig"), "plays": tr_("Meistgespielt zuerst"), "last": tr_("Zuletzt gespielt zuerst"),
            "rating": tr_("Beste Bewertung zuerst"), "added": tr_("Zuletzt hinzugefügt zuerst"),
            "artist": tr_("Interpret, Album, Titelnummer"), "title": tr_("Titel A–Z"),
            "year": tr_("Neuestes Jahr zuerst")}[k]


def _num(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def smart_value(t, key, stats, now):
    """Wert eines Titels für ein Regelfeld. Texte klein geschrieben, Zeiten als „vor wie vielen Tagen“ (None = nie)."""
    if key in ("artist", "albumartist", "album", "title", "genre"):
        v = t.get(key) or (t.get("artist") if key == "albumartist" else "")
        return disp(str(v or "")).casefold()
    if key == "ext":
        return Path(t["path"]).suffix.lstrip(".").casefold()
    if key == "folder":
        return str(Path(t["path"]).parent).casefold()
    if key == "year":
        return to_num(t.get("year"))
    if key == "rating":
        return stats.rating(t["path"])
    if key == "plays":
        return stats.plays(t["path"])
    if key == "length":
        return (t.get("length") or 0) / 60
    if key == "last":
        ts = stats.last(t["path"])
        return (now - ts) / 86400 if ts else None
    if key == "added":
        ts = t.get("mtime") or 0
        return (now - ts) / 86400 if ts else None
    return None


def smart_rule_ok(rule, t, stats, now, kinds):
    key, op = rule.get("f"), rule.get("op")
    kind = kinds.get(key)
    v = smart_value(t, key, stats, now)
    if kind == "text":
        x = str(rule.get("v", "")).casefold().strip()
        if op == "contains":
            return x in v
        if op == "not_contains":
            return x not in v
        if op == "is":
            return v == x
        if op == "is_not":
            return v != x
        if op == "starts":
            return v.startswith(x)
        return True
    if kind == "num":
        a, b = _num(rule.get("v")), _num(rule.get("v2"))
        if v is None or a is None:
            return False if a is not None else True
        if op == "ge":
            return v >= a
        if op == "le":
            return v <= a
        if op == "eq":
            return abs(v - a) < 1e-6 if key != "length" else abs(v - a) < 0.5
        if op == "ne":
            return abs(v - a) >= 1e-6
        if op == "between":
            lo, hi = (a, b) if b is None or a <= b else (b, a)
            return v >= lo and (hi is None or v <= hi)
        return True
    if kind == "days":
        if op == "never":
            return v is None
        n = _num(rule.get("v"))
        if n is None:
            return True
        if op == "within":
            return v is not None and v <= n
        if op == "not_within":
            return v is None or v > n
    return True


def smart_tracks(pl, tracks, stats):
    """Titel einer intelligenten Wiedergabeliste nach Regeln, Sortierung und Begrenzung."""
    now = time.time()
    kinds = {k: kind for k, _l, kind in smart_fields()}
    rules = [r for r in pl.get("rules", []) if r.get("f") in kinds]
    anyof = pl.get("match") == "any"
    out = []
    for t in tracks:
        if t.get("missing"):
            continue
        if rules:
            res = (smart_rule_ok(r, t, stats, now, kinds) for r in rules)
            if not (any(res) if anyof else all(res)):
                continue
        out.append(t)
    srt = pl.get("sort", "artist")
    if srt == "random":
        rnd = random.Random(f"{pl.get('id')}:{time.strftime('%Y-%m-%d')}")   # stabil für einen Tag
        out.sort(key=lambda t: t["path"]); rnd.shuffle(out)
    elif srt == "plays":
        out.sort(key=lambda t: -stats.plays(t["path"]))
    elif srt == "last":
        out.sort(key=lambda t: -stats.last(t["path"]))
    elif srt == "rating":
        out.sort(key=lambda t: (-stats.rating(t["path"]), -stats.plays(t["path"])))
    elif srt == "added":
        out.sort(key=lambda t: -(t.get("mtime") or 0))
    elif srt == "title":
        out.sort(key=lambda t: str(t.get("title", "")).casefold())
    elif srt == "year":
        out.sort(key=lambda t: -(to_num(t.get("year")) or 0))
    else:
        out.sort(key=lambda t: (sort_name(t.get("albumartist") or t["artist"]), str(t["album"]).casefold(),
                                t.get("disc") or 0, t.get("track") or 0))
    lim = pl.get("limit") or {}
    n = int(lim.get("n") or 0)
    if lim.get("kind") == "count" and n > 0:
        out = out[:n]
    elif lim.get("kind") == "minutes" and n > 0:
        acc, cut = 0.0, []
        for t in out:
            acc += (t.get("length") or 0) / 60
            if acc > n and cut:
                break
            cut.append(t)
        out = cut
    return out


class OrganizeDialog(QDialog):
    """Dateien nach einem Muster umbenennen und in Ordner einsortieren – mit Vorschau."""

    def __init__(self, win, tracks):
        super().__init__(win)
        self.win = win
        self.tracks = [t for t in tracks if not t.get("remote") and not t.get("stream") and os.path.isfile(t["path"])]
        self.setWindowTitle(tr_("Dateien umbenennen und einsortieren"))
        self.resize(860, 560)
        v = QVBoxLayout(self); v.setContentsMargins(16, 16, 16, 16); v.setSpacing(8)
        g = QGridLayout(); g.setHorizontalSpacing(10)
        g.addWidget(QLabel(tr_("Muster:")), 0, 0)
        self.pat = QComboBox(); self.pat.setEditable(True)
        self.pat.addItems(ORGANIZE_PRESETS)
        self.pat.setCurrentText(win.settings.value("organize/pattern", ORGANIZE_PRESETS[0]) or ORGANIZE_PRESETS[0])
        g.addWidget(self.pat, 0, 1)
        g.addWidget(QLabel(tr_("Ziel:")), 1, 0)
        self.dest = QComboBox()
        self.dest.addItem(tr_("Im jeweiligen Musikordner einsortieren"), "")
        for f in win.folders():
            self.dest.addItem(tr_("In „{0}“").format(f), f)
        self.dest.addItem(tr_("Anderer Ordner…"), "?")
        g.addWidget(self.dest, 1, 1)
        g.setColumnStretch(1, 1)
        v.addLayout(g)
        hint = QLabel(tr_("Platzhalter: {artist} {albumartist} {album} {title} {track} {disc} {year} {genre} – "
                          "„/“ trennt Ordner. Gleichnamige .lrc-Dateien wandern mit; Sterne, Wiedergabezähler und "
                          "Wiedergabelisten bleiben erhalten."))
        hint.setObjectName("hint"); hint.setWordWrap(True); v.addWidget(hint)
        self.view = QTreeWidget(); self.view.setColumnCount(2); self.view.setRootIsDecorated(False)
        self.view.setHeaderLabels([tr_("Bisher"), tr_("Neu")]); self.view.setUniformRowHeights(True)
        self.view.header().setStretchLastSection(True); self.view.setColumnWidth(0, 380)
        v.addWidget(self.view, 1)
        self.summary = QLabel(); self.summary.setObjectName("hint"); v.addWidget(self.summary)
        self.rm_empty = QCheckBox(tr_("Leer gewordene Ordner danach entfernen"))
        self.rm_empty.setChecked(True); v.addWidget(self.rm_empty)
        bb = QDialogButtonBox()
        self.go = bb.addButton(tr_("Umbenennen und einsortieren"), QDialogButtonBox.AcceptRole)
        bb.addButton(tr_("Abbrechen"), QDialogButtonBox.RejectRole)
        bb.accepted.connect(self._run); bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self.pat.editTextChanged.connect(lambda _t: self._timer.start())
        self.dest.currentIndexChanged.connect(self._dest_changed)
        self._timer = QTimer(self, singleShot=True, interval=250); self._timer.timeout.connect(self._preview)
        self._root = ""
        self._preview()

    def _dest_changed(self, _i):
        if self.dest.currentData() == "?":
            d = pick_folder(self, tr_("Zielordner wählen"))
            if d:
                self.dest.insertItem(self.dest.count() - 1, tr_("In „{0}“").format(d), d)
                self.dest.setCurrentIndex(self.dest.count() - 2)
            else:
                self.dest.setCurrentIndex(0)
            return
        self._preview()

    def _root_for(self, t):
        d = self.dest.currentData()
        if d:
            return d
        for f in sorted(self.win.folders(), key=len, reverse=True):     # Musikordner, in dem der Titel liegt
            if os.path.normcase(t["path"]).startswith(os.path.normcase(os.path.join(f, ""))):
                return f
        return None

    def plan(self):
        pattern = self.pat.currentText().strip()
        if not pattern:
            return []
        out, by_root = [], defaultdict(list)
        for t in self.tracks:
            by_root[self._root_for(t)].append(t)
        for root, tl in by_root.items():
            out += organize_plan(tl, pattern, root)
        return [(t, n) for t, n in out if os.path.normcase(os.path.abspath(n)) != os.path.normcase(os.path.abspath(t["path"]))]

    def _preview(self):
        self.view.clear()
        pl = self.plan()
        cur = self.win.cur["t"]["path"] if self.win.cur else None
        for t, new in pl[:500]:
            it = QTreeWidgetItem([t["path"], new]); it.setToolTip(0, t["path"]); it.setToolTip(1, new)
            if t["path"] == cur:
                it.setText(1, new + "   " + tr_("(läuft gerade – wird übersprungen)"))
            self.view.addTopLevelItem(it)
        unchanged = len(self.tracks) - len(pl)
        self.summary.setText(tr_("{0} Dateien werden umbenannt oder verschoben, {1} bleiben unverändert.").format(len(pl), unchanged)
                             + (" " + tr_("(Vorschau zeigt die ersten 500.)") if len(pl) > 500 else ""))
        self.go.setEnabled(bool(pl))

    def _run(self):
        pl = self.plan()
        if not pl:
            return
        if QMessageBox.question(self, self.windowTitle(),
                                tr_("{0} Dateien jetzt umbenennen bzw. verschieben?").format(len(pl))) != QMessageBox.Yes:
            return
        self.win.settings.setValue("organize/pattern", self.pat.currentText().strip())
        self.win.organize_files([(t["path"], n) for t, n in pl], self.rm_empty.isChecked())
        self.accept()


class SmartPlaylistDialog(QDialog):
    """Editor für intelligente Wiedergabelisten, mit Live-Vorschau der Trefferzahl."""

    def __init__(self, win, pl=None):
        super().__init__(win)
        self.win = win
        pl = dict(pl or {})
        self.pl_id = pl.get("id") or f"s{int(time.time() * 1000):x}"
        self.setWindowTitle(tr_("Intelligente Wiedergabeliste bearbeiten") if pl.get("id")
                            else tr_("Neue intelligente Wiedergabeliste"))
        self.setMinimumWidth(640)
        lay = QVBoxLayout(self); lay.setContentsMargins(16, 16, 16, 12); lay.setSpacing(10)
        top = QHBoxLayout(); top.addWidget(QLabel(tr_("Name:")))
        self.name = QLineEdit(pl.get("name") or ""); self.name.setPlaceholderText(tr_("z. B. Rock der 80er"))
        top.addWidget(self.name, 1); lay.addLayout(top)
        mrow = QHBoxLayout(); mrow.addWidget(QLabel(tr_("Titel aufnehmen, auf die")))
        self.match = QComboBox()
        self.match.addItem(tr_("alle Regeln zutreffen"), "all"); self.match.addItem(tr_("mindestens eine Regel zutrifft"), "any")
        self.match.setCurrentIndex(1 if pl.get("match") == "any" else 0)
        mrow.addWidget(self.match); mrow.addStretch(); lay.addLayout(mrow)
        self.rules_box = QVBoxLayout(); self.rules_box.setSpacing(6)
        lay.addLayout(self.rules_box)
        add = QPushButton(tr_("+ Regel hinzufügen")); add.setObjectName("ghost")
        add.clicked.connect(lambda: self._add_rule()); lay.addWidget(add, 0, Qt.AlignLeft)
        lay.addSpacing(4)
        lrow = QHBoxLayout()
        self.lim_on = QCheckBox(tr_("Begrenzen auf"))
        self.lim_n = QSpinBox(); self.lim_n.setRange(1, 100000)
        self.lim_kind = QComboBox(); self.lim_kind.addItem(tr_("Titel"), "count"); self.lim_kind.addItem(tr_("Minuten"), "minutes")
        lim = pl.get("limit") or {}
        self.lim_on.setChecked(lim.get("kind") in ("count", "minutes"))
        self.lim_n.setValue(int(lim.get("n") or 100))
        self.lim_kind.setCurrentIndex(1 if lim.get("kind") == "minutes" else 0)
        for w_ in (self.lim_on, self.lim_n, self.lim_kind):
            lrow.addWidget(w_)
        lrow.addSpacing(16); lrow.addWidget(QLabel(tr_("Sortierung:")))
        self.sort = QComboBox()
        for k in SMART_SORTS:
            self.sort.addItem(smart_sort_label(k), k)
        self.sort.setCurrentIndex(max(0, self.sort.findData(pl.get("sort", "artist"))))
        lrow.addWidget(self.sort); lrow.addStretch(); lay.addLayout(lrow)
        self.preview = QLabel(""); self.preview.setObjectName("hint"); lay.addWidget(self.preview)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(tr_("Speichern")); bb.button(QDialogButtonBox.Cancel).setText(tr_("Abbrechen"))
        bb.accepted.connect(self._ok); bb.rejected.connect(self.reject); lay.addWidget(bb)
        self._timer = QTimer(self, singleShot=True, interval=250); self._timer.timeout.connect(self._update_preview)
        for w_ in (self.match, self.sort, self.lim_kind):
            w_.currentIndexChanged.connect(lambda *_: self._timer.start())
        self.lim_on.toggled.connect(lambda *_: self._timer.start()); self.lim_n.valueChanged.connect(lambda *_: self._timer.start())
        for r in pl.get("rules") or [{"f": "genre", "op": "contains", "v": ""}]:
            self._add_rule(r)
        self._update_preview()

    def _add_rule(self, rule=None):
        rule = rule or {"f": "artist", "op": "contains", "v": ""}
        row = QWidget(); h = QHBoxLayout(row); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(6)
        fcb = QComboBox()
        for k, label, kind in smart_fields():
            fcb.addItem(label, (k, kind))
        ocb = QComboBox()
        v1 = QLineEdit(str(rule.get("v", ""))); v2 = QLineEdit(str(rule.get("v2", "")))
        andl = QLabel(tr_("und")); unit = QLabel(""); unit.setObjectName("hint")
        rm = QToolButton(); rm.setText("✕"); rm.setToolTip(tr_("Regel entfernen")); rm.setAutoRaise(True)
        for w_ in (fcb, ocb, v1, andl, v2, unit, rm):
            h.addWidget(w_)
        h.setStretch(2, 1); h.setStretch(4, 1)

        def fill_ops(keep=None):
            kind = fcb.currentData()[1]
            ocb.blockSignals(True); ocb.clear()
            for k, label in smart_ops(kind):
                ocb.addItem(label, k)
            ocb.setCurrentIndex(max(0, ocb.findData(keep)))
            ocb.blockSignals(False)
            sync()

        def sync():
            kind, op = fcb.currentData()[1], ocb.currentData()
            v1.setVisible(op != "never"); between = op == "between"
            andl.setVisible(between); v2.setVisible(between)
            key = fcb.currentData()[0]
            unit.setText(tr_("Tage") if kind == "days" and op != "never" else
                         ("0–5" if key == "rating" else ""))
            v1.setPlaceholderText({"text": tr_("Text"), "num": tr_("Zahl"), "days": tr_("Tage")}[kind])
            self._timer.start()
        fcb.setCurrentIndex(max(0, next((i for i in range(fcb.count()) if fcb.itemData(i)[0] == rule.get("f")), 0)))
        fcb.currentIndexChanged.connect(lambda *_: fill_ops())
        ocb.currentIndexChanged.connect(lambda *_: sync())
        v1.textChanged.connect(lambda *_: self._timer.start()); v2.textChanged.connect(lambda *_: self._timer.start())
        rm.clicked.connect(lambda: (row.setParent(None), row.deleteLater(), self._timer.start()))
        row._get = lambda: {"f": fcb.currentData()[0], "op": ocb.currentData(), "v": v1.text().strip(),
                            "v2": v2.text().strip()}
        self.rules_box.addWidget(row)
        fill_ops(rule.get("op"))

    def data(self):
        rules = []
        for i in range(self.rules_box.count()):
            w_ = self.rules_box.itemAt(i).widget()
            if w_ is not None and hasattr(w_, "_get"):
                rules.append(w_._get())
        return {"id": self.pl_id, "name": self.name.text().strip() or tr_("Intelligente Liste"),
                "match": self.match.currentData(), "rules": rules, "sort": self.sort.currentData(),
                "limit": {"kind": self.lim_kind.currentData() if self.lim_on.isChecked() else "none",
                          "n": self.lim_n.value()}}

    def _update_preview(self):
        L = self.win.local_lib.tracks + self.win.jf_lib.tracks
        tr = smart_tracks(self.data(), L, self.win.stats)
        mins = sum((t.get("length") or 0) for t in tr) / 60
        self.preview.setText(tr_("Passend: {0} Titel · {1}").format(f"{len(tr):,}".replace(",", "."),
                                                                     fmt_time(mins * 60)))

    def _ok(self):
        if not self.name.text().strip():
            self.name.setFocus()
            self.name.setPlaceholderText(tr_("Bitte einen Namen eingeben"))
            return
        self.accept()


# Hardware-Decoder von Qt Multimedia (FFmpeg); werden vor dem Start über Umgebungsvariablen gesetzt
HWDEC_CHOICES = ([("d3d11va", "Direct3D 11 (D3D11VA)"), ("d3d12va", "Direct3D 12 (D3D12VA)"),
                  ("dxva2", "DXVA2"), ("cuda", "NVIDIA CUDA"), ("qsv", "Intel Quick Sync")] if IS_WIN else
                 [("vaapi", "VA-API (Intel, AMD)"), ("cuda", "NVIDIA CUDA"), ("vdpau", "VDPAU"), ("vulkan", "Vulkan")])
VIDEO_LANGS = ("de", "en", "fr", "es", "it", "nl", "pl", "pt", "sv", "da", "no", "fi", "cs", "hu", "tr", "ru",
               "uk", "el", "ja", "ko", "zh")


def lang_label(code):
    n = QLocale(code).nativeLanguageName()
    return (n[:1].upper() + n[1:]) if n else code


def apply_video_env(settings):
    """Vor dem Erzeugen der QApplication: Einstellungen zur Hardwarebeschleunigung an Qt Multimedia geben.
    Von außen gesetzte Variablen haben Vorrang."""
    hw = settings.value("video/hwdec", "auto")
    if hw != "auto" and "QT_FFMPEG_DECODING_HW_DEVICE_TYPES" not in os.environ:
        os.environ["QT_FFMPEG_DECODING_HW_DEVICE_TYPES"] = "," if hw == "off" else hw
    # Linux: Qt Multimedia (nur Ersatzweg ohne mpv) soll Hardware-Bilder in den Arbeitsspeicher holen statt sie als
    # Grafikkarten-Textur weiterzureichen – deren Umwandlung (QVideoFrame.toImage) stürzte unter Wayland/Flatpak ab.
    if not settings.value("video/hwtex", IS_WIN, type=bool):
        os.environ.setdefault("QT_DISABLE_HW_TEXTURES_CONVERSION", "1")


def active_hwdec_text():
    v = os.environ.get("QT_FFMPEG_DECODING_HW_DEVICE_TYPES")
    if v is None:
        return ""
    if not v.strip(", "):
        return tr_("nur Prozessor")
    names = dict(HWDEC_CHOICES)
    return ", ".join(names.get(x, x) for x in v.split(",") if x)


class SettingsDialog(QDialog):
    TAB_LIBRARY, TAB_LOOK, TAB_FEATURES, TAB_ONLINE, TAB_SYSTEM, TAB_VIDEO, TAB_NAV, TAB_JF, TAB_ABOUT = range(9)

    # ── Reiter Navigation ─────────────────────────────────────────────────
    def _fill_navlist(self, layout):
        self.navlist.blockSignals(True)
        self.navlist.clear()
        for e in layout:
            self.navlist.addItem(self._nav_item(e))
        self.navlist.blockSignals(False)

    def _nav_item(self, e):
        i = e["id"]
        if i == "sep":
            it = QListWidgetItem(tr_("──────────  Trennlinie"))
            it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsDragEnabled)
            it.setForeground(T.dim)
        else:
            name, icon, _k = NAV_DEF[i]
            it = QListWidgetItem(make_icon(icon, 16), e.get("label") or name)
            if not self._feat_on(NAV_FEATURE.get(i, "")):          # unter „Funktionen“ ausgeschaltet
                it.setText(tr_("{0}  (unter „Funktionen“ ausgeschaltet)").format(e.get("label") or name))
                it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsDragEnabled)
                it.setForeground(T.dim)
                it.setData(Qt.UserRole + 1, True)
            else:
                it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsDragEnabled | Qt.ItemIsUserCheckable)
                it.setCheckState(Qt.Checked if e.get("show", True) else Qt.Unchecked)
            if e.get("label"):
                it.setToolTip(tr_("Ursprünglicher Name: {0}").format(name))
        it.setData(Qt.UserRole, json.dumps(e))
        return it

    def _layout_from_list(self):
        out = []
        for r in range(self.navlist.count()):
            it = self.navlist.item(r)
            e = json.loads(it.data(Qt.UserRole))
            if e["id"] != "sep" and not it.data(Qt.UserRole + 1):    # ausgeschaltete Funktion: Häkchen bleibt
                e["show"] = it.checkState() == Qt.Checked
            out.append(e)
        return out

    def _nav_preview(self):
        self.win.apply_nav_layout(self._layout_from_list(), save=False)

    def _nav_move(self, d):
        r = self.navlist.currentRow()
        if r < 0 or not (0 <= r + d < self.navlist.count()):
            return
        self.navlist.blockSignals(True)
        it = self.navlist.takeItem(r)
        self.navlist.insertItem(r + d, it)
        self.navlist.setCurrentRow(r + d)
        self.navlist.blockSignals(False)
        self._nav_preview()

    def _nav_rename(self):
        it = self.navlist.currentItem()
        if not it:
            return
        e = json.loads(it.data(Qt.UserRole))
        if e["id"] == "sep":
            return
        default = NAV_DEF[e["id"]][0]
        text, ok = QInputDialog.getText(self, tr_("Eintrag umbenennen"), tr_("Name (leer = „{0}“):").format(default),
                                        text=e.get("label") or default)
        if not ok:
            return
        text = text.strip()
        if text and text != default:
            e["label"] = text
        else:
            e.pop("label", None)
        e["show"] = it.checkState() == Qt.Checked
        self.navlist.blockSignals(True)
        r = self.navlist.row(it)
        self.navlist.takeItem(r); self.navlist.insertItem(r, self._nav_item(e)); self.navlist.setCurrentRow(r)
        self.navlist.blockSignals(False)
        self._nav_preview()

    def _nav_add_sep(self):
        r = self.navlist.currentRow()
        r = self.navlist.count() if r < 0 else r + 1
        self.navlist.blockSignals(True)
        self.navlist.insertItem(r, self._nav_item({"id": "sep"})); self.navlist.setCurrentRow(r)
        self.navlist.blockSignals(False)
        self._nav_preview()

    def _nav_remove_sep(self):
        it = self.navlist.currentItem()
        if it and json.loads(it.data(Qt.UserRole))["id"] == "sep":
            self.navlist.takeItem(self.navlist.row(it))
            self._nav_preview()

    def _nav_reset(self):
        self._fill_navlist(default_nav_layout())
        self._nav_preview()

    def __init__(self, win, tab=0):
        super().__init__(win)
        self._after_show = []                  # Langsames (Geräte, Registry) erst nach dem Öffnen laden
        self.win = win
        self.setWindowTitle(tr_("Einstellungen"))
        self.setMinimumSize(480, 360)
        self.resize(820, 640)                  # Startgröße – kleiner ziehen geht (Reiter scrollen dann)
        self.orig_theme = dict(win.theme_dict)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        # Bibliothek
        lib = QWidget(); lv = QVBoxLayout(lib); lv.setContentsMargins(16, 16, 16, 16); lv.setSpacing(10)
        lv.addWidget(QLabel(tr_("Diese Ordner (mit allen Unterordnern) gehören zu deiner Musikbibliothek:")))
        frow = QHBoxLayout()
        self.flist = QListWidget(); self.flist.addItems(win.folders())
        self.flist.setSelectionMode(QAbstractItemView.ExtendedSelection)
        fbtns = QVBoxLayout()
        badd = QPushButton(tr_("Hinzufügen…")); badd.clicked.connect(self._add_folder)
        self.brm = QPushButton(tr_("Entfernen")); self.brm.clicked.connect(self._remove_folders)
        fbtns.addWidget(badd); fbtns.addWidget(self.brm); fbtns.addStretch()
        frow.addWidget(self.flist, 1); frow.addLayout(fbtns)
        lv.addLayout(frow, 1)
        hint = QLabel(tr_("Beim Entfernen eines Ordners werden nur die Einträge aus der Bibliothek entfernt, "
                      "deine Dateien bleiben erhalten."))
        hint.setObjectName("hint"); hint.setWordWrap(True)
        lv.addWidget(hint)
        self.scan_start = QCheckBox(tr_("Beim Start automatisch nach neuen und geänderten Dateien suchen"))
        self.scan_start.setChecked(win.settings.value("library/scan_on_start", True, type=bool))
        lv.addWidget(self.scan_start)
        self.watch = QCheckBox(tr_("Musikordner überwachen (neue, geänderte und gelöschte Dateien automatisch übernehmen)"))
        self.watch.setChecked(win.settings.value("library/watch", True, type=bool))
        lv.addWidget(self.watch)
        self.add_opened = QCheckBox(tr_("Aus dem Dateimanager (z. B. %s) geöffnete Musik in die Bibliothek aufnehmen")
                                    % (tr_("Explorer") if IS_WIN else tr_("Dolphin")))
        self.add_opened.setChecked(win.settings.value("library/add_opened", False, type=bool))
        lv.addWidget(self.add_opened)
        ah = QLabel(tr_("Ist das Häkchen aus, werden geöffnete Dateien nur abgespielt. Videos werden nie in die "
                    "Musikbibliothek aufgenommen."))
        ah.setObjectName("hint"); ah.setWordWrap(True)
        lv.addWidget(ah)
        if win.local_lib.hidden:
            ub = QPushButton(tr_("Ausgeblendete Doppelte wieder einblenden ({0})").format(len(win.local_lib.hidden)))

            def unhide():
                win.local_lib.hidden.clear(); win.local_lib.save_hidden()
                ub.setEnabled(False); ub.setText(tr_("Wird beim nächsten Einlesen wieder aufgenommen"))
                win.rescan(full=True)
            ub.clicked.connect(unhide)
            lv.addWidget(ub, 0, Qt.AlignLeft)
        srow = QHBoxLayout()
        n_al = len(win.local_lib.albums)
        self.lib_info = QLabel(tr_("{0} Titel in {1} {2}").format(len(win.local_lib.tracks), n_al, tr_('Album@n') if n_al == 1 else tr_('Alben@n')))
        self.lib_info.setObjectName("hint")
        bscan = QPushButton(tr_("Komplett neu einlesen")); bscan.clicked.connect(self._scan_now)
        bscan.setToolTip(tr_("Liest alle Dateien neu ein, auch unveränderte"))
        srow.addWidget(self.lib_info); srow.addStretch(); srow.addWidget(bscan)
        lv.addLayout(srow)
        self.tabs.addTab(self._scrolled(lib), tr_("Bibliothek"))

        # Darstellung
        self.theme = ThemePage(win, win.theme_dict)
        tha = QScrollArea(); tha.setWidgetResizable(True); tha.setFrameShape(QFrame.NoFrame)   # bei kleinem Fenster scrollen
        tha.setWidget(self.theme); tha.viewport().setAutoFillBackground(False); self.theme.setAutoFillBackground(False)
        self.tabs.addTab(tha, tr_("Darstellung"))
        self._build_features_tab(win)

        # Online
        on = QWidget(); ov = QVBoxLayout(on); ov.setContentsMargins(16, 16, 16, 16); ov.setSpacing(10)
        intro = QLabel(tr_("Fehlende Albuminformationen (Jahr, Genre, Titelnummern) und Cover lädt NeoNote von "
                       "<b>MusicBrainz</b> und dem <b>Cover Art Archive</b>. Beides ist kostenlos und ohne Anmeldung "
                       "nutzbar."))
        intro.setWordWrap(True)
        ov.addWidget(intro)
        ov.addSpacing(6)
        ov.addWidget(QLabel(tr_("<b>Gefundene Informationen speichern</b>")))
        self.o_tags = QCheckBox(tr_("Angaben in die Musikdateien schreiben (Tags)"))
        self.o_embed = QCheckBox(tr_("Cover in die Musikdateien einbetten"))
        self.o_folder = QCheckBox(tr_("Cover als „cover.jpg“ im Albumordner ablegen"))
        opts = win.online_opts()
        self.o_tags.setChecked(opts["write_tags"]); self.o_embed.setChecked(opts["embed_cover"])
        self.o_folder.setChecked(opts["folder_cover"])
        for w in (self.o_tags, self.o_embed, self.o_folder):
            ov.addWidget(w)
        ov.addSpacing(4)
        self.o_edit = QCheckBox(tr_("Von Hand bearbeitete Angaben (Titel, Interpret, Album …) in die Dateien schreiben"))
        self.o_edit.setChecked(win.settings.value("edit/write_files", True, type=bool))
        self.o_rate = QCheckBox(tr_("Sternbewertungen in die Musikdateien schreiben (wie Windows Media Player)"))
        self.o_rate.setToolTip(tr_("MP3 und WMA im Format von Windows Media Player, FLAC/Ogg/Opus als FMPS_RATING. "
                                   "So bleiben die Sterne auch nach einer Neuinstallation oder in anderen Playern erhalten."))
        self.o_rate.setChecked(win.settings.value("edit/write_ratings", True, type=bool))
        ov.addWidget(self.o_edit)
        ov.addWidget(self.o_rate)
        oh = QLabel(tr_("Ist nichts davon ausgewählt, speichert NeoNote die Angaben nur in seiner eigenen Bibliothek. "
                    "Deine Dateien bleiben dann unverändert. Andere Programme sehen die Ergänzungen nur, wenn sie in "
                    "die Dateien geschrieben werden."))
        oh.setObjectName("hint"); oh.setWordWrap(True)
        ov.addWidget(oh)
        ov.addSpacing(6)
        brow = QHBoxLayout()
        bbatch = QPushButton(tr_("Jetzt für alle Alben suchen"))
        bbatch.clicked.connect(self._batch_now)
        bh = QLabel(tr_("Sucht nur bei Alben, denen Cover, Jahr oder Genre fehlen."))
        bh.setObjectName("hint"); bh.setWordWrap(True)
        brow.addWidget(bbatch); brow.addWidget(bh, 1)
        ov.addLayout(brow)
        ov.addSpacing(10)
        ov.addWidget(QLabel(tr_("<b>Songtexte</b>")))
        self.o_lyrics = QCheckBox(tr_("Songtexte bei LRCLIB suchen, wenn keine eigenen vorhanden sind"))
        self.o_lyrics.setChecked(win.settings.value("online/lyrics", True, type=bool))
        ov.addWidget(self.o_lyrics)
        lyh = QLabel(tr_("NeoNote nimmt zuerst eine .lrc-Datei mit gleichem Namen neben dem Titel, danach einen in der "
                         "Musikdatei gespeicherten Songtext. Nur wenn beides fehlt, fragt es <b>LRCLIB</b> (lrclib.net) "
                         "mit Interpret, Titel, Album und Länge. Gefundene Texte werden zwischengespeichert."))
        lyh.setObjectName("hint"); lyh.setWordWrap(True)
        ov.addWidget(lyh)
        lyb = QPushButton(tr_("Zwischengespeicherte Songtexte löschen"))

        def _clear_ly():
            lyrics_cache_clear()
            lyb.setEnabled(False)
            if win.cur:
                win.load_lyrics(win.cur["t"], force=True)
        lyb.clicked.connect(_clear_ly)
        ov.addWidget(lyb, 0, Qt.AlignLeft)
        # Scrobbeln
        ov.addSpacing(10)
        ov.addWidget(QLabel(tr_("<b>Gehörte Titel melden (Scrobbeln)</b>")))
        sch = QLabel(tr_("NeoNote meldet Titel, die du mindestens zur Hälfte (oder 4 Minuten) gehört hast – "
                         "Vorspulen zählt nicht. Ohne Verbindung wird nachgereicht."))
        sch.setObjectName("hint"); sch.setWordWrap(True); ov.addWidget(sch)
        cfg = win.scrobble_config()
        self.sc_lb = QCheckBox(tr_("An ListenBrainz melden")); self.sc_lb.setChecked(cfg["lb_on"])
        ov.addWidget(self.sc_lb)
        lbr = QHBoxLayout()
        self.sc_lb_token = QLineEdit(cfg["lb_token"]); self.sc_lb_token.setEchoMode(QLineEdit.Password)
        self.sc_lb_token.setPlaceholderText(tr_("Benutzer-Token (listenbrainz.org ▸ Einstellungen)"))
        lbt = QPushButton(tr_("Prüfen")); self.sc_lb_status = QLabel(""); self.sc_lb_status.setObjectName("hint")
        lbr.addWidget(self.sc_lb_token, 1); lbr.addWidget(lbt)
        ov.addLayout(lbr); ov.addWidget(self.sc_lb_status)

        def check_lb():
            tok = self.sc_lb_token.text().strip()
            self.sc_lb_status.setText(tr_("Prüfe …"))
            def show(text):
                try:
                    self.sc_lb_status.setText(text)
                except RuntimeError:                   # Einstellungen inzwischen geschlossen
                    pass
            win.run_job(lambda: listenbrainz_call("validate-token", tok),
                        lambda r: show(tr_("Gültig – angemeldet als {0}").format(r.get("user_name"))
                                       if r.get("valid") else tr_("Token ungültig")), show)
        lbt.clicked.connect(check_lb)
        self.sc_lfm = QCheckBox(tr_("An Last.fm melden")); self.sc_lfm.setChecked(cfg["lfm_on"])
        ov.addWidget(self.sc_lfm)
        lg = QGridLayout(); lg.setHorizontalSpacing(8)
        self.sc_key = QLineEdit(cfg["lfm_key"]); self.sc_key.setPlaceholderText(tr_("API-Schlüssel"))
        self.sc_secret = QLineEdit(cfg["lfm_secret"]); self.sc_secret.setPlaceholderText(tr_("Gemeinsames Geheimnis"))
        self.sc_secret.setEchoMode(QLineEdit.Password)
        self.sc_user = QLineEdit(win.settings.value("scrobble/lfm_user", "") or "")
        self.sc_user.setPlaceholderText(tr_("Benutzername"))
        self.sc_pw = QLineEdit(); self.sc_pw.setEchoMode(QLineEdit.Password); self.sc_pw.setPlaceholderText(tr_("Passwort"))
        add_reveal(self.sc_pw)
        lg.addWidget(self.sc_key, 0, 0); lg.addWidget(self.sc_secret, 0, 1)
        lg.addWidget(self.sc_user, 1, 0); lg.addWidget(self.sc_pw, 1, 1)
        ov.addLayout(lg)
        lrow = QHBoxLayout()
        lgo = QPushButton(tr_("Bei Last.fm anmelden")); lout = QPushButton(tr_("Abmelden"))
        self.sc_lfm_status = QLabel(tr_("Angemeldet als {0}").format(self.sc_user.text()) if cfg["lfm_sk"] else "")
        self.sc_lfm_status.setObjectName("hint")
        lrow.addWidget(lgo); lrow.addWidget(lout); lrow.addWidget(self.sc_lfm_status, 1)
        ov.addLayout(lrow)
        lfh = QLabel(tr_("Last.fm verlangt einen eigenen, kostenlosen API-Schlüssel: "
                         "<a href=\"https://www.last.fm/api/account/create\">last.fm/api/account/create</a> "
                         "(Name z. B. „NeoNote“, Rückruf-Adresse leer lassen). Das Passwort wird nicht gespeichert – "
                         "NeoNote merkt sich nur die Sitzung, die Last.fm dafür ausstellt."))
        lfh.setObjectName("hint"); lfh.setWordWrap(True); lfh.setOpenExternalLinks(True); ov.addWidget(lfh)

        def lfm_login():
            key, sec, user, pw = (self.sc_key.text().strip(), self.sc_secret.text().strip(),
                                  self.sc_user.text().strip(), self.sc_pw.text())
            if not (key and sec and user and pw):
                self.sc_lfm_status.setText(tr_("Bitte Schlüssel, Geheimnis, Benutzername und Passwort eintragen."))
                return
            self.sc_lfm_status.setText(tr_("Melde an …"))

            def ok(r):
                sk = (r.get("session") or {}).get("key", "")
                win.settings.setValue("scrobble/lfm_sk", sk)
                win.settings.setValue("scrobble/lfm_key", key); win.settings.setValue("scrobble/lfm_secret", sec)
                win.settings.setValue("scrobble/lfm_user", (r.get("session") or {}).get("name", user))
                win.scrobbler.configure(win.scrobble_config())
                try:                                    # Dialog evtl. inzwischen geschlossen
                    self.sc_pw.clear(); self.sc_lfm.setChecked(True)
                    self.sc_lfm_status.setText(tr_("Angemeldet als {0}").format((r.get("session") or {}).get("name", user)))
                except RuntimeError:
                    pass

            def fail(m):
                try:
                    self.sc_lfm_status.setText(m)
                except RuntimeError:
                    win.flash(m)
            win.run_job(lambda: lastfm_call({"method": "auth.getMobileSession", "username": user, "password": pw,
                                             "api_key": key}, sec), ok, fail)

        def lfm_logout():
            win.settings.setValue("scrobble/lfm_sk", "")
            self.sc_lfm_status.setText(tr_("Abgemeldet")); self.sc_lfm.setChecked(False)
            win.scrobbler.configure(win.scrobble_config())
        lgo.clicked.connect(lfm_login); lout.clicked.connect(lfm_logout)
        on_enter([self.sc_user, self.sc_pw], lfm_login)
        ov.addStretch()
        ona = QScrollArea(); ona.setWidgetResizable(True); ona.setFrameShape(QFrame.NoFrame); ona.setWidget(on)
        ona.viewport().setAutoFillBackground(False); on.setAutoFillBackground(False)   # durchscheinend wie die anderen Reiter
        self.tabs.addTab(ona, tr_("Online-Informationen"))

        sysw = QWidget(); sv = QVBoxLayout(sysw); sv.setContentsMargins(16, 16, 16, 16); sv.setSpacing(10)
        sv.addWidget(QLabel(tr_("<b>Systemleiste</b>")))
        self.s_tray = QCheckBox(tr_("Symbol in der Systemleiste anzeigen"))
        self.s_tray.setChecked(win.settings.value("system/tray", True, type=bool))
        self.s_close = QComboBox()
        for txt, val in ((tr_("beendet den Player"), "quit"),
                         (tr_("versteckt in die Systemleiste – Musik läuft weiter"), "tray"),
                         (tr_("versteckt in die Systemleiste und pausiert die Musik"), "tray_pause")):
            self.s_close.addItem(txt, val)
        self.s_close.setCurrentIndex(max(0, self.s_close.findData(win.close_action())))
        crow = QHBoxLayout(); crow.setSpacing(8)
        self.s_close_lbl = QLabel(tr_("Schließen-Button (✕):"))
        crow.addWidget(self.s_close_lbl); crow.addWidget(self.s_close); crow.addStretch()

        def tray_toggled(v):
            if not v and self.s_close.currentData() != "quit":
                self.s_close.setCurrentIndex(self.s_close.findData("quit"))
            self.s_close.setEnabled(v); self.s_close_lbl.setEnabled(v)
        self.s_tray.toggled.connect(tray_toggled)
        self.s_close.setEnabled(self.s_tray.isChecked()); self.s_close_lbl.setEnabled(self.s_tray.isChecked())
        sv.addWidget(self.s_tray); sv.addLayout(crow)
        self.s_pre = QCheckBox(tr_("Beim Anmelden im Hintergrund starten – NeoNote öffnet sich dann sofort"))
        self.s_pre.setChecked(win.settings.value("system/preload", False, type=bool))
        self.s_pre.setToolTip(tr_("NeoNote lädt beim Anmelden unsichtbar in die Systemleiste. Schließen versteckt das "
                                  "Fenster nur, beendet wird über das Menü des Symbols."))

        def pre_toggled(v):
            # vorgeladen bleibt NeoNote nur mit Symbol und „Schließen versteckt“ – pausieren oder nicht, frei wählbar
            if v:
                self.s_tray.setChecked(True)
                if self.s_close.currentData() == "quit":
                    self.s_close.setCurrentIndex(self.s_close.findData("tray"))
            self.s_tray.setEnabled(not v)
            item = self.s_close.model().item(self.s_close.findData("quit"))
            if item is not None:
                item.setEnabled(not v)
            on = self.s_tray.isChecked()
            self.s_close.setEnabled(on); self.s_close_lbl.setEnabled(on)
        self.s_pre.toggled.connect(pre_toggled)
        pre_toggled(self.s_pre.isChecked())
        sv.addWidget(self.s_pre)
        th = QLabel(tr_("Klick auf das Symbol zeigt oder versteckt das Fenster, Mittelklick startet bzw. pausiert. "
                    "Über das Menü des Symbols kannst du den Player jederzeit ganz beenden."))
        th.setObjectName("hint"); th.setWordWrap(True); sv.addWidget(th)
        if not QSystemTrayIcon.isSystemTrayAvailable():   # z. B. GNOME ohne AppIndicator-Erweiterung
            for cb in (self.s_tray, self.s_close, self.s_close_lbl, self.s_pre):
                cb.setEnabled(False)
            th.setText(tr_("Dein Desktop hat keinen Systembereich (Infobereich neben der Uhr) – diese Einstellungen "
                           "wirken hier nicht. Unter GNOME hilft die Erweiterung „AppIndicator and KStatusNotifierItem "
                           "Support“."))
        sv.addWidget(QLabel(tr_("<b>Streamen im Heimnetz</b>")))
        fwrow = QHBoxLayout()
        self.s_fw = QLabel(tr_("Firewall wird geprüft …")); self.s_fw.setWordWrap(True)
        fwb = QPushButton(tr_("Firewall freigeben"))
        fwrow.addWidget(self.s_fw, 1); fwrow.addWidget(fwb)
        sv.addLayout(fwrow)

        def fw_show():
            try:
                win._fw = cast_firewall_status()
            except Exception:
                win._fw = (None, True)
            kind = win._fw[0]
            if not kind:
                self.s_fw.setText(tr_("Keine Firewall aktiv – Geräte im Heimnetz sind erreichbar."))
                fwb.setEnabled(False)
            elif not win._cast_fw_needed():
                self.s_fw.setText(tr_("Firewall ({0}): fürs Streamen freigegeben ✓").format(kind))
                fwb.setEnabled(True)
            else:
                self.s_fw.setText(tr_("Firewall ({0}) aktiv – Streamen ist noch nicht freigegeben.").format(kind))
                fwb.setEnabled(True)
        def fw_show_later():
            try:
                fw_show()
            except RuntimeError:                       # Einstellungen inzwischen geschlossen
                pass
        fwb.clicked.connect(lambda: (win._cast_firewall_fix(), QTimer.singleShot(3500, fw_show_later)))
        self._after_show.append(fw_show)
        if IS_WIN:
            sv.addWidget(QLabel(tr_("<b>Standardplayer</b>")))
            sv.addWidget(QLabel(tr_("Diese Formate mit NeoNote öffnen:")))
            fmt = FormatPicker()

            def fill_formats():                       # Registry erst nach dem Öffnen lesen
                try:
                    cur = win_claimed_types()
                except Exception:
                    cur = set()
                if cur:
                    for _cb, chips, _box, _l in fmt.groups.values():
                        for e, b in chips.items():
                            b.blockSignals(True); b.setChecked(e in cur); b.blockSignals(False)
                    fmt._sync()
            self._after_show.append(fill_formats)
            fmt.layout().setContentsMargins(0, 0, 0, 0)
            sv.addWidget(fmt)
            db = QPushButton(tr_("Zuordnung übernehmen"))
            dstat = QLabel(""); dstat.setObjectName("hint"); dstat.setWordWrap(True)

            def make_default():
                took, mine, other = win_claim_free_types(fmt.selected())
                if other:
                    dstat.setText(tr_("NeoNote öffnet jetzt {0} Formate. Für {1} weitere hat Windows schon ein Programm "
                                      "festgelegt – die stellst du in den Windows-Einstellungen, die sich gerade öffnen, "
                                      "bei NeoNote einzeln um.").format(took + mine, other))
                    win_open_default_apps()
                else:
                    dstat.setText(tr_("NeoNote öffnet jetzt alle gewählten Formate."))
            db.clicked.connect(make_default)
            sv.addWidget(db, 0, Qt.AlignLeft)
            sv.addWidget(dstat)
            dh = QLabel(tr_("NeoNote übernimmt alle Formate, für die noch kein Programm festgelegt ist. Wo du oder "
                        "Windows schon eins gewählt habt, lässt Windows nur eine Änderung von Hand in den Einstellungen zu."))
            dh.setObjectName("hint"); dh.setWordWrap(True); sv.addWidget(dh)
        sv.addWidget(QLabel(tr_("<b>Start</b>")))
        self.s_splash = QCheckBox(tr_("Ladebildschirm beim Start anzeigen"))
        self.s_splash.setChecked(win.settings.value("ui/splash", True, type=bool))
        sv.addWidget(self.s_splash)
        sv.addSpacing(8)
        sv.addWidget(QLabel(tr_("<b>Updates</b>")))
        ug = QGridLayout(); ug.setHorizontalSpacing(12); ug.setVerticalSpacing(6)
        ug.addWidget(QLabel(tr_("Nach neuen Versionen suchen")), 0, 0)
        self.s_ucheck = QComboBox()
        for key, label in (("start", tr_("Bei jedem Start")), ("daily", tr_("Einmal am Tag")),
                           ("weekly", tr_("Einmal pro Woche")), ("never", tr_("Nie (nur von Hand)"))):
            self.s_ucheck.addItem(label, key)
        self.s_ucheck.setCurrentIndex(max(0, self.s_ucheck.findData(win.settings.value("update/check", "daily"))))
        ug.addWidget(self.s_ucheck, 0, 1)
        self.s_umode = None
        if IS_WIN:
            ug.addWidget(QLabel(tr_("Wenn eine neue Version da ist")), 1, 0)
            self.s_umode = QComboBox()
            self.s_umode.addItem(tr_("Nur Bescheid geben"), "notify")
            self.s_umode.addItem(tr_("Herunterladen und beim Beenden installieren"), "auto")
            self.s_umode.setCurrentIndex(max(0, self.s_umode.findData(win.settings.value("update/mode", "notify"))))
            ug.addWidget(self.s_umode, 1, 1)
        ug.setColumnStretch(2, 1)
        sv.addLayout(ug)
        self.s_ubeta = QCheckBox(tr_("Auch Testversionen (Beta) anbieten"))
        self.s_ubeta.setChecked(win.settings.value("update/beta", False, type=bool))
        self.s_ubeta.setToolTip(tr_("Testversionen enthalten die neuesten Funktionen und Korrekturen, bevor sie offiziell "
                                    "erscheinen – können aber noch Fehler haben."))
        # sofort speichern, damit „Jetzt nach Updates suchen“ den Kanal schon berücksichtigt
        self.s_ubeta.toggled.connect(lambda v: win.settings.setValue("update/beta", v))
        sv.addWidget(self.s_ubeta)
        urow = QHBoxLayout()
        ubtn = QPushButton(tr_("Jetzt nach Updates suchen"))
        ulbl = QLabel(""); ulbl.setObjectName("hint"); ulbl.setWordWrap(True)
        ubtn.clicked.connect(lambda: win.check_updates(manual=True, report=ulbl.setText))
        urow.addWidget(ubtn); urow.addWidget(ulbl, 1); sv.addLayout(urow)
        uh = QLabel(tr_("NeoNote fragt dafür nur die Release-Seite des Projekts auf GitHub ab – es werden keine Daten übertragen.")
                    if IS_WIN or not installed_by_package() else
                    tr_("Aus dem AUR installiert: Aktualisiert wird mit „yay -Syu“. Testversionen (Beta) lädt NeoNote "
                        "selbst und installiert sie in einem Terminalfenster.")
                    if arch_package_install() and arch_package_source() == "aur" else
                    tr_("Arch-Paket: NeoNote lädt neue Versionen selbst und installiert sie in einem Terminalfenster "
                        "(dort wird nach deinem Passwort gefragt).") if arch_package_install() else
                    tr_("NeoNote zeigt neue Versionen nur an. Aktualisiert wird über die Paketverwaltung (z. B. „yay -Syu“ oder Discover)."))
        uh.setObjectName("hint"); uh.setWordWrap(True); sv.addWidget(uh)
        sv.addSpacing(8)
        sv.addWidget(QLabel(tr_("<b>Wiedergabe</b>")))
        self.s_mpv = QCheckBox(tr_("Musik und Internetradio über mpv abspielen (Equalizer, lückenlose Wiedergabe)"))
        self.s_mpv.setChecked(win.settings.value("audio/mpv", True, type=bool))
        self.s_gapless = QCheckBox(tr_("Lückenlose Wiedergabe (Gapless)"))
        self.s_gapless.setChecked(win.settings.value("audio/gapless", True, type=bool))
        sv.addWidget(self.s_mpv); sv.addWidget(self.s_gapless)
        self.s_nosleep = QCheckBox(tr_("Kein Standby, solange Musik oder ein Video läuft"))
        self.s_nosleep.setChecked(win.settings.value("system/no_sleep", True, type=bool))
        sv.addWidget(self.s_nosleep)
        dl = None
        if win.player.mp:
            pt = tr_("Status: mpv aktiv. Videos laufen weiter über Qt Multimedia.")
        elif mpv_available():
            pt = tr_("Status: mpv ist installiert, wird nach einem Neustart des Players genutzt.")
        elif IS_WIN:
            pt = (tr_("Status: mpv fehlt noch. NeoNote kann es einmalig herunterladen (ca. 30 MB, von GitHub). "
                  "Bis dahin laufen Equalizer und Gapless nicht, alles andere schon."))
            self.s_mpv.setEnabled(False); self.s_gapless.setEnabled(False)
            dl = QPushButton(tr_("mpv herunterladen…")); dl.clicked.connect(lambda: MpvDownloadDialog(win).exec())
        else:
            pt = (tr_("Status: mpv nicht gefunden. Installieren mit <code>sudo pacman -S mpv python-mpv</code>, "
                  "danach den Player neu starten. Bis dahin laufen Equalizer und Gapless nicht."))
            self.s_mpv.setEnabled(False); self.s_gapless.setEnabled(False)
        ph = QLabel(pt); ph.setObjectName("hint"); ph.setWordWrap(True); ph.setTextFormat(Qt.RichText)
        sv.addWidget(ph)
        if dl:
            sv.addWidget(dl, 0, Qt.AlignLeft)
        beq = QPushButton(tr_("Equalizer öffnen…")); beq.clicked.connect(win.open_equalizer)
        sv.addWidget(beq, 0, Qt.AlignLeft)
        sv.addSpacing(8)
        # Übergänge zwischen Titeln
        sv.addWidget(QLabel(tr_("<b>Übergänge</b>")))
        xrow = QHBoxLayout()
        xrow.addWidget(QLabel(tr_("Überblenden:")))
        self.s_xf = QSlider(Qt.Horizontal); self.s_xf.setRange(0, 12); self.s_xf.setFixedWidth(200)
        self.s_xf.setValue(win.settings.value("audio/crossfade", 0, type=int))
        self.s_xf_lbl = QLabel(); self.s_xf_lbl.setMinimumWidth(80)

        def _xf_text(v):
            self.s_xf_lbl.setText(tr_("aus") if v == 0 else tr_("{0} Sekunden").format(v) if v > 1 else tr_("1 Sekunde"))
            self.s_xf_album.setEnabled(v > 0)
        self.s_xf_album = QCheckBox(tr_("Innerhalb eines Albums lückenlos statt überblenden"))
        self.s_xf_album.setChecked(win.settings.value("audio/xf_album_gapless", True, type=bool))
        self.s_xf.valueChanged.connect(_xf_text)
        xrow.addWidget(self.s_xf); xrow.addWidget(self.s_xf_lbl); xrow.addStretch()
        sv.addLayout(xrow)
        sv.addWidget(self.s_xf_album)
        _xf_text(self.s_xf.value())
        xh = QLabel(tr_("Der nächste Titel wird sanft eingeblendet, während der laufende ausklingt. Live- und "
                        "Konzeptalben bleiben mit der Option darunter ohne Unterbrechung."))
        xh.setObjectName("hint"); xh.setWordWrap(True); sv.addWidget(xh)
        sv.addSpacing(8)
        # Ausgabegerät und bitgenaue Wiedergabe
        sv.addWidget(QLabel(tr_("<b>Audioausgabe</b>")))
        drow = QHBoxLayout()
        drow.addWidget(QLabel(tr_("Ausgabegerät:")))
        self.s_dev = QComboBox(); self.s_dev.setMinimumWidth(320)
        self.s_dev.addItem(tr_("Systemstandard"), "auto")
        cur_dev = win.settings.value("audio/device", "auto") or "auto"
        if cur_dev != "auto":                             # vorläufig, bis die Geräteliste da ist
            self.s_dev.addItem(cur_dev, cur_dev); self.s_dev.setCurrentIndex(1)

        def fill_devices():
            # Die Geräteliste abzufragen kann (v. a. unter Windows) dauern – erst nach dem Öffnen des Fensters
            keep = self.s_dev.currentData() or "auto"
            self.s_dev.blockSignals(True)
            while self.s_dev.count() > 1:
                self.s_dev.removeItem(1)
            for name, desc in win.player.audio_devices():
                if name and name != "auto":
                    self.s_dev.addItem(desc, name)
            if self.s_dev.findData(keep) < 0:                 # gerade nicht angeschlossen: trotzdem anzeigen
                self.s_dev.addItem(tr_("{0} (nicht verbunden)").format(keep), keep)
            self.s_dev.setCurrentIndex(max(0, self.s_dev.findData(keep)))
            self.s_dev.blockSignals(False)
        self._after_show.append(fill_devices)
        drow.addWidget(self.s_dev, 1)
        sv.addLayout(drow)
        self.s_bp = QCheckBox(tr_("Bitgenaue Wiedergabe (exklusiver Zugriff, z. B. für externe DACs)"))
        self.s_bp.setChecked(win.settings.value("audio/bitperfect", False, type=bool))
        sv.addWidget(self.s_bp)
        self.s_bpv = QCheckBox(tr_("Lautstärke trotzdem in NeoNote regeln (dann nicht mehr ganz bitgenau)"))
        self.s_bpv.setChecked(win.settings.value("audio/bp_volume", False, type=bool))
        self.s_bpv.setEnabled(self.s_bp.isChecked())
        self.s_bp.toggled.connect(self.s_bpv.setEnabled)
        bpvl = QHBoxLayout(); bpvl.setContentsMargins(24, 0, 0, 0); bpvl.addWidget(self.s_bpv); sv.addLayout(bpvl)
        bph = QLabel(tr_("NeoNote gibt die Musik dann unverändert an das Gerät weiter – in der Abtastrate und "
                         "Bittiefe der Datei. Lautstärke, Equalizer, ReplayGain, Tempo und Überblenden sind dabei aus; "
                         "die Lautstärke regelst du am Gerät. Andere Programme können das Gerät währenddessen nicht nutzen. "
                         "Unter Linux am besten das Gerät mit „hw:“ bzw. „Direct hardware“ im Namen wählen.")
                      if not IS_WIN else
                      tr_("NeoNote gibt die Musik dann unverändert an das Gerät weiter (WASAPI exklusiv) – in der "
                          "Abtastrate und Bittiefe der Datei. Lautstärke, Equalizer, ReplayGain, Tempo und Überblenden "
                          "sind dabei aus; die Lautstärke regelst du am Gerät. Andere Programme können das Gerät "
                          "währenddessen nicht nutzen."))
        bph.setObjectName("hint"); bph.setWordWrap(True); sv.addWidget(bph)
        if not win.player.mp:
            for wdg in (self.s_xf, self.s_xf_album, self.s_bp):
                wdg.setEnabled(False)
        sv.addSpacing(8)
        if IS_WIN:
            sv.addWidget(QLabel(tr_("<b>Windows-Mediensteuerung</b>")))
            self.s_mpris = QCheckBox(tr_("Mit der Windows-Mediensteuerung verbinden"))
            info = (tr_("Der Player erscheint dann in der Medienanzeige von Windows (Lautstärke-Einblendung, "
                    "Schnelleinstellungen, Sperrbildschirm), und die Medientasten der Tastatur funktionieren "
                    "auch, wenn das Fenster nicht aktiv ist. "))
        else:
            sv.addWidget(QLabel(tr_("<b>KDE-Mediensteuerung (MPRIS)</b>")))
            self.s_mpris = QCheckBox(tr_("Mit der KDE-Mediensteuerung verbinden"))
            info = (tr_("Der Player erscheint dann im Medien-Widget der Plasma-Leiste und auf dem Sperrbildschirm, "
                    "und die Medientasten der Tastatur funktionieren auch, wenn das Fenster nicht aktiv ist. "))
        self.s_mpris.setChecked(win.settings.value("system/mpris", True, type=bool))
        sv.addWidget(self.s_mpris)
        if IS_WIN:
            mt = info + (tr_("Status: aktiv.") if win.mpris else
                         tr_("Status: wird nach einem Neustart des Players aktiv.") if smtc_available() else
                         tr_("Status: auf diesem System nicht verfügbar."))
            if not smtc_available():
                self.s_mpris.setEnabled(False)
        elif jeepney_available():
            mt = info + (tr_("Status: aktiv.") if win.mpris else tr_("Status: wird nach einem Neustart des Players aktiv."))
        else:
            mt = info + (tr_("Dafür fehlt das Paket <b>python-jeepney</b>. Installieren mit: "
                  "<code>sudo pacman -S python-jeepney</code>, danach den Player neu starten."))
            self.s_mpris.setEnabled(False)
        mh = QLabel(mt); mh.setObjectName("hint"); mh.setWordWrap(True); mh.setTextFormat(Qt.RichText)
        sv.addWidget(mh)
        sv.addStretch()
        sysa = QScrollArea(); sysa.setWidgetResizable(True); sysa.setFrameShape(QFrame.NoFrame)
        sysa.setWidget(sysw); sysa.viewport().setAutoFillBackground(False); sysw.setAutoFillBackground(False)
        self.tabs.addTab(sysa, tr_("System"))
        self._build_video_tab(win)

        navw = QWidget(); nv = QVBoxLayout(navw); nv.setContentsMargins(16, 16, 16, 16); nv.setSpacing(10)
        nh = QLabel(tr_("Häkchen = in der Leiste anzeigen. Die Reihenfolge änderst du per Ziehen oder mit den Pfeilen, "
                    "einen Namen per Doppelklick. Einträge direkt unter „Automatische Listen“ erscheinen als Unterpunkte."))
        nh.setObjectName("hint"); nh.setWordWrap(True)
        nv.addWidget(nh)
        row = QHBoxLayout()
        self.navlist = QListWidget(); self.navlist.setObjectName("navcfg")
        self.navlist.setDragDropMode(QAbstractItemView.InternalMove)
        self.navlist.setIconSize(QSize(16, 16))
        row.addWidget(self.navlist, 1)
        nb = QVBoxLayout(); nb.setSpacing(6)
        for text, slot in ((tr_("▲  Nach oben"), lambda: self._nav_move(-1)), (tr_("▼  Nach unten"), lambda: self._nav_move(1)),
                           (tr_("Umbenennen…"), self._nav_rename), (tr_("Trennlinie einfügen"), self._nav_add_sep),
                           (tr_("Trennlinie entfernen"), self._nav_remove_sep), (tr_("Standard"), self._nav_reset)):
            b = QPushButton(text); b.setAutoDefault(False); b.clicked.connect(slot); nb.addWidget(b)
        nb.addStretch()
        row.addLayout(nb)
        nv.addLayout(row, 1)
        self.tabs.addTab(self._scrolled(navw), tr_("Navigation"))
        self.orig_nav = win.nav_layout()
        self._fill_navlist(self.orig_nav)
        self.navlist.itemChanged.connect(lambda _it: self._nav_preview())
        self.navlist.model().rowsMoved.connect(lambda *_: self._nav_preview())
        self.navlist.itemDoubleClicked.connect(lambda _it: self._nav_rename())
        self._build_jf_tab(win)
        self.tabs.setTabVisible(self.TAB_JF, win.feat("jellyfin"))
        ab = QScrollArea(); ab.setWidgetResizable(True); ab.setFrameShape(QFrame.NoFrame)
        ap = AboutPage(win); ab.setWidget(ap)
        ab.viewport().setAutoFillBackground(False); ap.setAutoFillBackground(False)
        ap.beta.toggled.connect(lambda v: self.s_ubeta.isChecked() != v and self.s_ubeta.setChecked(v))
        self.s_ubeta.toggled.connect(lambda v: ap.beta.isChecked() != v and ap.beta.setChecked(v))
        ab.viewport().setAutoFillBackground(False); ap.setAutoFillBackground(False)
        self.tabs.addTab(ab, tr_("Über"))

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Apply | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(tr_("OK"))
        bb.button(QDialogButtonBox.Apply).setText(tr_("Übernehmen"))
        bb.button(QDialogButtonBox.Apply).setToolTip(tr_("Einstellungen übernehmen, Fenster bleibt offen"))
        bb.button(QDialogButtonBox.Cancel).setText(tr_("Abbrechen"))
        bb.accepted.connect(self.accept); bb.rejected.connect(self.reject)
        bb.button(QDialogButtonBox.Apply).clicked.connect(self.apply)
        lay.addWidget(bb)
        self.tabs.setCurrentIndex(tab)

    @staticmethod
    def _scrolled(w):
        """Reiterinhalt in eine Bildlaufleiste packen – so lässt sich das Fenster beliebig klein ziehen."""
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setFrameShape(QFrame.NoFrame)
        sa.setWidget(w); sa.viewport().setAutoFillBackground(False); w.setAutoFillBackground(False)
        return sa

    def _fit_tabs(self):
        """Beim Öffnen breit genug, dass alle Reiter (bis „Über“) ohne Pfeile sichtbar sind – kleiner ziehen
        bleibt möglich (dann erscheinen Pfeile an der Reiterleiste, lange Reiter scrollen)."""
        if getattr(self, "_fitted", False):
            return
        self._fitted = True
        self.setMinimumSize(480, 360)
        m = self.layout().contentsMargins()
        need = self.tabs.tabBar().sizeHint().width() + m.left() + m.right() + 24
        scr = self.screen().availableGeometry() if self.screen() else None
        if scr is not None:
            need = min(need, int(scr.width() * 0.95))
        if self.width() < need:
            self.resize(need, self.height())

    def showEvent(self, e):
        super().showEvent(e)
        self._fit_tabs()           # nach dem Polieren (Schrift/Stil) noch einmal messen
        jobs, self._after_show = self._after_show, []
        for job in jobs:
            QTimer.singleShot(60, job)

    def done(self, r):
        gd = getattr(self.win, "_glass", None)
        if gd is None or getattr(self, "_nn_closing", False):
            return super().done(r)
        self._nn_closing = True
        try:
            self.win._dialog_closed_at = time.monotonic() + 0.4      # Ausblenden dauert noch einen Moment
        except Exception:
            pass
        gd.animate_out(self, lambda: QDialog.done(self, r))

    def _folders(self):
        return [self.flist.item(i).text() for i in range(self.flist.count())]

    def _add_folder(self):
        d = pick_folder(self, tr_("Musikordner wählen"), str(Path.home()))
        if d and d not in self._folders():
            self.flist.addItem(d)

    def _remove_folders(self):
        for it in self.flist.selectedItems():
            self.flist.takeItem(self.flist.row(it))

    def _save(self):
        w = self.win
        changed = self._folders() != w.folders()
        w.settings.setValue("folders", self._folders())
        w.settings.setValue("library/scan_on_start", self.scan_start.isChecked())
        watch_changed = self.watch.isChecked() != w.settings.value("library/watch", True, type=bool)
        w.settings.setValue("library/watch", self.watch.isChecked())
        if watch_changed:
            QTimer.singleShot(0, lambda: w.rescan(quiet=True))
        w.settings.setValue("library/add_opened", self.add_opened.isChecked())
        w.settings.setValue("online/write_tags", self.o_tags.isChecked())
        w.settings.setValue("online/embed_cover", self.o_embed.isChecked())
        w.settings.setValue("online/folder_cover", self.o_folder.isChecked())
        w.settings.setValue("scrobble/lb_on", self.sc_lb.isChecked())
        w.settings.setValue("scrobble/lb_token", self.sc_lb_token.text().strip())
        w.settings.setValue("scrobble/lfm_on", self.sc_lfm.isChecked())
        w.settings.setValue("scrobble/lfm_key", self.sc_key.text().strip())
        w.settings.setValue("scrobble/lfm_secret", self.sc_secret.text().strip())
        w.scrobbler.configure(w.scrobble_config())
        if self.o_lyrics.isChecked() != w.settings.value("online/lyrics", True, type=bool):
            w.settings.setValue("online/lyrics", self.o_lyrics.isChecked())
            if w.cur and w.lyrics_on and not w.lyrics:
                w.load_lyrics(w.cur["t"], force=True)
        w.settings.setValue("edit/write_files", self.o_edit.isChecked())
        if self.o_rate.isChecked() != w.ratings_to_files():
            w.settings.setValue("edit/write_ratings", self.o_rate.isChecked())
            if self.o_rate.isChecked():
                w.settings.setValue("edit/ratings_synced", False)
                w.sync_ratings_to_files()
        w.settings.setValue("system/tray", self.s_tray.isChecked())
        w.settings.setValue("system/close_action", self.s_close.currentData())
        w.settings.setValue("system/close_to_tray", self.s_close.currentData() != "quit")   # für ältere Versionen
        if self.s_pre.isChecked() != w.settings.value("system/preload", False, type=bool):
            if set_autostart(self.s_pre.isChecked()):
                w.settings.setValue("system/preload", self.s_pre.isChecked())
        w.settings.setValue("system/mpris", self.s_mpris.isChecked())
        w.settings.setValue("ui/splash", self.s_splash.isChecked())
        w.settings.setValue("update/check", self.s_ucheck.currentData())
        if self.s_umode is not None:
            w.settings.setValue("update/mode", self.s_umode.currentData())
        w.settings.setValue("audio/mpv", self.s_mpv.isChecked())
        w.settings.setValue("audio/gapless", self.s_gapless.isChecked())
        out = (self.s_dev.currentData() or "auto", self.s_bp.isChecked(), self.s_xf.value(), self.s_xf_album.isChecked(),
               self.s_bpv.isChecked())
        old = (w.settings.value("audio/device", "auto") or "auto", w.settings.value("audio/bitperfect", False, type=bool),
               w.settings.value("audio/crossfade", 0, type=int), w.settings.value("audio/xf_album_gapless", True, type=bool),
               w.settings.value("audio/bp_volume", False, type=bool))
        if out != old:
            w.settings.setValue("audio/bp_volume", out[4])
            w.settings.setValue("audio/device", out[0]); w.settings.setValue("audio/bitperfect", out[1])
            w.settings.setValue("audio/crossfade", out[2]); w.settings.setValue("audio/xf_album_gapless", out[3])
            w.apply_output_settings()
        w.settings.setValue("system/no_sleep", self.s_nosleep.isChecked())
        w.settings.setValue("video/hwdec", self.v_hw.currentData())
        w.settings.setValue("video/mpv", self.v_mpv.isChecked())
        w.settings.setValue("video/surround", self.v_surround.isChecked())
        w.player.surround = self.v_surround.isChecked()
        if w.player.mv is not None:
            w.player.mv.set_surround(w.player.surround)
        w.player.video_mpv = bool(w.player.mp) and self.v_mpv.isChecked()
        w.player.video_hwdec = mpv_hwdec(self.v_hw.currentData())
        if w.player.mv is not None:
            try:
                w.player.mv.m.hwdec = w.player.video_hwdec      # mpv übernimmt das ab dem nächsten Video
            except Exception:
                pass
        w.settings.setValue("video/hwtex", self.v_tex.isChecked())
        w.settings.setValue("video/quality", self.v_quality.currentData())
        w.player.video_quality = "standard" if SAFE_MODE else self.v_quality.currentData()
        if w.player.mv is not None:
            w.player.mv.set_video_quality(w.player.video_quality)
        w.settings.setValue("video/audio_lang", self.v_alang.currentData())
        w.settings.setValue("video/sub_lang", self.v_slang.currentData())
        w.settings.setValue("video/subs", self.v_subs.currentData())
        w.settings.setValue("video/srt_auto", self.v_srt.isChecked())
        w.settings.setValue("video/resume", self.v_resume.isChecked())
        w.settings.setValue("video/restore_on_start", self.v_restore.isChecked())
        w.update_sleep_guard()
        w.apply_nav_layout(self._layout_from_list(), save=True)
        w._prepare_next()
        if getattr(w, "tray", None):
            w.tray.setVisible(self.s_tray.isChecked())
        w.save_theme(self.theme.t)
        w.settings.setValue("window/frameless", self.theme.frameless.isChecked())
        return changed

    def _scan_now(self):
        self._save()
        if self.win.scanner or self.win.batch:
            self.win.flash(tr_("Die Bibliothek wird gerade schon eingelesen …"))
            return
        self.win._manual_scan = True
        self.win.rescan(full=True)
        self.lib_info.setText(tr_("Wird eingelesen …"))

    def _batch_now(self):
        self.accept()
        self.win.start_batch()

    # ── Reiter Video ──────────────────────────────────────────────────────
    def _build_video_tab(self, win):
        st = win.settings
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(16, 16, 16, 16); v.setSpacing(10)
        v.addWidget(QLabel(tr_("<b>Wiedergabe</b>")))
        self.v_mpv = QCheckBox(tr_("Videos über mpv abspielen (empfohlen)"))
        self.v_mpv.setChecked(st.value("video/mpv", True, type=bool))
        self.v_mpv.setEnabled(bool(getattr(win.player, "mp", None)))
        v.addWidget(self.v_mpv)
        self.v_surround = QCheckBox(tr_("Mehrkanal-Ton (5.1/7.1) unverändert ausgeben – nur mit Surround-Anlage"))
        self.v_surround.setToolTip(tr_("Ohne Häkchen mischt NeoNote Filmton auf Stereo herunter, damit an Lautsprechern "
                                       "und Kopfhörern die Stimmen aus dem Mittenkanal nicht fehlen."))
        self.v_surround.setChecked(st.value("video/surround", False, type=bool))
        v.addWidget(self.v_surround)
        mh = QLabel(tr_("mpv zeichnet das Bild direkt auf der Grafikkarte: flüssiges 4K, HDR-Videos mit richtigen Farben "
                        "auf normalen Bildschirmen, Bild-Untertitel von Blu-rays und DVDs sowie Kapitel. Ohne Häkchen "
                        "spielt NeoNote Videos wie bisher über Qt Multimedia ab. Wirkt ab dem nächsten Video."))
        mh.setObjectName("hint"); mh.setWordWrap(True); v.addWidget(mh)
        v.addSpacing(8)
        v.addWidget(QLabel(tr_("<b>Bildqualität</b>")))
        gq = QGridLayout(); gq.setHorizontalSpacing(12); gq.setVerticalSpacing(6)
        self.v_quality = QComboBox()
        self.v_quality.addItem(tr_("Standard"), "standard")
        self.v_quality.addItem(tr_("Hoch (braucht eine stärkere Grafikkarte)"), "high")
        self.v_quality.setCurrentIndex(max(0, self.v_quality.findData(st.value("video/quality", "standard"))))
        gq.addWidget(self.v_quality, 0, 0); gq.setColumnStretch(1, 1)
        v.addLayout(gq)
        qh = QLabel(tr_("„Hoch“ nutzt schärfere Filter beim Vergrößern und Verkleinern, glättet Streifen in Farbverläufen "
                        "(z. B. Himmel bei stark komprimierten Videos) und rechnet HDR genauer um. Das Bild wird dabei "
                        "nicht verfälscht. Ruckelt ein Video, zurück auf „Standard“ stellen. Gilt nur für Videos über mpv "
                        "und wirkt sofort."))
        qh.setObjectName("hint"); qh.setWordWrap(True); v.addWidget(qh)
        v.addSpacing(8)
        v.addWidget(QLabel(tr_("<b>Hardwarebeschleunigung</b>")))
        g = QGridLayout(); g.setHorizontalSpacing(12); g.setVerticalSpacing(6)
        g.addWidget(QLabel(tr_("Videos decodieren mit")), 0, 0)
        self.v_hw = QComboBox()
        self.v_hw.addItem(tr_("Automatisch (empfohlen)"), "auto")
        self.v_hw.addItem(tr_("Nur Prozessor (keine Beschleunigung)"), "off")
        for key, label in HWDEC_CHOICES:
            self.v_hw.addItem(label, key)
        self.v_hw.setCurrentIndex(max(0, self.v_hw.findData(st.value("video/hwdec", "auto"))))
        g.addWidget(self.v_hw, 0, 1); g.setColumnStretch(2, 1)
        v.addLayout(g)
        self.v_tex = QCheckBox(tr_("Bilder direkt auf der Grafikkarte umwandeln (weniger Prozessorlast)"))
        self.v_tex.setChecked(st.value("video/hwtex", IS_WIN, type=bool))
        v.addWidget(self.v_tex)
        hh = QLabel(tr_("Die Grafikkarte entlastet den Prozessor und spart bei 4K- und HEVC-Videos viel Strom. "
                        "Ruckelt ein Video, bleibt das Bild schwarz oder stimmen die Farben nicht, stell hier "
                        "„Nur Prozessor“ ein oder nimm das Häkchen darunter weg. Bei Videos über mpv wirkt die Änderung "
                        "ab dem nächsten Video, sonst nach einem Neustart von NeoNote."))
        hh.setObjectName("hint"); hh.setWordWrap(True); v.addWidget(hh)
        cur = active_hwdec_text()
        if cur:
            ch = QLabel(tr_("Zurzeit: {0}").format(cur)); ch.setObjectName("hint"); v.addWidget(ch)
        v.addSpacing(8)
        v.addWidget(QLabel(tr_("<b>Tonspur und Untertitel</b>")))
        g2 = QGridLayout(); g2.setHorizontalSpacing(12); g2.setVerticalSpacing(6)

        def lang_box(key, first):
            b = QComboBox(); b.addItem(first, "")
            for code in VIDEO_LANGS:
                b.addItem(lang_label(code), code)
            b.setCurrentIndex(max(0, b.findData(st.value(key, ""))))
            return b
        g2.addWidget(QLabel(tr_("Bevorzugte Tonspur")), 0, 0)
        self.v_alang = lang_box("video/audio_lang", tr_("Wie in der Datei vorgegeben"))
        g2.addWidget(self.v_alang, 0, 1)
        g2.addWidget(QLabel(tr_("Untertitel einschalten")), 1, 0)
        self.v_subs = QComboBox()
        for key, label in (("off", tr_("Nie automatisch")),
                           ("foreign", tr_("Wenn die Tonspur eine andere Sprache hat")),
                           ("always", tr_("Immer, wenn vorhanden"))):
            self.v_subs.addItem(label, key)
        self.v_subs.setCurrentIndex(max(0, self.v_subs.findData(st.value("video/subs", "off"))))
        g2.addWidget(self.v_subs, 1, 1)
        g2.addWidget(QLabel(tr_("Sprache der Untertitel")), 2, 0)
        self.v_slang = lang_box("video/sub_lang", tr_("Sprache von NeoNote"))
        g2.addWidget(self.v_slang, 2, 1)
        g2.setColumnStretch(2, 1)
        lw = max(QFontMetrics(self.font()).horizontalAdvance(t) for t in
                 (tr_("Videos decodieren mit"), tr_("Bevorzugte Tonspur"), tr_("Untertitel einschalten"),
                  tr_("Sprache der Untertitel"))) + 16
        g.setColumnMinimumWidth(0, lw); g2.setColumnMinimumWidth(0, lw)
        v.addLayout(g2)
        self.v_resume = QCheckBox(tr_("Lange Videos und Hörbücher (ab 20 Minuten) an der letzten Stelle fortsetzen"))
        self.v_resume.setChecked(st.value("video/resume", True, type=bool))
        self.v_restore = QCheckBox(tr_("Beim Start das zuletzt gespielte Video wieder öffnen (Standbild an der letzten Stelle)"))
        self.v_restore.setChecked(st.value("video/restore_on_start", False, type=bool))
        self.v_srt = QCheckBox(tr_("Gleichnamige Untertiteldatei (.srt) neben dem Video automatisch laden"))
        self.v_srt.setChecked(st.value("video/srt_auto", True, type=bool))
        v.addWidget(self.v_srt)
        v.addWidget(self.v_resume)
        v.addWidget(self.v_restore)
        sh = QLabel(tr_("Gilt für jedes neu geöffnete Video. Während der Wiedergabe kannst du Tonspur und Untertitel "
                        "jederzeit über den Button in der Steuerleiste wechseln."))
        sh.setObjectName("hint"); sh.setWordWrap(True); v.addWidget(sh)
        v.addStretch()
        self.tabs.addTab(self._scrolled(w), tr_("Video"))

    # ── Reiter Jellyfin ───────────────────────────────────────────────────
    # ── Reiter Funktionen ─────────────────────────────────────────────────
    def _feat_on(self, key):
        cb = getattr(self, "feat_cb", {}).get(key)
        return cb.isChecked() if cb is not None else self.win.feat(key)

    def _build_features_tab(self, win):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(16, 16, 16, 16); v.setSpacing(4)
        h = QLabel(tr_("Schalte aus, was du nicht brauchst – es verschwindet dann ganz aus NeoNote: Buttons, Einträge "
                   "in der Navigation und Reiter in den Einstellungen. Einschalten bringt alles zurück, deine "
                   "Einstellungen und Daten bleiben dabei erhalten."))
        h.setObjectName("hint"); h.setWordWrap(True); v.addWidget(h); v.addSpacing(8)
        self.feat_cb = {}
        for key, name, desc in FEATURES:
            cb = QCheckBox(name); cb.setChecked(win.feat(key))
            cb.toggled.connect(self._feat_preview)
            d = QLabel(desc); d.setObjectName("hint"); d.setWordWrap(True)
            d.setContentsMargins(26, 0, 0, 6)
            v.addWidget(cb); v.addWidget(d)
            self.feat_cb[key] = cb
        v.addStretch()
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setFrameShape(QFrame.NoFrame)
        sa.setWidget(w); sa.viewport().setAutoFillBackground(False); w.setAutoFillBackground(False)
        self.tabs.addTab(sa, tr_("Funktionen"))

    def _feat_preview(self):
        """Im Dialog gleich zeigen, was sich ändert (Jellyfin-Reiter, Navigationsliste) – wirksam erst beim Übernehmen."""
        self.tabs.setTabVisible(self.TAB_JF, self._feat_on("jellyfin"))
        if hasattr(self, "navlist"):
            row = self.navlist.currentRow()
            self._fill_navlist(self._layout_from_list())
            self.navlist.setCurrentRow(row)

    def _build_jf_tab(self, win):
        st = win.settings
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(16, 16, 16, 16); v.setSpacing(10)
        v.addWidget(QLabel(tr_("<b>Jellyfin-Server</b>")))
        h = QLabel(tr_("Musik von deinem Jellyfin-Server (z. B. auf dem Raspberry Pi) erscheint links unter "
                   "„Jellyfin“ – mit denselben Ansichten wie deine eigene Bibliothek. NeoNote speichert dabei "
                   "nur ein Anmeldezeichen, nicht dein Passwort – und zwar im Passwortspeicher des Systems."))
        h.setObjectName("hint"); h.setWordWrap(True); v.addWidget(h)
        form = QFormLayout(); form.setSpacing(8)
        self.jf_url = QLineEdit(st.value("jf/url", "")); self.jf_url.setPlaceholderText("http://raspberrypi:8096")
        self.jf_user = QLineEdit(st.value("jf/user", ""))
        self.jf_pw = QLineEdit(); self.jf_pw.setEchoMode(QLineEdit.Password)
        self.jf_pw.setPlaceholderText(tr_("nur zum Verbinden nötig"))
        add_reveal(self.jf_pw)
        form.addRow(tr_("Adresse"), self.jf_url); form.addRow(tr_("Benutzer"), self.jf_user); form.addRow(tr_("Passwort"), self.jf_pw)
        self.jf_q = QComboBox()
        for k, label in Jellyfin.QUALITIES:
            self.jf_q.addItem(label, k)
        qi = max(0, self.jf_q.findData(st.value("jf/quality", "orig")))
        self.jf_q.setCurrentIndex(qi)
        form.addRow(tr_("Qualität beim Streamen"), self.jf_q)
        v.addLayout(form)
        row = QHBoxLayout()
        self.jf_btn = QPushButton(tr_("Verbinden")); self.jf_btn.clicked.connect(self._jf_connect)
        on_enter([self.jf_url, self.jf_user, self.jf_pw], lambda: self.jf_btn.isEnabled() and self._jf_connect())
        self.jf_out = QPushButton(tr_("Trennen")); self.jf_out.clicked.connect(self._jf_disconnect)
        self.jf_reload = QPushButton(tr_("Bibliothek neu laden")); self.jf_reload.clicked.connect(lambda: win.jf_refresh(quiet=False))
        row.addWidget(self.jf_btn); row.addWidget(self.jf_reload); row.addWidget(self.jf_out); row.addStretch()
        v.addLayout(row)
        self.jf_status = QLabel(""); self.jf_status.setWordWrap(True); self.jf_status.setTextFormat(Qt.PlainText)
        v.addWidget(self.jf_status)
        qh = QLabel(tr_("„Original“ spielt die Dateien unverändert (ideal im Heimnetz). Unterwegs, z. B. über "
                    "WireGuard, wandelt Jellyfin auf Wunsch in kleinere MP3s um. Mit Rechtsklick ▸ „Offline "
                    "speichern“ legst du Titel und Alben auf diesem Rechner ab."))
        qh.setObjectName("hint"); qh.setWordWrap(True); v.addWidget(qh)
        n_off = len(win.jf_lib.offline)
        self.jf_off = QPushButton(tr_("Alle Offline-Kopien löschen ({0})").format(n_off))
        self.jf_off.setEnabled(n_off > 0)
        self.jf_off.clicked.connect(lambda: (win.jf_drop_offline(win.jf_lib.tracks), self.jf_off.setEnabled(False)))
        v.addWidget(self.jf_off, 0, Qt.AlignLeft)
        v.addStretch()
        self.tabs.addTab(self._scrolled(w), tr_("Jellyfin"))
        self._jf_update()

    def _jf_update_safe(self):
        try:
            self._jf_update()
        except RuntimeError:                   # Einstellungen inzwischen geschlossen
            pass

    def _jf_update(self, msg=None):
        win = self.win
        on = win.jf is not None
        self.jf_out.setEnabled(on or bool(win.settings.value("jf/user_id", "")))
        self.jf_reload.setEnabled(on)
        self.jf_btn.setText(tr_("Neu verbinden") if on else tr_("Verbinden"))
        if msg is not None:
            self.jf_status.setText(msg)
        elif on:
            n = len(win.jf_lib.tracks)
            txt = tr_("✓ Verbunden als {0} mit {1} · {2} Titel").format(
                win.settings.value('jf/user', ''), win.settings.value('jf/server', 'Jellyfin'), fmt_int(n))
            where = win.settings.value("jf/token_store", "")
            if where == "system":
                txt += "\n" + tr_("🔒 Das Anmeldezeichen liegt sicher in: {0}").format(SecretStore.system_name())
            elif where == "settings" or win.settings.value("jf/token", ""):
                txt += "\n" + tr_("⚠ Kein Passwortspeicher gefunden – das Anmeldezeichen liegt in den Einstellungen "
                                  "von NeoNote. Unter Linux hilft z. B. KWallet oder der GNOME-Schlüsselbund.")
            self.jf_status.setText(txt)
        else:
            self.jf_status.setText(win._jf_token_err or tr_("Nicht verbunden."))

    def _jf_connect(self):
        win = self.win
        url, user, pw = self.jf_url.text().strip().rstrip("/"), self.jf_user.text().strip(), self.jf_pw.text()
        if url and "://" not in url:
            url = "http://" + url
            self.jf_url.setText(url)
        if not url or not user:
            self._jf_update(tr_("Bitte Adresse und Benutzer eintragen."))
            return
        quality = self.jf_q.currentData()
        cli = Jellyfin(url, "", "", win.settings.value("jf/device_id", "") or "neonote", quality)
        self.jf_btn.setEnabled(False); self._jf_update(tr_("Verbinde …"))

        def ui(fn):
            """Anzeige im Dialog – der darf inzwischen geschlossen sein (er blockiert den Player nicht mehr)."""
            try:
                fn()
            except RuntimeError:
                pass

        def go(public):
            try:
                self.isVisible()
            except RuntimeError:                       # Einstellungen inzwischen geschlossen: nicht verbinden
                return
            if public:
                q = QMessageBox(QMessageBox.Warning, tr_("Unverschlüsselte Verbindung"), tr_(
                    "„{0}“ liegt nicht in deinem Heimnetz, und die Adresse beginnt mit http:// – Benutzername, Passwort "
                    "und Musik gehen dann unverschlüsselt durchs Internet und lassen sich unterwegs mitlesen.\n\n"
                    "Besser: https:// verwenden (z. B. über einen Reverse-Proxy wie Caddy) oder über ein VPN wie "
                    "WireGuard ins Heimnetz verbinden.").format(urllib.parse.urlsplit(url).hostname or url), parent=self)
                go_on = q.addButton(tr_("Trotzdem verbinden"), QMessageBox.AcceptRole)
                q.addButton(tr_("Abbrechen"), QMessageBox.RejectRole)
                q.exec()
                if q.clickedButton() is not go_on:
                    ui(lambda: (self.jf_btn.setEnabled(True), self._jf_update(tr_("Nicht verbunden."))))
                    return
            win.run_job(lambda: cli.login(user, pw), ok, fail)

        def ok(info):
            # erst speichern und verbinden, dann die Anzeige – auch wenn der Dialog schon zu ist
            st = win.settings
            st.setValue("jf/url", url); st.setValue("jf/user", info["user"])
            st.setValue("jf/user_id", cli.user_id); st.setValue("jf/server", info["server"])
            win._jf_store_token(cli.token, after=self._jf_update_safe)
            st.setValue("jf/quality", quality)
            win._jf_setup()
            win.jf_refresh(quiet=False)
            ui(lambda: (self.jf_btn.setEnabled(True), self.jf_pw.clear(), self._jf_update(
                tr_("✓ Verbunden mit {0} (Jellyfin {1}). Die Bibliothek wird geladen …").format(info['server'],
                                                                                              info['version']))))

        def fail(msg):
            ui(lambda: (self.jf_btn.setEnabled(True), self._jf_update(f"✗ {msg}")))
        if url.lower().startswith("http://"):
            win.run_job(lambda: url_is_public(url), go, lambda _m: go(False))
        else:
            go(False)

    def _jf_disconnect(self):
        win = self.win
        if win.jf:
            cli = win.jf
            win.run_job(cli.logout, lambda _r: None, lambda _m: None)
        win._jf_forget_token()
        win.settings.remove("jf/user_id")
        win._jf_setup()
        win.jf_lib.clear()
        if win.state.startswith("jf:"):
            win.navigate("artists")
        self._jf_update()

    def accept(self):
        self.apply(close=True)

    def apply(self, close=False):
        """Übernehmen: speichern und anwenden. Ohne close bleibt das Fenster offen, Abbrechen nimmt danach
        nur noch spätere Änderungen zurück."""
        if getattr(self, "feat_cb", None):
            changed = False
            for key, cb in self.feat_cb.items():
                if cb.isChecked() != self.win.feat(key):
                    self.win.settings.setValue(f"features/{key}", cb.isChecked()); changed = True
            if changed:
                self.win.apply_features()
        if win_q := getattr(self, "jf_q", None):
            q = win_q.currentData()
            if q != self.win.settings.value("jf/quality", "orig"):
                self.win.settings.setValue("jf/quality", q)
                if self.win.jf:
                    self.win.jf.quality = q
        newly_writing = self.o_tags.isChecked() and not self.win.online_opts()["write_tags"]
        if self._save():
            QTimer.singleShot(0, self.win.rescan)
        self.orig_theme = dict(self.win.theme_dict)
        self.orig_nav = self._layout_from_list()
        if close:
            super().accept()
        pending = {p: c for p, c in self.win.local_lib.overrides.items() if c}
        if newly_writing and pending:
            if QMessageBox.question(self.win, APP_NAME,
                                    tr_("Für {0} Titel gibt es Ergänzungen, die bisher nur in der Bibliothek gespeichert sind.\n\nSollen diese jetzt auch in die Musikdateien geschrieben werden?").format(len(pending))
                                    ) == QMessageBox.Yes:
                self.win.write_pending()

    def reject(self):
        # Vorschau zurücknehmen – aber nur, was sich wirklich geändert hat (Darstellung neu aufbauen ist teuer)
        w = self.win
        if w.theme_dict != self.orig_theme:
            w.apply_theme(self.orig_theme)
        if self._layout_from_list() != self.orig_nav:
            w.apply_nav_layout(self.orig_nav, save=False)
        fl = w.settings.value("window/frameless", True, type=bool)
        if fl != w.frameless:
            w.set_frameless(fl)
        super().reject()


class LookupDialog(QDialog):
    """Albuminformationen bei MusicBrainz suchen und übernehmen."""

    def __init__(self, win, album):
        super().__init__(win)
        self.win, self.album = win, album
        self.gen, self.release, self.cover = 0, None, None
        self.closed = False
        self.setWindowTitle(tr_("Albuminformationen suchen – {0}").format(album['title']))
        self.resize(980, 600)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 12); lay.setSpacing(10)

        top = QHBoxLayout()
        self.e_album = QLineEdit(album["title"]); self.e_artist = QLineEdit(album["artist"])
        for w in (self.e_album, self.e_artist):
            w.returnPressed.connect(self.search)
        bs = QPushButton(tr_("Suchen")); bs.clicked.connect(self.search)
        top.addWidget(QLabel(tr_("Album"))); top.addWidget(self.e_album, 3)
        top.addWidget(QLabel(tr_("Interpret"))); top.addWidget(self.e_artist, 2); top.addWidget(bs)
        lay.addLayout(top)

        split = QSplitter(Qt.Horizontal)
        self.res = QTreeWidget()
        self.res.setHeaderLabels([tr_("Album"), tr_("Interpret"), tr_("Jahr"), tr_("Land"), tr_("Titel"), tr_("Format"), tr_("Label"), tr_("Treffer")])
        self.res.setRootIsDecorated(False); self.res.setAlternatingRowColors(True)
        hh = self.res.header()
        hh.setStretchLastSection(False)
        for c, wdt in ((0, 230), (1, 130), (2, 45), (3, 40), (4, 40), (5, 70), (7, 55)):
            hh.setSectionResizeMode(c, QHeaderView.Interactive); hh.resizeSection(c, wdt)
        hh.setSectionResizeMode(6, QHeaderView.Stretch)
        self.res.currentItemChanged.connect(lambda cur, _p: cur and self._select(cur))
        split.addWidget(self.res)

        right = QWidget(); rv = QVBoxLayout(right); rv.setContentsMargins(8, 0, 0, 0)
        self.cov = QLabel("—"); self.cov.setFixedSize(220, 220); self.cov.setAlignment(Qt.AlignCenter)
        self.cov.setObjectName("coverbox")
        self.info = QLabel(); self.info.setWordWrap(True)
        self.tl = QListWidget()
        rv.addWidget(self.cov, 0, Qt.AlignHCenter); rv.addWidget(self.info); rv.addWidget(self.tl, 1)
        right.setFixedWidth(280)
        split.addWidget(right)
        split.setStretchFactor(0, 1)
        lay.addWidget(split, 1)

        orow = QHBoxLayout()
        self.r_fill = QRadioButton(tr_("Nur fehlende Angaben ergänzen")); self.r_fill.setChecked(True)
        self.r_over = QRadioButton(tr_("Vorhandene Angaben überschreiben"))
        self.r_over.setToolTip(tr_("Titel, Jahr, Genre und Titelnummern werden durch die Angaben von MusicBrainz ersetzt."))
        has_cover = (cover_path(album['key'])).exists()
        self.c_cover = QCheckBox(tr_("Cover übernehmen") if not has_cover else tr_("Vorhandenes Cover ersetzen"))
        self.c_cover.setChecked(not has_cover)
        for w in (self.r_fill, self.r_over):
            w.toggled.connect(self._update_preview)
        self.c_cover.toggled.connect(self._update_preview)
        orow.addWidget(self.r_fill); orow.addWidget(self.r_over); orow.addSpacing(20); orow.addWidget(self.c_cover)
        orow.addStretch()
        lay.addLayout(orow)

        opts = win.online_opts()
        target = (tr_("Änderungen werden in die Musikdateien geschrieben.") if opts["write_tags"] else
                  tr_("Änderungen werden nur in der NeoNote-Bibliothek gespeichert (Einstellungen ▸ Online-Informationen)."))
        brow = QHBoxLayout()
        self.status = QLabel(); self.status.setObjectName("hint"); self.status.setWordWrap(True)
        tl = QLabel(target); tl.setObjectName("hint")
        sv = QVBoxLayout(); sv.addWidget(self.status); sv.addWidget(tl)
        self.bapply = QPushButton(tr_("Übernehmen")); self.bapply.setDefault(True); self.bapply.setEnabled(False)
        self.bapply.clicked.connect(self.apply)
        bc = QPushButton(tr_("Abbrechen")); bc.clicked.connect(self.reject)
        brow.addLayout(sv, 1); brow.addWidget(self.bapply); brow.addWidget(bc)
        lay.addLayout(brow)
        QTimer.singleShot(0, self.search)

    def _run(self, fn, ok):
        g = self.gen
        self.win.run_job(fn, lambda res: (not self.closed and g == self.gen) and ok(res),
                         lambda msg: (not self.closed and g == self.gen) and self._fail(msg))

    def _fail(self, msg):
        self.status.setText(msg)

    def search(self):
        self.gen += 1
        self.res.clear(); self.tl.clear(); self.info.setText(""); self.cov.setPixmap(QPixmap()); self.cov.setText("—")
        self.release = None; self.bapply.setEnabled(False)
        self.status.setText(tr_("Suche bei MusicBrainz …"))
        a, b = self.e_album.text().strip(), self.e_artist.text().strip()
        self._run(lambda: mb_search(a, b) or mb_search(a, b, fuzzy=True), self._results)

    def _results(self, results):
        n = len(self.album["tracks"])
        for r in results:
            it = QTreeWidgetItem([r["title"], r["artist"], r["year"], r["country"], str(r["tracks"]),
                                  r["format"], r["label"], f"{r['score']} %"])
            it.setData(0, Qt.UserRole, r["id"]); it.setData(1, Qt.UserRole, r["rgid"])
            if r["tracks"] == n:
                f = it.font(4); f.setBold(True); it.setFont(4, f)
            self.res.addTopLevelItem(it)
        if not results:
            self.status.setText(tr_("Keine Treffer. Ändere Album- oder Interpretennamen und suche erneut."))
            return
        self.status.setText(tr_("{0} Treffer. Fett gedruckte Titelanzahl = passt zu deinem Album ({1} Titel).").format(len(results), n))
        best = next((i for i, r in enumerate(results) if r["tracks"] == n and r["score"] >= 80), 0)
        self.res.setCurrentItem(self.res.topLevelItem(best))

    def _select(self, it):
        self.gen += 1
        self.release = self.cover = None
        self.bapply.setEnabled(False)
        self.cov.setPixmap(QPixmap()); self.cov.setText(tr_("Lade …")); self.tl.clear(); self.info.setText("")
        self.status.setText(tr_("Lade Details …"))
        mbid, rgid = it.data(0, Qt.UserRole), it.data(1, Qt.UserRole)
        self._run(lambda: (mb_release(mbid), caa_cover(mbid, rgid)), self._details)

    def _details(self, res):
        rel, cover = res
        self.release, self.cover = rel, cover
        pm = QPixmap()
        if cover and pm.loadFromData(cover):
            self.cov.setPixmap(pm.scaled(220, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.cov.setText(tr_("Kein Cover vorhanden"))
        bits = [b for b in (rel["year"], rel["genre"], rel["label"]) if b]
        self.info.setText(f"<b>{html.escape(rel['title'])}</b><br>{html.escape(rel['artist'])}<br>"
                          f"<span style='color:{T.dim.name()}'>{html.escape(' · '.join(bits))}</span>")
        multi = len({t["disc"] for t in rel["tracks"]}) > 1
        for t in rel["tracks"]:
            num = f"{t['disc']}-{t['pos']}" if multi else str(t["pos"])
            self.tl.addItem(f"{num}.  {t['title']}   {fmt_time(t['length'])}")
        self.bapply.setEnabled(True)
        self._update_preview()

    def _update_preview(self):
        if not self.release:
            return
        ch = plan_changes(self.album, self.release, overwrite=self.r_over.isChecked())
        cover = self.c_cover.isChecked() and self.cover is not None
        parts = []
        if ch:
            parts.append(tr_("{0} von {1} Titeln werden ergänzt bzw. geändert").format(len(ch), len(self.album['tracks'])))
        if cover:
            parts.append(tr_("das Cover wird übernommen"))
        self.status.setText((", ".join(parts) + ".") if parts else tr_("Es gibt nichts zu ergänzen – alle Angaben sind schon vorhanden."))
        self.bapply.setEnabled(bool(parts))

    def apply(self):
        changes = plan_changes(self.album, self.release, overwrite=self.r_over.isChecked())
        cover = self.cover if self.c_cover.isChecked() else None
        opts, album = self.win.online_opts(), self.album
        if opts["write_tags"]:
            changes = with_pending(album, changes, self.win.local_lib.overrides)
        self.bapply.setEnabled(False)
        self.status.setText(tr_("Speichere …"))
        key = album["key"]
        self.win.run_job(lambda: write_album(album, changes, cover, opts, replace_cover=True),
                         lambda failed: self.win.apply_album_result(key, changes, cover is not None, failed),
                         lambda msg: self.win.flash(msg))
        self.closed = True
        super().accept()

    def reject(self):
        self.closed = True
        super().reject()


# ════════════════════════════════════════════════════════════════════════════
#  Hauptfenster
# ════════════════════════════════════════════════════════════════════════════
VIEW_NAMES = {"artists": tr_("Interpret"), "albums": tr_("Album"), "genres": tr_("Genre"), "songs": tr_("Titel@nav"),
              "folders": tr_("Ordner")}


class MainWindow(QMainWindow):
    @property
    def lib(self):
        """Bibliothek der aktuellen Ansicht: eigene Musik oder Jellyfin."""
        return self.jf_lib if self._src == "jf" else self.local_lib

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_AlwaysShowToolTips)      # Windows zeigt Kurzinfos sonst nur im aktiven Fenster
        self.setObjectName("main")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(APP_TITLE)
        self.resize(1360, 820)
        self.setMinimumSize(*self.LIB_MIN)
        self.settings = QSettings(APP_NAME, APP_NAME)
        self.theme_dict = self.load_theme()
        T.update(self.theme_dict)
        self._glass = GlassDialogs(self)       # Dialoge im Look des Fensters (bei eigener Fensterleiste)
        QApplication.instance().installEventFilter(self._glass)
        if IS_WIN:      # Dialoge mit Titelleiste in Fensterfarbe
            self._title_styler = DialogTitleStyler(self)
            QApplication.instance().installEventFilter(self._title_styler)
        self.local_lib, self.stats, self.covers = Library(), Stats(), CoverCache()
        self.scrobbler = Scrobbler()
        self.scrobbler.configure(self.scrobble_config())
        self.smart = read_json_file(SMART_FILE, [])           # intelligente Wiedergabelisten
        if not isinstance(self.smart, list):
            self.smart = []
        self.covers.attach_loader(self)
        self._cover_upd = QTimer(self); self._cover_upd.setSingleShot(True); self._cover_upd.setInterval(16)
        self._cover_upd.timeout.connect(lambda: (self.grid.viewport().update(), self.tracks.viewport().update()))
        self.covers.on_loaded.append(lambda _k: self._cover_upd.isActive() or self._cover_upd.start())
        self.jf_lib = JellyfinLibrary()
        self._src = "local"                     # welche Bibliothek die aktuelle Ansicht zeigt
        self.jf = None
        self.history, self.hpos, self.state = [], -1, "artists"
        self.queue, self.cur, self._eid, self._emap = [], None, 0, {}
        self.shuffle = self.settings.value("shuffle", False, type=bool)
        self.repeat = self.settings.value("repeat", 0, type=int)
        self.scanner = None
        self.batch = None
        self._jobs = set()
        self._counted = False
        self._icons = []
        self.frameless = False
        self._blur_timer = QTimer(self, singleShot=True, interval=120)
        self._blur_timer.timeout.connect(lambda: self._apply_blur())
        self.np_mode = False
        self.lyrics_on = self.settings.value("ui/lyrics", False, type=bool)
        self.vis_style = self.settings.value("ui/vis_style", "off") or "off"
        self.info_on = self.settings.value("ui/artistinfo", False, type=bool) and not self.lyrics_on
        self.lyrics_on = self.lyrics_on and self.feat("lyrics")
        self.info_on = self.info_on and self.feat("artistinfo")
        self.artist_info, self.artist_info_state, self._info_name, self._info_tok = None, "", None, 0
        self.lyrics, self.lyrics_state, self._lyrics_path, self._lyrics_tok = None, "", None, 0
        self.sort_col, self.sort_desc = None, False
        self._pending_pos = None
        self._resume_note = 0
        self._sleep_mode, self._sleep_mins, self._sleep_base, self._sleep_album = None, None, None, None
        self._sleep_end = 0.0
        self._sleep_timer = QTimer(self, interval=1000)
        self._sleep_timer.timeout.connect(self._sleep_tick)
        self._resume_ready = False
        self._really_quit = False
        self._mini_was_max = False
        self._sub_auto_done = False
        self._lang_auto_done = False
        self._srt, self._srt_file, self._srt_starts = None, None, []
        self._quiet_scan = False
        self.watcher = QFileSystemWatcher(self)
        self._resume_timer = QTimer(self, interval=30000, timeout=self._resume_tick)
        self._resume_timer.start()
        self._hang_watch = HangWatch(self)
        self._watch_timer = QTimer(self, singleShot=True, interval=4000)
        self._watch_timer.timeout.connect(lambda: self.rescan(quiet=True))
        self.watcher.directoryChanged.connect(lambda _p: self._watch_timer.start())
        self._end_handled = False
        self._end_watchdog = QTimer(self, singleShot=True, interval=1500)
        self._end_watchdog.timeout.connect(self._end_watchdog_check)
        self.stream_title = ""
        self.sub_mode = "off"
        self._fs = False
        self._fs_was_max = False
        self._overlay = False
        self._winbox_on = False
        self._scroll_pos = {}
        self._ovl_video = False
        self._fades = {}
        self._np_hide_timer = QTimer(self, singleShot=True, interval=700)
        self._np_hide_timer.timeout.connect(self._np_mouse_gone)
        self._fs_timer = QTimer(self, singleShot=True, interval=2500)
        self._fs_timer.timeout.connect(self._fs_hide_controls)
        self.setAcceptDrops(True)
        self.setWindowIcon(app_icon())
        splash_step(tr_("Baue die Oberfläche auf …"), 18)
        self._build_ui()
        self.mini = MiniPlayer(self)
        splash_step(tr_("Bereite die Wiedergabe vor …"), 32)
        self._build_player()
        self.set_frameless(self.settings.value("window/frameless", True, type=bool), initial=True)
        QGuiApplication.instance().applicationStateChanged.connect(self._resume_on_top)
        if self.settings.value("ui/on_top", False, type=bool):
            # „Immer im Vordergrund“ erst setzen, wenn NeoNote nach dem Start ein paar Sekunden flüssig läuft:
            # friert es vorher ein, liegt sonst ein hängendes Fenster über allem (Windows Server/VM, Meldung von Holgi).
            # Im sicheren Modus bleibt es ganz aus.
            if not SAFE_MODE:                      # im sicheren Modus aus – die Stecknadel zeigt das auch
                self.btn_pin.blockSignals(True); self.btn_pin.setChecked(True); self.btn_pin.blockSignals(False)
                QTimer.singleShot(4000, lambda: self.settings.value("ui/on_top", False, type=bool)
                                  and self.set_on_top(True, initial=True))
        splash_step(tr_("Wende das Design an …"), 44)
        self.apply_theme(self.theme_dict)

        splash_step(tr_("Lade die Bibliothek …"), 55)
        self.local_lib.load()
        self.jf_lib.load()
        self._jf_token, self._jf_token_err = None, ""
        self._jf_pending = self.feat("jellyfin") and self.settings.value("jf/token_store", "") == "system"
        self._jf_setup()
        self._jf_load_token()
        splash_step(tr_("Bibliothek geladen: {0} Titel").format(fmt_int(len(self.local_lib.tracks))), 66)
        self._rating_timer = QTimer(self, singleShot=True, interval=2500)
        self._rating_timer.timeout.connect(self._flush_ratings)
        self._rating_busy, self._rating_fail = False, {}
        try:
            self._rating_queue = {str(k): int(v) for k, v in
                                  json.loads(self.settings.value("edit/rating_pending", "{}") or "{}").items()}
        except (ValueError, TypeError, AttributeError):
            self._rating_queue = {}
        self.sync_ratings_to_files()
        if self._rating_queue:
            QTimer.singleShot(8000, self._flush_ratings)
        if not self.folders():
            for cand in (Path.home() / tr_("Musik"), Path.home() / "Music"):
                if cand.is_dir():
                    self.settings.setValue("folders", [str(cand)])
                    break
        splash_step(tr_("Öffne die letzte Ansicht …"), 72)
        last = self.settings.value("session/view", "artists") or "artists"
        try:
            if not self._restore_history(last):
                self.navigate(last)
        except Exception:
            self.history, self.hpos, self._scroll_pos = [], -1, {}
            self.navigate("artists")
        self.refresh_playlists_nav()
        splash_step(tr_("Verbinde die Mediensteuerung …"), 86)
        self.setup_tray()
        self.mpris = None
        if not SAFE_MODE and media_control_available() and self.settings.value("system/mpris", True, type=bool):
            try:
                self.mpris = Smtc(self) if IS_WIN else Mpris(self)
            except Exception:
                self.mpris = None
        splash_step(tr_("Stelle die letzte Sitzung wieder her …"), 94)
        self.restore_session()
        self._mark_current()
        if _SPLASH is not None:
            splash_step(tr_("Lade die Cover …"), 97)
            self._prewarm_covers()
        if self.jf:
            QTimer.singleShot(1500, self.jf_refresh)
        if self.folders() and (not self.local_lib.tracks or self.local_lib.outdated):
            QTimer.singleShot(200, lambda: self.rescan(full=self.local_lib.outdated))
        elif self.folders() and (self.settings.value("library/scan_on_start", True, type=bool)
                                 or self.settings.value("library/watch", True, type=bool)):
            QTimer.singleShot(2500, lambda: self.rescan(quiet=True))   # erst, wenn das Fenster steht
        QTimer.singleShot(8000, self._auto_update_check)

    def _relayout_covers(self):
        """Albumspalte schmaler/breiter gezogen: Cover passt sich an, die Blöcke werden passend hoch."""
        m = self.track_model
        ci = next(i for i, c in enumerate(COLUMNS) if c[0] == "cover")
        eff = album_block(self.tracks.header().sectionSize(ci))[2]
        if m.flat or not m._src_groups:
            m.block_h = eff
            return
        old = math.ceil((m.block_h or (T.cover + 14)) / ROWH)
        m.block_h = eff
        if math.ceil(eff / ROWH) == old:
            self.tracks.viewport().update()
            return
        sel = {id(m.rows[i.row()][2]) for i in self.tracks.selectionModel().selectedRows() if m.rows[i.row()][2]}
        bar = self.tracks.verticalScrollBar()
        frac = bar.value() / max(1, bar.maximum())
        m.set_groups(m._src_groups)
        if sel:
            from PySide6.QtCore import QItemSelection, QItemSelectionModel
            qs = QItemSelection()
            for r, row in enumerate(m.rows):
                if row[2] is not None and id(row[2]) in sel:
                    qs.select(m.index(r, 0), m.index(r, len(COLUMNS) - 1))
            self.tracks.selectionModel().select(qs, QItemSelectionModel.Select)
        bar.setValue(int(frac * bar.maximum()))

    def _prewarm_covers(self):
        """Erste Ansicht einmal unsichtbar zeichnen: lädt alle sichtbaren Cover schon hinter dem Ladebildschirm."""
        self.covers.sync_mode = True
        try:
            self.centralWidget().grab()
        except Exception:
            pass
        finally:
            self.covers.sync_mode = False

    # ── Theme ─────────────────────────────────────────────────────────────
    def load_theme(self):
        d = {}
        for k, v in DEFAULT_THEME.items():
            d[k] = self.settings.value(f"theme/{k}", v, type=type(v))
        return d

    def save_theme(self, d):
        for k, v in d.items():
            self.settings.setValue(f"theme/{k}", v)

    def _restyle_titlebars(self):
        if not IS_WIN:
            return
        for tw in QApplication.topLevelWidgets():
            if isinstance(tw, QDialog) and tw.isVisible():
                win_titlebar_color(tw)
        if not self.frameless:
            win_titlebar_color(self)

    def _set_styles(self):
        """App- und Fenster-Stylesheet setzen – nur wenn sie sich wirklich geändert haben (jedes Setzen gestaltet
        alle Widgets neu)."""
        app = QApplication.instance()
        a, m = app_style(), main_style()
        if a != getattr(self, "_qss_app", None):
            app.setStyleSheet(a); self._qss_app = a
        if m != getattr(self, "_qss_main", None):
            self.setStyleSheet(m); self._qss_main = m

    def apply_theme(self, d):
        # Nur die Befehlsleiste ein-/ausblenden? Dann nicht die ganze Darstellung neu aufbauen.
        cur = getattr(self, "theme_dict", None)
        if cur is not None and hasattr(self, "top_menu"):
            diff = {k for k in set(d) | set(cur) if d.get(k) != cur.get(k)}
            if diff and diff <= {"cmdbar", "opacity", "blur"}:
                # Deckkraft und Weichzeichner stecken nur im Fensterhintergrund (paintEvent) bzw. beim
                # Fenstermanager, nicht in den Stylesheets: neu zeichnen genügt, kein teurer Neuaufbau
                self.theme_dict = dict(d); T.update(d)
                if "cmdbar" in diff:
                    self._apply_cmdbar()
                if "blur" in diff:
                    self._apply_blur()
                    for w in QApplication.topLevelWidgets():
                        if w.isVisible() and w.property("nnGlass") is True:
                            self._glass.blur(w)
                for w in QApplication.topLevelWidgets():
                    if w.isVisible():
                        w.update()
                return
        old_cover = T.cover
        self.theme_dict = dict(d)
        T.update(d)
        app = QApplication.instance()
        # Beim Neuaufbau der Stile bekommt jedes Widget Ereignisse – die app-weiten Filter (in Python) solange
        # abhängen, das spart bei offenem Einstellungsfenster spürbar Zeit
        filters = [f for f in (getattr(self, "_glass", None), getattr(self, "_xbuttons", None),
                                 getattr(self, "_title_styler", None)) if f is not None]
        for f in filters:
            app.removeEventFilter(f)
        try:
            app.setPalette(build_palette())
            self._set_styles()
        finally:
            for f in filters:
                app.installEventFilter(f)
        for btn, name, size in self._icons:
            btn.setIcon(make_icon(name, size))
        self.btn_repeat.setIcon(make_icon("repeat1" if self.repeat == 2 else "repeat", 20))
        self.btn_mute.setIcon(make_icon(self._vol_icon(), 20))
        self.search_act.setIcon(make_icon("search", 16, T.dim))
        if hasattr(self, "video"):
            self.video.refresh_icons(); self.video.update()
        if getattr(self, "lyrics_panel", None):
            self.lyrics_panel.refresh_colors()
        if hasattr(self, "mini"):
            self.mini.refresh_style()
        if hasattr(self, "nav"):
            self.nav.itemDelegate()._icons.clear(); self.nav.viewport().update()
        self._update_corners()
        if hasattr(self, "top_menu"):
            self._apply_cmdbar()
        self._restyle_titlebars()
        if hasattr(self, "split"):
            for i in range(self.split.count()):
                self.split.handle(i).update()
        if d.get("accent") != (cur or {}).get("accent") or T.cover != old_cover:
            self.covers.clear_placeholders()         # echte Cover bleiben, nur die Neon-Platzhalter neu
        if self.cur:
            self.np_cover.setPixmap(self.covers.get(self.cur["t"]["cover"], 42))
        else:
            self.np_cover.setPixmap(CoverCache.placeholder(42))
        hh = self.tracks.header()
        if T.cover != old_cover:
            hh.resizeSection(0, max(hh.sectionSize(0), T.cover + 170) if T.cover > old_cover else T.cover + 170)
            if self.stack.currentWidget() is self.tracks:
                self.render()
        self._render_crumbs()
        if self.isVisible():
            self._apply_blur()
        for w in (self.grid, self.tracks, self.qlist):
            w.viewport().update()
        self.btn_play.update()

    # ── Video & Vollbild ──────────────────────────────────────────────────
    def _video_needed(self):
        """Ein Video läuft gleich über mpv: Videofläche zeigen, damit OpenGL startet und mpv zeichnen kann."""
        # Absturzschutz: bis das Video ein paar Sekunden läuft, steht hier, womit es versucht wurde
        self.settings.setValue("video/guard", "sw" if self.player.video_hwdec == "no" else "hw")
        self.settings.sync()
        self._guard_set = True
        crash_note(f"mpv-Video: hwdec={self.player.video_hwdec}")
        self.enter_np_mode()
        self.video.show_gl(True)
        self.apply_audio_settings()

    def _has_video_changed(self, v):
        self.video.set_has_video(v)
        self.btn_lyrics.setVisible(not v and self.feat("lyrics"))
        self.btn_info.setVisible(not v and self.feat("artistinfo"))
        self._update_np_vis()
        self._update_lyrics_panel()
        if v:
            self._sub_margin = None
            self._update_sub_margin(self.controls.isVisible())
        self._tracks_changed()
        if v:
            self._vaspect = "-1"
            self.player.set_video_aspect("-1")
            self.enter_np_mode()
            self._np_had_video = True
            self._auto_fit_soon()
        else:
            self._fitted_for = None
        self._sync_overlay()
        self._fs_activity()

    def enter_np_mode(self):
        """WMP12-„Wird gespielt“-Modus: Bibliothek ausblenden, nur Cover/Video und Steuerleiste."""
        if self.np_mode:
            return
        self.np_mode = True
        self._np_geometry(True)
        widgets = [self.cmdbar, self.nav, self.qpanel, self.update_bar]
        if not self.frameless:
            widgets.append(self.topbar)
        for w in widgets:
            w.hide()
        self.crumb.setText("")          # oben nur Zurück/Vor und die Fensterknöpfe
        self.stack.setCurrentWidget(self.video)
        self.video.set_np_mode(True)
        self._update_np_vis()
        self._update_mode_btn()
        self._sync_overlay()
        self._fs_timer.start()

    def exit_np_mode(self):
        if self._fs:
            self.toggle_fullscreen()
        if not self.np_mode:
            return
        self.np_mode = False
        self._fs_timer.stop()
        self._np_hide_timer.stop()
        self._sync_overlay()
        for w in (self.topbar, self.nav, self.controls):
            w.show()
        self.cmdbar.setVisible(bool(self.theme_dict.get("cmdbar", True)))
        self.qpanel.setVisible(self.queue_visible)
        self.update_bar.setVisible(self._update_bar_wanted())
        self.video.unsetCursor()
        self.video.set_np_mode(False)
        self._update_np_vis()
        self._update_mode_btn()
        self._np_geometry(False)
        self._layout_controls()
        self.render()

    LIB_MIN, NP_MIN = (720, 480), (320, 280)

    def _np_geometry(self, to_np):
        """Wie im WMP12: Bibliothek und „Wird gespielt“ haben jede ihre eigene Fenstergröße. Beim Umschalten
        die alte merken und die andere wiederherstellen; „Wird gespielt“ darf dabei viel kleiner werden."""
        st = self.settings
        if to_np:
            self.setMinimumSize(*self.NP_MIN)
        if self._fs or self.isMaximized() or self.isFullScreen() or not self.isVisible() \
                or not st.value("ui/np_own_size", True, type=bool):
            if not to_np:
                self.setMinimumSize(*self.LIB_MIN)
            return
        if to_np or not getattr(self, "_np_had_video", False):   # Videogröße nicht als Musikgröße merken
            st.setValue("window/geo_lib" if to_np else "window/geo_np", self.geometry())
        if to_np:
            self._np_had_video = False
        target = st.value("window/geo_np" if to_np else "window/geo_lib")
        if to_np and getattr(self, "video", None) is not None and self.video.has_video:
            self._np_had_video = True             # zurück zu einem laufenden Video: ans Video anpassen, nicht
            self._fitted_for = None               # die gemerkte Musik-Größe nehmen
            QTimer.singleShot(0, self._auto_fit_soon)
            return
        if not to_np:
            self.setMinimumSize(*self.LIB_MIN)
        if isinstance(target, QRect) and target.isValid():
            scr = QGuiApplication.screenAt(target.center()) or self.screen()
            if scr is not None and scr.availableGeometry().intersects(target):
                self.setGeometry(target)

    def _np_autohide(self):
        return self.settings.value("ui/np_autohide", True, type=bool)

    def enterEvent(self, e):
        super().enterEvent(e)
        if getattr(self, "np_mode", False):
            self._np_hide_timer.stop()
            if self._overlay and not self.video.has_video:
                self._fade_to(True)

    def leaveEvent(self, e):
        super().leaveEvent(e)
        if getattr(self, "np_mode", False) and self._overlay and not self.video.has_video:
            self._np_hide_timer.start()

    def _np_mouse_gone(self):
        """Musik in „Wird gespielt“: Maus hat das Fenster verlassen – Steuerung und Titelleiste ausblenden,
        wie im WMP12. Nicht, solange ein Menü offen ist oder die Maus doch wieder drin ist."""
        if not (self.np_mode and self._overlay) or self.video.has_video:
            return
        if QApplication.activePopupWidget() is not None or QApplication.activeModalWidget() is not None:
            self._np_hide_timer.start()
            return
        if self.frameGeometry().contains(QCursor.pos()):
            return
        self._fade_to(False)

    def toggle_np_mode(self):
        self.exit_np_mode() if self.np_mode else self.enter_np_mode()

    def _update_mode_btn(self):
        name = "library" if self.np_mode else "nowplaying"
        self.btn_mode.setIcon(make_icon(name, 18))
        self.btn_mode.setToolTip(tr_("Zur Bibliothek wechseln") if self.np_mode else tr_("Zu „Wird gespielt“ wechseln"))
        self._icons = [(b, n, sz) for b, n, sz in self._icons if b is not self.btn_mode] + [(self.btn_mode, name, 18)]

    # ── Videofenster: Seitenverhältnis und Größe ──────────────────────────
    VIDEO_ASPECTS = (("-1", None), ("16:9", 16 / 9), ("4:3", 4 / 3), ("2.39:1", 2.39), ("1:1", 1.0))

    def _video_dims(self):
        d = self.player.video_dims()
        if not d:
            return None
        r = dict(self.VIDEO_ASPECTS).get(getattr(self, "_vaspect", "-1"))
        return (int(d[1] * r), d[1]) if r else d

    def fit_window_to_video(self, scale=None):
        """Fenster so groß machen, dass das Video ohne schwarze Ränder hineinpasst. Ohne „scale“: Breite
        behalten, Höhe anpassen; mit „scale“ (0,5 / 1 / 2): das Video in dieser Größe."""
        if not (self.np_mode and self.video.has_video) or self._fs or self.isFullScreen():
            return False
        d = self._video_dims()
        if not d or d[0] <= 0 or d[1] <= 0:
            return False
        if self.isMaximized():
            if scale is None:
                return False
            self.showNormal()
        vw, vh = d
        view = self.video.size()
        extra_w, extra_h = self.width() - view.width(), self.height() - view.height()
        if scale is None:
            tw = float(view.width()); th = tw * vh / vw
        else:
            dpr = self.devicePixelRatioF() or 1.0
            tw, th = vw * scale / dpr, vh * scale / dpr
        scr = self.screen().availableGeometry() if self.screen() else QRect(0, 0, 1920, 1080)
        f = min(1.0, (scr.width() - extra_w - 16) / tw, (scr.height() - extra_h - 16) / th)
        tw, th = tw * f, th * f
        mw, mh = self.NP_MIN
        if tw + extra_w < mw:                    # sehr schmal (Hochkant): Mindestbreite, Höhe passend
            tw = mw - extra_w; th = tw * vh / vw
        W, H = int(round(tw + extra_w)), int(round(th + extra_h))
        g = self.geometry()
        x = min(max(scr.left(), g.center().x() - W // 2), scr.right() - W)
        y = min(max(scr.top(), g.top() if scale is None else g.center().y() - H // 2), scr.bottom() - H)
        self.setGeometry(x, y, W, H)
        self._np_had_video = True
        return True

    def _auto_fit_video(self):
        """Beim Öffnen eines Videos einmal anpassen – erneut nur, wenn ein anderes Video mit anderer Größe kommt."""
        if not self.settings.value("video/fit_window", True, type=bool) or not self.video.has_video:
            return
        src = (self.cur or {}).get("t", {}).get("path", "")
        key = (src, self._video_dims())
        if key[1] is None or getattr(self, "_fitted_for", None) == key:
            return
        if self.fit_window_to_video():
            self._fitted_for = key

    def _auto_fit_soon(self):
        for ms in (60, 400, 1200):                 # Größe kommt je nach Datei und Backend etwas später
            QTimer.singleShot(ms, self._auto_fit_video)

    def set_video_aspect(self, key):
        self._vaspect = key
        if not self.player.set_video_aspect(key):
            self.flash(tr_("Das Seitenverhältnis lässt sich nur mit mpv ändern (Einstellungen ▸ Video)."))
            self._vaspect = "-1"
            return
        if self.settings.value("video/fit_window", True, type=bool):
            QTimer.singleShot(80, self.fit_window_to_video)

    def video_menu(self, m):
        """Rechtsklick-Menü im Video: Seitenverhältnis, Größe, Vollbild."""
        am = m.addMenu(tr_("Seitenverhältnis"))
        g = QActionGroup(am)
        cur = getattr(self, "_vaspect", "-1")
        mpv = self.player.on_mpv_video()
        for key, _r in self.VIDEO_ASPECTS:
            a = am.addAction(tr_("Automatisch") if key == "-1" else key.replace("2.39:1", "21:9 (2,39:1)"))
            a.setCheckable(True); a.setChecked(cur == key); g.addAction(a)
            a.triggered.connect(lambda _=False, key=key: self.set_video_aspect(key))
        am.setEnabled(mpv)
        sm = m.addMenu(tr_("Größe"))
        for label, f in ((tr_("50 % (halbe Größe)"), 0.5), (tr_("100 % (Originalgröße)"), 1.0), (tr_("200 % (doppelte Größe)"), 2.0)):
            sm.addAction(label, lambda f=f: self.fit_window_to_video(f))
        sm.addSeparator()
        sm.addAction(tr_("Fenster ans Video anpassen"), lambda: self.fit_window_to_video())
        a = sm.addAction(tr_("Beim Öffnen automatisch anpassen")); a.setCheckable(True)
        a.setChecked(self.settings.value("video/fit_window", True, type=bool))
        a.toggled.connect(lambda v: self.settings.setValue("video/fit_window", v))
        m.addAction(tr_("Vollbild beenden") if self._fs else tr_("Vollbild"), self.toggle_fullscreen)

    def toggle_fullscreen(self):
        if not self._fs:
            self._fs = True
            self._fs_was_max = self.isMaximized()
            self.enter_np_mode()
            self.topbar.hide()
            self.central.layout().setContentsMargins(0, 0, 0, 0)
            self._update_corners()
            self.showFullScreen()
            QTimer.singleShot(0, self._sync_overlay)
            self._fs_timer.start()
        else:
            self._fs = False
            self.controls.show()
            self.video.unsetCursor()
            if self.frameless:
                self.topbar.show()
            self.showMaximized() if self._fs_was_max else self.showNormal()
            self._update_frame_margin()
            if IS_WIN:
                QTimer.singleShot(0, self._win_anim_style)
            QTimer.singleShot(0, self._sync_overlay)
            self._fs_timer.start()

    # ── Steuerleiste als Overlay über dem Video ───────────────────────────
    def _ovl_items(self):
        """Was über dem Video ein- und ausblendet. Bei Musik bleibt die schmale Leiste einfach stehen."""
        items = [self.controls]
        if self._winbox_on and self._ovl_video:
            items.append(self.winbox)
        return items

    def _sync_overlay(self):
        """Läuft ein Video im „Wird gespielt“-Modus, schwebt die Steuerleiste transparent über dem Bild;
        oben bleiben nur Minimieren/Maximieren/Schließen."""
        # Nur bei Videos: Steuerleiste und schmale Fensterleiste schweben über dem Bild und blenden aus.
        # Bei Musik bleibt es wie im WMP12: normale Titelleiste oben (ohne Suche), Steuerleiste unten.
        want = bool(self.np_mode and (self.video.has_video or self._np_autohide()))
        vid = want
        winbox = bool(want and self.frameless and not self._fs)
        self.search.setVisible(not self.np_mode)
        if self.np_mode and not want and self.frameless and not self._fs:
            self.topbar.show()
        if want == self._overlay and winbox == self._winbox_on and vid == self._ovl_video:
            self.video.lib_btn.hide()
            if want or winbox:
                self._place_overlay()
            return
        root = self.central.layout()
        c = self.controls
        for w in (self.controls, self.winbox):
            if self._fades.get(w):
                self._fades[w].stop()
            w.setGraphicsEffect(None)
        self._fades = {}
        self._ovl_video = vid
        if want != self._overlay:
            if want:
                root.removeWidget(c)
            else:
                root.addWidget(c)
            c.setProperty("overlay", want)
            c.style().unpolish(c); c.style().polish(c)
        self._overlay = want
        self._winbox_on = winbox
        self.video.update()
        self.winbox.setVisible(winbox)
        # schlanke Ansicht: Titelleiste weg, Bibliotheks-Knopf im Bild weg (gibt es unten in der Leiste)
        if want or winbox:
            self.topbar.hide()
        self.video.lib_btn.hide()
        if want:
            for w in (self._ovl_items() if vid else []):
                eff = QGraphicsOpacityEffect(w); eff.setOpacity(1.0); w.setGraphicsEffect(eff)
                a = QPropertyAnimation(eff, b"opacity", self); a.setDuration(260)
                a.finished.connect(lambda w=w: self._fade_done(w))
                self._fades[w] = a
                w.show()
            c.show()
            self._place_overlay()
        else:
            c.show()
            if winbox:
                self._place_overlay()

    def _place_overlay(self):
        if not (self._overlay or self._winbox_on):
            return
        m = self.central.layout().contentsMargins()
        if self._overlay:
            h = self.controls.height()
            self.controls.setGeometry(m.left(), self.central.height() - m.bottom() - h,
                                      self.central.width() - m.left() - m.right(), h)
            self.controls.raise_()
        if self._winbox_on:
            t = self.cur["t"]["title"] if self.cur else ""
            self.ovl_title.setText(disp(t))
            self.winbox.setGeometry(m.left(), m.top(), self.central.width() - m.left() - m.right(),
                                    self.winbox.sizeHint().height())
            self.winbox.raise_()

    def _update_sub_margin(self, controls_visible):
        """Bei Videos über mpv: Untertitel über die eingeblendete Steuerleiste heben, sonst liegen sie darunter."""
        if not getattr(self, "player", None) or not self.player.on_mpv_video():
            return
        margin = 22
        if controls_visible and self._overlay and self.video.height() > 0:
            # sub-margin-y rechnet in Pixeln eines 720 Zeilen hohen Bildes
            margin += int(self.controls.height() / self.video.height() * 720)
        if margin != getattr(self, "_sub_margin", None):
            self._sub_margin = margin
            try:
                self.player.mv.m["sub-margin-y"] = margin
            except Exception:
                pass

    def _fade_to(self, visible):
        self._update_sub_margin(visible)
        target = 1.0 if visible else 0.0
        for w in self._ovl_items():
            a = self._fades.get(w)
            if not a:
                w.setVisible(visible)
                continue
            eff = w.graphicsEffect()
            if visible and w.isHidden():
                eff.setOpacity(0.0)
                w.show(); w.raise_()
            if a.state() == QPropertyAnimation.Running and a.endValue() == target:
                continue
            if not visible and w.isHidden():
                continue
            a.stop(); a.setStartValue(eff.opacity()); a.setEndValue(target); a.start()

    def _fade_done(self, w):
        a = self._fades.get(w)
        if a and a.endValue() == 0.0:
            w.hide()

    def _fs_activity(self):
        if self._fs or self.np_mode:
            if self._overlay:
                self._fade_to(True)
            else:
                self.controls.show()
            self.video.unsetCursor()
            self._fs_timer.start()

    def _fs_hide_controls(self):
        if ((self._fs or self.np_mode) and self.video.has_video and not self.video.ended
                and self.player.playbackState() == QMediaPlayer.PlayingState
                and not any(w.underMouse() for w in self._ovl_items())):
            if self._overlay:
                self._fade_to(False)
            else:
                self.controls.hide()
            self.video.setCursor(Qt.BlankCursor)

    def replay(self):
        self.video.show_end(False)
        if self.queue:
            self.play_entry(self.queue[0])

    def _playback_finished(self):
        self.video.show_end(True)
        self._fs_activity()

    # ── Sortieren ─────────────────────────────────────────────────────────
    def sort_by(self, col):
        if col == 0 or COLUMNS[col][0] == "cover":
            self.sort_col = None
        elif col == self.sort_col:
            self.sort_desc = not self.sort_desc
        else:
            self.sort_col, self.sort_desc = col, False
        self.render()

    def _sort_key(self, key):
        num = {"track", "length", "size", "bitrate", "disc"}
        if key in num:
            return lambda t: (t.get(key) or 0)
        if key == "year":
            return lambda t: to_num(t.get("year")) or 0
        if key == "rating":
            return lambda t: self.stats.rating(t["path"])
        if key == "plays":
            return lambda t: self.stats.plays(t["path"])
        if key in ("artist", "albumartist"):
            return lambda t: sort_name(t.get(key, ""))
        return lambda t: str(t.get(key, "") or "").casefold()

    def _sorted(self, tracks):
        key = COLUMNS[self.sort_col][0]
        return sorted(tracks, key=self._sort_key(key), reverse=self.sort_desc)

    def _update_sort_indicator(self):
        hh = self.tracks.header()
        if self.sort_col is None:
            hh.setSortIndicatorShown(False)
        else:
            hh.setSortIndicatorShown(True)
            hh.setSortIndicator(self.sort_col, Qt.DescendingOrder if self.sort_desc else Qt.AscendingOrder)

    # ── Wiedergabelisten ──────────────────────────────────────────────────
    def auto_tracks(self, key):
        L, st = self.local_lib.tracks + self.jf_lib.tracks, self.stats
        if key == "recent":
            r = [t for t in L if st.last(t["path"])]
            r.sort(key=lambda t: -st.last(t["path"]))
            return r[:200]
        if key == "favs":
            r = [t for t in L if st.rating(t["path"]) >= 4]
            r.sort(key=lambda t: (-st.rating(t["path"]), sort_name(t["artist"]), t["album"].lower(), t.get("track", 0)))
            return r
        if key == "top":
            r = [t for t in L if st.plays(t["path"])]
            r.sort(key=lambda t: -st.plays(t["path"]))
            return r[:100]
        if key == "new":
            return sorted(L, key=lambda t: -(t.get("mtime") or 0))[:100]
        return []

    # ── intelligente Wiedergabelisten ──────────────────────────────────────
    def _smart(self, sid):
        return next((p for p in self.smart if p.get("id") == sid), None)

    def smart_list_tracks(self, sid):
        pl = self._smart(sid)
        return smart_tracks(pl, self.local_lib.tracks + self.jf_lib.tracks, self.stats) if pl else []

    def _save_smart(self):
        try:
            atomic_write_text(SMART_FILE, json.dumps(self.smart, ensure_ascii=False, indent=1))
        except OSError as e:
            self.flash(tr_("Konnte nicht speichern: {0}").format(e))

    def new_smart_playlist(self):
        d = SmartPlaylistDialog(self)
        if d.exec() == QDialog.Accepted:
            pl = d.data()
            self.smart.append(pl); self._save_smart()
            self.refresh_playlists_nav()
            self.navigate(f"smart:{pl['id']}")

    def edit_smart_playlist(self, sid):
        old = self._smart(sid)
        if old is None:
            return
        d = SmartPlaylistDialog(self, old)
        if d.exec() == QDialog.Accepted:
            self.smart[self.smart.index(old)] = d.data(); self._save_smart()
            self.refresh_playlists_nav()
            if self.state == f"smart:{sid}":
                self.render()

    def delete_smart_playlist(self, sid):
        pl = self._smart(sid)
        if pl is None:
            return
        if QMessageBox.question(self, tr_("Löschen"),
                                tr_("Intelligente Wiedergabeliste „{0}“ löschen? Die Titel selbst bleiben erhalten.")
                                .format(pl.get("name", ""))) != QMessageBox.Yes:
            return
        self.smart.remove(pl); self._save_smart()
        if self.state == f"smart:{sid}":
            self.navigate("artists")
        self.refresh_playlists_nav()

    def playlist_names(self):
        try:
            return sorted((p.stem for p in PLAYLIST_DIR.glob("*.m3u8")), key=str.casefold)
        except OSError:
            return []

    def _pl_path(self, name):
        return PLAYLIST_DIR / f"{name}.m3u8"

    # ── Jellyfin ──────────────────────────────────────────────────────────
    def _jf_setup(self):
        """Client aus den Einstellungen bauen (falls verbunden)."""
        global JF_FETCHER
        st = self.settings
        dev = st.value("jf/device_id", "")
        if not dev:
            import uuid
            dev = uuid.uuid4().hex; st.setValue("jf/device_id", dev)
        url, uid = st.value("jf/url", ""), st.value("jf/user_id", "")
        tok = getattr(self, "_jf_token", None) or st.value("jf/token", "")     # Passwortspeicher, sonst (alt) Einstellungen
        on = self.feat("jellyfin")
        self.jf = Jellyfin(url, tok, uid, dev, st.value("jf/quality", "orig")) if on and url and tok and uid else None
        if not hasattr(self, "_jf_fetcher"):
            self._jf_fetcher = JfCoverFetcher(self)
            self._jf_fetcher.loaded.connect(self._jf_cover_loaded)
        self._jf_fetcher.client = self.jf
        JF_FETCHER = self._jf_fetcher if self.jf else None
        if hasattr(self, "nav"):
            self.refresh_jellyfin_nav()

    JF_SECRET = "jellyfin-token"

    def _jf_load_token(self):
        """Anmeldezeichen aus dem Passwortspeicher holen – bzw. ein altes aus den Einstellungen dorthin umziehen."""
        st = self.settings
        if not self.feat("jellyfin") or not st.value("jf/url", "") or not st.value("jf/user_id", ""):
            self._jf_pending = False
            return
        legacy = st.value("jf/token", "")
        if not legacy and st.value("jf/token_store", "") != "system":
            self._jf_pending = False
            return

        def work():
            if legacy:
                SecretStore.set(self.JF_SECRET, legacy, f"{APP_NAME} – Jellyfin")
                return "moved", legacy
            return "read", SecretStore.get(self.JF_SECRET)

        def ok(res):
            kind, tok = res
            self._jf_pending = False
            if kind == "moved":
                if st.value("jf/token", "") == legacy:            # nicht inzwischen neu verbunden
                    st.setValue("jf/token_store", "system"); st.remove("jf/token")
                    self._jf_token = legacy
                    crash_note("Jellyfin: Anmeldezeichen in den Passwortspeicher des Systems verschoben")
            elif tok:
                self._jf_token = tok
                self._jf_setup()
                self.jf_refresh()
            else:
                self._jf_token_err = tr_("Das Anmeldezeichen ist nicht mehr im Passwortspeicher – bitte neu verbinden.")
                crash_note("Jellyfin: Anmeldezeichen im Passwortspeicher nicht gefunden")
                self.refresh_jellyfin_nav()

        def fail(msg):
            self._jf_pending = False
            crash_note(f"Jellyfin: Passwortspeicher: {msg}")
            if not legacy:                                         # sonst bleibt es einfach in den Einstellungen
                self._jf_token_err = tr_("Der Passwortspeicher des Systems ist nicht erreichbar – Jellyfin bleibt "
                                         "getrennt, bis er wieder bereit ist (nächster Start oder neu verbinden).")
                self.refresh_jellyfin_nav()
        self.run_job(work, ok, fail)

    def _jf_store_token(self, tok, after=None):
        """Nach dem Verbinden: Anmeldezeichen in den Passwortspeicher – geht das nicht, in die Einstellungen."""
        st = self.settings
        self._jf_token, self._jf_token_err = tok, ""
        st.remove("jf/token"); st.remove("jf/token_store")

        def ok(_r):
            if self._jf_token == tok:
                st.setValue("jf/token_store", "system")
            after and after()

        def fail(msg):
            crash_note(f"Jellyfin: Passwortspeicher: {msg} – Anmeldezeichen bleibt in den Einstellungen")
            if self._jf_token == tok:
                st.setValue("jf/token", tok); st.setValue("jf/token_store", "settings")
            after and after()
        self.run_job(lambda: SecretStore.set(self.JF_SECRET, tok, f"{APP_NAME} – Jellyfin"), ok, fail)

    def _jf_forget_token(self):
        st = self.settings
        was = st.value("jf/token_store", "") == "system"
        self._jf_token, self._jf_token_err = None, ""
        st.remove("jf/token"); st.remove("jf/token_store")
        if was:
            self.run_job(lambda: SecretStore.delete(self.JF_SECRET), lambda _r: None, lambda _m: None)

    def _jf_cover_loaded(self, key):
        self.covers.forget(key)
        self.grid.viewport().update(); self.tracks.viewport().update()
        if self.cur and self.cur["t"].get("cover") == key:
            self.np_cover.setPixmap(self.covers.get(key, 42))

    def jf_refresh(self, quiet=True):
        """Bibliothek vom Server holen (im Hintergrund)."""
        if not self.jf or getattr(self, "_jf_loading", False):
            return
        self._jf_loading = True
        cli = self.jf
        if not quiet:
            self.flash(tr_("Lade die Jellyfin-Bibliothek …"), 60000)

        def work():
            return cli.fetch_tracks(), cli.fetch_playlists()

        def ok(res):
            self._jf_loading = False
            tracks, pls = res
            # Favoriten vom Server als 5 Sterne übernehmen, wo NeoNote noch keine Bewertung hat
            for t in tracks:
                if t.get("jf_fav") and not self.stats.rating(t["path"]):
                    self.stats.set_rating(t["path"], 5)
            self.jf_lib.playlists = pls
            self.jf_lib.set_tracks(tracks); self.jf_lib.save()
            self.refresh_jellyfin_nav()
            if self.state.startswith("jf:") and not self.np_mode:
                self.render()
            if not quiet:
                self.flash(tr_("Jellyfin: {0} Titel geladen").format(fmt_int(len(tracks))))

        def fail(msg):
            self._jf_loading = False
            if not quiet:
                self.flash(tr_("Jellyfin: {0}").format(msg))
        self.run_job(work, ok, fail)

    def media_src(self, t):
        """Was der Player abspielen soll: Datei, Offline-Kopie oder Stream vom Jellyfin-Server."""
        if t.get("remote"):
            off = self.jf_lib.offline_path(t)
            if off:
                return off
            return self.jf.stream_url(t["jf_id"]) if self.jf else None
        return t["path"]

    def jf_report_play(self, t):
        if self.jf and t.get("remote"):
            cli, iid = self.jf, t["jf_id"]
            self.run_job(lambda: cli.mark_played(iid), lambda _r: None, lambda _m: None)

    def jf_set_favorite(self, tracks, on):
        if not self.jf:
            return
        cli, ids = self.jf, [t["jf_id"] for t in tracks if t.get("remote")]
        if ids:
            self.run_job(lambda: [cli.set_favorite(i, on) for i in ids], lambda _r: None, lambda _m: None)

    def jf_make_offline(self, tracks):
        if not self.jf:
            return
        todo = [t for t in tracks if t.get("remote") and not self.jf_lib.offline_path(t)]
        if not todo:
            self.flash(tr_("Schon offline gespeichert."))
            return
        cli = self.jf
        JF_OFFLINE_DIR.mkdir(parents=True, exist_ok=True)

        def work():
            done = {}
            for t in todo:
                ext = (t.get("container") or "mp3").lower()
                dest = JF_OFFLINE_DIR / f"{t['jf_id']}.{ext}"
                cli.download(t["jf_id"], dest)
                done[t["jf_id"]] = str(dest)
            return done

        def ok(done):
            self.jf_lib.offline.update(done); self.jf_lib.save()
            self.flash(tr_("{0} Titel offline gespeichert").format(len(done)))
            self.grid.viewport().update(); self.tracks.viewport().update()
        self.flash(tr_("Speichere {0} Titel offline …").format(len(todo)), 120000)
        self.run_job(work, ok)

    def jf_drop_offline(self, tracks):
        n = 0
        for t in tracks:
            p = self.jf_lib.offline.pop(t.get("jf_id", ""), None)
            if p:
                try:
                    os.remove(p); n += 1
                except OSError:
                    pass
        self.jf_lib.save()
        self.flash(tr_("{0} Offline-Kopien gelöscht").format(n))

    def reveal_track(self, t):
        """Titel in der Titelliste auswählen und hinscrollen."""
        m = self.track_model
        for r, row in enumerate(m.rows):
            if row[2] is t:
                idx = m.index(r, 1)
                self.tracks.setCurrentIndex(idx)
                self.tracks.scrollTo(idx, QAbstractItemView.PositionAtCenter)
                break

    def tracks_from_paths(self, items):
        """[(pfad, titel)] -> Track-Dicts (aus der Bibliothek, sonst aus der Datei)."""
        bypath = {t["path"]: t for t in self.local_lib.tracks}
        bypath.update({t["path"]: t for t in self.jf_lib.tracks})
        out = []
        for path, title in items:
            if path.startswith(("http://", "https://")):
                out.append(stream_track(path, title))
                continue
            t = bypath.get(path)
            if t is None and os.path.exists(path):
                t = read_track(path) or basic_track(path)
            if t is None:
                t = basic_track(path) or {**stream_track(path, title or Path(path).stem), "stream": False,
                                          "artist": tr_("Datei fehlt")}
                t["missing"] = True
            out.append(t)
        return out

    def playlist_tracks(self, name):
        try:
            return self.tracks_from_paths(read_playlist_file(self._pl_path(name)))
        except OSError:
            return []

    def save_playlist(self, name, tracks):
        PLAYLIST_DIR.mkdir(parents=True, exist_ok=True)
        write_m3u(self._pl_path(name), tracks)
        self.refresh_playlists_nav()

    def _ask_name(self, title, default=""):
        name, ok = QInputDialog.getText(self, title, tr_("Name der Wiedergabeliste:"), text=default)
        name = name.strip().replace("/", "-")
        if not ok or not name:
            return None
        return name

    def new_playlist(self, tracks=None):
        name = self._ask_name(tr_("Neue Wiedergabeliste"))
        if not name:
            return None
        if self._pl_path(name).exists():
            if QMessageBox.question(self, APP_NAME, tr_("Die Wiedergabeliste „{0}“ gibt es schon. Ersetzen?").format(name)) != QMessageBox.Yes:
                return None
        self.save_playlist(name, tracks or [])
        self.flash(tr_("Wiedergabeliste „{0}“ gespeichert.").format(name))
        return name

    def _nav_drop_target(self, it):
        """Wohin dürfen gezogene Titel? Eigene Wiedergabelisten, „Wiedergabelisten“ (= neue Liste) und die
        Warteschlange („Wiedergabeliste“)."""
        st = it.data(0, Qt.UserRole) if it is not None else None
        return st if st and (st.startswith("playlist:") or st in ("queue", "playlists")) else None

    def _nav_drag_event(self, ev):
        def mark(it):
            if it is not self._nav_drop:
                self._nav_drop = it
                self.nav.viewport().update()
        if ev.type() == QEvent.DragLeave:
            mark(None)
            return False                               # die Navigation selbst soll es auch erfahren
        if not ev.mimeData().hasFormat(TRACKS_MIME):
            return False
        if ev.type() == QEvent.DragEnter:
            ev.acceptProposedAction()
            return True
        it = self.nav.itemAt(ev.position().toPoint())
        target = self._nav_drop_target(it)
        if not target or not _DRAG_TRACKS:
            mark(None); ev.ignore()
            return True
        ev.setDropAction(Qt.CopyAction); ev.accept()
        if ev.type() == QEvent.DragMove:
            mark(it)
            return True
        mark(None)
        tracks = list(_DRAG_TRACKS)
        if target == "playlists":
            QTimer.singleShot(0, lambda: self.new_playlist(tracks) and self.refresh_playlists_nav())
        elif target == "queue":
            QTimer.singleShot(0, lambda: (self.add_tracks(tracks),
                                          self.flash(tr_("{0} Titel zur Wiedergabeliste hinzugefügt.").format(len(tracks)))))
        else:
            QTimer.singleShot(0, lambda n=target[9:]: self.add_to_playlist(n, tracks))
        return True

    def add_to_playlist(self, name, tracks):
        cur = self.playlist_tracks(name)
        self.save_playlist(name, cur + list(tracks))
        self.flash(tr_("{0} Titel zu „{1}“ hinzugefügt.").format(len(tracks), name))
        if self.state == f"playlist:{name}":
            self.render()

    def remove_from_playlist(self, name, orig_indices):
        cur = self.playlist_tracks(name)
        rm = set(orig_indices)
        self.save_playlist(name, [t for i, t in enumerate(cur) if i not in rm])
        self.render()

    def rename_playlist(self, name):
        new = self._ask_name(tr_("Wiedergabeliste umbenennen"), name)
        if new and new != name:
            if self._pl_path(new).exists():
                QMessageBox.warning(self, APP_NAME, tr_("Es gibt schon eine Wiedergabeliste „{0}“.").format(new))
                return
            self._pl_path(name).rename(self._pl_path(new))
            self.refresh_playlists_nav()
            if self.state == f"playlist:{name}":
                self.navigate(f"playlist:{new}")

    def delete_playlist(self, name):
        if QMessageBox.question(self, APP_NAME, tr_("Wiedergabeliste „{0}“ löschen?\n(Die Musikdateien bleiben erhalten.)").format(name)) == QMessageBox.Yes:
            self._pl_path(name).unlink(missing_ok=True)
            self.refresh_playlists_nav()
            if self.state == f"playlist:{name}":
                self.navigate("artists")

    def export_playlist(self, name=None):
        tracks = self.playlist_tracks(name) if name else [e["t"] for e in self.queue]
        fn, _ = QFileDialog.getSaveFileName(self, tr_("Wiedergabeliste exportieren"),
                                            str(Path.home() / f"{name or tr_('Wiedergabeliste')}.m3u8"),
                                            tr_("Wiedergabeliste (*.m3u8 *.m3u)"))
        if fn:
            write_m3u(fn, tracks)
            self.flash(tr_("Exportiert: {0}").format(fn))

    def import_playlist(self):
        fn, _ = QFileDialog.getOpenFileName(self, tr_("Wiedergabeliste importieren"), str(Path.home()),
                                            tr_("Wiedergabelisten (*.m3u *.m3u8 *.pls *.wpl *.zpl)"))
        if not fn:
            return
        items = read_playlist_file(fn)
        tracks = self.tracks_from_paths(items)
        missing = sum(1 for t in tracks if t.get("missing"))
        name = Path(fn).stem
        while self._pl_path(name).exists():
            name += " (2)"
        self.save_playlist(name, tracks)
        self.navigate(f"playlist:{name}")
        self.flash(tr_("„{0}“ importiert: {1} Titel").format(name, len(tracks)) + (tr_(", {0} Dateien nicht gefunden.").format(missing) if missing else "."), 10000)

    def save_queue_as_playlist(self):
        if not self.queue:
            self.flash(tr_("Die Wiedergabeliste ist leer."))
            return
        self.new_playlist([e["t"] for e in self.queue])

    # ── Navigationsleiste aus der Konfiguration aufbauen ───────────────────
    def feat(self, key):
        """Ist die Funktion eingeschaltet (Einstellungen ▸ Funktionen)? Unbekannte/leere Schlüssel: immer an."""
        return not key or self.settings.value(f"features/{key}", True, type=bool)

    def apply_features(self):
        """Nach Änderungen unter Einstellungen ▸ Funktionen: Knöpfe, Navigation und Jellyfin anpassen."""
        if not self.feat("cast") and getattr(self, "_cast_dev", None) is not None:
            self._stop_cast()
        self.btn_cast.setVisible(self.feat("cast"))
        if not self.feat("lyrics") and self.lyrics_on:
            self.lyrics_on = False; self.btn_lyrics.setChecked(False)
        if not self.feat("artistinfo") and self.info_on:
            self.info_on = False; self.btn_info.setChecked(False)
        vid = self.video.has_video
        self.btn_lyrics.setVisible(self.feat("lyrics") and not vid)
        self.btn_info.setVisible(self.feat("artistinfo") and not vid)
        self._update_lyrics_panel()
        had = self.jf is not None
        self._jf_setup()
        if self.jf is None and self.feat("jellyfin") and self.settings.value("jf/token_store", "") == "system":
            self._jf_pending = True
            self._jf_load_token()
        elif self.jf is not None and not had:
            self.jf_refresh()
        st = self.state
        if (st.startswith("jf:") and not self.feat("jellyfin")) or (st == "radio" and not self.feat("radio")):
            self.navigate("artists")
        self.build_nav()

    def nav_layout(self):
        try:
            lay = json.loads(self.settings.value("nav/layout", "") or "null")
        except ValueError:
            lay = None
        if not isinstance(lay, list):
            return default_nav_layout()
        lay = [e for e in lay if isinstance(e, dict) and (e.get("id") == "sep" or e.get("id") in NAV_DEF)]
        known = {e["id"] for e in lay}
        for i in NAV_DEF:                      # neue Einträge späterer Versionen ergänzen – an der Standardstelle
            if i not in known:
                pos = len(lay)
                if i in DEFAULT_NAV:
                    for prev in reversed(DEFAULT_NAV[:DEFAULT_NAV.index(i)]):
                        j = next((k for k, e in enumerate(lay) if e["id"] == prev and prev != "sep"), None)
                        if j is not None:
                            pos = j + 1
                            break
                lay.insert(pos, {"id": i, "show": True})
                known.add(i)
        return lay

    def build_nav(self, layout=None):
        layout = layout if layout is not None else self.nav_layout()
        self.nav.clear()
        self.nav_items = {}
        # nur sichtbare Einträge, ohne doppelte/randständige Trennlinien
        vis = [e for e in layout if e["id"] == "sep" or (e.get("show", True) and self.feat(NAV_FEATURE.get(e["id"], "")))]
        clean = []
        for e in vis:
            if e["id"] == "sep" and (not clean or clean[-1]["id"] == "sep"):
                continue
            clean.append(e)
        while clean and clean[-1]["id"] == "sep":
            clean.pop()

        def add(kind, text, state, icon=None, parent=None):
            it = QTreeWidgetItem([text])
            it.setData(0, Qt.UserRole, state); it.setData(0, NAV_KIND, kind); it.setData(0, NAV_ICON, icon)
            if kind == "sep":
                it.setFlags(Qt.NoItemFlags)
            elif kind == "header":
                it.setFlags(Qt.ItemIsEnabled)
            (parent.addChild if parent else self.nav.addTopLevelItem)(it)
            if state:
                self.nav_items[state] = it
            return it

        auto_head = None
        for e in clean:
            i = e["id"]
            if i == "sep":
                add("sep", "", None); auto_head = None
                continue
            name, icon, kind = NAV_DEF[i]
            label = e.get("label") or name
            if i == "autohead":
                auto_head = add("header", label, i, icon)
            elif i.startswith("auto:") and i != "auto:recent" and auto_head is not None:
                add("child", label, i, None, auto_head)        # Unterpunkt direkt unter „Automatische Listen“
            else:
                add(kind, label, i, icon)
                auto_head = None
        self.nav.expandAll()
        if "playlists" in self.nav_items:
            self.refresh_playlists_nav()
        if "jellyfin" in self.nav_items:
            self.refresh_jellyfin_nav()
        if "queue" in self.nav_items:
            self.nav_items["queue"].setData(0, NAV_COUNT, str(len(self.queue)) if getattr(self, "queue", None) else "")
        st = getattr(self, "state", "")
        nk = st if st.startswith(("playlist:", "auto:", "smart:")) else \
            {"artist": "artists", "genre": "genres", "album": "albums"}.get(st.split(":")[0], st.split(":")[0])
        if nk in self.nav_items:
            self.nav.setCurrentItem(self.nav_items[nk])

    def apply_nav_layout(self, layout, save=True):
        if save:
            self.settings.setValue("nav/layout", json.dumps(layout))
        self.build_nav(layout)

    def refresh_jellyfin_nav(self):
        if "jellyfin" not in self.nav_items:
            return
        root = self.nav_items["jellyfin"]
        for k in [k for k in self.nav_items if k.startswith("jf:")]:
            del self.nav_items[k]
        root.takeChildren()

        def child(text, state):
            it = QTreeWidgetItem([text]); it.setData(0, Qt.UserRole, state); it.setData(0, NAV_KIND, "child")
            root.addChild(it); self.nav_items[state] = it

        if not self.jf and not getattr(self, "_jf_pending", False):
            child(tr_("Server verbinden …"), "jf:connect")
        else:
            for st, label in (("jf:artists", tr_("Interpreten")), ("jf:albums", tr_("Alben")), ("jf:genres", tr_("Genres")),
                              ("jf:songs", tr_("Titel@nav"))):
                child(label, st)
            for p in self.jf_lib.playlists:
                child(p["name"], f"jf:playlist:{p['id']}")
        root.setExpanded(True)
        if self.state in self.nav_items:
            self.nav.setCurrentItem(self.nav_items[self.state])

    def refresh_playlists_nav(self):
        if "playlists" not in self.nav_items:
            return
        root = self.nav_items["playlists"]
        cur = self.state
        root.takeChildren()
        for k in [k for k in self.nav_items if k.startswith("smart:")]:
            del self.nav_items[k]
        for pl in sorted(self.smart, key=lambda p: str(p.get("name", "")).casefold()):
            st = f"smart:{pl['id']}"
            it = QTreeWidgetItem([pl.get("name", "?")]); it.setData(0, Qt.UserRole, st)
            it.setData(0, NAV_KIND, "child"); it.setData(0, NAV_ICON, "smart")
            root.addChild(it)
            self.nav_items[st] = it
        for name in self.playlist_names():
            it = QTreeWidgetItem([name]); it.setData(0, Qt.UserRole, f"playlist:{name}")
            it.setData(0, NAV_KIND, "child")
            root.addChild(it)
            self.nav_items[f"playlist:{name}"] = it
        root.setExpanded(True)
        if cur.startswith(("playlist:", "smart:")) and cur in self.nav_items:
            self.nav.setCurrentItem(self.nav_items[cur])

    def _nav_menu(self, pos):
        it = self.nav.itemAt(pos)
        if not it or not (it.data(0, Qt.UserRole) or "").startswith(("playlist", "auto:", "radio", "smart:")):
            m = QMenu(self)
            m.addAction(tr_("Leiste anpassen…"), lambda: self.open_settings(SettingsDialog.TAB_NAV))
            m.exec(self.nav.viewport().mapToGlobal(pos))
            return
        st = it.data(0, Qt.UserRole) or ""
        m = QMenu(self)
        if st == "playlists":
            m.addAction(tr_("Neue Wiedergabeliste…"), self.new_playlist)
            m.addAction(make_icon("smart", 14), tr_("Neue intelligente Wiedergabeliste…"), self.new_smart_playlist)
            m.addAction(tr_("Wiedergabeliste importieren…"), self.import_playlist)
        elif st.startswith("smart:"):
            sid = st[6:]
            m.addAction(make_icon("play", 14), tr_("Wiedergeben"), lambda: self.play_tracks(self.smart_list_tracks(sid), 0))
            m.addAction(tr_("Zur aktuellen Wiedergabeliste hinzufügen"), lambda: self.add_tracks(self.smart_list_tracks(sid)))
            m.addSeparator()
            m.addAction(tr_("Regeln bearbeiten…"), lambda: self.edit_smart_playlist(sid))
            m.addAction(tr_("Als normale Wiedergabeliste speichern…"), lambda: self.new_playlist(self.smart_list_tracks(sid)))
            m.addAction(tr_("Löschen"), lambda: self.delete_smart_playlist(sid))
        elif st.startswith("playlist:"):
            name = st[9:]
            m.addAction(make_icon("play", 14), tr_("Wiedergeben"), lambda: self.play_tracks(self.playlist_tracks(name), 0))
            m.addAction(tr_("Zur aktuellen Wiedergabeliste hinzufügen"), lambda: self.add_tracks(self.playlist_tracks(name)))
            m.addSeparator()
            m.addAction(tr_("Umbenennen…"), lambda: self.rename_playlist(name))
            m.addAction(tr_("Exportieren…"), lambda: self.export_playlist(name))
            m.addAction(tr_("Löschen"), lambda: self.delete_playlist(name))
        elif st.startswith("auto:"):
            key = st[5:]
            m.addAction(make_icon("play", 14), tr_("Wiedergeben"), lambda: self.play_tracks(self.auto_tracks(key), 0))
            m.addAction(tr_("Zur aktuellen Wiedergabeliste hinzufügen"), lambda: self.add_tracks(self.auto_tracks(key)))
            m.addAction(tr_("Als Wiedergabeliste speichern…"), lambda: self.new_playlist(self.auto_tracks(key)))
        elif st == "radio":
            m.addAction(tr_("Sender hinzufügen…"), self.radio.add_station)
        m.addSeparator()
        m.addAction(tr_("Leiste anpassen…"), lambda: self.open_settings(SettingsDialog.TAB_NAV))
        m.exec(self.nav.viewport().mapToGlobal(pos))

    def _playlist_menu_into(self, m, tracks):
        sub = m.addMenu(tr_("Hinzufügen zu"))
        sub.addAction(tr_("Aktuelle Wiedergabeliste"), lambda: self.add_tracks(tracks))
        sub.addSeparator()
        for name in self.playlist_names():
            sub.addAction(name, lambda n=name: self.add_to_playlist(n, tracks))
        if self.playlist_names():
            sub.addSeparator()
        sub.addAction(tr_("Neue Wiedergabeliste…"), lambda: self.new_playlist(tracks))

    # ── Sitzung speichern / wiederherstellen ──────────────────────────────
    def save_session(self):
        self._save_resume()
        self._clear_video_guard()
        st = self.settings
        st.setValue("session/queue", json.dumps([[e["t"]["path"], e["t"]["title"]] for e in self.queue]))
        st.setValue("session/index", self._cur_index())
        st.setValue("session/position", int(self.player.position()) if self.cur else 0)

    def restore_session(self):
        try:
            items = json.loads(self.settings.value("session/queue", "[]") or "[]")
        except ValueError:
            return
        if not items:
            return
        tracks = [t for t in self.tracks_from_paths([tuple(x) for x in items]) if not t.get("missing")]
        if not tracks:
            return
        self._emap = {}
        self.queue = [self._new_entry(t) for t in tracks]
        idx = self.settings.value("session/index", 0, type=int)
        idx = max(0, min(idx, len(self.queue) - 1))
        self.cur = self.queue[idx]
        self._rebuild_queue_view()
        t = self.cur["t"]
        is_video = Path(t["path"]).suffix.lower() in VIDEO_EXT
        # Ein Video beim Start nur dann gleich wieder öffnen (Standbild an der letzten Stelle), wenn gewünscht.
        # Sonst steht es nur in der Warteschlange; „Abspielen“ setzt dank Weiterschauen trotzdem dort fort.
        if not t.get("stream") and (not is_video or self.settings.value("video/restore_on_start", False, type=bool)):
            self._pending_pos = self.settings.value("session/position", 0, type=int)
            self.player.setSource(QUrl.fromLocalFile(t["path"]))
            self._resume_ready = True
        self._show_now_playing(t)
        self._mark_current()

    def open_dialog(self):
        pats = " ".join("*" + e for e in sorted(MEDIA_EXT))
        files, _ = QFileDialog.getOpenFileNames(self, tr_("Dateien öffnen"), str(Path.home()),
                                                tr_("Medien ({0});;Alle Dateien (*)").format(pats))
        if files:
            self.open_files(files)

    def extra_files(self):
        v = self.settings.value("library/extra_files", [])
        return [v] if isinstance(v, str) else list(v or [])

    def open_files(self, paths):
        """Von außen geöffnete Dateien (Dolphin, Kommandozeile, Drag & Drop) abspielen."""
        files = []
        for p in paths:
            if os.path.isdir(p):
                for root, _d, names in os.walk(p):
                    files += sorted(os.path.join(root, n) for n in names if Path(n).suffix.lower() in MEDIA_EXT)
            elif os.path.isfile(p) and Path(p).suffix.lower() in MEDIA_EXT:
                files.append(p)
        if not files:
            self.flash(tr_("Keine abspielbaren Dateien gefunden."))
            return
        bypath = {t["path"]: t for t in self.local_lib.tracks}
        tracks, new = [], []
        for f in files:
            t = bypath.get(f)
            if t is None:
                t = read_track(f) or basic_track(f)
                if t is None:
                    continue
                if not (cover_path(t['cover'])).exists():
                    try:
                        save_cover(f, t["cover"])
                    except Exception:
                        pass
                if Path(f).suffix.lower() in AUDIO_EXT - {".mp4"}:     # nur Musik, keine Videos
                    new.append(t)
            tracks.append(t)
        if self.settings.value("library/add_opened", False, type=bool) and new:
            self._add_to_library(new)
        self.play_tracks(tracks, 0)

    def _add_to_library(self, tracks):
        folders = [os.path.join(os.path.abspath(f), "") for f in self.folders()]
        extra = self.extra_files()
        for t in tracks:
            if not any(t["path"].startswith(f) for f in folders) and t["path"] not in extra:
                extra.append(t["path"])
        self.settings.setValue("library/extra_files", extra)
        self.local_lib.set_tracks(self.local_lib.tracks + tracks)
        self.local_lib.save()
        if self.state != "playing":
            self.render()
        self.flash(tr_("{0} Titel zur Bibliothek hinzugefügt.").format(len(tracks)))

    def receive_message(self, conn):
        conn.waitForReadyRead(1500)
        data = bytes(conn.readAll())
        while conn.bytesAvailable() or conn.waitForReadyRead(100):
            data += bytes(conn.readAll())
        conn.disconnectFromServer()
        try:
            files = json.loads(data[:1_000_000].decode("utf-8") or "[]")
        except (ValueError, UnicodeDecodeError):
            files = []
        if isinstance(files, dict) and files.get("cmd") == "quit":
            # Der Installer ersetzt gleich die Programmdateien: sauber beenden (Sitzung und Verlauf speichern),
            # aber kein bereits geladenes Update starten – das läuft ja gerade.
            self._update_file = None
            QTimer.singleShot(0, lambda: self.quit_app("Installer bzw. „NeoNote --quit“"))
            return
        if not isinstance(files, list):
            files = []
        files = [f for f in files if isinstance(f, str)][:5000]
        self.show_window()        # auch aus Systemleiste oder Mini-Player zurückholen
        if files:
            self.open_files(files)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.open_files(paths)

    # ── Immer im Vordergrund ──────────────────────────────────────────────
    on_top = False

    def suspend_on_top(self):
        """Kurz nicht mehr ganz oben liegen (z. B. für die Windows-Einstellungen) – bis NeoNote wieder aktiv wird."""
        if not self.on_top or not IS_WIN:
            return
        self._ontop_suspended = True
        for w in QApplication.topLevelWidgets():
            if w.isVisible() and w.isWindow():
                win_topmost(w, False)

    def _resume_on_top(self, state=None):
        """NeoNote ist wieder aktiv: Hauptfenster und offene Dialoge wieder ganz nach oben (Dialoge darüber)."""
        if state is not None and state != Qt.ApplicationActive:
            return
        if getattr(self, "_ontop_suspended", False):
            self._ontop_suspended = False
            if self.on_top:
                win_topmost(self, True)
                for w in QApplication.topLevelWidgets():
                    if w is not self and w.isVisible() and w.windowType() in (Qt.Dialog, Qt.Window, Qt.Sheet):
                        win_topmost(w, True)

    def set_on_top(self, on, initial=False, notify=False):
        on = bool(on)
        if notify or (not initial and on != self.on_top):   # nie unbemerkt umschalten
            self.flash(tr_("Immer im Vordergrund: an") if on else tr_("Immer im Vordergrund: aus"))
        self.settings.setValue("ui/on_top", on)
        self.btn_pin.setChecked(on)
        self._icons = [(b, ("pinned" if on else "pin") if b is self.btn_pin else n, sz) for b, n, sz in self._icons]
        self.btn_pin.setIcon(make_icon("pinned" if on else "pin", 16))
        if hasattr(self, "act_ontop"):
            self.act_ontop.setChecked(on)
        if on == self.on_top and not initial:
            return
        self.on_top = on
        if IS_WIN and self.isVisible():
            try:                                          # ohne Neuanlegen des Fensters (kein Flackern)
                import ctypes.wintypes as wt
                swp = ctypes.windll.user32.SetWindowPos
                swp.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
                swp.restype = wt.BOOL
                # HWND_TOPMOST = -1, HWND_NOTOPMOST = -2 – als 64-Bit-Zeiger, sonst kommt nur 0xFFFFFFFF an
                after = ctypes.c_void_p(-1 if on else -2)
                if swp(wt.HWND(int(self.winId())), after, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010):   # NOSIZE|NOMOVE|NOACTIVATE
                    return
                crash_note(f"Immer im Vordergrund: SetWindowPos fehlgeschlagen ({ctypes.GetLastError()})")
            except Exception as e:
                crash_note(f"Immer im Vordergrund: {e!r}")
        if not self.isVisible():
            if QGuiApplication.platformName() == "xcb":
                QTimer.singleShot(400, lambda: self.on_top and x11_keep_above(self, True))   # nach dem ersten Anzeigen
            else:
                self.setWindowFlag(Qt.WindowStaysOnTopHint, on)
            return
        if x11_keep_above(self, on):
            return
        self.setWindowFlag(Qt.WindowStaysOnTopHint, on)
        self.show()

    # ── Eigene Fensterleiste ──────────────────────────────────────────────
    def set_frameless(self, on, initial=False):
        self.frameless = bool(on)
        self.btn_min.setVisible(self.frameless)
        self.btn_max.setVisible(self.frameless)
        self.btn_pin.setVisible(self.frameless)
        self._update_frame_margin()
        # Windows: durchsichtige Fenster mit Systemrahmen werden falsch beschnitten → dann deckend
        if IS_WIN:
            self.setAttribute(Qt.WA_TranslucentBackground, self.frameless)
        if initial:
            self.setWindowFlag(Qt.FramelessWindowHint, self.frameless)
            return
        if bool(self.windowFlags() & Qt.FramelessWindowHint) != self.frameless:
            geo = self.geometry()
            self.setWindowFlag(Qt.FramelessWindowHint, self.frameless)
            self.setGeometry(geo)
            self.show()
            if IS_WIN and self.frameless:
                QTimer.singleShot(50, self._win_anim_style)
            elif IS_WIN:
                QTimer.singleShot(50, lambda: win_titlebar_color(self))

    def _update_frame_margin(self):
        m = 5 if self.frameless and not self.isMaximized() and not self._fs else 0
        self.central.layout().setContentsMargins(m, m, m, m)
        self._update_corners()

    CORNER = 10

    def corner_radius(self):
        # Windows: Ecken rundet Windows 11 selbst (DWM) – eigene Rundung + Weichzeichner ergäbe einen eckigen Rand
        if IS_WIN:
            return 0
        return self.CORNER if self.frameless and not (self.isMaximized() or self.isFullScreen() or self._fs) else 0

    def _update_corners(self):
        if not hasattr(self, "central"):
            return
        if self._fs:
            css = "#root { background: #000000; border-radius: 0px; border: none; }"
            if self.central.styleSheet() != css:
                self.central.setStyleSheet(css)
        else:
            r = self.corner_radius()
            m = self.central.layout().contentsMargins().left()
            ir = max(0, r - m)
            css = (f"#root {{ border-radius: {r}px; border: none; }}"
                   f"#root QFrame#topbar, #root QFrame#winbox {{ border-top-left-radius: {ir}px; border-top-right-radius: {ir}px; }}"
                   f"#root QFrame#controls {{ border-bottom-left-radius: {ir}px; border-bottom-right-radius: {ir}px; }}")
            if self.central.styleSheet() != css:      # neu setzen zwingt alle Listen zu einem neuen Layout
                self.central.setStyleSheet(css)
        self._apply_blur()

    def _apply_blur(self):
        if IS_WIN and not self.frameless:
            return
        if self.isVisible():
            set_window_blur(self, bool(self.theme_dict.get("blur")), self.corner_radius())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if getattr(self, "_blur_timer", None):
            self._blur_timer.start()

    def toggle_maximize(self):
        self.showNormal() if self.isMaximized() else self.showMaximized()

    def net_check(self, why=""):
        """Musikordner auf Netzlaufwerken bei Gelegenheit abgleichen (Fenster aktiv, Bibliothek geöffnet,
        nach dem Standby) – dort kommen keine Änderungsmeldungen. Kein Zeitplan: läuft NeoNote nur im
        Hintergrund, wird das NAS nicht unnötig geweckt."""
        if self.scanner or self.batch or not hasattr(self, "local_lib"):
            return
        now = time.monotonic()
        if now - getattr(self, "_net_check_t", 0) < 180:      # höchstens alle 3 Minuten
            return
        nets = getattr(self, "_net_dirs", None)
        if nets is None or getattr(self, "_net_dirs_for", None) != self.folders():
            self._net_dirs_for = self.folders()
            self._net_dirs = nets = [f for f in self.folders() if is_network_path(f)]
            if nets:
                crash_note(f"Netzlaufwerke in der Bibliothek: {len(nets)} – Abgleich bei Gelegenheit")
        if not nets:
            return
        self._net_check_t = now
        crash_note(f"Netzlaufwerke abgleichen ({why})")
        self.rescan(quiet=True)

    def _resume_tick(self):
        """Erkennt das Aufwachen aus dem Standby: Die Uhr ist weitergelaufen, die monotone Zeit (fast) nicht."""
        wall, mono = time.time(), time.monotonic()
        lw, lm = getattr(self, "_tick_wall", wall), getattr(self, "_tick_mono", mono)
        self._tick_wall, self._tick_mono = wall, mono
        if (wall - lw) - (mono - lm) > 60:
            self._net_check_t = 0
            QTimer.singleShot(5000, lambda: self.net_check("nach dem Standby"))   # Netz erst wieder verbinden lassen

    def changeEvent(self, e):
        if e.type() == QEvent.ActivationChange and self.isActiveWindow():
            QTimer.singleShot(300, lambda: self.net_check("Fenster aktiv"))
        if e.type() == QEvent.WindowStateChange and hasattr(self, "btn_max"):
            maxed = self.isMaximized()
            self._icons = [(b, n, sz) for b, n, sz in self._icons if b is not self.btn_max]
            self._icons.append((self.btn_max, "restore" if maxed else "maximize", 16))
            self.btn_max.setIcon(make_icon("restore" if maxed else "maximize", 16))
            self.btn_max.setToolTip(tr_("Wiederherstellen") if maxed else tr_("Maximieren"))
            if hasattr(self, "ovl_max"):
                self._icons = [(b, n, sz) for b, n, sz in self._icons if b is not self.ovl_max]
                self._icons.append((self.ovl_max, "restore" if maxed else "maximize", 14))
                self.ovl_max.setIcon(make_icon("restore" if maxed else "maximize", 14))
                self.ovl_max.setToolTip(tr_("Wiederherstellen") if maxed else tr_("Maximieren"))
            self._update_frame_margin()
            if IS_WIN and self.frameless:
                for ms in (0, 150):
                    QTimer.singleShot(ms, self._win_sync_frame)
                QTimer.singleShot(600, lambda: self._win_size_log("nach Maximieren" if self.isMaximized() else "nach Wiederherstellen"))
        super().changeEvent(e)

    @staticmethod
    def _win_work_rect(hwnd):
        """Arbeitsfläche (ohne Taskleiste) des Bildschirms, auf dem das Fenster liegt."""
        from ctypes import wintypes
        u = ctypes.windll.user32
        class MONITORINFO(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                        ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]
        u.MonitorFromWindow.restype = ctypes.c_void_p
        u.MonitorFromWindow.argtypes = [ctypes.c_void_p, wintypes.DWORD]
        mon = u.MonitorFromWindow(hwnd, 2)
        mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
        if mon and u.GetMonitorInfoW(ctypes.c_void_p(mon), ctypes.byref(mi)):
            return mi.rcWork
        return None

    def _win_sync_frame(self):
        """Windows: nach Maximieren/Wiederherstellen Rahmen und Fläche neu berechnen lassen – ohne das bekam Qt
        bei der eigenen Titelleiste die neue Größe teils nicht mit (Inhalt blieb in der alten Größe stehen)."""
        try:
            u = ctypes.windll.user32
            # SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
            u.SetWindowPos(ctypes.c_void_p(int(self.winId())), None, 0, 0, 0, 0, 0x0020 | 0x0002 | 0x0001 | 0x0004 | 0x0010)
        except Exception:
            pass

    def _win_size_log(self, why):
        """Einmal ins Protokoll: passen Fenster, Fläche und Qt-Größe zusammen? (zur Fehlersuche beim Maximieren)"""
        try:
            from ctypes import wintypes
            u = ctypes.windll.user32
            h = ctypes.c_void_p(int(self.winId())); r = wintypes.RECT(); c = wintypes.RECT()
            u.GetWindowRect(h, ctypes.byref(r)); u.GetClientRect(h, ctypes.byref(c))
            g = self.geometry(); dpr = self.devicePixelRatioF()
            crash_note(f"Fenster {why}: Windows {r.right - r.left}x{r.bottom - r.top} bei {r.left},{r.top}, "
                       f"Fläche {c.right}x{c.bottom}; Qt {g.width()}x{g.height()} bei {g.x()},{g.y()} "
                       f"(Faktor {dpr:g}), Inhalt {self.central.width()}x{self.central.height()}")
        except Exception as ex:
            crash_note(f"Fenster {why}: Größe nicht lesbar ({ex})")

    def _edges_at(self, pos):
        m, r = 7, self.central.rect()
        e = Qt.Edges()
        if pos.x() <= m: e |= Qt.LeftEdge
        if pos.x() >= r.width() - m: e |= Qt.RightEdge
        if pos.y() <= m: e |= Qt.TopEdge
        if pos.y() >= r.height() - m: e |= Qt.BottomEdge
        return e

    def eventFilter(self, obj, ev):
        if getattr(self, "grid", None) is not None and obj is self.grid.viewport() and ev.type() == QEvent.Resize:
            w = max(TILE_W, obj.width() - 2)
            if w != getattr(self, "_grid_sep_w", None):
                self._grid_sep_w = w
                for sep in getattr(self, "_grid_seps", []):
                    sep.setData(QSize(w, 36), Qt.SizeHintRole)
            return False
        if getattr(self, "grid", None) is not None and obj is self.grid.viewport() and ev.type() in (
                QEvent.DragEnter, QEvent.DragMove, QEvent.Drop):
            md = ev.mimeData()
            if md.hasFormat(ARTIST_MIME):          # Interpret auf Interpret: zusammenführen
                try:
                    keys = json.loads(bytes(md.data(ARTIST_MIME)).decode("utf-8"))
                except ValueError:
                    keys = []
                idx = self.grid.indexAt(ev.position().toPoint())
                target = idx.data(ROLE_KEY) if idx.isValid() and idx.data(ROLE_KIND) == "artist" else None
                if ev.type() == QEvent.DragEnter:
                    ev.acceptProposedAction()
                elif target and target not in keys and self.can_merge_artists():
                    ev.acceptProposedAction()
                    if ev.type() == QEvent.Drop:
                        QTimer.singleShot(0, lambda k=keys, t=target: self.merge_artists(k, t))
                else:
                    ev.ignore()
                return True
            if not mime_has_image(md):
                return False
            album = None
            if ev.type() != QEvent.DragEnter:
                idx = self.grid.indexAt(ev.position().toPoint())
                if idx.isValid() and idx.data(ROLE_KIND) == "album":
                    album = self.lib.albums.get(idx.data(ROLE_KEY))
            if ev.type() == QEvent.DragEnter or album:
                ev.acceptProposedAction()
                if ev.type() == QEvent.Drop:
                    data = image_from_mime(md)
                    if data:
                        self.set_album_cover(album, data)
            else:
                ev.ignore()
            return True
        if getattr(self, "nav", None) is not None and obj is self.nav.viewport() and ev.type() in (
                QEvent.DragEnter, QEvent.DragMove, QEvent.Drop, QEvent.DragLeave):
            return self._nav_drag_event(ev)
        if getattr(self, "nav", None) is not None and obj is self.nav.viewport() and ev.type() == QEvent.MouseButtonPress:
            it = self.nav.itemAt(ev.position().toPoint())
            if it is not None and it.data(0, Qt.UserRole) == "playlists" and \
                    ev.position().x() > self.nav.viewport().width() - 40:
                QTimer.singleShot(0, self.new_playlist)
                return True
            return False
        if obj is getattr(self, "controls", None) and ev.type() == QEvent.Resize:
            self._layout_controls()
            return False
        # Wie im WMP12: auch an freien Stellen der Steuerleiste unten lässt sich das Fenster verschieben
        if obj is getattr(self, "controls", None) and self.frameless and not self._fs and \
                ev.type() in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick) and ev.button() == Qt.LeftButton:
            if ev.type() == QEvent.MouseButtonDblClick:
                self.toggle_maximize()
            elif self.windowHandle():
                self.windowHandle().startSystemMove()
            return True
        if obj is getattr(self, "central", None) and ev.type() == QEvent.Resize and (self._overlay or self._winbox_on):
            QTimer.singleShot(0, self._place_overlay)
        if obj is getattr(self, "central", None) and self.frameless and not self.isMaximized():
            t = ev.type()
            if t in (QEvent.MouseMove, QEvent.HoverMove):
                e = self._edges_at(ev.position().toPoint())
                L, R, Tp, B = Qt.LeftEdge, Qt.RightEdge, Qt.TopEdge, Qt.BottomEdge
                if e in (L | Tp, R | B):
                    obj.setCursor(Qt.SizeFDiagCursor)
                elif e in (R | Tp, L | B):
                    obj.setCursor(Qt.SizeBDiagCursor)
                elif e & (L | R):
                    obj.setCursor(Qt.SizeHorCursor)
                elif e & (Tp | B):
                    obj.setCursor(Qt.SizeVerCursor)
                else:
                    obj.unsetCursor()
            elif t == QEvent.MouseButtonPress and ev.button() == Qt.LeftButton:
                e = self._edges_at(ev.position().toPoint())
                if e and self.windowHandle():
                    self.windowHandle().startSystemResize(e)
                    return True
            elif t == QEvent.Leave:
                obj.unsetCursor()
        return super().eventFilter(obj, ev)

    def showEvent(self, e):
        if self.frameless and not e.spontaneous():
            x11_normal_window(self)        # vor dem Einblenden, sonst fehlt NeoNote in der KDE-Fensterleiste
        super().showEvent(e)
        QTimer.singleShot(0, self._update_corners)
        if IS_WIN:
            QTimer.singleShot(0, self._win_anim_style)

    # ── Windows: Animationen beim Minimieren/Wiederherstellen trotz eigener Fensterleiste ─────────
    # Rahmenlose Fenster (WS_POPUP) animiert Windows nicht. Mit WS_CAPTION + Min-/Max-Box animiert DWM wie
    # bei normalen Programmen; WM_NCCALCSIZE sorgt dafür, dass trotzdem keine Systemtitelleiste erscheint.
    _WS_CAPTION, _WS_SYSMENU, _WS_MINBOX, _WS_MAXBOX = 0x00C00000, 0x00080000, 0x00020000, 0x00010000

    def _win_anim_style(self):
        if not (IS_WIN and self.frameless) or self._fs:
            return
        try:
            u = ctypes.windll.user32
            hwnd = ctypes.c_void_p(int(self.winId()))
            get = getattr(u, "GetWindowLongPtrW", u.GetWindowLongW)
            setl = getattr(u, "SetWindowLongPtrW", u.SetWindowLongW)
            get.restype = ctypes.c_ssize_t; get.argtypes = [ctypes.c_void_p, ctypes.c_int]
            setl.restype = ctypes.c_ssize_t; setl.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
            style = get(hwnd, -16)
            want = style | self._WS_CAPTION | self._WS_SYSMENU | self._WS_MINBOX | self._WS_MAXBOX
            if want != style:
                setl(hwnd, -16, want)
                # SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
                u.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x0020 | 0x0002 | 0x0001 | 0x0004 | 0x0010)
        except Exception:
            pass

    def nativeEvent(self, etype, message):
        if IS_WIN and self.frameless and etype == b"windows_generic_MSG":
            try:
                from ctypes import wintypes
                msg = wintypes.MSG.from_address(int(message))
                if msg.message in (0x0231, 0x0232):               # WM_ENTERSIZEMOVE / WM_EXITSIZEMOVE
                    # ältere Grafik: Weichzeichner während des Verschiebens pausieren, sonst ruckelt es
                    if (self.theme_dict.get("blur") and
                            self.settings.value("ui/blur_pause_move", False, type=bool)):
                        set_window_blur(self, msg.message == 0x0232, self.corner_radius())
                elif msg.message == 0x0046:                       # WM_WINDOWPOSCHANGING
                    # maximiert: Fenster genau auf die Arbeitsfläche legen (Windows will 8 px über den Rand hinaus)
                    u = ctypes.windll.user32
                    if u.IsZoomed(msg.hWnd):
                        class WINDOWPOS(ctypes.Structure):
                            _fields_ = [("hwnd", wintypes.HWND), ("hwndInsertAfter", wintypes.HWND),
                                        ("x", ctypes.c_int), ("y", ctypes.c_int), ("cx", ctypes.c_int),
                                        ("cy", ctypes.c_int), ("flags", wintypes.UINT)]
                        wp = WINDOWPOS.from_address(int(msg.lParam))
                        wk = self._win_work_rect(msg.hWnd)
                        if wk is not None:
                            before = (wp.x, wp.y, wp.cx, wp.cy, hex(wp.flags))
                            want = (wk.left, wk.top, wk.right - wk.left, wk.bottom - wk.top)
                            r = wintypes.RECT(); u.GetWindowRect(msg.hWnd, ctypes.byref(r))
                            cur = (r.left, r.top, r.right - r.left, r.bottom - r.top)
                            # auch bei „nicht bewegen/nicht ändern“: steht das Fenster noch falsch, jetzt richtig setzen
                            if (wp.flags & 0x0003) != 0x0003 or cur != want:
                                wp.x, wp.y, wp.cx, wp.cy = want
                                wp.flags &= ~0x0003
                            n = getattr(self, "_wpc_logged", 0)
                            if n < 6:
                                self._wpc_logged = n + 1
                                crash_note(f"Maximieren {n + 1}: Windows wollte {before}, stand bei {cur}, "
                                           f"jetzt {(wp.x, wp.y, wp.cx, wp.cy, hex(wp.flags))}")
                elif msg.message == 0x0047 and ctypes.windll.user32.IsZoomed(msg.hWnd):   # WM_WINDOWPOSCHANGED
                    n = getattr(self, "_wpd_logged", 0)
                    if n < 6:
                        self._wpd_logged = n + 1
                        xs = (ctypes.c_int * 6).from_address(int(msg.lParam) + 2 * ctypes.sizeof(ctypes.c_void_p))
                        crash_note(f"Maximiert {n + 1}: Fenster steht bei {xs[0]},{xs[1]} {xs[2]}x{xs[3]} (flags {hex(xs[4])})")
                elif msg.message == 0x0024:                       # WM_GETMINMAXINFO
                    # Maximiert genau auf die Arbeitsfläche – nicht wie üblich 8 px über den Bildschirmrand hinaus.
                    # Das durchscheinende Fenster (Qt zeichnet es als „layered window“ an die Qt-Position 0,0)
                    # passte sonst nicht zum Fenster bei -8,-8: Inhalt blieb in der alten Größe stehen, Klicks gingen ins Leere
                    u = ctypes.windll.user32
                    class MONITORINFO(ctypes.Structure):
                        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]
                    class MINMAXINFO(ctypes.Structure):
                        _fields_ = [("ptReserved", wintypes.POINT), ("ptMaxSize", wintypes.POINT),
                                    ("ptMaxPosition", wintypes.POINT), ("ptMinTrackSize", wintypes.POINT),
                                    ("ptMaxTrackSize", wintypes.POINT)]
                    u.MonitorFromWindow.restype = ctypes.c_void_p
                    u.MonitorFromWindow.argtypes = [ctypes.c_void_p, wintypes.DWORD]
                    mon = u.MonitorFromWindow(msg.hWnd, 2)
                    mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
                    if mon and u.GetMonitorInfoW(ctypes.c_void_p(mon), ctypes.byref(mi)):
                        mm = MINMAXINFO.from_address(int(msg.lParam))
                        if not getattr(self, "_mmi_logged", False):
                            self._mmi_logged = True
                            crash_note(f"Maximieren: Größenvorgabe von Windows angekommen ({mm.ptMaxPosition.x},{mm.ptMaxPosition.y} "
                                       f"{mm.ptMaxSize.x}x{mm.ptMaxSize.y})")
                        wk, mo = mi.rcWork, mi.rcMonitor
                        mm.ptMaxPosition.x, mm.ptMaxPosition.y = wk.left - mo.left, wk.top - mo.top
                        mm.ptMaxSize.x, mm.ptMaxSize.y = wk.right - wk.left, wk.bottom - wk.top
                        mm.ptMaxTrackSize.x = max(mm.ptMaxTrackSize.x, mm.ptMaxSize.x)
                        mm.ptMaxTrackSize.y = max(mm.ptMaxTrackSize.y, mm.ptMaxSize.y)
                        dpr = self.devicePixelRatioF()            # Mindestgröße selbst setzen – Qt bekommt die Meldung nicht mehr
                        ms = self.minimumSize()
                        mm.ptMinTrackSize.x = max(mm.ptMinTrackSize.x, int(ms.width() * dpr))
                        mm.ptMinTrackSize.y = max(mm.ptMinTrackSize.y, int(ms.height() * dpr))
                        return True, 0
                elif msg.message == 0x0083 and msg.wParam:        # WM_NCCALCSIZE: ganze Fläche ist Inhalt
                    u = ctypes.windll.user32
                    if u.IsZoomed(msg.hWnd):
                        # maximiert legt Windows den (unsichtbaren) Rahmen über den Bildschirmrand → auf Arbeitsfläche begrenzen
                        class MONITORINFO(ctypes.Structure):
                            _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                                        ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]
                        u.MonitorFromWindow.restype = ctypes.c_void_p
                        u.MonitorFromWindow.argtypes = [ctypes.c_void_p, wintypes.DWORD]
                        mon = u.MonitorFromWindow(msg.hWnd, 2)
                        mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
                        if mon and u.GetMonitorInfoW(ctypes.c_void_p(mon), ctypes.byref(mi)):
                            rc = wintypes.RECT.from_address(int(msg.lParam))   # NCCALCSIZE_PARAMS.rgrc[0]
                            rc.left, rc.top, rc.right, rc.bottom = (mi.rcWork.left, mi.rcWork.top,
                                                                    mi.rcWork.right, mi.rcWork.bottom)
                    return True, 0
            except Exception:
                pass
        return super().nativeEvent(etype, message)

    def show_log(self):
        """Nicht modal: Man kann weiter abspielen/streamen und dabei zuschauen."""
        d = getattr(self, "_log_dlg", None)
        if d is None:
            d = self._log_dlg = LogDialog(self)
            d.finished.connect(lambda *_: setattr(self, "_log_dlg", None))
            d.setAttribute(Qt.WA_DeleteOnClose)
        d.show(); d.raise_(); d.activateWindow()

    def open_settings(self, tab=0):
        t0 = time.perf_counter()
        old = getattr(self, "_settings_dlg", None)
        if old is not None:                            # schon offen: nach vorn holen und den Reiter zeigen
            try:
                if old.isVisible():
                    old.tabs.setCurrentIndex(tab); old.raise_(); old.activateWindow()
                    return
            except RuntimeError:
                pass
        d = SettingsDialog(self, tab)
        ms = (time.perf_counter() - t0) * 1000
        if ms > 250:                                   # zum Nachsehen, falls sich das Öffnen träge anfühlt
            crash_note(f"Einstellungen aufgebaut in {ms:.0f} ms")
        # nicht modal: der Player bleibt bedienbar, während die Einstellungen offen sind
        d.setWindowModality(Qt.NonModal)
        d.setAttribute(Qt.WA_DeleteOnClose)
        self._settings_dlg = d
        d.finished.connect(lambda _r: (setattr(self, "_settings_dlg", None),
                                       setattr(self, "_dialog_closed_at", time.monotonic())))
        # selbst mittig über den Player setzen: nicht modal setzt Qt bzw. der Fenstermanager das Fenster
        # sonst teils in die linke obere Ecke
        fg = self.frameGeometry()
        scr = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        x = fg.center().x() - d.width() // 2
        y = fg.center().y() - d.height() // 2
        d.move(max(scr.left(), min(x, scr.right() - d.width())), max(scr.top(), min(y, scr.bottom() - d.height())))
        d.show()

    # ── Online-Informationen ──────────────────────────────────────────────
    def online_opts(self):
        g = self.settings.value
        return {"write_tags": g("online/write_tags", False, type=bool),
                "embed_cover": g("online/embed_cover", False, type=bool),
                "folder_cover": g("online/folder_cover", False, type=bool)}

    def run_job(self, fn, ok, fail=None):
        j = Job(fn, self)
        self._jobs.add(j)
        j.done.connect(ok)
        j.failed.connect(fail or self.flash)
        j.finished.connect(lambda: self._jobs.discard(j))
        j.start()
        return j

    def write_pending(self):
        pending = {p: dict(c) for p, c in self.local_lib.overrides.items() if c and os.path.exists(p)}

        def work():
            failed = []
            for path, ch in pending.items():
                try:
                    write_tags(path, ch)
                except Exception:
                    failed.append(path)
            return failed

        def done(failed):
            for path in pending:
                if path not in failed:
                    self.local_lib.overrides.pop(path, None)
            self.local_lib.save_overrides()
            self.flash(tr_("{0} Titel in die Dateien geschrieben").format(len(pending) - len(failed))
                       + (tr_(", {0} fehlgeschlagen.").format(len(failed)) if failed else "."), 9000)
        self.flash(tr_("Schreibe Angaben in die Dateien …"))
        self.run_job(work, done)

    def edit_album_info(self, album, focus=0):
        """Album, Interpret, Genre und Jahr eines Albums in einem kleinen Fenster ändern – für alle seine Titel."""
        tracks = list(album.get("tracks") or [])
        if not tracks:
            return
        d = QDialog(self); d.setWindowTitle(tr_("Album-Infos bearbeiten"))
        v = QVBoxLayout(d); form = QFormLayout(); v.addLayout(form)
        vals = [album["title"] if album["title"] not in UNKNOWN else "", album["artist"] if album["artist"] not in UNKNOWN else "",
                album["genre"] if album["genre"] not in UNKNOWN else "", album["year"] or ""]
        edits = []
        for lbl, val in zip((tr_("Album"), tr_("Interpret"), tr_("Genre"), tr_("Jahr")), vals):
            e = QLineEdit(val); e.setMinimumWidth(320); form.addRow(lbl, e); edits.append(e)
        edits[3].setMaxLength(4)
        info = QLabel(tr_("Ändert {0} Titel").format(len(tracks)) if len(tracks) != 1 else tr_("Ändert 1 Titel"))
        info.setObjectName("hint"); v.addWidget(info)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText(tr_("Übernehmen")); bb.button(QDialogButtonBox.Cancel).setText(tr_("Abbrechen"))
        bb.accepted.connect(d.accept); bb.rejected.connect(d.reject); v.addWidget(bb)
        e0 = edits[max(0, min(3, focus))]
        QTimer.singleShot(0, lambda: (e0.setFocus(), e0.selectAll()))
        if d.exec() != QDialog.Accepted:
            return
        new = [e.text().strip() for e in edits]
        if (not new[0] and new[0] != vals[0]) or (not new[1] and new[1] != vals[1]):   # nur geleerte Felder anmeckern
            self.flash(tr_("Album und Interpret dürfen nicht leer sein.")); return
        if new[3] and not new[3].isdigit():
            self.flash(tr_("Bitte eine Jahreszahl eingeben.")); return
        old_artist = album["artist"]
        changes = {}
        for t in tracks:
            ch = {}
            if new[0] != vals[0] and t.get("album") != new[0]:
                ch["album"] = new[0]
            if new[1] != vals[1]:
                ch["albumartist"] = new[1]
                if t.get("artist") == old_artist:             # Titel des Albuminterpreten mit umbenennen
                    ch["artist"] = new[1]
            if new[2] != vals[2] and t.get("genre") != new[2]:
                ch["genre"] = new[2]
            if new[3] != vals[3] and str(t.get("year") or "") != new[3]:
                ch["year"] = new[3]
            if ch:
                changes[t["path"]] = ch
        if not changes:
            return
        self.apply_tag_changes(tracks, changes)
        if album["key"] and self.state.endswith("album:" + album["key"]) and ("album" in next(iter(changes.values()))
                                                                             or "albumartist" in next(iter(changes.values()))):
            na = album_key(new[1] or album["artist"], new[0] or album["title"])
            QTimer.singleShot(300, lambda: self.navigate("album:" + na, push=False))

    def edit_tags(self, tracks, key, value):
        value = value.strip()
        if key in ("track", "disc"):
            if value and not value.isdigit():
                self.flash(tr_("Bitte eine Zahl eingeben.")); return
            value = int(value) if value else 0
        elif key == "year":
            value = value[:4]
            if value and not value.isdigit():
                self.flash(tr_("Bitte eine Jahreszahl eingeben.")); return
        elif key in ("title", "album", "artist") and not value:
            self.flash(tr_("Das Feld darf nicht leer sein.")); return
        changes = {t["path"]: {key: value} for t in tracks if t.get(key) != value}
        self.apply_tag_changes(tracks, changes)

    def apply_tag_changes(self, tracks, changes):
        """Geänderte Tags übernehmen: {Pfad: {Feld: Wert, …}} – in die Dateien (falls eingestellt) und die Bibliothek."""
        if not changes:
            return
        # Albumwechsel: vorhandenes Cover für den neuen Albumschlüssel übernehmen
        for t in tracks:
            ch = changes.get(t["path"])
            if ch and any(k in ch for k in ("album", "albumartist", "artist")):
                aa = ch.get("albumartist") or t.get("albumartist") or ch.get("artist") or t["artist"]
                al = ch.get("album", t["album"])
                new_key = album_key(aa, al)
                src, dst = cover_path(t['cover']), cover_path(new_key)
                if src.exists() and not dst.exists():
                    try:
                        dst.write_bytes(src.read_bytes())
                    except OSError:
                        pass
        write = self.settings.value("edit/write_files", True, type=bool)

        def work():
            failed = []
            if write:
                for path, ch in changes.items():
                    try:
                        write_tags(path, ch)
                    except Exception:
                        failed.append(path)
            return failed

        def done(failed):
            bypath = {t["path"]: t for t in self.local_lib.tracks}
            for path, ch in changes.items():
                t = bypath.get(path)
                if t:
                    t.update(ch)
                    if "albumartist" in ch:             # selbst gesetzt: keine automatische Sampler-Erkennung mehr
                        t.pop("aa_auto", None); t.pop("aa_va", None)
                    try:
                        t["mtime"] = os.stat(path).st_mtime; t["size"] = os.stat(path).st_size
                    except OSError:
                        pass
                if not write or path in failed:
                    self.local_lib.overrides.setdefault(path, {}).update(ch)
                elif path in self.local_lib.overrides:
                    for k in ch:
                        self.local_lib.overrides[path].pop(k, None)
            self.local_lib.save_overrides()
            if failed:
                self.flash(tr_("{0} Datei(en) konnten nicht beschrieben werden. Die Änderung ist in der Bibliothek gespeichert.").format(len(failed)), 9000)
            self._refresh_library()
            if self.cur and self.cur["t"]["path"] in changes:
                self._show_now_playing(self.cur["t"])
        self.run_job(work, done)

    def lookup_album(self, album):
        LookupDialog(self, album).exec()

    def set_album_cover(self, album, data):
        """Neues Albumcover (Drag & Drop, Datei oder Zwischenablage) übernehmen."""
        if not album or not data or QImage.fromData(data).isNull():
            self.flash(tr_("Das ist kein Bild, das NeoNote lesen kann."))
            return
        opts, key = self.online_opts(), album["key"]
        where = []
        if opts["embed_cover"]:
            where.append(tr_("in die Dateien geschrieben"))
        if opts["folder_cover"]:
            where.append(tr_("als cover.jpg im Ordner abgelegt"))
        self.run_job(lambda: write_album(album, {}, data, opts, replace_cover=True),
                     lambda failed: (self.apply_album_result(key, {}, True, failed, rerender=False),
                                     self.flash(tr_("Cover für „{0}“ geändert").format(album['title'])
                                                + (tr_(" und ") + tr_(" und ").join(where) if where else "") + ".")))

    def change_cover_dialog(self, album):
        fn, _ = QFileDialog.getOpenFileName(self, tr_("Cover für „{0}“ wählen").format(album['title']),
                                            str(Path(album["tracks"][0]["path"]).parent) if album.get("tracks") else str(Path.home()),
                                            tr_("Bilder (*.jpg *.jpeg *.png *.webp *.bmp)"))
        if fn:
            try:
                self.set_album_cover(album, Path(fn).read_bytes())
            except OSError as e:
                self.flash(str(e))

    def apply_album_result(self, key, changes, cover_written, failed, rerender=True):
        bypath = {t["path"]: t for t in self.local_lib.tracks}
        write = self.online_opts()["write_tags"]
        for path, ch in changes.items():
            t = bypath.get(path)
            if t:
                t.update(ch)
            if not write or path in failed:
                self.local_lib.overrides.setdefault(path, {}).update(ch)
            elif path in self.local_lib.overrides:
                for k in ch:
                    self.local_lib.overrides[path].pop(k, None)
        self.local_lib.save_overrides()
        if cover_written:
            self.covers.clear()
            if self.cur:
                self.np_cover.setPixmap(self.covers.get(self.cur["t"]["cover"], 42))
        if failed:
            self.flash(tr_("{0} Datei(en) konnten nicht beschrieben werden (schreibgeschützt?). Die Angaben sind trotzdem in der Bibliothek gespeichert.").format(len(failed)), 9000)
        if rerender:
            self._refresh_library()
        else:
            self.grid.viewport().update(); self.tracks.viewport().update()

    def _rerender_keep_scroll(self):
        sb = self.tracks.verticalScrollBar(); pos = sb.value()
        sel = {t["path"] for t in self.tracks.selected_tracks()} if hasattr(self.tracks, "selected_tracks") else set()
        self.render()
        QTimer.singleShot(0, lambda: sb.setValue(pos))
        if sel:
            m = self.track_model
            for r, row in enumerate(m.rows):
                if row[0] == "track" and m.tracks[row[5]]["path"] in sel:
                    self.tracks.selectionModel().select(m.index(r, 0), QItemSelectionModel.Select | QItemSelectionModel.Rows)

    def _refresh_library(self):
        sb = (self.tracks if self.stack.currentWidget() is self.tracks else self.grid).verticalScrollBar()
        pos = sb.value()
        self.local_lib.set_tracks(self.local_lib.tracks)
        self.local_lib.save()
        self.render()
        QTimer.singleShot(0, lambda: sb.setValue(pos))

    def albums_needing_info(self, albums=None):
        out = []
        for a in (albums if albums is not None else self.local_lib.albums.values()):
            if a["title"] in UNKNOWN:
                continue
            if (not (cover_path(a['key'])).exists() or not a["year"]
                    or a["genre"] in UNKNOWN or any(not t.get("track") for t in a["tracks"])):
                out.append(a)
        return out

    def start_batch(self, albums=None):
        if self.batch or self.scanner:
            self.flash(tr_("Es läuft bereits ein Vorgang."))
            return
        todo = self.albums_needing_info(albums)
        if not todo:
            self.flash(tr_("Alle Alben haben bereits Cover, Jahr und Genre."))
            return
        opts = self.online_opts()
        pending = json.loads(json.dumps(self.local_lib.overrides)) if opts["write_tags"] else {}
        self.batch = BatchLookup(todo, opts, self, pending)
        self.batch.progress.connect(self._batch_progress)
        self.batch.album_done.connect(lambda k, ch, cov, f: self.apply_album_result(k, ch, cov, f, rerender=False))
        self.batch.finished_batch.connect(self._batch_done)
        self.progress.setRange(0, 0); self.progress.show()          # gleich sichtbar: läuft, bis das erste Album fertig ist
        self.btn_cancel.show()
        self._batch_text = tr_("Suche Infos für {0} Alben …").format(len(todo)) if len(todo) != 1 else tr_("Suche Infos für 1 Album …")
        self.count_label.setTextFormat(Qt.PlainText); self.count_label.show_msg(self._batch_text)
        self.batch.start()

    def cancel_batch(self):
        if self.batch:
            self.batch.requestInterruption()
            self.count_label.show_msg(tr_("Wird abgebrochen …"))

    def _batch_progress(self, i, n, title):
        if i > 0:                                                    # erstes Album: Balken läuft weiter durch
            self.progress.setRange(0, max(1, n)); self.progress.setValue(i)
        if title:
            self._batch_text = tr_("Suche Infos {0}/{1}: {2}").format(i + 1, n, title)
            self.count_label.show_msg(self._batch_text)

    def _batch_done(self, ok, missing, errors, msg):
        last_err = self.batch_last_err = msg
        self.batch.wait(); self.batch = None
        self.progress.hide(); self.btn_cancel.hide()
        self._refresh_library()
        if msg == "abgebrochen":
            text = tr_("Online-Suche abgebrochen – {0} {1} ergänzt.").format(ok, tr_('Album@n') if ok == 1 else tr_('Alben@n'))
        elif msg == "stop":
            text = tr_("Online-Suche gestoppt: Keine Verbindung zu MusicBrainz. Bitte Internetverbindung prüfen.")
        else:
            alb = tr_("Album@n") if ok == 1 else tr_("Alben@n")
            text = tr_("Online-Suche fertig: {0} {1} ergänzt, {2} nicht gefunden").format(ok, alb, missing)
            text += tr_(", {0} Fehler – {1}.").format(errors, last_err.rstrip('.')) if errors else "."
        self.flash(text, 15000)

    # ── UI-Aufbau ─────────────────────────────────────────────────────────
    def _icon_btn(self, name, size=20, tip="", slot=None, checkable=False, obj=None):
        b = QToolButton()
        b.setIconSize(QSize(size, size)); b.setToolTip(tip); b.setCheckable(checkable)
        if slot:
            b.clicked.connect(slot)
        if obj:
            b.setObjectName(obj)
        self._icons.append((b, name, size))
        return b

    def _build_ui(self):
        central = RootWidget(); central.setObjectName("root")
        root = QVBoxLayout(central); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        top = DragBar(self); top.setObjectName("topbar"); self.topbar = top
        tl = QHBoxLayout(top); tl.setContentsMargins(8, 7, 6, 7); tl.setSpacing(4)
        self.btn_back = self._icon_btn("chev_left", 16, tr_("Zurück (Alt+←)"), self.go_back, obj="navbtn")
        self.btn_fwd = self._icon_btn("chev_right", 16, tr_("Vor (Alt+→)"), self.go_forward, obj="navbtn")
        self.crumb = QLabel(); self.crumb.setObjectName("crumb"); self.crumb.setTextFormat(Qt.RichText)
        self.crumb.linkActivated.connect(self.navigate)
        self.search = QLineEdit(); self.search.setObjectName("search"); self.search.setPlaceholderText(tr_("Suchen"))
        self.search_act = self.search.addAction(make_icon("search", 16), QLineEdit.TrailingPosition)
        self.search.setMinimumWidth(130); self.search.setMaximumWidth(250); self.search.setClearButtonEnabled(True)
        self.search.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.crumb.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)   # schmales Fenster: Pfad abschneiden
        self._search_timer = QTimer(self, singleShot=True, interval=200)
        self._search_timer.timeout.connect(self.render)
        self.search.textChanged.connect(lambda: self._search_timer.start())
        tl.addWidget(self.btn_back); tl.addWidget(self.btn_fwd); tl.addSpacing(8)
        # Meldungen und Fortschritt, wenn die Befehlsleiste ausgeblendet ist (sonst stehen sie dort)
        self._top_prog = QWidget(); tpl = QHBoxLayout(self._top_prog); tpl.setContentsMargins(0, 0, 0, 0); tpl.setSpacing(4)
        self.top_status = QLabel(); self.top_status.setObjectName("dim"); self.top_status.hide()
        self.top_status.setMaximumWidth(420)
        tl.addWidget(self.crumb, 1); tl.addWidget(self._top_prog); tl.addSpacing(6); tl.addWidget(self.top_status)
        tl.addSpacing(8); tl.addWidget(self.search, 1)
        # wenn die Befehlsleiste ausgeblendet ist: ihre Funktionen über diese zwei Knöpfe oben
        self.top_queue = self._icon_btn("queue", 16, tr_("Wiedergabeliste rechts ein-/ausblenden (Strg+L)"),
                                        lambda on: self.set_queue_visible(on), checkable=True, obj="navbtn")
        self.top_gear = self._icon_btn("gear", 16, tr_("Einstellungen"), lambda: self.open_settings(), obj="navbtn")
        self.top_menu = self._icon_btn("menu", 16, tr_("Menü"), None, obj="navbtn")
        self.top_menu.setPopupMode(QToolButton.InstantPopup)
        tl.addSpacing(4); tl.addWidget(self.top_queue); tl.addWidget(self.top_gear); tl.addWidget(self.top_menu)
        tl.addSpacing(8)
        self.btn_pin = self._icon_btn("pin", 16, tr_("Immer im Vordergrund (Strg+Alt+T)"),
                                      lambda on: self.set_on_top(on), checkable=True, obj="winbtn")
        self.btn_min = self._icon_btn("minimize", 16, tr_("Minimieren"), self.showMinimized, obj="winbtn")
        self.btn_max = self._icon_btn("maximize", 16, tr_("Maximieren"), self.toggle_maximize, obj="winbtn")
        self.btn_close = self._icon_btn("close", 16, tr_("NeoNote beenden"), lambda: self._close_by("✕ in der Titelleiste"), obj="closebtn")
        for b in (self.btn_pin, self.btn_min, self.btn_max, self.btn_close):
            tl.addWidget(b)
        root.addWidget(top)
        # Bei Videos: statt der Titelleiste nur Minimieren/Maximieren/Schließen oben rechts über dem Bild
        wb = DragBar(self); wb.setParent(central); wb.setObjectName("winbox"); self.winbox = wb
        wl = QHBoxLayout(wb); wl.setContentsMargins(12, 1, 2, 12); wl.setSpacing(0)   # unten Platz zum sanften Auslaufen
        self.ovl_title = QLabel(); self.ovl_title.setObjectName("ovlTitle"); self.ovl_title.setTextFormat(Qt.PlainText)
        wl.addWidget(self.ovl_title); wl.addStretch(1)
        self.ovl_gear = self._icon_btn("gear", 14, tr_("Einstellungen"), lambda: self.open_settings(), obj="ovlwin")
        wl.addWidget(self.ovl_gear); wl.addSpacing(6)
        self.ovl_min = self._icon_btn("minimize", 14, tr_("Minimieren"), self.showMinimized, obj="ovlwin")
        self.ovl_max = self._icon_btn("maximize", 14, tr_("Maximieren"), self.toggle_maximize, obj="ovlwin")
        self.ovl_close = self._icon_btn("close", 14, tr_("NeoNote beenden"), lambda: self._close_by("✕ in „Wird gespielt“"), obj="ovlclose")
        for b in (self.ovl_min, self.ovl_max, self.ovl_close):
            wl.addWidget(b)
        wb.hide()

        cmd = QFrame(); cmd.setObjectName("cmdbar"); self.cmdbar = cmd
        cl = QHBoxLayout(cmd); cl.setContentsMargins(8, 2, 10, 2); cl.setSpacing(2)
        org = QToolButton(); org.setText(tr_("Organisieren  ▾")); org.setPopupMode(QToolButton.InstantPopup)
        m = QMenu(org)
        m.addAction(tr_("Datei öffnen…\tStrg+O"), self.open_dialog)
        m.addSeparator()
        m.addAction(tr_("Neue Wiedergabeliste…"), self.new_playlist)
        m.addAction(make_icon("smart", 14), tr_("Neue intelligente Wiedergabeliste…"), self.new_smart_playlist)
        m.addAction(tr_("Wiedergabeliste importieren…"), self.import_playlist)
        m.addAction(tr_("Aktuelle Wiedergabeliste exportieren…"), lambda: self.export_playlist(None))
        m.addSeparator()
        m.addAction(tr_("Musikordner hinzufügen…"), self.add_folder)
        m.addAction(tr_("Bibliothek aktualisieren\tF5"), self.update_library)
        m.addAction(tr_("Komplett neu einlesen…"), self.rescan_full_ask)
        m.addAction(tr_("Letztes Einsortieren rückgängig machen"), self.undo_organize)
        m.addSeparator()
        m.addAction(tr_("Fehlende Albuminfos und Cover suchen"), self.start_batch)
        m.addAction(tr_("Bibliothek prüfen…"), lambda: self.navigate("check"))
        m.addSeparator()
        m.addAction(tr_("Equalizer…\tStrg+E"), self.open_equalizer)
        m.addAction(tr_("Einstellungen…"), self.open_settings)
        m.addAction(tr_("Darstellung…"), lambda: self.open_settings(SettingsDialog.TAB_LOOK))
        about_sep = m.addSeparator()
        m.addAction(tr_("Protokoll anzeigen…"), self.show_log)
        m.addAction(tr_("Über {0}").format(APP_NAME), lambda: self.open_settings(SettingsDialog.TAB_ABOUT))
        org.setMenu(m)
        # dasselbe Menü als ☰ neben dem Zahnrad – in der Befehlsleiste und oben, wenn sie ausgeblendet ist
        tm = QMenu(self)
        tm.addAction(tr_("Alle wiedergeben"), self.play_all_visible)
        tm.addMenu(self.build_sleep_menu(tm))
        tm.addMenu(self.build_speed_menu(tm))
        self.act_autodj = tm.addAction(tr_("Auto-DJ (passende Musik ohne Ende)"))
        self.act_autodj.setCheckable(True)
        self.act_autodj.triggered.connect(lambda on: self.set_autodj(on))
        tm.addSeparator()
        tm.addActions(m.actions())
        self.act_ontop = QAction(tr_("Immer im Vordergrund\tStrg+Alt+T"), tm)
        self.act_ontop.setCheckable(True)
        self.act_ontop.triggered.connect(lambda on: self.set_on_top(on))
        tm.insertAction(about_sep, self.act_ontop)
        self.act_cmdbar = QAction(tr_("Befehlsleiste anzeigen"), tm)
        tm.insertAction(about_sep, self.act_cmdbar)     # bei den Ansichts-Einträgen, über „Über NeoNote“
        self.act_cmdbar.setCheckable(True)
        self.act_cmdbar.triggered.connect(lambda on: self.set_cmdbar_visible(on))
        tm.aboutToShow.connect(lambda: self.act_cmdbar.setChecked(bool(self.theme_dict.get("cmdbar", True))))
        self.top_menu.setMenu(tm)
        playall = QToolButton(); playall.setText(tr_("Alle wiedergeben")); playall.clicked.connect(self.play_all_visible)
        cl.addWidget(org); cl.addWidget(playall); cl.addStretch()
        self.progress = QProgressBar(); self.progress.setFixedSize(180, 6); self.progress.setTextVisible(False)
        self.progress.hide()
        self.count_label = StatusLabel(); self.count_label.setObjectName("dim")
        self.count_label.changed.connect(self._top_status_update)
        gear = self._icon_btn("gear", 18, tr_("Einstellungen"), self.open_settings)
        self.btn_queue = self._icon_btn("queue", 18, tr_("Wiedergabeliste rechts ein-/ausblenden (Strg+L)"),
                                        lambda on: self.set_queue_visible(on), checkable=True)
        self.btn_cancel = self._icon_btn("clear", 14, tr_("Online-Suche abbrechen"), self.cancel_batch)
        self.btn_cancel.hide()
        self.cmd_menu = self._icon_btn("menu", 18, tr_("Menü"), None)
        self.cmd_menu.setPopupMode(QToolButton.InstantPopup); self.cmd_menu.setMenu(tm)
        self._cmd_prog = QWidget(); pl = QHBoxLayout(self._cmd_prog); pl.setContentsMargins(0, 0, 0, 0); pl.setSpacing(4)
        pl.addWidget(self.progress); pl.addWidget(self.btn_cancel)
        cl.addWidget(self._cmd_prog); cl.addSpacing(8); cl.addWidget(self.count_label); cl.addSpacing(6); cl.addWidget(self.btn_queue); cl.addWidget(gear); cl.addWidget(self.cmd_menu)
        root.addWidget(cmd)

        # Hinweis auf eine neue Version (dezent, unter der Befehlsleiste)
        ub = QFrame(); ub.setObjectName("updatebar"); self.update_bar = ub
        ubl = QHBoxLayout(ub); ubl.setContentsMargins(14, 5, 6, 5); ubl.setSpacing(8)
        self.update_lbl = QLabel(); self.update_lbl.setTextFormat(Qt.PlainText)
        self.update_new = QPushButton(tr_("Was ist neu?")); self.update_new.setObjectName("ghost")
        self.update_go = QPushButton(tr_("Jetzt aktualisieren"))
        self.update_close = self._icon_btn("close", 12, tr_("Später"),
                                           lambda: (setattr(self, "_update_dismissed", True), self.update_bar.hide()))
        self.update_prog = QProgressBar(); self.update_prog.setFixedSize(140, 6); self.update_prog.setTextVisible(False)
        self.update_prog.hide()
        ubl.addWidget(self.update_lbl, 1); ubl.addWidget(self.update_prog); ubl.addWidget(self.update_new)
        ubl.addWidget(self.update_go); ubl.addWidget(self.update_close)
        self.update_new.clicked.connect(lambda: self._update_info and WhatsNewDialog(self, self._update_info).exec())
        self.update_go.clicked.connect(self._update_action)
        ub.hide()
        root.addWidget(ub)
        self._update_info = None
        self._update_file = None
        self._update_checker = None
        self._update_dl = None

        split = GripSplitter(self); self.split = split
        self.nav = QTreeWidget(); self.nav.setObjectName("nav"); self.nav.setHeaderHidden(True)
        self.nav.setIndentation(0); self.nav.setRootIsDecorated(False); self.nav.setItemsExpandable(False)
        self.nav.setMouseTracking(True); self.nav.setUniformRowHeights(False)
        self.nav.setItemDelegate(NavDelegate(self, self.nav))
        self.nav_items = {}
        self.build_nav()
        self.nav.viewport().installEventFilter(self)
        self.nav.viewport().setAcceptDrops(True)
        self._nav_drop = None                  # Navigationseintrag, über dem gerade Titel gezogen werden
        self.nav.setContextMenuPolicy(Qt.CustomContextMenu)
        self.nav.customContextMenuRequested.connect(self._nav_menu)
        self.nav.itemClicked.connect(self._nav_clicked)
        split.addWidget(self.nav)

        self.stack = QStackedWidget()
        self.grid = GridView()
        self.grid.setViewMode(QListView.IconMode); self.grid.setResizeMode(QListView.Adjust)
        self.grid.setMovement(QListView.Static); self.grid.setUniformItemSizes(False)
        self.grid.setFlow(QListView.LeftToRight); self.grid.setWrapping(True)
        self.grid.setSpacing(0); self.grid.setMouseTracking(True)
        self.grid.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.grid.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.grid.verticalScrollBar().setSingleStep(30)
        self.grid_model = QStandardItemModel(self)
        self.grid.setModel(self.grid_model)
        self.grid.setItemDelegate(TileDelegate(self.covers, self.grid))
        self.grid.activated.connect(self._grid_activated)
        self.grid.setContextMenuPolicy(Qt.CustomContextMenu)
        self.grid.setAcceptDrops(True); self.grid.viewport().setAcceptDrops(True)
        self.grid.setDragEnabled(True); self.grid.can_drag = self.can_merge_artists
        self.grid.tracks_of = lambda: [t for i in sorted(self.grid.selectionModel().selectedIndexes(), key=lambda i: i.row())
                                       for t in self.tracks_for_item(i.data(ROLE_KIND), i.data(ROLE_KEY))]
        self.grid.viewport().installEventFilter(self)
        self.grid.customContextMenuRequested.connect(self._grid_menu)
        self.stack.addWidget(self.grid)

        self.tracks = TrackView(self)
        self.track_model = TrackModel(self)
        self.tracks.setModel(self.track_model)
        self.tracks.setup_columns(self.settings)
        self.tracks.activated.connect(self._track_activated)
        self.tracks.play_album.connect(lambda a: self.play_tracks(a["tracks"], 0))
        self.tracks.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tracks.customContextMenuRequested.connect(self._tracks_menu)
        self.tracks.header().sectionResized.connect(lambda *_: self._save_header_later())
        self._cover_relayout = QTimer(self, singleShot=True, interval=150)
        self._cover_relayout.timeout.connect(self._relayout_covers)
        self.tracks.header().sectionResized.connect(
            lambda li, *_: self._cover_relayout.start() if COLUMNS[li][0] == "cover" else None)
        self._hdr_timer = QTimer(self, singleShot=True, interval=800)
        self._hdr_timer.timeout.connect(lambda: self.settings.setValue("trackview/header", self.tracks.header().saveState()))
        self.stack.addWidget(self.tracks)

        self.empty = QLabel(); self.empty.setAlignment(Qt.AlignCenter); self.empty.setObjectName("empty")
        self.empty.setWordWrap(True)
        self.stack.addWidget(self.empty)
        self.radio = RadioPage(self)
        self.stack.addWidget(self.radio)
        self.check = CheckPage(self)
        self.stack.addWidget(self.check)
        self.video = VideoView(self)
        self.video.double_clicked.connect(self.toggle_fullscreen)
        self.video.activity.connect(self._fs_activity)
        self.stack.addWidget(self.video)
        split.addWidget(self.stack)

        qpanel = QFrame(); qpanel.setObjectName("queue"); self.qpanel = qpanel
        ql = QVBoxLayout(qpanel); ql.setContentsMargins(0, 0, 0, 0); ql.setSpacing(0)
        qh = QFrame(); qh.setObjectName("queueHead")
        qhl = QHBoxLayout(qh); qhl.setContentsMargins(12, 6, 6, 6)
        lbl = QLabel(tr_("Wiedergabeliste")); lbl.setObjectName("queueTitle")
        bclr = self._icon_btn("close", 14, tr_("Wiedergabeliste ausblenden (Strg+L)"), lambda: self.set_queue_visible(False))
        bsave = QToolButton(); bsave.setText(tr_("Liste ▾")); bsave.setToolTip(tr_("Liste speichern oder leeren"))
        bsave.setPopupMode(QToolButton.InstantPopup)
        qm = QMenu(bsave)
        qm.addAction(tr_("Als Wiedergabeliste speichern…"), self.save_queue_as_playlist)
        qm.addAction(tr_("Liste exportieren…"), lambda: self.export_playlist(None))
        qm.addSeparator()
        qm.addAction(tr_("Liste löschen"), self.clear_queue)
        bsave.setMenu(qm)
        lbl.setMinimumWidth(40)
        qhl.addWidget(lbl, 1); qhl.addWidget(bsave); qhl.addWidget(bclr)
        ql.addWidget(qh)
        self.qlist = QListWidget(); self.qlist.setObjectName("qlist")
        self.qlist.setItemDelegate(QueueDelegate(self, self.qlist))
        self.qlist.setMouseTracking(True)
        self.qlist.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.qlist.setDragDropMode(QAbstractItemView.InternalMove)
        self.qlist.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.qlist.itemActivated.connect(lambda it: self.play_entry(self.entry_of(it.data(Qt.UserRole))))
        self.qlist.model().rowsMoved.connect(self._queue_reordered)
        self.qlist.setContextMenuPolicy(Qt.CustomContextMenu)
        self.qlist.customContextMenuRequested.connect(self._queue_menu)
        QShortcut(QKeySequence.Delete, self.qlist, self.remove_selected_from_queue, context=Qt.WidgetShortcut)
        self.qfoot = QLabel(); self.qfoot.setObjectName("qfoot")
        qtop = QWidget(); qtl = QVBoxLayout(qtop); qtl.setContentsMargins(0, 0, 0, 0); qtl.setSpacing(0)
        qtl.addWidget(self.qlist, 1); qtl.addWidget(self.qfoot)
        # Songtext unter der Wiedergabeliste (Bibliotheksansicht), Höhe per Teiler
        self.lyrics_box = QFrame(); self.lyrics_box.setObjectName("lyricsBox")
        lbl_ = QVBoxLayout(self.lyrics_box); lbl_.setContentsMargins(0, 0, 0, 0); lbl_.setSpacing(0)
        lyh = QFrame(); lyh.setObjectName("queueHead")
        lyhl = QHBoxLayout(lyh); lyhl.setContentsMargins(12, 6, 6, 6)
        lyt = QLabel(tr_("Songtext")); lyt.setObjectName("queueTitle"); lyt.setMinimumWidth(40)
        self.side_title = lyt
        lyx = self._icon_btn("close", 14, tr_("Ausblenden"), self.close_side)
        lyhl.addWidget(lyt, 1); lyhl.addWidget(lyx)
        self.lyrics_panel = LyricsPanel(self)
        self.info_panel = ArtistInfoView(self)
        ipw = QWidget(); ipl = QVBoxLayout(ipw); ipl.setContentsMargins(12, 6, 8, 6); ipl.addWidget(self.info_panel)
        self.side_stack = QStackedWidget(); self.side_stack.addWidget(self.lyrics_panel); self.side_stack.addWidget(ipw)
        lbl_.addWidget(lyh); lbl_.addWidget(self.side_stack, 1)
        self.qsplit = QSplitter(Qt.Vertical); self.qsplit.setChildrenCollapsible(False); self.qsplit.setHandleWidth(1)
        self.qsplit.addWidget(qtop); self.qsplit.addWidget(self.lyrics_box)
        self.qsplit.setStretchFactor(0, 1); self.qsplit.setStretchFactor(1, 1)
        qs = self.settings.value("layout/qsplit")
        if not (qs and self.qsplit.restoreState(qs)):
            self.qsplit.setSizes([300, 300])
        self.qsplit.splitterMoved.connect(lambda *_: self.settings.setValue("layout/qsplit", self.qsplit.saveState()))
        self.lyrics_box.hide()
        ql.addWidget(self.qsplit, 1)
        split.addWidget(qpanel)
        split.setStretchFactor(0, 0); split.setStretchFactor(1, 1); split.setStretchFactor(2, 0)
        self.nav.setMinimumWidth(150); self.qpanel.setMinimumWidth(200); self.stack.setMinimumWidth(320)
        state = self.settings.value("layout/splitter")
        if not (state and split.restoreState(state)):
            split.setSizes([215, 865, 280])
        self._split_timer = QTimer(self, singleShot=True, interval=600)
        self._split_timer.timeout.connect(lambda: self.settings.setValue("layout/splitter", self.split.saveState()))
        split.splitterMoved.connect(lambda *_: self._split_timer.start())
        root.addWidget(split, 1)

        self.controls = self._build_controls()
        root.addWidget(self.controls)
        # weiches Scrollen in den Listen
        self._smooth = [SmoothScroll(self.tracks, ROWH * 4), SmoothScroll(self.grid, 110),
                        SmoothScroll(self.qlist, 110), SmoothScroll(self.nav, 80)]
        self.setCentralWidget(central)
        self.central = central
        central.setMouseTracking(True)
        central.installEventFilter(self)

        QShortcut(QKeySequence(Qt.Key_Escape), self, lambda: self._fs and self.toggle_fullscreen())
        self._xbuttons = MouseNavFilter(self)                 # Maustasten Zurück/Vor
        QApplication.instance().installEventFilter(self._xbuttons)
        self.queue_visible = self.settings.value("layout/queue", True, type=bool)
        self.btn_queue.setChecked(self.queue_visible); self.top_queue.setChecked(self.queue_visible)
        self.qpanel.setVisible(self.queue_visible)
        for seq, slot in (("Ctrl+L", lambda: self.set_queue_visible(not self.queue_visible)),
                          ("F11", self.toggle_fullscreen), ("Ctrl+O", self.open_dialog), ("Ctrl+M", self.show_mini), ("Ctrl+E", self.open_equalizer), ("Ctrl+T", self.toggle_lyrics), ("Ctrl+I", self.toggle_info), ("Ctrl+Shift+V", self.cycle_vis_style), ("Ctrl+Alt+T", lambda: self.set_on_top(not self.on_top, notify=True)),
                          ("Ctrl+P", self.toggle_play), ("Ctrl+Right", self.next_track),
                          ("Ctrl+Left", self.prev_track), ("Ctrl+F", self.search.setFocus),
                          ("Alt+Left", self.go_back), ("Alt+Right", self.go_forward),
                          (Qt.Key_MediaPlay, self.toggle_play), (Qt.Key_MediaTogglePlayPause, self.toggle_play),
                          (Qt.Key_MediaNext, self.next_track), (Qt.Key_MediaPrevious, self.prev_track),
                          (Qt.Key_MediaStop, self.stop),
                          ("Ctrl+PgDown", lambda: self.step_chapter(1)), ("Ctrl+PgUp", lambda: self.step_chapter(-1)),
                          ("F5", self.update_library)):
            QShortcut(QKeySequence(seq), self, slot)

    def set_cmdbar_visible(self, on):
        d = dict(self.theme_dict); d["cmdbar"] = bool(on)
        self.apply_theme(d)
        self.save_theme(d)

    def _apply_cmdbar(self):
        on = bool(self.theme_dict.get("cmdbar", True))
        if not (self.np_mode or self._fs):
            self.cmdbar.setVisible(on)
        self.top_queue.setVisible(not on); self.top_gear.setVisible(not on); self.top_menu.setVisible(not on)
        # Fortschrittsbalken und Abbrechen dorthin, wo man sie sieht
        box = self._cmd_prog if on else self._top_prog
        if self.progress.parentWidget() is not box:
            for wdg in (self.progress, self.btn_cancel):
                box.layout().addWidget(wdg)
        self._top_status_update(self.count_label.text(), getattr(self, "_status_is_msg", False))

    def _top_status_update(self, text, is_msg):
        """Titelleiste: nur Meldungen (Fehler, Einlesen, Online-Suche) – und nur bei ausgeblendeter Befehlsleiste."""
        self._status_is_msg = is_msg
        if not hasattr(self, "top_status"):
            return
        show = is_msg and bool(text) and not bool(self.theme_dict.get("cmdbar", True))
        if show:
            fm = self.top_status.fontMetrics()
            self.top_status.setText(fm.elidedText(text, Qt.ElideRight, self.top_status.maximumWidth()))
            self.top_status.setToolTip(text if fm.horizontalAdvance(text) > self.top_status.maximumWidth() else "")
        self.top_status.setVisible(show)

    def set_queue_visible(self, on):
        """Wiedergabeliste rechts ein-/ausblenden (wird gemerkt)."""
        self.queue_visible = bool(on)
        self.settings.setValue("layout/queue", self.queue_visible)
        self.btn_queue.setChecked(self.queue_visible)
        self.top_queue.setChecked(self.queue_visible)
        if not self.np_mode:
            self.qpanel.setVisible(self.queue_visible)

    def reset_panel_sizes(self):
        """Doppelklick auf einen Teiler: Standardbreiten wiederherstellen."""
        total = sum(self.split.sizes())
        self.split.setSizes([215, max(320, total - 215 - 280), 280])
        self.settings.setValue("layout/splitter", self.split.saveState())

    def _save_header_later(self):
        self._hdr_timer.start()

    def _build_controls(self):
        bar = QFrame(); bar.setObjectName("controls"); bar.setFixedHeight(82)
        v = QVBoxLayout(bar); v.setContentsMargins(14, 6, 14, 6); v.setSpacing(2)
        seekrow = QHBoxLayout(); seekrow.setSpacing(10)
        self.seek = JumpSlider(Qt.Horizontal); self.seek.setObjectName("seek"); self.seek.setRange(0, 0)
        self.seek.seeked.connect(self._user_seek)
        self.seek.sliderMoved.connect(lambda v: self._update_time(v))
        seekrow.addWidget(self.seek, 1)
        v.addLayout(seekrow)

        row = QHBoxLayout(); row.setSpacing(4)
        info = QHBoxLayout(); info.setSpacing(10)
        self.np_cover = QLabel(); self.np_cover.setFixedSize(42, 42)
        tv = QVBoxLayout(); tv.setSpacing(0)
        self.np_title = QLabel(tr_("Keine Wiedergabe")); self.np_title.setObjectName("npTitle")
        self.np_artist = QLabel(""); self.np_artist.setObjectName("dim")
        for _l in (self.np_title, self.np_artist):        # Titel aus Dateien nie als HTML deuten
            _l.setTextFormat(Qt.PlainText)
        tv.addStretch(); tv.addWidget(self.np_title); tv.addWidget(self.np_artist); tv.addStretch()
        self.np_wave = WaveView(64, 42); self.np_wave.clicked.connect(self._toggle_vis)
        self.np_cover.setCursor(Qt.PointingHandCursor); self.np_cover.setToolTip(tr_("Klicken: Cover / Waveform"))
        self.np_cover.mousePressEvent = lambda e: e.button() == Qt.LeftButton and self._toggle_vis()
        info.addWidget(self.np_cover); info.addWidget(self.np_wave); info.addLayout(tv)
        self._vis_mode = self.settings.value("ui/vis_mode", "auto")     # auto | cover | wave
        self._vis_timer = QTimer(self, interval=40); self._vis_timer.timeout.connect(self._vis_tick)
        self._bvis_timer = QTimer(self, interval=33); self._bvis_timer.timeout.connect(self._bvis_tick)
        infow = QWidget(); infow.setLayout(info); infow.setFixedWidth(320); self._ctl_left = infow
        row.addWidget(infow)
        self._ctl_lpad = QWidget(); self._ctl_lpad.hide(); row.addWidget(self._ctl_lpad)   # kompakt: Gegengewicht
        row.addStretch()

        self.btn_shuffle = self._icon_btn("shuffle", 20, tr_("Zufällige Wiedergabe"), self.toggle_shuffle, True, "ctl")
        self.btn_repeat = QToolButton(); self.btn_repeat.setObjectName("ctl"); self.btn_repeat.setCheckable(True)
        self.btn_repeat.setIconSize(QSize(20, 20)); self.btn_repeat.clicked.connect(self.cycle_repeat)
        self.btn_stop = self._icon_btn("stop", 20, tr_("Beenden"), self.stop, obj="ctl")
        self.btn_prev = self._icon_btn("prev", 22, tr_("Zurück"), self.prev_track, obj="ctl")
        self.btn_play = PlayButton(); self.btn_play.setToolTip(tr_("Wiedergabe / Pause")); self.btn_play.clicked.connect(self.toggle_play)
        self.btn_next = self._icon_btn("next", 22, tr_("Weiter"), self.next_track, obj="ctl")
        self.btn_mute = QToolButton(); self.btn_mute.setObjectName("ctl"); self.btn_mute.setIconSize(QSize(20, 20))
        self.btn_mute.setToolTip(tr_("Stumm")); self.btn_mute.clicked.connect(self.toggle_mute)
        self.vol = JumpSlider(Qt.Horizontal); self.vol.setObjectName("vol"); self.vol.setRange(0, 100); self.vol.setFixedWidth(96)
        self.vol.valueChanged.connect(self._set_volume)
        self.btn_cast = self._icon_btn("cast", 20, tr_("Auf einem Gerät im Heimnetz abspielen (Fernseher, "
                                                      "AV-Receiver, Lautsprecher)"), self._cast_menu, obj="ctl")
        if not self.feat("cast"):
            self.btn_cast.hide()
        # Zeitanzeige wie im WMP12: „33:44 / 58:35“ – Klick wechselt auf Restzeit
        self.lbl_time = QToolButton(); self.lbl_time.setObjectName("timeBtn")
        self.lbl_time.setToolTip(tr_("Klicken: verstrichene Zeit / Restzeit / nur Restzeit"))
        self.lbl_time.clicked.connect(self._toggle_remaining)
        # 0 = verstrichen / Länge, 1 = Restzeit / Länge, 2 = nur Restzeit
        self._time_mode = self.settings.value("ui/time_mode", -1, type=int)
        if self._time_mode not in (0, 1, 2):     # Einstellung aus Versionen bis 1.1.7 übernehmen
            self._time_mode = 1 if self.settings.value("ui/time_remaining", False, type=bool) else 0
        self.lbl_time.setText("0:00 / 0:00")
        # feste Breite nach Schrift, damit nichts springt, aber eng an den Knöpfen
        self.lbl_time.setFixedWidth(QFontMetrics(self.lbl_time.font()).horizontalAdvance("00:00 / 00:00") + 10)
        # Mittelgruppe: Zeit | Knöpfe | Lautstärke – als kompakter Block mittig
        ctr = QWidget(); self._ctl_center = ctr
        cl = QHBoxLayout(ctr); cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(4)

        def box(widgets, margins=(0, 0, 0, 0)):
            """Gruppe, die sich im kompakten „Wird gespielt“-Fenster als Ganzes ausblenden lässt – die Knöpfe
            selbst behalten ihre eigene Sichtbarkeit (z. B. Streamen unter „Funktionen“ ausgeschaltet)."""
            b = QWidget(); bl = QHBoxLayout(b); bl.setContentsMargins(*margins); bl.setSpacing(4)
            for w in widgets:
                bl.addWidget(w)
            return b
        self._cbox_time = box([self.lbl_time], (0, 0, 2, 0))
        self._cbox_sr = box([self.btn_shuffle, self.btn_repeat], (0, 0, 12, 0))
        self._cbox_stop = box([self.btn_stop])
        self._cbox_vol = box([self.vol])
        self._cbox_mute = box([self.btn_mute, self._cbox_vol], (12, 0, 0, 0))
        self._cbox_cast = box([self.btn_cast], (4, 0, 0, 0))
        cl.addWidget(self._cbox_time); cl.addWidget(self._cbox_sr); cl.addWidget(self._cbox_stop)
        for w in (self.btn_prev, self.btn_play, self.btn_next):
            cl.addWidget(w)
        cl.addWidget(self._cbox_mute); cl.addWidget(self._cbox_cast)
        # Gegengewicht: Knöpfe + Lautstärke sind rechts breiter als Zeit + Zufall/Wiederholen links
        self._ctl_pad = QWidget(); self._ctl_pad.setFixedWidth(0); cl.addWidget(self._ctl_pad)
        row.addWidget(ctr)
        row.addStretch()
        rightw = QWidget(); rightw.setFixedWidth(320); self._ctl_right = rightw
        rl = QHBoxLayout(rightw); rl.setContentsMargins(0, 0, 0, 0); rl.setSpacing(2); rl.addStretch()
        self.btn_tracks = QToolButton(); self.btn_tracks.setObjectName("ctl"); self.btn_tracks.setText(tr_("Spuren"))
        self.btn_tracks.setPopupMode(QToolButton.InstantPopup); self.btn_tracks.setToolTip(tr_("Tonspur und Untertitel"))
        self.btn_tracks.hide()
        self.btn_mode = QToolButton(); self.btn_mode.setObjectName("ctl"); self.btn_mode.setIconSize(QSize(18, 18))
        self.btn_mode.clicked.connect(self.toggle_np_mode)
        self.btn_mini = self._icon_btn("mini", 18, tr_("Mini-Player (Strg+M)"), self.show_mini, obj="ctl")
        self.btn_eq = self._icon_btn("eq", 18, tr_("Equalizer (Strg+E)"), self.open_equalizer, obj="ctl")
        self.btn_lyrics = self._icon_btn("lyrics", 18, tr_("Songtext (Strg+T)"), self.toggle_lyrics, True, "ctl")
        self.btn_lyrics.setChecked(self.lyrics_on)
        self.btn_info = self._icon_btn("artistinfo", 18, tr_("Infos zum Interpreten (Strg+I)"), self.toggle_info, True, "ctl")
        self.btn_info.setChecked(self.info_on)
        if not self.feat("lyrics"):
            self.btn_lyrics.hide()
        if not self.feat("artistinfo"):
            self.btn_info.hide()
        self.btn_sleep = QToolButton(); self.btn_sleep.setObjectName("ctl")
        self.btn_sleep.setIcon(make_icon("moon", 16)); self.btn_sleep.setIconSize(QSize(16, 16))
        self.btn_sleep.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.btn_sleep.setPopupMode(QToolButton.InstantPopup)
        self.btn_sleep.setMenu(self.build_sleep_menu(self.btn_sleep))
        self.btn_sleep.hide()
        rl.addWidget(self.btn_sleep)
        self.btn_speed = QToolButton(); self.btn_speed.setObjectName("ctl")
        self.btn_speed.setPopupMode(QToolButton.InstantPopup)
        self.btn_speed.setMenu(self.build_speed_menu(self.btn_speed))
        self.btn_speed.hide()
        rl.addWidget(self.btn_speed)
        rl.addWidget(self.btn_tracks); rl.addWidget(self.btn_info); rl.addWidget(self.btn_lyrics); rl.addWidget(self.btn_eq); rl.addWidget(self.btn_mini)
        # alles rechts außer dem Moduswechsel als Gruppe – im kompakten Fenster ausgeblendet
        extras = QWidget(); el = QHBoxLayout(extras); el.setContentsMargins(0, 0, 0, 0); el.setSpacing(2)
        while rl.count():
            it = rl.takeAt(0)
            if it.widget() is not None:
                el.addWidget(it.widget())
            else:
                el.addStretch()
        self._ctl_extras = extras
        self._ctl_level = 0
        rl.addWidget(extras); rl.addWidget(self.btn_mode)
        row.addWidget(rightw)
        v.addLayout(row)
        bar.installEventFilter(self)
        return bar

    # Breitengrenzen der Steuerleiste im „Wird gespielt“-Fenster (wie im WMP12: je schmaler, desto weniger)
    CTL_COMPACT = (860, 560, 400)

    def _compact_level(self):
        if self._fs:
            return 0
        w = self.controls.width()
        return sum(w < x for x in self.CTL_COMPACT)

    def _layout_controls(self):
        """Seitenbereiche gleich breit halten (schrumpfen bei kleinen Fenstern), Play-Button exakt mittig.
        Im „Wird gespielt“-Modus bei schmalem Fenster schrittweise kompakter: erst Titel/Cover links und die
        Extras rechts weg, dann Zeit, Zufall/Wiederholen, Lautstärkeregler und Streamen, zuletzt Beenden."""
        c = self.controls
        if not hasattr(self, "_ctl_center"):
            return
        lvl = self._compact_level()
        if lvl != getattr(self, "_ctl_level", 0):
            self._ctl_level = lvl
            self._ctl_left.setVisible(lvl == 0); self._ctl_extras.setVisible(lvl == 0)
            self._ctl_lpad.setVisible(lvl > 0)
            for b in (self._cbox_time, self._cbox_sr, self._cbox_vol, self._cbox_cast):
                b.setVisible(lvl < 2)
            self._cbox_stop.setVisible(lvl < 3)
        if lvl:
            side = self.btn_mode.sizeHint().width() + 4
            for w in (self._ctl_lpad, self._ctl_right):
                if w.width() != side:
                    w.setFixedWidth(side)
            return
        cw = self._ctl_center.layout().sizeHint().width()
        side = int(max(150, min(320, (c.width() - 28 - cw) / 2 - 6)))
        if self._ctl_left.width() != side or self._ctl_right.width() != side:
            self._ctl_left.setFixedWidth(side); self._ctl_right.setFixedWidth(side)

    def _video_crash_guard(self):
        """Ist NeoNote beim letzten Start eines Videos über mpv abgestürzt? Dann eine Stufe sicherer:
        erst ohne Hardware-Decodierung, beim nächsten Mal über Qt Multimedia."""
        st = self.settings
        guard = st.value("video/guard", "")
        if not guard:
            return
        st.remove("video/guard")
        if guard == "hw":
            st.setValue("video/hwdec", "off")
            msg = tr_("Beim letzten Video ist NeoNote abgestürzt. Videos werden jetzt ohne Hardwarebeschleunigung "
                      "decodiert (Einstellungen ▸ Video).")
        else:
            st.setValue("video/mpv", False)
            msg = tr_("Beim letzten Video ist NeoNote abgestürzt. Videos laufen jetzt wieder über Qt Multimedia "
                      "(Einstellungen ▸ Video).")
        crash_note(f"Absturzschutz: {guard} → zurückgeschaltet")
        QTimer.singleShot(2500, lambda: self.flash(msg, 15000))

    def _build_player(self):
        self._video_crash_guard()
        use_mpv = self.settings.value("audio/mpv", True, type=bool) and mpv_available()
        self.player = Engine(self, use_mpv)
        self.audio = self.player.audio
        self.player.setVideoSink(self.video.sink)
        self.player.video_widget = self.video.gl
        self.player.video_mpv = use_mpv and self.settings.value("video/mpv", True, type=bool)
        self.player.video_hwdec = "no" if SAFE_MODE else mpv_hwdec(self.settings.value("video/hwdec", "auto"))
        self.player.surround = self.settings.value("video/surround", False, type=bool)
        self.player.video_quality = "standard" if SAFE_MODE else self.settings.value("video/quality", "standard")
        crash_note(f"mpv: Musik {'ja' if self.player.mp else 'nein'}, Videos "
                   f"{'ja' if self.player.video_mpv else 'nein (Einstellungen ▸ Video)'}, hwdec={self.player.video_hwdec}")
        self.player.video_needed.connect(self._video_needed)
        self.player.advanced.connect(self._gapless_advanced)
        self._next_entry = None
        self.apply_audio_settings()
        self.apply_output_settings()
        self.player.hasVideoChanged.connect(self._has_video_changed)
        self.player.metaDataChanged.connect(self._meta_changed)
        self.player.tracksChanged.connect(self._tracks_changed)
        self._update_mode_btn()
        self.player.positionChanged.connect(self._pos_changed)
        self.player.durationChanged.connect(self._dur_changed)
        self.player.playbackStateChanged.connect(self._state_changed)
        self.sleep_guard = SleepGuard()
        self.player.hasVideoChanged.connect(self.update_sleep_guard)
        self.player.mediaStatusChanged.connect(self._status_changed)
        self.player.errorOccurred.connect(lambda _e, msg: self._play_error(msg))
        self.vol.setValue(self.settings.value("volume", 70, type=int))
        self._set_volume(self.vol.value())
        self.btn_shuffle.setChecked(self.shuffle)
        self._update_repeat_btn()
        self._update_vis()

    def flash(self, msg, ms=6000, err=False):
        hold = getattr(self, "_err_until", 0) - time.monotonic()
        if not err and hold > 0:                       # Fehlermeldung steht noch: andere Meldung danach zeigen
            QTimer.singleShot(int(hold * 1000) + 50, lambda: self.flash(msg, ms))
            return
        self.count_label.setTextFormat(Qt.PlainText)
        self.count_label.show_msg(msg)
        self._flash_err = err
        self._err_until = time.monotonic() + ms / 1000 - 0.05 if err else 0
        QTimer.singleShot(ms, self._update_count)

    def _play_error(self, msg):
        t = self.cur["t"] if self.cur else None
        if t and t.get("stream"):
            self.flash(tr_("Sender „{0}“ konnte nicht abgespielt werden – Adresse prüfen oder später "
                           "erneut versuchen.").format(t.get("title") or t.get("path")), 10000, err=True)
        else:
            self.flash(tr_("Wiedergabefehler: {0}").format(msg), 10000, err=True)

    # ── Navigation ────────────────────────────────────────────────────────
    def _remember_scroll(self):
        """Scrollposition der aktuellen Ansicht merken – damit „Zurück“ wieder an dieselbe Stelle führt."""
        if not getattr(self, "history", None) or self.hpos < 0 or self.np_mode:
            return
        w = self.stack.currentWidget()
        if w is self.tracks or w is self.grid:
            self._scroll_pos[self.hpos] = (self.history[self.hpos], w.verticalScrollBar().value())

    # ── Verlauf für Zurück/Vor über einen Neustart hinweg ─────────────────
    HISTORY_KEEP = 50

    @staticmethod
    def _history_ok(st):
        return isinstance(st, str) and st and not st.startswith(("search", "np", "playing"))

    def _save_history(self):
        try:
            self._remember_scroll()
            keep = [(i, st) for i, st in enumerate(self.history) if self._history_ok(st)]
            if not keep:
                self.settings.remove("session/history")
                return
            pos = max([n for n, (i, _st) in enumerate(keep) if i <= self.hpos] or [0])
            start = max(0, min(pos, len(keep) - self.HISTORY_KEEP))
            keep = keep[start:start + self.HISTORY_KEEP]
            pos -= start
            scroll = {str(n): self._scroll_pos[i][1] for n, (i, st) in enumerate(keep)
                      if i in self._scroll_pos and self._scroll_pos[i][0] == st}
            self.settings.setValue("session/history", json.dumps(
                {"h": [st for _i, st in keep], "pos": pos, "scroll": scroll}))
        except Exception:
            pass

    def _restore_history(self, last):
        """Verlauf vom letzten Mal laden und die damalige Ansicht öffnen. False, wenn es keinen gibt."""
        try:
            d = json.loads(self.settings.value("session/history", "") or "{}")
            hist = [st for st in d.get("h", []) if self._history_ok(st)]
            pos = int(d.get("pos", len(hist) - 1))
        except (ValueError, TypeError, AttributeError):
            return False
        if not hist or not (0 <= pos < len(hist)) or hist[pos] != last:
            return False
        self.history, self.hpos = hist, pos
        self._scroll_pos = {int(k): (hist[int(k)], int(v)) for k, v in d.get("scroll", {}).items()
                            if str(k).isdigit() and int(k) < len(hist)}
        self.navigate(hist[pos], push=False)
        return True

    def _restore_scroll(self, came_from):
        saved = self._scroll_pos.get(self.hpos)
        w = self.stack.currentWidget()
        if w is self.grid and came_from:
            # den eben geöffneten Interpreten / das Album wieder markieren, wie im WMP12
            key = came_from.split(":", 1)[1] if ":" in came_from and not came_from.startswith("jf:") else \
                (came_from.split(":", 2)[2] if came_from.count(":") >= 2 else None)
            if key:
                for r in range(self.grid_model.rowCount()):
                    it = self.grid_model.item(r)
                    if it.data(ROLE_KEY) == key:
                        self.grid.selectionModel().setCurrentIndex(
                            it.index(), QItemSelectionModel.ClearAndSelect)
                        break
        if not saved or saved[0] != self.state or w not in (self.tracks, self.grid):
            return
        val = saved[1]

        def apply():
            sb = w.verticalScrollBar()
            sb.setValue(min(val, sb.maximum()))
        if w is self.grid:
            self.grid.doItemsLayout()          # Kachel-Layout sofort, sonst ist die Liste noch „leer“
        apply()
        QTimer.singleShot(0, apply)

    def navigate(self, state, push=True):
        if state == "playing":
            self.enter_np_mode()
            return
        if state in ("artists", "albums", "songs", "genres", "folders") or state.startswith(("artist:", "album:", "folder:")):
            QTimer.singleShot(0, lambda: self.net_check("Bibliothek geöffnet"))
        came_from = self.state if not push else None
        if push:
            self._remember_scroll()
        if self.np_mode:
            self.exit_np_mode()
        if push:
            self.history = self.history[:self.hpos + 1]
            self._scroll_pos = {k: v for k, v in self._scroll_pos.items() if k <= self.hpos}
            if not self.history or self.history[-1] != state:
                self.history.append(state)
            self.hpos = len(self.history) - 1
        self.state = state
        if self.search.text():
            self.search.blockSignals(True); self.search.clear(); self.search.blockSignals(False)
        self.render()
        if not push and self._scroll_pos.get(self.hpos):
            self._restore_scroll(came_from)
        elif self.stack.currentWidget() is self.tracks:
            self.tracks.scrollToTop()
        else:
            self.grid.scrollToTop()
            if not push:
                self._restore_scroll(came_from)

    def go_back(self):
        if self.hpos > 0:
            self._remember_scroll()
            self.hpos -= 1
            self.navigate(self.history[self.hpos], push=False)

    def go_forward(self):
        if self.hpos < len(self.history) - 1:
            self._remember_scroll()
            self.hpos += 1
            self.navigate(self.history[self.hpos], push=False)

    def _nav_clicked(self, item, _col):
        st = item.data(0, Qt.UserRole)
        kind = item.data(0, NAV_KIND)
        if kind in ("sep", None) and not st:
            return
        if st == "queue":
            if self.qpanel.isHidden():
                self.set_queue_visible(True)
            self.qlist.setFocus()
        elif st == "playlists":
            if not self.playlist_names():
                self.new_playlist()
        elif st == "autohead":
            return
        elif st == "jellyfin":
            if self.jf:
                self.navigate("jf:artists")
            else:
                self.open_settings(SettingsDialog.TAB_JF)
        elif st == "jf:connect":
            self.open_settings(SettingsDialog.TAB_JF)
        else:
            self.navigate(st)

    def _render_crumbs(self):
        st = self.state
        parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Musik"), "artists")]
        if st.startswith("jf:"):
            sub = st[3:]
            parts = [("Jellyfin", "jf:artists")]
            if sub in VIEW_NAMES:
                parts.append((VIEW_NAMES[sub], None))
            elif sub.startswith("artist:"):
                parts += [(tr_("Interpret"), "jf:artists"), (sub[7:], None)]
            elif sub.startswith("genre:"):
                parts += [(tr_("Genre"), "jf:genres"), (sub[6:], None)]
            elif sub.startswith("year:"):
                parts += [(tr_("Jahr"), None), (sub[5:], None)]
            elif sub.startswith("album:"):
                a = self.jf_lib.albums.get(sub[6:])
                parts += [(tr_("Album"), "jf:albums"), (a["title"] if a else "?", None)]
            elif sub.startswith("playlist:"):
                pl = next((p for p in self.jf_lib.playlists if p["id"] == sub[9:]), None)
                parts += [(tr_("Wiedergabelisten"), None), (pl["name"] if pl else "?", None)]
            st = "\x00"
        if st == "\x00":
            pass
        elif st == "playing":
            parts = [(tr_("Wird gespielt"), None)]
        elif st in VIEW_NAMES:
            parts.append((VIEW_NAMES[st], None))
        elif st.startswith("artist:"):
            parts += [(tr_("Interpret"), "artists"), (st[7:], None)]
        elif st.startswith("genre:"):
            parts += [(tr_("Genre"), "genres"), (st[6:], None)]
        elif st.startswith("year:"):
            parts += [(tr_("Jahr"), None), (st[5:], None)]
        elif st.startswith("playlist:"):
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Wiedergabelisten"), None), (st[9:], None)]
        elif st.startswith("smart:"):
            pl = self._smart(st[6:])
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Wiedergabelisten"), None),
                     (pl.get("name", "?") if pl else "?", None)]
        elif st == "auto:recent":
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Zuletzt gespielt"), None)]
        elif st.startswith("auto:"):
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Automatische Listen"), None),
                     (AUTO_LISTS.get(st[5:], "?"), None)]
        elif st == "radio":
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Internetradio"), None)]
        elif st == "check":
            parts = [(tr_("Medienbibliothek"), "artists"), (tr_("Bibliothek prüfen"), None)]
        elif st.startswith("album:"):
            a = self.lib.albums.get(st[6:])
            parts += [(tr_("Album"), "albums"), (a["title"] if a else "?", None)]
        elif st.startswith(("folder:", "folderfiles:")):
            path = st.split(":", 1)[1]
            parts.append((tr_("Ordner"), "folders"))
            chain = self.folder_chain(path)
            for i, d in enumerate(chain):
                last = i == len(chain) - 1 and st.startswith("folder:")
                parts.append((self.folder_name(d), None if last else "folder:" + d))
            if st.startswith("folderfiles:"):
                parts.append((tr_("Titel in diesem Ordner"), None))
        out = []
        for text, link in parts:
            t = html.escape(text)
            if link:
                out.append(f'<a href="{html.escape(link, quote=True)}" style="color:{T.fg.name()};'
                           f'text-decoration:none">{t}</a>')
            else:
                out.append(f'<span style="color:{T.fg.name()}">{t}</span>')
        self.crumb.setText(f'<span style="color:{T.dim.name()}">&nbsp;&nbsp;›&nbsp;&nbsp;</span>'.join(out))

    def render(self):
        st = self.state
        # Jellyfin-Ansichten heißen „jf:…“ und zeigen die zweite Bibliothek mit denselben Ansichten
        self._src = "jf" if st.startswith("jf:") else "local"
        q = search_words(self.search.text())          # Liste der Suchwörter (leer = keine Suche)
        self._render_crumbs()
        self.btn_back.setEnabled(self.hpos > 0)
        self.btn_fwd.setEnabled(self.hpos < len(self.history) - 1)
        pre = "jf:" if self._src == "jf" else ""
        if pre:
            st = st[3:]
        base = st.split(":")[0]
        nk = {"artist": "artists", "genre": "genres", "album": "albums", "year": "albums",
              "folder": "folders", "folderfiles": "folders"}.get(base, base)
        if st.startswith(("playlist:", "auto:", "smart:")):
            nk = st
        nk = pre + nk
        if nk in self.nav_items:
            self.nav.setCurrentItem(self.nav_items[nk])
        if pre and st.startswith("playlist:"):
            pl = next((p for p in self.jf_lib.playlists if p["id"] == st[9:]), None)
            byid = self.jf_lib.by_id()
            tracks = [byid[i] for i in (pl["items"] if pl else []) if i in byid]
            if q:
                tracks = [t for t in tracks if track_matches(t, q)]
            if self.sort_col is not None:
                tracks = self._sorted(tracks)
            self.track_model.set_flat(tracks)
            self._update_sort_indicator()
            self.stack.setCurrentWidget(self.tracks)
            self._update_count()
            return
        if pre and not self.jf_lib.tracks:
            self.empty.setText(tr_("Die Jellyfin-Bibliothek wird geladen …") if self.jf else
                               tr_("Noch kein Jellyfin-Server verbunden.\n\nEinstellungen ▸ Jellyfin"))
            self.stack.setCurrentWidget(self.empty)
            self.count_label.setText("")
            return

        if st == "check":
            self.stack.setCurrentWidget(self.check)
            if self.check.res is None:
                self.check.run()
            self.count_label.setText("")
            return

        if st == "radio":
            self.radio.reload()
            self.stack.setCurrentWidget(self.radio)
            self.count_label.setText(tr_("{0} Sender").format(self.radio.count()))
            return

        if st.startswith("smart:"):
            pl = self._smart(st[6:])
            tracks = self.smart_list_tracks(st[6:])
            if q:
                tracks = [t for t in tracks if track_matches(t, q)]
            if self.sort_col is not None:
                tracks = self._sorted(tracks)
            if not tracks and not q:
                self.empty.setText(tr_("Zu den Regeln von „{0}“ passt gerade kein Titel. Rechtsklick in der "
                                       "Navigation ▸ „Regeln bearbeiten…“").format(pl.get("name", "") if pl else ""))
                self.stack.setCurrentWidget(self.empty)
                self.count_label.setText(tr_("0 Titel"))
                return
            self.track_model.set_flat(tracks)
            self._update_sort_indicator()
            self.stack.setCurrentWidget(self.tracks)
            self._update_count()
            return

        if st.startswith("auto:"):
            tracks = self.auto_tracks(st[5:])
            if q:
                tracks = [t for t in tracks if track_matches(t, q)]
            if self.sort_col is not None:
                tracks = self._sorted(tracks)
            if not tracks and not q:
                self.empty.setText({
                    "recent": tr_("Hier erscheinen die Titel, die du zuletzt gehört hast."),
                    "favs": tr_("Hier erscheinen alle Titel, die du mit 4 oder 5 Sternen bewertet hast."),
                    "top": tr_("Hier erscheinen deine meistgespielten Titel."),
                    "new": tr_("Hier erscheinen die zuletzt hinzugefügten Titel.")}.get(st[5:], ""))
                self.stack.setCurrentWidget(self.empty)
                self.count_label.setText(tr_("0 Titel"))
                return
            self.track_model.set_flat(tracks)
            self._update_sort_indicator()
            self.stack.setCurrentWidget(self.tracks)
            self._update_count()
            return

        if st.startswith("playlist:"):
            tracks = self.playlist_tracks(st[9:])
            orig = list(range(len(tracks)))
            pairs = list(zip(orig, tracks))
            if q:
                pairs = [(i, t) for i, t in pairs if track_matches(t, q)]
            if self.sort_col is not None:
                key = self._sort_key(COLUMNS[self.sort_col][0])
                pairs.sort(key=lambda it: key(it[1]), reverse=self.sort_desc)
            self.track_model.set_flat([t for _i, t in pairs], [i for i, _t in pairs])
            self._update_sort_indicator()
            self.stack.setCurrentWidget(self.tracks)
            self._update_count()
            return

        if not self.lib.tracks:
            self.empty.setText(
                tr_("Die Bibliothek ist leer.\n\nÜber „Organisieren ▸ Musikordner hinzufügen…“ kannst du deine Musik einbinden.")
                if not self.folders() else tr_("Bibliothek wird eingelesen …") if self.scanner else
                tr_("In den Musikordnern wurden keine Audiodateien gefunden."))
            self.stack.setCurrentWidget(self.empty)
            self.count_label.setText("")
            return

        if st == "folders" or st.startswith("folder:"):
            self._render_folders(st, q)
            return
        if st.startswith("folderfiles:"):
            albums = self.folder_albums(self.folder_index()["direct"].get(st[12:], []))
        elif st == "songs":
            albums = list(self.lib.albums.values())
        elif st.startswith("artist:"):
            albums = sorted((a for a in self.lib.albums.values() if a["artist"] == st[7:]),
                            key=lambda a: (a["year"] or "9999", a["title"].lower()))
        elif st.startswith("album:"):
            a = self.lib.albums.get(st[6:])
            albums = [a] if a else []
        elif q:
            # Suche in den Kachel-Ansichten (Interpret, Album, Genre, Jahr): die passenden Titel zeigen –
            # sonst fände die Suche dort nur Namen von Interpreten und Alben, aber keine Songs
            if st.startswith("genre:"):
                albums = [a for a in self.lib.albums.values() if a["genre"] == st[6:]]
            elif st.startswith("year:"):
                albums = [a for a in self.lib.albums.values() if a["year"] == st[5:]]
            else:
                albums = sorted(self.lib.albums.values(), key=lambda a: (a["artist"].lower(), a["year"] or "9999",
                                                                          a["title"].lower()))
        else:
            self._render_grid(st, q)
            return
        groups = []
        for a in albums:
            tl = a["tracks"]
            if q:
                tl = [t for t in tl if track_matches(t, q)]
            if tl:
                groups.append((a, tl))
        if q and not groups:
            self._no_hits()
            return
        if self.sort_col is not None:
            self.track_model.set_flat(self._sorted([t for _a, tl in groups for t in tl]))
        else:
            ci = next(i for i, c in enumerate(COLUMNS) if c[0] == "cover")
            self.track_model.block_h = album_block(self.tracks.header().sectionSize(ci))[2]
            self.track_model.set_groups(groups)
            self.tracks.apply_spans()
        self._update_sort_indicator()
        self.stack.setCurrentWidget(self.tracks)
        self._update_count()

    def _no_hits(self):
        self.empty.setText(tr_("Keine Treffer für „{0}“").format(self.search.text().strip()))
        self.stack.setCurrentWidget(self.empty)
        self.count_label.setText(tr_("0 Titel"))

    def _update_count(self):
        if self.scanner or getattr(self, "_err_until", 0) > time.monotonic():   # Fehlermeldung bleibt ihre Zeit stehen
            return
        if self.batch:                                 # Online-Suche läuft: ihren Stand zeigen, nicht die Zählung
            self.count_label.setTextFormat(Qt.PlainText)
            self.count_label.show_msg(getattr(self, "_batch_text", ""))
            return
        if self.stack.currentWidget() is self.tracks:
            tl = self.track_model.tracks
            self.count_label.setText(tr_("{0} Titel  ·  {1}").format(len(tl), fmt_time(sum(t['length'] for t in tl))))
        elif self.stack.currentWidget() is self.grid:
            if self.state == "folders" or self.state.startswith("folder:"):
                self.count_label.setText(tr_("{0} Ordner").format(getattr(self, "_grid_count", 0)))
                return
            noun = {"artists": tr_("Interpreten@n"), "genres": tr_("Genres@n")}.get(self.state.replace("jf:", "", 1), tr_("Alben@n"))
            self.count_label.setText(f"{getattr(self, '_grid_count', 0)} {noun}")
        elif self.state == "radio":
            self.count_label.setText(tr_("{0} Sender").format(len(self.radio.stations())))
        else:                                          # Jellyfin-Start usw.: keine Zählung, alte Meldung weg
            self.count_label.setText("")

    @staticmethod
    def _fmt_duration(sec):
        if sec < 3600:
            m = max(1, round(sec / 60))
            return tr_("{0} Minute").format(m) if m == 1 else tr_("{0} Minuten").format(m)
        return tr_("{0} Stunden").format(f"{sec / 3600:.1f}".replace(".", "," if LANG == "de" else "."))

    def _avg_rating(self, tracks):
        rs = [self.stats.rating(t["path"]) for t in tracks]
        rs = [r for r in rs if r]
        return sum(rs) / len(rs) if rs else 0

    # ── Ordneransicht ─────────────────────────────────────────────────────
    def folder_index(self):
        """Ordnerbaum aus den Pfaden der Bibliothek (zwischengespeichert, bis sich die Bibliothek ändert)."""
        tracks = self.local_lib.tracks
        key = (id(tracks), len(tracks))
        cache = getattr(self, "_folder_cache", None)
        if cache and cache["key"] == key:
            return cache
        roots = [r for r in self.folders() if r]
        rootset = {os.path.normcase(os.path.normpath(r)) for r in roots}
        direct, children, agg = defaultdict(list), defaultdict(set), {}
        top = []
        for t in tracks:
            if t.get("remote") or t.get("stream"):
                continue
            d = os.path.dirname(t["path"])
            direct[d].append(t)
            cur = d
            while True:
                a = agg.get(cur)
                if a is None:
                    a = agg[cur] = {"n": 0, "len": 0.0, "covers": []}
                a["n"] += 1; a["len"] += t.get("length") or 0
                if len(a["covers"]) < 5 and t.get("cover") and t["cover"] not in a["covers"]:
                    a["covers"].append(t["cover"])
                parent = os.path.dirname(cur)
                if os.path.normcase(os.path.normpath(cur)) in rootset or not parent or parent == cur:
                    if cur not in top:
                        top.append(cur)
                    break
                children[parent].add(cur)
                cur = parent
        self._folder_cache = {"key": key, "direct": direct, "children": children, "agg": agg, "top": top}
        return self._folder_cache

    @staticmethod
    def folder_name(d):
        n = os.path.basename(d.rstrip("/\\"))
        return n or d

    def folder_chain(self, path):
        """Ordner von der Wurzel (Musikordner) bis path – für die Brotkrumen."""
        top = set(self.folder_index()["top"])
        chain, cur = [path], path
        while cur not in top:
            parent = os.path.dirname(cur)
            if not parent or parent == cur:
                break
            chain.append(parent); cur = parent
        return list(reversed(chain))

    def folder_tracks(self, path):
        idx = self.folder_index()
        out, stack = [], [path]
        while stack:
            d = stack.pop()
            out += sorted(idx["direct"].get(d, []), key=lambda t: (t.get("disc") or 1, t.get("track") or 0, t["path"]))
            stack += sorted(idx["children"].get(d, ()), reverse=True)
        return out

    def folder_albums(self, tracks):
        """Titel eines Ordners als Albumgruppen (für die Titelliste mit Albumcover-Blöcken)."""
        groups = OrderedDict()
        for t in sorted(tracks, key=lambda t: (t.get("album", ""), t.get("disc") or 1, t.get("track") or 0, t["path"])):
            groups.setdefault(t.get("cover") or t.get("album", ""), []).append(t)
        out = []
        for key, tl in groups.items():
            a = self.lib.albums.get(key)
            if a is not None:
                out.append({**a, "tracks": tl})
            else:
                t0 = tl[0]
                out.append({"key": key, "title": t0.get("album", ""), "artist": t0.get("albumartist") or t0["artist"],
                            "year": t0.get("year", ""), "genre": t0.get("genre", ""), "tracks": tl})
        return out

    def _render_folders(self, st, q):
        idx = self.folder_index()
        path = st[7:] if st.startswith("folder:") else None
        subs = sorted(idx["top"] if path is None else idx["children"].get(path, ()), key=lambda d: self.folder_name(d).lower())
        files = idx["direct"].get(path, []) if path else []
        if q or (path is not None and not subs):               # unterster Ordner oder Suche: gleich die Titelliste
            self.state = st                                    # (Zustand bleibt „folder:“ für Zurück/Vor)
            if q:                                              # Suche: alle Titel unterhalb dieses Ordners
                scope = list(self.lib.tracks) if path is None else self.folder_tracks(path)
                files = [t for t in scope if track_matches(t, q)]
            albums = self.folder_albums(files)
            groups = [(a, [t for t in a["tracks"] if track_matches(t, q)])
                      for a in albums]
            groups = [(a, tl) for a, tl in groups if tl]
            if q and not groups:
                self._no_hits()
                return
            if self.sort_col is not None:
                self.track_model.set_flat(self._sorted([t for _a, tl in groups for t in tl]))
            else:
                ci = next(i for i, c in enumerate(COLUMNS) if c[0] == "cover")
                self.track_model.block_h = album_block(self.tracks.header().sectionSize(ci))[2]
                self.track_model.set_groups(groups)
                self.tracks.apply_spans()
            self._update_sort_indicator()
            self.stack.setCurrentWidget(self.tracks)
            self._update_count()
            return
        self.grid_model.clear()
        seps, tile_size = [], QSize(TILE_W, TILE_H)
        sep_w = max(TILE_W, self.grid.viewport().width() - 2)
        self._grid_seps, self._grid_sep_w = seps, sep_w
        n = 0

        def section(head, items):
            nonlocal n
            items = [x for x in items if not q or text_matches([x[1]], q)]
            if not items:
                return
            sep = QStandardItem(head); sep.setEditable(False)
            sep.setFlags(Qt.ItemIsEnabled); sep.setData("sep", ROLE_KIND)
            sep.setData(QSize(sep_w, 36), Qt.SizeHintRole)
            self.grid_model.appendRow(sep); seps.append(sep)
            for kind, title, lines, covers, key in items:
                it = QStandardItem(title); it.setEditable(False)
                it.setData(tile_size, Qt.SizeHintRole)
                it.setData(kind, ROLE_KIND); it.setData(covers, ROLE_COVERS); it.setData(lines, ROLE_SUB)
                it.setData(key, ROLE_KEY); it.setData(0, ROLE_RATING)
                it.setToolTip(key)
                self.grid_model.appendRow(it)
                n += 1

        def lines_for(a):
            k = a["n"]
            return [tr_("{0} Song").format(k) if k == 1 else tr_("{0} Songs").format(k), self._fmt_duration(a["len"])]
        tiles = []
        for d in subs:
            a = idx["agg"].get(d)
            if a:
                tiles.append(("folder", self.folder_name(d), lines_for(a), a["covers"], d))
        section(tr_("Ordner") if path else tr_("Musikordner"), tiles)
        if files:
            a = {"n": len(files), "len": sum(t.get("length") or 0 for t in files),
                 "covers": list(dict.fromkeys(t["cover"] for t in files if t.get("cover")))[:5]}
            section(tr_("Titel in diesem Ordner"), [("folderfiles", self.folder_name(path), lines_for(a), a["covers"], path)])
        self._grid_count = n
        self.covers.prefetch([k for r in range(self.grid_model.rowCount())
                              for k in (self.grid_model.item(r).data(ROLE_COVERS) or [])[:5]], ART)
        self.stack.setCurrentWidget(self.grid)
        self.count_label.setText(tr_("{0} Ordner").format(len(tiles)) if tiles else "")

    def _render_grid(self, st, q):
        self.grid_model.clear()
        sections = OrderedDict()          # Überschrift -> Kacheln
        if st in ("artists", "genres"):
            field = "artist" if st == "artists" else "genre"
            for name, albums in self.lib.group_albums(field).items():
                albums = sorted(albums, key=lambda a: a["year"] or "0000", reverse=True)
                tracks = [t for a in albums for t in a["tracks"]]
                n = len(tracks)
                songs = tr_("{0} Song").format(n) if n == 1 else tr_("{0} Songs").format(n)
                lines = [songs if len(albums) == 1 else tr_("{0} Alben, {1} Titel").format(len(albums), n),
                         self._fmt_duration(sum(t["length"] for t in tracks))]
                sections.setdefault(index_letter(name), []).append(
                    ("artist" if st == "artists" else "genre", name, lines,
                     [a["key"] for a in albums], name, self._avg_rating(tracks)))
        else:
            if st.startswith("genre:"):
                albums = [a for a in self.lib.albums.values() if a["genre"] == st[6:]]
            elif st.startswith("year:"):
                albums = [a for a in self.lib.albums.values() if a["year"] == st[5:]]
            else:
                albums = list(self.lib.albums.values())
            for a in albums:
                yl = a["year"] or tr_("Unbekanntes Jahr")
                if a.get("edition"):                       # getrennte Ausgaben (FLAC/MP3) unterscheidbar machen
                    yl = f"{yl} · {a['edition']}"
                lines = [disp(a["artist"]), disp(a["genre"]) or tr_("Unbekanntes Genre"), yl]
                sections.setdefault(a["artist"], []).append(
                    ("album", a["title"], lines, [a["key"]], a["key"], self._avg_rating(a["tracks"])))
        n = 0
        seps, tile_size = [], QSize(TILE_W, TILE_H)
        sep_w = max(TILE_W, self.grid.viewport().width() - 2)
        self._grid_seps, self._grid_sep_w = seps, sep_w
        for head, items in sections.items():
            items = [x for x in items if not q or text_matches([x[1], *x[2]], q)]
            if not items:
                continue
            sep = QStandardItem(head); sep.setEditable(False)
            sep.setFlags(Qt.ItemIsEnabled); sep.setData("sep", ROLE_KIND)
            sep.setData(QSize(sep_w, 36), Qt.SizeHintRole)
            self.grid_model.appendRow(sep)
            seps.append(sep)
            for kind, title, lines, keys, key, rating in items:
                it = QStandardItem(disp(title)); it.setEditable(False)
                it.setData(tile_size, Qt.SizeHintRole)
                it.setData(kind, ROLE_KIND); it.setData(keys, ROLE_COVERS); it.setData(lines, ROLE_SUB)
                it.setData(key, ROLE_KEY); it.setData(rating, ROLE_RATING)
                it.setToolTip(title + "\n" + "\n".join(lines))
                self.grid_model.appendRow(it)
                n += 1
        self._grid_count = n
        # Cover aller Kacheln im Hintergrund vorladen, damit Scrollen nicht auf die Festplatte warten muss
        pre = []
        for r in range(self.grid_model.rowCount()):
            ks = self.grid_model.item(r).data(ROLE_COVERS)
            if ks:
                pre.extend(ks[:5])
        self.covers.prefetch(pre, ART)
        self.stack.setCurrentWidget(self.grid)
        self._update_count()

    # ── Aktionen in den Ansichten ─────────────────────────────────────────
    # ── Interpreten zusammenführen (Kachel auf Kachel ziehen, wie im WMP12) ──
    def can_merge_artists(self):
        return self.state == "artists" and self._src != "jf" and not self.search.text()

    def merge_artists(self, sources, target):
        sources = [x for x in sources if x and x != target and x != VARIOUS]
        if not sources or not target:
            return
        srcset = set(sources)
        tracks = [t for s_ in sources for t in self.tracks_for_item("artist", s_)]
        if not tracks:
            return
        q1, q2 = ("„", "“") if LANG == "de" else ("“", "”")
        names = ", ".join(f"{q1}{disp(x)}{q2}" for x in sources)
        write = self.settings.value("edit/write_files", True, type=bool)
        msg = (tr_("{0} mit „{1}“ zusammenführen?").format(names, disp(target)) + "\n\n" +
               tr_("{0} Titel erscheinen danach bei „{1}“. Interpret bzw. Albuminterpret wird dafür auf „{1}“ gesetzt.")
               .format(len(tracks), disp(target)) + "\n" +
               (tr_("Die Änderung wird in die Musikdateien geschrieben.") if write else
                tr_("Die Änderung wird nur in der Bibliothek gespeichert, die Dateien bleiben unverändert.")))
        if QMessageBox.question(self, tr_("Interpreten zusammenführen"), msg) != QMessageBox.Yes:
            return
        changes = {}
        for t in tracks:
            ch = {}
            if (t.get("albumartist") or "") in srcset and not t.get("aa_auto"):
                ch["albumartist"] = target
            if t.get("artist") in srcset:
                ch["artist"] = target
            if not ch:            # Gruppiert über einen abweichenden Namen (z. B. Groß-/Kleinschreibung)
                ch["albumartist"] = target
            changes[t["path"]] = ch
        self.apply_tag_changes(tracks, changes)
        self.flash(tr_("{0} mit „{1}“ zusammengeführt.").format(names, disp(target)))

    def tracks_for_item(self, kind, key):
        if kind == "folder":
            return self.folder_tracks(key)
        if kind == "folderfiles":
            return [t for a in self.folder_albums(self.folder_index()["direct"].get(key, [])) for t in a["tracks"]]
        if kind == "album":
            a = self.lib.albums.get(key)
            return list(a["tracks"]) if a else []
        field = "artist" if kind == "artist" else "genre"
        albums = sorted((a for a in self.lib.albums.values() if a[field] == key),
                        key=lambda a: (a["year"] or "9999", a["title"].lower()))
        return [t for a in albums for t in a["tracks"]]

    def _grid_activated(self, idx):
        kind, key = idx.data(ROLE_KIND), idx.data(ROLE_KEY)
        if kind == "sep":
            return
        if kind in ("folder", "folderfiles"):
            self.navigate(kind + ":" + key)
            return
        self.navigate(("jf:" if self._src == "jf" else "") + {"artist": "artist:", "genre": "genre:"}.get(kind, "album:") + key)

    def _grid_menu(self, pos):
        idx = self.grid.indexAt(pos)
        if not idx.isValid() or idx.data(ROLE_KIND) == "sep":
            return
        if not self.grid.selectionModel().isSelected(idx):
            self.grid.setCurrentIndex(idx)
        tracks = []
        for i in sorted(self.grid.selectionModel().selectedIndexes(), key=lambda i: i.row()):
            tracks += self.tracks_for_item(i.data(ROLE_KIND), i.data(ROLE_KEY))
        kind, key = idx.data(ROLE_KIND), idx.data(ROLE_KEY)
        album = self.lib.albums.get(key) if kind == "album" else None
        group = None
        if kind in ("artist", "genre"):
            group = [a for a in self.lib.albums.values() if a["artist" if kind == "artist" else "genre"] == key]
        self._track_menu(self.grid, tracks, pos, open_idx=idx, album=album, group=group)

    def _tracks_menu(self, pos):
        idx = self.tracks.indexAt(pos)
        album = self.track_model.rows[idx.row()][1] if idx.isValid() else None
        self._track_menu(self.tracks, self.tracks.selected_tracks(), pos, album=album,
                         info_line=self.tracks.info_line_at(pos))

    def _track_menu(self, view, tracks, pos, open_idx=None, album=None, group=None, info_line=None):
        if not tracks:
            return
        m = QMenu(self)
        m.addAction(make_icon("play", 14), tr_("Wiedergeben"), lambda: self.play_tracks(tracks, 0))
        m.addAction(tr_("Als Nächstes wiedergeben"), lambda: self.add_tracks(tracks, next_up=True))
        self._playlist_menu_into(m, tracks)
        if view is self.tracks:
            idx = self.tracks.currentIndex()
            if idx.isValid() and self.track_model.flags(idx) & Qt.ItemIsEditable:
                m.addAction(tr_("Bearbeiten\tF2"), lambda: self.tracks.edit(idx))
        if not tracks[0].get("remote") and not tracks[0].get("stream"):
            m.addAction(tr_("Auto-DJ ab diesem Titel"), lambda: self.start_autodj(tracks[0]))
            m.addAction(tr_("Dateien umbenennen und einsortieren…"), lambda: self.organize_dialog(tracks))
        if view is self.tracks and self.state.startswith("playlist:"):
            name = self.state[9:]
            rows = sorted({i.row() for i in self.tracks.selectionModel().selectedIndexes()})
            orig = [self.track_model.orig[self.track_model.rows[r][5]] for r in rows]
            m.addAction(tr_("Aus Wiedergabeliste entfernen"), lambda: self.remove_from_playlist(name, orig))
        if open_idx is not None:
            m.addSeparator(); m.addAction(tr_("Öffnen"), lambda: self._grid_activated(open_idx))
        else:
            rm = m.addMenu(tr_("Bewerten"))
            for n in range(5, -1, -1):
                rm.addAction("★" * n + "☆" * (5 - n) if n else tr_("Keine Bewertung"),
                             lambda n=n: self.set_rating(tracks, n))
        m.addSeparator()
        if tracks[0].get("remote"):
            m.addAction(make_icon("download", 14), tr_("Offline speichern"), lambda: self.jf_make_offline(tracks))
            if any(self.jf_lib.offline_path(t) for t in tracks):
                m.addAction(tr_("Offline-Kopie löschen"), lambda: self.jf_drop_offline(tracks))
            m.exec(view.viewport().mapToGlobal(pos))
            return
        if album is not None and album.get("tracks"):
            label = [tr_("Album bearbeiten…"), tr_("Interpret bearbeiten…"), tr_("Genre bearbeiten…"),
                     tr_("Jahr bearbeiten…")][info_line] if info_line is not None else tr_("Album-Infos bearbeiten…")
            m.addAction(make_icon("tag", 14), label, lambda: self.edit_album_info(album, info_line or 0))
            m.addAction(tr_("Albuminformationen suchen…"), lambda: self.lookup_album(album))
            cm = m.addMenu(tr_("Albumcover"))
            cm.addAction(tr_("Bild auswählen…"), lambda: self.change_cover_dialog(album))
            clip = QApplication.clipboard().mimeData()
            ca = cm.addAction(tr_("Aus der Zwischenablage einfügen"),
                              lambda: self.set_album_cover(album, image_from_mime(QApplication.clipboard().mimeData())))
            ca.setEnabled(mime_has_image(clip))
            cm.addSeparator()
            hint = cm.addAction(tr_("Tipp: Bild einfach auf das Cover ziehen")); hint.setEnabled(False)
        if group:
            m.addAction(tr_("Fehlende Infos für alle {0} Alben suchen").format(len(group)), lambda: self.start_batch(group))
        first = tracks[0]["path"]
        m.addAction(tr_("Dateispeicherort öffnen"), lambda: show_in_file_manager(first))
        if open_idx is None:
            m.addAction(tr_("Dateipfad kopieren"), lambda: QApplication.clipboard().setText(
                "\n".join(t["path"] for t in tracks)))
        m.exec(view.viewport().mapToGlobal(pos))

    def _track_activated(self, idx):
        row = self.track_model.rows[idx.row()]
        if row[0] == "track":
            self.play_tracks(self.track_model.tracks, row[5])

    def set_rating(self, tracks, n):
        for t in tracks:
            self.stats.set_rating(t["path"], n)
            self.queue_rating_write(t, n)
        self.track_model.refresh()
        remote = [t for t in tracks if t.get("remote")]
        if remote:                               # 4–5 Sterne = Favorit auf dem Jellyfin-Server
            self.jf_set_favorite(remote, n >= 4)

    # ── Dateien umbenennen und einsortieren ──────────────────────────────
    def organize_dialog(self, tracks):
        if not tracks:
            return
        OrganizeDialog(self, tracks).exec()

    def organize_files(self, pairs, remove_empty=True, undo=False):
        """pairs: [(alter Pfad, neuer Pfad)] – im Hintergrund verschieben, danach alle Verweise nachziehen."""
        playing = self.cur["t"]["path"] if self.cur else None
        pairs = [(o, n) for o, n in pairs if o != playing]

        def work():
            done, failed, dirs = [], [], set()
            for old, new in pairs:
                try:
                    move_with_sidecars(old, new)
                    done.append((old, new)); dirs.add(os.path.dirname(old))
                except Exception as e:
                    failed.append((old, str(e)))
            removed = 0
            if remove_empty:
                roots = {os.path.normcase(os.path.normpath(f)) for f in self.folders()}
                for d in sorted(dirs, key=len, reverse=True):
                    cur = d
                    while cur and os.path.normcase(os.path.normpath(cur)) not in roots:
                        try:
                            left = [x for x in os.listdir(cur) if x.lower() not in ("thumbs.db", "desktop.ini", ".directory")]
                            if left:
                                break
                            for x in os.listdir(cur):
                                os.remove(os.path.join(cur, x))
                            os.rmdir(cur); removed += 1
                        except OSError:
                            break
                        cur = os.path.dirname(cur)
            return done, failed, removed

        def finished(res):
            done, failed, _removed = res
            self.remap_paths(dict(done))
            if done and not undo:
                try:
                    atomic_write_text(ORGANIZE_LOG, json.dumps(done, ensure_ascii=False), backup=False)
                except Exception:
                    pass
            msg = (tr_("{0} Dateien zurückverschoben.") if undo else tr_("{0} Dateien umbenannt bzw. einsortiert.")).format(len(done))
            if failed:
                msg += " " + tr_("{0} fehlgeschlagen (z. B. gerade geöffnet oder schreibgeschützt).").format(len(failed))
            self.flash(msg, 9000)
        self.flash(tr_("Verschiebe Dateien …"))
        self.run_job(work, finished)

    def undo_organize(self):
        try:
            done = json.loads(ORGANIZE_LOG.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.flash(tr_("Es gibt nichts rückgängig zu machen.")); return
        back = [(n, o) for o, n in done if os.path.exists(n) and not os.path.exists(o)]
        if not back:
            self.flash(tr_("Es gibt nichts rückgängig zu machen.")); return
        if QMessageBox.question(self, tr_("Einsortieren rückgängig machen"),
                                tr_("{0} Dateien an ihren vorherigen Ort zurückverschieben?").format(len(back))) != QMessageBox.Yes:
            return
        try:
            ORGANIZE_LOG.unlink()
        except OSError:
            pass
        self.organize_files(back, remove_empty=True, undo=True)

    def remap_paths(self, mapping):
        """Nach dem Verschieben: Bibliothek, Statistik, Bearbeitungen, Wiedergabelisten … auf die neuen Pfade umstellen."""
        if not mapping:
            return
        # Wiedergabelisten zuerst lesen (sie verweisen noch auf die alten Pfade)
        lists = {}
        for name in self.playlist_names():
            try:
                items = read_playlist_file(self._pl_path(name))
            except OSError:
                continue
            if any(p in mapping for p, _t in items):
                lists[name] = [(mapping.get(p, p), title) for p, title in items]
        for t in self.local_lib.tracks:
            n = mapping.get(t["path"])
            if n:
                t["path"] = n
                try:
                    st = os.stat(n); t["mtime"], t["size"] = st.st_mtime, st.st_size
                except OSError:
                    pass
        for d in (self.stats.data, self.local_lib.overrides):
            for o, n in mapping.items():
                if o in d:
                    d[n] = d.pop(o)
        hid = {mapping.get(p, p) for p in self.local_lib.hidden}
        if hid != self.local_lib.hidden:
            self.local_lib.hidden = hid; self.local_lib.save_hidden()
        rq = getattr(self, "_rating_queue", None)
        if rq:
            for o, n in mapping.items():
                if o in rq:
                    rq[n] = rq.pop(o)
            self._save_rating_queue()
        self.stats.save(); self.local_lib.save_overrides(); self.local_lib.set_tracks(self.local_lib.tracks)
        self.local_lib.save()
        for name, items in lists.items():
            self.save_playlist(name, self.tracks_from_paths(items))
        self._folder_cache = None
        self._refresh_library()

    # ── Sterne in die Dateien schreiben (wie Windows Media Player) ───────────
    def ratings_to_files(self):
        return self.settings.value("edit/write_ratings", True, type=bool)

    def queue_rating_write(self, t, n):
        if (not self.ratings_to_files() or t.get("remote") or t.get("stream") or t.get("missing")
                or not rating_writable(t.get("path", ""))):
            return
        self._rating_queue[t["path"]] = int(n)
        self._save_rating_queue()
        self._rating_timer.start()

    def _save_rating_queue(self):
        self.settings.setValue("edit/rating_pending", json.dumps(self._rating_queue))

    def _flush_ratings(self):
        """Gesammelte Bewertungen im Hintergrund schreiben. Den gerade laufenden Titel erst nach dem Wechsel."""
        if self._rating_busy or not self._rating_queue:
            return
        playing = self.cur["t"]["path"] if self.cur else None
        batch = {p: n for p, n in self._rating_queue.items() if p != playing}
        if not batch:
            return
        self._rating_busy = True

        def work():
            done, failed = {}, []
            for path, n in batch.items():
                if not os.path.exists(path):
                    done[path] = None                 # Datei weg: nicht weiter versuchen
                    continue
                try:
                    write_rating(path, n)
                    done[path] = n
                except Exception:
                    failed.append(path)
            return done, failed

        def finished(res):
            done, failed = res
            self._rating_busy = False
            bypath = {t["path"]: t for t in self.local_lib.tracks}
            for path, n in done.items():
                if self._rating_queue.get(path) == batch[path]:
                    self._rating_queue.pop(path, None)
                t = bypath.get(path)
                if t is not None and n is not None:
                    if n:
                        t["wr"] = n
                    else:
                        t.pop("wr", None)
            for path in failed:                       # z. B. schreibgeschützt oder gesperrt: später erneut
                self._rating_fail[path] = self._rating_fail.get(path, 0) + 1
                if self._rating_fail[path] >= 5:
                    self._rating_queue.pop(path, None)
            self._save_rating_queue()
            if done:
                self.local_lib.save()
            if self._rating_queue and any(p not in failed for p in self._rating_queue):
                self._rating_timer.start()

        def fail(_msg):
            self._rating_busy = False
        self.run_job(work, finished, fail)

    def sync_ratings_to_files(self):
        """Einmalig (ab 1.2.1): vorhandene NeoNote-Bewertungen, die noch nicht in den Dateien stehen, nachtragen."""
        if self.settings.value("edit/ratings_synced", False, type=bool) or not self.ratings_to_files():
            return
        self.settings.setValue("edit/ratings_synced", True)
        for t in self.local_lib.tracks:
            r = self.stats.rating(t["path"])
            if r and r != t.get("wr", 0):
                self.queue_rating_write(t, r)

    def play_all_visible(self):
        if self.stack.currentWidget() is self.tracks:
            tracks = list(self.track_model.tracks)
        else:
            tracks = []
            for r in range(self.grid_model.rowCount()):
                i = self.grid_model.index(r, 0)
                if i.data(ROLE_KIND) != "sep":
                    tracks += self.tracks_for_item(i.data(ROLE_KIND), i.data(ROLE_KEY))
        if tracks:
            self.play_tracks(tracks, 0)

    # ── Bibliothek verwalten ──────────────────────────────────────────────
    def folders(self):
        v = self.settings.value("folders", [])
        if isinstance(v, str):
            v = [v]
        return [f for f in (v or []) if f]

    def add_folder(self):
        d = pick_folder(self, tr_("Musikordner wählen"), str(Path.home()))
        if d:
            fl = self.folders()
            if d not in fl:
                fl.append(d); self.settings.setValue("folders", fl)
            self.rescan()

    def lib_summary(self):
        n_al = len(self.local_lib.albums)
        return tr_("{0} Titel in {1} {2}").format(len(self.local_lib.tracks), n_al,
                                               tr_('Album@n') if n_al == 1 else tr_('Alben@n'))

    def update_library(self, *_):
        """Menü „Bibliothek aktualisieren“ / F5: neue, geänderte und entfernte Dateien abgleichen – mit Meldung."""
        if self.scanner or self.batch:
            self.flash(tr_("Die Bibliothek wird gerade schon eingelesen …"))
            return
        if not self.folders() and not self.extra_files():
            self.flash(tr_("Noch kein Musikordner eingerichtet – über „Organisieren ▸ Musikordner hinzufügen…“."))
            return
        self._manual_scan = True
        self._net_check_t = time.monotonic()
        self.rescan()

    def rescan_full_ask(self):
        if self.scanner or self.batch:
            self.flash(tr_("Die Bibliothek wird gerade schon eingelesen …"))
            return
        q = QMessageBox(QMessageBox.Question, tr_("Komplett neu einlesen"),
                        tr_("Alle Dateien werden neu gelesen – mit Tags und Covern, auch wenn sie sich nicht geändert "
                            "haben. Das ist nur nötig, wenn du Tags oder Cover mit einem anderen Programm geändert "
                            "hast. Bei großen Sammlungen dauert das eine Weile.\n\nJetzt komplett neu einlesen?"),
                        QMessageBox.NoButton, self)
        go = q.addButton(tr_("Neu einlesen"), QMessageBox.AcceptRole)
        q.addButton(tr_("Abbrechen"), QMessageBox.RejectRole)
        q.exec()
        if q.clickedButton() is go:
            self._manual_scan = True
            self.rescan(full=True)

    def rescan(self, quiet=False, full=False):
        if self.scanner or self.batch:
            if quiet:
                self._watch_timer.start()
            return
        self._quiet_scan = quiet
        self._full_scan = full
        self._scan_old = {t["path"] for t in self.local_lib.tracks}
        folders = self.folders()
        if not folders and not self.extra_files():
            self.local_lib.set_tracks([]); self.local_lib.save(); self.render(); return
        known = {} if full else {t["path"]: t for t in self.local_lib.tracks}
        self.scanner = Scanner(folders, self, self.extra_files(), known)
        self.scanner.progress.connect(self._scan_progress)
        self.scanner.finished_scan.connect(self._scan_done)
        self.scanner.dirs_found.connect(self._watch_dirs)
        if not quiet:
            self.progress.setRange(0, 0); self.progress.show()
            self.count_label.show_msg(tr_("Prüfe Bibliothek …"))
        self.scanner.start()
        if not quiet:
            self.render()

    def _scan_report(self):
        """Offene Einstellungen: „Wird eingelesen …“ durch den neuen Stand ersetzen."""
        dlg = getattr(self, "_settings_dlg", None)
        if dlg is not None:
            try:
                dlg.lib_info.setText(self.lib_summary())
            except (RuntimeError, AttributeError):
                pass

    def _watch_dirs(self, dirs):
        if not self.settings.value("library/watch", True, type=bool):
            if self.watcher.directories():
                self.watcher.removePaths(self.watcher.directories())
            return
        old = set(self.watcher.directories())
        new = set(dirs[:20000])
        if old - new:
            self.watcher.removePaths(list(old - new))
        if new - old:
            self.watcher.addPaths(list(new - old))

    def _scan_progress(self, i, total):
        if self._quiet_scan:
            return
        self.progress.setRange(0, max(1, total)); self.progress.setValue(i)
        self.count_label.show_msg(tr_("Lese ein … {0}/{1}").format(i, total))

    def _scan_done(self, tracks):
        changed = self.scanner.changed or len(tracks) != len(self.local_lib.tracks)
        unreach = list(self.scanner.unreachable)
        self.scanner.wait(); self.scanner = None
        self.progress.hide()
        self.local_lib.outdated = False
        manual, self._manual_scan = getattr(self, "_manual_scan", False), False
        old = getattr(self, "_scan_old", set())
        new = {t["path"] for t in tracks}
        added, removed = len(new - old), len(old - new)
        if unreach:
            crash_note("Musikordner nicht erreichbar: " + ", ".join(unreach))
            if manual or getattr(self, "_net_dirs", None):
                name = Path(unreach[0]).name or unreach[0]
                self.flash(tr_("Ordner „{0}“ nicht erreichbar – die Titel daraus bleiben in der Bibliothek").format(name))
                manual = False                      # keine zweite Meldung darüber
        if not changed and not getattr(self, "_full_scan", False):
            self._update_count()
            if manual:
                self.flash(tr_("Bibliothek ist aktuell ({0} Titel)").format(len(tracks)))
            self._scan_report()
            return
        self.covers.clear()
        self.local_lib.set_tracks(tracks); self.local_lib.save()
        if manual or (self._quiet_scan and (added or removed)):
            if added or removed:
                parts = ([tr_("{0} neu").format(added)] if added else []) + \
                        ([tr_("{0} entfernt").format(removed)] if removed else [])
                self.flash(tr_("Bibliothek aktualisiert: {0}").format(", ".join(parts)))
            elif manual:
                self.flash(tr_("Bibliothek neu eingelesen ({0} Titel)").format(len(tracks)))
        self._scan_report()
        if hasattr(self, "check"):
            self.check.res = None
        # Bewertungen aus dem Windows Media Player übernehmen (nur wo NeoNote noch keine hat)
        took = 0
        for t in tracks:
            if t.get("wr") and not self.stats.has_rating(t["path"]):
                self.stats.set_rating(t["path"], t["wr"]); took += 1
        if took:
            self.flash(tr_("{0} Bewertungen aus den Dateien übernommen").format(took))
        if self.np_mode:
            return
        st = self.state
        gone = (st.startswith("artist:") and not any(a["artist"] == st[7:] for a in self.lib.albums.values())) or \
               (st.startswith("album:") and st[6:] not in self.lib.albums) or \
               (st.startswith("genre:") and not any(a["genre"] == st[6:] for a in self.lib.albums.values())) or \
               (st.startswith("year:") and not any(a["year"] == st[5:] for a in self.lib.albums.values())) or \
               (st.startswith("smart:") and self._smart(st[6:]) is None)
        if gone:
            self.navigate("artists")
        elif self._quiet_scan:
            self._refresh_library()
        else:
            self.render()

    # ── Wiedergabeliste ───────────────────────────────────────────────────
    def _new_entry(self, t):
        self._eid += 1
        e = {"id": self._eid, "t": t}
        self._emap[self._eid] = e
        return e

    def entry_of(self, eid):
        return self._emap.get(eid)

    def _rebuild_queue_view(self):
        self.qlist.clear()
        for e in self.queue:
            it = QListWidgetItem(e["t"]["title"]); it.setData(Qt.UserRole, e["id"])
            it.setToolTip(f"{disp(e['t']['title'])}\n{disp(e['t']['artist'])} – {disp(e['t']['album'])}")
            self.qlist.addItem(it)
        self._mark_current()

    def _mark_current(self):
        # Titelwechsel: steht die Auswahl nur auf dem vorherigen Titel (z. B. per Doppelklick gestartet),
        # wird sie aufgehoben – sonst sieht sie aus wie eine hängengebliebene Markierung
        nowt = self.cur["t"] if self.cur else None
        prev = getattr(self, "_marked_t", None)
        if prev is not None and nowt is not prev and hasattr(self, "tracks"):
            sm = self.tracks.selectionModel()
            rows = sm.selectedRows() if sm else []
            m = self.track_model
            if rows and all(m.rows[i.row()][2] is prev for i in rows if 0 <= i.row() < len(m.rows)):
                sm.clearSelection()
        self._marked_t = nowt
        if getattr(self, "nav_items", None) and "queue" in self.nav_items:
            self.nav_items["queue"].setData(0, NAV_COUNT, str(len(self.queue)) if self.queue else "")
        if getattr(self, "player", None) and self.cur is not None:
            QTimer.singleShot(0, self._prepare_next)
        n = len(self.queue)
        total = sum(e["t"]["length"] for e in self.queue)
        self.qfoot.setText(tr_("{0} Titel  ·  {1}").format(n, fmt_time(total)) if n else tr_("Liste ist leer"))
        self.qlist.viewport().update()
        self.track_model.refresh()
        if IS_WIN and self.testAttribute(Qt.WA_TranslucentBackground):
            # Windows (durchsichtiges Fenster mit Weichzeichner): einmal das ganze Fenster neu zeichnen,
            # damit keine Reste von Teil-Aktualisierungen stehen bleiben
            QTimer.singleShot(30, self.update)

    def _queue_reordered(self, *_):
        self.queue = [self.entry_of(self.qlist.item(i).data(Qt.UserRole)) for i in range(self.qlist.count())]
        self._prepare_next()

    def _queue_menu(self, pos):
        it = self.qlist.itemAt(pos)
        if not it:
            return
        m = QMenu(self)
        e = self.entry_of(it.data(Qt.UserRole))
        m.addAction(tr_("Wiedergeben"), lambda: self.play_entry(e))
        m.addAction(tr_("Aus Liste entfernen"), self.remove_selected_from_queue)
        m.addSeparator()
        m.addAction(tr_("Dateispeicherort öffnen"), lambda: show_in_file_manager(e["t"]["path"]))
        m.addAction(tr_("Dateipfad kopieren"), lambda: QApplication.clipboard().setText(e["t"]["path"]))
        m.exec(self.qlist.viewport().mapToGlobal(pos))

    def remove_selected_from_queue(self):
        rm = {it.data(Qt.UserRole) for it in self.qlist.selectedItems()}
        self.queue = [e for e in self.queue if e["id"] not in rm]
        if self.cur is not None and self.cur["id"] in rm:
            self.cur = None
        self._rebuild_queue_view()

    def clear_queue(self):
        self.stop()
        self.queue, self.cur, self._emap = [], None, {}
        self._rebuild_queue_view()
        self._show_now_playing(None)

    def play_tracks(self, tracks, start=0, keep_dj=False):
        if not keep_dj and getattr(self, "autodj", False):
            self.set_autodj(False, quiet=True)                 # neue Auswahl von Hand beendet den Auto-DJ
        self._emap = {}
        self.queue = [self._new_entry(t) for t in tracks]
        self._rebuild_queue_view()
        if self.queue:
            self.play_entry(self.queue[max(0, min(start, len(self.queue) - 1))])

    def add_tracks(self, tracks, next_up=False):
        new = [self._new_entry(t) for t in tracks]
        if next_up and self.cur is not None:
            i = self._cur_index() + 1
            self.queue[i:i] = new
        else:
            self.queue += new
        self._rebuild_queue_view()
        if self.cur is None and self.player.playbackState() != QMediaPlayer.PlayingState and new:
            self.play_entry(new[0])

    # ── Auto-DJ: endlos passende Musik aus der eigenen Sammlung ───────────
    def dj_pick(self, seed, n=10, exclude=()):
        lang = "de" if LANG == "de" else "en"
        seed_artist = main_artist(seed.get("artist", ""))
        info = self.artist_info if (self.artist_info and _norm(self.artist_info.get("name", "")) == _norm(seed_artist)) \
            else cached_artist_info(seed_artist, lang)
        similar = {_norm(x) for x in (info or {}).get("similar", [])}
        sg, sy = _norm(seed.get("genre", "")), seed.get("year") or ""
        skip = set(exclude) | {e["t"]["path"] for e in self.queue} | getattr(self, "_dj_played", set())
        scored = []
        for t in self.local_lib.tracks:
            p = t["path"]
            if p in skip or t.get("remote") or t.get("stream") or Path(p).suffix.lower() in VIDEO_EXT \
                    or (t.get("length") or 0) < 45:
                continue
            sc = random.random() * 2.0
            if sg and _norm(t.get("genre", "")) == sg and sg not in ("", _norm("Unbekanntes Genre")):
                sc += 3.0
            ta = main_artist(t.get("artist", ""))
            if _norm(ta) == _norm(seed_artist):
                sc += 1.2
            elif _norm(ta) in similar:
                sc += 2.6
            if sy[:4].isdigit() and str(t.get("year") or "")[:4].isdigit():
                sc += 2.0 * max(0.0, 1 - abs(int(sy[:4]) - int(str(t["year"])[:4])) / 12)
            sc += 0.5 * self.stats.rating(p) + 0.3 * math.log1p(self.stats.plays(p))
            scored.append((sc, t))
        scored.sort(key=lambda x: -x[0])
        out, per_artist = [], defaultdict(int)
        last = [_norm(seed_artist)]
        for _sc, t in scored[:max(200, n * 20)]:
            a = _norm(main_artist(t.get("artist", "")))
            if a in last[-2:] or per_artist[a] >= 2:        # nicht zweimal hintereinander, höchstens 2 je Runde
                continue
            out.append(t); per_artist[a] += 1; last.append(a)
            if len(out) >= n:
                break
        if len(out) < n:                                    # kleine Sammlung: Begrenzung je Interpret lockern
            chosen = {id(t) for t in out}
            for _sc, t in scored:
                a = _norm(main_artist(t.get("artist", "")))
                if id(t) in chosen or a == last[-1]:
                    continue
                out.append(t); chosen.add(id(t)); last.append(a)
                if len(out) >= n:
                    break
        return out

    def start_autodj(self, seed):
        picks = self.dj_pick(seed, 15, exclude={seed["path"]})
        self.play_tracks([seed] + picks, 0, keep_dj=True)
        self.set_autodj(True, quiet=True)
        self.flash(tr_("Auto-DJ: spielt passende Titel zu „{0}“").format(disp(seed.get("title", ""))), 5000)

    def set_autodj(self, on, quiet=False):
        self.autodj = bool(on)
        if getattr(self, "act_autodj", None):
            self.act_autodj.setChecked(self.autodj)
        if on:
            self._dj_fill()
            if not quiet:
                self.flash(tr_("Auto-DJ ist an – die Wiedergabeliste füllt sich mit passenden Titeln."), 5000)
        elif not quiet:
            self.flash(tr_("Auto-DJ ist aus."), 3000)
        self._update_queue_foot()

    def _dj_fill(self):
        if not getattr(self, "autodj", False) or self.cur is None:
            return
        i = self._cur_index()
        if i >= 0 and len(self.queue) - i - 1 < 5:
            more = self.dj_pick(self.cur["t"], 10)
            if more:
                self.add_tracks(more)

    def _update_queue_foot(self):
        if getattr(self, "autodj", False) and hasattr(self, "qfoot"):
            self.qfoot.setToolTip(tr_("Auto-DJ ist an"))

    # ── Lückenlose Wiedergabe ─────────────────────────────────────────────
    def apply_audio_settings(self):
        if not getattr(self, "player", None) or not self.player.mp:
            return
        st = self.settings
        try:
            gains = [int(x) for x in json.loads(st.value("eq/gains", "[]") or "[]")] or [0] * 10
        except ValueError:
            gains = [0] * 10
        self.player.set_audio_filter(st.value("eq/enabled", False, type=bool), gains,
                                     st.value("eq/preamp", 0, type=int), st.value("eq/replaygain", "no"))
        self._prepare_next()

    def apply_output_settings(self):
        """Ausgabegerät, bitgenaue Wiedergabe und Überblenden aus den Einstellungen übernehmen."""
        st = self.settings
        bp = st.value("audio/bitperfect", False, type=bool)
        bpv = st.value("audio/bp_volume", False, type=bool)
        self.player.set_output(st.value("audio/device", "auto") or "auto", bp, bpv)
        self.player.set_crossfade(st.value("audio/crossfade", 0, type=int))
        locked = bp and not bpv
        self.vol.setEnabled(not locked)
        self.btn_mute.setEnabled(True)
        self.vol.setToolTip(tr_("Bitgenaue Wiedergabe: Lautstärke am Gerät bzw. DAC regeln") if locked else "")
        self._update_speed_btn()
        self._prepare_next()

    def open_equalizer(self):
        if getattr(self, "_eq_dlg", None) and self._eq_dlg.isVisible():
            self._eq_dlg.raise_(); self._eq_dlg.activateWindow(); return
        self._eq_dlg = EqualizerDialog(self)
        self._eq_dlg.show()

    def _peek_next(self):
        """Der Eintrag, der beim automatischen Weiterschalten käme."""
        if not self.queue or self.cur is None:
            return None
        if self.repeat == 2:
            return self.cur
        i = self._cur_index()
        if i < 0:
            return None
        if self.shuffle and len(self.queue) > 1:
            if self._next_entry is None or self._next_entry is self.cur or \
                    not any(e is self._next_entry for e in self.queue):
                self._next_entry = random.choice([e for k, e in enumerate(self.queue) if k != i])
            return self._next_entry
        j = i + 1
        if j >= len(self.queue):
            return self.queue[0] if self.repeat == 1 else None
        return self.queue[j]

    def _prepare_next(self):
        if not getattr(self, "player", None) or not self.player.on_mpv():
            return
        xf = self.player.crossfade_ms > 0 and not self.player.bitperfect
        if (not self.settings.value("audio/gapless", True, type=bool) and not xf) or self.cur is None \
                or self.cur["t"].get("stream") or getattr(self, "_sleep_mode", None) in ("track", "album"):
            self.player.set_next(None); self._next_entry = None      # Einschlaf-Timer muss das Titelende sehen
            return
        e = self._peek_next()
        self._next_entry = e
        t = e["t"] if e else None
        nsrc = self.media_src(t) if t and not t.get("stream") else None
        if nsrc and (t.get("remote") or os.path.exists(nsrc)) and self.player.uses_mpv_for(nsrc):
            # innerhalb eines Albums lückenlos statt überblenden (Live-Alben, Konzeptalben)
            same_album = t.get("cover") and t.get("cover") == self.cur["t"].get("cover")
            fade = xf and not (same_album and self.settings.value("audio/xf_album_gapless", True, type=bool))
            if not fade and not self.settings.value("audio/gapless", True, type=bool):
                nsrc = None
            self.player.set_next(nsrc, fade=fade)
        else:
            self.player.set_next(None)

    def _gapless_advanced(self):
        """mpv ist lückenlos zum vorgeladenen Titel gewechselt."""
        e = self._next_entry
        self._next_entry = None
        if e is None or not any(x is e for x in self.queue):
            return
        self.cur = e
        self._counted = False
        self._end_handled = False
        self._end_watchdog.stop()
        self.stream_title = ""
        self._mark_current()
        i = self._cur_index()
        if i >= 0:
            self.qlist.scrollToItem(self.qlist.item(i))
        self._show_now_playing(e["t"])
        self._prepare_next()

    def _cur_index(self):
        for i, e in enumerate(self.queue):
            if e is self.cur:
                return i
        return -1

    # ── Wiedergabe ────────────────────────────────────────────────────────
    RESUME_MIN_LEN = 20 * 60 * 1000          # ab 20 Minuten Länge merkt sich NeoNote die Stelle

    def _save_resume(self):
        """Stelle des laufenden langen Titels merken (Filme, Hörbücher) – oder vergessen, wenn er fast zu Ende war."""
        if self.cur is None or not getattr(self, "player", None) or self.cur["t"].get("stream"):
            return
        if not self.settings.value("video/resume", True, type=bool):
            return
        d, pos = self.player.duration(), self.player.position()
        if d < self.RESUME_MIN_LEN:
            return
        self.stats.set_resume(self.cur["t"]["path"], pos if 60_000 < pos < d - 90_000 else 0)

    def _clear_video_guard(self):
        if getattr(self, "_guard_set", False):
            self._guard_set = False
            self.settings.remove("video/guard")

    def play_entry(self, e):
        if e is None:
            return
        self._clear_video_guard()             # das vorige Video hat nicht zum Absturz geführt
        self._cast_deferred = None
        if e is not self.cur:
            self._save_resume()
        self._resume_ready = False
        self.video.show_end(False)
        self.sub_mode, self._srt, self._srt_file, self._sub_auto_done = "off", None, None, False
        self._lang_auto_done = False
        self.video.set_subtitle("")
        self.btn_tracks.hide()
        self.cur = e
        t = e["t"]
        self.stream_title = ""
        if t.get("stream"):
            self._counted = True
            self._end_handled = False
            self.player.setSource(QUrl(t["path"]))
            self.player.play()
            self._mark_current()
            if hasattr(self, "radio"):
                self.radio.mark_current(t["path"])     # Senderliste zeigt den spielenden Sender
            self._show_now_playing(t)
            return
        src = self.media_src(t)
        if not src or (not t.get("remote") and not os.path.exists(src)):
            self.flash(tr_("Jellyfin ist nicht verbunden.") if t.get("remote") else tr_("Datei nicht gefunden: {0}").format(t['path']))
            QTimer.singleShot(0, lambda: self.next_track(auto=True))
            return
        self._counted = False
        self._end_handled = False
        self._end_watchdog.stop()
        crash_note(f"Öffne {src}")
        res = self.stats.resume(t["path"]) if self.settings.value("video/resume", True, type=bool) else 0
        if res and not self._pending_pos:
            self._pending_pos = res
            self._resume_note = res
        self.player.setSource(QUrl(src) if src.startswith(("http://", "https://")) else QUrl.fromLocalFile(src))
        self.player.play()
        self._mark_current()
        i = self._cur_index()
        if i >= 0:
            self.qlist.scrollToItem(self.qlist.item(i))
        self._show_now_playing(t)
        self._next_entry = None
        self._prepare_next()

    # ── Casting ───────────────────────────────────────────────────────────
    def _cast_menu(self):
        if not self.feat("cast"):
            return
        if getattr(self, "_fw", None) is None:          # einmal pro Sitzung: blockiert eine Firewall?
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                self._fw = cast_firewall_status()
            except Exception:
                self._fw = (None, True)
            finally:
                QApplication.restoreOverrideCursor()
        if self._cast_fw_needed() and not self.settings.value("cast/fw_asked", False, type=bool):
            self.settings.setValue("cast/fw_asked", True)
            kind = {"windows": "Windows", "ufw": "ufw", "firewalld": "firewalld"}.get(self._fw[0], "")
            if QMessageBox.question(self, tr_("Firewall"), tr_(
                    "Deine Firewall ({0}) blockiert vermutlich die Geräte im Heimnetz.\n\nSoll NeoNote sie fürs "
                    "Streamen freigeben? Das gilt nur für Geräte in deinem Heimnetz – dafür wird einmal dein "
                    "Passwort abgefragt.").format(kind)) == QMessageBox.Yes:
                self._cast_firewall_fix()
        m = QMenu(self)
        self._cast_menu_obj = m
        self._fill_cast_menu(m)
        if not getattr(self, "_cast_search", None) or not self._cast_search.isRunning():
            self._cast_search = CastDiscovery(self)
            self._cast_search.found.connect(self._cast_found)
            self._cast_searching = True
            self._cast_search.start()
            self._fill_cast_menu(m)
        m.aboutToHide.connect(lambda: setattr(self, "_cast_menu_obj", None))
        m.exec(self.btn_cast.mapToGlobal(QPoint(0, 0)) - QPoint(0, m.sizeHint().height() + 4))

    def _cast_found(self, devs):
        self._cast_searching = False
        self._cast_devices = devs
        m = getattr(self, "_cast_menu_obj", None)
        if m is not None:
            try:
                self._fill_cast_menu(m)
                m.adjustSize()
                m.move(self.btn_cast.mapToGlobal(QPoint(0, 0)) - QPoint(0, m.sizeHint().height() + 4))
            except RuntimeError:
                pass

    def _cast_fw_needed(self):
        kind, ok = getattr(self, "_fw", None) or (None, True)
        if not kind or ok:
            return False
        return ok is False or not self.settings.value(f"cast/fw_ok_{kind}", False, type=bool)

    def _cast_firewall_fix(self):
        """Firewall für Casting öffnen – nur für das Heimnetz. Linux: per pkexec (Passwort), Windows: per UAC."""
        kind = (getattr(self, "_fw", None) or cast_firewall_status())[0]
        if not kind:
            self.flash(tr_("Keine Firewall aktiv – nichts zu tun")); return
        if kind == "windows":
            exe = sys.executable
            args = (f'advfirewall firewall add rule name="{CAST_FW_NAME}" dir=in action=allow program="{exe}" '
                    'enable=yes profile=any remoteip=localsubnet')
            try:
                ok = ctypes.windll.shell32.ShellExecuteW(None, "runas", "netsh", args, None, 0) > 32
            except Exception:
                ok = False
            if not ok:
                self.flash(tr_("Firewall-Freigabe abgebrochen")); return

            def recheck():
                self._fw = cast_firewall_status()
                self.flash(tr_("Firewall fürs Streamen freigegeben ✓") if self._fw[1] else
                           tr_("Firewall-Freigabe hat nicht geklappt"))
            QTimer.singleShot(3000, recheck)
            return
        cmds = cast_firewall_commands(kind)
        pk = shutil.which("pkexec")
        if FLATPAK_ID or not pk:
            self._cast_firewall_dialog(kind, cmds); return
        proc = QProcess(self)
        script = " && ".join(c.replace("sudo ", "", 1) for c in cmds)

        def done(code, _status=None):
            if code == 0:
                self.settings.setValue(f"cast/fw_ok_{kind}", True)
                self._fw = (kind, True)
                self.flash(tr_("Firewall fürs Streamen freigegeben ✓"))
                crash_note(f"Casting: Firewall ({kind}) freigegeben")
            elif code in (126, 127):
                self.flash(tr_("Firewall-Freigabe abgebrochen"))
            else:
                err = bytes(proc.readAllStandardError()).decode(errors="replace").strip()
                crash_note(f"Casting: Firewall-Freigabe ({kind}) fehlgeschlagen: {code} {err}")
                self._cast_firewall_dialog(kind, cmds)
        proc.finished.connect(done)
        proc.start(pk, ["sh", "-c", script])

    def _cast_firewall_dialog(self, kind, cmds):
        """Wenn NeoNote es nicht selbst darf (Flatpak) oder kann: Befehle zum Kopieren anzeigen."""
        d = QDialog(self); d.setWindowTitle(tr_("Firewall fürs Streamen freigeben"))
        lay = QVBoxLayout(d); lay.setContentsMargins(18, 16, 18, 14)
        lab = QLabel(tr_("Damit NeoNote Geräte im Heimnetz findet, diese Befehle einmal im Terminal ausführen "
                         "({0}):").format(kind)); lab.setWordWrap(True); lay.addWidget(lab)
        box = QPlainTextEdit("\n".join(cmds)); box.setReadOnly(True)
        box.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont)); box.setFixedHeight(70); lay.addWidget(box)
        bb = QDialogButtonBox()
        cp = bb.addButton(tr_("Kopieren"), QDialogButtonBox.ActionRole)
        done_b = bb.addButton(tr_("Erledigt"), QDialogButtonBox.AcceptRole)
        bb.addButton(tr_("Schließen"), QDialogButtonBox.RejectRole).clicked.connect(d.reject)
        cp.clicked.connect(lambda: (QApplication.clipboard().setText("\n".join(cmds)), cp.setText(tr_("Kopiert ✓"))))
        done_b.clicked.connect(lambda: (self.settings.setValue(f"cast/fw_ok_{kind}", True), d.accept()))
        lay.addWidget(bb)
        d.resize(620, 220)
        d.exec()

    def _fill_cast_menu(self, m):
        m.clear()
        cur = getattr(self, "_cast_dev", None)
        if cur is not None:
            a = m.addAction(tr_("Wiedergabe auf „{0}“").format(cur.name)); a.setEnabled(False)
            m.addAction(tr_("Auf diesem PC weiterhören"), self._stop_cast)
            m.addSeparator()
        if self._cast_fw_needed():
            m.addAction(tr_("Firewall fürs Streamen freigeben …"), self._cast_firewall_fix)
            m.addSeparator()
        devs = getattr(self, "_cast_devices", None) or []
        if not devs:
            if getattr(self, "_cast_searching", False):
                a = m.addAction(tr_("Suche nach Geräten im Heimnetz …")); a.setEnabled(False)
            else:
                a = m.addAction(tr_("Keine Geräte gefunden")); a.setEnabled(False)
                a = m.addAction(tr_("Gerät eingeschaltet und im selben Netz? Firewall: Ports 47900 (TCP) und "
                                    "47901–47904 (UDP) freigeben.")); a.setEnabled(False)
        kinds = {"dlna": "DLNA", "chromecast": "Chromecast", "airplay": "AirPlay"}
        for d in devs:
            label = f"{d.name}  ·  {kinds.get(d.kind, d.kind)}"
            if d.model and d.model != d.name:
                label += f"  ({d.model})"
            a = m.addAction(make_icon("cast", 16), label)
            if not getattr(d, "supported", True):
                a.setText(label + "  – " + tr_("nicht unterstützt (verlangt Kopplung)"))
                a.setEnabled(False)
                continue
            a.setCheckable(True); a.setChecked(cur is not None and d.key == cur.key)
            if a.isChecked():
                f = a.font(); f.setBold(True); a.setFont(f)
            a.triggered.connect(lambda _=False, d=d: self._start_cast(d))
        if devs and getattr(self, "_cast_searching", False):
            a = m.addAction(tr_("Suche läuft …")); a.setEnabled(False)

    def _cast_meta(self, src):
        """Titel, Interpret, Album, Länge und Cover für die Anzeige am Gerät."""
        t = self.cur["t"] if self.cur else {}
        if not t:
            return {}
        meta = {"title": disp(t.get("title")), "artist": disp(t.get("artist")), "album": disp(t.get("album"))}
        if t.get("stream"):
            meta["album"] = ""
            return meta
        if t.get("length"):
            meta["duration"] = int(float(t["length"]) * 1000)
        try:
            cp = cover_path(t.get("cover")) if t.get("cover") else None
            if cp is not None and cp.exists() and cp.stat().st_size < 4_000_000:
                meta["cover"] = cp.read_bytes()
            elif t.get("path") and os.path.exists(t["path"]):
                data = embedded_cover(t["path"])
                if data and len(data) < 4_000_000:
                    meta["cover"] = bytes(data)
        except Exception:
            pass
        return meta

    def _restart_current(self, pos, playing):
        """Aktuellen Titel auf dem neuen Wiedergabeweg an derselben Stelle fortsetzen."""
        if self.cur is None:
            return
        keep = pos if pos > 1500 and not self.cur["t"].get("stream") else None
        if not playing and getattr(self, "_cast_dev", None) is not None:
            # Auf ein Gerät gewechselt, aber vorher lief nichts: nicht anspielen (ein Gerät überhört das
            # sofortige „Pause“ gern und spielt einfach los) – erst beim Klick auf Abspielen starten.
            self._cast_deferred = keep or 0
            return
        self._cast_deferred = None
        self._pending_pos = keep
        self.play_entry(self.cur)
        if not playing:
            self.player.pause()

    def _start_cast(self, dev):
        if getattr(self, "_cast_server", None) is None:
            try:
                self._cast_server = CastServer()
            except Exception as e:
                self.flash(tr_("Streamen nicht möglich: {0}").format(e)); return
        pos = self.player.position()
        playing = self.player.playbackState() == QMediaPlayer.PlayingState
        if getattr(self, "_cast_dev", None) is None:
            self._vol_before_cast = self.vol.value()
        cast = self.player.start_cast(dev, self._cast_server, self._cast_meta)
        cast.lost.connect(lambda _m, n=dev.name: (self.flash(tr_("Verbindung zu „{0}“ verloren").format(n)),
                                                  self._stop_cast()))
        cast.deviceVolume.connect(self._cast_device_volume)
        if dev.kind == "airplay":                    # AirPlay meldet keine Lautstärke: NeoNotes Wert mitgeben
            cast.set_volume(self.player.audio.gain, self.player.audio.muted)
        self._cast_dev = dev
        crash_note(f"Casting an {dev.name} ({dev.model}, {dev.host})")
        self._update_cast_btn()
        self.flash(tr_("Wiedergabe auf „{0}“").format(dev.name), 8000)
        self._restart_current(pos, playing)

    def _stop_cast(self):
        if getattr(self, "_cast_dev", None) is None:
            return
        deferred, self._cast_deferred = getattr(self, "_cast_deferred", None), None
        pos = deferred if deferred is not None else self.player.position()
        playing = self.player.playbackState() == QMediaPlayer.PlayingState
        self.player.stop_cast()
        self._cast_dev = None
        self._update_cast_btn()
        if getattr(self, "_vol_before_cast", None) is not None:
            self.vol.setValue(self._vol_before_cast)
            self._vol_before_cast = None
        self.flash(tr_("Wiedergabe wieder auf diesem PC"))
        self._restart_current(pos, playing)

    def _cast_device_volume(self, v):
        self.vol.blockSignals(True)
        self.vol.setValue(v)
        self.vol.blockSignals(False)
        self.player.audio.gain = (v / 100.0) ** 2   # Regler zeigt jetzt die Lautstärke des Geräts

    def _update_cast_btn(self):
        dev = getattr(self, "_cast_dev", None)
        name = "casting" if dev else "cast"
        self._icons = [(b, name if b is self.btn_cast else n, sz) for b, n, sz in self._icons]
        self.btn_cast.setIcon(make_icon(name, 20))
        self.btn_cast.setToolTip(tr_("Wiedergabe auf „{0}“ – klicken für weitere Geräte").format(dev.name) if dev else
                                 tr_("Auf einem Gerät im Heimnetz abspielen (Fernseher, AV-Receiver, Lautsprecher)"))

    def _show_now_playing(self, t):
        if getattr(self, "_rating_queue", None):
            self._rating_timer.start()
        self.video.update()
        self._tray_update()
        if getattr(self, "mini", None) and self.mini.isVisible():
            self.mini.refresh()
        if getattr(self, "mpris", None):
            self.mpris.set_position(0)
            QTimer.singleShot(0, self._mpris_update)
        if t:
            self.np_title.setText(disp(t["title"])); self.np_artist.setText(f"{disp(t['artist'])} – {disp(t['album'])}")
            self.np_cover.setPixmap(self.covers.get(t["cover"], 42))
            self.setWindowTitle(f"{disp(t['title'])} – {disp(t['artist'])}  |  {APP_NAME}")
        else:
            self.np_title.setText(tr_("Keine Wiedergabe")); self.np_artist.setText("")
            self.np_cover.setPixmap(CoverCache.placeholder(42))
            self.setWindowTitle(APP_TITLE)
        self.ovl_title.setText(disp(t["title"]) if t else "")
        self._update_vis()
        self.load_lyrics(t)
        self.load_artist_info(t)
        self._scrobble_start(t)
        if t:
            self.__dict__.setdefault("_dj_played", set()).add(t.get("path"))
            QTimer.singleShot(0, self._dj_fill)

    # ── Songtexte ─────────────────────────────────────────────────────────
    def lyrics_visible(self):
        t = self.cur["t"] if self.cur else None
        return bool(self.lyrics_on and t and not t.get("stream") and not self.video.has_video)

    # ── Scrobbeln ─────────────────────────────────────────────────────────
    def scrobble_config(self):
        g = self.settings.value
        return {"lb_on": g("scrobble/lb_on", False, type=bool), "lb_token": g("scrobble/lb_token", "") or "",
                "lfm_on": g("scrobble/lfm_on", False, type=bool), "lfm_key": g("scrobble/lfm_key", "") or "",
                "lfm_secret": g("scrobble/lfm_secret", "") or "", "lfm_sk": g("scrobble/lfm_sk", "") or ""}

    def _scrobble_start(self, t):
        self._sc = None
        if not t or t.get("stream") or not getattr(self, "scrobbler", None) or not self.scrobbler.services():
            return
        if Path(str(t.get("path", ""))).suffix.lower() in VIDEO_EXT or (t.get("length") or 0) < 30:
            return
        meta = {"artist": main_artist(t["artist"]) if t.get("artist") not in UNKNOWN else "",
                "title": t.get("title", ""), "album": t.get("album") if t.get("album") not in UNKNOWN else "",
                "duration": int(t.get("length") or 0), "track": t.get("track") or 0}
        if not meta["artist"] or not meta["title"]:
            return
        meta["artist"] = t["artist"]                          # vollständiger Interpret (inkl. „feat.“)
        self._sc = {"meta": meta, "start": time.time(), "heard": 0, "last": None, "done": False}
        self.scrobbler.now_playing(meta)

    def _scrobble_pos(self, pos):
        sc = getattr(self, "_sc", None)
        if not sc or sc["done"]:
            return
        if sc["last"] is not None and self.player.playbackState() == QMediaPlayer.PlayingState:
            d = pos - sc["last"]
            if 0 < d < 1500:                                  # nur wirklich gehörte Zeit, kein Vorspulen
                sc["heard"] += d
        sc["last"] = pos
        need = min(sc["meta"]["duration"] * 500, 240000)       # Hälfte des Titels, höchstens 4 Minuten
        if sc["heard"] >= need:
            sc["done"] = True
            self.scrobbler.scrobble(sc["meta"], sc["start"])

    def info_visible(self):
        t = self.cur["t"] if self.cur else None
        return bool(self.info_on and t and not t.get("stream") and not self.video.has_video)

    def close_side(self):
        if self.info_on:
            self.toggle_info()
        elif self.lyrics_on:
            self.toggle_lyrics()

    def toggle_info(self):
        if self.video.has_video or not self.feat("artistinfo"):
            return
        self.info_on = not self.info_on
        self.settings.setValue("ui/artistinfo", self.info_on)
        self.btn_info.setChecked(self.info_on)
        if self.info_on and self.lyrics_on:                    # Songtext und Infos teilen sich den Platz
            self.lyrics_on = False
            self.settings.setValue("ui/lyrics", False); self.btn_lyrics.setChecked(False)
        if self.info_on:
            self.load_artist_info(self.cur["t"] if self.cur else None)
            if not self.np_mode and not self.queue_visible:
                self.set_queue_visible(True)
        self._update_lyrics_panel()
        self.video.update()

    def load_artist_info(self, t):
        if not self.info_on or not t:
            return
        if t.get("stream"):                     # Radio: alte Meldung (z. B. „Keine Verbindung“) nicht stehen lassen
            self._info_tok += 1
            self.artist_info, self.artist_info_state, self._info_name = None, "stream", None
            self._show_info()
            return
        name = main_artist(t.get("artist") if t.get("artist") not in UNKNOWN else t.get("albumartist", ""))
        if not name or name in UNKNOWN:
            self.artist_info, self.artist_info_state = {"name": tr_("Unbekannter Interpret"), "none": True}, "ok"
            self._show_info(); return
        if name == self._info_name and self.artist_info_state in ("ok", "loading"):
            return
        self._info_name = name
        self._info_tok += 1
        tok = self._info_tok
        self.artist_info, self.artist_info_state = None, "loading"
        self._show_info()
        lang = "de" if LANG == "de" else "en"

        def done(res, tok=tok):
            if tok == self._info_tok:
                self.artist_info, self.artist_info_state = res, "ok"; self._show_info()

        def fail(_msg, tok=tok):
            if tok == self._info_tok:
                self.artist_info_state, self._info_name = "error", None; self._show_info()
        self.run_job(lambda: fetch_artist_info(name, lang), done, fail)

    def _show_info(self):
        for v in (self.video.info, self.info_panel):
            v.show_info(self.artist_info, self.artist_info_state)

    def toggle_lyrics(self):
        if self.video.has_video or not self.feat("lyrics"):
            return
        self.lyrics_on = not self.lyrics_on
        if self.lyrics_on and self.info_on:
            self.info_on = False
            self.settings.setValue("ui/artistinfo", False); self.btn_info.setChecked(False)
        self.settings.setValue("ui/lyrics", self.lyrics_on)
        self.btn_lyrics.setChecked(self.lyrics_on)
        if self.lyrics_on:
            self.load_lyrics(self.cur["t"] if self.cur else None)
            # in der Bibliothek unter der Wiedergabeliste – ist die Liste ausgeblendet, kommt sie mit
            if not self.np_mode and not self.queue_visible:
                self.set_queue_visible(True)
        self.lyrics_reset()
        self._update_lyrics_panel()

    def lyrics_reset(self):
        self.video.lyrics_reset()
        self.lyrics_panel.lyrics_reset()

    def _update_lyrics_panel(self):
        on = bool((self.lyrics_on or self.info_on) and self.cur and not self.cur["t"].get("stream")
                  and not self.video.has_video)
        self.side_stack.setCurrentIndex(1 if self.info_on else 0)
        self.side_title.setText(tr_("Interpret") if self.info_on else tr_("Songtext"))
        if on == self.lyrics_box.isHidden():
            self.lyrics_box.setVisible(on)
            if on:
                self.lyrics_panel.lyrics_reset()
                if self.lyrics:
                    self.lyrics_panel.lyrics_pos(self.player.position())

    def load_lyrics(self, t, force=False):
        self._lyrics_tok += 1
        tok = self._lyrics_tok
        if (not t or not self.lyrics_on or t.get("stream")
                or Path(str(t.get("path", ""))).suffix.lower() in VIDEO_EXT):
            self.lyrics, self.lyrics_state, self._lyrics_path = None, "", None
            self.video.update()
            self._update_lyrics_panel()
            return
        key = (t.get("path"), t.get("title"), t.get("artist"))
        if not force and key == self._lyrics_path and self.lyrics_state in ("ok", "none", "loading"):
            return
        if force:
            try:
                (LYRICS_DIR / f"{_lyrics_key(t)}.json").unlink()
            except OSError:
                pass
        self._lyrics_path = key
        self.lyrics, self.lyrics_state = None, "loading"
        self.lyrics_reset()
        self._update_lyrics_panel()
        online = self.settings.value("online/lyrics", True, type=bool)
        info = dict(t)
        self.run_job(lambda: find_lyrics(info, online),
                     lambda res, tok=tok: self._lyrics_done(tok, res, ""),
                     lambda msg, tok=tok: self._lyrics_done(tok, None, msg))

    def _lyrics_done(self, tok, res, err):
        if tok != self._lyrics_tok:
            return                       # inzwischen läuft ein anderer Titel
        if res and res.get("synced"):
            res["_times"] = [ms for ms, _x in res["synced"]]
        self.lyrics = res
        self.lyrics_state = "ok" if res else "error" if err else "none"
        if err:
            self._lyrics_path = None     # beim nächsten Mal erneut versuchen
        self.lyrics_reset()
        if res and res.get("synced"):
            self.video.lyrics_pos(self.player.position())
            self.lyrics_panel.lyrics_pos(self.player.position())

    def save_lyrics_lrc(self):
        ly, t = self.lyrics, self.cur["t"] if self.cur else None
        if not (ly and ly.get("synced") and t):
            return
        target = Path(t["path"]).with_suffix(".lrc")
        lines = [f"[ar:{t.get('artist', '')}]", f"[ti:{t.get('title', '')}]", f"[al:{t.get('album', '')}]", ""]
        lines += [f"[{ms // 60000:02d}:{ms // 1000 % 60:02d}.{ms % 1000 // 10:02d}]{x}" for ms, x in ly["synced"]]
        try:
            target.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.flash(tr_("Gespeichert: {0}").format(target.name))
        except OSError as e:
            self.flash(tr_("Fehler: {0}").format(e))

    def toggle_play(self):
        if getattr(self, "_cast_deferred", None) is not None and getattr(self, "_cast_dev", None) is not None \
                and self.cur is not None:
            self._pending_pos = self._cast_deferred or None     # jetzt erst auf dem Gerät starten, an der alten Stelle
            self._cast_deferred = None
            self.play_entry(self.cur)
            return
        s = self.player.playbackState()
        if self._resume_ready and s == QMediaPlayer.StoppedState and self.cur is not None:
            self._resume_ready = False
            self._end_handled = False
            self.player.play()
            return
        if s == QMediaPlayer.PlayingState:
            self.player.pause()
        elif s == QMediaPlayer.PausedState:
            self.player.play()
        elif self.cur is not None:
            self.play_entry(self.cur)
        elif self.queue:
            self.play_entry(self.queue[0])
        else:
            self.play_all_visible()

    def stop(self):
        self.player.stop()

    def next_track(self, auto=False):
        if not self.queue:
            return
        i = self._cur_index()
        if auto and self._sleep_mode in ("track", "album"):
            nxt = self.queue[i + 1] if 0 <= i < len(self.queue) - 1 and not self.shuffle else None
            if self._sleep_mode == "track" or nxt is None or \
                    self._album_of(nxt["t"]) != self._sleep_album:
                self._sleep_stop_at(nxt)
                return
        if auto and self.cur is not None and self.cur["t"].get("stream"):
            # Sender hat von sich aus aufgehört: nicht einfach zum nächsten Sender springen
            self.player.stop(); self._playback_finished(); return
        if auto and self.repeat == 2 and self.cur is not None:
            self.play_entry(self.cur); return
        if self.shuffle and len(self.queue) > 1:
            pre = self._next_entry if auto else None
            ks = [k for k, x in enumerate(self.queue) if x is pre and k != i]
            j = ks[0] if ks else random.choice([k for k in range(len(self.queue)) if k != i])
        else:
            j = i + 1
            if j >= len(self.queue):
                if self.repeat == 1 or not auto:
                    j = 0
                else:
                    self.player.stop(); self._playback_finished(); return
        self.play_entry(self.queue[j])

    def prev_track(self):
        if self.player.position() > 3000 and not self._live():
            self.player.setPosition(0); return
        if self.queue:
            self.play_entry(self.queue[(self._cur_index() - 1) % len(self.queue)])

    def toggle_shuffle(self):
        self.shuffle = self.btn_shuffle.isChecked()
        self.settings.setValue("shuffle", self.shuffle)
        self._next_entry = None
        self._prepare_next()
        self._mpris_update()

    def cycle_repeat(self):
        self.repeat = (self.repeat + 1) % 3
        self.settings.setValue("repeat", self.repeat)
        self._prepare_next()
        self._update_repeat_btn()
        self._mpris_update()

    def _update_repeat_btn(self):
        self.btn_repeat.setChecked(self.repeat > 0)
        self.btn_repeat.setIcon(make_icon("repeat1" if self.repeat == 2 else "repeat", 20))
        self.btn_repeat.setToolTip([tr_("Wiederholen: aus"), tr_("Wiederholen: alle"), tr_("Wiederholen: einen Titel")][self.repeat])

    def _vol_icon(self):
        """Symbol passend zur Lautstärke: stumm oder 0 % durchgestrichen, sonst 1–3 Schallbögen."""
        v = self.vol.value() if hasattr(self, "vol") else 70
        if self.audio.isMuted() or v <= 0:
            return "mute"
        return "vol1" if v < 34 else "vol2" if v < 67 else "vol3"

    def _update_vol_icon(self):
        if hasattr(self, "btn_mute"):
            name = self._vol_icon()
            if name != getattr(self, "_vol_icon_name", None):
                self._vol_icon_name = name
                self.btn_mute.setIcon(make_icon(name, 20))

    def toggle_mute(self):
        m = not self.audio.isMuted()
        self.audio.setMuted(m)
        # Regler zeigt es mit (wie im WMP12): stumm → 0, wieder an → vorherige Lautstärke
        self.vol.blockSignals(True)
        if m:
            self._vol_before_mute = self.vol.value()
            self.vol.setValue(0)
        else:
            self.vol.setValue(getattr(self, "_vol_before_mute", None) or self.settings.value("volume", 70, type=int) or 70)
        self.vol.blockSignals(False)
        self._vol_icon_name = None
        self._update_vol_icon()

    def _set_volume(self, v):
        if self.audio.isMuted() and v > 0:            # Regler gezogen, während stumm: Ton wieder an
            self.audio.setMuted(False)
            self._vol_icon_name = None
        self.audio.setVolume((v / 100.0) ** 2)
        if not self.audio.isMuted():
            self.settings.setValue("volume", v)
        self._update_vol_icon()
        self._mpris_update()

    def _pos_changed(self, pos):
        if pos > 3000 and getattr(self, "_guard_set", False) and self.player.on_mpv_video():
            self._clear_video_guard()                # Video läuft stabil
            try:
                m = self.player.mv.m
                img = self.video.gl.img
                hell = ""
                if img is not None:
                    sm = img.scaled(32, 18)
                    hell = f", Bildhelligkeit {sum(sm.pixelColor(x, y).lightness() for x in range(32) for y in range(18)) / 576:.0f}/255"
                crash_note(f"mpv-Video läuft: {m.video_codec}, {m.width}×{m.height}, Decoder {m.hwdec_current}{hell}")
            except Exception:
                pass
        self._update_srt(pos)
        self._scrobble_pos(pos)
        if self.lyrics:
            if self.np_mode:
                self.video.lyrics_pos(pos)
            elif self.lyrics_box.isVisible():
                self.lyrics_panel.lyrics_pos(pos)
        if self.mini.isVisible():
            self.mini.set_pos(pos)
        if getattr(self, "mpris", None) and abs(pos - self.mpris.pos_us / 1000 - (time.monotonic() - self.mpris.pos_time) * 1000 * self.mpris.playing) > 1500:
            self.mpris.set_position(pos)
        d0 = self.player.duration()
        if d0 > 0 and pos >= d0 - 250 and not self._end_handled and not self._end_watchdog.isActive():
            self._end_watchdog.start()
        if not self.seek.isSliderDown():
            if not self._live():
                self.seek.setValue(pos)
            self._update_time(pos)
        d = self.player.duration()
        if not self._counted and self.cur and d > 0 and pos >= min(30000, d * 0.5):
            self._counted = True
            self.stats.add_play(self.cur["t"]["path"])
            self.jf_report_play(self.cur["t"])
            self.track_model.refresh()
            if self.state in ("auto:recent", "auto:top") and not self.np_mode:
                self._rerender_keep_scroll()              # gerade gezählter Titel gleich oben sichtbar

    def _state_changed(self, s):
        self.btn_play.set_playing(s == QMediaPlayer.PlayingState)
        self._update_vis()
        if self.mpris:
            self.mpris.set_position(self.player.position())
            self.mpris.update_all()
        self._state_hook(s)

    def update_sleep_guard(self, *_):
        playing = self.player.playbackState() == QMediaPlayer.PlayingState
        if not playing or not self.settings.value("system/no_sleep", True, type=bool):
            mode = None
        else:
            try:
                mode = "video" if self.player.hasVideo() else "audio"
            except Exception:
                mode = "audio"
        self.sleep_guard.set(mode)

    def _state_hook(self, s):
        self.update_sleep_guard()
        if s == QMediaPlayer.PlayingState and getattr(self, "_flash_err", False):
            self._flash_err = False                   # nächster Titel/Sender spielt: alte Fehlermeldung weg
            self._err_until = 0
            self._update_count()
        if s == QMediaPlayer.PlayingState and not getattr(self, "_ao_checked", False):
            self._ao_checked = True
            QTimer.singleShot(2000, self._check_audio_out)
        self._tray_update()
        if self.mini.isVisible():
            self.mini.refresh()

    def _check_audio_out(self):
        ao = self.player.audio_output()
        if ao:
            crash_note(f"Tonausgabe: {ao}")
        if ao == "null" and not os.environ.get("NEONOTE_AO"):
            self.flash(tr_("Keine Tonausgabe gefunden – die Wiedergabe läuft, aber ohne Ton. ") +
                       (tr_("Ist ein Ausgabegerät angeschlossen und aktiv?") if IS_WIN
                        else tr_("Läuft PipeWire bzw. PulseAudio?")), 10000)

    def _mpris_update(self):
        if getattr(self, "mpris", None):
            self.mpris.update_all()

    def show_window(self):
        if getattr(self, "mini", None) and self.mini.isVisible():
            self.mini.hide()
        if self.isHidden() or self.isMinimized():
            self.showMaximized() if self._mini_was_max else self.showNormal()
        self.raise_(); self.activateWindow()
        QTimer.singleShot(0, lambda: win_force_front(self))
        info = getattr(self, "_pending_whats_new", None)
        if info:
            self._pending_whats_new = None
            QTimer.singleShot(400, lambda: WhatsNewDialog(self, info).exec())

    # ── Systemleiste ──────────────────────────────────────────────────────
    def setup_tray(self):
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(app_icon(), self)
        m = QMenu()
        self.tray_menu = m
        self.tray_play = m.addAction(tr_("Wiedergabe"), self.toggle_play)
        m.addAction(tr_("Weiter"), self.next_track)
        m.addAction(tr_("Zurück"), self.prev_track)
        m.addMenu(self.build_sleep_menu(m))
        m.addSeparator()
        m.addAction(tr_("Mini-Player"), self.show_mini)
        m.addAction(tr_("NeoNote anzeigen"), self.show_window)
        m.addSeparator()
        m.addAction(tr_("Beenden"), lambda: self.quit_app("Menü „Beenden“ (Systemleiste)"))
        self.tray.setContextMenu(m)
        self.tray.activated.connect(self._tray_activated)
        self.tray.setToolTip(APP_NAME)
        self.tray.setVisible(self.settings.value("system/tray", True, type=bool))

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            if self.isVisible() and not self.isMinimized() and self.isActiveWindow():
                self.hide()
            else:
                self.show_window()
        elif reason == QSystemTrayIcon.MiddleClick:
            self.toggle_play()

    def _tray_update(self):
        if not getattr(self, "tray", None):
            return
        playing = self.player.playbackState() == QMediaPlayer.PlayingState
        self.tray_play.setText("Pause" if playing else tr_("Wiedergabe"))
        t = self.cur["t"] if self.cur else None
        self.tray.setToolTip(f"{disp(t['title'])} – {disp(t['artist'])}" if t else APP_NAME)

    # ── Mini-Player ───────────────────────────────────────────────────────
    def show_mini(self):
        if self._fs:
            self.toggle_fullscreen()
        self._mini_was_max = self.isMaximized()
        self.mini.refresh_style(); self.mini.refresh(); self.mini.set_pos(self.player.position())
        scr = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        self.mini.move(scr.right() - self.mini.width() - 24, scr.bottom() - self.mini.height() - 24)
        self.mini.show()
        self.hide()

    def leave_mini(self):
        self.mini.hide()
        self.show_window()

    # ── Tonspuren und Untertitel ──────────────────────────────────────────
    @staticmethod
    def _track_label(md, i):
        title = md.stringValue(QMediaMetaData.Key.Title)
        lang = md.value(QMediaMetaData.Key.Language)
        lname = ""
        try:
            if lang is not None and lang != QLocale.Language.AnyLanguage:
                lname = QLocale(QLocale.Language(lang)).nativeLanguageName()
                lname = lname[:1].upper() + lname[1:]
        except Exception:
            lname = ""
        if title and lname and lname.lower() in title.lower():
            lname = ""
        return " – ".join(x for x in (title, lname) if x) or f"Spur {i + 1}"

    def _external_subs(self):
        if not self.cur or self.cur["t"].get("stream"):
            return []
        pth = Path(self.cur["t"]["path"])
        try:
            return sorted(Path(x) for x in globmod.glob(globmod.escape(str(pth.with_suffix(""))) + "*.srt"))
        except OSError:
            return []

    def _tracks_changed(self):
        audio = self.player.audioTracks()
        subs = self.player.subtitleTracks()
        ext = self._external_subs()
        on_mv = self.player.on_mpv_video()
        if on_mv and not self.player.mv._tracks:
            return                            # Datei noch nicht geladen – mpv meldet die Spuren gleich
        if on_mv and self.sub_mode == "off" and self.player.activeSubtitleTrack() >= 0:
            self.sub_mode = "embedded"        # mpv hat eine als Standard markierte Spur (z. B. Forced) gewählt
        if self.sub_mode == "off" and not self._sub_auto_done:
            self._sub_auto_done = True
            exact = [x for x in ext if x.stem == Path(self.cur["t"]["path"]).stem] if self.cur else []
            if exact and self.settings.value("video/srt_auto", True, type=bool):
                self._load_srt(exact[0])
        if not self._lang_auto_done and (audio or subs):
            self._lang_auto_done = True
            if self._auto_pick_tracks(audio, subs):
                return
        m = QMenu(self)
        if audio:
            am = m.addMenu(tr_("Tonspur"))
            g = QActionGroup(am)
            for i, md in enumerate(audio):
                a = am.addAction(self._track_label(md, i)); a.setCheckable(True)
                a.setChecked(i == self.player.activeAudioTrack()); g.addAction(a)
                a.triggered.connect(lambda _=False, i=i, n=self._track_label(md, i): (
                    crash_note(f"Tonspur {i}: {n}"), self.player.setActiveAudioTrack(i)))
        sm = m.addMenu(tr_("Untertitel"))
        g2 = QActionGroup(sm)
        off = sm.addAction(tr_("Aus")); off.setCheckable(True); off.setChecked(self.sub_mode == "off"); g2.addAction(off)
        off.triggered.connect(self._subs_off)
        for i, md in enumerate(subs):
            bitmap = self._sub_is_bitmap(i, len(subs))
            label = self._track_label(md, i)
            if bitmap:
                label += "  " + tr_("(Bilduntertitel – noch nicht unterstützt)")
            a = sm.addAction(label); a.setCheckable(True); g2.addAction(a)
            a.setChecked(self.sub_mode == "embedded" and i == self.player.activeSubtitleTrack())
            a.setEnabled(not bitmap)
            a.triggered.connect(lambda _=False, i=i: self._subs_embedded(i))
        loaded = {str(t.get("external-filename")) for t in self.player.mv._tracks if t.get("external")} if on_mv else set()
        for f in ext:
            if str(f) in loaded:              # schon als Spur geladen (mpv)
                continue
            a = sm.addAction(tr_("Datei: {0}").format(f.name)); a.setCheckable(True); g2.addAction(a)
            a.setChecked(self.sub_mode == "srt" and self._srt_file == f)
            a.triggered.connect(lambda _=False, f=f: self._load_srt(f))
        sm.addSeparator()
        sm.addAction(tr_("Untertiteldatei laden…"), self._pick_srt)
        chapters = self.player.mv.chapters() if on_mv else []
        if len(chapters) > 1:
            cm = m.addMenu(tr_("Kapitel"))
            cur = self.player.mv.current_chapter()
            g3 = QActionGroup(cm)
            for i, (ms, title) in enumerate(chapters):
                name = title if title and not re.fullmatch(r"(?i)(chapter|kapitel)\s*\d+", title.split(":", 1)[-1].strip()) \
                    else tr_("Kapitel {0}").format(i + 1)
                a = cm.addAction(f"{name}\t{fmt_time(ms / 1000)}"); a.setCheckable(True); a.setChecked(i == cur)
                g3.addAction(a)
                a.triggered.connect(lambda _=False, i=i: self.goto_chapter(i))
        self.btn_tracks.setMenu(m)
        self.btn_tracks.setVisible(self.video.has_video or len(audio) > 1)

    # ── Einschlaf-Timer ───────────────────────────────────────────────────
    SLEEP_FADE = 10.0                 # Sekunden Ausblenden am Ende

    # ── Wiedergabegeschwindigkeit ─────────────────────────────────────────
    SPEEDS = (0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 1.75, 2.0)

    def build_speed_menu(self, parent):
        m = QMenu(tr_("Wiedergabegeschwindigkeit"), parent)
        g = QActionGroup(m)
        acts = []
        for x in self.SPEEDS:
            a = m.addAction(tr_("Normal") if x == 1.0 else f"{x:g}×".replace(".", "," if LANG == "de" else "."))
            a.setCheckable(True); g.addAction(a)
            a.triggered.connect(lambda _=False, x=x: self.set_speed(x))
            acts.append((x, a))

        def sync():
            bp = self.player.bitperfect
            for x, a in acts:
                a.setChecked(abs(x - self.player.speed) < 0.001)
                a.setEnabled(not bp or x == 1.0)
        m.aboutToShow.connect(sync)
        return m

    def set_speed(self, x):
        self.player.set_speed(x)
        self._update_speed_btn()
        if x != 1.0:
            self.flash(tr_("Wiedergabegeschwindigkeit: {0}").format(f"{x:g}×"), 2500)

    def _update_speed_btn(self):
        x = self.player.speed
        on = abs(x - 1.0) > 0.001 and not self.player.bitperfect
        self.btn_speed.setText(f"{x:g}×".replace(".", "," if LANG == "de" else "."))
        self.btn_speed.setToolTip(tr_("Wiedergabegeschwindigkeit – klicken zum Ändern"))
        self.btn_speed.setVisible(on)

    def build_sleep_menu(self, parent):
        m = QMenu(tr_("Einschlaf-Timer"), parent)
        m.setIcon(make_icon("moon", 16))
        g = QActionGroup(m)
        items = [(tr_("Aus"), None, None)] + [(tr_("Nach {0} Minuten").format(n), "time", n) for n in (15, 30, 45, 60, 90)]
        items += [(tr_("Eigene Zeit…"), "custom", None), (tr_("Nach diesem Titel"), "track", None),
                  (tr_("Nach diesem Album"), "album", None)]
        acts = []
        for i, (label, mode, mins) in enumerate(items):
            if i in (1, 7):
                m.addSeparator()
            a = m.addAction(label); a.setCheckable(mode != "custom"); g.addAction(a)
            a.triggered.connect(lambda _=False, mode=mode, mins=mins: self.set_sleep(mode, mins))
            acts.append((a, mode, mins))

        def sync():
            cur = getattr(self, "_sleep_mode", None)
            for a, mode, mins in acts:
                if mode == "time":
                    a.setChecked(cur == "time" and getattr(self, "_sleep_mins", None) == mins)
                elif mode != "custom":
                    a.setChecked(cur == mode)
        m.aboutToShow.connect(sync)
        return m

    def _album_of(self, t):
        return t.get("akey") or album_key(t.get("albumartist") or t["artist"], t["album"])

    def set_sleep(self, mode, mins=None):
        if mode == "custom":
            mins, ok = QInputDialog.getInt(self, tr_("Einschlaf-Timer"), tr_("Wiedergabe anhalten nach (Minuten):"),
                                           getattr(self, "_sleep_mins", None) or 120, 1, 24 * 60)
            if not ok:
                return
            mode = "time"
        self._sleep_restore_volume()
        self._sleep_mode, self._sleep_mins = mode, mins
        if mode == "time":
            self._sleep_end = time.monotonic() + mins * 60
            self._sleep_timer.start()
            self.flash(tr_("Einschlaf-Timer: Wiedergabe hält um {0} an.").format(
                QTime.currentTime().addSecs(mins * 60).toString("HH:mm")))
        elif mode in ("track", "album"):
            self._sleep_album = self._album_of(self.cur["t"]) if self.cur else None
            self._sleep_timer.stop()
            self.flash(tr_("Einschlaf-Timer: Wiedergabe hält nach diesem Titel an.") if mode == "track" else
                       tr_("Einschlaf-Timer: Wiedergabe hält nach diesem Album an."))
        else:
            self._sleep_timer.stop()
            self.flash(tr_("Einschlaf-Timer aus."))
        self._prepare_next()
        self._sleep_tick()

    def _sleep_tick(self):
        mode = self._sleep_mode
        if mode is None:
            self.btn_sleep.hide()
            return
        if mode == "time":
            rem = self._sleep_end - time.monotonic()
            if rem <= 0:
                self._sleep_finish()
                return
            self.btn_sleep.setText(f"{int(-(-rem // 60))} min" if rem >= 60 else f"0:{int(rem):02d}")
            self.btn_sleep.setToolTip(tr_("Einschlaf-Timer: hält um {0} an – klicken zum Ändern").format(
                QTime.currentTime().addSecs(int(rem)).toString("HH:mm")))
            if rem <= self.SLEEP_FADE and self.player.playbackState() == QMediaPlayer.PlayingState:
                if self._sleep_base is None:
                    self._sleep_base = self.audio.gain
                    self._sleep_timer.setInterval(100)            # gleichmäßig ausblenden
                self.audio.setVolume(self._sleep_base * max(0.0, rem / self.SLEEP_FADE))
        else:
            self.btn_sleep.setText(tr_("Titel") if mode == "track" else tr_("Album"))
            self.btn_sleep.setToolTip(tr_("Einschlaf-Timer: hält nach diesem Titel an – klicken zum Ändern")
                                      if mode == "track" else
                                      tr_("Einschlaf-Timer: hält nach diesem Album an – klicken zum Ändern"))
        self.btn_sleep.show()

    def _sleep_restore_volume(self):
        if getattr(self, "_sleep_base", None) is not None:
            self.audio.setVolume(self._sleep_base)
        self._sleep_base = None
        self._sleep_timer.setInterval(1000)

    def _sleep_finish(self):
        """Zeit abgelaufen: anhalten (nicht stoppen – morgen geht es an derselben Stelle weiter)."""
        if self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        self._sleep_restore_volume()
        self._sleep_mode = None
        self._sleep_timer.stop()
        self.btn_sleep.hide()
        self.flash(tr_("Gute Nacht – der Einschlaf-Timer hat die Wiedergabe angehalten."), 30000)
        self._prepare_next()

    def _sleep_stop_at(self, nxt):
        """Titel/Album zu Ende: nicht weiterspielen. Der nächste Titel steht bereit; „Abspielen“ startet ihn."""
        self.player.stop()
        if nxt is not None:
            self.cur = nxt
            self._show_now_playing(nxt["t"])
            self._mark_current()
        self._resume_ready = False
        self._sleep_mode = None
        self.btn_sleep.hide()
        self.flash(tr_("Gute Nacht – der Einschlaf-Timer hat die Wiedergabe angehalten."), 30000)

    def goto_chapter(self, i):
        if self.player.on_mpv_video():
            try:
                self.player.mv.m.chapter = i
            except Exception:
                pass

    def step_chapter(self, d):
        """Vorheriges/nächstes Kapitel (Bild↑/Bild↓) – nur bei Videos über mpv."""
        if self.player.on_mpv_video() and self.player.mv.chapters():
            try:
                self.player.mv.m.command("add", "chapter", d)
            except Exception:
                pass

    def _sub_is_bitmap(self, i, count):
        """Ist Untertitelspur i ein Bild-Untertitel (PGS, VobSub, DVB)? Daran stürzt Qt Multimedia ab.
        Nur sicher, wenn NeoNote in der Datei genauso viele Untertitelspuren findet wie Qt."""
        t = self.cur["t"] if self.cur else None
        if not t or t.get("remote") or t.get("stream") or self.player.on_mpv_video():
            return False                  # mpv zeigt Bild-Untertitel selbst an
        codecs = mkv_subtitle_codecs(t["path"])
        return len(codecs) == count and 0 <= i < count and codecs[i].startswith(BITMAP_SUB_CODECS)

    @staticmethod
    def _md_lang(md):
        try:
            lang = md.value(QMediaMetaData.Key.Language)
            if lang is None:
                return None
            lang = QLocale.Language(lang) if not isinstance(lang, QLocale.Language) else lang
            return None if lang == QLocale.Language.AnyLanguage else lang
        except Exception:
            return None

    def _auto_pick_tracks(self, audio, subs):
        """Bevorzugte Tonspur und Untertitel nach den Video-Einstellungen wählen. True, wenn umgeschaltet wurde."""
        st = self.settings
        want_a = st.value("video/audio_lang", "")
        ai = self.player.activeAudioTrack()
        if want_a and len(audio) > 1:
            la = QLocale(want_a).language()
            for i, md in enumerate(audio):
                if self._md_lang(md) == la:
                    if i != ai:
                        self.player.setActiveAudioTrack(i)
                    ai = i
                    break
        mode = st.value("video/subs", "off")
        if mode == "off" or self.sub_mode != "off" or not subs:
            return False
        ls = QLocale(st.value("video/sub_lang", "") or LANG).language()
        if mode == "foreign":
            cur_a = self._md_lang(audio[ai]) if 0 <= ai < len(audio) else None
            if cur_a is None or cur_a == ls:
                return False
        for i, md in enumerate(subs):
            if self._md_lang(md) == ls and not self._sub_is_bitmap(i, len(subs)):
                self._subs_embedded(i)
                return True
        return False

    def _subs_off(self):
        self.sub_mode = "off"; self._srt = None; self._srt_file = None
        self.player.setActiveSubtitleTrack(-1)
        self.video.set_subtitle("")
        self._tracks_changed()

    def _subs_embedded(self, i):
        if self._sub_is_bitmap(i, len(self.player.subtitleTracks())):
            self.flash(tr_("Bilduntertitel (z. B. von Blu-rays) kann NeoNote noch nicht anzeigen."))
            return
        try:
            crash_note(f"Untertitel {i}: {self._track_label(self.player.subtitleTracks()[i], i)}")
        except Exception:
            crash_note(f"Untertitel {i}")
        self._srt = None; self._srt_file = None
        self.sub_mode = "embedded"
        self.player.setActiveSubtitleTrack(i)
        self._tracks_changed()

    def _load_srt(self, f):
        if self.player.on_mpv_video():        # mpv lädt und zeichnet die Datei selbst (auch .ass, .vtt …)
            try:
                self.player.mv.add_subtitle_file(f)
            except Exception as e:
                self.flash(tr_("Untertitel konnten nicht geladen werden: {0}").format(e))
                return
            self.sub_mode, self._srt, self._srt_file = "embedded", None, None
            self.video.set_subtitle("")
            return
        try:
            cues = parse_srt(f)
        except OSError as e:
            self.flash(tr_("Untertitel konnten nicht geladen werden: {0}").format(e))
            return
        self.player.setActiveSubtitleTrack(-1)
        self.sub_mode, self._srt, self._srt_file = "srt", cues, Path(f)
        self._srt_starts = [c[0] for c in cues]
        self._update_srt(self.player.position())
        if self.btn_tracks.menu():
            QTimer.singleShot(0, self._tracks_changed)

    def _pick_srt(self):
        start = str(Path(self.cur["t"]["path"]).parent) if self.cur and not self.cur["t"].get("stream") else str(Path.home())
        fn, _ = QFileDialog.getOpenFileName(self, tr_("Untertitel laden"), start, tr_("Untertitel (*.srt)"))
        if fn:
            self._load_srt(fn)

    def _update_srt(self, pos):
        if self.sub_mode != "srt" or not self._srt:
            return
        i = bisect.bisect_right(self._srt_starts, pos) - 1
        text = self._srt[i][2] if i >= 0 and pos <= self._srt[i][1] else ""
        self.video.set_subtitle(text)

    # ── Updates ──────────────────────────────────────────────────────────
    def _auto_update_check(self):
        mode = self.settings.value("update/check", "daily")
        if mode == "never":
            return
        last = float(self.settings.value("update/last_check", 0) or 0)
        gap = {"start": 0, "daily": 20 * 3600, "weekly": 6.5 * 86400}.get(mode, 20 * 3600)
        if time.time() - last >= gap:
            self.check_updates(manual=False)

    def check_updates(self, manual=False, report=None):
        """Neueste Version auf GitHub nachsehen. report: Rückruf für einen Statustext (Einstellungen, „Über“)."""
        if self._update_checker is not None and self._update_checker.isRunning():
            return
        if APP_BUILD:                                  # automatischer Testbau: ist immer neuer als jede Release
            if report:
                try:
                    report(tr_("Testversion ({0}) – hier gibt es keine Update-Hinweise.").format(APP_BUILD))
                except RuntimeError:
                    pass
            return
        if report:
            raw = report

            def report(text):                          # Einstellungen evtl. inzwischen geschlossen
                try:
                    raw(text)
                except RuntimeError:
                    pass
            report(tr_("Suche nach Updates …"))
        th = UpdateCheck(self, beta=self.settings.value("update/beta", False, type=bool))
        self._update_checker = th

        def ok(info):
            self.settings.setValue("update/last_check", time.time())
            if not is_newer(info["version"]):
                if report:
                    report(tr_("NeoNote ist auf dem neuesten Stand ({0}).").format(version_label()))
                return
            if report:
                report((tr_("Testversion {0} ist verfügbar.") if info.get("beta") else
                        tr_("Version {0} ist verfügbar.")).format(info["version"]))
            self._update_found(info, manual)

        def bad(e):
            if report:
                why = str(e).strip()[:120]
                report(tr_("Keine Verbindung zu GitHub – bitte später noch einmal versuchen.")
                       + (f"\n({why})" if why else ""))

        th.result.connect(ok); th.failed.connect(bad)
        th.start()

    def _update_can_install(self, info):
        """Kann NeoNote das Update selbst installieren? Windows-Installer oder Arch-Zip.
        Aus dem AUR installiert: reguläre Versionen kommen per yay, Testversionen (nur als Zip) holt NeoNote selbst."""
        if arch_package_install() and arch_package_source() == "aur" and not is_beta(info["version"]):
            return False
        return bool(((IS_WIN and getattr(sys, "frozen", False)) or arch_package_install())
                    and self._update_asset(info)[0])

    def _update_asset(self, info):
        if not IS_WIN:                                 # Arch-Paket: die Zip der Release
            name = f"neonote-{info['version']}-linux-arch.zip"
            if name in info["assets"]:
                return name, info["assets"][name]
            for n, x in info["assets"].items():
                if n.lower().endswith("-linux-arch.zip"):
                    return n, x
            return None, None
        name = f"NeoNote-Setup-{info['version']}.exe"
        a = info["assets"].get(name)
        if a is None:   # sonst irgendein Windows-Installer der Release
            for n, x in info["assets"].items():
                if n.lower().startswith("neonote-setup") and n.lower().endswith(".exe"):
                    return n, x
            return None, None
        return name, a

    def _update_bar_wanted(self):
        return self._update_info is not None and not self.np_mode and not getattr(self, "_update_dismissed", False)

    def show_crash_report(self):
        """War der letzte Start ein Absturz? Dann Bericht anbieten (nur bei echten Hinweisen, nicht nach taskkill)."""
        prev = globals().get("_PREV_UNCLEAN")
        if not prev or not self.isVisible():
            return
        report = crash_report_text()
        if not (prev["fatal"] or prev.get("events") or SAFE_MODE == "nach Absturz"):
            return
        CrashReportDialog(self, report, SAFE_MODE == "nach Absturz").exec()

    def show_whats_new_after_update(self):
        """Nach einem Update einmal zeigen, was neu ist (abschaltbar unter Einstellungen ▸ Über)."""
        last = self.settings.value("ui/last_version", "")
        self.settings.setValue("ui/last_version", APP_VERSION)
        if not last or last == APP_VERSION or not self.settings.value("ui/whats_new", True, type=bool):
            return
        if version_tuple(APP_VERSION) <= version_tuple(last):
            return
        th = ReleaseNotesFetch(APP_VERSION, self)
        self._notes_fetch = th

        def show(info):
            if self.isVisible():
                WhatsNewDialog(self, info).exec()
            else:                                   # vorgeladen im Hintergrund: beim ersten Öffnen zeigen
                self._pending_whats_new = info
        th.result.connect(show)
        th.start()

    def _update_found(self, info, manual):
        self._update_info = info
        self._update_dismissed = False
        can_install = self._update_can_install(info)
        if can_install:
            self.update_go.setText(tr_("Jetzt aktualisieren")); self.update_go.show()
        elif not IS_WIN and installed_by_package():
            self.update_go.hide()
        else:
            self.update_go.setText(tr_("Zur Downloadseite")); self.update_go.show()
        if can_install and self._update_file and Path(self._update_file).exists():
            self._update_ready()
        else:
            msg = tr_("NeoNote {0} ist verfügbar.").format(info["version"])
            if not IS_WIN and installed_by_package() and not can_install:
                msg += " " + (tr_("Aktualisieren über Discover oder „flatpak update“.") if FLATPAK_ID else
                              tr_("Aktualisieren über die Paketverwaltung (z. B. „yay -Syu“)."))
            self.update_lbl.setText(msg)
            if can_install and not manual and self.settings.value("update/mode", "notify") == "auto":
                self._download_update(install_now=False)
        self.update_bar.setVisible(self._update_bar_wanted())

    def _update_action(self):
        info = self._update_info
        if not info:
            return
        if not self._update_can_install(info):
            QDesktopServices.openUrl(QUrl(info.get("url") or RELEASES_URL))
            return
        if self._update_file and Path(self._update_file).exists():
            self._install_update(restart=True)
        else:
            self._download_update(install_now=True)

    def _download_update(self, install_now):
        if self._update_dl is not None and self._update_dl.isRunning():
            self._update_install_now = self._update_install_now or install_now
            return
        name, a = self._update_asset(self._update_info)
        if not a:
            return
        self._update_install_now = install_now
        th = UpdateDownload(a["url"], name, a["size"], a["digest"])
        self._update_dl = th
        self.update_lbl.setText(tr_("Lade NeoNote {0} herunter …").format(self._update_info["version"]))
        self.update_prog.setRange(0, 0); self.update_prog.show(); self.update_go.setEnabled(False)

        def prog(got, total):
            if total:
                self.update_prog.setRange(0, total); self.update_prog.setValue(got)

        def done(path):
            self._update_file = path
            self.update_prog.hide(); self.update_go.setEnabled(True)
            if self._update_install_now:
                self._install_update(restart=True)
            else:
                self._update_ready()

        def bad(e):
            self.update_prog.hide(); self.update_go.setEnabled(True)
            self.update_lbl.setText(tr_("Das Update konnte nicht geladen werden: {0}").format(e))

        th.progress.connect(prog); th.done.connect(done); th.failed.connect(bad)
        th.start()

    def _update_ready(self):
        if not IS_WIN:                                 # Linux: Installation braucht das Terminal (Passwort)
            self.update_lbl.setText(tr_("NeoNote {0} ist geladen.").format(self._update_info["version"]))
            self.update_go.setText(tr_("Jetzt installieren")); self.update_go.show()
            return
        self.update_lbl.setText(tr_("NeoNote {0} ist geladen und wird beim Beenden installiert.").format(
            self._update_info["version"]))
        self.update_go.setText(tr_("Jetzt neu starten")); self.update_go.show()

    def _install_update(self, restart):
        f = self._update_file
        if not (f and Path(f).exists()):
            return
        if not IS_WIN:
            if not restart:                            # beim Beenden nicht still installieren – geht nur im Terminal
                return
            try:
                linux_run_update(f, self._update_info["version"])
            except Exception as e:
                self.update_lbl.setText(tr_("Das Update konnte nicht gestartet werden: {0}").format(e))
                return
            self._update_file = None
            self.update_lbl.setText(tr_("Das Update läuft im Terminalfenster – NeoNote startet danach neu."))
            return
        self._update_file = None
        try:
            win_run_update(f, restart)
        except Exception as e:
            self.update_lbl.setText(tr_("Das Update konnte nicht gestartet werden: {0}").format(e))
            return
        if restart:
            self.quit_app("Update wird installiert")
            QApplication.instance().quit()

    def _close_by(self, why):
        # Gerade ein Dialog (z. B. die Einstellungen) zugegangen? Dann war der Klick wohl für dessen ✕ gedacht
        # und ist beim Ausblenden auf unserem ✕ darunter gelandet – nicht gleich NeoNote beenden.
        if time.monotonic() - getattr(self, "_dialog_closed_at", 0.0) < 0.8:
            crash_note(f"Klick auf {why} ignoriert – ein Dialog war gerade erst zugegangen")
            return
        self._quit_why = why
        self.close()

    def quit_app(self, why=""):
        self._really_quit = True
        if why:
            self._quit_why = why
        elif not getattr(self, "_quit_why", ""):
            import inspect
            caller = inspect.stack()[1].function if len(inspect.stack()) > 1 else "?"
            self._quit_why = f"Beenden aus NeoNote ({caller})"
        self.close()

    def restart_app(self):
        """Neustart (z. B. nach dem mpv-Download): neue Instanz wartet, bis diese beendet ist."""
        if getattr(sys, "frozen", False):
            QProcess.startDetached(sys.executable, ["--restart"])
        else:
            QProcess.startDetached(sys.executable, [os.path.abspath(__file__), "--restart"])
        self.quit_app("Neustart")
        QApplication.instance().quit()

    def _meta_changed(self):
        if self.video.has_video:
            self._auto_fit_soon()
        if not (self.cur and self.cur["t"].get("stream")):
            return
        md = self.player.metaData()
        title = ""
        for key in (QMediaMetaData.Key.Title, QMediaMetaData.Key.Description, QMediaMetaData.Key.Comment):
            v = md.stringValue(key)
            if v and v != self.cur["t"]["title"]:
                title = v
                break
        if title != self.stream_title:
            self.stream_title = title
            self.np_artist.setText(title or tr_("Internetradio"))
            self.video.update()
            if getattr(self, "mpris", None):
                self.mpris.update_track()

    def _user_seek(self, v):
        self.player.setPosition(v)
        if getattr(self, "mpris", None):
            self.mpris.set_position(v, seeked=True)

    def _update_time(self, pos):
        if self._live() if hasattr(self, "player") else False:
            txt = tr_("Live · {0}").format(fmt_time(max(0, pos) / 1000))     # Radio: wie lange schon gehört
            if self.seek.maximum() or self.seek.isEnabled():
                self.seek.setRange(0, 0); self.seek.setEnabled(False)
            if txt != self.lbl_time.text():
                self._fit_time_width(pos >= 3600 * 1000)
                self.lbl_time.setText(txt)
            return
        d = max(0, self.player.duration()) if hasattr(self, "player") else 0
        if self._time_mode and d > 0:
            left = f"-{fmt_time(max(0, d - pos) / 1000)}"
        else:
            left = fmt_time(pos / 1000)
        txt = left if (self._time_mode == 2 and d > 0) else f"{left} / {fmt_time(d / 1000)}"
        if txt != self.lbl_time.text():
            self._fit_time_width(d >= 3600 * 1000)
            self.lbl_time.setText(txt)

    def _fit_time_width(self, hours):
        """Breite der Zeitanzeige: fest je nach Format (mit/ohne Stunden), damit nichts springt oder abgeschnitten wird."""
        key = (hours, self._time_mode, self.lbl_time.font().toString())
        if key == getattr(self, "_time_w_key", None):
            return
        self._time_w_key = key
        tmpl = "0:00:00 / 0:00:00" if hours else "00:00 / 00:00"
        if self._time_mode:
            tmpl = "-" + tmpl      # gleiche Breite auch bei „nur Restzeit“, damit die Knöpfe nicht wandern
        self.lbl_time.ensurePolished()
        fm = self.lbl_time.fontMetrics()
        live = tr_("Live · {0}").format("0:00:00" if hours else "00:00")
        self.lbl_time.setFixedWidth(max(fm.horizontalAdvance(tmpl), fm.horizontalAdvance(live)) + 10)

    # ── Waveform unten links ─────────────────────────────────────────────
    def _show_wave(self):
        if self._vis_mode == "wave":
            return True
        if self._vis_mode == "cover":
            return False
        t = self.cur["t"] if self.cur else None          # auto: Waveform, wenn es kein echtes Cover gibt
        return bool(t) and not t.get("cover")

    def _update_vis(self):
        self._update_np_vis()
        wave = self._show_wave()
        self.np_wave.setVisible(wave); self.np_cover.setVisible(not wave)
        playing = self.player.playbackState() == QMediaPlayer.PlayingState if hasattr(self, "player") else False
        if wave and playing:
            self._vis_timer.start()
        else:
            self._vis_timer.stop()
            if not playing:
                self.np_wave.reset()

    # ── Visualisierung in „Wird gespielt“ ─────────────────────────────────
    def set_vis_style(self, style):
        self.vis_style = style
        self.settings.setValue("ui/vis_style", style)
        if style == "off":
            self.video.vis_push(None)
        self._update_np_vis()
        self.video.update()

    def cycle_vis_style(self):
        order = ["off", "bars", "waves"]
        self.set_vis_style(order[(order.index(self.vis_style) + 1) % 3 if self.vis_style in order else 1])

    def _update_np_vis(self):
        if not getattr(self, "player", None):
            return
        playing = self.player.playbackState() == QMediaPlayer.PlayingState
        want = (self.vis_style != "off" and self.np_mode and not self.video.has_video and self.cur is not None
                and not self.player.bitperfect and (self.player.on_mpv() or self.player.cast is not None))
        self.player.set_vis_bands(want)
        if want and playing:
            self._bvis_timer.start()
        else:
            self._bvis_timer.stop()
            if not want:
                self.video.vis_push(None)

    def _bvis_tick(self):
        b = self.player.bands()
        self.video.vis_push(b if b is not None else [0.0] * 9)

    def _toggle_vis(self):
        self._vis_mode = "cover" if self._show_wave() else "wave"
        self.settings.setValue("ui/vis_mode", self._vis_mode)
        self._update_vis()

    def _vis_tick(self):
        self.np_wave.push(self.player.level())

    def _toggle_remaining(self):
        self._time_mode = (self._time_mode + 1) % 3
        self.settings.setValue("ui/time_mode", self._time_mode)
        self._update_time(self.player.position() if self._live() else self.seek.value())

    def _live(self):
        """Läuft gerade ein Radiosender (Live-Stream ohne feste Länge)?"""
        return bool(self.cur and self.cur["t"].get("stream"))

    def _dur_changed(self, d):
        live = self._live()
        self.seek.setRange(0, 0 if live else d)              # Radio: kein Spulen, der Punkt bleibt links
        self.seek.setEnabled(d > 0 and not live)
        if self.mini.isVisible():
            self.mini.refresh()
        self._mpris_update()
        self._update_time(self.player.position() if live else self.seek.value())

    def _status_changed(self, s):
        if s == QMediaPlayer.LoadedMedia and self._pending_pos:
            self.player.setPosition(self._pending_pos)
            if getattr(self, "_resume_note", 0) == self._pending_pos:
                self.flash(tr_("Weiter bei {0} – wo du aufgehört hast. Zum Anfang: Fortschrittsbalken ganz nach links.")
                           .format(fmt_time(self._pending_pos / 1000)), 8000)
            self._resume_note = 0
            self._pending_pos = None
        if s == QMediaPlayer.EndOfMedia:
            if self.cur is not None and not self.cur["t"].get("stream"):
                self.stats.set_resume(self.cur["t"]["path"], 0)      # zu Ende geschaut: nächstes Mal von vorn
            self._track_ended()

    def _track_ended(self):
        if self._end_handled:
            return
        self._end_handled = True
        self.next_track(auto=True)

    def _end_watchdog_check(self):
        d = self.player.duration()
        if (d > 0 and self.player.position() >= d - 250
                and self.player.playbackState() == QMediaPlayer.PlayingState):
            self._track_ended()

    def close_action(self):
        """Was der Schließen-Button tut: „quit“, „tray“ (Musik läuft weiter) oder „tray_pause“."""
        a = self.settings.value("system/close_action", "", type=str)
        if a in ("quit", "tray", "tray_pause"):
            return a
        return "tray" if self.settings.value("system/close_to_tray", False, type=bool) else "quit"

    def closeEvent(self, e):
        why = getattr(self, "_quit_why", "") or (
            "Fenster geschlossen (von außen: ✕, Alt+F4, Taskleiste oder System)" if e.spontaneous()
            else "Fenster geschlossen (im Programm)")
        self._quit_why = ""
        action = self.close_action()
        if (not self._really_quit and getattr(self, "tray", None) and self.tray.isVisible()
                and action != "quit"):
            crash_note(f"In die Systemleiste: {why}")
            if action == "tray_pause" and self.player.playbackState() == QMediaPlayer.PlayingState:
                self.toggle_play()
                crash_note("Musik pausiert, weil das Fenster geschlossen wurde")
            if self.video.has_video:                    # Fenster zu = Video zu; nur Musik läuft im Hintergrund weiter
                self.player.stop()
                if self.np_mode:
                    self.exit_np_mode()
                crash_note("Video beendet, weil das Fenster geschlossen wurde (NeoNote läuft in der Systemleiste weiter)")
            self.hide()
            e.ignore()
            if not self.settings.value("system/tray_hint_shown", False, type=bool):
                self.settings.setValue("system/tray_hint_shown", True)
                self.tray.showMessage(APP_NAME, tr_("NeoNote läuft in der Systemleiste weiter."), app_icon(), 4000)
            return
        crash_note(f"Beenden: {why}")
        self.mini.close()
        if getattr(self, "_log_dlg", None) is not None:
            self._log_dlg.close()
        if getattr(self, "tray", None):
            self.tray.hide()
        self.save_session()
        # Fenstergröße, -position und zuletzt geöffnete Ansicht merken
        if not self._fs:
            self.settings.setValue("window/geometry", self.saveGeometry())
            self.settings.setValue("window/maximized", self.isMaximized())
            in_np = bool(self.np_mode and not self.isMaximized())
            if in_np:
                self.settings.setValue("window/geo_np", self.geometry())
            self.settings.setValue("window/closed_in_np", in_np)
        if self.state and not str(self.state).startswith(("search", "np", "playing")):
            self.settings.setValue("session/view", self.state)
        self._save_history()
        if self.mpris:
            self.mpris.stop()
        self.player.shutdown()
        if self.covers.loader is not None:
            self.covers.loader.stop()
        if IS_WIN and self._update_file and Path(self._update_file).exists():   # „beim Beenden installieren“
            self._install_update(restart=False)
        self.sleep_guard.set(None)
        self.settings.setValue("layout/splitter", self.split.saveState())
        self.settings.setValue("trackview/header", self.tracks.header().saveState())
        self.stats.save()
        if self.batch:
            self.batch.requestInterruption(); self.batch.wait(3000)
        for j in list(self._jobs):
            j.wait(3000)
        if self.scanner:
            self.scanner.requestInterruption(); self.scanner.wait(2000)
        super().closeEvent(e)


# ════════════════════════════════════════════════════════════════════════════
#  Stylesheets (werden aus dem Farbschema erzeugt)
# ════════════════════════════════════════════════════════════════════════════
def build_palette():
    pal = QPalette()
    for role, col in ((QPalette.Window, T.solid), (QPalette.Base, mix(T.solid, T.ovc, 0.03)),
                      (QPalette.AlternateBase, mix(T.solid, T.ovc, 0.06)), (QPalette.Button, mix(T.solid, T.ovc, 0.06)),
                      (QPalette.Text, T.fg), (QPalette.WindowText, T.fg), (QPalette.ButtonText, T.fg),
                      (QPalette.Highlight, T.accent), (QPalette.HighlightedText, QColor("white")),
                      (QPalette.ToolTipBase, T.solid), (QPalette.ToolTipText, T.fg),
                      (QPalette.PlaceholderText, T.dim), (QPalette.Link, T.accent)):
        pal.setColor(role, col)
    return pal


def _ova(a):
    """Hintergrundfarbe des Schemas mit Deckkraft a – für Overlays über dem Video."""
    c = mix(T.bg, QColor("#000000"), 0.25) if T.dark else QColor(T.bg)
    c.setAlphaF(a)
    return c


def _combo_arrow(color):
    """Kleiner Pfeil nach unten für Auswahllisten (als Bild, weil Stylesheets ihn sonst nicht zeigen)."""
    key = QColor(color).name(QColor.HexArgb).lstrip("#")
    path = DATA_DIR / "ui" / f"combo-arrow-{key}.png"
    if not path.exists():
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            pm = QPixmap(20, 20); pm.fill(Qt.transparent)
            p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
            pen = QPen(QColor(color), 2.2); pen.setCapStyle(Qt.RoundCap); pen.setJoinStyle(Qt.RoundJoin)
            p.setPen(pen); p.drawPolyline([QPointF(5, 7.5), QPointF(10, 12.5), QPointF(15, 7.5)])
            p.end(); pm.save(str(path))
        except Exception:
            return ""
    return path.as_posix()


def common_rules():
    """Regeln für Bedienelemente – gelten im Fenster und in Dialogen."""
    fg, dim, acc = css(T.fg), css(T.dim), css(T.accent)
    arrow = _combo_arrow(T.fg)
    return f"""
QToolButton {{ background: transparent; border: none; border-radius: 4px; padding: 5px; color: {fg}; }}
QToolButton:hover {{ background: {css(T.ov(0.08))}; }}
QToolButton:pressed {{ background: {css(T.ov(0.14))}; }}
QToolButton:checked {{ background: {css(T.acc(0.25))}; }}
QToolButton::menu-indicator {{ image: none; }}
QPushButton {{ background: {css(T.ov(0.07))}; border: 1px solid {css(T.ov(0.10))}; border-radius: 4px;
               padding: 6px 14px; color: {fg}; }}
QPushButton:hover {{ background: {css(T.ov(0.12))}; }}
QPushButton:default {{ background: {acc}; border-color: {acc}; color: {css(T.on_acc)}; }}
QSlider {{ background: transparent; }}
QSlider::groove:horizontal {{ height: 4px; background: {css(T.ov(0.14))}; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {acc}; border-radius: 2px; }}
QSlider::handle:horizontal {{ width: 12px; height: 12px; margin: -4px 0; border-radius: 6px; background: {fg}; }}
QSlider::handle:horizontal:hover {{ background: {css(T.accent.lighter(130))}; }}
QSlider::groove:vertical {{ width: 4px; background: {css(T.ov(0.14))}; border-radius: 2px; }}
QSlider::add-page:vertical {{ background: {acc}; border-radius: 2px; }}
QSlider::sub-page:vertical {{ background: {css(T.ov(0.14))}; border-radius: 2px; }}
QSlider::handle:vertical {{ width: 14px; height: 14px; margin: 0 -5px; border-radius: 7px; background: {fg}; }}
QSlider::handle:vertical:hover {{ background: {css(T.accent.lighter(130))}; }}
QComboBox {{ background: {css(T.ov(0.07))}; border: 1px solid {css(T.ov(0.12))}; border-radius: 4px;
             padding: 4px 10px; color: {fg}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox::down-arrow {{ image: url("{arrow}"); width: 13px; height: 13px; }}
QComboBox::down-arrow:on {{ top: 1px; }}
QComboBox QAbstractItemView {{ background: {css(T.solid)}; color: {fg}; border: 1px solid {css(T.ov(0.15))};
             selection-background-color: {css(T.acc(0.4))}; outline: 0; }}
QCheckBox {{ color: {fg}; spacing: 8px; background: transparent; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 3px; border: 1px solid {css(T.ov(0.3))};
             background: {css(T.ov(0.05))}; }}
QCheckBox::indicator:checked {{ background: {acc}; border-color: {acc}; }}
QLabel#hint {{ color: {dim}; font-size: 9pt; }}
QMenu {{ background: {css(T.solid)}; color: {fg}; border: 1px solid {css(T.ov(0.14))}; padding: 4px; }}
QMenu::item {{ padding: 6px 26px 6px 22px; border-radius: 3px; background: transparent; }}
QMenu::item:selected {{ background: {css(T.acc(0.35))}; }}
QMenu::separator {{ height: 1px; background: {css(T.ov(0.12))}; margin: 4px 8px; }}
QMenu::indicator {{ width: 14px; height: 14px; left: 4px; }}
QMenu::section {{ color: {dim}; padding: 4px 8px; }}
QToolTip {{ background: {css(T.solid)}; color: {fg}; border: 1px solid {css(T.ov(0.18))}; padding: 4px 6px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {css(T.ov(0.18))}; min-height: 30px; border-radius: 3px; margin: 2px; }}
QScrollBar::handle:vertical:hover {{ background: {css(T.ov(0.30))}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 0; }}
QScrollBar::handle:horizontal {{ background: {css(T.ov(0.18))}; min-width: 30px; border-radius: 3px; margin: 2px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
"""


def app_style():
    return f"""
QDialog, QMessageBox {{ background: {css(T.solid)}; color: {css(T.fg)}; }}
QDialog[nnGlass="true"], QMessageBox[nnGlass="true"] {{ background: transparent; }}
QFrame#glassTitle {{ background: transparent; border: none; }}
QLabel#glassTitleText {{ color: {css(T.fg)}; font-weight: 600; background: transparent; }}
QToolButton#glassClose {{ border: none; border-radius: 4px; padding: 5px 8px; background: transparent; }}
QToolButton#glassClose:hover {{ background: #e81123; }}
QToolButton#glassClose:pressed {{ background: #b50e1c; }}
QDialog QLabel, QMessageBox QLabel {{ color: {css(T.fg)}; background: transparent; }}
QLineEdit {{ background: {css(T.ov(0.06))}; border: 1px solid {css(T.ov(0.12))}; border-radius: 4px; padding: 5px; color: {css(T.fg)}; }}
QLineEdit:focus {{ border-color: {css(T.accent)}; }}
QLineEdit, QPlainTextEdit, QTextEdit, QTextBrowser {{ selection-background-color: {css(T.accent)}; selection-color: #ffffff; }}
QAbstractItemView QLineEdit {{ background: {css(T.solid)}; color: {css(T.fg)}; border: 1px solid {css(T.accent)};
             border-radius: 3px; padding: 0px 4px; margin: 0px; }}
QTabWidget::pane {{ border: 1px solid {css(T.ov(0.10))}; border-radius: 4px; top: -1px; }}
QTabBar::tab {{ background: transparent; color: {css(T.dim)}; padding: 7px 16px; border: none;
               border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {css(T.fg)}; border-bottom: 2px solid {css(T.accent)}; }}
QTabBar::tab:hover {{ color: {css(T.fg)}; }}
QDialog QListWidget, QDialog QTreeWidget {{ background: {css(T.ov(0.04))}; border: 1px solid {css(T.ov(0.10))};
               border-radius: 4px; color: {css(T.fg)}; outline: 0; }}
QDialog QTreeWidget::item:selected, QDialog QListWidget::item:selected {{ background: {css(T.acc(0.35))}; color: {css(T.fg)}; }}
QDialog QListWidget::indicator {{ width: 14px; height: 14px; border-radius: 3px; border: 1px solid {css(T.ov(0.35))};
               background: {css(T.ov(0.05))}; }}
QDialog QListWidget::indicator:checked {{ background: {css(T.accent)}; border-color: {css(T.accent)}; }}
QDialog QHeaderView::section {{ background: transparent; color: {css(T.dim)}; border: none;
               border-bottom: 1px solid {css(T.ov(0.10))}; padding: 4px 6px; }}
QRadioButton {{ color: {css(T.fg)}; spacing: 8px; background: transparent; }}
QRadioButton::indicator {{ width: 14px; height: 14px; border-radius: 8px; border: 1px solid {css(T.ov(0.3))}; }}
QRadioButton::indicator:checked {{ background: {css(T.accent)}; border: 3px solid {css(T.solid)}; }}
QLabel#coverbox {{ background: {css(T.ov(0.05))}; border: 1px solid {css(T.ov(0.10))}; color: {css(T.dim)}; }}
QDialog QPushButton:disabled {{ color: {css(T.dim)}; background: {css(T.ov(0.03))}; }}
""" + common_rules()


def main_style():
    fg, dim, acc = css(T.fg), css(T.dim), css(T.accent)
    line = css(T.ov(0.08))
    # nahtlos: keine Trennlinien, alle Bereiche auf einer Fläche
    sep = "none" if T.seamless else f"1px solid {line}"
    sep_col = "none" if T.seamless else f"1px solid {css(T.ov(0.06))}"

    def pan(a):
        return "transparent" if T.seamless else css(T.ov(a))
    return f"""
QMainWindow#main {{ background: transparent; }}
#root {{ background: transparent; }}
#root QWidget {{ background: transparent; color: {fg}; font-size: 10pt; }}
#root QAbstractItemView QLineEdit {{ background: {css(T.solid)}; color: {fg}; border: 1px solid {acc};
             border-radius: 3px; padding: 0px 4px; margin: 0px; }}
#root QLabel#dim {{ color: {dim}; }}
#root QLabel#empty {{ color: {dim}; font-size: 12pt; }}
#root QLabel#crumb {{ font-size: 10.5pt; padding-left: 6px; }}
#root QLabel#npTitle {{ font-weight: 600; }}
#root QToolButton#timeBtn {{ color: {dim}; font-size: 9pt; background: transparent; border: none; padding: 2px 2px; }}
#root QToolButton#timeBtn:hover {{ color: {fg}; }}
#root QLabel#queueTitle {{ font-weight: 600; font-size: 10.5pt; }}
#root QLabel#qfoot {{ color: {dim}; padding: 7px 12px; border-top: {sep}; }}

#root QFrame#topbar {{ background: {pan(0.035)}; border-bottom: {sep}; }}
#root QFrame#cmdbar {{ border-bottom: {sep}; }}
#root QFrame#updatebar {{ background: {css(T.acc(0.16))}; border-bottom: {sep}; }}
#root QFrame#updatebar QPushButton {{ padding: 3px 12px; }}
#root QFrame#cmdbar QToolButton {{ padding: 5px 10px; }}
#root QTreeWidget#nav {{ background: {pan(0.025)}; border: none; padding-top: 6px;
                         show-decoration-selected: 0; }}
#root QTreeWidget#nav::item, #root QTreeWidget#nav::item:selected, #root QTreeWidget#nav::item:hover {{
        background: transparent; border: none; }}
#root QFrame#queue {{ background: {pan(0.025)}; }}
#root QFrame#queueHead {{ border-bottom: {sep}; }}
#root QFrame#lyricsBox {{ border-top: {sep}; }}
#root QFrame#controls {{ background: {pan(0.045)}; border-top: {sep}; }}
#root QFrame#winbox {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {css(_ova(0.42))}, stop:0.55 {css(_ova(0.16))}, stop:1 {css(_ova(0.0))});
    border: none; }}
#root QLabel#ovlTitle {{ color: {fg}; font-size: 9pt; }}
#root QFrame#controls[overlay="true"] {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {css(_ova(0.0))}, stop:0.35 {css(_ova(0.35))}, stop:1 {css(_ova(0.72))}); border: none; }}
#root QToolButton#navbtn {{ background: transparent; border: none; border-radius: 6px; padding: 6px; }}
#root QToolButton#navbtn:hover {{ background: {css(T.ov(0.09))}; }}
#root QToolButton#navbtn:pressed {{ background: {css(T.ov(0.15))}; }}
#root QToolButton#navbtn:checked {{ background: {css(T.acc(0.25))}; }}
#root QToolButton#navbtn:checked:hover {{ background: {css(T.acc(0.32))}; }}
#root QToolButton#navbtn:disabled {{ background: transparent; }}
#root QListWidget#radioList::item {{ padding: 6px 8px; border-bottom: 1px solid {css(T.ov(0.05))}; }}
#root QListWidget#radioList::item:selected {{ background: {css(T.acc(0.30))}; }}
#root QListWidget#radioList::item:hover {{ background: {css(T.ov(0.06))}; }}
#root QToolButton#overlayBtn {{ background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12);
                               border-radius: 4px; padding: 6px; }}
#root QToolButton#overlayBtn:hover {{ background: {css(T.acc(0.4))}; }}
#root QFrame#endBox {{ background: rgba(10,14,20,0.72); border: 1px solid rgba(255,255,255,0.14); border-radius: 6px; }}
#root QToolButton#endBtn {{ color: white; font-size: 11pt; padding: 6px 14px 6px 8px; border-radius: 4px; }}
#root QToolButton#endBtn:hover {{ background: {css(T.acc(0.45))}; }}
#root QToolButton#winbtn, #root QToolButton#closebtn {{ border-radius: 4px; padding: 6px 9px; }}
#root QToolButton#closebtn:hover {{ background: #e81123; }}
#root QToolButton#ovlwin, #root QToolButton#ovlclose {{ border-radius: 3px; padding: 3px 9px; }}
#root QToolButton#ovlclose:hover {{ background: #e81123; }}
#root QToolButton#closebtn:pressed {{ background: #b50e1c; }}
#root QToolButton#ctl {{ border-radius: 16px; padding: 6px; }}

#root QLineEdit#search {{ background: {css(T.ov(0.06))}; border: 1px solid {css(T.ov(0.10))}; border-radius: 4px;
                         padding: 5px 6px; color: {fg}; }}
#root QLineEdit#search:focus {{ border-color: {acc}; background: {css(T.ov(0.09))}; }}

#root QTreeView, #root QListView, #root QListWidget {{ border: none; outline: 0; }}
#root QTreeView::item {{ padding: 0 4px; border: none; }}
#root QTreeView::item:hover, #root QListView::item:hover {{ background: {css(T.ov(0.06))}; }}
#root QTreeView::item:selected {{ background: {css(T.acc(0.30))}; color: {fg}; }}
#root QTreeView::branch {{ background: transparent; }}

#root QHeaderView {{ background: transparent; }}
#root QHeaderView::section {{ background: transparent; color: {dim}; border: none;
        border-right: {sep_col}; border-bottom: {sep}; padding: 6px 6px; }}
#root QHeaderView::section:hover {{ background: {css(T.ov(0.05))}; color: {fg}; }}
#root QSplitter::handle {{ background: transparent; }}
#root QToolButton#checkCard {{ background: {css(T.ov(0.05))}; border: none; border-radius: 8px; padding: 10px 14px;
    text-align: left; font-size: 10pt; }}
#root QToolButton#checkCard:hover {{ background: {css(T.ov(0.09))}; }}
#root QLabel#checkTitle {{ font-size: 14pt; font-weight: 600; }}
#root QLabel#checkOk {{ color: {css(T.dim)}; }}
#root QTreeView::indicator {{ width: 14px; height: 14px; border-radius: 3px; border: 1px solid {css(T.ov(0.32))};
    background: {css(T.ov(0.05))}; }}
#root QTreeView::indicator:checked {{ background: {acc}; border-color: {acc}; }}
#root QAbstractScrollArea::corner {{ background: transparent; border: none; }}
#root QProgressBar {{ background: {css(T.ov(0.1))}; border: none; border-radius: 3px; }}
#root QProgressBar::chunk {{ background: {acc}; border-radius: 3px; }}
#root QSlider#seek::groove:horizontal {{ height: 3px; }}
#root QSlider#seek::handle:horizontal {{ width: 10px; height: 10px; margin: -4px 0; border-radius: 5px; }}
""" + scoped(common_rules(), "#root")


def scoped(rules, scope):
    """Stellt jedem Selektor einer Regelliste den Bereich voran (z. B. „#root“)."""
    out = []
    for line in rules.splitlines():
        if "{" in line and not line.startswith(" "):
            sel, rest = line.split("{", 1)
            sel = ", ".join(f"{scope} {x.strip()}" for x in sel.split(",") if x.strip())
            line = f"{sel} {{{rest}"
        out.append(line)
    return "\n".join(out)


def migrate_from_darkplayer():
    """Übernimmt beim ersten Start Einstellungen, Bibliothek, Wiedergabelisten und Cover von DarkPlayer."""
    new = QSettings(APP_NAME, APP_NAME)
    old = QSettings(OLD_NAME, OLD_NAME)
    if not new.allKeys() and old.allKeys():
        for k in old.allKeys():
            new.setValue(k, old.value(k))
        new.sync()
    base_data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    base_cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    import shutil
    for old_dir, new_dir in ((base_data / "darkplayer", DATA_DIR), (base_cache / "darkplayer", COVER_DIR.parent)):
        if old_dir.is_dir() and not new_dir.exists():
            try:
                shutil.copytree(old_dir, new_dir)
            except OSError:
                pass



# ════════════════════════════════════════════════════════════════════════════
#  Windows-Installer im NeoNote-Look (NeoNote.exe --setup, gestartet von NeoNote-Setup-x.y.z.exe)
# ════════════════════════════════════════════════════════════════════════════
def _ps_quote(x):
    return "'" + str(x).replace("'", "''") + "'"


def win_make_shortcut(lnk, target, workdir, desc=""):
    """Verknüpfung (.lnk) über PowerShell/WScript.Shell anlegen."""
    cmd = (f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut({_ps_quote(lnk)});"
           f"$s.TargetPath={_ps_quote(target)};$s.WorkingDirectory={_ps_quote(workdir)};"
           f"$s.IconLocation={_ps_quote(str(target) + ',0')};$s.Description={_ps_quote(desc)};$s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", cmd],
                   capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=60)


DEFAULT_APPS_URI = "ms-settings:defaultapps?registeredAppMachine=NeoNote"


def win_user_choice(ext):
    """ProgId, die der Nutzer (oder Windows) für eine Dateiendung festgelegt hat – geschützt, darf kein Programm ändern."""
    import winreg
    for sub in ("UserChoiceLatest", "UserChoice"):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                rf"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\{ext}\{sub}") as k:
                v = winreg.QueryValueEx(k, "ProgId")[0]
                if v:
                    return v
        except OSError:
            pass
    return ""


def win_claimed_types():
    """Formate, die NeoNote gerade öffnet (eigener Standard-Eintrag oder Auswahl des Nutzers)."""
    import winreg
    out = set()
    for e in AUDIO_EXT | VIDEO_EXT:
        uc = win_user_choice(e)
        if uc:
            if uc.startswith("NeoNote."):
                out.add(e)
            continue
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{e}") as k:
                if str(winreg.QueryValueEx(k, "")[0]).startswith("NeoNote."):
                    out.add(e)
        except OSError:
            pass
    return out


def win_release_types(exts):
    """Abgewählte Formate wieder freigeben – nur NeoNotes eigenen Standard-Eintrag, nie eine Nutzerauswahl."""
    import winreg
    for e in exts:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{e}", 0,
                                winreg.KEY_READ | winreg.KEY_WRITE) as k:
                if str(winreg.QueryValueEx(k, "")[0]) == f"NeoNote.{e[1:]}":
                    winreg.DeleteValue(k, "")
        except OSError:
            pass


def win_claim_free_types(exts=None):
    """Wie VLC: NeoNote als Standard für die gewählten Musik-/Videoformate eintragen, für die noch keine Auswahl
    getroffen wurde (offizieller Weg). Eine bestehende Auswahl bleibt unangetastet.
    Rückgabe: (übernommen, schon NeoNote, anderweitig festgelegt)."""
    import winreg
    took = mine = other = 0
    wanted = set(AUDIO_EXT | VIDEO_EXT) if exts is None else set(exts)
    win_release_types(set(AUDIO_EXT | VIDEO_EXT) - wanted)
    for e in sorted(wanted):
        prog = f"NeoNote.{e[1:]}"
        uc = win_user_choice(e)
        if uc:
            if uc.startswith("NeoNote.") or uc.lower().startswith("applications\\neonote.exe"):
                mine += 1
            else:
                other += 1
            continue
        try:
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{e}", 0, winreg.KEY_WRITE) as k:
                winreg.SetValueEx(k, "", 0, winreg.REG_SZ, prog)
            took += 1
        except OSError:
            other += 1
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    except Exception:
        pass
    return took, mine, other


def win_registered_types():
    """Hat NeoNote bei Windows Dateitypen angemeldet? (Sonst wäre die Seite „Standard-Apps ▸ NeoNote“ leer.)"""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\NeoNote\Capabilities\FileAssociations", 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryInfoKey(k)[1] > 0
    except Exception:
        return False


def win_open_default_apps():
    """Windows-Einstellungen direkt bei „Standard-Apps ▸ NeoNote“ öffnen (Windows 11; sonst die Übersicht).
    Direkt über ShellExecute – der Explorer versteht Links mit „?…“ nicht und öffnet sonst nur ein Ordnerfenster."""
    for w in QApplication.topLevelWidgets():         # „Immer im Vordergrund“ würde die Einstellungen verdecken
        if hasattr(w, "suspend_on_top"):
            w.suspend_on_top()
    uris = [DEFAULT_APPS_URI, "ms-settings:defaultapps"] if win_registered_types() else ["ms-settings:defaultapps"]
    for uri in uris:
        try:
            os.startfile(uri)
            return
        except Exception:
            continue
    try:
        subprocess.Popen(["cmd", "/c", "start", "", "ms-settings:defaultapps"],
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception:
        pass


def win_default_install_dir():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\NeoNote", 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            d = winreg.QueryValueEx(k, "InstallDir")[0]
            try:
                v = winreg.QueryValueEx(k, "Version")[0]
            except OSError:
                v = ""
            if d:
                return d, v
    except OSError:
        pass
    pf = os.environ.get("ProgramW6432") or os.environ.get("ProgramFiles") or r"C:\Program Files"
    return str(Path(pf) / "NeoNote"), ""


class SetupWorker(QThread):
    progress = Signal(int, str)
    done = Signal(bool, str)

    def __init__(self, src, dst, desktop, assoc, version):
        super().__init__()
        self.src, self.dst, self.desktop, self.assoc, self.version = Path(src), Path(dst), desktop, assoc, version

    def run(self):
        try:
            self._run()
            self.done.emit(True, "")
        except Exception as e:
            self.done.emit(False, str(e))

    def _run(self):
        import shutil
        import winreg
        nw = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        # 1. alte Installation pro Benutzer (bis 1.0.3 in %LOCALAPPDATA%\Programs) selbst entfernen.
        #    Nicht deren Uninstall.exe starten: die beendet alle „NeoNote.exe“ – also auch dieses Setup.
        self.progress.emit(2, tr_("Räume ältere Version auf …"))
        old = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "NeoNote"
        if old.exists() and old.resolve() != self.dst.resolve():
            shutil.rmtree(old, ignore_errors=True)
            appdata = Path(os.environ.get("APPDATA", ""))
            for lnk in (appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "NeoNote Media Player.lnk",
                        Path.home() / "Desktop" / "NeoNote Media Player.lnk"):
                try:
                    lnk.unlink(missing_ok=True)
                except OSError:
                    pass
            HKCU = winreg.HKEY_CURRENT_USER

            def delete_tree(root, path):
                try:
                    with winreg.OpenKey(root, path, 0, winreg.KEY_ALL_ACCESS) as k:
                        while True:
                            try:
                                sub = winreg.EnumKey(k, 0)
                            except OSError:
                                break
                            delete_tree(root, path + "\\" + sub)
                    winreg.DeleteKey(root, path)
                except OSError:
                    pass

            def delete_value(root, path, name):
                try:
                    with winreg.OpenKey(root, path, 0, winreg.KEY_SET_VALUE) as k:
                        winreg.DeleteValue(k, name)
                except OSError:
                    pass

            for e in sorted(AUDIO_EXT | VIDEO_EXT):
                delete_value(HKCU, rf"Software\Classes\{e}\OpenWithProgids", "NeoNote.Media")
            for pth in (r"Software\Classes\NeoNote.Media", r"Software\Classes\Applications\NeoNote.exe",
                        r"Software\NeoNote\Capabilities",
                        r"Software\Microsoft\Windows\CurrentVersion\Uninstall\NeoNote"):
                delete_tree(HKCU, pth)
            delete_value(HKCU, r"Software\RegisteredApplications", "NeoNote")
            delete_value(HKCU, r"Software\NeoNote", "InstallDir")
        # 2. Dateien kopieren (alte Programmdateien vorher weg, Einstellungen liegen woanders)
        self.progress.emit(5, tr_("Bereite den Zielordner vor …"))
        self.dst.mkdir(parents=True, exist_ok=True)
        shutil.rmtree(self.dst / "_internal", ignore_errors=True)
        files = [p for p in self.src.rglob("*") if p.is_file()]
        total = sum(p.stat().st_size for p in files) or 1
        done = 0
        for i, f in enumerate(files):
            rel = f.relative_to(self.src)
            out = self.dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, out)
            done += f.stat().st_size
            if i % 15 == 0 or i == len(files) - 1:
                self.progress.emit(5 + int(80 * done / total), tr_("Kopiere Dateien …"))
        exe = self.dst / "NeoNote.exe"
        # 3. Verknüpfungen
        self.progress.emit(87, tr_("Lege Verknüpfungen an …"))
        progdata = Path(os.environ.get("ProgramData", r"C:\ProgramData"))
        startmenu = progdata / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        startmenu.mkdir(parents=True, exist_ok=True)
        try:
            win_make_shortcut(startmenu / "NeoNote Media Player.lnk", exe, self.dst, APP_TITLE)
            pub_desk = Path(os.environ.get("PUBLIC", r"C:\Users\Public")) / "Desktop"
            if self.desktop:
                win_make_shortcut(pub_desk / "NeoNote Media Player.lnk", exe, self.dst, APP_TITLE)
            else:
                (pub_desk / "NeoNote Media Player.lnk").unlink(missing_ok=True)
        except Exception:
            pass
        # 4. Registrierung: Programme und Features, Öffnen mit, Standard-Apps
        self.progress.emit(93, tr_("Melde NeoNote bei Windows an …"))
        HK = winreg.HKEY_LOCAL_MACHINE

        def setv(path, name, value, kind=winreg.REG_SZ):
            with winreg.CreateKeyEx(HK, path, 0, winreg.KEY_WRITE | winreg.KEY_WOW64_64KEY) as k:
                winreg.SetValueEx(k, name, 0, kind, value)

        setv(r"Software\NeoNote", "InstallDir", str(self.dst))
        setv(r"Software\NeoNote", "Version", self.version)
        un = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\NeoNote"
        size_kb = int(total / 1024)
        for n, v in (("DisplayName", APP_TITLE), ("DisplayVersion", self.version), ("DisplayIcon", str(exe)),
                     ("UninstallString", f'"{self.dst / "Uninstall.exe"}"'), ("InstallLocation", str(self.dst)),
                     ("Publisher", "NeoNote")):
            setv(un, n, v)
        for n, v in (("NoModify", 1), ("NoRepair", 1), ("EstimatedSize", size_kb)):
            setv(un, n, v, winreg.REG_DWORD)
        if self.assoc:
            exts = sorted(AUDIO_EXT | VIDEO_EXT)
            cls = r"Software\Classes"
            icons = self.dst / "_internal" / "icons"
            # alte Sammel-Klasse (bis 1.0.6) bleibt für bestehende Standard-Zuordnungen bestehen
            setv(cls + r"\NeoNote.Media", "", "Mediendatei (NeoNote)")
            setv(cls + r"\NeoNote.Media\DefaultIcon", "", str(icons / "audio.ico"))
            setv(cls + r"\NeoNote.Media\shell\open\command", "", f'"{exe}" "%1"')
            setv(cls + r"\Applications\NeoNote.exe", "FriendlyAppName", APP_TITLE)
            setv(cls + r"\Applications\NeoNote.exe\shell\open\command", "", f'"{exe}" "%1"')
            setv(r"Software\NeoNote\Capabilities", "ApplicationName", APP_TITLE)
            setv(r"Software\NeoNote\Capabilities", "ApplicationDescription",
                 tr_("Musik und Videos im Stil des Windows Media Player 12"))
            setv(r"Software\RegisteredApplications", "NeoNote", r"Software\NeoNote\Capabilities")
            for e in exts:
                name = e[1:]
                video = e in VIDEO_EXT
                prog = f"NeoNote.{name}"
                ico = icons / f"{name}.ico"
                setv(cls + "\\" + prog, "", f"{name.upper()}-{'Videodatei' if video else 'Audiodatei'}")
                setv(cls + "\\" + prog + r"\DefaultIcon", "", str(ico if ico.exists() else exe))
                setv(cls + "\\" + prog + r"\shell\open", "FriendlyAppName", APP_TITLE)
                setv(cls + "\\" + prog + r"\shell\open\command", "", f'"{exe}" "%1"')
                setv(cls + rf"\{e}\OpenWithProgids", prog, "")
                try:   # Sammel-Klasse nicht mehr doppelt unter „Öffnen mit“
                    with winreg.OpenKey(HK, cls + rf"\{e}\OpenWithProgids", 0,
                                        winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as k:
                        winreg.DeleteValue(k, "NeoNote.Media")
                except OSError:
                    pass
                setv(cls + r"\Applications\NeoNote.exe\SupportedTypes", e, "")
                setv(r"Software\NeoNote\Capabilities\FileAssociations", e, prog)
        else:
            # ohne Verknüpfung: Reste früherer Installationen entfernen – sonst zeigt Windows unter
            # „Standard-Apps ▸ NeoNote“ eine leere Seite (Meldung von Holgi)
            for path in (r"Software\NeoNote\Capabilities\FileAssociations", r"Software\NeoNote\Capabilities"):
                try:
                    winreg.DeleteKeyEx(HK, path, winreg.KEY_WOW64_64KEY, 0)
                except OSError:
                    pass
            try:
                with winreg.OpenKey(HK, r"Software\RegisteredApplications", 0,
                                    winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as k:
                    winreg.DeleteValue(k, "NeoNote")
            except OSError:
                pass
        try:
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
        except Exception:
            pass
        self.progress.emit(100, tr_("Fertig"))


class FormatPicker(QWidget):
    """Auswahl der Formate, die NeoNote öffnen soll: Gruppen „Musik“ und „Videos“, auf Wunsch einzeln."""
    changed = Signal()
    user_changed = Signal()                     # nur bei Klicks auf Gruppen oder Formate

    def __init__(self, selected=None, check_cls=QCheckBox, parent=None, cols=8):
        super().__init__(parent)
        sel = set(AUDIO_EXT | VIDEO_EXT) if selected is None else set(selected)
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 0, 0, 0); lay.setSpacing(4)
        self.groups = {}
        for key, label, exts in (("a", tr_("Musik"), ASSOC_AUDIO), ("v", tr_("Videos"), ASSOC_VIDEO)):
            cb = check_cls(label); cb.setTristate(False)
            grid = QGridLayout(); grid.setContentsMargins(26, 2, 0, 6); grid.setHorizontalSpacing(6); grid.setVerticalSpacing(6)
            chips = {}
            for i, e in enumerate(exts):
                b = QPushButton(e); b.setCheckable(True); b.setChecked(e in sel); b.setObjectName("fmtchip")
                b.setCursor(Qt.PointingHandCursor); b.toggled.connect(self._sync); b.setFixedHeight(24)
                b.clicked.connect(self.user_changed.emit)
                grid.addWidget(b, i // cols, i % cols); chips[e] = b
            box = QWidget(); box.setLayout(grid); box.hide()
            cb.clicked.connect(lambda _=False, k=key: self._group_click(k))
            lay.addWidget(cb); lay.addWidget(box)
            self.groups[key] = (cb, chips, box, label)
        self.more = QLabel(); self.more.setObjectName("hint"); self.more.setCursor(Qt.PointingHandCursor)
        self.more.mousePressEvent = lambda _e: self.toggle_details()
        lay.addWidget(self.more)
        self.setStyleSheet(
            f"QPushButton#fmtchip {{ padding: 2px 8px; min-width: 0; border-radius: 10px; font-size: 12px;"
            f" border: 1px solid {css(T.ov(0.18))}; background: transparent; color: {css(T.fg)}; }}"
            f"QPushButton#fmtchip:checked {{ background: {css(T.ov(0.12))}; border-color: {css(T.accent)}; color: {css(T.fg)}; }}")
        self._open = False
        self._sync()

    def toggle_details(self):
        self._open = not self._open
        for cb, chips, box, label in self.groups.values():
            box.setVisible(self._open)
        self._sync()

    def _group_click(self, key):
        cb, chips, box, label = self.groups[key]
        allon = all(b.isChecked() for b in chips.values())
        for b in chips.values():
            b.blockSignals(True); b.setChecked(not allon); b.blockSignals(False)
        self._sync()
        self.user_changed.emit()

    def _sync(self, *_):
        for cb, chips, box, label in self.groups.values():
            n, t = sum(b.isChecked() for b in chips.values()), len(chips)
            cb.setTristate(0 < n < t)
            cb.setCheckState(Qt.Checked if n == t else Qt.PartiallyChecked if n else Qt.Unchecked)
            cb.setText(tr_("{0} ({1} von {2} Formaten)").format(label, n, t))
        self.more.setText(f"<a style='color:{css(T.accent)}' href='#'>"
                          + (tr_("Einzelauswahl ausblenden") if self._open else tr_("Formate einzeln auswählen")) + "</a>")
        self.changed.emit()

    def selected(self):
        return {e for cb, chips, box, label in self.groups.values() for e, b in chips.items() if b.isChecked()}


class NeoCheck(QCheckBox):
    """Runde Checkbox in Akzentfarbe mit gezeichnetem Häkchen."""

    def sizeHint(self):
        fm = self.fontMetrics()
        return QSize(26 + fm.horizontalAdvance(self.text()), max(22, fm.height() + 4))

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        y = self.height() / 2
        box = QRectF(0.5, y - 8, 16, 16)
        on = self.checkState() != Qt.Unchecked
        p.setPen(QPen(T.accent if on else T.ov(0.30), 1)); p.setBrush(T.accent if on else T.ov(0.05))
        if not self.isEnabled():
            p.setOpacity(0.55)
        p.drawRoundedRect(box, 4, 4)
        if self.checkState() == Qt.PartiallyChecked:           # Teil einer Gruppe gewählt: Strich
            p.setPen(QPen(T.on_acc, 2, Qt.SolidLine, Qt.RoundCap)); p.drawLine(QPointF(5, y), QPointF(12, y))
        elif on:
            p.setPen(QPen(T.on_acc, 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush)
            path = QPainterPath(QPointF(4.5, y)); path.lineTo(7.5, y + 3); path.lineTo(12.5, y - 3.5)
            p.drawPath(path)
        p.setPen(T.fg)
        p.drawText(QRectF(26, 0, self.width() - 26, self.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text())


class UpdateWindow(QWidget):
    """Kleines Fenster im Look des Installer-Startfensters, solange ein Update aus NeoNote heraus installiert wird
    (vorher lief das unsichtbar ohne jede Rückmeldung)."""

    def __init__(self, version):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(f"{APP_TITLE} – Update")           # „NeoNote“ im Titel: das Startfenster schließt sich
        self.setFixedSize(460, 200)
        self.version = version
        self.icon = app_icon().pixmap(96, 96)
        self.text = tr_("Update wird installiert …")
        self.value = 0
        scr = QGuiApplication.primaryScreen().availableGeometry()
        self.move(scr.center() - self.rect().center())

    def set_progress(self, v, text=""):
        self.value = max(0, min(100, int(v)))
        if text:
            self.text = text
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        bg = mix(T.bg, QColor("#000000"), 0.15) if T.dark else QColor(T.bg)
        bg.setAlphaF(0.97)
        p.setPen(QPen(T.ov(0.12), 1)); p.setBrush(bg); p.drawRoundedRect(r, 14, 14)
        g = QRadialGradient(QPointF(88, 78), 90)
        g.setColorAt(0, T.acc(0.28)); g.setColorAt(1, T.acc(0.0))
        p.setPen(Qt.NoPen); p.setBrush(g); p.drawEllipse(QPointF(88, 78), 100, 80)
        p.drawPixmap(40, 30, self.icon)
        f = QFont(self.font()); f.setPointSizeF(17); f.setWeight(QFont.DemiBold)
        p.setFont(f); p.setPen(T.fg)
        p.drawText(QRectF(160, 34, 280, 30), Qt.AlignLeft | Qt.AlignVCenter, APP_NAME)
        f.setPointSizeF(10.5); f.setWeight(QFont.Normal); p.setFont(f); p.setPen(T.fg)
        p.drawText(QRectF(160, 66, 280, 22), Qt.AlignLeft | Qt.AlignVCenter,
                   tr_("Update auf {0}").format(version_label(self.version)))
        f.setPointSizeF(9.5); p.setFont(f); p.setPen(T.ov(0.55))
        p.drawText(QRectF(160, 92, 280, 20), Qt.AlignLeft | Qt.AlignVCenter, self.text)
        track = QRectF(40, 160, self.width() - 80, 4)
        p.setPen(Qt.NoPen); p.setBrush(T.ov(0.12)); p.drawRoundedRect(track, 2, 2)
        p.setBrush(T.accent)
        p.drawRoundedRect(QRectF(track.x(), track.y(), max(4.0, track.width() * self.value / 100), 4), 2, 2)


class SetupWindow(QWidget):
    """Ein Fenster im Look des Players: Neon-Note, Ordner, Optionen, Fortschritt."""

    def _fit_height(self):
        """Mit aufgeklappter Formatauswahl wächst das Fenster mit (nach oben begrenzt durch den Bildschirm)."""
        extra = sum(box.sizeHint().height() for _cb, _ch, box, _l in self.fmt.groups.values()) if self.fmt._open else 0
        scr = self.screen().availableGeometry().height() if self.screen() else 1000
        self.setFixedSize(540, min(self._h0 + max(0, extra), scr - 40))

    def __init__(self, src, version):
        super().__init__(None, Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle(tr_("{0} {1} – Setup").format(APP_TITLE, version))
        self.setWindowIcon(app_icon())
        self.src, self.version = src, version
        self._h0 = 640                          # inkl. Formatauswahl (zugeklappt)
        self.setFixedSize(540, self._h0)
        self.icon = app_icon().pixmap(96, 96)
        dst, old_ver = win_default_install_dir() if IS_WIN else (str(Path.home() / "NeoNote"), "")
        self.old_ver = old_ver
        self.result_ok = False
        lay = QVBoxLayout(self); lay.setContentsMargins(36, 14, 36, 28); lay.setSpacing(10)
        top = QHBoxLayout(); top.addStretch()
        self.btn_x = QToolButton(); self.btn_x.setObjectName("sx"); self.btn_x.setText("✕")
        self.btn_x.clicked.connect(self.close)
        top.addWidget(self.btn_x); lay.addLayout(top)
        lay.addSpacing(168)
        sub = (tr_("Update von Version {0} auf {1}").format(version_label(old_ver), version_label(version))
               if old_ver and old_ver != version else f"Media Player  ·  Version {version_label(version)}")
        self.sub = QLabel(sub); self.sub.setAlignment(Qt.AlignCenter); self.sub.setObjectName("dim")
        lay.addWidget(self.sub); lay.addSpacing(14)
        lay.addWidget(QLabel(tr_("Installieren nach")))
        row = QHBoxLayout()
        self.path = QLineEdit(dst); self.path.setObjectName("path")
        self.btn_browse = QPushButton(tr_("Ändern …")); self.btn_browse.setObjectName("ghost")
        self.btn_browse.clicked.connect(self._browse)
        row.addWidget(self.path, 1); row.addWidget(self.btn_browse); lay.addLayout(row)
        # Alles freiwillig (Opt-in): der Nutzer setzt selbst die Haken, die er möchte
        self.cb_desk = NeoCheck(tr_("Verknüpfung auf dem Desktop")); self.cb_desk.setChecked(False)
        self.cb_assoc = NeoCheck(tr_("Für Musik und Videos anbieten (Öffnen mit, Standard-Apps)"))
        self.cb_assoc.setChecked(False)
        self.cb_default = NeoCheck(tr_("NeoNote als Standardplayer für …"))
        self.cb_default.setChecked(False)
        # Standardplayer braucht die Anmeldung bei Windows („Öffnen mit“) – deshalb hängen die Haken zusammen,
        # lassen sich aber in beliebiger Reihenfolge setzen: Standardplayer oder ein Format an → Anmeldung an,
        # Anmeldung aus → Standardplayer aus.
        self.cb_assoc.toggled.connect(lambda v: v or self.cb_default.setChecked(False))
        self.cb_default.toggled.connect(lambda v: v and self.cb_assoc.setChecked(True))
        self.fmt = FormatPicker(check_cls=NeoCheck, cols=7)
        self.fmt.user_changed.connect(lambda: self.fmt.selected() and self.cb_default.setChecked(True))
        self._fmt_h0 = self.fmt.sizeHint().height()
        self.fmt.changed.connect(lambda: QTimer.singleShot(0, self._fit_height))
        lay.addWidget(self.cb_desk); lay.addWidget(self.cb_assoc); lay.addWidget(self.cb_default); lay.addWidget(self.fmt)
        lay.addStretch()
        self.bar = QProgressBar(); self.bar.setRange(0, 100); self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6); self.bar.hide()
        self.status = QLabel(""); self.status.setObjectName("dim"); self.status.setWordWrap(True)
        lay.addWidget(self.bar); lay.addWidget(self.status)
        brow = QHBoxLayout(); brow.addStretch()
        self.btn_close = QPushButton(tr_("Schließen")); self.btn_close.setObjectName("ghost")
        self.btn_close.clicked.connect(self.close); self.btn_close.hide()
        self.btn_go = QPushButton(tr_("Installieren") if not old_ver else tr_("Aktualisieren"))
        self.btn_go.setObjectName("primary"); self.btn_go.setDefault(True)
        self.btn_go.clicked.connect(self._go)
        brow.addWidget(self.btn_close); brow.addWidget(self.btn_go); brow.addStretch()
        lay.addLayout(brow)
        acc, fg, dim = css(T.accent), css(T.fg), css(T.dim)
        self.setStyleSheet(f"""
            QWidget {{ color: {fg}; font-size: 10pt; background: transparent; }}
            QLabel#dim {{ color: {dim}; }}
            QLineEdit#path {{ background: {css(T.ov(0.06))}; border: 1px solid {css(T.ov(0.12))};
                              border-radius: 6px; padding: 7px 9px; }}
            QLineEdit#path:focus {{ border-color: {acc}; }}
            QPushButton {{ border-radius: 17px; padding: 8px 26px; min-height: 18px; }}
            QPushButton#primary {{ background: {acc}; color: {css(T.on_acc)}; border: none; font-weight: 600; }}
            QPushButton#primary:hover {{ background: {css(T.accent.lighter(115))}; }}
            QPushButton#primary:disabled {{ background: {css(T.ov(0.12))}; color: {dim}; }}
            QPushButton#ghost {{ background: {css(T.ov(0.07))}; border: 1px solid {css(T.ov(0.12))};
                                 border-radius: 6px; padding: 6px 14px; }}
            QPushButton#ghost:hover {{ background: {css(T.ov(0.12))}; }}
            QToolButton#sx {{ border: none; border-radius: 4px; padding: 4px 9px; color: {dim}; }}
            QToolButton#sx:hover {{ background: #e81123; color: white; }}
            QCheckBox {{ spacing: 8px; }}
            QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px;
                                    border: 1px solid {css(T.ov(0.28))}; background: {css(T.ov(0.05))}; }}
            QCheckBox::indicator:checked {{ background: {acc}; border-color: {acc};
                                            image: none; }}
            QProgressBar {{ background: {css(T.ov(0.10))}; border: none; border-radius: 3px; }}
            QProgressBar::chunk {{ background: {acc}; border-radius: 3px; }}
        """)
        self._drag = None

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and e.position().y() < 300 and self.windowHandle():
            self.windowHandle().startSystemMove()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        bg = mix(T.bg, QColor("#000000"), 0.15) if T.dark else QColor(T.bg)
        bg.setAlphaF(0.985)
        p.setPen(QPen(T.ov(0.12), 1)); p.setBrush(bg); p.drawRoundedRect(r, 16, 16)
        cx = r.center().x()
        g = QRadialGradient(QPointF(cx, 120), 130)
        g.setColorAt(0, T.acc(0.30)); g.setColorAt(1, T.acc(0.0))
        p.setPen(Qt.NoPen); p.setBrush(g); p.drawEllipse(QPointF(cx, 120), 150, 110)
        p.drawPixmap(int(cx - 48), 64, self.icon)
        f = QFont(self.font()); f.setPointSizeF(22); f.setWeight(QFont.DemiBold)
        p.setFont(f); p.setPen(T.fg)
        p.drawText(QRectF(0, 168, self.width(), 40), Qt.AlignCenter, APP_NAME)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, tr_("Installationsordner wählen"), self.path.text())
        if d:
            d = os.path.normpath(d)
            if Path(d).name.lower() != "neonote":
                d = os.path.join(d, "NeoNote")
            self.path.setText(d)

    def _go(self):
        for w in (self.path, self.btn_browse, self.cb_desk, self.cb_assoc, self.cb_default, self.fmt, self.btn_go, self.btn_x):
            w.setEnabled(False)
        self.bar.show(); self.status.setText(tr_("Starte …"))
        self.th = SetupWorker(self.src, self.path.text().strip(), self.cb_desk.isChecked(),
                              self.cb_assoc.isChecked(), self.version)
        self.th.progress.connect(lambda v, t: (self.bar.setValue(v), self.status.setText(t)))
        self.th.done.connect(self._done)
        self.th.start()

    def _done(self, ok, err):
        self.th.wait()
        self.btn_x.setEnabled(True)
        if not ok:
            self.status.setText(tr_("<span style='color:#ff6b6b'>Das hat nicht geklappt: {0}</span>").format(err))
            for w in (self.path, self.btn_browse, self.cb_desk, self.cb_assoc, self.cb_default, self.fmt, self.btn_go):
                w.setEnabled(True)
            self.btn_go.setText(tr_("Erneut versuchen"))
            return
        self.result_ok = True
        self.bar.setValue(100)
        self.status.setText(tr_("NeoNote ist installiert. Viel Spaß mit deiner Musik!"))
        if self.cb_default.isChecked() and self.cb_assoc.isChecked() and self.isVisible() and self.fmt.selected():
            took, mine, other = win_claim_free_types(self.fmt.selected())
            if other:
                # für schon festgelegte Formate lässt Windows nur die Einstellungen zu
                win_open_default_apps()
                self.status.setText(tr_("NeoNote ist installiert und öffnet jetzt {0} Formate. Für {1} weitere hat "
                                        "Windows schon ein Programm festgelegt – die kannst du in den Einstellungen, "
                                        "die sich gerade öffnen, bei NeoNote einzeln umstellen.").format(took + mine, other))
            else:
                self.status.setText(tr_("NeoNote ist installiert und öffnet jetzt alle gewählten Formate."))
        self.cb_desk.hide(); self.cb_assoc.hide(); self.cb_default.hide(); self.fmt.hide()
        self.btn_go.setText(tr_("NeoNote starten")); self.btn_go.setEnabled(True)
        self.btn_go.clicked.disconnect(); self.btn_go.clicked.connect(self._launch)
        self.btn_close.show(); self.update()

    def _launch(self):
        folder = Path(self.path.text().strip())
        exe = str(folder / "NeoNote.exe")
        # über den Explorer starten: so läuft NeoNote nicht mit Administratorrechten weiter.
        # Arbeitsordner = Installationsordner, nicht der Entpack-Ordner des Installers (der soll gelöscht werden)
        subprocess.Popen(["explorer.exe", exe], cwd=str(folder) if folder.is_dir() else None)
        self.close()

    def closeEvent(self, e):
        if getattr(self, "th", None) and self.th.isRunning():
            e.ignore()
            return
        QApplication.instance().exit(0 if self.result_ok else 1)
        super().closeEvent(e)


def _win_has_desktop_link():
    pub = Path(os.environ.get("PUBLIC", r"C:\Users\Public")) / "Desktop" / "NeoNote Media Player.lnk"
    return pub.exists()


def _win_has_assoc():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"Software\RegisteredApplications", 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            winreg.QueryValueEx(k, "NeoNote")
        return True
    except OSError:
        return False


def win_force_front(w):
    """Windows: ein frisch gestartetes Fenster (Installer) wirklich nach vorn holen – sonst landet es oft hinter
    anderen Fenstern, weil Windows neuen Prozessen den Vordergrund verweigert."""
    if not IS_WIN:
        return
    try:
        import ctypes
        u, k = ctypes.windll.user32, ctypes.windll.kernel32
        hwnd = int(w.winId())
        fg = u.GetForegroundWindow()
        cur = k.GetCurrentThreadId()
        other = u.GetWindowThreadProcessId(fg, None) if fg else 0
        if other and other != cur:
            u.AttachThreadInput(other, cur, True)
        try:
            flags = 0x0001 | 0x0002 | 0x0040                    # SWP_NOSIZE | SWP_NOMOVE | SWP_SHOWWINDOW
            u.SetWindowPos(hwnd, -1, 0, 0, 0, 0, flags)          # kurz ganz nach oben …
            u.SetWindowPos(hwnd, -2, 0, 0, 0, 0, flags)          # … und wieder normal (nicht „immer im Vordergrund“)
            u.BringWindowToTop(hwnd)
            u.SetForegroundWindow(hwnd)
        finally:
            if other and other != cur:
                u.AttachThreadInput(other, cur, False)
    except Exception:
        pass


def run_setup():
    """Einstieg für den Installer: NeoNote.exe --setup --version x.y.z"""
    args = sys.argv
    version = args[args.index("--version") + 1] if "--version" in args else APP_VERSION
    src = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(args[0]).resolve().parent
    if "--src" in args:
        src = Path(args[args.index("--src") + 1])
    app = QApplication(sys.argv)
    app.setStyle(NeoStyle())
    T.update(dict(DEFAULT_THEME))              # immer NeoNote-Blau – wie das Startfenster des Setups davor
    w = SetupWindow(src, version)
    if "--silent" in args:                     # NeoNote-Setup.exe /S (z. B. Update aus NeoNote): ohne Fenster
        # Bestehende Einrichtung beibehalten: Desktop-Verknüpfung und „Öffnen mit“ nur, wenn schon vorhanden
        w.cb_desk.setChecked(_win_has_desktop_link())
        w.cb_assoc.setChecked(_win_has_assoc())
        w.cb_default.setChecked(False)
        w.th = None
        w._go()
        uw = None
        if "--update" in args:                 # Update aus NeoNote: kleines Fortschrittsfenster statt gar nichts
            uw = UpdateWindow(version)
            w.th.progress.connect(lambda v, t: uw.set_progress(v, t))
            uw.show()
            QTimer.singleShot(0, lambda: win_force_front(uw))

        def finished(ok, _e):
            w.th.wait()
            if uw is not None:
                uw.set_progress(100, tr_("Fertig – NeoNote startet neu …") if ok else tr_("Update fehlgeschlagen"))
                QTimer.singleShot(900 if ok else 2500, lambda: QApplication.instance().exit(0 if ok else 1))
            else:
                QApplication.instance().exit(0 if ok else 1)
        w.th.done.connect(finished)
    else:
        w.show()
        QTimer.singleShot(0, lambda: win_force_front(w))
        QTimer.singleShot(400, lambda: win_force_front(w))   # falls das Startfenster gerade erst zugeht
    return app.exec()


def _selftest():
    """Prüft im fertigen Paket, ob alle Bausteine geladen werden (NEONOTE_SELFTEST=1)."""
    out = []
    for mod in ("py7zr", "ssl", "mutagen", "winrt.windows.media.playback", "winrt.windows.storage",
                "PySide6.QtMultimedia", "xml.etree.ElementTree", "urllib.request"):
        try:
            __import__(mod); out.append(f"{mod}: ok")
        except Exception as e:
            out.append(f"{mod}: FEHLT ({e})")
    out.append(f"mpv: {'ok' if mpv_available() else 'nicht vorhanden'}")
    try:
        import mpv
        out.append(f"libmpv: {getattr(mpv.backend, '_name', '?')}")
        m = mpv.MPV(vo="null", ao="null")
        out.append(f"mpv-Version: {m.mpv_version} | FFmpeg in mpv: {m.ffmpeg_version}")
        m.terminate()
    except Exception as e:
        out.append(f"mpv-Test: {e}")
    out.append(f"FFmpeg (Qt): {ffmpeg_version_qt()}")
    if IS_WIN:
        out.append(f"alte Kopie in {MPV_DIR}: {'noch da' if (MPV_DIR / 'libmpv-2.dll').exists() else 'keine'}")
    try:
        import ssl
        ctx = ssl.create_default_context(); out.append(f"Zertifikate: {len(ctx.get_ca_certs())}")
    except Exception as e:
        out.append(f"Zertifikate: {e}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "selftest.txt").write_text("\n".join(out), encoding="utf-8")


def setup_crash_log():
    """Absturzprotokoll: Stürzt NeoNote hart ab (z. B. in Qt oder FFmpeg), schreibt faulthandler den Python-Stand
    nach crash-current.log. Beim nächsten Start wird daraus crash.log – so bleibt der letzte Absturz erhalten."""
    import faulthandler
    import traceback
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        cur, last = DATA_DIR / "crash-current.log", DATA_DIR / "crash.log"
        head = f"{APP_NAME} {version_label()} – {platform.system()} {platform.release()}"
        if cur.exists():
            try:
                old = cur.read_text(encoding="utf-8", errors="replace")
                # Windows meldet auch intern abgefangene C++-Ausnahmen („code 0x…“) – die sind kein Absturz
                fatal = "Fatal Python error" in old or "Traceback" in old or \
                    re.search(r"Windows fatal exception: (?!code 0x)", old)
                if fatal or CLEAN_EXIT_MARK not in old:
                    startlog = ""
                    try:
                        startlog = (DATA_DIR / "startup.log").read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        pass
                    globals()["_PREV_UNCLEAN"] = {"log": old, "fatal": bool(fatal), "startup": startlog,
                                                  "since": cur.stat().st_mtime}
                try:                                        # das vorige Protokoll immer aufheben (auch sauber beendet)
                    (DATA_DIR / "crash-previous.log").write_text(old, encoding="utf-8")
                except OSError:
                    pass
                if fatal or CLEAN_EXIT_MARK not in old:     # jedes unerwartete Ende aufheben, nicht nur „fatal“
                    cur.replace(last)
            except OSError:
                pass
        fh = open(cur, "w", encoding="utf-8", buffering=1)
        fh.write(f"{head}\nStart am {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        faulthandler.enable(fh, all_threads=True)
        globals()["_CRASH_FH"] = fh               # offen halten, solange NeoNote läuft

        def hook(t, v, tb):                       # nicht abgefangene Python-Fehler ebenfalls festhalten
            try:
                fh.write("\n" + "".join(traceback.format_exception(t, v, tb)))
            except Exception:
                pass
            sys.__excepthook__(t, v, tb)
        sys.excepthook = hook
    except Exception:
        pass


CLEAN_EXIT_MARK = "– sauber beendet –"
SAFE_MODE = False          # sicherer Modus: ohne Hardware-Video, Weichzeichner und Mediensteuerung (nur diese Sitzung)


def safe_mode_wanted(settings):
    """Sicher starten? Ja, wenn gewünscht – oder wenn der letzte Start kurz danach unerwartet endete."""
    if os.environ.get("NEONOTE_SAFE") or "--safe" in sys.argv or settings.value("system/safe_mode", False, type=bool):
        return "gewünscht"
    if not settings.value("crash/early", False, type=bool):
        return ""
    try:
        old = (DATA_DIR / "crash-current.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return "" if CLEAN_EXIT_MARK in old else "nach Absturz"


def crash_report_text():
    """Bericht über das unerwartete Ende des letzten Starts – zum Kopieren für eine Fehlermeldung."""
    prev = globals().get("_PREV_UNCLEAN")
    if not prev:
        return ""
    since = prev["since"]
    m = re.search(r"Start am (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", prev["log"])
    if m:
        try:
            since = time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
        except ValueError:
            pass
    events = windows_crash_events(since)
    prev["events"] = events
    parts = [f"{APP_NAME} {version_label()} – {platform.system()} {platform.release()} ({platform.version()})",
             "", "== Protokoll des letzten Starts ==", prev["log"].strip()]
    if prev.get("startup"):
        parts += ["", "== Startzeiten ==", prev["startup"].strip()]
    if events:
        parts += ["", "== Windows-Ereignisanzeige ==", events]
    return "\n".join(parts)


def mark_clean_exit(why="sauber beendet"):
    """Am Ende ins Protokoll schreiben: Fehlt die Marke beim nächsten Start, endete NeoNote unerwartet."""
    crash_note(f"– {why} –" if why != "sauber beendet" else CLEAN_EXIT_MARK)
    if why != "sauber beendet":
        crash_note(CLEAN_EXIT_MARK)              # Abmelden/Herunterfahren zählt nicht als Absturz


def windows_crash_events(since):
    """Absturzmeldungen von Windows (Ereignisanzeige ▸ Anwendung, Ereignis 1000/1001) zu NeoNote.exe seit „since“."""
    if not IS_WIN:
        return ""
    try:
        r = subprocess.run(["wevtutil", "qe", "Application", "/q:*[System[(EventID=1000 or EventID=1001)]]",
                            "/c:20", "/rd:true", "/f:text"], capture_output=True, timeout=8,
                           creationflags=0x08000000)                       # CREATE_NO_WINDOW
        raw = r.stdout
        if b"\x00" in raw[:200]:
            text = raw.decode("utf-16", errors="replace")
        else:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("oem" if IS_WIN else (locale.getpreferredencoding(False) or "latin-1"),
                                  errors="replace")
    except Exception as e:
        return f"(Ereignisanzeige nicht lesbar: {e!r})"
    since -= 5
    out = []
    for block in re.split(r"\r?\n(?=Event\[\d+\])", text):
        if "neonote" not in block.lower():
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})(?:\.\d+)?(Z)?", block)
        if m:
            try:
                tt = time.strptime(m.group(1) + " " + m.group(2), "%Y-%m-%d %H:%M:%S")
                t = calendar.timegm(tt) if m.group(3) else time.mktime(tt)      # „Z“ = UTC
                if t < since:                         # ältere Abstürze gehören nicht hierher
                    continue
            except ValueError:
                pass
        out.append(block.strip())
    return "\n\n".join(out[:3])


class HangWatch:
    """Hänger-Wächter: Reagiert die Oberfläche länger als ein paar Sekunden nicht, steht im Absturzprotokoll,
    an welcher Stelle im Programm sie gerade hängt – und wie lange es gedauert hat. Kostet praktisch nichts."""
    LIMIT = 5.0

    def __init__(self, parent):
        self.beat = time.monotonic()
        self.main = threading.main_thread().ident
        self.timer = QTimer(parent, interval=500, timeout=self._tick)
        self.timer.start()
        self.stop = threading.Event()
        threading.Thread(target=self._run, name="NeoNote-Waechter", daemon=True).start()

    def _tick(self):
        self.beat = time.monotonic()

    def _run(self):
        reported, last = None, time.monotonic()
        while not self.stop.wait(1.0):
            now = time.monotonic()
            if now - last > 3.0:                    # der Wächter selbst stand: Standby/Ruhezustand, kein Hänger
                self.beat, reported = now, None
            last = now
            gap = now - self.beat
            if gap > self.LIMIT and reported is None:
                reported = self.beat
                try:
                    import traceback
                    frame = sys._current_frames().get(self.main)
                    stack = "".join(traceback.format_stack(frame)[-12:]) if frame else "(unbekannt)\n"
                except Exception as e:
                    stack = f"(Stack nicht lesbar: {e})\n"
                crash_note(f"Oberfläche reagiert seit {gap:.0f} s nicht – hier hängt es:\n{stack}".rstrip())
            elif reported is not None and self.beat > reported:
                crash_note(f"Oberfläche reagiert wieder (Hänger dauerte {self.beat - reported:.1f} s)")
                reported = None


def crash_note(text):
    """Kurze Notiz ins Absturzprotokoll (z. B. welches Video, welche Spur) – nur sichtbar, wenn danach etwas abstürzt."""
    fh = globals().get("_CRASH_FH")
    if fh:
        try:
            fh.write(f"{time.strftime('%H:%M:%S')}  {text}\n")
        except Exception:
            pass


def main():
    if "--setup" in sys.argv:
        close_boot_splash()
        sys.exit(run_setup())
    if os.environ.get("NEONOTE_SELFTEST"):
        _selftest()
        return
    migrate_from_darkplayer()
    s = QSettings(APP_NAME, APP_NAME)
    global SAFE_MODE
    SAFE_MODE = safe_mode_wanted(s)
    if SAFE_MODE:
        os.environ.setdefault("QT_FFMPEG_DECODING_HW_DEVICE_TYPES", ",")    # Qt Multimedia ebenfalls ohne Hardware
    apply_video_env(s)
    blur = s.value("theme/blur", DEFAULT_THEME["blur"], type=bool)
    opacity = s.value("theme/opacity", DEFAULT_THEME["opacity"], type=int)
    # KWin kann Fenster nur über eine X11-Eigenschaft weichzeichnen lassen. Unter Wayland
    # läuft der Player dafür über XWayland – nur wenn alles Nötige vorhanden ist.
    if (blur and opacity < 100 and os.environ.get("XDG_SESSION_TYPE") == "wayland"
            and "QT_QPA_PLATFORM" not in os.environ and os.environ.get("DISPLAY")
            and "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "").upper()
            and ctypes.util.find_library("xcb-cursor") and ctypes.util.find_library("X11")):
        os.environ["QT_QPA_PLATFORM"] = "xcb"
    if IS_WIN and not getattr(sys, "frozen", False):
        # Nur beim Start aus dem Quelltext (sonst gruppiert Windows mit python.exe). Die installierte NeoNote.exe
        # bekommt bewusst keine eigene Kennung: dann gehören angeheftete Verknüpfungen auf NeoNote.exe
        # (auch mit eigenem Symbol) und das laufende Fenster zum selben Taskleisten-Knopf.
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("NeoNote.MediaPlayer")
        except Exception:
            pass
    QApplication.setApplicationName(APP_NAME)
    QApplication.setDesktopFileName(FLATPAK_ID or "neonote")     # Flatpak: Desktop-Datei heißt wie die App-ID
    if FLATPAK_ID and sys.argv:       # X11-Fensterklasse = App-ID, damit die Taskleiste Fenster und Starter zusammenführt
        sys.argv[0] = FLATPAK_ID
    _start_mark("Module geladen")
    app = QApplication(sys.argv)
    _start_mark("QApplication erstellt")
    if "--restart" in sys.argv:       # warten, bis die alte Instanz ihren Server freigegeben hat
        for _ in range(50):
            probe = QLocalSocket(); probe.connectToServer(SERVER_NAME)
            if not probe.waitForConnected(100):
                break
            probe.disconnectFromServer(); time.sleep(0.1)
    files = [arg_to_path(a) for a in sys.argv[1:] if not a.startswith("-")]
    # Läuft NeoNote schon? Dann Dateien dorthin schicken und beenden.
    sock = QLocalSocket()
    sock.connectToServer(SERVER_NAME)
    if "--quit" in sys.argv or "--setup" in sys.argv or "--background" in sys.argv:
        close_boot_splash()           # Installer, Beenden und Vorladen zeigen kein Startbild des Starters
    if "--quit" in sys.argv:          # vom Installer: laufende Instanz sauber beenden – selbst nie starten
        if sock.waitForConnected(1500):
            sock.write(json.dumps({"cmd": "quit"}).encode("utf-8"))
            sock.flush(); sock.waitForBytesWritten(1500)
            sock.disconnectFromServer()
        return
    if sock.waitForConnected(400):
        close_boot_splash()
        if IS_WIN:
            try:   # die laufende Instanz darf ihr Fenster nach vorn holen (Klick kam ja vom Benutzer)
                ctypes.windll.user32.AllowSetForegroundWindow(-1)
            except Exception:
                pass
        sock.write(json.dumps(files).encode("utf-8"))
        sock.flush(); sock.waitForBytesWritten(1500)
        sock.disconnectFromServer()
        return
    setup_crash_log()                 # erst hier: eine zweite Instanz darf das Protokoll der ersten nicht anfassen
    if SAFE_MODE:
        crash_note(f"Sicherer Modus ({SAFE_MODE}): ohne Hardware-Video, Weichzeichner, Mediensteuerung")
    # Endet NeoNote in den ersten 45 Sekunden ohne sauberes Beenden, startet es beim nächsten Mal sicher
    s.setValue("crash/early", True)
    QTimer.singleShot(45000, lambda: s.remove("crash/early"))
    app.lastWindowClosed.connect(lambda: crash_note("Letztes Fenster geschlossen → Qt beendet NeoNote"))
    app.aboutToQuit.connect(lambda: (s.remove("crash/early"), mark_clean_exit()))
    app.commitDataRequest.connect(lambda *_: (s.remove("crash/early"), mark_clean_exit("Abmelden/Herunterfahren")))
    crash_note(f"Videodecoder: {os.environ.get('QT_FFMPEG_DECODING_HW_DEVICE_TYPES', 'automatisch')}")
    if not IS_WIN:
        crash_note(f"Anzeige: {QGuiApplication.platformName()}, Sitzung {os.environ.get('XDG_SESSION_TYPE', '?')}, "
                   f"Desktop {os.environ.get('XDG_CURRENT_DESKTOP', '?')}, DISPLAY={'ja' if os.environ.get('DISPLAY') else 'nein'}"
                   f"{', Flatpak' if FLATPAK_ID else ''}")
    app.setStyle(NeoStyle())
    global _SPLASH
    background = "--background" in sys.argv          # Vorladen beim Anmelden: kein Startbild, kein Fenster
    if s.value("ui/splash", True, type=bool) and not os.environ.get("NEONOTE_NOSPLASH") and not background:
        _SPLASH = Splash(); _SPLASH.show()
        QApplication.processEvents()
        close_boot_splash()                       # nahtlos vom Startbild des Starters übernehmen
        _start_mark("Startbild sichtbar")
        splash_step(tr_("Lade die Einstellungen …"), 8)
    w = MainWindow()
    server = QLocalServer(w)
    server.setSocketOptions(QLocalServer.UserAccessOption)   # nur der eigene Benutzer darf Dateien schicken
    QLocalServer.removeServer(SERVER_NAME)
    server.listen(SERVER_NAME)
    server.newConnection.connect(lambda: w.receive_message(server.nextPendingConnection()))
    geo = s.value("window/geometry")
    if geo:
        w.restoreGeometry(geo)
    lib = s.value("window/geo_lib")
    if s.value("window/closed_in_np", False, type=bool) and isinstance(lib, QRect) and lib.isValid():
        w.setGeometry(lib)                         # zuletzt in „Wird gespielt“ beendet: Bibliotheksgröße
    close_boot_splash()                           # falls ohne eigenes Startbild gestartet
    for ms in (500, 2000, 6000):                  # Sicherheitsnetz: das Startbild des Starters liegt immer oben –
        QTimer.singleShot(ms, close_boot_splash)  # bleibt es hängen, würde es das Programm verdecken
    if background:
        crash_note("Im Hintergrund vorgeladen (Anmeldung)")
        w._mini_was_max = s.value("window/maximized", False, type=bool)   # beim ersten Öffnen wie zuletzt
        if getattr(w, "tray", None) is not None:
            w.tray.setVisible(True)
    elif s.value("window/maximized", False, type=bool):
        w.showMaximized()
    else:
        w.show()
    if _SPLASH is not None:
        w._splash = _SPLASH          # Referenz halten, bis das Ausblenden fertig ist
        _SPLASH.finish(w)
        _SPLASH = None
    if not background:               # Windows: sonst landet das Fenster oft hinter anderen (Startbild hatte den Vordergrund)
        for ms in (0, 400, 1000):
            QTimer.singleShot(ms, lambda: w.isVisible() and not w.isActiveWindow() and win_force_front(w))
    QTimer.singleShot(0, write_startup_log)
    QTimer.singleShot(2500, w.show_whats_new_after_update)
    QTimer.singleShot(1800, w.show_crash_report)
    if files:
        QTimer.singleShot(300, lambda: w.open_files(files))
    if IS_WIN and not mpv_available() and not s.value("win/mpv_asked", False, type=bool):
        def ask():
            s.setValue("win/mpv_asked", True)
            MpvDownloadDialog(w).exec()
        QTimer.singleShot(1200, ask)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
