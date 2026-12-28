#!/bin/bash
# three "tcholé": shaped voice, hall tail, and for 1 and 3 a grain of the real CC0 shout
cd /chemin/vers/stj-3d/atelier/son; X="-ar 48000 -ac 2 -c:a pcm_s16le -map_metadata -1 -bitexact"
[ -f tts/cri.wav ] || cp ../arbre/assets/club/son/cri.wav tts/cri.wav
ffmpeg -v error -y -f lavfi -i "anoisesrc=d=1.6:c=white:seed=11:r=48000" -f lavfi -i "anoisesrc=d=1.6:c=white:seed=12:r=48000" -filter_complex "[0][1]join=inputs=2:channel_layout=stereo,volume='exp(-t/0.24)':eval=frame,adelay=28:all=1,lowpass=5200,highpass=250,volume=0.5[o]" -map "[o]" -ar 48000 tts/salle.wav
v(){ ffmpeg -v error -y -i tts/cris/$2.wav -i tts/cri.wav -i tts/salle.wav -filter_complex "[1]atrim=0.05:0.36,asetpts=PTS-STARTPTS,asetrate=$4,aresample=48000,highpass=700,afade=in:d=0.05,afade=out:st=0.2:d=0.2,adelay=270:all=1,volume=$3[g];[0]apad=pad_dur=1.0[d];[d][g]amix=2:normalize=0:duration=first,highpass=130,equalizer=f=2600:t=q:w=0.9:g=2,alimiter=limit=0.9:level=0,asplit[a][b];[b][2]afir=dry=1:wet=1[r];[r]volume=${5}[r2];[a][r2]amix=2:normalize=0:duration=first,alimiter=limit=0.94:level=0,afade=out:st=1.0:d=0.4[o]" -map "[o]" -t 1.4 $X tchole-$1.wav; }
v 1 c-210-1.3 0.20 24500 $1
v 2 a-240-1.3 0.0 27000 $1
v 3 c-270-1.4 0.20 29000 $1
