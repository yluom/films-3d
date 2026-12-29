# Body and kit of the hero, in the bind pose.
from heros import *
CLAV_R,ARM_R,FORE_R,HAND_R,CLAV_L,ARM_L,FORE_L,HAND_L,THIGH_R,SHIN_R,FOOT_R,TOE_R,THIGH_L,SHIN_L,FOOT_L,TOE_L=range(5,21)
MAG=lin('#E8127F');BLACK=lin('#17151C');WHITE=lin('#F4F1F0')
if V2:MAG,BLACK=lin('#6FBDF0'),lin('#152A5C')
def prof(y,rows):
    r=np.array(sorted(rows));return [np.interp(y,r[:,0],r[:,i]) for i in range(1,r.shape[1])]
def tube(P,rows,cx=0.):
    w,d=prof(P[...,1],rows);x=P[...,0]-cx;z=P[...,2];k=np.sqrt((x/d)**2+(z/w)**2);g=np.sqrt((x/d**2)**2+(z/w**2)**2);return k*(k-1)/np.maximum(g,1e-5)*1.0
def absz(P):Q=P.copy();Q[...,2]=np.abs(Q[...,2]);return Q
def along(j,t):b=BIND[j];return b['o']+b['y']*t
SHIRT=[(1.52,.056,.056),(1.475,.076,.068),(1.45,.100,.078),(1.415,.136,.094),(1.36,.170,.108),(1.28,.170,.117),(1.18,.164,.116),(1.08,.166,.120),(.98,.180,.136),(.90,.200,.156),(.80,.218,.172)]
HEM=.872;CUFF=.205
def shirtf(P):
    Q=absz(P);d=tube(P,SHIRT,.004);s=limb(Q,along(ARM_R,.010)+V(0,-.018,0),along(ARM_R,.26),.054,.090)
    cut=plane(Q,along(ARM_R,CUFF),BIND[ARM_R]['y']);inn=np.maximum(limb(Q,along(ARM_R,.10)+V(0,-.012,0),along(ARM_R,.30),.052,.076),-plane(Q,along(ARM_R,CUFF-.014),BIND[ARM_R]['y']))
    s=smax(smax(s,cut,.010),-inn,.006);d=smax(d,P[...,1]-1.487,.012);d=smin(d,s,.055)
    d=smax(d,HEM-P[...,1],.010);hol=np.maximum(tube(P,[(a,b-.013,c-.013) for a,b,c in SHIRT],.004),P[...,1]-(HEM+.05));return smax(d,-hol,.006)
def collarf(P):
    c=(-.006,1.488,0);q=P-V(*c);q=q@rot((0,0,1),-14).T;r=np.sqrt((q[...,0]/1.0)**2+(q[...,2]/1.06)**2)
    d=np.maximum(np.abs(r-(.0665+.10*np.maximum(-q[...,1],0)))-.0062,np.abs(q[...,1])-.021);d=smax(np.abs(r-(.0665-.20*q[...,1]))-.0058,np.abs(q[...,1])-.020,.008)
    v=.004+.55*np.clip(q[...,1]+.030,0,1);notch=np.maximum(v-np.abs(q[...,2]),-q[...,0]);notch=np.where(q[...,0]>0,v-np.abs(q[...,2]),-1.);return smax(d,notch*.85,.006)
SH=[(1.02,.126,.086),(.95,.134,.094),(.88,.148,.108),(.80,.170,.126)]
KN=.300
def shortsf(P):
    Q=absz(P);b=BIND[THIGH_R];d=smax(tube(P,SH,.0),.845-P[...,1],.03);d=smax(d,P[...,1]-1.0,.01)
    leg=limb(Q,b['o']+V(0,.01,.004),along(THIGH_R,KN+.10)+V(0,0,.012),.074,.112);leg=smax(leg,plane(Q,along(THIGH_R,KN),b['y']),.008);inn=np.maximum(limb(Q,along(THIGH_R,.16),along(THIGH_R,KN+.10)+V(0,0,.012),.062,.100),-plane(Q,along(THIGH_R,KN-.05),b['y']))
    leg=smax(leg,-inn,.005);leg=np.maximum(leg,.0012-Q[...,2]);return smin(d,leg,.03)
