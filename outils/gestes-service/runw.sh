cd "$(dirname "$0")"; python3 wait.py; SOFT=1 ./solve w1n.prob shape.dat 1 $PWD/w1n 60 w1n.s w1n.s > w1n.log 2>&1; grep "^co" w1n.log|tail -1; egrep "bone|leg reach|crossings|palm |accel" w1n.log | cut -c1-120
mkdir -p new; cp v0/two.c v0/w2.c new/; python3 off.py w1n.c 8.6 .0333333333333 new/w1.c v0/w1.c; python3 off.py one1.c 0 .0166666666667 new/one.c v0/one.c; D=new ./dump.sh
python3 - <<'P'
from mk import *
for f,g in(('one',1/60),('w1',1/30)):
    a=rd('new/%s.c'%f);b=rd('v0/%s.c'%f);print(f,len(a),'jerk',max((max(abs(p-3*q+3*r-s) for p,q,r,s in zip(a[i-3],a[i-2],a[i-1],a[i])),i) for i in range(3,len(a))),'before',max((max(abs(p-3*q+3*r-s) for p,q,r,s in zip(b[i-3],b[i-2],b[i-1],b[i])),i) for i in range(3,len(b))))
    print('changed knots',[k for k in range(len(a)) if max(abs(x-y) for x,y in zip(a[k],near(a[k],b[k])))>1e-6][::400], 'last',[k for k in range(len(a)) if max(abs(x-y) for x,y in zip(a[k],near(a[k],b[k])))>1e-6][-1])
P
