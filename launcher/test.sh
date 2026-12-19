#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
version=$(/usr/bin/plutil -extract version raw -o - ../theme.json)
stage="$(mktemp -d "$PWD/build/test.XXXXXX")"
ditto -x -k "build/Noir-Signal-Grid-Launcher-$version-macOS-universal.zip" "$stage"
app="$stage/Codex 赛博朋克.app"
codesign --verify --strict "$app"
archs="$(lipo -archs "$app/Contents/MacOS/NoirSignal")"
echo "Architectures $archs"
[[ " $archs " == *" arm64 "* && " $archs " == *" x86_64 "* ]]
cmp ../theme.css "$app/Contents/Resources/theme.css"
cmp theme.js "$app/Contents/Resources/theme.js"
"$app/Contents/MacOS/NoirSignal" --check
swiftc -swift-version 5 -parse-as-library Test.swift -o "$stage/test"
"$stage/test" "$app/Contents/Resources"
if [[ "${1:-}" == "--probe" ]]; then
  "$app/Contents/MacOS/NoirSignal" --probe
fi
