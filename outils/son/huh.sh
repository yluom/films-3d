#!/bin/bash
cd /chemin/vers/stj-3d/atelier/son; X="-ar 48000 -ac 2 -c:a pcm_s16le -map_metadata -1 -bitexact"
v(){ ffmpeg -v error -y -ss $3 -t $4 -i voix/$2.wav -af "$5,alimiter=limit=0.9:level=0,afade=in:d=0.008,afade=out:st=$(echo "$4-0.09"|bc -l | sed 's/^\./0./'):d=0.09" $X huh-$1.wav; }
v 1 899e51c8 0.05 0.42 "highpass=90,volume=-1dB"
v 2 219b0106 0.30 0.48 "highpass=100,afftdn=nf=-45,volume=19dB,equalizer=f=2800:t=q:w=1:g=3"
v 3 0531e523 0.00 0.50 "highpass=90,volume=3dB"
