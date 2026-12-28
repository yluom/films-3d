#!/bin/bash
set -eu
cd "$(dirname "$0")"
o=${1:-portrait}
P=${2:-4}
mkdir -p "$o"
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=${SPP:-6} BLOODSHOT_BOUNCES=2
if [[ "$o" == test* ]]; then
 frames=(12 72 102 132 174 222 252 300 328 364 380 410 442 464 492 508 522 548 562 582 604 612 624 646 664 678 694 712 738 760 786 822)
else
 frames=($(seq 0 2 848))
fi
for ((i=0;i<P;i++)); do
 at=$(for ((k=i;k<${#frames[@]};k+=P)); do f=${frames[k]}; if [[ ! -s "$o/f$f.png" ]]; then echo "f$f"; fi; done|paste -sd, -)
 [[ -n "$at" ]] || continue
 ./target/balle_de_match --stills "$o" --at "$at" --size 540x960 --scale 1 --shutter-deg 0 </dev/null >"$o/log$i" 2>&1 &
done
wait
for f in "${frames[@]}"; do test -s "$o/f$f.png" || { echo "Missing $f"; exit 1; }; echo "file 'f$f.png'"; done >"$o/list"
if [[ "$o" == test* ]]; then
 ffmpeg -y -v error -f concat -i "$o/list" -vf "scale=162:288,tile=8x4" -frames:v 1 -q:v 2 "$o/sheet.jpg"
else
 ffmpeg -v error -y -r 15 -f concat -i "$o/list" -i ../film_v3-joueur-personnalise/draft/brouillon.mp4 -map 0:v -map 1:a -r 30 -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -c:v libx264 -preset fast -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$o/brouillon.mp4"
fi
