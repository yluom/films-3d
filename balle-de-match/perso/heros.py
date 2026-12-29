# The Saint-Jory player as a cartoon. Bind space of rig.blood: looks along +X, +Y up, right hand on +Z, metres.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *
B=dict(arm=.295,fore=.262,thigh=.435,shin=.425,waist=.12,rib=.17,top=.225,shoulder=.178,hip=.092,ankle=.08,ball=.135,neck=.085)
def joint(a,b,l1,l2,pole):
    a=np.array(a,float);b=np.array(b,float);d=b-a;l=min(np.linalg.norm(d),.9995*(l1+l2));y=d/np.linalg.norm(d);z=np.array(pole,float);z=z-y*z.dot(y);z/=np.linalg.norm(z)
    c=(l1*l1+l*l-l2*l2)/(2*l);return a+y*c+z*np.sqrt(max(l1*l1-c*c,0))
def bind():
    F=np.array([1.,0,0]);U=np.array([0,1.,0]);R=np.array([0,0,1.]);h=U*(B['thigh']+B['shin']+B['ankle']+.015);p1=h+U*B['waist'];p2=p1+U*B['rib'];nk=p2+U*B['top'];sk=nk+U*B['neck']+F*.018
    o=[bone(h,p1,F),bone(p1,p2,F),bone(p2,nk,F),bone(nk,sk,F),bone(sk,sk+U,F)];st=nk-U*.045
    for f in(1,-1):
        a=R*f;sh=st+a*B['shoulder']-U*.01;d=a*.7071-U*.7071;el=sh+d*B['arm']-F*.012;wr=el+d*B['fore']+F*.02
        o+=[bone(st+a*.02,sh,F),bone(sh,el,F),bone(el,wr,F),bone(wr,wr+d,a*-.7071-U*.7071)]
    for f in(1,-1):
        a=R*f;hip=h+a*B['hip']-U*.02;an=np.array([-.02,B['ankle'],f*(B['hip']+.012)]);kn=joint(hip,an,B['thigh'],B['shin'],F);toe=np.array([an[0]+B['ball'],.022,an[2]])
        o+=[bone(hip,kn,F),bone(kn,an,F),bone(an,toe,U),bone(toe,toe+F,U)]
    return o
BIND=bind();LEN=[B['waist'],B['rib'],B['top'],B['neck'],.18]+[B['shoulder']-.02,B['arm'],B['fore'],.17]*2+[B['thigh'],B['shin'],B['ball'],.07]*2
PELVIS,SPINE,CHEST,NECK,HEAD=range(5)
def out(j,p):b=BIND[j];p=np.asarray(p,np.float32);return b['o']+p[...,0:1]*b['x']+p[...,1:2]*b['y']+p[...,2:3]*b['z']
def turn(j,p):b=BIND[j];return p[...,0:1]*b['x']+p[...,1:2]*b['y']+p[...,2:3]*b['z']
def into(j,P):b=BIND[j];q=P-b['o'];return np.stack([q@b['x'],q@b['y'],q@b['z']],-1)
# ---- look ----
WHO=int(os.environ.get('WHO',1));V2=WHO==2
class Hero:
    skin=lin('#C98C5E');warm=lin('#CF6A48');dark=lin('#1B1411');lip=lin('#9A4B3A')
    eye=dict(at=(.0485,.121,.079),r=.0480)
H=Hero
if V2:H.skin,H.warm,H.dark,H.lip=lin('#EFB790'),lin('#E5735A'),lin('#A8521F'),lin('#B5594A')
def warp(P):
    # the visitor: a longer, narrower head
    if not V2:return P
    Q=P.copy();Q[...,0]=P[...,0]/.93;y=P[...,1];Q[...,1]=np.where(y<.09,.09+(y-.09)/1.22,np.where(y>.16,.16+(y-.16)/1.06,y));return Q
