import sys
from mk import *
from arm import racket
c=rd(sys.argv[1])
f=lambda v:[round(x,2) for x in v]
for i in range(15):
    w=2.0+i*.025;o=sem(at(c,w));p,k,h,wr=racket(o)
    p2,_,_,w2=racket(sem(at(c,w+.004)));p1,_,_,w1=racket(sem(at(c,w-.004)))
    print('%.3f'%w,'coude %d'%D(math.acos(dot(un(o['R']['u']),un(o['R']['f'])))),'poignet',[round(a) for a in o['R']['w']],'pointe',f(k[1]),'face',f(k[2]),'v raq %.1f poignet %.1f'%(ln(sub(p2,p1))/.008,ln(sub(w2,w1))/.008))
o=sem(at(c,2.2))
for j,n in enumerate(('flex','dev','tw')):
    for d in(-15,15):
        q=copy.deepcopy(o);q['R']['w']=list(q['R']['w']);q['R']['w'][j]+=d;p,k,_,_=racket(q);p0=racket(o);print(n,d,'pointe',f(k[1]),'face',f(k[2]),'centre',f(sub(p,p0[0])))
