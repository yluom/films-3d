#!/bin/bash
# rendu.sh <folder> <width> <samples> <out.mp4> <crf> : sound and the 258 pictures in eight parts at once, then the clip
cd "$(dirname "$0")"; rm -rf "./$1"; mkdir -p $1; blender -b --factory-startup -P son.py -- $PWD/son.wav > log-son 2>&1 &
for p in 0-35 36-68 69-98 99-128 129-148 149-180 181-218 219-257; do blender -b --factory-startup -P film.py -- $PWD/$1 $2 $3 $p > log-$p 2>&1 & done; wait
grep -hE "Error|Traceback|line [0-9]" log-*; rm log-*; ls $1 | wc -l
ffmpeg -v error -y -framerate 30 -i $1/f%04d.png -i son.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -profile:v high -level 4.1 -preset slow -crf $5 -c:a aac -b:a 160k -shortest -movflags +faststart $4
