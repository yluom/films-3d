# controle.py <folder> <n> : mean luma, difference with the previous picture, isolated jumps.
import subprocess,sys,numpy as np
d,n=sys.argv[1],int(sys.argv[2]);W,H=108,192
b=subprocess.run(['ffmpeg','-loglevel','error','-framerate','30','-i',d+'/f%d.png','-vf',f'scale={W}:{H}:flags=area,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(b,np.uint8).reshape(-1,H,W,3).astype(float);print(len(a),'pictures (expected',n,')')
L=a@[.2126,.7152,.0722];m=L.mean((1,2));df=np.abs(np.diff(a,axis=0)).mean((1,2,3))
print('jumps:',[(i+1,round(x,1)) for i,x in enumerate(df) if x>18])
# A single odd picture: neighbours alike, itself different.
print('odd ones:',[(i,round(np.abs(a[i]-(a[i-1]+a[i+1])/2).mean(),1),round(np.abs(a[i+1]-a[i-1]).mean(),1)) for i in range(1,len(a)-1) if np.abs(a[i]-(a[i-1]+a[i+1])/2).mean()>1.0*np.abs(a[i+1]-a[i-1]).mean()+2])
print('frozen:',[i+1 for i,x in enumerate(df) if x<.15])
print('luma per 12:',[int(x) for x in m[::12]])
