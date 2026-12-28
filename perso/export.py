# WHO=1|2 blender -b -P perso/export.py : writes assets/cartoon/<who>_*.toon, read by toon.blood
import sys,os,struct,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from corps import *
t0=time.time();D='assets/cartoon/%d_'%WHO;Q=float(os.environ.get('Q',1))
# finger bones of the free hand: 23.. two for each digit, thumb first
FB=[]
for c in digits(-1):
    for k in range(2):
        y=unit(c[k+1]-c[k]);b=BIND[HAND_L];o=out(HAND_L,c[k]);w=turn(HAND_L,y);FB.append(dict(o=o,y=w,l=float(np.linalg.norm(c[k+1]-c[k]))))
SEG=[(BIND[j]['o'],BIND[j]['y'],LEN[j]) for j in range(21)]+[None,None]+[(f['o'],f['y'],f['l']) for f in FB]
def span(P,j):
    o,y,l=SEG[j];d=P-o;u=np.clip(d@y,0,l);return np.linalg.norm(d-u[:,None]*y,axis=1)
def weigh(P,allowed,soft):
    D_=np.stack([span(P,j) for j in allowed],1);n=D_.min(1,keepdims=True);s=np.broadcast_to(np.asarray(soft,np.float32).reshape(-1,1),n.shape);g=np.exp(-((D_-n)/s)**2)
    W=np.zeros((len(P),40),np.float32);W[:,allowed]=g;return W/W.sum(1,keepdims=True)
def split(W,f,tw,P):
    t=np.clip(((P-BIND[f]['o'])@BIND[f]['y'])/LEN[f],0,1);k=step(.12,.80,t);W[:,tw]=W[:,f]*k;W[:,f]*=1-k