EYE_X,EYE_Y,EYE_Z=H.eye['at'];EYE_R=H.eye['r']
def mir(P):Q=P.copy();Q[...,0]=np.abs(Q[...,0]);return Q
def skull(P):
    P=warp(P);Q=mir(P)
    d=egg(P,(0,.178,-.012),(.119,.122,.137))
    d=smin(d,egg(P,(0,.080,.020),(.108,.100,.110)),.08)          # face
    d=smin(d,egg(Q,(.050,.026,.022),(.050,.046,.070)),.07)       # wide jaw
    d=smin(d,egg(P,(0,-.010,.080),(.046,.030,.036)),.06)         # chin
    d=smin(d,egg(Q,(.064,.074,.082),(.040,.034,.034)),.06)       # cheek bones
    d=smin(d,egg(Q,(.040,.168,.100),(.052,.018,.024)),.05)       # brow ridge
    d=smax(d,-egg(Q,(EYE_X,EYE_Y,.131),(.038,.030,.020)),.035)   # sockets
    return d
def nose(P):
    P=warp(P)
    if V2:
        Q=mir(P);d=chain(P,[(0,.142,.110),(0,.110,.140),(0,.086,.160)],[.010,.013,.0165],.01);return smin(d,egg(Q,(.0155,.080,.140),(.0125,.0115,.016)),.014)
    Q=mir(P);d=chain(P,[(0,.140,.110),(0,.098,.138)],[.010,.013],.01)
    d=smin(d,egg(P,(0,.080,.146),(.0205,.0165,.020)),.018);return smin(d,egg(Q,(.0205,.076,.135),(.0145,.0125,.016)),.014)
def ears(P):
    Q=mir(P);R=rot((0,1,0),-22)@rot((1,0,0),8);c=(.124,.098,-.008)
    d=egg(Q,c,(.015,.040,.028),R);return smax(d,-egg(Q,(.139,.100,.004),(.010,.026,.016),R),.012)
MOUTH=(0,.034)
def lips(P):
    # a soft bulge for the mouth, so that the drawn mouth sits on it
    P=warp(P);return egg(P,(0,.036,.104),(.050,.030,.026))
def headf(P):
    d=smin(skull(P),lips(P),.035);d=smin(d,nose(P),.016);d=smin(d,ears(P),.014)
    return smin(d,limb(P,(0,-.150,-.022),(0,.040,-.012),.058,.052),.035)
def tufts():
    rng=np.random.RandomState(7);T=[];g=np.pi*(3-5**.5);n=84
    for i in range(n):
        y=1-(i+.5)/n*.86;r=np.sqrt(1-y*y);u=np.array([r*np.cos(i*g),y,r*np.sin(i*g)]);root=np.array([0,.178,-.012])+u*np.array([.110,.113,.127])
        low=.183+.024*max(u[2],0)-.016*max(-u[2],0)
        if root[1]<low+.010:continue
        top=step(.20,.27,root[1]);l=.025+.024*top+.010*max(u[2],0)*top+rng.uniform(-.003,.005)
        lean=np.array([.22*np.sin(2.1*i),.30,.62]);d=unit(u+lean*(.55+.45*top));e=unit(d+np.array([.35*np.sin(3.7*i),-.10,.50]))
        T.append((root,root+d*l*.62,root+d*l*.62+e*l*.55,.0195+.004*top))
    return T
TUFTS=tufts()
def hairf(P):
    if V2:
        W=warp(P);d=egg(W,(0,.182,-.014),(.1235,.1265,.1405));d=smax(d,plane(P,(0,.198,.10),(0,-1,.22)),.016);u=P[...,0]
        for i in range(9):
            x=-.092+.023*i;h=.268-.55*x*x-.006*(i%2);a=(x*.86,h-.030,.098-1.2*x*x);b=(x*.98,h+.030-(.010 if i>6 else 0),.055);c=(x*1.02,h+.018,-.030);e=(x*.98,h-.035,-.105)
            d=smin(d,chain(P,[a,b,c,e],[.0165,.0235,.0240,.0175],.02),.009)
        return smin(d,chain(P,[(.045,.268,.100),(.052,.300,.098),(.030,.318,.104)],[.015,.012,.004],.01),.012)
    d=egg(P,(0,.180,-.013),(.1225,.1245,.1395));d=smax(d,plane(P,(0,.206,.10),(0,-1,.16)),.040)
    for a,b,c,r in TUFTS:
        lo=np.minimum(np.minimum(a,b),c)-.05;hi=np.maximum(np.maximum(a,b),c)+.05
        k=((P>lo)&(P<hi)).all(-1)
        if k.any():d[k]=smin(d[k],chain(P[k],[a,b,c],[r,r*.72,.0035],.008),.007)
    return d
