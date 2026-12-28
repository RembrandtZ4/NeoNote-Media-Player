#!/bin/bash
# Baut neonote_<Version>_all.deb (Debian 13, Ubuntu ab 24.10).  Aufruf: linux/build-deb.sh <Quellordner> <Version> <Zielordner>
set -e
S=$1 V=$2 O=$3; R=$(mktemp -d)/neonote_${V}_all; mkdir -p $R/DEBIAN; chmod 755 $R $R/DEBIAN
i(){ install -Dm$1 "$2" "$R$3"; }
i 644 $S/neonote.py /usr/share/neonote/neonote.py; for f in $S/i18n/*.json; do i 644 $f /usr/share/neonote/i18n/${f##*/}; done
i 755 $S/neonote.sh /usr/bin/neonote; i 644 $S/neonote.desktop /usr/share/applications/neonote.desktop
i 644 $S/neonote.png /usr/share/icons/hicolor/256x256/apps/neonote.png
i 644 $S/README.md /usr/share/doc/neonote/README.md; i 644 $S/THIRD_PARTY_NOTICES.md /usr/share/doc/neonote/THIRD_PARTY_NOTICES.md
echo deb > $R/usr/share/neonote/package-source; chmod 644 $R/usr/share/neonote/package-source
cat > $R/usr/share/doc/neonote/copyright <<X
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: NeoNote Media Player
Source: https://github.com/RembrandtZ4/NeoNote-Media-Player

Files: *
Copyright: 2026 RembrandtZ4
License: GPL-3
 On Debian systems, the full text of the GNU General Public License version 3
 can be found in the file "/usr/share/common-licenses/GPL-3".
X
printf 'neonote (%s) stable; urgency=medium\n\n  * See https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/tag/v%s\n\n -- RembrandtZ4 <RembrandtZ4@users.noreply.github.com>  %s\n' "$V" "$V" "$(date -R)" | gzip -9n > $R/usr/share/doc/neonote/changelog.gz
chmod 644 $R/usr/share/doc/neonote/*
cat > $R/DEBIAN/control <<X
Package: neonote
Version: $V
Architecture: all
Maintainer: RembrandtZ4 <RembrandtZ4@users.noreply.github.com>
Installed-Size: $(du -sk $R/usr | cut -f1)
Depends: python3 (>= 3.11), python3-pyside6.qtcore (>= 6.8), python3-pyside6.qtgui, python3-pyside6.qtwidgets, python3-pyside6.qtnetwork, python3-pyside6.qtmultimedia, python3-pyside6.qtopengl, python3-mutagen, python3-mpv, python3-jeepney, libqt6svg6, libxcb-cursor0
Recommends: qt6-wayland, qt6-image-formats-plugins, xdg-utils, ffmpeg
Section: sound
Priority: optional
Homepage: https://github.com/RembrandtZ4/NeoNote-Media-Player
Description: music and video player in the style of Windows Media Player 12
 NeoNote manages a music library with covers, ratings and smart playlists,
 plays videos through mpv, and offers synced lyrics, visualizations, an
 equalizer, internet radio, Jellyfin and casting to TVs and speakers.
X
(cd $R && find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums)
find $R -type d -exec chmod 755 {} +
dpkg-deb --root-owner-group -Zxz --build $R $O >/dev/null; ls -l $O/neonote_${V}_all.deb
