# Readable pose numbers <-> the 45 channels. Directions in the chest frame are (right, up, front).
import math
D=math.degrees;R=math.radians
def sub(a,b):return [x-y for x,y in zip(a,b)]
def add(a,b):return [x+y for x,y in zip(a,b)]
def mul(a,k):return [x*k for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def ln(a):return math.sqrt(dot(a,a))
def un(a):l=max(ln(a),1e-9);return [x/l for x in a]
def cr(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
# frames are lists of the three axes x,y,z
def qf(q):
    n=1/math.sqrt(sum(c*c for c in q));w,x,y,z=[c*n for c in q]
    return [[1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)],[2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)],[2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)]]
def fq(F):
    (a,b,c),(d,e,f),(g,h,i)=F;tr=a+e+i
    if tr>0:s=2*math.sqrt(tr+1);return [.25*s,(f-h)/s,(g-c)/s,(b-d)/s]
    if a>e and a>i:s=2*math.sqrt(1+a-e-i);return [(f-h)/s,.25*s,(d+b)/s,(g+c)/s]
    if e>i:s=2*math.sqrt(1+e-a-i);return [(g-c)/s,(d+b)/s,.25*s,(h+f)/s]
    s=2*math.sqrt(1+i-a-e);return [(b-d)/s,(g+c)/s,(h+f)/s,.25*s]
def ap(F,p):return [sum(F[k][i]*p[k] for k in range(3)) for i in range(3)]
def lo(F,d):return [dot(F[k],d) for k in range(3)]
def rel(A,B):return [lo(A,B[k]) for k in range(3)]
def com(A,B):return [ap(A,B[k]) for k in range(3)]
def rv(r):
    a=ln(r)
    if a<1e-9:return qf([1,0,0,0])
    return qf([math.cos(a/2)]+mul(r,math.sin(a/2)/a))
def lg(F):
    q=fq(F)
    if q[0]<0:q=[-c for c in q]
    s=ln(q[1:]);a=2*math.atan2(s,q[0]);return mul(q[1:],2 if s<1e-9 else a/s)
def turned(a,b,p):
    k=cr(a,b);c=max(dot(a,b),-.98);return add(add(mul(p,c),cr(k,p)),mul(k,dot(k,p)/(1+c)))
# trunk frame from yaw (0 faces +x, positive turns to the right hand, +z), forward lean, lean to the right
def tf(yaw,lean,side):
    y=R(yaw);h=[math.cos(y),0,math.sin(y)];r=[-math.sin(y),0,math.cos(y)]
    up=un([math.sin(R(lean))*h[0]+math.sin(R(side))*r[0],math.sqrt(max(1-math.sin(R(lean))**2-math.sin(R(side))**2,.01)),math.sin(R(lean))*h[2]+math.sin(R(side))*r[2]])
    z=un(sub(h,mul(up,dot(h,up))));return [cr(up,z),up,z]
def ft(F):# back to yaw, lean, side
    x,u,z=F;yaw=math.atan2(z[2],z[0])
    for _ in range(12):# the yaw whose tf has the same front
        y=yaw;h=[math.cos(y),0,math.sin(y)];r=[-math.sin(y),0,math.cos(y)];p=un(sub(h,mul(u,dot(h,u))));e=dot(cr(p,z),u);yaw-=e
    h=[math.cos(yaw),0,math.sin(yaw)];r=[-math.sin(yaw),0,math.cos(yaw)]
    return D(yaw),D(math.asin(max(-1,min(1,dot(u,h))))),D(math.asin(max(-1,min(1,dot(u,r)))))
def rd(fn):return [list(map(float,l.split())) for l in open(fn) if l.strip()]
def at(C,t,KH=1/60):
    u=t/KH;k=min(max(int(math.floor(u+1e-9)),0),len(C)-4);f=min(u-k,1);w=[(1-f)**3/6,(3*f**3-6*f*f+4)/6,(-3*f**3+3*f*f+3*f+1)/6,f**3/6]
    return [sum(w[a]*C[k+a][i] for a in range(4)) for i in range(45)]
def sem(q):
    P=qf(q[3:7]);C=com(P,rv(q[7:10]));H=com(C,rv(q[10:13]));o=dict(hip=q[0:3],pel=ft(P),chest=ft(C),head=ft(H))
    for k,n in((0,'R'),(1,'L')):
        a=q[13+10*k:23+10*k];U=qf(a[2:6]);u=U[1];f=add(mul(U[1],math.cos(a[6])),mul(U[2],math.sin(a[6])))
        o[n]=dict(cl=(D(a[0]),D(a[1])),u=[-u[0],u[1],u[2]],f=[-f[0],f[1],f[2]],el=D(a[6]),w=(D(a[7]),D(a[8]),D(a[9])))
        b=q[33+6*k:39+6*k];o['f'+n]=b[:3]+[D(b[3]),D(b[4]),D(b[5])]
    return o
def unsem(o,prev=None):
    P=tf(*o['pel']);C=tf(*o['chest']);H=tf(*o['head']);q=list(o['hip'])+fq(P)+lg(rel(P,C))+lg(rel(C,H))
    for n in 'RL':
        a=o[n];u=un([-a['u'][0]]+list(a['u'][1:]));f=un([-a['f'][0]]+list(a['f'][1:]));e=math.acos(max(-1,min(1,dot(u,f))))
        z=un(sub(f,mul(u,dot(f,u))));U=[cr(u,z),u,z];q+=[R(a['cl'][0]),R(a['cl'][1])]+fq(U)+[e,R(a['w'][0]),R(a['w'][1]),R(a['w'][2])]
    for n in 'RL':b=o['f'+n];q+=list(b[:3])+[R(b[3]),R(b[4]),R(b[5])]
    if prev:
        for s in(3,15,25):
            if sum(x*y for x,y in zip(q[s:s+4],prev[s:s+4]))<0:q[s:s+4]=[-c for c in q[s:s+4]]
        for g in(36,42,22,32):q[g]+=round((prev[g]-q[g])/(2*math.pi))*2*math.pi
    return q
def show(o):
    v=lambda x,p=0:','.join('%.*f'%(p,c) for c in x)
    return 'hip %s pel %s chest %s head %s | R cl %s u %s f %s el %.0f w %s | L cl %s u %s f %s el %.0f w %s | fR %s fL %s'%(v(o['hip'],2),v(o['pel']),v(o['chest']),v(o['head']),v(o['R']['cl']),v(o['R']['u'],2),v(o['R']['f'],2),o['R']['el'],v(o['R']['w']),v(o['L']['cl']),v(o['L']['u'],2),v(o['L']['f'],2),o['L']['el'],v(o['L']['w']),v(o['fR'],2),v(o['fL'],2))
if __name__=='__main__':
    import sys
    C=rd(sys.argv[1]);KH=1/30 if '/w' in sys.argv[1] else 1/60
    for t in map(float,sys.argv[2].split(',')):
        q=at(C,t,KH);o=sem(q);e=max(abs(a-b) for a,b in zip(unsem(o,q),q));print('%.2f %s  err %.1e'%(t,show(o),e))
