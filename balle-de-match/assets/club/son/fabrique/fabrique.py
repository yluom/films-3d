# Builds the sounds added for version 2 of the cartoon, from recordings already in assets/club/son, from the same
# recording of the score, and from plain synthesis (noise, sines). Nothing is downloaded.
# usage: python3 fabrique.py [name ...]      (needs numpy, ffmpeg and rubberband; Blender's python has numpy)
import numpy as np, os, sys, wave, subprocess, tempfile
from mesure import SR, load, hp, lp, db
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
SCORE=os.path.abspath(HERE+'/../../../../../son/musiques/uprising.mp3')
BALLAST=os.path.abspath(HERE+'/../../../../../son/sfx/ballast.wav')
tapes={}
def tape(n):
    if n not in tapes: tapes[n]=load(OUT+'/'+n+'.wav')
    return tapes[n]
R=np.random.default_rng(7)
def buf(s): return np.zeros((int(round(s*SR)),2))
def curve(k,n):
    if np.isscalar(k): return np.full(n,float(k))
    k=np.array(k,float); return np.interp(np.arange(n)/SR,k[:,0],k[:,1])
def noise(s): return R.standard_normal((int(round(s*SR)),2))*0.3
def read(x,skip,long,speed=1.0,rev=False):
    n=int(round(long*SR)); p=np.cumsum(curve(speed,n))-curve(speed,n)[0]+skip*SR
    if rev: p=p[::-1]
    k=np.clip(p.astype(int),1,len(x)-3); f=(p-k)[:,None]; ok=((p>=0)&(p<len(x)-3))[:,None]
    a,b,c,d=x[k-1],x[k],x[k+1],x[k+2]
    return ok*(b+0.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))))
def env(x,up=.004,down=.05,g=1.0,pan=0.0):
    n=len(x); t=np.arange(n)/SR; a=np.clip(t/up,0,1); z=np.clip((n/SR-t)/down,0,1); s=lambda u:u*u*(3-2*u)
    e=s(a)*s(z)*curve(g,n); p=curve(pan,n)
    return x*e[:,None]*np.stack([np.sqrt(np.clip(1-p,0,1)),np.sqrt(np.clip(1+p,0,1))],1)
def add(o,x,at):
    i=int(round(at*SR)); j=max(-i,0); n=min(len(x),len(o)-i); 
    if n>j: o[i+j:i+n]+=x[j:n]
def shape(x,mask):
    """time-varying filter: mask(t [s], f [Hz]) -> gain, both broadcast"""
    W=1024; H=256; w=np.sqrt(np.hanning(W+1)[:W]); n=len(x); y=np.zeros((n+2*W,2)); z=np.vstack([np.zeros((W,2)),x,np.zeros((W,2))])
    f=np.fft.rfftfreq(W,1/SR)
    for i in range(0,n+W,H):
        s=z[i:i+W]
        if len(s)<W: break
        y[i:i+W]+=np.fft.irfft(np.fft.rfft(s*w[:,None],axis=0)*mask((i-W/2)/SR,f)[:,None],W,axis=0)*w[:,None]
    return y[W:W+n]/2
def bump(f,c,q): return np.exp(-0.5*(np.log2(np.maximum(f,1)/c)*q)**2)
def band(x,a,b): return lp(lp(hp(hp(x,a),a),b),b)
def ping(hz,long,g=1.0,pan=0.0,parts=((1,1),),up=.0006):
    t=np.arange(int(round(long*SR)))/SR; hz=curve(hz,len(t)); ph=2*np.pi*np.cumsum(hz)/SR; x=np.zeros(len(t))
    for r,a in parts: x+=a*np.sin(r*ph)*np.exp(-t*6.9/long*np.sqrt(r))
    x*=np.clip(t/up,0,1); return env(np.stack([x,x],1),up,min(.02,long/4),g,pan)
