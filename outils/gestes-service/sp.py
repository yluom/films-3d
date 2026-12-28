import sys
from mk import *
from arm import racket
for f in sys.argv[1:]:
    c=rd(f);P=lambda w:racket(sem(at(c,w)))[0]
    print(f,' '.join('%.2f:%.1f'%(w,ln(sub(P(w+.004),P(w-.004)))/.008) for w in [1.9+i*.02 for i in range(22)]))
    for w in(1.90,1.96,2.02):
        o=sem(at(c,w));p=P(w);C,sh=__import__('arm').shoulder(o);print(w,'raquette-epaule',[round(x,2) for x in sub(p,sh)],'coude plié %d'%D(math.acos(dot(un(o['R']['u']),un(o['R']['f'])))))
