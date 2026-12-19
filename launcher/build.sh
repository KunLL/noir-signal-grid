#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
stage="$(mktemp -d "$PWD/build/stage.XXXXXX")"
version=$(/usr/bin/plutil -extract version raw -o - ../theme.json)
app="Codex 赛博朋克.app"
archive="Noir-Signal-Grid-Launcher-$version-macOS-universal.zip"
(
  cd "$stage"
  mkdir NoirSignal.iconset "$app" "$app/Contents" "$app/Contents/MacOS" "$app/Contents/Resources"
  swift ../../Icon.swift
  iconutil -c icns NoirSignal.iconset -o "$app/Contents/Resources/NoirSignal.icns"
  cp ../../Info.plist "$app/Contents/"
  plutil -replace CFBundleShortVersionString -string "$version" "$app/Contents/Info.plist"
  cp ../../../theme.css ../../theme.js "$app/Contents/Resources/"
  for arch in arm64 x86_64; do
    swiftc -swift-version 5 -target "$arch-apple-macosx13.0" -O -parse-as-library ../../Launch.swift ../../Renderer.swift -o "$arch"
  done
  lipo -create arm64 x86_64 -output "$app/Contents/MacOS/NoirSignal"
  codesign --force --sign - "$app"
  codesign --verify --strict "$app"
  "$app/Contents/MacOS/NoirSignal" --check
  ditto -c -k --norsrc --keepParent "$app" "$archive"
  mv "$archive" ..
)
shasum -a 256 "build/$archive"
