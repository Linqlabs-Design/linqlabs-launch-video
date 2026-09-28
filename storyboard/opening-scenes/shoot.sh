#!/bin/sh
# shoot.sh <name-without-ext>: render one storyboard frame from the local server to frames/<name>.png
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --virtual-time-budget=6000 --window-size=1920,1080 --screenshot="$(dirname "$0")/frames/$1.png" \
  "http://127.0.0.1:8765/$1.dc.html" >/dev/null 2>&1
