#!/bin/bash
# Re-render the README diagrams: edit generate.py, run this, then view the PNGs.
# Needs python3 and Chrome or Chromium; set CHROME to its path outside macOS.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

cd "$work"
python3 "$here/generate.py"
for page in *.html; do
  name="${page%.html}"
  height="$(grep -o 'class="wrap" style="height:[0-9]*' "$page" | grep -o '[0-9]*$')"
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size="1000,$height" --virtual-time-budget=1500 \
    --screenshot="$here/$name.png" "file://$work/$page" >/dev/null 2>&1
  echo "$name.png 1000x$height"
done
