#!/bin/sh
# Build the Phase-1 silent cut (music + SFX, no voice): مبادئ الرياضات والإحصاء (جزء الرياضيات)
# Run with Git Bash from this folder. LIB was printed by the skill's setup.sh.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-C:/Users/SAQR7/lemo-opuscar}
export LIB
# split form for git-bash node paths
LIB_BASH=$(echo "$LIB" | sed 's|^\([A-Za-z]\):|/\L\1|')
[ -f "$LIB_BASH/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
cd "$LIB_BASH"
node core/render/events.mjs "$HERE" --size 1080x1920
node core/render/video.mjs "$HERE" --fps 30 --size 1080x1920 --workers 3 --out "$HERE/out/video.mp4"
"$LIB_BASH/.venv/bin/python" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/deliverables/Initial_Silent_Video.mp4" 30 0
cp "$HERE/deliverables/Initial_Silent_Video.mp4" "$HERE/mathematics-film.mp4"
ffmpeg -y -ss 6 -i "$HERE/deliverables/Initial_Silent_Video.mp4" -frames:v 1 -q:v 3 "$HERE/poster.jpg" 2>/dev/null || true
cp "$HERE/Script.md" "$HERE/deliverables/Script.md"
echo "done: $HERE/deliverables/Initial_Silent_Video.mp4"
