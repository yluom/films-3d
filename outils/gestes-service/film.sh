# film.sh <binary name> : splice, bake, build
cd /chemin/vers/stj-3d/atelier/gestes-service
python3 off.py one1.c 0 .0166666666667 new/one.c v0/one.c; D=new bash dump.sh
F=../film-v4-service; B=$F/src/examples/flagship/balle_de_match; python3 bake.py $B new && python3 palm.py $B | tail -1
cd $F; ./scripts/bloodshot build balle_de_match 2>&1 | tail -1; cp target/balle_de_match target/$1
