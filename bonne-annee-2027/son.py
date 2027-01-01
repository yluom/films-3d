"""Version 5's music and sounds, all made here from nothing: BPM 140, every blow of the film on a sixteenth note. blender -b --factory-startup -P son.py -- out.wav"""
import sys
exec(open('outils-son.py').read().split('# sneaky tune')[0].replace('D=8.4','D=8.6'))
S16=60/140/4; O=-.12; k_=lambda k:1.00+O+k*S16
HIT1,M1,U2,M2,U3,NET,HIT2,STOP,SET=(k_(k) for k in (0,8,16,20,24,26,36,40,44)); GO=HIT2+.10; R1=k_(39); N=len(L)
MUS=np.zeros((N,2)); DUCK=np.ones(N)
def add(bus,a,x,g=1.,pan=0.):
    i=int(a*SR); j0=max(-i,0); x=x[j0:]; i=max(i,0); x=x[:max(N-i,0)]; bus[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414; bus[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def band(x,lo,hi):
    X_=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X_/(1+(f/hi)**4)*(f/(f+lo)),len(x))
def saw(n,d,det=.006):
    t=T(d); return sum(2*((m(n)*(1+e)*t+.37*i)%1)-1 for i,e in enumerate((-det,0,det)))/3
def fade(x,a=.003,r=.02): t=np.arange(len(x))/SR; return x*np.minimum(t/a,1)*np.minimum((len(x)/SR-t)/r,1).clip(0)
def kick(k,g=1.):
    t=T(.28); a=k_(k); add(MUS,a,np.sin(TAU*(46*t+155/38*(1-np.exp(-38*t))))*np.exp(-t/.11)*np.minimum(t/.001,1),.95*g); add(MUS,a,noise(.012,2500,9000)*np.exp(-T(.012)/.003),.25*g)
    i=max(int(a*SR),0); q=np.arange(min(int(.20*SR),N-i))/SR; DUCK[i:i+len(q)]=np.minimum(DUCK[i:i+len(q)],.25+.75*(q/.20)**1.3)
def clap(k,g=1.):
    for d_ in (0,.011,.023): t=T(.16); add(MUS,k_(k)+d_,noise(.16,900,7000)*np.exp(-t/(.012 if d_<.02 else .055)),.34*g,.1)
def hat(k,g=1.,op=False): d_=.14 if op else .045; t=T(d_); add(MUS,k_(k),noise(d_,7000,16000)*np.exp(-t/(.05 if op else .012)),.20*g,-.2 if k%4 else .2)
TON=np.zeros((N,2))
def bass(k,n,d=.9,g=1.): x=fade(band(saw(n,S16*d,.004),25,900)+.7*np.sin(TAU*m(n)*T(S16*d))); add(TON,k_(k),x,.34*g)
def stab(k,ns,d,g=1.,hi=4200):
    for i,n in enumerate(ns): x=band(saw(n,d),150,hi)*np.exp(-T(d)/(d*.45)); add(TON,k_(k),fade(x),.115*g,(-.5,.5,-.25,.25,0)[i%5])
def pluck(k,n,g=1.,pan=0.): t=T(.30); add(TON,k_(k),(np.sin(TAU*m(n)*t)+.5*np.sin(TAU*2*m(n)*t)*np.exp(-t/.06)+.25*np.sin(TAU*5.01*m(n)*t)*np.exp(-t/.02))*np.exp(-t/.11)*np.minimum(t/.002,1),.24*g,pan)
Fm,Db,Ab,Eb=(53,60,65,68),(49,61,65,68),(56,60,63,68),(51,58,63,67)
# the intro holds back, the beat drops on our serve
for k in range(-8,0,2): hat(k,.8)
for k in (-4,-2,-1): clap(k,.35)
for i,k in enumerate((-8,-7,-5,-4,-2,-1)): pluck(k,(65,68,72,65,68,72)[i],.55,(-.3,.3)[i%2])
t=T(.84); add(MUS,k_(0)-.84,noise(.84,900,9000)*(t/.84)**3,.16)
for k in range(0,26):
    if k%4==0: kick(k)
    if k%8==4: clap(k)
    if k%2==0: hat(k,1,k%4==2)
    elif k>=8: hat(k,.45)
    if k%4: bass(k,(29,25,32)[min(k//8,2)]+(12 if k%8==7 else 0),.85)
for k in (22,23,24,25): clap(k,.25+.1*(k-22))
# each blow answers the other: ping up, pong down
for k,ns,g in ((0,Fm,1.),(8,Db,1.),(16,Ab,1.05),(20,Eb,1.05),(24,tuple(n+12 for n in Fm),1.1)): stab(k,ns,S16*3.4,g)
for k,n in ((3,72),(5,75),(6,77),(11,77),(13,75),(14,72),(18,80),(19,79),(22,82),(23,84)): pluck(k,n,.75,(-.35,.35)[k%2])
# the ball clips the net: the band stops, a clock, the air fills up, the snare runs
for k in (28,30,32): pluck(k,(84,82,80)[(k-28)//2],.55); hat(k,.7)
for i,k in enumerate([32,33,34,34.5,35,35.34,35.67]): clap(k,.16+.075*i)
d_=k_(36)-k_(27)-.03; t=T(d_); u=t/d_; add(MUS,k_(27),band(noise(d_,300,8000)*u**2.6,100,9000)*.9+.28*sweep(110*2**(2*u**1.5))*u**2,.36)
# the wish: everything back at once
for k in range(44,64):
    if k%4==0: kick(k)
    if k%8==0 and k>44 or k%8==4 and k>46: clap(k)
    hat(k,1 if k%2==0 else .5,k%4==2)
    if k%4: bass(k,(29,25,32,27,29)[(k-44)//4]+(12 if k%4==3 else 0),.85)
for k,ns in ((44,(53,60,65,68,77)),(47,(53,60,65,68)),(50,(49,61,65,68)),(52,(56,60,63,68,75)),(55,(56,60,63,68)),(58,(51,58,63,67)),(60,(51,58,63,67,75))): stab(k,ns,S16*2.8,1.1,5200)
for k,n in ((44,77),(46,80),(47,84),(49,82),(50,80),(52,82),(54,84),(55,87),(57,84),(58,82),(60,84),(61,87),(62,89)): pluck(k,n,1.0,(-.35,.35)[k%2])
kick(64,1.1); stab(64,(41,53,60,65,69,77),.86,1.5,5200); pluck(64,89,.9); t=T(.85); add(MUS,k_(64),noise(.85,5000,15000)*np.exp(-t/.25),.16)
MUS+=TON*DUCK[:,None]
# ---------- the match itself, on top
def tok(f=1150,d=.05): t=T(.25); return (np.sin(TAU*f*t)*np.exp(-t/d)+.6*np.sin(TAU*f*2.31*t)*np.exp(-t/(d*.5))+.5*np.sin(TAU*310*t)*np.exp(-t/.02))*np.minimum(t/.0006,1)
def sub(f0,f1,d): t=T(d*3); return sweep(f1+(f0-f1)*np.exp(-t/(d*.25)))*env(t,.002,d)
def crack(d,lo,hi): t=T(d*5); return noise(d*5,lo,hi)*np.minimum(t/.0008,1)*np.exp(-t/d)
def swish(a,d,g,pan): t=T(d); put(a-d,noise(d,700,5200)*(t/d)**3,g,pan)
for a,f,g,pan in ((HIT1,960,1.,.15),(M1,820,.8,.25),(U2,1040,1.2,.2),(M2,780,1.1,-.3),(U3,1100,1.25,-.15)): swish(a,.12,.4*g,pan); put(a,tok(f,.036),.95*g,pan); put(a,crack(.022,2000,11000),.6*g,pan); put(a,sub(200,75,.05),.5*g)
for k,g in ((.07/S16,.5),(4,.42),(12,.55),(18,.5),(22,.6),(32,.45)): put(k_(k),tok(1330,.028),g)
t=T(.20); put(NET,np.sin(TAU*(520*t+700*t*t))*np.exp(-t/.07),.35,.1); put(NET,crack(.012,3000,9000),.4,.1)     # the tape of the net
for a,f,pan in ((U2+.08,1800,.1),(U2+.24,2250,-.3),(NET+.30,1900,0),(NET+.55,2400,.2)): t=T(.09); put(a,sweep(f+500*np.sin(np.pi*t/.09))*np.sin(np.pi*t/.09)**2,.07,pan)
put(HIT2,crack(.016,1200,15000),1.9,.1); put(HIT2,tok(780,.045),1.7,.1); put(HIT2,sub(230,52,.085),1.9); put(HIT2+.006,crack(.055,300,2600),1.1,-.05)
d=STOP-GO; t=T(d); u=t/d; spin=.55+.45*np.cos(TAU*22*t); put(GO,(noise(d,500,6500)*.9+noise(d,140,700)*.7)*(.12+.88*u**2.2)*spin*np.minimum(t/.01,1),.95); put(GO,sweep(260+620*u**2)*u**2,.16)
put(R1,tok(1050,.040),1.35); put(R1,sub(160,60,.045),.9)
put(STOP,sub(150,40,.13),2.1); put(STOP,crack(.030,200,5000),1.3); put(STOP,tok(560,.07),.9)
d=SET-STOP; t=T(d); u=t/d; put(STOP+.03,noise(d,300,2600)*(.5+.5*np.cos(TAU*2.5*(1-u)**2.4))*np.minimum(t/.03,1)*(.4+.6*u),.24)
for i,a in enumerate((STOP+.02,STOP+.06)): t=T(.5); put(a,noise(.5,1500,12000)*np.exp(-t/.10),.28,(-.6,.6)[i])     # the confetti cannons
FX=np.stack([L,Rr],1)[:N]
for d_,g in ((.019,.10),(.037,.09),(.061,.07),(.097,.05)): k=int(d_*SR); FX[k:]+=g*FX[:-k][:,::-1]
X=FX/np.percentile(abs(FX),99.6)*.62+MUS/np.percentile(abs(MUS),99.6)*.62
X=np.tanh(1.15*X)*.80; X[-7200:]*=np.linspace(1,0,7200)[:,None]
w=wave.open(sys.argv[-1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X*32767).astype('<i2').tobytes()); w.close()