def browf(P,s=1):
    pts=[(s*.020,.1765,.129),(s*.040,.1840,.1275),(s*.064,.1845,.1155),(s*.084,.1735,.095)];return chain(P,pts,[.0058,.0074,.0062,.0022],.008)
def surf_z(f,x,y,lo=.03,hi=.2):
    # front surface height of a field at x,y
    x=np.asarray(x,np.float32);y=np.asarray(y,np.float32);a=np.full(x.shape,hi,np.float32);b=np.full(x.shape,lo,np.float32)
    z=a.copy()
    for _ in range(60):
        d=f(np.stack([x,y,z],-1));z=np.maximum(z-np.maximum(d,0)*.9,lo)
    return z
def onface(x,y,lift=0.):return (x,y,float(surf_z(faceonly,np.array([x]),np.array([y]))[0])+lift)
def faceonly(P):return smin(skull(P),lips(P),.035)
def tache():
    p=[onface(s*x,y,.0005) for s,x,y in((-1,.038,.0475),(-1,.024,.0560),(-1,.005,.0580),(1,.005,.0580),(1,.024,.0560),(1,.038,.0475))];return lambda P:chain(P,p,[.0016,.0040,.0036,.0036,.0040,.0016],.004)
def tuft():
    a,b=onface(0,.0085,.0),onface(0,-.010,.0);return lambda P:egg(P,((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2),(.0105,.0090,.0045))
def paint_head(m):
    P=m.v;n=m.n;c=np.tile(H.skin,(len(P),1));Q=mir(P)
    blush=np.exp(-((Q[:,0]-.070)**2+(P[:,1]-.066)**2+(P[:,2]-.10)**2)/.030**2)*.55+np.exp(-((P[:,0])**2+(P[:,1]-.084)**2+(P[:,2]-.165)**2)/.022**2)*.45+step(.118,.138,Q[:,0])*step(.03,.06,P[:,1])*step(.16,.14,P[:,1])*.5
    c=mix(c,H.warm,np.clip(blush,0,.7))
    # faded sides: the short hair is paint, not relief
    line=.186+.024*step(.02,.09,P[:,2])-.075*step(.03,-.05,P[:,2])
    side=step(line-.045,line+.018,P[:,1])*step(.115,.095,P[:,2]);back=step(.045,.09,P[:,1])*step(-.05,-.075,P[:,2])
    burn=step(.108,.114,Q[:,0])*step(.085,.115,P[:,1])*step(.055,.040,np.abs(P[:,2]-.030)+.018)
    ear=ears(P)<.004
    k=np.clip(np.maximum(np.maximum(side,back),burn*.9),0,1)*np.where(ear,0,1);c=mix(c,H.dark*1.5,k*.93)
    if not V2:
        # a small patch of beard under the lip, painted
        w=.0155-.35*(.012-P[:,1]);d=np.maximum(np.abs(P[:,0])-w,np.abs(P[:,1]-.0015)-.0125);c=mix(c,H.dark*1.6,.88*step(.0035,-.0025,d)*step(.05,.08,P[:,2]))
    if V2:
        rng=np.random.RandomState(3);c=mix(np.tile(H.skin,(len(P),1)),H.warm,np.clip(blush*.9,0,.7))
        for i in range(26):
            x,y=rng.uniform(-.075,.075),rng.uniform(.062,.092);r=rng.uniform(.0016,.0026);c=mix(c,lin('#B9683E'),.75*step(r*1.5,r*.6,np.hypot(P[:,0]-x,P[:,1]-y))*step(.05,.08,P[:,2]))
        side=step(.150,.172,P[:,1]+.35*np.clip(-P[:,2],0,.05))*step(.10,.07,P[:,2])*np.where(ear,0,1);c=mix(c,H.dark,side*step(.20,.14,P[:,1]*0+.1)*.95)
    m.c=c
def bandf(P):
    W=warp(P);y=P[...,1]-(.196+.13*(P[...,2]-.05)*.35);return np.maximum(np.abs(egg(W,(0,.181,-.013),(.127,.128,.146)))-.0045,np.abs(y)-.0145)
def build_head(h=.0032):
    parts={}
    m=mesh(headf,(-.165,-.165,-.175),(.165,.335,.19),h);keep=m.v[:,1]>-.150;m.q=m.q[keep[m.q].all(1)];paint_head(m);parts['head']=m
    m=mesh(hairf,(-.19,.12,-.21),(.19,.40,.22),h);m.c[:]=H.dark;parts['hair']=m
    for s,k in((1,'browL'),(-1,'browR')):m=mesh(lambda P:browf(P,s),(min(s*.0,s*.1),.14,.07),(max(s*0,s*.1),.21,.16),.0018);m.c[:]=H.dark;parts[k]=m
    if V2:
        m=mesh(bandf,(-.16,.15,-.18),(.16,.24,.17),.0026);m.c[:]=lin('#F4F8FC');parts['band']=m;return parts
    m=mesh(tache(),(-.06,.02,.07),(.06,.08,.17),.0014);m.c[:]=H.dark;parts['tache']=m
    return parts
def eyeball(r,n=64):
    # looks along +z; iris painted. Returns a Mesh
    m=Mesh();v=[];q=[]
    th=np.concatenate([np.linspace(0,.62,40),np.linspace(.66,np.pi,30)]);N=n
    for t in th:
        for i in range(N):a=2*np.pi*i/N;v.append((np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)))
    for j in range(len(th)-1):
        for i in range(N):q.append((j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N))
    v=np.array(v,np.float32);m.n=v.copy();m.v=v*r;m.q=np.array(q);t=np.arccos(np.clip(v[:,2],-1,1));up=v[:,1]
    c=np.tile(lin('#F6F1EA'),(len(v),1));iris=mix(np.tile(lin('#143F55' if V2 else '#3A1E10'),(len(v),1)),np.tile(lin('#4FA9C4' if V2 else '#8A5328'),(len(v),1)),np.clip(.5-up*1.3,0,1))
    c=mix(c,iris,step(.470,.455,t));c=mix(c,np.tile(lin('#1A0D08'),(len(v),1)),step(.385,.44,t)*step(.470,.455,t)*.85);c=mix(c,np.tile(lin('#050304'),(len(v),1)),step(.235,.215,t));m.c=c;m.uv=np.zeros((len(v),2),np.float32);return m
