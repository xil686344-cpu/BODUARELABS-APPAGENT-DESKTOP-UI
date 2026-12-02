#!/bin/bash
# Build .app + .dmg — eseguire SU MAC (Catalina+). Stile MIDI-GEN.
# Uso: bash Build/crea-dmg.sh
set -e
cd "$(dirname "$0")/.."
VERSION="1.0.0"
APP1="AppAgent-V1"
APP2="AppAgent-V2"
ID="com.boduarelabs.appagent"
BUILD_DIR=".build-dmg"

echo "1/4 pyinstaller (x86_64, Catalina-safe)..."
python3 -m pip install --user pyinstaller 2>/dev/null || true
ARCHFLAGS="-arch x86_64" python3 -m PyInstaller --noconfirm --windowed \
  --name "$APP1" --osx-bundle-identifier "$ID.v1" src/appagent_ui.py
ARCHFLAGS="-arch x86_64" python3 -m PyInstaller --noconfirm --windowed \
  --name "$APP2" --osx-bundle-identifier "$ID.v2" src/appagent_v2_ui.py

echo "2/4 staging DMG..."
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cp -R "dist/$APP1.app" "$BUILD_DIR/"
cp -R "dist/$APP2.app" "$BUILD_DIR/"
cp README.md "$BUILD_DIR/Leggiprima.txt" 2>/dev/null || true

echo "3/4 firma ad-hoc..."
codesign --force --deep --sign - "$BUILD_DIR/$APP1.app"
codesign --force --deep --sign - "$BUILD_DIR/$APP2.app"

echo "4/4 DMG..."
rm -f "AppAgent-$VERSION.dmg"
hdiutil create -volname "AppAgent $VERSION" -srcfolder "$BUILD_DIR" -ov -format UDZO "AppAgent-$VERSION.dmg"
echo "Fatto: AppAgent-$VERSION.dmg (firma ad-hoc: al primo avvio Click destro > Apri)"
