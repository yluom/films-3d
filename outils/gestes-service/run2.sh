cd "$(dirname "$0")"; export SNAP=$PWD/snap.txt; python3 serve.py | grep contact; SOFT=1 FREE0=1 ./solve2 one1.prob shape.dat 1 $PWD/one1 60 one1.s one1.s > one1.log 2>&1
FREE0=1 ./solve2 one1.prob shape.dat 1 $PWD/one1 80 one1.c one1.s > one1.log 2>&1
grep "^co" one1.log | tail -1; egrep "bone|crossings|arm joints|snap|ball body|accel" one1.log | cut -c1-110
python3 wr.py one1.c | head -15
Z=2.3 ./V $PWD/a.png 230 9 side,front,top one1.dat one1 2.04,2.10,2.14,2.17,2.2,2.23,2.26,2.32,2.42
