import sys
from mk import *
for fn in sys.argv[1:]:
    c=rd(fn);print(fn)
    for t in(3.36,3.42,3.46,3.5,3.53,3.56,3.6,3.66,4.31,4.39,4.45,4.51,4.54,4.6):
        o=sem(at(c,t));R_,L_=o['fR'],o['fL'];h=o['hip'];d=[L_[0]-R_[0],L_[2]-R_[2]];u=((h[0]-R_[0])*d[0]+(h[2]-R_[2])*d[1])/(d[0]**2+d[1]**2)
        print(t,'weight to left %d%%'%(100*u),'pelvis %d chest %d'%(o['pel'][0],o['chest'][0]),'hip height %.2f'%(h[1]),'knees R heel %.0f'%R_[4])
