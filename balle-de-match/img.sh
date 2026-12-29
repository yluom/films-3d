#!/bin/bash
# img.sh <binary> <out folder> <f12,f30,...> [processes=1] : quick pictures of the film, in the tree where this script is.
# Waits for a free slot: 3 renders at once for all cartoon helpers while the Full HD film (bin_final5) is being rendered, 8 after.
cd "$(dirname "$0")"; L=/chemin/vers/stj-3d/atelier/.places-cartoon; mkdir -p "$L" "$2"
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB=$PWD/.toolchain/oidn/lib/libOpenImageDenoise.dylib BLOODSHOT_SPP=${SPP:-6} BLOODSHOT_BOUNCES=${BOUNCES:-2}
one(){ # list, number
  while :; do
    n=6; pgrep -f bin_final5 >/dev/null && n=3
    for ((i=1;i<=n;i++)); do
      if mkdir "$L/$i" 2>/dev/null; then
        echo $(sh -c 'echo $PPID') > "$L/$i/pid"
        nice -n 15 "$BIN" --stills "$OUT" --at "$1" --size ${SIZE:-540x960} --scale ${SCALE:-1} --shutter-deg ${SHUTTER:-0} ${EXTRA:-} </dev/null >"$OUT/log$2" 2>&1 || tail -5 "$OUT/log$2"
        rm -r "$L/$i"; return
      fi
      p=$(cat "$L/$i/pid" 2>/dev/null); [ -n "$p" ] && ! kill -0 $p 2>/dev/null && rm -r "$L/$i"
    done; sleep 1
  done; }
BIN=$1; OUT=$2; P=${4:-1}
for ((p=0;p<P;p++)); do at=$(echo "$3" | tr , '\n' | awk -v p=$p -v P=$P 'NR%P==p' | paste -sd, -); [ -n "$at" ] && one "$at" $p & done; wait
