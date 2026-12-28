# Arm that brings the blade to a point with a wanted face and tip direction, within the wrist's limits.
from sem import *
SX,SY,SZ,SO=[0.58710,-0.68287,-0.43474],[0.76408,0.64484,0.01897],[0.26739,-0.34331,0.90036],[0.08901,0.16036,0.03609]
ARM,FORE=.295,.262
def chestf(o):
    P=tf(*o['pel']);C=tf(*o['chest']);r=lg(rel(P,C));Sp=com(P,rv(mul(r,.5)));p=add(o['hip'],mul(P[1],.12));p=add(p,mul(Sp[1],.17));return C,p
def shoulder(o,n='R'):
    C,p=chestf(o);e=1 if n=='R' else -1;nk=add(p,mul(C[1],.225));st=sub(nk,mul(C[1],.045));ac=mul(C[0],-e);a,b=R(o[n]['cl'][0]),R(o[n]['cl'][1])
    d=add(add(mul(ac,math.cos(a)*math.cos(b)),mul(C[1],math.sin(a))),mul(C[2],math.cos(a)*math.sin(b)));return C,add(st,mul(d,.178))
def wput(f,fx,dv,tw,e):
    t=e*(tw-math.pi/2);z=add(mul(f[2],math.cos(t)),mul(f[0],math.sin(t)));x=mul(cr(f[1],z),e);l=max(math.hypot(fx,dv),1e-7)
    y=add(mul(f[1],math.cos(l)),mul(add(mul(z,fx),mul(x,dv)),math.sin(l)/l));z1=turned(f[1],y,z);return [cr(y,z1),y,z1]
def wsee(f,h,e):
    z=turned(h[1],f[1],h[2]);tw=e*math.atan2(dot(z,f[0]),dot(z,f[2]))+math.pi/2
    if tw>math.pi:tw-=2*math.pi
    o=sub(h[1],mul(f[1],dot(h[1],f[1])));l=max(ln(o),1e-7);a=math.atan2(l,dot(h[1],f[1]))/l;return a*dot(o,z),e*a*dot(o,cr(f[1],z)),tw
def world(C,d):return ap(C,[-d[0],d[1],d[2]])
def foref(C,u,f):
    U,F=world(C,un(u)),world(C,un(f));z=un(sub(F,mul(U,dot(F,U))));x=cr(U,z);e=math.acos(max(-1,min(1,dot(U,F))));return U,[x,F,cr(x,F)],e
def blade(n,tip):# racket axes: z out of the red face, y to the tip
    z=un(n);y=un(sub(tip,mul(z,dot(tip,z))));return [cr(y,z),y,z]
def hand_of(rk):return [[rk[0][i]*SX[k]+rk[1][i]*SY[k]+rk[2][i]*SZ[k] for i in range(3)] for k in range(3)]
def racket(o,n='R'):# centre, axes
    C,sh=shoulder(o,n);U,F,e=foref(C,o[n]['u'],o[n]['f']);w=add(add(sh,mul(U,ARM)),mul(F[1],FORE));h=wput(F,*[R(a) for a in o[n]['w']],1 if n=='R' else -1)
    rk=[ap(h,SX),ap(h,SY),ap(h,SZ)];return add(w,ap(h,SO)),rk,h,w
def nm(f,x,s,it=500):
    n=len(x);X=[list(x)]+[[a+(s if i==j else 0) for i,a in enumerate(x)] for j in range(n)];Y=[f(a) for a in X]
    for _ in range(it):
        o=sorted(range(n+1),key=lambda i:Y[i]);X=[X[i] for i in o];Y=[Y[i] for i in o]
        c=[sum(a[i] for a in X[:-1])/n for i in range(n)];g=lambda k:[c[i]+k*(X[-1][i]-c[i]) for i in range(n)]
        r=g(-1);y=f(r)
        if y<Y[0]:
            e=g(-2);z=f(e);X[-1],Y[-1]=(e,z) if z<y else (r,y)
        elif y<Y[-2]:X[-1],Y[-1]=r,y
        else:
            k=g(.5);z=f(k)
            if z<Y[-1]:X[-1],Y[-1]=k,z
            else:
                for i in range(1,n+1):X[i]=[(a+b)/2 for a,b in zip(X[0],X[i])];Y[i]=f(X[i])
    return X[0],Y[0]
LIM=[(-20,-6),(-8,5),(-68,68)]
def reach(o,p,n,tip,u0,f0,kt=1.,n_w=6.):
    """Changes o['R'] so that the blade's middle is on p; returns what is left."""
    C,sh=shoulder(o)
    def make(x):
        u=un(x[:3]);f=un(x[3:6]);U,F,e=foref(C,u,f);h=hand_of(blade(n,tip));a=[D(c) for c in wsee(F,h,1)]
        a=[max(l,min(m,c)) for c,(l,m) in zip(a,LIM)];h=wput(F,*[R(c) for c in a],1)
        w=add(add(sh,mul(U,ARM)),mul(F[1],FORE));return u,f,a,add(w,ap(h,SO)),ap(h,SZ),ap(h,SY),D(e)
    def cost(x):
        u,f,a,c,z,y,e=make(x);d=sub(c,p);c_=dot(d,d)*4000+n_w*ln(sub(z,un(n)))**2*4+kt*ln(sub(y,un(tip)))**2+ln(sub(u,un(u0)))**2*5+ln(sub(f,un(f0)))**2+(ln(x[:3])-1)**2+(ln(x[3:6])-1)**2
        return c_+max(0,30-e)**2*.01+max(0,e-92)**2*.004
    x=un(u0)+un(f0)
    for s in(.3,.1,.03):x,y=nm(cost,x,s)
    u,f,a,c,z,yt,e=make(x);o['R'].update(u=u,f=f,w=a)
    return dict(err=ln(sub(c,p)),n=z,tip=yt,el=e,u=u,f=f,w=a,cost=y)
