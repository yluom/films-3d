# off.py in.c t0 KH out.c base.c : puts a solved window back into the whole
import sys
from mk import *
a=rd(sys.argv[1]);t0=float(sys.argv[2]);KH=float(sys.argv[3]);b=rd(sys.argv[5]);k=int(round(t0/KH))
for i,r in enumerate(a):
    if k+i<len(b):b[k+i]=r
for i in range(1,len(b)):b[i]=near(b[i-1],b[i])
m=max((max(abs(x-y) for x,y in zip(b[i],b[i-1])),i) for i in range(1,len(b)));print('largest knot step %.2f at %d'%m)
save(sys.argv[4],b)
