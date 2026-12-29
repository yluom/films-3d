#!/usr/bin/env bash
# Checks the whole film: ball, contacts, joints, collisions, feet, smoothness, cuts.
#   outils/controle.sh            full report in target/controle.txt, the FAIL lines and the totals on screen
#   outils/controle.sh --all      everything on screen, with the share of the weight on each leg
# Exit code: 0 all PASS, 1 at least one FAIL, 2 build error.
set -euo pipefail
source "$(dirname "$0")/commun.sh"
rm -f "$ROOT/target/controle.txt"
build_tool_film essai_controle
cd "$ROOT"
code=0
./target/essai_controle > target/controle.txt 2>&1 || code=$?
if [[ "${1:-}" == --all ]]; then cat target/controle.txt; else
  grep -E '^(ball crosses|bounce at|contact of|cut at)' target/controle.txt | cut -c1-200 || true
  echo
  sed -n '/^state/,$p' target/controle.txt | grep -v '^PASS'
fi
exit "$code"
