# film5.sh <binary name> : the tapes of v5t into the film v5, build
cd /chemin/vers/stj-3d/atelier/gestes-service; D=v5t bash dump.sh
F=../film-v5-vertical; B=$F/src/examples/flagship/balle_de_match; python3 bake.py $B v5t && python3 palm.py $B | tail -1
cd $F; ./scripts/bloodshot build balle_de_match 2>&1 | tail -1; cp target/balle_de_match target/$1
