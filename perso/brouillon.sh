#!/bin/bash
# perso/brouillon.sh <name> : build, render the whole draft, make the clip and three sheets.
set -e
n=$1; ./b.sh $n; SPP=6 SHUTTER=120 ./clip.sh target/$n essai/$n 0 804 6
target/$n --audio-out target/son_$n.wav >/dev/null 2>&1
ffmpeg -loglevel error -y -framerate 30 -i essai/$n/f%d.png -i target/son_$n.wav -shortest -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 19 -c:a aac_at -b:a 192k essai/$n.mp4
./planche.sh essai/$n 0 377 8 16 essai/$n-a.png 155
./planche.sh essai/$n 378 625 6 14 essai/$n-b.png 175
./planche.sh essai/$n 626 803 4 15 essai/$n-c.png 165
