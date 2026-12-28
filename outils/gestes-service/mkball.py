import sim,math
sim.LEGS[0]=(-1.162,-.345,.105,(4,14,46),.74);sim.LEGS[4]=(1.10,-.68,.26,(0,60,-55),4.4)
SP=(-1.87,.22,-.50);TS=(-1.76,.437,-.53);S_=.58;L=.238
off=[(a-b)/S_ for a,b in zip(SP,TS)];off[1]+=.5*9.81*S_
def lift():
    u=.55
    for _ in range(30):
        k=off[1]*L/(30*u*u*(1-u)**2);u+=(k/L/L*u*(60+u*(120*u-180))+9.81)*L*L/(k*30)*.5
    return u,k
U,K=lift()
mj=lambda u:(lambda u:u*u*u*(10+u*(6*u-15)))(min(max(u,0),1))
def palm(w):
    f=1.62-U*L;d=.07*(mj((w-f+.26)/.34)-1)+.0025*math.sin(2.4*w)*(1-mj((w-.9)/.3));m=mj((w-f)/L)-mj(U)
    return [t+K*o/off[1]*m-((d+.035) if i==1 else 0) for i,(t,o) in enumerate(zip(TS,off))]
P,ev=sim.play(p=SP)
def ball(w):
    if w<2.2:
        u=max(w-1.62,0)/S_
        if u<=0:p=palm(w);p[1]+=.035;return p
        p=[a+(b-a)*u for a,b in zip(TS,SP)];p[1]+=.5*9.81*S_*S_*u*(1-u);return p
    return sim.at(P,w)
if __name__=='__main__':
    print(U,K,off)
    for e in ev[:16]:print('%.3f %s'%e[:2],['%.3f'%x for x in e[2]],'%.3f'%e[3])
    with open('ball1.log','w') as f:
        for i in range(1040):f.write('DT one %.6f %.7f %.7f %.7f\n'%(i/120,*ball(i/120)))
