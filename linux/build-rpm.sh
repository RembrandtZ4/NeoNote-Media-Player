#!/bin/bash
# Baut neonote-<Version>-1.noarch.rpm (Fedora ab 43).  Aufruf: linux/build-rpm.sh <Quellordner> <Version> <Zielordner>
# Fedora hat kein Paket für python-mpv – die eine Datei mpv.py liegt deshalb bei (geprüft per SHA-256).
set -e
S=$(readlink -f "$1") V=$2 O=$(readlink -f "$3"); T=$(mktemp -d)
URL=https://files.pythonhosted.org/packages/22/f3/4c632eaacebfc62ab9414586137aecf6c0ea2a1e99708cf5a4c0dec13ae0/python_mpv-1.0.8-py3-none-any.whl
SHA=$(grep -A1 "python_mpv-1.0.8" "$S/flatpak/io.github.RembrandtZ4.NeoNote.yml" | grep -o "[0-9a-f]\{64\}")
curl -sSfL "$URL" -o $T/mpv.whl; echo "$SHA  $T/mpv.whl" | sha256sum -c --quiet
python3 -c "import zipfile,sys; open(sys.argv[2],'wb').write(zipfile.ZipFile(sys.argv[1]).read('mpv.py'))" $T/mpv.whl $T/mpv.py
cat > $T/neonote.spec <<X
Name: neonote
Version: $V
Release: 1
Summary: Music and video player in the style of Windows Media Player 12
License: GPL-3.0-only AND (GPL-2.0-or-later OR LGPL-2.1-or-later)
URL: https://github.com/RembrandtZ4/NeoNote-Media-Player
BuildArch: noarch
AutoReqProv: no
Requires: python3 >= 3.11, python3-pyside6 >= 6.8, python3-mutagen, python3-jeepney, mpv-libs, qt6-qtmultimedia, qt6-qtsvg, xcb-util-cursor, hicolor-icon-theme
Recommends: qt6-qtwayland, qt6-qtimageformats, xdg-utils, mpv
%description
NeoNote manages a music library with covers, ratings and smart playlists,
plays videos through mpv, and offers synced lyrics, visualizations, an
equalizer, internet radio, Jellyfin and casting to TVs and speakers.
%install
i() { install -Dm\$1 "\$2" "%{buildroot}\$3"; }
i 644 $S/neonote.py /usr/share/neonote/neonote.py
i 644 $T/mpv.py /usr/share/neonote/mpv.py
for f in $S/i18n/*.json; do i 644 \$f /usr/share/neonote/i18n/\${f##*/}; done
i 755 $S/neonote.sh /usr/bin/neonote
i 644 $S/neonote.desktop /usr/share/applications/neonote.desktop
i 644 $S/neonote.png /usr/share/icons/hicolor/256x256/apps/neonote.png
i 644 $S/README.md /usr/share/doc/neonote/README.md
i 644 $S/THIRD_PARTY_NOTICES.md /usr/share/licenses/neonote/THIRD_PARTY_NOTICES.md
i 644 $S/LICENSE /usr/share/licenses/neonote/LICENSE
echo rpm > %{buildroot}/usr/share/neonote/package-source
%files
%defattr(-,root,root,-)
/usr/bin/neonote
/usr/share/neonote
/usr/share/applications/neonote.desktop
/usr/share/icons/hicolor/256x256/apps/neonote.png
%doc /usr/share/doc/neonote
%license /usr/share/licenses/neonote
X
rpmbuild -bb --quiet --define "_topdir $T/rb" --define "_rpmdir $O" --define "_build_name_fmt %%{NAME}-%%{VERSION}-%%{RELEASE}.%%{ARCH}.rpm" \
  --define "_binary_payload w9.gzdio" --define "__brp_python_bytecompile %{nil}" --define "__os_install_post %{nil}" $T/neonote.spec
ls -l $O/neonote-$V-1.noarch.rpm