def legf(P):
    Q=absz(P);a,k,f=BIND[THIGH_R]['o'],BIND[SHIN_R]['o'],BIND[FOOT_R]['o'];d=limb(Q,along(THIGH_R,.10),k,.070,.050);d=smin(d,limb(Q,k,f,.047,.034),.03)
    d=smin(d,egg(Q,along(SHIN_R,.125)+V(-.020,0,.002),(.036,.090,.040)),.04);d=smin(d,egg(Q,k+V(.022,.004,0),(.026,.036,.032)),.03);return d
def sockf(P):
    Q=absz(P);f=BIND[FOOT_R]['o'];t=.275;d=limb(Q,along(SHIN_R,t),f+V(.0,-.02,0),.045,.043);d=smax(d,-plane(Q,along(SHIN_R,t),BIND[SHIN_R]['y']),.004)
    for o in(.010,.026):
        c=along(SHIN_R,t+o);q=Q-c;h=q@BIND[SHIN_R]['y'];r=np.linalg.norm(q-h[...,None]*BIND[SHIN_R]['y'],axis=-1);d=smin(d,np.sqrt((r-.043)**2+h**2)-.0085,.006)
    return d
FX,FZ=BIND[FOOT_R]['o'][0],float(BIND[FOOT_R]['o'][2])
def shoe_up(Q):
    d=egg(Q,(FX-.018,.062,FZ),(.060,.062,.047));d=smin(d,egg(Q,(FX+.140,.044,FZ+.004),(.084,.046,.056)),.07);d=smin(d,egg(Q,(FX+.060,.064,FZ+.001),(.070,.052,.046)),.05)
    d=smin(d,egg(Q,(FX+.012,.100,FZ),(.050,.030,.045)),.03);return d
def solef(P):
    Q=absz(P);d=shoe_up(Q)-.0065;d=smax(d,Q[...,1]-.030-.016*step(.10,.20,Q[...,0]-FX)-.010*step(.0,-.06,Q[...,0]-FX),.006);return smax(d,.002-Q[...,1],.012)
def shoef(P):
    Q=absz(P);d=smax(shoe_up(Q),.012-Q[...,1],.01);d=smax(d,-egg(Q,(FX+.002,.128,FZ),(.046,.032,.040)),.008)
    for i in range(4):x=FX+.058+.022*i;y=.128-.0165*i;d=smin(d,limb(Q,(x,y-.006,FZ-.020),(x+.006,y-.006,FZ+.020),.0062,.0062),.002)
    return d
# hands, in their own frame: x to the thumb (times s), y along the hand, z out of the palm
def digits(s):
    # bind chains of the open hand: thumb, then three fingers
    D=[];dirs=[[(24,30,10),(13,34,8)],[(5,42,5),(2,34,9)],[(0,42,6),(-1,36,10)],[(-6,40,7),(-3,34,11)]];root=[(.026,.022,.004),(.030,.088,-.002),(.001,.094,-.003),(-.027,.086,-.002)];ln=[(.036,.030),(.038,.036),(.040,.038),(.036,.033)]
    for r,d,l in zip(root,dirs,ln):
        p=np.array(r)*[s,1,1];c=[p.copy()]
        for u,k in zip(d,l):u=np.array(u,float)*[s,1,1];p=p+u/np.linalg.norm(u)*k;c.append(p.copy())
        D.append(c)
    return D
def openhand(p,s):
    d=box(p,(0,.050,-.007),(.041,.050,.0165),.0155);d=smin(d,egg(p,(s*.022,.026,.004),(.020,.030,.014)),.012);d=smin(d,limb(p,(0,-.03,-.004),(0,.02,-.005),.028,.027),.03)
    for i,c in enumerate(digits(s)):r=(.0155,.0145,.0125) if i==0 else (.0150,.0143,.0122);d=smin(d,chain(p,c,r,.004),.010 if i else .014)
    return d
