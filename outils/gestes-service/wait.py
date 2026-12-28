from mk import *
C0=rd('v0/w1.c');CM=rd('one1.c');KH=1/30.;A,B=0.,10.8;N=int(round((B-A)/DT))+1
S=[sem(at(C0,i*DT,KH)) for i in range(N)];q0=at(CM,0.);E=sem(q0)
T={k:[(0,)+tuple(E[k])] for k in('hip','pel','chest','head')}
for n in 'RL':
    for c in('cl','u','f','w'):T[n+c]=[(0,)+tuple(E[n][c])]
over(S,A,T,{'*':(9.40,1.0,99,.1)})
fr,fl=E['fR'],E['fL']
pl=[[0,-1,8.62,-2.87,-.15],[0,9.06,9.74,-2.10,-.56],[0,10.12,99,fr[0],fr[2],fr[3]],[1,-1,8.14,-2.73,-.45],[1,8.54,9.16,-2.42,-.76],[1,9.62,99,fl[0],fl[2],fl[3]]]
def j(a,b,u):return a+(b-a)*mj(u)
b0=[(o['fR'][:],o['fL'][:]) for o in S];RA=b0[int(9.7/DT)][0];LA=b0[int(9.1/DT)][1]
for i,o in enumerate(S):
    u=i*DT
    if u>9.70:# last step of the back foot
        k=(u-9.74)/.38;o['fR']=[j(RA[0],fr[0],k),.045*math.sin(math.pi*min(max(k,0),1))**.6,j(RA[2],fr[2],k),j(RA[3],fr[3],k),j(o['fR'][4],0,(u-9.7)/.4),j(o['fR'][5],fr[5],(u-9.7)/.4)]
    if u>9.14:
        k=(u-9.16)/.46;o['fL']=[j(LA[0],fl[0],k),.055*math.sin(math.pi*min(max(k,0),1))**.6,j(LA[2],fl[2],k),j(LA[3],fl[3],k),j(o['fL'][4],0,(u-9.14)/.45),j(o['fL'][5],fl[5],(u-9.14)/.45)]
W=[[0,1,1.2,1.1,1,.8,1.2,1.2,.4],[7.8,1,1.2,1,1,.8,1.1,1.0,.4],[8.3,.8,1,.8,.9,.7,1,.8,.25],[10.1,.8,1,.8,.9,.7,1,.8,.25],[10.5,1.2,1.4,1,1.2,1,1.2,1.2,.5]]
U0=8.6;i0=int(round(U0/DT));k0=int(round(U0/KH))
Q=write('w1n',S[i0:],U0,W,pl,hold=99,hero=1,KH=KH,extra=['T0 %f'%(U0-2.3),'FRZ 4'])
K=knots(Q,U0,KH);ends(K,C0[k0:k0+4],[q0]*4);print(len(K));save('w1n.s',K)
