#!/bin/bash
# Ubuntu / Debian package from dist/SqueakID (made by PyInstaller). Usage: build_deb.sh <version> <output.deb>
set -e
v=$1; out=$2; r=$(mktemp -d)
mkdir -p "$r/DEBIAN" "$r/opt" "$r/usr/bin" "$r/usr/share/applications" "$r/usr/share/icons/hicolor/512x512/apps"
cp -r dist/SqueakID "$r/opt/SqueakID"; ln -s /opt/SqueakID/SqueakID "$r/usr/bin/squeakid"
python3 -c "from PIL import Image; Image.open('icon.png').resize((512, 512)).save('$r/usr/share/icons/hicolor/512x512/apps/squeakid.png')"
cat > "$r/usr/share/applications/squeakid.desktop" <<D
[Desktop Entry]
Type=Application
Name=SqueakID
Comment=Detect, count and classify rat ultrasonic vocalizations
Comment[es]=Detecta, cuenta y clasifica vocalizaciones ultrasónicas de ratas
Comment[pt]=Detecta, conta e classifica vocalizações ultrassônicas de ratos
Exec=/opt/SqueakID/SqueakID
Icon=squeakid
Terminal=false
Categories=Science;Education;
D
cat > "$r/DEBIAN/control" <<D
Package: squeakid
Version: $v
Architecture: amd64
Maintainer: Marcelo Araya-Salas <noreply@github.com>
Installed-Size: $(du -sk "$r/opt" | cut -f1)
Depends: libc6 (>= 2.35), libx11-6, libxext6
Recommends: libxft2, fonts-dejavu-core
Section: science
Priority: optional
Homepage: https://marce10.github.io/SqueakID/
Description: Detection, counting and classification of rat ultrasonic vocalizations
 Finds 50-kHz and 22-kHz calls in recordings, counts them and sorts 50-kHz calls into subtypes.
D
chmod -R u+rwX,go+rX,go-w "$r"
dpkg-deb -Zxz --root-owner-group --build "$r" "$out"