def lid(r,upper,n=48,k=18):
    # spherical shell from its edge (angle 0) back over the ball, thick edge; turned about x by the film
    m=Mesh();v=[];q=[];sgn=1 if upper else -1
    prof=[(r*1.020,-.03),(r*1.035,-.045),(r*1.075,-.035),(r*1.092,.01)]+[(r*(1.092-.02*(j/k)),.02+1.75*j/k) for j in range(1,k+1)]
    for R,a in prof:
        for i in range(n+1):
            b=np.pi*(i/n-.5)*.995;x=np.sin(b);w=np.cos(b);v.append((R*x,R*w*np.sin(a)*sgn,R*w*np.cos(a)))
    for j in range(len(prof)-1):
        for i in range(n):f=(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i);q.append(f if upper else f[::-1])
    m.v=np.array(v,np.float32);m.q=np.array(q);m.n=normals(m.v,m.q);m.c=np.tile(H.skin,(len(v),1))
    if upper:
        e=np.zeros(len(v));e[:3*(n+1)]=1;m.c=mix(m.c,H.dark,e)
    else:m.c=mix(m.c,H.warm*.8,np.where(np.arange(len(v))<3*(n+1),.45,0))
    m.uv=np.zeros((len(v),2),np.float32);return m
def normals(v,q):
    n=np.zeros_like(v);f=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]])
    for i in range(4):np.add.at(n,q[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]

# ---- mouth: the same drawing as `mouth_at` in toon.blood ----
MY=.0335 if not V2 else .09+(.0335-.09)*1.22
def jaw_w(y,z):return step(MY+.002,MY-.020,y)*step(-.03,.05,z)
def jaw_down(y,z,open_):return .034*open_*jaw_w(y,z)
def face_z(x,y,open_):
    # height of the skin at a place of the open face
    r=np.array(y,np.float32);
    for _ in range(25):r=r+((y+jaw_down(r,np.full_like(r,.1),open_))-r)*.5
    return surf_z(faceonly,x,r)
def mouth(open_=0.,wide=0.,smile=0.,rnd=0.):
    n=33;u=np.linspace(-1,1,n);hw=.034*(1+.30*wide+.10*smile-.42*rnd);cu=.017*smile;x=u*hw*(1-.0*u)
    arc=np.sqrt(np.maximum(1-u**2,0));base=MY+cu*(np.abs(u)**1.7)-.35*cu
    up=base+open_*.0075*arc**.8;lo=base-open_*(.047-.008*rnd)*arc**(.75)
    ms=[]
    def sheet(a,b,col,lift,k=9):
        t=np.linspace(0,1,k)[:,None];Y=a+(b-a)*t;X=np.broadcast_to(x,Y.shape);Z=face_z(X.astype(np.float32).copy(),Y.astype(np.float32),open_)+lift
        m=Mesh();m.v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32);q=[(j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1) for j in range(k-1) for i in range(n-1)];m.q=np.array(q);m.n=normals(m.v,m.q);m.c=np.tile(lin(col),(len(m.v),1));m.uv=np.zeros((len(m.v),2),np.float32);ms.append(m)
    if open_>.03:
        g=up-lo;sheet(up,lo,'#4A0E1C',.0012)
        sheet(up,up-np.minimum(g*.42,.0135),'#FBF6EE',.0024,5)
        ton=lo+g*(.42*np.clip(1-(u/.72)**2,0,1)**.5);sheet(ton,lo,'#D8505E',.0020,5)
    # the rim
    pts=[(a,b) for a,b in zip(x,up)]+([(a,b) for a,b in zip(x[::-1],lo[::-1])] if open_>.03 else []);pts=np.array(pts,np.float32);Z=face_z(pts[:,0].copy(),pts[:,1].copy(),open_)+.0008
    C=np.concatenate([pts,Z[:,None]],1);k=len(C);v=[];r0=.0023
    for i in range(k):
        a=C[(i-1)%k if open_>.03 else max(i-1,0)];b=C[(i+1)%k if open_>.03 else min(i+1,k-1)];d=unit(b-a);s=np.cross(d,V(0,0,1));s/=max(np.linalg.norm(s),1e-6);r=r0*(1 if open_>.03 else .35+.65*min(1,(1-abs(u[i]))*6))
        for j in range(8):t=2*np.pi*j/8;v.append(C[i]+(s*np.cos(t)+V(0,0,1)*np.sin(t)*.8)*r)
    m=Mesh();m.v=np.array(v,np.float32);m.q=np.array([(i*8+j,((i+1)%k)*8+j,((i+1)%k)*8+(j+1)%8,i*8+(j+1)%8) for i in range(k if open_>.03 else k-1) for j in range(8)]);m.n=normals(m.v,m.q);m.c=np.tile(lin('#7E3527') if open_>.03 else lin('#5E261D'),(len(v),1));m.uv=np.zeros((len(v),2),np.float32);ms.append(m)
    return ms
def bend_face(P,open_=0.,smile=0.):
    v=P.copy();v[:,1]-=jaw_down(P[:,1],P[:,2],open_)
    Q=np.abs(P[:,0]);g=np.exp(-((Q-.062)**2+(P[:,1]-.066)**2)/.026**2)*step(.03,.08,P[:,2]);s=np.sign(P[:,0]);v[:,0]+=s*g*.006*smile;v[:,1]+=g*.007*smile;v[:,2]+=g*.006*smile;return v
