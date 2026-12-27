# Fits the bones of the open left male knee (Open Knee(s) oks009) to the bones of the model, one by one, and reads the cartilage thickness.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/kirj")
from lue import *
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
import igl
R=np.diag([-1.,-1,1])
def L(n):
    import glob
    m=trimesh.load(glob.glob(H+'ok/009/*'+n+'*')[0]); m.merge_vertices(); m.apply_transform(np.block([[R,np.zeros((3,1))],[0,0,0,1]])); return m
def sim(P,Q,w,sc=True):
    w=w/w.sum();mp=w@P;mq=w@Q;X=P-mp;Y=Q-mq;U,S,Vt=np.linalg.svd((X*w[:,None]).T@Y);D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]);r=Vt.T@D@U.T;s=(S@np.diag(D))/(w@(X**2).sum(1)) if sc else 1;return s,r,mq-s*r@mp
def fit(src,dst,cut=None,n=6000,scale=True):
    # src = donor bone, dst = our bone. sample OUR bone in the joint region and match to donor's surface
    p,fi=trimesh.sample.sample_surface(dst,n*6,seed=0);nr=dst.face_normals[fi]
    if cut is not None: k=cut(p);p,nr=p[k],nr[k]
    p,nr=np.array(p[:n]),np.array(nr[:n]);SV=np.array(src.vertices);SF=np.array(src.faces,np.int64);SN=src.face_normals
    s,r,t=1.,np.eye(3),p.mean(0)-0
    return p,nr,SV,SF,SN
def cartmap(bone,carts,it=6):
    """thickness of the donor's cartilage at each vertex of the donor's bone, along the (smoothed) bone normal"""
    V=np.array(bone.vertices);F=np.array(bone.faces,np.int64);N=igl.per_vertex_normals(V,F);A=igl.adjacency_matrix(F).tocsr().astype(float);A=A+sp.identity(len(V));A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(8): N=A@N
    N/=np.linalg.norm(N,axis=1)[:,None]; t=np.zeros(len(V))
    for c in carts:
        CV=np.array(c.vertices);CF=np.array(c.faces,np.int64); near=np.where(cKDTree(CV).query(V)[0]<3)[0]
        rm=__import__("trimesh.ray.ray_pyembree",fromlist=["x"]).RayMeshIntersector(c); loc,ri,ti=rm.intersects_location(V[near]-N[near]*1.5,N[near],multiple_hits=True); d=((loc-V[near[ri]])*N[near[ri]]).sum(1)
        for r in np.unique(ri):
            q=np.sort(d[ri==r]); q=q[q<7]
            if len(q)>=2 and q[0]<2: t[near[r]]=max(t[near[r]],q[-1]-max(q[0],0) if q[0]>.0 else q[-1])
    raw=t.copy()
    for _ in range(it): t=A@t
    return t,raw
def register(dst,src,cut,log=''):
    """similarity then smooth non-rigid fit, our bone -> donor bone; returns function mapping our points into the donor frame"""
    p,fi=trimesh.sample.sample_surface(dst,40000,seed=0);p=np.array(p);nr=np.array(dst.face_normals[fi]);k=cut(p);p,nr=p[k][:5000],nr[k][:5000]
    SV=np.array(src.vertices);SF=np.array(src.faces,np.int64);SN=np.array(src.face_normals)
    s,r,t=1.,np.eye(3),SV[SV[:,2]>-1e9].mean(0)*0; c0=p.mean(0)
    # start: match boxes of the joint region
    lo,hi=p.min(0),p.max(0); a,b=(SV.min(0),SV.max(0)); t=((a+b)-(lo+hi))/2
    up=dst.centroid[2]>c0[2]; t[2]=(a[2]-lo[2]) if log.startswith('fem') else (b[2]-hi[2]) if log.startswith('tib') else t[2]
    for i in range(120):
        q=(s*(r@p.T)).T+t; _,fi2,c=igl.point_mesh_squared_distance(q,SV,SF)[:3]; n2=SN[fi2]; d=np.linalg.norm(q-c,axis=1); w=((n2*(nr@r.T)).sum(1)>.5)*(d<max(3*np.median(d),2.5)); s,r,t=sim(p,c,w.astype(float)+1e-9)
    q=(s*(r@p.T)).T+t; print(log,'scale ours->donor %.3f'%s,'residual median %.2f p90 %.2f'%(np.median(d[w>0]),np.percentile(d[w>0],90)),'used %.2f'%w.mean())
    X=q.copy(); fs=[]
    for sm in (3000,600,150):
        _,fi2,c=igl.point_mesh_squared_distance(X,SV,SF)[:3];d=np.linalg.norm(X-c,axis=1);n2=SN[fi2];w=((n2*(nr@r.T)).sum(1)>.6)*(d<6); idx=np.where(w)[0][:1500]
        f=RBFInterpolator(X[idx],(c-X)[idx],smoothing=sm,neighbors=None,kernel='thin_plate_spline');fs.append(f);X=X+f(X)
    _,_,c=igl.point_mesh_squared_distance(X,SV,SF)[:3];print('   after non-rigid median %.2f p90 %.2f'%tuple(np.percentile(np.linalg.norm(X-c,axis=1),[50,90])))
    def m(y):
        z=(s*(r@np.asarray(y).T)).T+t
        for f in fs: z=z+f(z)
        return z
    m.s=s;m.r=r;return m
import scipy.sparse as sp
