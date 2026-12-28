#!/bin/bash
# plaq.sh <bin> <tree> <out> <cols> frames(30fps film)... : quick stills at 640x360, 4 processes side by side
b=$1; tr=$2; o=$3; c=$4; shift 4; cd $tr; mkdir -p $o; export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=8 BLOODSHOT_BOUNCES=3
fr=("$@"); for k in 0 1 2 3; do l=""; for ((i=k;i<${#fr[@]};i+=4)); do l="$l${l:+,}f${fr[$i]}"; done; [ -n "$l" ] && $b --stills $o --at $l --size 640x360 --scale 1 </dev/null > $o/l$k.log 2>&1 & done; wait
in=""; for f in "${fr[@]}"; do in="$in -i $o/f$f.png"; done; n=${#fr[@]}; r=$(( (n+c-1)/c )); lay=""; for ((i=0;i<n;i++)); do lay="$lay${lay:+|}$(( (i%c)*640 ))_$(( (i/c)*360 ))"; done
ffmpeg -v error -y $in -filter_complex "xstack=inputs=$n:layout=$lay:fill=black" $o/sheet.png; grep -h error $o/*.log
