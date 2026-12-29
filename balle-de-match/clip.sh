#!/bin/bash
# clip.sh <binary> <out> <from> <to> <processes> [step] : pictures from..to-1 through img.sh
at=$(seq $3 ${6:-1} $(($4-1)) | sed 's/^/f/' | paste -sd, -); ./img.sh $1 $2 "$at" $5
