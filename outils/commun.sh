# Shared by controle.sh and images.sh: writes the adapter to the players and builds a tool against the film as it is now.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/src/examples/flagship"

# `waiting` takes the first pose of the match in newer versions of attente.blood.
write_cast() {
  local out="$SRC/essai_controle/acteurs.blood" one='waiting(1u8, b)' two='waiting(2u8, b)' text
  if grep -q '^priv fn waiting(who: u8, b: Build, first' "$SRC/balle_de_match/attente.blood"; then
    one='waiting(1u8, b, bones_at(left, 0.0).view_of())'
    two='waiting(2u8, b, bones_at(right, 0.0).view_of())'
  fi
  text="/// The one place that knows how the film builds its players. Written by outils/commun.sh from the signature of \`waiting\`.
namespace bloodshot.balle_de_match

priv struct Cast { rally: Rally, left: Player, right: Player, wait1: Player, wait2: Player }
priv fn cast() -> Cast needs { std.sys.Stdio } {
    let rally = play()
    let b = Build {}
    let left = act(rally.events.view_of(), rally, 1u8, b)
    let right = act(rally.events.view_of(), rally, 2u8, b)
    let wait1 = $one
    let wait2 = $two
    Cast { rally: move rally, left: move left, right: move right, wait1: move wait1, wait2: move wait2 }
}"
  [[ -f "$out" && "$(cat "$out")" == "$text" ]] || printf '%s\n' "$text" > "$out"
}
# The build script only watches the folder of the tool; the film is in another one.
build_tool_film() {
  local bin="$ROOT/target/$1"
  write_cast
  if [[ -x "$bin" && -n "$(find "$SRC/balle_de_match" "$SRC/salle_stj" "$SRC/essai_controle" "$SRC/$1" -name '*.blood' -newer "$bin" -print -quit)" ]]; then rm -f "$bin"; fi
  [[ -x "$bin" ]] && return 0
  (cd "$ROOT" && ./scripts/bloodshot build "$1" </dev/null 2>&1 | grep -v '^warning' >&2) || true
  [[ -x "$bin" ]] || { echo "build of $1 failed" >&2; exit 2; }
}
