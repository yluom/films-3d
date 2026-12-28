# Authoring: readable keys over a base motion, then a problem for the solver.
import math,copy
from sem import *
import mkball
DT=1/120.
def mj(u):u=min(max(u,0),1);return u*u*u*(10+u*(6*u-15))
def pchip(K,t):# K [(t,x..)], shape keeping
    n=len(K)
    if t<=K[0][0]:return list(K[0][1:])
    if t>=K[-1][0]:return list(K[-1][1:])
    i=max(j for j in range(n-1) if K[j][0]<=t);h=K[i+1][0]-K[i][0];u=(t-K[i][0])/h;r=[]
    def sl(j,c):
        if j<=0 or j>=n-1:return 0
        h0,h1=K[j][0]-K[j-1][0],K[j+1][0]-K[j][0];a,b=(K[j][c]-K[j-1][c])/h0,(K[j+1][c]-K[j][c])/h1
        if a*b<=0:return 0
        w0,w1=2*h1+h0,h1+2*h0;return (w0+w1)/(w0/a+w1/b)
    for c in range(1,len(K[0])):
        a,b=K[i][c],K[i+1][c];r.append(a*(1+2*u)*(1-u)**2+b*u*u*(3-2*u)+h*(sl(i,c)*u*(1-u)**2-sl(i+1,c)*u*u*(1-u)))
    return r
GET={'hip':lambda o:o['hip'],'pel':lambda o:o['pel'],'chest':lambda o:o['chest'],'head':lambda o:o['head']}
for n in 'RL':
    for c in('cl','u','f','w'):GET[n+c]=lambda o,n=n,c=c:o[n][c]
def put(o,k,v):
    if k in('hip','pel','chest','head'):o[k]=list(v)
    else:o[k[0]][k[1:]]=list(v)
def over(S,t0,tracks,win):
    """S semantic samples from time t0; tracks {name:[(t,..)]}; win (a,ra,b,rb): in over a..a+ra, out over b-rb..b."""
    for i,o in enumerate(S):
        t=t0+i*DT
        for k,K in tracks.items():
            a,ra,b,rb=win.get(k,win['*']);u=mj((t-a)/ra)*(1-mj((t-b+rb)/rb))
            if u<=0:continue
            v=pchip(K,t);old=GET[k](o);v=[p+(q-p)*u for p,q in zip(old,v)]
            if k[-1] in 'uf' and len(k)==2:v=un(v)
            put(o,k,v)
def feet(S,t0,pl,only=None):# foot 0 right 1 left: (k,from,to,x,z,yaw)
    for k,n in((0,'fR'),(1,'fL')):
        P=[p for p in pl if p[0]==k]
        if not P:continue
        for i,o in enumerate(S):
            t=t0+i*DT;a=[p for p in P if p[1]-1e-6<=t<=p[2]+1e-6];y=0;heel=None
            if a:x,z,yaw=a[0][3:6]
            else:
                b=[p for p in P if p[2]<t];c=[p for p in P if p[1]>t]
                if not b or not c:x,z,yaw=(c[0] if c else b[-1])[3:6]
                else:u=(t-b[-1][2])/(c[0][1]-b[-1][2]);T=c[0][1]-b[-1][2];y=min(.06,.26*T)*math.sin(math.pi*u)**.6;u=mj(u);x,z,yaw=[p+(q-p)*u for p,q in zip(b[-1][3:6],c[0][3:6])]
            o[n]=[x,y,z,yaw]+o[n][4:]
def knots(Qs,t0,KH):# interpolating spline coefficients through q(t) sampled at DT
    n=int(round((len(Qs)-1)*DT/KH));P=[Qs[min(int(round(k*KH/DT)),len(Qs)-1)] for k in range(n+1)]
    P=[P[0]]+P+[P[-1]];C=[]
    for i,p in enumerate(P):
        a,b=P[max(i-1,0)],P[min(i+1,len(P)-1)];C.append([y-(x-2*y+z)/6 for x,y,z in zip(a,p,b)])
    return C
def hit(t,t0,face,n,br,sp,e=.6,nsig=.05,ssig=1.):
    P,ev=mkball.P,0;b=mkball.ball;h=.002;q=b(t)
    vin=mul(sub(b(t-1e-4),b(t-h)),1/(h-1e-4));vout=mul(sub(b(t+h),b(t+1e-4)),1/(h-1e-4));n=un(n);br=un(br)
    vn=(dot(vout,n)+e*dot(vin,n))/(1+e)
    print('hit %.2f in %s out %s vin.n %.1f vout.n %.1f vn %.1f'%(t,['%.1f'%c for c in vin],['%.1f'%c for c in vout],dot(vin,n),dot(vout,n),vn))
    G=[]
    for d in (.0035,.007,.0105,.014,.018,.022,.026,.030,.036,.043,.051):
        G.append([t-d-t0,*b(t-d),-d,face]);G.append([t+d-t0,*b(t+d),d,face])
    return [t-t0,*q,*n,vn,sp,*br,nsig,ssig,face],G
def write(fn,S,t0,W,pl,H=(),G=(),hold=-1,hero=1,ball=None,KH=1/60.,fk=4,extra=()):
    prev=None;Q=[]
    for o in S:q=unsem(o,prev);Q.append(q);prev=q
    with open(fn+'.prob','w') as f:
        f.write('T %d %.9f %f %d\n'%(len(S),DT,hold,hero))
        for i,q in enumerate(Q):
            t=t0+i*DT;b=ball(t) if ball else [0,9,0]
            f.write('Q '+' '.join('%.7f'%v for v in q)+' '+' '.join('%.6f'%v for v in b)+' '+' '.join('%.3f'%v for v in pchip(W,t))+'\n')
        for p in pl:
            a,b=max(p[1]-t0,-1),p[2]-t0
            if b>=0:f.write('P %d %f %f\n'%(p[0],a,b))
        for h in H:f.write('H '+' '.join('%.7f'%v for v in h)+'\n')
        for g in G:f.write('G '+' '.join('%.7f'%v for v in g)+'\n')
        f.write('KH %.12f\nT0 %f\n'%(KH,t0))
        for e in extra:f.write(e+'\n')
    return Q
def save(fn,C):open(fn,'w').write('\n'.join(' '.join('%.9g'%v for v in r) for r in C)+'\n')
def dat(fn,Q,name,ball=None,t0=0):pass
def near(a,b):# b written with the signs and turns closest to a
    b=b[:]
    for s in(3,15,25):
        if sum(x*y for x,y in zip(a[s:s+4],b[s:s+4]))<0:b[s:s+4]=[-c for c in b[s:s+4]]
    for g in(36,42,22,32):b[g]+=round((a[g]-b[g])/(2*math.pi))*2*math.pi
    return b
def ends(K,first=None,last=None):# frozen knots from the base at both ends
    n=len(K)
    if first:
        for i in(3,2,1,0):K[i]=near(K[i+1],first[i])
    if last:
        for i in(4,3,2,1):K[-i]=near(K[-i-1],last[-i])
    return K
