#!/bin/bash
# Installs "YouTube Downloader" into ~/Applications. Needs Homebrew (https://brew.sh).
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
for tool in yt-dlp ffmpeg; do command -v "$tool" >/dev/null || brew install "$tool"; done

app="$HOME/Applications/YouTube Downloader.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp ytdl_app.py icons/AppIcon.icns "$app/Contents/Resources/"
cat > "$app/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>YouTube Downloader</string>
<key>CFBundleIdentifier</key><string>local.youtube-downloader</string>
<key>CFBundleExecutable</key><string>YouTube Downloader</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.1</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSAppTransportSecurity</key><dict><key>NSAllowsLocalNetworking</key><true/></dict>
</dict></plist>
EOF
rm -f "$app/Contents/MacOS/run"
swiftc -O window.swift -o "$app/Contents/MacOS/YouTube Downloader"
codesign --force -s - "$app" 2>/dev/null
touch "$app"  # makes Finder and Spotlight pick up the icon
echo "Installed: $app"
