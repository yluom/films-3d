#!/bin/bash
A=/chemin/vers/stj-3d/atelier; W=$A/son; cp $W/neuf/*.wav $A/arbre_son/assets/club/son/; mkdir -p $W/save; cp $W/clips/*.wav $W/save/; rm -f $W/clips/tchole.wav; bash $W/outils/go.sh $1 | grep -v '^\[0\]'; cd $W; node outils/craq.js avant/tout.wav:2.6:4.2 $1.wav:2.6:4.2 avant/tout.wav:8.1:9.4 $1.wav:8.1:9.4 avant/tout.wav:22.4:23.7 $1.wav:22.4:23.7 avant/tout.wav:24.0:25.4 $1.wav:24.0:25.4
for f in avant/tout.wav $1.wav; do node outils/fin.js $f 2.7 4.3 0.05 | sed -n 2p; node outils/fin.js $f 22.2 23.8 0.05| sed -n 2p; node outils/fin.js $f 23.9 25.3 0.05| sed -n 2p; done
