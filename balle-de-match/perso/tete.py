import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from heros import *;import vue;from mathutils import Matrix,Vector;import time
a=sys.argv[sys.argv.index('--')+1:];t0=time.time();vue.clear();S=a[0]
hb=BIND[HEAD];HM=Matrix([[hb[k][i] for k in'xyz']+[hb['o'][i]] for i in range(3)]+[[0,0,0,1]])
for k,m in build_head(float(a[1]) if len(a)>1 else .004).items():vue.add(m,HM,.45 if k=='head' else .6,sss=.12 if k=='head' else 0)
print('mesh',time.time()-t0)
UP=float(os.environ.get('UP',.42));LOW=float(os.environ.get('LOW',.62));TILT=float(os.environ.get('TILT',7))
E=eyeball(EYE_R);LU=lid(EYE_R,True);LD=lid(EYE_R,False);yaw=float(os.environ.get('YAW',0))
for s in(1,-1):
    at=Matrix.Translation((s*EYE_X,EYE_Y,EYE_Z))
    vue.add(E,HM@at@Matrix.Rotation(yaw,4,'Y'),.12);t=Matrix.Rotation(math.radians(TILT)*s if 0 else np.radians(TILT)*s,4,'Z')
    vue.add(LU,HM@at@t@Matrix.Rotation(-UP,4,'X'),.45,sss=.12);vue.add(LD,HM@at@t@Matrix.Rotation(LOW,4,'X'),.45,sss=.12)
aim=(.05,1.555+.14,0);vue.studio(aim)
for i,(e,mm) in enumerate((((2.0,1.72,0.),95),((1.55,1.74,-1.25),95),((.02,1.72,-2.0),95))):vue.shoot(f'{S}/t{i}.png',e,aim,mm,560,640)
print('total',time.time()-t0)
