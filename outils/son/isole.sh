#!/bin/bash
A=/chemin/vers/stj-3d/atelier; W=$A/son; T=$A/arbre_son; F=$T/src/examples/flagship/balle_de_match/sound.blood; O=$W/avant/sound.recu.blood; cd $T
b(){ ./scripts/bloodshot build balle_de_match </dev/null 2>&1 | grep -E -A5 'reject|error'; ./target/balle_de_match --audio-out $W/avant/$1.wav >/dev/null 2>$W/avant/$1.err; }
sed 's|^\(    let hard = std.f32.clamp(e.speed / 16.0.*\)$|\1|; s|^\(        let slow = std.f32.clamp((0.45 - pace(m)).*\)$|\1\
        std.sys.Stdio.eprintln("C $t ${e.by.to_u64()} $slow $pan ${e.w}")|' $O > $F; b tout; grep '^C ' $W/avant/tout.err
sed '/crackle(mut d.works, t, 0.22/d' $O > $F; b sans-crackle
sed '/k.breaker, t, Reel { skip: 0.5 \* (lamp/d' $O > $F; b sans-breaker
sed '/lamp_hum(mut d.works, t/d' $O > $F; b sans-hum
cp $O $F
cd $W/avant; node $W/outils/craq.js tout.wav:2.6:4.2 sans-crackle.wav:2.6:4.2 sans-breaker.wav:2.6:4.2 sans-hum.wav:2.6:4.2
