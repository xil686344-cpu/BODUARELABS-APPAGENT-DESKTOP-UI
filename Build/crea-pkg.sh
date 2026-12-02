#!/bin/bash
# Build .pkg installer — eseguire SU MAC (Catalina+). Stile MIDI-GEN.
# Uso: bash Build/crea-pkg.sh
set -e
cd "$(dirname "$0")/.."
VERSION="1.0.0"
ID="com.boduarelabs.appagent"
BUILD_DIR=".build-pkg"
PAYLOAD="$BUILD_DIR/payload"

echo "1/5 pyinstaller (x86_64, Catalina-safe)..."
python3 -m pip install --user pyinstaller 2>/dev/null || true
ARCHFLAGS="-arch x86_64" python3 -m PyInstaller --noconfirm --windowed \
  --name "AppAgent-V1" --osx-bundle-identifier "$ID.v1" src/appagent_ui.py
ARCHFLAGS="-arch x86_64" python3 -m PyInstaller --noconfirm --windowed \
  --name "AppAgent-V2" --osx-bundle-identifier "$ID.v2" src/appagent_v2_ui.py

echo "2/5 payload /Applications..."
rm -rf "$BUILD_DIR"
mkdir -p "$PAYLOAD"
cp -R dist/AppAgent-V1.app dist/AppAgent-V2.app "$PAYLOAD/"
codesign --force --deep --sign - "$PAYLOAD/AppAgent-V1.app"
codesign --force --deep --sign - "$PAYLOAD/AppAgent-V2.app"

echo "3/5 component pkg..."
pkgbuild --root "$PAYLOAD" --identifier "$ID" --version "$VERSION" \
  --install-location "/Applications" "$BUILD_DIR/appagent-component.pkg"

echo "4/5 product pkg..."
productbuild --distribution Build/Distribution.xml --resources Build/pkg \
  --package-path "$BUILD_DIR" "./AppAgent-$VERSION.pkg"

echo "5/5 fatto: AppAgent-$VERSION.pkg (firma ad-hoc; per clienti: Developer ID + notarytool + staple)"
