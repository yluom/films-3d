#!/bin/bash
# clips.sh: cuts the score and the recorded hits into son/clips
cd /chemin/vers/stj-3d/atelier/son; X="-ar 48000 -ac 2 -c:a pcm_s16le -map_metadata -1 -bitexact"
m(){ ffmpeg -v error -y -ss $3 -t $4 -i musiques/$2.mp3 -af "${5:-anull},afade=in:d=0.004,alimiter=limit=0.96:level=0" $X clips/$1.wav; }
m m-sombre uprising 10.98 7.0
m m-rayon uprising 24.95 5.0
m m-coup uprising 132.90 2.4
m m-table hyperion 92.9 3.6 "volume=11dB"
m m-montee uprising 105.90 2.8
m m-service uprising 120.99 4.6 "volume=3dB"
m m-echange uprising 116.90 6.6
m m-retour uprising 126.16 3.6
m m-fin uprising 194.90 6.0
h(){ ffmpeg -v error -y -i sfx/$2.wav -af "atrim=start=$3:end=$4,asetpts=PTS-STARTPTS,$5,alimiter=limit=0.95:level=0" $X clips/$1.wav; }
h boum c385b9ac 0 6 "afade=out:st=4:d=2"
h boum-long 34e6ac98 0 5 "afade=out:st=3:d=2"
h coeur 3d1be8fd 0 2.2 "volume=4dB,lowpass=900"
h montee f9b90f54 4 10.1 "highpass=90,volume=7dB"
h cymbale 8ea16107 0 3.1 "volume=6dB"
h passe 3752e098 0.4 2.0 "volume=10dB"
