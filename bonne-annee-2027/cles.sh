#!/bin/bash
# cles.sh <list> ... : key pictures at 540 px with their motion blur, one Blender per list, sheet s.png
cd "$(dirname "$0")"; rm -rf im; mkdir im; i=0; for p in "$@"; do i=$((i+1)); blender -b --factory-startup -P film.py -- $PWD/im 540 48 $p > log-$i 2>&1 & done; wait
grep -hE "Error|Traceback|line [0-9]" log-*; rm log-*; ffmpeg -v error -y -pattern_type glob -i 'im/f*.png' -vf "scale=400:-1,tile=6x3" -frames:v 1 s.png
