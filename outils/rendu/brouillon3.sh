#!/bin/bash
# brouillon.sh <binary> <outdir> [WxH] [spp] : whole film at 15 fps, parts side by side, with the sound.
b=$1; o=$2; s=${3:-960x540}; n=${4:-8}; cd "${ARBRE:?dossier du clone de bloodshot}"; mkdir -p $o
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=$n BLOODSHOT_BOUNCES=3
t0=$(date +%s); e=(0 5 8 11 13.6 16 18.6 21 24.84); : > $o/list.txt
for i in 0 1 2 3 4 5 6 7; do $b -o $o/d$i.mp4 --size $s --scale 1 --fps ${FPS:-30} --from ${e[$i]}s --to ${e[$((i+1))]}s --no-verify --no-audio </dev/null > $o/d$i.log 2>&1 & echo "file 'd$i.mp4'" >> $o/list.txt; done; wait
$b --audio-out $o/son.wav </dev/null > $o/son.log 2>&1
[ -f $o/son.wav ] || cp target/balle_de_match.wav $o/son.wav
ffmpeg -v error -y -f concat -i $o/list.txt -i $o/son.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac_at -b:a 192k -movflags +faststart $o/brouillon.mp4
echo "$(( $(date +%s)-t0 )) s"; ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of csv $o/brouillon.mp4; ls -la $o/brouillon.mp4; tail -qn1 $o/d*.log | tr '\r' '\n' | grep -E "rendered|error" | cut -c1-140
