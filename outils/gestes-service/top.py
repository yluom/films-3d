# The two topspins with a wind-up seen beside the body: python3 top.py -> top1.prob, top1.s
from mk import *
from arm import racket,reach,shoulder
from proj import px
import json
C0=rd('new/one.c');A,B=3.0,5.2;N=int(round((B-A)/DT))+1
S=[sem(at(C0,A+i*DT)) for i in range(N)]
g=lambda v:[round(x,2) for x in v]
s_=lambda t:sem(at(C0,t))
def con(tc):
    r=lambda t:racket(s_(t))[:2];(p0,_),(p1,f1),(p2,_)=r(tc-.004),r(tc),r(tc+.004)
    face=1 if dot(sub(mkball.ball(tc),p1),f1[2])>0 else -1;n=mul(f1[2],face);v=mul(sub(p2,p0),125);return face,n,sub(v,mul(n,dot(v,n))),v
# The body first: it sinks on the right leg, pushes across to the left one, and the trunk turns from right to left with it.
BO={k:[] for k in('hip','pel','chest','head')}
def body(tc,sit,go,end):
    q=lambda u,dy=0:[lpp(sit,end,u)[0],lpp(sit,end,u)[1]+dy,lpp(sit,end,u)[2]]
    for d,h,p,c in((-.36,None,None,None),(-.18,q(0),(88,15,11),(97,33,20)),(-.13,q(.04,-.01),(90,16,11),(103,36,20)),(-.09,q(.18,-.01),(82,14,9),(100,36,19)),
        (-.045,q(.48),(58,10,3),(78,30,13)),(0,q(.76),(34,7,-4),(46,23,5)),(.05,q(.96),(14,6,-7),(12,19,-2)),(.10,q(1.02),(6,5,-7),(-5,18,-5)),(.19,None,None,None)):
        o=s_(tc+d)
        for k,v in(('hip',h),('pel',p),('chest',c),('head',None)):BO[k].append((tc+d,*(v or o[k])))
lpp=lambda a,b,u:[p+(q-p)*u for p,q in zip(a,b)]
body(3.56,[-2.62,-.13,-.79],None,[-2.24,-.075,-1.15])
body(4.51,[-3.05,-.13,-.56],None,[-2.76,-.045,-.88])
over(S,A,BO,{'*':(3.16,.14,4.75,.1)})
b_=lambda t:copy.deepcopy(S[int(round((t-A)/DT))])
T={'Ru':[],'Rf':[],'Rw':[]}
def key(t,p=None,n=None,tip=None,u0=(.80,-.58,-.1),f0=(.75,-.6,0)):
    o=b_(t);q=s_(A+round((t-A)/DT)*DT)
    if p:e=reach(o,p,n,tip,u0,f0,kt=.4,n_w=1.5)
    else:p,f,_,_=racket(q);o['R']['cl']=q['R']['cl'];e=reach(o,p,f[2],f[1],q['R']['u'],q['R']['f'],kt=1,n_w=3)
    print('%.2f'%t,'sh',g(shoulder(o)[1]),'err %.3f'%e['err'],'el %d'%e['el'],'u',g(e['u']),'f',g(e['f']),'w',g(e['w']),'n',g(e['n']))
    for k in T:T[k].append((t,*o['R'][k[1:]]))
def stroke(tc,ft,far,mid):
    """far: the blade at the end of the wind-up; mid: on the way back."""
    n,t=[.94,-.12,.20],[-.55,-.75,.25]
    key(tc-.36);key(tc-.20,mid,n,[-.35,-.7,.4]);key(tc-.115,far,n,t)
    key(tc-.085,add(far,[.04,-.005,.005]),n,t);key(tc-.052,add(far,[.25,.03,.16]),[.93,-.27,.0],[-.3,-.75,.5]);key(tc-.022);key(tc);key(tc+.03);key(tc+.08);key(tc+.19)
    print('image',px(ft,far),'mid',px(ft,mid))
stroke(3.56,(600/30-14.9),[-3.03,-.18,-.66],[-2.98,-.22,-.60])
stroke(4.51,(676/30-14.9),[-3.50,-.18,-.44],[-3.47,-.22,-.38])
# The free arm: elbow low and folded, the hand before the chest, not reached out to the lens.
for k,x in(('Lu',(-.38,-.72,.55)),('Lf',(.50,.42,.75))):
    T[k]=[]
    for tc in(3.56,4.51):
        for d in(-.36,-.24,-.12,-.06,.03,.19):T[k].append((tc+d,*(un(x) if -.3<d<0 else s_(tc+d)['L'][k[1]])))
if __name__=='__main__':
    over(S,A,T,{'*':(3.16,.14,4.75,.1)})
    pl=[[p[0],p[1],p[2],0,0,0] for p in json.load(open('plants.json'))['ONE'] if p[2]>A-.01]
    G=[.7,.8,.8,.6,.5,.7,.3,.25];L=[.45,.5,.6,.12,.06,.5,.15,.25]
    W=[[A]+G]
    for tc in(3.56,4.51):W+=[[tc-.38]+G,[tc-.30,.45,.5,.8,.35,.3,.9,.3,.25],[tc-.060,.45,.5,.8,.35,.3,.9,.3,.25],[tc-.03]+L,[tc+.02]+L,[tc+.08]+G]
    H=[];Gs=[]
    for tc in(3.56,4.51):
        face,n,br,v=con(tc);h,q=hit(tc,A,face,n,br,ln(v),e=.45,nsig=.10,ssig=.35);H.append(h);Gs+=q
    Y=[]
    for i in range(N):
        w=A+i*DT
        for tc in(3.56,4.51):
            if tc-.25<w<tc+.14:Y.append('Y %d %.3f'%(i,pchip([(-.12,0),(-.06,8),(0,20),(.05,30),(.09,26),(.14,8)],w-tc)[0]))
    Q=write('top1',S,A,W,pl,H,Gs,ball=mkball.ball,extra=['FRZ 4']+Y)
    K=knots(Q,A,1/60.);a,b=int(round(A*60)),int(round(B*60));ends(K,first=C0[a:a+4],last=C0[b-1:b+3]);save('top1.s',K)
