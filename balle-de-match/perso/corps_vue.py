import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from corps import *;import vue,time;from mathutils import Matrix
S=sys.argv[sys.argv.index('--')+1];h=float(os.environ.get('HH',.005));t0=time.time();vue.clear()
for k,m in body(h).items():vue.add(m,None,.45 if k in('legs','armR','armL') else .75 if k not in('shoes',) else .35);print(k,len(m.v),round(time.time()-t0,1))
for k,m in ({} if V2 else decals()).items():vue.add(m,None,.6,dict(chest='assets/club/logo-mark-cut.png',short='assets/club/logo-mark-cut.png',back='assets/cartoon/dos.png')[k])
hb=BIND[HEAD];HM=Matrix([[hb[k][i] for k in'xyz']+[hb['o'][i]] for i in range(3)]+[[0,0,0,1]])
O,W,SM,R=[float(x) for x in os.environ.get('BOUCHE','0,0,.35,0').split(',')]
for k,m in build_head(.0045).items():
    if k in('head','tuft'):m.v=bend_face(m.v,O,SM)
    vue.add(m,HM,.45 if k=='head' else .6)
for m in mouth(O,W,SM,R):vue.add(m,HM,.35)
E=eyeball(EYE_R);LU=lid(EYE_R,True);LD=lid(EYE_R,False)
for s in(1,-1):
    at=HM@Matrix.Translation((s*EYE_X,EYE_Y,EYE_Z));vue.add(E,at,.12);t=Matrix.Rotation(np.radians(7)*s,4,'Z');vue.add(LU,at@t@Matrix.Rotation(-.62,4,'X'),.45);vue.add(LD,at@t@Matrix.Rotation(.66,4,'X'),.45)
a=(0,.95,0);vue.studio((0,1.45,0))
vue.light((3,2,-1),(0,.6,0),70,1.5,(1,.95,.9))
V4=(((5.2,1.3,-1.4),a,85),((-4.6,1.4,2.6),a,85),((2.3,1.6,.5),(0,1.52,0),75),((1.7,1.1,1.7),(0.05,.95,.55),75))
if os.environ.get('BEAU'):V4=(((2.35,1.72,-.75),(0,1.52,-.02),88),((5.4,1.25,-1.5),(0,.95,0),88));SZ=(720,960)
else:SZ=(420,820)
import bpy;bpy.context.scene.eevee.taa_render_samples=48 if os.environ.get('BEAU') else 16
for i,(e,am,mm) in enumerate(V4):vue.shoot(f'{S}/c{i}.png',e,am,mm,*SZ)
print('total',time.time()-t0)