def pack(ms,name,soft=False):
    # soft: four bones a point, and the weight of the fifth taken off all four, so that a bone comes in and goes out at 0 (else the cloth tears where two bones swap)
    V=[];N=[];U=[];C=[];J=[];G=[];I=[];M=[];n=0
    for m,W in ms:
        o=np.argsort(-W,axis=1)[:,:4];g=np.take_along_axis(W,o,1)
        if soft:g=np.maximum(g-np.sort(W,axis=1)[:,-5:-4],0)
        g=g/g.sum(1,keepdims=True);V.append(m.v);N.append(m.n);U.append(m.uv);C.append(m.c);J.append(o);G.append(g)
        M.append(getattr(m,'morph',np.zeros((len(m.v),4),np.float32)));q=m.q;I.append(np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])+n);n+=len(m.v)
    f=np.concatenate([np.concatenate(x).astype(np.float32) for x in(V,N,U,C,G,M)],1);idx=np.concatenate(I).astype('<u4');J=np.concatenate(J).astype(np.uint8)
    open(D+name+'.toon','wb').write(struct.pack('<II',len(f),idx.size)+f.astype('<f4').tobytes()+J.tobytes()+idx.tobytes());print(name,len(f),idx.size//3,round(time.time()-t0,1))
def stiff(m,j):W=np.zeros((len(m.v),40),np.float32);W[:,j]=1;return (m,W)
b=body(.0030*Q);sk=[]
TR=[PELVIS,SPINE,CHEST,CLAV_R,ARM_R,CLAV_L,ARM_L]
def shirt_w(P):
    W=weigh(P,TR,.055);k=step(.105,.180,np.abs(P[:,2]))
    z=P[:,2];top=step(1.30,1.42,P[:,1])
    for a,c,e in((ARM_R,CLAV_R,1.),(ARM_L,CLAV_L,-1.)):
        for j,f in((a,1.),(c,.75)):d=W[:,j]*(1-k)*f;W[:,j]-=d;W[:,CHEST]+=d
        # the yoke rises with the girdle, from the collar out: no notch beside a raised arm
        d=W[:,CHEST]*top*.85*step(.035,.150,e*z);W[:,CHEST]-=d;W[:,c]+=d
    # on the flank the pelvis lets go before the arm and the collarbone take hold: never five bones at one point
    d=W[:,PELVIS]*step(1.08,1.24,P[:,1]);W[:,PELVIS]-=d;W[:,SPINE]+=d
    # the hem gives way to the thighs
    h=.42*step(1.00,.86,P[:,1]);r=step(-.06,.06,P[:,2]);W*=(1-h)[:,None];W[:,THIGH_R]+=h*r;W[:,THIGH_L]+=h*(1-r);return W
sh=b['shirt'];W=shirt_w(sh.v);cl=[(sh,W),(b['collar'],weigh(b['collar'].v,[CHEST,NECK],.03)*0+np.eye(40,dtype=np.float32)[CHEST]*.8+np.eye(40,dtype=np.float32)[NECK]*.2),(b['shorts'],weigh(b['shorts'].v,[PELVIS,THIGH_R,THIGH_L],.045)),(b['socks'],weigh(b['socks'].v,[SHIN_R,FOOT_R,SHIN_L,FOOT_L],.03))]
def sides(m,W,R,L):
    # a leg never follows the bones of the other one
    r=m.v[:,2]>0;W[np.ix_(r,L)]=0;W[np.ix_(~r,R)]=0;W/=W.sum(1,keepdims=True)
sides(b['socks'],cl[3][1],[SHIN_R,FOOT_R],[SHIN_L,FOOT_L])
z=b['shorts'].v[:,2];k=step(-.03,.03,z);w=cl[2][1];tot=w[:,THIGH_R]+w[:,THIGH_L];low=step(.86,.80,b['shorts'].v[:,1]);tot=np.where(low>0,np.maximum(tot,low),tot);w[:,PELVIS]=1-tot;w[:,THIGH_R]=tot*k;w[:,THIGH_L]=tot*(1-k)
pack(cl,'tissu',True)
hd=build_head(.0032*Q);h=hd['head'];P=h.v
def morphs(m):
    P=m.v;j=jaw_down(P[:,1],P[:,2],1.);d=bend_face(P,0,1.)-P;m.morph=np.stack([j,-0*j,j*0,j*0],1).astype(np.float32);m.sm=d
# morph: jaw drop (metres down), then the smile as (front, up, right) in the bind space
def world(m,j=HEAD):
    P=m.v.copy();jd=jaw_down(P[:,1],P[:,2],1.);d=bend_face(P,0,1.)-P;m.morph=np.concatenate([jd[:,None],d[:,2:3],d[:,1:2],-d[:,0:1]],1).astype(np.float32);m.v=out(j,P).astype(np.float32);m.n=turn(j,m.n).astype(np.float32);return m
y=h.v[:,1].copy();zz=h.v[:,2].copy();world(h);W=np.zeros((len(P),40),np.float32);k=np.clip(step(-.075,-.015,y)+step(.03,.07,zz)*step(-.06,-.03,y),0,1);n=step(-.140,-.085,y);W[:,HEAD]=k;W[:,NECK]=(1-k)*n;W[:,CHEST]=(1-k)*(1-n)
sk.append((h,W))
if 'tuft' in hd:sk.append(stiff(world(hd['tuft']),HEAD))
sk[-1:]=sk[-1:]
lg=b['legs'];W=weigh(lg.v,[THIGH_R,SHIN_R,FOOT_R,THIGH_L,SHIN_L,FOOT_L],.035);sides(lg,W,[THIGH_R,SHIN_R,FOOT_R],[THIGH_L,SHIN_L,FOOT_L]);sk.append((lg,W))
for kx,(a,f,hh,tw,fb) in dict(armR=(ARM_R,FORE_R,HAND_R,21,[]),armL=(ARM_L,FORE_L,HAND_L,22,list(range(23,31)))).items():
    m=b[kx];p=into(hh,m.v);W=weigh(m.v,[a,f,hh],.024);split(W,f,tw,m.v)
    if fb:
        # palm to fingers, and never a neighbour's bone
        F=np.stack([span(m.v,j) for j in fb],1);dg=np.minimum(F[:,0::2],F[:,1::2]);best=dg.argmin(1);palm=np.linalg.norm(p-np.stack([np.clip(p[:,0],-.030,.030),np.clip(p[:,1],0,.080),np.full(len(p),-.007)],1),axis=1)
        s=step(-.004,.016,p[:,1]-np.where(best==0,.030,.088));thumb=best==0;s=np.where(thumb,step(.028,.052,-p[:,0]),s);k0=np.clip(((m.v-np.array([FB[2*i+1]['o'] for i in best]))*np.array([FB[2*i+1]['y'] for i in best])).sum(1)/.010*.5+.5,0,1);k0=k0*k0*(3-2*k0)
        hw=p[:,1]>-.03;s=np.where(hw,s,0);W*=(1-s)[:,None]
        W[np.arange(len(p)),23+2*best]+=s*(1-k0);W[np.arange(len(p)),24+2*best]+=s*k0
    sk.append((m,W))
pack(sk,'peau')
s=b['shoes'];W=weigh(s.v,[FOOT_R,TOE_R,FOOT_L,TOE_L],.03);sides(s,W,[FOOT_R,TOE_R],[FOOT_L,TOE_L]);o=b['soles'];W2=weigh(o.v,[FOOT_R,TOE_R,FOOT_L,TOE_L],.03);sides(o,W2,[FOOT_R,TOE_R],[FOOT_L,TOE_L]);pack([(s,W),(o,W2)],'pieds')
# rigid pieces, in the frame of the head (or of the eye)
rig=['hair']+(['band'] if V2 else ['tache']);
for n in rig+['browL','browR']:pack([stiff(hd[n],HEAD)],{'band':'plus','tache':'plus'}.get(n,n))
pack([stiff(eyeball(EYE_R),0)],'oeil');pack([stiff(lid(EYE_R,True),0)],'paupiere');pack([stiff(lid(EYE_R,False),0)],'dessous')
if not V2:
    for n,m in decals().items():
        W=shirt_w(m.v)
        if n=='short':W[:]=0;W[:,THIGH_L]=1
        pack([(m,W)],n,True)
# height of the face under the mouth: 65 x 81 table over x -.08..+.08, y -.10..+.10, open mouth 0, then the constant MY
x,y=np.meshgrid(np.linspace(-.08,.08,65),np.linspace(-.10,.10,81));z=surf_z(faceonly,x.astype(np.float32),y.astype(np.float32));open(D+'face.toon','wb').write(np.float32([MY]).tobytes()+z.astype('<f4').tobytes())
print('FB',[[round(float(v),4) for v in into(HAND_L,f['o'][None])[0]]+[round(float(v),4) for v in (f['y']@BIND[HAND_L]['x'],f['y']@BIND[HAND_L]['y'],f['y']@BIND[HAND_L]['z'])]+[round(f['l'],4)] for f in FB])
