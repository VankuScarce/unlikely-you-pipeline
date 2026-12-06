#!/bin/bash
# Encode the rendered frames + mix into the final mp4.
# Env: EP_DIR (episode folder), TE_TMP (scratch, default /tmp/te). Frames: $TE_TMP/long_frames/%06d.jpg
set -e
TMPD=${TE_TMP:-/tmp/te}
FR=$TMPD/long_frames
EP=${EP_DIR:?set EP_DIR}
OUT=${1:-$EP/long/final.mp4}
ffmpeg -y -v error -framerate 24 -i $FR/%06d.jpg -i $EP/long/build/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset medium -crf 20 -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -movflags +faststart \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -aac_coder fast -b:a 192k -shortest $TMPD/long_tmp.mp4
cp $TMPD/long_tmp.mp4 "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
