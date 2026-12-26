import numpy as np,trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
import matplotlib; matplotlib.use('Agg')
from PIL import Image
def vn(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];n=np.cross(b-a,c-a);o=np.zeros_like(v)
    for k in range(3): np.add.at(o,f[:,k],n)
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def render(v,f,view,center,h,W=400,H=600,col=None,n=None,ss=2):
    """view: azimuth deg (0=front,90=body left side,180 back); h=height mm"""
    v=np.asarray(v,float);W*=ss;H*=ss
    a=np.radians(view);d=np.array([-np.sin(a),np.cos(a),0.]) # looking dir (front camera at -y looks +y)
    r=np.array([np.cos(a),np.sin(a),0.]);u=np.array([0,0,1.])
    n=vn(v,f) if n is None else n
    m=trimesh.Trimesh(v,f,process=False);R=RayMeshIntersector(m)
    px=(np.arange(W)+.5-W/2)*h/H;py=-(np.arange(H)+.5-H/2)*h/H
    X,Y=np.meshgrid(px,py);O=np.asarray(center)+X.reshape(-1,1)*r+Y.reshape(-1,1)*u-3000*d
    ti=R.intersects_first(O,np.broadcast_to(d,O.shape));ok=np.where(ti>=0)[0];t=ti[ok]
    img=np.full((W*H,3),.93)
    A,B,C=(v[f[t,k]] for k in range(3));fn=np.cross(B-A,C-A);tt=((A-O[ok])*fn).sum(1)/((fn*d).sum(1)+1e-12);P=O[ok]+tt[:,None]*d
    def cr(p,q,s): return np.abs((np.cross(q-p,s-p)*fn).sum(1))
    w=np.stack([cr(P,B,C),cr(P,C,A),cr(P,A,B)],1);w/=w.sum(1,keepdims=True)+1e-12
    N=sum(w[:,k:k+1]*n[f[t,k]] for k in range(3));N/=np.linalg.norm(N,axis=1,keepdims=True);N*=np.where((N*d).sum(1)>0,-1,1)[:,None]
    L1=-d*.55+u*.65-r*.6;L1/=np.linalg.norm(L1);L2=-d*.5+r*.8;L2/=np.linalg.norm(L2)
    sh=R.intersects_any(P+N*.6,np.broadcast_to(L1,P.shape))
    c=.22+.62*np.clip(N@L1,0,1)*(1-.65*sh)+.22*np.clip(N@L2,0,1)
    base=np.array([.86,.74,.66]) if col is None else sum(w[:,k:k+1]*col[f[t,k]] for k in range(3))
    img[ok]=np.clip(c[:,None]*base*1.05,0,1)
    im=img.reshape(H,W,3).reshape(H//ss,ss,W//ss,ss,3).mean((1,3))
    return (np.clip(im,0,1)**.85*255).astype(np.uint8)
def save(rows,fn): Image.fromarray(np.vstack([np.hstack(r) for r in rows])).save(fn)
