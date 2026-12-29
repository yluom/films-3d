import numpy as np, subprocess, sys, struct, zlib
SR=48000
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
def biq(x,b,a):
    # FFT filtering with long pad
    n=len(x)+SR; N=1<<int(np.ceil(np.log2(n)))
    w=np.exp(-2j*np.pi*np.arange(N//2+1)/N)
    H=(b[0]+b[1]*w+b[2]*w*w)/(a[0]+a[1]*w+a[2]*w*w)
    return np.fft.irfft(np.fft.rfft(x,N,axis=0)*(H if x.ndim==1 else H[:,None]),N,axis=0)[:len(x)]
def hp(x,f,q=.7071):
    w=2*np.pi*f/SR;c=np.cos(w);al=np.sin(w)/2/q
    return biq(x,[(1+c)/2,-(1+c),(1+c)/2],[1+al,-2*c,1-al])
def lp(x,f,q=.7071):
    w=2*np.pi*f/SR;c=np.cos(w);al=np.sin(w)/2/q
    return biq(x,[(1-c)/2,(1-c),(1-c)/2],[1+al,-2*c,1-al])
def kw(x):
    x=biq(x,[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,0.73248077421585])
    return biq(x,[1,-2,1],[1,-1.99004745483398,0.99007225036621])
def db(v): return 10*np.log10(np.maximum(v,1e-12))
def lufs_win(k,t0,t1):
    s=k[max(int(t0*SR),0):int(t1*SR)]; return -0.691+db((s**2).mean(0).sum())
def phone(x): return hp(hp(x,300),300,.7071)
def rms(x,t0,t1):
    s=x[max(int(t0*SR),0):int(t1*SR)]; return db((s**2).mean())
def peak(x,t0,t1):
    s=np.abs(x[max(int(t0*SR),0):int(t1*SR)]); return 20*np.log10(max(s.max(),1e-9))
def flux(x,hop=240,win=1024):
    m=x.mean(1); n=(len(m)-win)//hop; w=np.hanning(win)
    F=np.abs(np.fft.rfft(np.stack([m[i*hop:i*hop+win]*w for i in range(n)]),axis=1))
    L=np.log1p(100*F); d=np.maximum(np.diff(L,axis=0),0).sum(1)
    return (np.arange(1,n)*hop+win/2)/SR,d,F
