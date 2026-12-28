# The ball in front of the body: moves a solved motion back from the ball, opens the trunk, re-aims the arm.
from mk import *;from arm import *
import devant
def move(S,A,D):
    for i,o in enumerate(S):d=pchip(D,A+i*DT);o['hip']=[o['hip'][0]+d[0],o['hip'][1]+d[1],o['hip'][2]+d[2]]
def turn(S,A,tc,dp,dc,sg=1,coil=9):
    for i,o in enumerate(S):
        t=A+i*DT-tc
        if -.25<t<.5:
            k=pchip([(-.22,0),(-.12,.25),(-.05,.75),(0,1),(.04,.95),(.12,.45),(.25,.3),(.45,0)],t)[0]
            o['pel']=[o['pel'][0]+dp*k]+list(o['pel'][1:]);j=pchip([(-.4,0),(-.2,1),(-.1,1),(-.02,0)],t)[0];o['chest']=[o['chest'][0]+dc*k-coil*j*sg]+list(o['chest'][1:])
CU,CF=un([.48,-.82,.26]),un([.46,-.74,.48])
def aim(S,A,tc,n,tip,u0,f0,back=.55,out=.12):
    i0=int(round((tc-A)/DT));o=copy.deepcopy(S[i0]);u,f,w=[list(o['R'][c]) for c in 'ufw']
    p=add(mkball.ball(tc),mul(un(n),-.0336))
    # reach works on the open world: no mirror needed, the frames are the player's own
    r=reach(o,p,n,tip,u0,f0);print('contact err %.3f flex %.0f'%(r['err'],r['el']),'u',[round(x,2) for x in r['u']],'f',[round(x,2) for x in r['f']],'w',[round(x) for x in r['w']],'tip',[round(x,2) for x in r['tip']],'n',[round(x,2) for x in r['n']])
    du,df,dw=sub(r['u'],u),sub(r['f'],f),sub(r['w'],w)
    for i,q in enumerate(S):
        t=A+i*DT-tc
        if -.4<t<.3:
            k=pchip([(-.15,0),(-.06,.45),(0,1),(.04,.7),(.14,0)],t)[0];b=pchip([(-.46,0),(-.26,1),(-.10,1),(-.045,.6),(0,0)],t)[0]
            R_=q['R'];mix=lambda a,d,c:un(add(mul(add(a,mul(d,k)),1-b),mul(c,b)));R_['u']=mix(R_['u'],du,CU);R_['f']=mix(R_['f'],df,CF);R_['w']=add(R_['w'],mul(dw,k))
