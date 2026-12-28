#!/bin/bash
# hd.sh <bin> <from_frame> <to_frame> : one 1080p part, silent, target/hd/p_<from>_<to>.mp4
b=$1; a=$2; z=$3; cd "${ARBRE:?dossier du clone de bloodshot}"; mkdir -p target/hd
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=${SPP:-32} BLOODSHOT_BOUNCES=3
o=$(printf target/hd/p_%03d_%03d $a $z); f=$(python3 -c "print('%.6f'%($a/30))"); t=$(python3 -c "print('%.6f'%($z/30))")
$b -o $o.mp4 --size 1920x1080 --scale 2 --fps 30 --crf 13 --from ${f}s --to ${t}s --no-verify --no-audio </dev/null > $o.log 2>&1
echo "$o $(ffprobe -v error -show_entries stream=nb_frames,width -of csv=p=0 $o.mp4) attendu $((z-a))"; tail -n1 $o.log | tr '\r' '\n' | grep -oE "in [0-9]+ ms"
