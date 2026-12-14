#!/usr/bin/env bash
# Renders social/template.html (or product.html, when the query has product=) to a PNG at the format's exact pixel size, with headless Chrome.
#   ./render.sh "format=post&tone=btc&eyebrow=onchain&head=Private onchain|bitcoin.&size=11" out.png
set -euo pipefail
query="${1:?usage: render.sh \"<query>\" <out.png>}"; out="${2:?usage: render.sh \"<query>\" <out.png>}"
here="$(cd "$(dirname "$0")" && pwd)"
chrome="${CHROME:-}"
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" google-chrome google-chrome-stable chromium chromium-browser; do
  [ -n "$chrome" ] && break
  if [ -x "$c" ] || command -v "$c" >/dev/null 2>&1; then chrome="$c"; fi
done
[ -n "$chrome" ] || { echo "Chrome not found. Set CHROME=/path/to/chrome" >&2; exit 1; }
case "$query" in *format=square*) size=1080,1080 ;; *format=story*) size=1080,1920 ;; *format=wide*) size=1600,900 ;; *format=og*) size=1200,630 ;; *) size=1080,1350 ;; esac
case "$query" in *product=*) page=product.html ;; *) page=template.html ;; esac
url="file://$here/$page?$(python3 -c 'import sys, urllib.parse as u; print(u.urlencode(u.parse_qsl(sys.argv[1], keep_blank_values=True)))' "$query")"
"$chrome" --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=9000 --window-size="$size" --screenshot="$out" "$url" 2>/dev/null
echo "$out ($size)"
