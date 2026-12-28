# image place (540x960) of a point in the two forehand shots
import math
from sem import *
def ease(u):u=min(max(u,0),1);return u*u*u*(u*(6*u-15)+10)
lp=lambda a,b,u:[p+(q-p)*u for p,q in zip(a,b)]
def cam(t):
    hand=mul([math.sin(2.1*t),math.sin(2.7*t+1),math.sin(1.6*t+2)],.004)
    if t<5.62:
        u=min(max((t-4)/1.05,0),1);k=u*u*(3-2*u);k2=k*k*(3-2*k);c=ease((t-4.7)/1.1)
        low=lp([-1.58,.15,.84],[-1.70,.13,.73],c);to=lp([-2,.25,-.6],[-1.98,.27,-.6],c);b=[1.2,1.5,3.3]
        eye=lp(lp([4.4,3.3,3.6],b,k),lp(b,low,k),k);aim=lp([-1.2,.9,-1.4],to,ease(u*1.35));mm=17+(24+c-17)*k2;roll=-13*math.sin(math.pi*u);W,dx,dy=1.86,-.11*ease(u),-.06
    else:
        u=(t-7.5)/.45;eye=lp([-1.93,.12,.92],[-2.03,.11,.80],u);aim=lp([-2.42,.34,-.5],[-2.36,.38,-.5],ease((u-.35)/.65));mm=25;roll=5-5*u;W,dx,dy=1.95,-.16,-.12
    return add(eye,hand),aim,mm,roll,W,dx,dy
def px(t,p):
    e,a,mm,roll,W,dx,dy=cam(t);d=sub(a,e);r=un(cr(d,[0,1,0]));up=cr(r,un(d));half=12/mm
    a=add(a,mul(add(mul(r,dx),mul(up,dy)),2*half*ln(d)));d=un(sub(a,e));r=un(cr(d,[0,1,0]));up=cr(r,d);v=sub(p,e);z=dot(v,d);x,y=dot(v,r)/z,dot(v,up)/z
    q=R(roll);x,y=x*math.cos(q)+y*math.sin(q),-x*math.sin(q)+y*math.cos(q);h=half*W
    return round(270+480*x/h),round(480-480*y/h)
if __name__=='__main__':
    from pace import *
    import sys
    k=paces(open(B+'rally.blood').read());c=rd(sys.argv[1])
    for a,b in((585,617),(672,687)):
        print(' '.join('%d%s'%(f,px(f/30-14.9,racket(sem(at(c,world(k,f/30-14.9))))[0])) for f in range(a,b)))
