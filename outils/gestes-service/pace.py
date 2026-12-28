import re,sys
from mk import *
from arm import racket
B='/chemin/vers/stj-3d/atelier/film-v5-vertical/src/examples/flagship/balle_de_match/'
def paces(s):return [(float(a),float(b)) for a,b in re.findall(r'Pace \{ t: ([\d.]+), speed: ([\d.]+)',s)]
def world(k,t):
    r=0
    for (a,p),(b,q) in zip(k,k[1:]):
        h=b-a;x=min(max(t-a,0),h);r+=p*x+(q-p)*x*x/(2*h)
    return r+max(0,t-k[-1][0])*k[-1][1]
def when(k,w):
    a,b=0,12
    for _ in range(60):
        m=(a+b)/2
        if world(k,m)<w:a=m
        else:b=m
    return a
if __name__=='__main__':
    k=paces(open(B+'rally.blood').read());c=rd('new/one.c')
    for W,f0,f1 in((3.56,560,618),(4.51,650,700)):
        print('contact',W,'film t',round(when(k,W),4),'image',round((when(k,W)+14.9)*30,2))
        P=None
        for f in range(f0,f1):
            w=world(k,f/30-14.9);p=racket(sem(at(c,w)))[0]
            print(f,'%.4f'%w,[round(x,2) for x in p],'' if P is None else '%.0f cm'%(100*ln(sub(p,P))),end=' | ' if f%2 else '\n');P=p
        print()
