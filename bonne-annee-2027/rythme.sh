#!/bin/bash
# rythme.sh : pictures 0-167 very small, one moment each; sheet rythme.png (14 a row, two rows a second)
cd "$(dirname "$0")"; rm -rf ry; mkdir ry; for p in 0-27 28-55 56-83 84-111 112-139 140-167; do MOMENTS=1 blender -b --factory-startup -P film.py -- $PWD/ry 216 6 $p > log-$p 2>&1 & done; wait
grep -hE "Error|Traceback|line [0-9]" log-* | sort | uniq -c; rm log-*; ffmpeg -v error -y -i ry/f%04d.png -vf "tile=14x6" -frames:v 1 rythme1.png; ffmpeg -v error -y -start_number 84 -i ry/f%04d.png -vf "tile=14x6" -frames:v 1 rythme2.png
