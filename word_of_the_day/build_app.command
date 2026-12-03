#!/bin/zsh
# Rebuilds "Word of the Day.app" (standalone) and installs it in /Applications.
# Run this after changing gui.py, core.py, words.py or python_practice.py.
set -e
cd -- "${0:A:h}"
B="$PWD/.build"
mkdir -p "$B"

# the .venv with what the app needs (made from the same Python as the video editor)
[ -d .venv ] || /opt/anaconda3/bin/python3 -m venv .venv
.venv/bin/pip install -q customtkinter pyinstaller pillow

# app icon (drawn by make_icon.py the first time)
[ -f app_icon.png ] || .venv/bin/python make_icon.py
if [ ! -f "$B/AppIcon.icns" ] || [ app_icon.png -nt "$B/AppIcon.icns" ]; then
  I="$B/icon.iconset"; rm -rf "$I"; mkdir -p "$I"
  for s in 16 32 128 256 512; do
    sips -z $s $s app_icon.png --out "$I/icon_${s}x${s}.png" >/dev/null
    sips -z $((s*2)) $((s*2)) app_icon.png --out "$I/icon_${s}x${s}@2x.png" >/dev/null
  done
  iconutil -c icns "$I" -o "$B/AppIcon.icns"
fi

.venv/bin/pyinstaller --noconfirm --windowed --name "Word of the Day" --icon "$B/AppIcon.icns" \
  --osx-bundle-identifier local.word-of-the-day \
  --distpath "$B/dist" --workpath "$B/work" --specpath "$B" \
  --collect-all customtkinter \
  --hidden-import core --hidden-import words --hidden-import python_practice \
  gui.py

codesign --force --deep -s - "$B/dist/Word of the Day.app" 2>/dev/null

rm -rf "/Applications/Word of the Day.app"
ditto "$B/dist/Word of the Day.app" "/Applications/Word of the Day.app"
echo
echo "Installed: /Applications/Word of the Day.app"
[ -t 0 ] && read "?Press Enter to close..."
exit 0