def room(x,long,decay,g,seed=3,f0=300,f1=7000):
    r=np.random.default_rng(seed); n=int(round(long*SR)); t=np.arange(n)/SR; h=r.standard_normal((n,2))*np.exp(-t*6.9/decay)[:,None]*np.clip((t-.012)/.02,0,1)[:,None]
    h=band(h,f0,f1); h/=np.sqrt((h**2).sum(0)); N=1<<int(np.ceil(np.log2(len(x)+n)))
    return x+g*np.fft.irfft(np.fft.rfft(x,N,axis=0)*np.fft.rfft(h,N,axis=0),N,axis=0)[:len(x)]
def save(name,x,peak=.8,tail=.004):
    n=int(tail*SR); x=x.copy(); x[-n:]*=np.linspace(1,0,n)[:,None]
    x=x/np.abs(x).max()*peak
    d=(np.clip(x,-1,1)*32767).round().astype('<i2')
    with wave.open(OUT+'/'+name+'.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
    print(f"{name}: {len(x)/SR:.2f} s, rms {db((x**2).mean()):.1f} dB, above 300 Hz {db((hp(hp(x,300),300)**2).mean()):.1f} dB")
made={}
def make(f): made[f.__name__.replace('_','-')]=f; return f

# ---- The score. Its pulse is one second; played 1.1111 times faster its triplets fall every 0.3 s, so 0.6 is two of them.
# Time is squeezed, the key stays: the bar at 13.2 plays the same chord at its own speed, and a raised pitch would sag there.
def raw(at,long):
    x=subprocess.run(['ffmpeg','-v','error','-ss',str(at),'-t',str(long),'-i',SCORE,'-af','aresample=48000','-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(x,np.float32).reshape(-1,2).astype(float)
def cut(at,long): # `at` is the attack in the recording: it lies 0.100 s into the clip. Squeezed by Rubber Band's fine engine (R3).
    lead=.9; k=1/.9 # a run-up before the clip, so the engine is settled when the attack comes
    x=raw(at-(lead+.1)*k,(long+lead+.6)*k)*.7
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','2','-ar','48000','-i','-','-c:a','pcm_f32le',d+'/a.wav'],input=x.astype(np.float32).tobytes(),check=True)
        subprocess.run(['/opt/homebrew/bin/rubberband','-q','-3','--centre-focus','-t','0.9','-p','0',d+'/a.wav',d+'/b.wav'],check=True); y=load(d+'/b.wav')/.7
    i=int(round(lead*SR)); return y[i:i+int(round(long*SR))]
def front(x): return np.tanh(1.1*(x+.9*band(x,650,4800))) # the brass steps forward: a telephone has nothing else to play
@make
def m_coup(): save('m-coup',front(cut(132.986,3.2)),.96)
@make
def m_show(): save('m-show',front(cut(156.982,2.6)),.96)
@make
def m_table(): save('m-table',front(cut(138.982,2.6)),.96)
@make
def m_montee(): save('m-montee',front(cut(162.982,2.6)),.96)

@make
def m_echange(): # the rally at its own speed: 5.27 s before the winner it is already there
    x=subprocess.run(['ffmpeg','-v','error','-ss','115.70','-t','7.8','-i',SCORE,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    save('m-echange',np.frombuffer(x,np.float32).reshape(-1,2).astype(float),.96)

@make
def m_fin(): # the last bars at their own speed; the final chord is 1.07 s in, and rings out by itself
    x=subprocess.run(['ffmpeg','-v','error','-ss','194.90','-t','6.0','-i',SCORE,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    save('m-fin',front(np.frombuffer(x,np.float32).reshape(-1,2).astype(float)),.96)

# ---- The sign.
@make
def gresillement(): # a sodium lamp that struggles: ballast, and the arc that strikes a hundred times a second
    n=int(round(4*SR)); t=np.arange(n)/SR; ph=(t*100)%1.0
    arc=np.exp(-ph/.10)*(0.75+0.25*np.sin(2*np.pi*7.3*t))*(1+.35*np.repeat(R.standard_normal(n//480+1),480)[:n])
    x=noise(4)*arc[:,None]; x=band(x,900,6500)*1.6
    s=np.zeros(n)
    for h in range(3,34): s+=np.sin(2*np.pi*100*h*t+h*h*.7)/h**.55*(1.0 if h%2 else .7)
    s=np.tanh(.5*s)*.22; s=np.stack([s,np.roll(s,29)],1)
    b=load(BALLAST) if os.path.exists(BALLAST) else tape('ronflement'); b=np.resize(b,(n,2)); b=b/np.sqrt((b**2).mean())*.10
    o=x+band(s,250,5000)*.8+b
    for _ in range(46): add(o,env(noise(.004),.0003,.003,R.uniform(.2,.8),R.uniform(-.6,.6)),R.uniform(0,3.95))
    save('gresillement',o)
@make
def pop(): # the tube lets go: a dry snap, a spark that falls, a little glass
    o=buf(.7)
    add(o,env(hp(noise(.03),700),.0002,.028,2.6),0)
    add(o,env(read(tape('disjoncteur'),.005,.2,1.35),.0004,.1,1.5),0)
    add(o,ping([[0,620],[.05,170],[.2,110]],.20,1.0),0)
    z=noise(.36); add(o,env(shape(z,lambda t,f:bump(f,5200*np.exp(-max(t,0)/.16)+900,1.6)),.001,.30,[[0,1.5],[.05,.7],[.36,.0]]),.004)
    for hz,a,p in ((3150,.20,.3),(4720,.13,-.2),(6900,.07,.4)): add(o,ping(hz,.42,a,p),.003)
    save('pop',o,.9)

# ---- The dark.
@make
def bille(): # a ball nobody sees: it bounces, closer and closer, and rolls away
    o=buf(2.2); src=tape('table'); dry=tape('sec'); t,step,g,i=0.02,.36,1.0,0
    while step>.022 and t<1.7:
        k=(i*3)%5; p=-.7+1.1*t/1.7
        add(o,env(read(src,.25*k,.10,1.0+.02*(i%3)),.0004,.06,g,p),t); add(o,env(read(dry,.25*k,.08,.9),.0004,.05,.5*g,p),t)
        t+=step; step*=.79; g*=.86; i+=1
    long=2.18-t; n=int(round(long*SR)); u=np.arange(n)/SR
    wob=(.55+.45*np.sin(2*np.pi*np.cumsum(np.linspace(17,9,n))/SR))
    r=shape(noise(long),lambda q,f:bump(f,2100-500*max(q,0),1.7)+.5*bump(f,5200,2.2))
    add(o,env(r*wob[:,None],.10,.35,.13,[[0,-.7+1.1*t/1.7],[long,.75]]),t-.02)
    save('bille',room(o,.8,.9,.30))
@make
def souffle_nez(): # a breath in, a breath out: air only. In from 0 to 0.55, out from 0.80 to 1.60
    a=shape(noise(.55),lambda t,f:bump(f,1500+900*max(t,0)/.55,1.5)+.55*bump(f,4200,2.0)+.15*bump(f,650,2))
    b=shape(noise(.85),lambda t,f:bump(f,1050-300*max(t,0)/.85,1.5)+.35*bump(f,2700,1.8))
    o=buf(1.7); add(o,env(a,.28,.10,1.0),0); add(o,env(b,.09,.62,1.05),.80); save('souffle-nez',o)
def thump(hz,g):
    n=int(round(.26*SR)); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(hz*(1+1.3*np.exp(-t/.018)))/SR
    x=np.tanh(3.2*np.sin(ph)*np.exp(-t/.055))*np.clip(t/.002,0,1)*np.exp(-t/.09); x=np.stack([x,x],1)
    k=env(band(noise(.06),260,900),.001,.055,5.0); y=.40*x; y[:len(k)]+=k; y+=1.7*env(band(np.tanh(3*x),300,1400),.001,.16); return g*env(y,.0005,.06)
@make
def coeur_clair(): # one heartbeat that a telephone can play: the recorded one, with a knock on its skin. Second beat at 0.20
    o=buf(.75); add(o,env(read(tape('coeur'),.49,.62,1.1),.002,.2,.55),0); add(o,thump(72,.62),.012); add(o,thump(84,.45),.205); save('coeur-clair',o)
@make
def cligne(): # six pairs of eyes, one every 0.25 s: two tiny ping-pong clicks for each pair (the recorded ball), each with a plucked drop in it
    o=buf(1.75); parts=((1,1),(2.76,.32),(5.4,.12)); src=tape('table'); dry=tape('sec')
    for i,hz in enumerate((784,1046.5,932.3,1174.7,1396.9,1568)): # G C Bb D F G: the key of the score
        at=.25*i; p=(-.7,.6,-.25,.8,-.5,.2)[i]
        for q,(d,r,g) in enumerate(((0,1.0,1.0),(.055,1.26,.78))):
            k=(2*i+q)%5; sp=1.55+.06*i+.18*q
            add(o,env(hp(read(src,.25*k,.07,sp),350),.0003,.045,1.5*g,p),at+d-.002/sp); add(o,env(read(dry,.25*k,.05,1.2*sp),.0003,.035,.5*g,p),at+d-.002/sp)
            add(o,ping([[0,hz*r*.80],[.018,hz*r],[.2,hz*r]],.13,.42*g,p,parts),at+d)
    save('cligne',room(o,.5,.5,.20,11,500,8000))
@make
def clignes(): # all the others at once: a patter of the same small balls that thickens and stops dead. 0.30 s
    o=buf(.32); src=tape('table'); dry=tape('sec')
    for i in range(34):
        u=np.sqrt((i+.5)/34); at=.27*u+R.uniform(0,.006); hz=R.choice([1174.7,1396.9,1568,1864.7,2093,2349.3,2793.8]); p=R.uniform(-.95,.95); g=.35+.45*u; sp=R.uniform(1.5,2.3)
        add(o,env(hp(read(src,.25*(i%5),.05,sp),400),.0003,.035,1.3*g,p),at-.002/sp)
        add(o,ping([[0,hz*.8],[.012,hz],[.1,hz]],.06,.30*g,p,((1,1),(2.76,.3))),at)
    save('clignes',env(o,.001,.012))

# ---- The light.
@make
def bascule(): # the whole hall switches: the main contactor, then the relays of every row, and the panels ring
    o=buf(1.9); c=tape('contacteur'); d=tape('disjoncteur')
    for i in range(4): add(o,env(read(c,i,.9,1.0+.12*i),.0004,.4,.9,.35*(i-1.5)),.002*i)
    for i in range(4): add(o,env(read(d,.5*i,.4,(.85,1.1,1.0,1.2)[i]),.0003,.2,1.5,.3*(1.5-i)),.001*i)
    at=.075; i=0
    while at<.95: # rows, from the lens to the end of the hall
        s=.92+.05*(i%5); g=2.6*np.exp(-at/.70); p=.75*np.sin(2.4*i)
        add(o,env(read(d,.5*((i*3)%4),.22,1.25*s),.0003,.12,1.2*g,p),at); add(o,env(hp(read(c,i%4,.3,1.6*s),350),.0004,.2,1.5*g,p),at)
        at+=.075; i+=1
    for hz,a in ((587.3,.26),(784,.22),(1174.7,.24),(1568,.16),(2349.3,.13),(3136,.07)): # D and G, the first chord
        for e in (-1,1): add(o,ping(hz*(1+.0016*e),1.8,a,.7*e,((1,1),(2.003,.25)),.004),0)
    z=shape(noise(.6),lambda t,f:bump(f,3200*np.exp(-max(t,0)/.5)+300,1.0)); add(o,env(z,.0008,.55,[[0,1.6],[.06,.8],[.6,.1]]),0)
    save('bascule',lp(lp(np.tanh(1.3*o),8500),8500),.95) # an AAC encoder overshoots on dense highs
@make
def stupeur(): # the crowd draws its breath, then lets it out: attack at 0, the "ah" from 0.10
    o=buf(1.5); r=tape('clameur')
    a=shape(read(r,3.6,.34,1.25),lambda t,f:1.0*bump(f,2600+3200*min(max(t,0)/.3,1),1.3)+.2*bump(f,1000,1.5)); add(o,env(a,.012,.14,[[0,.7],[.2,1.5],[.34,.6]]),0)
    v=read(tape('oh'),.55,1.25,[[0,.98],[.25,1.22],[1.2,1.05]]); add(o,env(v,.09,.7,1.15),.15)
    v=read(tape('oh'),.10,1.1,[[0,1.32],[1.1,1.18]]); add(o,env(v,.07,.6,.55,.3),.17)
    save('stupeur',o)
@make
def whoa(): # the hall in the face of the hero: the "ooh" rises and falls, with the air of the light under it. 0.95 s
    o=buf(1.15); v=read(tape('oh'),.62,1.1,[[0,.86],[.30,1.16],[.62,1.05],[1.1,.80]]); v=shape(v,lambda t,f:.35+1.0*bump(f,560+500*np.exp(-((t-.36)/.2)**2),1.2)+.5*bump(f,2300,1.6))
    add(o,env(v,.10,.5,1.0,-.15),0); w=read(tape('oh'),.3,1.0,[[0,1.05],[.3,1.42],[1,1.05]]); add(o,env(w,.14,.5,.5,.45),.04)
    add(o,env(read(tape('souffle-fort'),.1,1.0,[[0,1.6],[.4,.9],[1,.6]]),.03,.6,.45),0); save('whoa',o)

# ---- The serve.
@make
def paume(): # the ball in the open hand: two soft pats and a small roll
    o=buf(.6)
    for at,g in ((0,1.0),(.155,.6),(.245,.35)):
        add(o,env(lp(read(tape('sec'),.25,.09,.62),2600),.0008,.06,3.0*g),at); add(o,env(band(noise(.05),350,1500),.001,.045,.35*g),at)
    save('paume',o)

# ---- The light of the match.
@make
def filament(): # a lamp cools: a grain of struck metal, very high, and one or two more that follow. Seven takes, one every 0.30 s
    o=buf(2.1); m=tape('metal')
    for i in range(7):
        q=buf(.28)
        for j,(d,g) in enumerate(((0,1.0),(.045+.006*i,.45),(.115-.007*i,.22))):
            if j==2 and i%2: continue
            sp=3.6+.35*((3*i)%7)+.5*j; add(q,env(hp(hp(read(m,.001,.06,sp),2400),2400),.0004,.05,g,.12*(-1)**j),d)
            add(q,ping(3300*sp/3.6*(1+.07*j),.075,.05*g,0,((1,1),(1.53,.6),(2.31,.3))),d)
        add(o,q/np.abs(hp(q,4000)).max(),.30*i)
    save('filament',lp(o,9500),.6)
@make
def coupure(): # the light is sucked out of the hall: a big switch, then every ballast runs down, tone and flutter together. 0.62 s
    L=.62; o=buf(L); n=len(o); t=np.arange(n)/SR; u=t/L
    add(o,env(read(tape('contacteur'),2.0,.5,.95),.0004,.3,.75),0); add(o,env(read(tape('disjoncteur'),.005,.3,.9),.0003,.2,.8),0)
    f=620*2**(-3.6*np.clip(t/.46,0,1)**.8); ph=2*np.pi*np.cumsum(f)/SR; s=np.zeros(n)
    for h,a in ((1,1),(2,.75),(3,.6),(4,.42),(6,.30),(8,.2),(11,.12)): s+=a*np.sin(h*ph+.6*h)*np.clip((8000-h*f)/3000,0,1)
    flut=.6+.4*np.sign(np.sin(2*np.pi*np.cumsum(46-34*u)/SR)); flut=np.convolve(flut,np.ones(96)/96,'same')
    s=np.tanh(.9*s)*flut*np.exp(-t/.26); o+=env(np.stack([s,np.roll(s,41)],1),.006,.10,.62)
    a=read(tape('souffle-fort'),.35,L,[[0,2.0],[.5,.45],[L,.4]]); add(o,env(shape(a,lambda q,g:bump(g,250+3800*np.exp(-max(q,0)/.13),1.0)),.004,.25,1.0),0)
    save('coupure',lp(np.tanh(1.1*o),8500),.9)
@make
def retour(): # and thrown back: the relays of `bascule`, all within a tenth of a second, its chord, and bright air that spreads. 0.95 s
    o=buf(1.0); c=tape('contacteur'); d=tape('disjoncteur')
    for i in range(2): add(o,env(read(c,i,.5,1.15+.15*i),.0004,.3,.8,.5*(2*i-1)),0)
    for i in range(7): add(o,env(read(d,(.005,.502)[i%2],.16,1.2+.07*i),.0003,.1,1.7*.86**i,.8*np.sin(2.4*i)),.018*i)
    for hz,a in ((587.3,.20),(932.3,.18),(1174.7,.22),(1864.7,.16),(2349.3,.12)):
        for e in (-1,1): add(o,ping(hz*(1+.0016*e),.9,a,.7*e,((1,1),(2.003,.25)),.002),0)
    add(o,env(shape(noise(.8),lambda t,f:bump(f,2300+3000*np.exp(-max(t,0)/.2),.9)),.002,.65,[[0,1.5],[.07,.8],[.8,.05]]),0)
    save('retour',lp(lp(np.tanh(1.2*o),8500),8500),.95)
@make
def declic(): # "Ça brille !": the big switch again, close: contactor, four relays, a bright open chord, air. 1.5 s
    o=buf(1.6); c=tape('contacteur'); d=tape('disjoncteur')
    for i in range(2): add(o,env(read(c,i,.7,1.05+.2*i),.0004,.4,1.0,.4*(2*i-1)),0)
    for i in range(5): add(o,env(read(d,(.005,.502)[i%2],.2,1.05+.08*i),.0003,.12,2.0*.74**i,(0,.4,-.5,.6,-.3)[i]),.045*i)
    for hz,a in ((784,.24),(1174.7,.26),(1568,.24),(2349.3,.20),(3136,.12)): # G and D: the last chord
        for e in (-1,1): add(o,ping(hz*(1+.0016*e),1.5,a,.7*e,((1,1),(2.003,.25)),.002),0)
    add(o,env(shape(read(tape('souffle-fort'),.35,.8,1.6),lambda t,f:bump(f,2500+2500*np.exp(-max(t,0)/.2),1.0)),.002,.6,[[0,1.6],[.08,.9],[.8,.05]]),0)
    save('declic',lp(lp(np.tanh(1.3*o),8500),8500),.95)

# ---- The rally.
@make
def plongeon(): # the camera dives through the hall and is caught by the slow motion. 1.5 s, brakes at 1.05
    o=buf(1.6); a=read(tape('souffle-long'),.2,1.55,[[0,.7],[.45,1.9],[.95,1.5],[1.1,.45],[1.5,.25]])
    add(o,env(shape(a,lambda t,f:bump(f,350+2600*np.exp(-((t-.55)/.32)**2),.8)),.25,.45,[[0,.4],[.55,1.5],[1.05,.8],[1.5,.2]],[[0,.7],[.6,-.4],[1.5,-.2]]),0)
    b=read(tape('passe'),.35,1.1,[[0,1.0],[.6,1.1],[1.1,.5]]); add(o,env(hp(b,120),.10,.4,.6,[[0,.6],[.6,-.5]]),.12)
    save('plongeon',o)
@make
def toupie(): # the ball alone, spinning: blades of air that turn round the ears over a thin singing note. 1.0 s
    n=int(round(1.05*SR)); t=np.arange(n)/SR; ph=np.cumsum(np.interp(t,[0,.15,.8,1.05],[21,15,12.5,17]))/SR
    x=shape(noise(1.05),lambda q,f:bump(f,1250,1.5)+.55*bump(f,3300,1.9)); chop=(.5+.5*np.cos(2*np.pi*ph))**2.2
    x*=(.10+.9*chop)[:,None]; p=.8*np.sin(np.pi*ph); x*=np.stack([np.sqrt(1-p),np.sqrt(1+p)],1)
    s=sum(a*np.sin(2*np.pi*np.cumsum(h*(1+.012*np.sin(2*np.pi*ph)))/SR) for h,a in ((587.3,.10),(1174.7,.075),(1762,.04)))*(.45+.55*chop)
    y=band(noise(1.05),180,620)*(.3+.7*chop)[:,None]*.8
    save('toupie',env(x+np.stack([s,np.roll(s,300)],1)+y,.05,.10,1.0))
@make
def charge(): # the aura: a note that climbs, air that is sucked in, sparks closer and closer, and it stops dead. 0.70 s
    L=.70; o=buf(L); n=len(o); t=np.arange(n)/SR; u=t/L
    f=146.8*2**(2.6*u**1.5); ph=2*np.pi*np.cumsum(f)/SR; trem=.62+.38*np.sin(2*np.pi*np.cumsum(9+30*u*u)/SR)
    s=np.zeros(n)
    for h,a in ((1,1),(2,.8),(3,.7),(4,.45),(5,.35),(7,.2),(9,.12)): s+=a*np.sin(h*ph+h)*(h*f<9000)
    s=np.tanh(.8*s)*trem*(.12+.88*u**1.6); o+=np.stack([s,np.roll(s,37)],1)*.42
    a=read(tape('souffle-fort'),.05,L,[[0,.7],[L,2.3]],rev=True); add(o,env(hp(a,250),.15,.004,[[0,.2],[.5,.8],[L,1.5]]),0)
    c=read(tape('cymbale'),3.03-L*1.05,L,1.05); add(o,env(c,.1,.004,[[0,.2],[L,.9]]),0)
    at=.05
    while at<L-.03: add(o,env(hp(noise(.012),1800),.0003,.010,.35+.9*at/L,R.uniform(-.8,.8)),at); at+=.085*(1-.82*at/L)
    save('charge',env(o,.03,.003),.9)
@make
def boulet(): # the winning hit: what a large hit has above 500 Hz, for small speakers. Attack at 0
    o=buf(1.3); m=tape('metal'); d=tape('disjoncteur')
    add(o,env(hp(noise(.05),900),.0002,.045,2.4),0)
    n=int(round(.35*SR)); t=np.arange(n)/SR; x=np.tanh(5*np.sin(2*np.pi*np.cumsum(95+760*np.exp(-t/.028))/SR)*np.exp(-t/.085))*np.exp(-t/.12); add(o,env(np.stack([x,x],1),.0004,.1,1.0),0)
    add(o,env(read(d,1.018,.4,.75),.0003,.2,1.6),0); add(o,env(hp(read(m,0,1.2,1.0),500),.0004,.9,.55),0)
    z=shape(noise(1.2),lambda q,f:bump(f,600+4200*np.exp(-max(q,0)/.10),1.1)); add(o,env(z,.0005,1.1,[[0,2.2],[.06,1.2],[.25,.45],[1.2,.03]]),0)
    save('boulet',lp(np.tanh(1.1*o),9500),.95)
@make
def glisse(): # the visitor dives: the body slides on the floor, the sole cries. The cry starts at 0.16, 0.62 s
    o=buf(.75); s=tape('semelles')
    x=shape(noise(.55),lambda t,f:bump(f,900-500*max(t,0)/.55,1.3)+.5*bump(f,2600,1.5)); add(o,env(x,.03,.4,.85,.2),0)
    add(o,env(read(s,.5,.24,[[0,.86],[.24,.72]]),.004,.08,1.5,.1),.16); add(o,env(read(s,1.0,.20,.80),.004,.10,.9,.35),.36)
    add(o,thump(110,.5)[:int(round(.2*SR))],.05); save('glisse',o)

# ---- The point.
@make
def foule_cri(): # the hall shouts on two accents, at 0.05 and 0.41: roars and "oh" under a mouth that opens and spreads. A hall never
    # speaks on one instant: each layer comes in on its own, within 60 ms, and half of it stays as it was recorded. No single voice
    o=buf(1.5); r=tape('clameur'); h=tape('oh'); c=tape('applaudissements')
    def hall(at,long,sp,k,late,mask,g):
        for i,(src,skip,q,w,p) in enumerate(((r,3.6+k,1.10,.9,-.35),(h,.75+.2*k,1.22,1.5,.3),(r,5.1+k,1.25,.75,.45),(h,.45,1.45,1.0,-.5),(r,4.3+k,.98,.7,.0))):
            n=long-late*i; x=read(src,skip,n,[[0,q*sp*1.05],[.12,q*sp],[n,q*sp*.93]]); x=.42*x+shape(x,mask)
            add(o,env(x,.010+.006*i,.45*long,[[z,v*g*w] for z,v in ((0,1.35),(.10*long+.02,1.2),(.5*long,.62 if long>.5 else .42),(long,.12 if long>.5 else .04))],p),at+late*i)
    hall(.05,.36,1.0,.0,.009,lambda t,f:.75*bump(f,560,1.2)+.75*bump(f,1050,1.3)+.22*bump(f,2700,1.2),1.0)
    hall(.41,.95,1.08,.5,.013,lambda t,f:.65*bump(f,520,1.2)+.60*bump(f,1100,1.1)+.62*bump(f,2150,1.3)+.22*bump(f,3100,1.6),1.05)
    for at,g in ((.050,1.1),(.410,1.3)): # hands with it, and the air of the "tch" before the vowel
        for i in range(9): add(o,env(read(c,.3+.41*i,.07,1.0),.001,.06,g,.8*np.sin(5.1*i)),at+.006*i)
    a=shape(read(r,6.2,.10,1.5),lambda t,f:bump(f,3900,1.1)); add(o,env(a,.0008,.075,[[0,4.2],[.03,2.4],[.1,.6]]),.050)
    save('foule-cri',np.tanh(1.2*o))
@make
def etincelle(): # one small sparkle: a run of glass, then dust. First note at 0
    o=buf(1.5); parts=((1,1),(2.76,.30),(5.4,.10))
    for i,(hz,g) in enumerate(((1864.7,.7),(2349.3,.8),(2793.8,.85),(3729.3,1.0))): add(o,ping(hz,.9,g,(-.3,.2,-.1,.3)[i],parts),.055*i)
    for i in range(16): at=.18+.62*(i/16)**1.2; add(o,ping(R.choice([3729.3,4698.6,5587.7,7040.]),.22,.32*(1-i/18),R.uniform(-.9,.9)),at)
    save('etincelle',room(o,.8,1.2,.25,5,1500,9000))

# ---- What a telephone hears of the dark: the part of each noise between 1 and 3 kHz.
@make
def claque(): # the snap of the seven groups of lamps, one every 0.40 s: a breaker and its iron box, a little lower each time
    o=buf(2.9); d=tape('disjoncteur'); m=tape('metal')
    for i in range(7):
        k=i*3%4; q=buf(.36); add(q,env(np.tanh(3*band(read(d,.5*k+(.005,.003,.019,.017)[k],.22,1.0-.03*i),800,3400)),.0004,.17,1.0),0)
        add(q,env(band(read(m,0,.34,1.5-.09*i),900,3200),.0004,.28,.9),0); add(o,q/np.abs(q).max(),.40*i)
    save('claque',o,.8)
@make
def pas(): # the sole on the floor, two taps, 0.30 s apart: a knock, the wood under it, a grain of rubber
    o=buf(.6); s=tape('sec'); r=tape('semelles')
    for i in range(2):
        q=buf(.2); add(q,env(np.tanh(3*band(read(s,.25*(i+1),.12,.50+.05*i),800,3400)),.0004,.08,1.0),0)
        add(q,env(band(read(r,1.5,.05,.42),900,3200),.001,.04,.8),.004); add(q,thump(125,.30)[:len(q)],0); add(o,q/np.abs(q).max(),.30*i)
    save('pas',o,.8)

for n in (sys.argv[1:] or made): made[n]()
