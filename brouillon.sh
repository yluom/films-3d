#!/bin/bash
# brouillon.sh <binary> <from> <to> <processes> : draft pictures f<from>..f<to-1>, 540x960, 30 fps, skips the ones already there. SPP sets the samples.
set -eu
cd "$(dirname "$0")"
b=$1; A=$2; Z=$3; P=$4; o=brouillon
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=${SPP:-6} BLOODSHOT_BOUNCES=${BOUNCES:-2}
for ((p=0;p<P;p++)); do
  at=$(for ((f=A+p;f<Z;f+=P)); do [ -s "$o/f$f.png" ] || echo "f$f"; done | paste -sd, -)
  [ -n "$at" ] || continue
  "$b" --stills "$o" --at "$at" --size 540x960 --scale 1 --shutter-deg "${SHUTTER:-0}" </dev/null >"$o/log_${A}_$p" 2>&1 &
done
wait
for ((f=A;f<Z;f++)); do [ -s "$o/f$f.png" ] || { echo "Missing f$f"; exit 1; }; done
echo "done $A-$Z $(date +%T)"
