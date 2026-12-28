#!/bin/bash
# fin-hd.sh : redraw in Full HD the pictures changed by round 14, then assemble the film.
cd "$(dirname "$0")/.."
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=32 BLOODSHOT_BOUNCES=3
o=cartoon-v2-hd; r=cartoon-v2-hd/retouche; mkdir -p $r
seq_at() { for f in $(seq $1 $2); do echo f$f; done | paste -sd, -; }
for s in "206 216" "448 456" "457 466"; do ./target/cartoon_v2_hd16 --stills $r --at $(seq_at $s) --size 1080x1920 --scale 2 --shutter-deg 120 </dev/null >/dev/null 2>&1 & done; wait
ls $r/f*.png | wc -l; cp $r/f*.png $o/
./target/cartoon_v2_hd16 --audio-out target/son_v2.wav >/dev/null 2>&1
ls $o/f*.png | wc -l
F=../../films/cartoon-balle-de-match-v2-vertical-1080x1920
enc() { ffmpeg -loglevel error -n -framerate 30 -i $o/f%d.png -i target/son_v2.wav -map 0:v -map 1:a -shortest -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset $2 -crf $1 -c:a aac_at -b:a $3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$4"; }
enc 16 slow 192k $F.mp4; enc 25 slower 160k $F-telephone.mp4; ls -l $F*
