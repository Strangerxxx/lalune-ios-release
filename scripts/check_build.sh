#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <LaLune.app> <version>" >&2
  exit 1
fi
app=$1
version=$2

info() {
  plutil -extract "$2" raw -o - "$1/Info.plist"
}

mismatch=0
expect() {
  if [[ "$2" != "$3" ]]; then
    echo "$1 is '$2', expected '$3'" >&2
    mismatch=1
  fi
}

build=$(info "$app" CFBundleVersion)

check_bundle() {
  local bundle=$1 bundle_id=$2 value
  value=$(info "$bundle" CFBundleIdentifier)
  expect "$bundle CFBundleIdentifier" "$value" "$bundle_id"
  value=$(info "$bundle" CFBundleShortVersionString)
  expect "$bundle CFBundleShortVersionString" "$value" "$version"
  value=$(info "$bundle" CFBundleVersion)
  expect "$bundle CFBundleVersion" "$value" "$build"
}

check_bundle "$app" dev.lalune.lalune
check_bundle "$app/PlugIns/LaLuneTunnel.appex" dev.lalune.lalune.tunnel
if [[ $mismatch -ne 0 ]]; then
  exit 1
fi

echo "LaLune $version ($build): bundle IDs and versions match"
