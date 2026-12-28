#!/bin/bash
set -eu
cd "$(dirname "$0")"
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=32 BLOODSHOT_BOUNCES=3
o=target/master-vertical
mkdir -p "$o"
for p in {0..2}; do
  at=$(for ((f=p;f<850;f+=3)); do if [ ! -s "$o/f$f.png" ] || ! tail -c 8 "$o/f$f.png" | LC_ALL=C grep -aq IEND; then echo "f$f"; fi; done | paste -sd, -)
  [ -n "$at" ] || continue
  ./target/balle_de_match --stills "$o" --at "$at" --size 1080x1920 --scale 2 --shutter-deg 180 </dev/null >"$o/part$p.log" 2>&1 &
done
wait
for ((i=0;i<850;i++)); do test -s "$o/f$i.png" || { echo "Missing $i"; exit 1; }; done
ffmpeg -v error -xerror -y -framerate 30 -start_number 0 -i "$o/f%d.png" -i portrait/brouillon.mp4 -map 0:v -map 1:a -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$o/final.mp4"
ffmpeg -v error -xerror -i "$o/final.mp4" -f null -
ffprobe -v error -show_entries stream=codec_type,width,height,duration,nb_frames -of csv "$o/final.mp4"
cp "$o/final.mp4" ../../films/balle-de-match-vertical-1080x1920.mp4
