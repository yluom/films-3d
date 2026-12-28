#!/bin/bash
# planche.sh <folder> <from> <to> <step> <cols> <out.png> [width=180] : numbered contact sheet
cd "$(dirname "$0")"; t=$(mktemp -d); i=0
for f in $(seq $2 $4 $3); do [ -f $1/f$f.png ] && { ffmpeg -v error -y -i $1/f$f.png -vf "scale=${7:-180}:-1" $t/$(printf %04d $i).png; i=$((i+1)); }; done
r=$(( (i+$5-1)/$5 )); ffmpeg -v error -y -i $t/%04d.png -vf "tile=$5x$r" -frames:v 1 $6; rm -r "$t"; echo "$i pictures, $r rows"
