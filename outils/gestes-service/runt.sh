cd "$(dirname "$0")"; unset SNAP; export COE=${COE:-.05}; python3 top.py || exit 1; ./solve5 top1.prob shape.dat 1 $PWD/top1 60 top1.s top1.s > top1.log 2>&1
./solve5 top1.prob shape.dat 1 $PWD/top1 80 top1.c top1.s > top1.log 2>&1
grep "^co" top1.log | tail -1; egrep "bone|crossings|arm joints|ball body|accel" top1.log | cut -c1-120
python3 off.py top1.c 3 .0166666666667 top_one.c new/one.c; python3 proj.py top_one.c
