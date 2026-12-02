#!/bin/sh
# Baut NeoNote-Setup-<Version>.exe. Unter Windows in Git-Bash/MSYS ausführen (oder unter Linux mit Wine):
#   Voraussetzungen: Python 3.12 (64 Bit), NSIS 3 (makensis im PATH)
#   pip install pyside6-essentials pyside6-addons mutagen python-mpv pyinstaller py7zr certifi \
#       winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media \
#       winrt-Windows.Media.Playback winrt-Windows.Storage winrt-Windows.Storage.Streams
# Die Versionsnummer kommt aus APP_VERSION in neonote.py.
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n 's/^APP_VERSION = "\(.*\)"/\1/p' ../neonote.py)
LABEL="$VERSION"; [ "$(echo "$VERSION" | cut -d. -f4)" -ge 90 ] 2>/dev/null && LABEL="$VERSION Beta"   # Testversion
python make_version.py ../neonote.py
python splash/make_start_splash.py ../neonote.py start_splash.png
# Startfenster des Setups (zeigt die Version) – neu bauen, sonst steht dort die Version vom letzten Mal
if command -v x86_64-w64-mingw32-gcc >/dev/null 2>&1; then
    (cd splash && cp ../neonote.ico . && python make_splash.py "$LABEL" logo.png \
        && x86_64-w64-mingw32-windres splash.rc -O coff -o splash_res.o \
        && x86_64-w64-mingw32-gcc -O2 -municode -mwindows -o neonote-splash.exe splash.c splash_res.o -lm -s)
else
    echo "Hinweis: mingw fehlt – splash/neonote-splash.exe wird nicht neu gebaut (Version im Setup-Fenster prüfen)"
fi
python make_icons.py icons
python -m PyInstaller --noconfirm --clean neonote.spec
makensis -DVERSION="$VERSION" neonote.nsi
echo "Fertig: windows/NeoNote-Setup-$VERSION.exe"
