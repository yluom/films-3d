"""All sounds are made here, nothing recorded. blender -b --factory-startup -P son.py -- out.wav"""
import numpy as np, sys, wave
SR=48000; D=8.4; N=int(SR*D); L=np.zeros(N); Rr=np.zeros(N); rng=np.random.default_rng(3); TAU=2*np.pi
def put(t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]*g; L[i:i+len(x)]+=x*np.sqrt((1-pan)/2)*1.2; Rr[i:i+len(x)]+=x*np.sqrt((1+pan)/2)*1.2
def T(d): return np.arange(int(d*SR))/SR
def sweep(f): return np.sin(TAU*np.cumsum(f)/SR)
def band(x,lo,hi):
    F=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F*(1/(1+(lo/np.maximum(q,1))**4))*(1/(1+(q/hi)**4)),len(x))
def env(t,a,d): return np.minimum(t/a,1)*np.exp(-t/d)
def note(f,d=.35): t=T(d*3); return (np.sin(TAU*f*t)+.35*np.sin(TAU*3.98*f*t)*np.exp(-t/.05))*env(t,.002,d*.5)   # marimba
def boing(f0,f1,d): t=T(d); f=f0+(f1-f0)*t/d+22*np.sin(TAU*19*t)*np.exp(-t/.2); return (sweep(f)+.3*sweep(2*f))*env(t,.004,d*.35)*np.minimum((d-t)/.02,1)
def thump(f=120,d=.16): t=T(d*3); return sweep(50+f*np.exp(-t/.03))*env(t,.001,d)
def noise(d,lo,hi): return band(rng.standard_normal(int(d*SR)),lo,hi)
def brass(f,d,vib=0):
    t=T(d); ff=f*(1+vib*np.sin(TAU*6*t)); p=np.cumsum(np.broadcast_to(ff,t.shape))/SR
    return sum(np.sin(TAU*k*p)/k**1.15 for k in range(1,11))*np.minimum(t/.02,1)*np.minimum((d-t)/.06,1)*.4
m=lambda n:440*2**((n-69)/12)
# sneaky tune while they wait, 0.3 s a step, silence on the deadpan look
for i,n in enumerate([60,None,64,None,67,64,60,None,59,None,62]):
    if n: put(.05+.3*i,note(m(n)),.16,-.2)
for i in range(11): put(.05+.3*i,note(m(36 if i%4<2 else 43),.25),.2)
# clock tick
for i in range(9): put(.1+.5*i,noise(.03,2500,7000)*np.exp(-T(.03)/.005),.5 if i<6 else .9,.1)
# hops of the 7
for i in range(3): put(.62+.26*i,boing(260+50*i,520+70*i,.24),.20,.6-.15*i); put(.62+.26*(i+1),thump(),.45,.5-.1*i)
# tap tap
for t in (1.72,1.94): put(t,note(880,.10),.35,.3); put(t,thump(300,.03),.4,.3)
# no no no: small grunts
for i in range(4): t=T(.10); put(2.32+.125*i,sweep(330-700*t+(i%2)*70)*np.sin(np.pi*t/.10)+.5*sweep(2*(330-700*t))*np.sin(np.pi*t/.1),.26,.15)
# cling: rubber squeak
t=T(.28); put(2.82,sweep(700+900*t/.28+60*np.sin(TAU*31*t))*np.sin(np.pi*t/.28),.15,.1); put(2.97,thump(200,.06),.5)
# deadpan: cricket, then the wind-up creak
for a in (3.46,3.66): t=T(.13); put(a,np.sin(TAU*4300*t)*(.5+.5*np.sign(np.sin(TAU*38*t)))*np.sin(np.pi*t/.13),.09,-.5)
t=T(.34); put(3.95,sweep(160+260*(t/.34)**2)*np.sin(np.pi*t/.34)**.5,.22,.4)
# bump, flight, clock hit
put(4.33,thump(220,.14),1.0,.2); put(4.33,noise(.12,300,3000)*np.exp(-T(.12)/.03),.9,.2)
t=T(.30); put(4.44,sweep(500+1900*(t/.30)),.20,.2); put(4.44,sweep(1000+3800*(t/.30)),.05,.2)
for f,g in ((523,.30),(1318,.22),(2093,.14),(3160,.08)): t=T(2.2); put(4.72,np.sin(TAU*f*t)*env(t,.001,.55),g)
put(4.72,thump(160,.10),.8); put(4.72,noise(.2,1500,9000)*np.exp(-T(.2)/.04),.5)
t=T(.7); put(4.80,sweep(1900-1500*(t/.7)**.8)*(1-t/.7),.10,.7)
# confetti cannons, fanfare, bells, cheer
for a,p in ((4.84,-.7),(4.93,.7)): put(a,noise(.5,120,5000)*np.exp(-T(.5)/.07),1.1,p); put(a,thump(140,.12),.6,p)
for a,ch,d in ((5.05,(60,64,67,72),.17),(5.25,(60,64,67,72),.17),(5.45,(65,69,72,77),.30),(5.80,(67,71,74,79),.30),(6.15,(60,64,67,72,76),.85)):
    for k,n in enumerate(ch): put(a,brass(m(n),d,.004),.11,-.4+.25*k)
    put(a,note(m(ch[0]-24),.5),.4); put(a,thump(100,.1),.45); put(a,noise(.12,5000,14000)*np.exp(-T(.12)/.03),.35,.3)
for i in range(26): put(5.0+.062*i,note(m(rng.choice([84,86,88,91,93,96])),.3),.045,rng.uniform(-.8,.8))
t=T(2.3); crowd=sum(band(rng.standard_normal(len(t)),c*.8,c*1.25)*(1+.4*np.sin(TAU*r*t+c)) for c,r in ((600,5),(1100,7),(1700,6)))
put(4.95,crowd*np.minimum(t/.12,1)*np.minimum((2.3-t)/1.3,1),.16)
# the 6 comes back (pop), and the sad party horn
t=T(.12); put(6.56,sweep(250+900*t/.12)*np.sin(np.pi*t/.12),.35,.4)
t=T(.72); f=392*np.where(t<.12,.9+.1*t/.12,1)*(1-.36*np.clip((t-.30)/.42,0,1)**1.4)*(1+.02*np.sin(TAU*27*t)); p=np.cumsum(f)/SR
put(7.35,(np.sign(np.sin(TAU*p))*.35+2*(p%1)-1)*np.minimum(t/.015,1)*np.minimum((.72-t)/.12,1)*(.8+.2*np.sin(TAU*27*t)),.26,.4)
X=np.stack([L,Rr],1)
# small room, soft limit
for d,g in ((.023,.16),(.041,.11),(.067,.07)): k=int(d*SR); X[k:]+=g*X[:-k][:,::-1]
X=np.tanh(1.15*X/np.percentile(abs(X),99.7)*.75)*.89; X[-2400:]*=np.linspace(1,0,2400)[:,None]
w=wave.open(sys.argv[-1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X*32767).astype('<i2').tobytes()); w.close()
