# « Balle de match », cartoon copy: shared brief (28 Dec 2026)

Wish: realism of humans and of their movement is hard to reach, so make a CARTOON copy. Keep the storyboard, the
cuts, the spirit, the sound timing, and a recognisable club player. Free hand on everything else. Iterate until it is really good.

## Trees
- `atelier/film-cartoon`: merge place, main thread only. Made from `film-v5-vertical` (draft 5). Each helper owns one full copy:
  `film-cartoon-gestes` (motion), `film-cartoon-decor` (hall, crowd, lights, final logo), `film-cartoon-effets` (ball effects, titles).
- NEVER write in `film-v5-vertical`, `films/`, `gestes-service`, or any other older tree. Read only. A Full HD render runs there: do not stop it,
  never kill a process you did not start. No sudo. Do not send anything to outside services.
- Vertical film: 540x960 drafts, 30 fps, 850 pictures, match starts at film 14.90 s (f447). Old pictures to compare: `film-v5-vertical/brouillon/f0..f849.png`.

## Tools
- Build in your tree: `nice -n 15 ./scripts/bloodshot build balle_de_match` (about 50 s), then copy `target/balle_de_match` to a named binary.
- Pictures: `./img.sh <binary> <out folder> f12,f30 [processes]` (540x960, 6 samples). ALWAYS through img.sh, it shares the Mac's places.
  Starting a process costs about 40 s, each picture a few seconds more. Look at your pictures with the Read tool: contact sheets of consecutive
  frames (ffmpeg tile/hstack) for motion. Commands should return within about a minute: split pictures over processes, run long ones in background.
- Language: Blood (`docs/`, `AGENTS.md`, `skills/bloodshot`). Copy the style of nearby code. Comments in English, short.

## Style: a modern 3D animated feature
Big simple shapes, clean surfaces, saturated colour, rounded edges, no pores, no photographic grime, strong silhouettes, generous coloured light.
Club colours: magenta #E6007E-ish and black, plus ice blue for the visitors. The players are remodelled by the main thread: same skeleton and bone
lengths (`Build {}` in motion.blood), head about 1.55 times bigger, bigger hands and shoes, big eyes, thick brows, simple mouth.
The head centre rises by about 6 cm and its top by about 13 cm: leave room for it in the framing.
Later, an ink outline may be drawn over the picture: clean silhouettes help.

## What the owner has asked on the realistic film and still holds
- the arrival of the lights is THE wow moment: epic, scenic, dynamic. Never "lumière tamisée".
- no blink of the eyes, pupils always visible, no flicker on faces.
- serve: starts standing, ball on the open flat palm; elbow folds with the racket up to the right ear during the toss; then the elbow unfolds and
  the wrist snaps down just before contact.
- forehands: power from the legs, weight from right leg to left leg, trunk turns from right to left, then the arm. Loose, one follow-through.
- known faults to avoid: black mouth and hesitant fist at the victory; final title glued on the table's lettering with an opponent whose head is in
  the dark; a crowd of dummies; topspins that freeze then strike in 1 or 2 pictures; a ribbon trail behind the winning ball that looks like a bug.

## Delivery
Touch as few files as possible, list every file and every line changed in `main.blood`, `led.blood` or `plans.blood` (others edit them too).
Work in your tree only, no git. Reports: short, honest, with the paths of a contact sheet or two. Say what still looks wrong.
