#!/bin/bash
# final5.sh : the vertical master of draft 5, 1080x1920, blur of motion. Can be run again: only missing pictures are drawn.
cd "$(dirname "$0")"
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=32 BLOODSHOT_BOUNCES=3
o=final5; mkdir -p $o
part(){ # from to processes
  for ((p=0;p<$3;p++)); do
    at=$(for ((f=$1+p;f<$2;f+=$3)); do if [ ! -s $o/f$f.png ] || ! tail -c 8 $o/f$f.png | LC_ALL=C grep -aq IEND; then echo f$f; fi; done | paste -sd, -)
    [ -n "$at" ] && ./target/bin_final5 --stills $o --at "$at" --size 1080x1920 --scale 2 --shutter-deg 180 </dev/null >$o/log$1.$p 2>&1 &
  done; wait; echo "$1-$2 $(date +%T)"; }
part 550 566 4
for r in "566 723" "723 850" "447 550" "0 242" "242 447"; do part $r 4; done
ls $o/f*.png | wc -l
