#!/bin/bash
# voir.sh : three views of the head, 6 s
S=/private/tmp/claude-504/s/343869578995/scratchpad; cd "$(dirname "$0")/.."; blender -b -P perso/tete.py -- $S ${1:-.004} 2>&1 | grep -E "Error|error|line|total" ; ffmpeg -v error -y -i $S/t%d.png -vf tile=3x1 -frames:v 1 $S/tete.png
