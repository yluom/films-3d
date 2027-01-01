#!/bin/bash
# final.sh : the 258 pictures in Full HD, six Blenders at once, each taking its own list so that the slow pictures are shared out; pictures already there are kept
cd "$(dirname "$0")"; mkdir -p hd; export MOMENTS=24; for k in 0 1 2 3 4 5; do l=""; for ((i=k;i<258;i+=6)); do [ -f hd/f$(printf %04d $i).png ] || l="$l,$i"; done; [ -n "$l" ] && blender -b --factory-startup -P film.py -- $PWD/hd 1080 144 ${l#,} > log-hd$k 2>&1 & done; wait
grep -hE "Error|Traceback" log-hd*; ls hd/f*.png | wc -l
ffmpeg -v error -y -framerate 30 -i hd/f%04d.png -i son.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -profile:v high -level 4.1 -preset slow -crf 17 -c:a aac -b:a 192k -shortest -movflags +faststart ../bonne-annee-2027-v5.mp4