SEAT=dict(x=V(.58710,-.68287,-.43474),y=V(.76408,.64484,.01897),z=V(.26739,-.34331,.90036),o=V(.08901,.16036,.03609))
def griphand(p):
    d=box(p,(-.002,.046,-.008),(.040,.047,.0165),.0155);d=smin(d,limb(p,(0,-.03,-.004),(0,.02,-.005),.028,.027),.03);k=SEAT
    ay=-k['y'];side=k['x'];nz=k['z'];at=lambda s,a,r:k['o']+ay*s+(side*np.cos(a)+nz*np.sin(a))*r
    # three fingers wrap the handle, one behind the other along it
    e=None
    for s,ro in((.112,.0290),(.137,.0285),(.161,.0275)):
        a0=np.radians(-125);pts=[at(s,a0+np.radians(t),ro) for t in(0,-45,-90,-135,-180,-220)];pts=[at(s,np.radians(t),ro) for t in(-60,0,45,90,135,175)]
        c=chain(p,pts,[.0145,.0145,.0142,.0140,.0135,.0120],.003);e=c if e is None else np.minimum(e,c)
    d=smin(d,e,.006)
    th=[V(.026,.024,.004),k['o']-k['y']*.110+side*.026+nz*.012,k['o']-k['y']*.074+side*.010+nz*.019];d=smin(d,chain(p,th,(.0165,.0152,.0128),.004),.012)
    q=p-k['o'];h=q@k['y'];hh=box(np.stack([q@k['x'],h,q@k['z']],-1),(0,-.130,0),(.0150,.055,.0112),.008);return smax(d,-hh,.002)
def armf(P,right):
    a=ARM_R if right else ARM_L;f=a+1;h=a+2;d=limb(P,along(a,.150),along(a,.295),.041,.039);d=smin(d,limb(P,BIND[f]['o'],along(f,.262),.040,.029),.02);d=smin(d,egg(P,along(f,.075),(.041,.070,.041),np.stack([BIND[f][k] for k in'xyz'])),.03)
    p=into(h,P);return smin(d,griphand(p) if right else openhand(p,-1),.012)
def tint(m,f,n=3,most=.05):
    """Colours the mesh with f(places); the faces crossed by a border are cut n x n first, so that the border is a clean line."""
    c=f(m.v);q=c[m.q];cut=(q.max(1)-q.min(1)).max(1)>most
    if cut.any():
        a=np.linspace(0,1,n+1);u,w=[x.ravel() for x in np.meshgrid(a,a)];k=np.stack([(1-u)*(1-w),u*(1-w),u*w,(1-u)*w],1)
        V_=np.einsum('kc,qcx->qkx',k,m.v[m.q[cut]]);N_=np.einsum('kc,qcx->qkx',k,m.n[m.q[cut]]);N_/=np.maximum(np.linalg.norm(N_,axis=-1,keepdims=True),1e-9)
        j,i=[x.ravel() for x in np.meshgrid(range(n),range(n),indexing='ij')];r=n+1;s_=np.stack([j*r+i,j*r+i+1,(j+1)*r+i+1,(j+1)*r+i],1)
        b=len(m.v)+np.arange(cut.sum())*r*r;m.q=np.concatenate([m.q[~cut],(s_[None]+b[:,None,None]).reshape(-1,4)])
        m.v=np.concatenate([m.v,V_.reshape(-1,3)]).astype(np.float32);m.n=np.concatenate([m.n,N_.reshape(-1,3)]).astype(np.float32);m.uv=np.zeros((len(m.v),2),np.float32);c=f(m.v)
    m.c=c.astype(np.float32);return m
def shirt_colour(P):
    Q=absz(P);t=(Q-along(ARM_R,0))@BIND[ARM_R]['y'];w=np.interp(P[:,1],*np.array(sorted([(a,b) for a,b,c in SHIRT])).T);one=lambda k:np.tile(k,(len(P),1))
    c=mix(one(BLACK),one(MAG),step(1.31,1.03,P[:,1]));dt=tube(P,SHIRT,.004);ds=limb(Q,along(ARM_R,.0),along(ARM_R,.26),.064,.090);on=ds-dt      # >0 on the trunk
    line=w-.050-.052*step(1.02,1.36,P[:,1])**1.3;e=np.abs(P[:,2])-line;low=step(1.316,1.310,P[:,1])*step(-.004,.004,on)
    c=mix(c,one(MAG),step(-.0008,.0008,e)*low);c=mix(c,one(WHITE),step(.0050,.0036,np.abs(e))*low)
    sl=step(.004,-.004,on);sc=one(MAG);sc=np.where((P[:,2]<0)[:,None],mix(one(BLACK),sc,step(.01,.15,t)),sc);c=mix(c,sc,sl)
    return mix(c,one(BLACK),step(-.0007,.0007,t-(CUFF-.030))*(on<0))
