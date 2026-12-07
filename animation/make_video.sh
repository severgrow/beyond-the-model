#!/usr/bin/env bash
# Record the film and encode it.  Usage: animation/make_video.sh <width> <height> <name> [frames_dir]
# Example: animation/make_video.sh 1920 1080 beyond-the-model_16x9
# Output: animation/out/<name>_master.mp4 (high quality, large) and animation/out/<name>.mp4 (smaller, kept in git).
# Needs: node + playwright (chromium), ffmpeg. Four recorder processes run side by side.
set -euo pipefail
W=$1; H=$2; NAME=$3; HERE="$(cd "$(dirname "$0")" && pwd)"; FR=${4:-/tmp/btm_frames_$NAME}; FPS=30; DUR=120; JOBS=4
rm -rf "$FR"; mkdir -p "$FR" "$HERE/out"
for j in $(seq 0 $((JOBS-1))); do
  node "$HERE/render.cjs" --w "$W" --h "$H" --fps $FPS --samples 4 --from $((DUR*j/JOBS)) --to $((DUR*(j+1)/JOBS)) --out "$FR" > "$FR/log$j.txt" 2>&1 &
done
wait
echo "frames: $(ls "$FR"/f*.png | wc -l)"
AUDIO=(); [ -f "$HERE/out/soundtrack.wav" ] && AUDIO=(-i "$HERE/out/soundtrack.wav" -af "loudnorm=I=-18:TP=-2:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest)
ffmpeg -y -loglevel error -framerate $FPS -i "$FR/f%05d.png" "${AUDIO[@]}" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$HERE/out/${NAME}_master.mp4"
ffmpeg -y -loglevel error -i "$HERE/out/${NAME}_master.mp4" -c:a copy -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$HERE/out/$NAME.mp4"
ls -la "$HERE/out/${NAME}_master.mp4" "$HERE/out/$NAME.mp4"
