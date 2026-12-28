#!/usr/bin/env bash
# Neutral pictures of film instants from the side, the front and the top, 640x360 each, one strip per instant.
#   outils/images.sh 21.254,16.005 [subject] [folder]
# Subjects: home (default), visitor, table, home-free, home-racket, visitor-free, visitor-racket (the last four are hands).
# Times are film seconds; f637 also works. The players stand on the floor from 4.1 s on.
set -euo pipefail
source "$(dirname "$0")/commun.sh"
[[ $# -ge 1 ]] || { sed -n '2,6p' "$0"; exit 2; }
case "${2:-home}" in
  home) s=0 ;; visitor) s=1 ;; table) s=2 ;; home-free) s=3 ;; home-racket) s=4 ;; visitor-free) s=5 ;; visitor-racket) s=6 ;;
  *) echo "unknown subject ${2}" >&2; exit 2 ;;
esac
out="${3:-$ROOT/target/images}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
build_tool_film essai_images
cd "$ROOT"
frames=(); at=""
for t in ${1//,/ }; do
  if [[ $t == f* ]]; then f=${t#f}; else f=$(awk -v t="$t" 'BEGIN { printf "%d", t * 30 + 0.5 }'); fi
  if (( f < 123 || f > 707 )); then echo "no players at frame $f" >&2; exit 2; fi
  frames+=("$f")
  for v in 0 1 2; do at+="${at:+,}f$(( (3 * s + v) * 708 + f ))"; done
done
export BLOODSHOT_DENOISE=oidn BLOODSHOT_DENOISE_AUX=prefilter BLOODSHOT_OIDN_LIB="$ROOT/.toolchain/oidn/lib/libOpenImageDenoise.dylib" BLOODSHOT_SPP="${SPP:-16}" BLOODSHOT_BOUNCES=3
raw="$out/raw"; mkdir -p "$raw"
./target/essai_images --stills "$raw" --at "$at" --size 640x360 --scale 1 </dev/null > "$out/images.log" 2>&1 || { tail -5 "$out/images.log" >&2; exit 2; }
for f in "${frames[@]}"; do
  a=(); for v in 0 1 2; do a+=(-i "$raw/f$(( (3 * s + v) * 708 + f )).png"); done
  ffmpeg -v error -y "${a[@]}" -filter_complex hstack=inputs=3 -frames:v 1 -update 1 "$out/${2:-home}_f$f.png" </dev/null
  echo "$out/${2:-home}_f$f.png"
done
