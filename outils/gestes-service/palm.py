# ball path of the wait: the palm point of the solved motion, as B-spline knots at 15/s
import subprocess,re,sys
from mk import *
subprocess.run('bash dump.sh',shell=True,env={'D':'new','PATH':'/bin:/usr/bin'})
m=re.search(r'PALMIS (\S+) (\S+) (\S+) bone (\d+)',open('w1n.log').read());pt=[float(m[i]) for i in(1,2,3)];b=int(m[4])
P=[];k=0
for l in open('new/w1.dat'):
    f=l.split()
    if f[0]=='DT':k=0
    elif f[0]=='DB':
        if k==b:
            v=list(map(float,f[1:]));o,y,z=v[:3],v[3:6],v[6:9];x=cr(y,z);P.append([o[i]+x[i]*pt[0]+y[i]*pt[1]+z[i]*pt[2] for i in range(3)])
        k+=1
HOLD=[-1.7450,0.3055,-0.5341];d=sub(HOLD,P[-1]);print('end off by mm',[round(c*1000,1) for c in d],len(P))
for i,p in enumerate(P):P[i]=add(p,mul(d,mj((i/120-10)/.8)))
C=knots(P,0,1/30.)
while len(C)<328:C.append(C[-1])
e=0
for i,p in enumerate(P):
    u=i/4.;k=min(int(u),len(C)-4);f=u-k;w=[(1-f)**3/6,(3*f**3-6*f*f+4)/6,(-3*f**3+3*f*f+3*f+1)/6,f**3/6];e=max(e,ln(sub(p,[sum(w[a]*C[k+a][c] for a in range(4)) for c in range(3)])))
print('spline error mm %.2f'%(e*1000))
s='/// The ball on the open hand during the wait: 30 knots a second.\npriv const WAIT_BALL: [[f32; 3]; %d] = ['%len(C)+', '.join('['+', '.join(('%.4f'%v)+('f32' if i==0 and c==0 else '') for c,v in enumerate(r))+']' for i,r in enumerate(C))+']\n'
f=sys.argv[1]+'/poses.blood';t=open(f).read()
t=re.sub(r'/// The ball on the open hand during the wait.*?\n.*?\n\n?','',t);t=t.replace('/// The visitor, ready.\n',s+'\n/// The visitor, ready.\n',1);open(f,'w').write(t)