def shorts_colour(P):
    return mix(np.tile(BLACK,(len(P),1)),np.tile(MAG,(len(P),1)),step(.0068,.0054,np.abs(P[:,0]+.012))*(np.abs(P[:,2])>.10))
def body(h=.004):
    M={};h2=h*1.35
    M['shirt']=tint(mesh(shirtf,(-.17,.85,-.42),(.17,1.50,.42),h),shirt_colour)
    m=mesh(collarf,(-.11,1.44,-.10),(.11,1.53,.10),h*.8);m.c[:]=BLACK;M['collar']=m
    m=mesh(shortsf,(-.17,.60,-.24),(.17,1.01,.24),h2);tint(m,shorts_colour);M['shorts']=m
    m=mesh(legf,(-.10,.10,-.19),(.10,.90,.19),h2);m.c[:]=H.skin;M['legs']=m
    m=mesh(sockf,(-.10,.03,-.17),(.08,.27,.17),h2);m.c[:]=WHITE;M['socks']=m
    m=mesh(shoef,(FX-.10,0,-.18),(FX+.25,.17,.18),h);P=m.v;m.c[:]=WHITE;x=P[:,0]-FX;y=P[:,1];lace=(np.abs(np.abs(P[:,2])-FZ)<.024)&(x>.045)&(x<.140)&(y>.128-.75*(x-.058)-.0065)
    band=step(.010,.004,np.abs(x-.052-.55*(y-.06))-.013)*step(.105,.095,y);m.c=mix(m.c,BLACK,band);tip=step(.170,.178,x+.25*(y-.04));m.c=mix(m.c,MAG,tip);hl=step(-.040,-.048,x);m.c=mix(m.c,MAG,hl);m.c=np.where(lace[:,None],MAG,m.c).astype(np.float32);M['shoes']=m
    m=mesh(solef,(FX-.10,-.01,-.18),(FX+.25,.07,.18),h2);m.c[:]=lin('#E9E4E6');M['soles']=m
    for r,k in((1,'armR'),(0,'armL')):
        lo,hi=(-.08,.86,.15),(.13,1.45,.80)
        if not r:lo,hi=(-.08,.86,-.80),(.13,1.45,-.15)
        m=mesh(lambda P:armf(P,r),lo,hi,h);m.c[:]=H.skin;p=into(HAND_R if r else HAND_L,m.v);m.c=mix(m.c,H.warm,.22*step(.09,.16,p[:,1])+.14*step(.0,.02,p[:,2])*step(.0,.03,p[:,1]));M[k]=m
    return M

# logos: patches laid on the cloth, seen through their alpha
def decal(f,c,w,h,face,nu=40,lift=.0022):
    """c=(y,z) centre, w x h metres, face +1 chest, -1 back"""
    nv=max(int(nu*h/w),6);u,t=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1));y=c[0]+(t-.5)*h;z=c[1]-(u-.5)*w*face;x=np.full(y.shape,.32*face,np.float32)
    for _ in range(90):
        d=f(np.stack([x,y,z],-1).astype(np.float32));x=x-face*np.maximum(d,0)*.8
    m=Mesh();m.v=np.stack([x+face*lift,y,z],-1).reshape(-1,3).astype(np.float32);m.uv=np.stack([u,t],-1).reshape(-1,2).astype(np.float32);k=nu+1
    m.q=np.array([(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(nv) for i in range(nu)]);m.n=normals(m.v,m.q)
    if (m.n[:,0]*face).mean()<0:m.q=m.q[:,::-1];m.n=-m.n
    m.c=np.ones((len(m.v),3),np.float32);return m
def decals():
    return dict(chest=decal(shirtf,(1.362,-.074),.092,.0712,1),back=decal(shirtf,(1.372,0),.236,.0231,-1),short=decal(shortsf,(.735,-.120),.066,.0511,1))
