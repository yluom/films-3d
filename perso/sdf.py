# Small signed distance toolbox on numpy grids, meshed by openvdb (both come with Blender).
import numpy as np, openvdb
V=lambda *a:np.array(a,dtype=np.float32)
def unit(a):a=np.asarray(a,np.float32);return a/np.linalg.norm(a)
def smin(a,b,k):
    if k<=0:return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k):return -smin(-a,-b,k)
def ball(P,c,r):return np.linalg.norm(P-V(*c),axis=-1)-r
def egg(P,c,r,rot=None):
    q=P-V(*c)
    if rot is not None:q=q@np.asarray(rot,np.float32).T
    r=V(*r);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
def limb(P,a,b,ra,rb):
    a=V(*a);d=V(*b)-a;q=P-a;t=np.clip((q@d)/max(d@d,1e-9),0,1)
    return np.linalg.norm(q-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def chain(P,pts,rad,k=0.0):
    out=None
    for i in range(len(pts)-1):
        e=limb(P,pts[i],pts[i+1],rad[i],rad[i+1]);out=e if out is None else smin(out,e,k)
    return out
def box(P,c,h,r,rot=None):
    q=P-V(*c)
    if rot is not None:q=q@np.asarray(rot,np.float32).T
    q=np.abs(q)-(V(*h)-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def plane(P,c,n):return (P-V(*c))@unit(n)
def rot(axis,deg):
    k=unit(axis);a=np.radians(deg);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return (np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K).astype(np.float32)
def grid(lo,hi,h):
    ax=[np.arange(l,u+h,h,dtype=np.float32) for l,u in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1)
class Mesh:pass
def mesh(f,lo,hi,h,adapt=0.0):
    """f(P)->distance. Quads, smooth normals from the field."""
    P=grid(lo,hi,h);D=np.empty(P.shape[:3],np.float32)
    for i in range(0,P.shape[0],24):D[i:i+24]=f(P[i:i+24])
    g=openvdb.FloatGrid(4*h);g.copyFromArray(np.clip(D,-4*h,4*h).astype(np.float32));g.transform=openvdb.createLinearTransform(voxelSize=h)
    v,q=g.convertToQuads(isovalue=0.0);v=v.astype(np.float32)+np.asarray(lo,np.float32);q=q[:,::-1].astype(np.int64)
    e=h*0.7;n=np.stack([f(v+V(*d)*e)-f(v-V(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],-1)
    # two Newton steps on the true field: crisp, no stair
    for _ in range(2):
        n=np.stack([f(v+V(*d)*e)-f(v-V(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],-1)/(2*e);l=np.maximum((n*n).sum(-1),0.25);v=v-(f(v)/l)[:,None]*n*0.8
    n=np.stack([f(v+V(*d)*e)-f(v-V(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],-1);n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
    a=v[q[:,2]]-v[q[:,0]];b=v[q[:,3]]-v[q[:,1]]
    if (np.cross(a,b)*n[q[:,0]]).sum(-1).mean()<0:q=q[:,::-1]
    m=Mesh();m.v=v;m.n=n.astype(np.float32);m.q=q;m.c=np.ones((len(v),3),np.float32);m.uv=np.zeros((len(v),2),np.float32);m.name='';return m
def step(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(c):
    c=np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)/255;return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4).astype(np.float32)
def mix(a,b,t):return a+(b-a)*t[...,None]
def bone(a,b,hint):
    a=np.asarray(a,float);b=np.asarray(b,float);y=unit(b-a);z=unit(np.asarray(hint,float)-y*np.dot(hint,y));return dict(o=a.astype(np.float32),x=np.cross(y,z).astype(np.float32),y=y,z=z)
