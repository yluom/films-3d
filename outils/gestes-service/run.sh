cd "$(dirname "$0")"; python3 serve.py | grep contact; SOFT=1 FREE0=1 ./solve one1.prob shape.dat 1 $PWD/one1 60 one1.s one1.s > one1.log 2>&1
FREE0=1 ./solve one1.prob shape.dat 1 $PWD/one1 80 one1.c one1.s > one1.log 2>&1
grep "^co" one1.log | tail -1; grep -v "^co\|^NS" one1.log | awk '$2>30||/bone/' | cut -c1-120
Z=2.3 ./V $PWD/a.png 230 9 side,front,top one1.dat one1 1.72,1.84,1.96,2.04,2.10,2.15,2.20,2.25,2.32
