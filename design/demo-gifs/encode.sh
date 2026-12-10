#!/bin/sh
# encode.sh <frame-dir> <out.gif> — 15 fps PNG frames to a 960x600 looping GIF.
set -eu
in=$1; out=$2
ffmpeg -v error -y -framerate 15 -i "$in/f%04d.png" \
  -vf "scale=960:600:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" \
  -loop 0 "$out"
ls -l "$out"
