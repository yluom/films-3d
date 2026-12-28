#!/bin/bash
# cartoon-hd.sh : the cartoon in 1080x1920 version 2, from draft 14. Can be run again: only missing pictures are drawn.
cd "$(dirname "$0")"
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=32 BLOODSHOT_BOUNCES=3
o=${1:-cartoon-v2-hd}; mkdir -p $o; echo "start $(date +%T)"
for p in 0 1 2 3; do
  at=$(for ((f=p;f<804;f+=4)); do if [ ! -s $o/f$f.png ] || ! tail -c 8 $o/f$f.png | LC_ALL=C grep -aq IEND; then echo f$f; fi; done | paste -sd, -)
  [ -n "$at" ] && ./target/cartoon_v2_hd --stills $o --at "$at" --size 1080x1920 --scale 2 --shutter-deg 120 </dev/null >$o/log$p 2>&1 &
done; wait; echo "end $(date +%T)"; ls $o/f*.png | wc -l; tail -n 2 $o/log?
