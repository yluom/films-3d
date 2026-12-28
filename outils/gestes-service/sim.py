import math
R=.02;DRAWN=.02;FLOOR=-.76;FX=None
import re,os
s=open('/chemin/vers/stj-3d/atelier/arbre_gestes/src/examples/flagship/balle_de_match/rally.blood').read()
import glob
A=''.join(open(f).read() for f in glob.glob('/chemin/vers/stj-3d/atelier/arbre_gestes/src/examples/flagship/balle_de_match/*.blood'))
def const(n,d):
    m=re.search(r'const '+n+r': f32 = ([-\d.]+)',A);return float(m.group(1)) if m else d
R=const('R',.02);DRAWN=const('DRAWN',.02);FLOOR=const('FLOOR',-.76);FX=const('FENCE_X',6.)
DT=.001
def cr(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def fly(b):
    p,u,s=b;q=math.sqrt(u[0]**2+u[1]**2+u[2]**2);m=cr(s,u);a=[-.126*q*u[i]+.0022*m[i]-(9.81 if i==1 else 0) for i in range(3)]
    n=[u[i]+a[i]*DT for i in range(3)];return [p[i]+(u[i]+n[i])*.5*DT for i in range(3)],n,s
def bounce(b,f):
    p,u,s=b;d=-u[1];c=cr(s,(0,-R,0));j=[-.4*(u[0]+c[0]),0,-.4*(u[2]+c[2])];m=.25*1.88*d;l=math.hypot(j[0],j[2])
    if l>m:j=[x*m/l for x in j]
    k=cr((0,-1,0),j);return [p[0],f+DRAWN,p[2]],[u[0]+j[0],.88*d,u[2]+j[2]],[s[i]+k[i]*1.5/R for i in range(3)]
def aim(p,s,x,z,T):
    g=(x,DRAWN,z);n=int(T/DT+.5);u=[(g[i]-p[i])/T for i in range(3)]
    for _ in range(24):
        b=(list(p),u,s)
        for _ in range(n):b=fly(b)
        u=[u[i]+(g[i]-b[0][i])*.8/T for i in range(3)]
    return u
LEGS=[(-.95,-.30,.14,(4,14,46),.74),(-1.15,-.26,.42,(0,0,-42),.62),(1.08,.12,.33,(0,8,-100),.47),(-1.02,-.26,.31,(0,32,88),.48),(1.12,-.62,.26,(0,-10,-95),4.4)]
def play(legs=LEGS,p=(-1.87,.27,-.50)):
    path=[];ev=[];w=2.2;p=list(p)
    for x,z,T,sp,nx in legs:
        s=tuple(2*math.pi*c for c in sp);u=aim(p,s,x,z,T);b=(p,u,s);ev.append((w,'hit',p,math.sqrt(sum(c*c for c in u))))
        for i in range(int(nx/DT+.5)):
            path.append(b[0]);o=b[0];b=fly(b)
            if (o[0]<0)!=(b[0][0]<0):ev.append((w+DT*i,'net',b[0],b[0][1]-.1525))
            P=b[0];over=abs(P[0])<1.39 and abs(P[2])<.785
            if b[1][1]<0 and ((over and -.05<P[1]<DRAWN) or P[1]<FLOOR+DRAWN):
                ev.append((w+DT*(i+1),'table' if over else 'floor',P,0));b=bounce(b,0 if over else FLOOR)
            if b[0][0]>FX-DRAWN and b[1][0]>0 and b[0][1]<FLOOR+.7:b=([FX-DRAWN]+list(b[0][1:]),[-.22*b[1][0],.5*b[1][1],.5*b[1][2]],tuple(.2*c for c in b[2]))
        w+=nx;p=b[0]
    return path,ev
def at(path,w):
    q=(w-2.2)/DT;i=min(int(q+1e-6),len(path)-2);f=q-i;return [a+(b-a)*f for a,b in zip(path[i],path[i+1])]
