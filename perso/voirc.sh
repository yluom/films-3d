#!/bin/bash
S=/private/tmp/claude-504/s/343869578995/scratchpad; cd "$(dirname "$0")/.."; blender -b -P perso/corps_vue.py -- $S 2>&1 | grep -E "Error|error|line |^total" ; ffmpeg -v error -y -i $S/c%d.png -vf tile=4x1 -frames:v 1 $S/corps.png
