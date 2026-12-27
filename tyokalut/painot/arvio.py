"""arvio.py dirs…: (1) back seen from behind: share of rays that meet bone or a pit; (2) vessels, nerves and muscles that come through the skin; (3) how well muscles stay on their bones"""
import sys;from lib import *;import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI;from scipy.spatial import cKDTree;from scipy.ndimage import median_filter;from multiprocessing import Pool
B,N=poses();O={d:load(d) for d in sys.argv[1:]};o=next(iter(O.values()));hid=set(json.load(open(H+'/../site0/data/piilossa.json')));BONE=[k for k,p in enumerate(o.P) if p['s']=='bone']
VIS=[k for k,p in enumerate(o.P) if p['s'] in('muscle','bone','lig','cart') and o.X[sl(o,k)][:,2].max()>1000]
up=[i for i in range(len(B)) if N[i][2]=='muscle' and max(-(B[i][GI['hum'+s]]@np.array([0,0,-1.,0])@B[i][GI['chest']][:,:3])[2]*1.0 for s in 'LR')<-0.0]
# arms above about 90 degrees: the upper arm (which points down at rest) points level or up in the frame of the chest
up=[i for i in range(len(B)) if N[i][2]=='muscle' and max((B[i][GI['hum'+s]][:,:3]@np.array([0,0,-1.]))@B[i][GI['chest']][:,2] for s in 'LR')>0]
gx,gz=np.meshgrid(np.arange(-130,131,4.),np.arange(1080,1345,4.));RO=np.c_[gx.ravel(),np.full(gx.size,300.),gz.ravel()];RD=np.tile([0,-1.,0],(len(RO),1))
def back(a):
    d,i=a;o=O[d];P=B[i];c=P[GI['chest']];V=[];F=[];K=[];n=0;A=[]
    for k in VIS:
        x=o.X[sl(o,k)];y=(pose(x,o.W[sl(o,k)],P)-c[:,3])@c[:,:3];f=tri(o,k);V.append(y);A.append(o.V[sl(o,k)][:,6:8].min(1));F.append(f+n);n+=len(x);K.append(np.full(len(f),o.P[k]['s']=='bone'))
    V=np.concatenate(V);F=np.concatenate(F);A=np.concatenate(A)/255.;K=np.concatenate(K);m=RMI(trimesh.Trimesh(V,F,process=False));R=[]
    for O_,D_ in((RO,RD),(RO*[1,-1,1],-RD)): h=m.intersects_first(O_,D_);q=h>=0;R+=[(K[h[q]]).sum()/len(h)*100,((A[F[h[q]]].mean(1)<.12)&~K[h[q]]).sum()/len(h)*100]
    return d,*R
SK=o.k['FMA7163'];sx=o.X[sl(o,SK)];sf=tri(o,SK);sc=sx[sf].mean(1);sn=np.cross(sx[sf[:,1]]-sx[sf[:,0]],sx[sf[:,2]]-sx[sf[:,0]]);sn/=np.linalg.norm(sn,axis=1,keepdims=True)+1e-9;ST=cKDTree(sc)
SOFT=[k for k,p in enumerate(o.P) if p['s'] in('artery','vein','nervep','muscle') and p['id'] not in hid];XX=[];
for k in SOFT:
    x=o.X[sl(o,k)];d,j=ST.query(x,distance_upper_bound=16);m=np.isfinite(d);j=np.where(m,j,0);m&=((x-sc[j])*sn[j]).sum(1)<-.3;XX.append((np.flatnonzero(m),j[m]))
BT={};
bx=[];bg=[]
for k in BONE: x=o.X[sl(o,k)];bx.append(x);bg.append(np.full(len(x),dense(o.W[sl(o,k)][:1])[0].argmax()))
bx=np.concatenate(bx);bg=np.concatenate(bg);BT=cKDTree(bx);AT=[]
for k,p in enumerate(o.P):
    if p['s']=='muscle': d,j=BT.query(o.X[sl(o,k)]);m=d<1.5;AT.append((k,np.flatnonzero(m),bg[j[m]]))
def rest(a):
    d,i=a;o=O[d];P=B[i];s=pose(sx,o.W[sl(o,SK)],P);c=s[sf].mean(1);n=np.cross(s[sf[:,1]]-s[sf[:,0]],s[sf[:,2]]-s[sf[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;r=dict(vn=[0,0],mu=[0,0]);A=[]
    for k,(v,j) in zip(SOFT,XX):
        if not len(v): continue
        y=pose(o.X[sl(o,k)][v],o.W[sl(o,k)][v],P);q=((y-c[j])*n[j]).sum(1)>1;z=r['mu' if o.P[k]['s']=='muscle' else 'vn'];z[0]+=q.sum();z[1]+=len(q)
    for k,v,g in AT:
        if len(v): x=o.X[sl(o,k)][v];y=pose(x,o.W[sl(o,k)][v],P);b=np.einsum('nij,nj->ni',P[g][:,:,:3],x)+P[g][:,:,3];A.append(np.linalg.norm(y-b,axis=1))
    A=np.concatenate(A);return d,r['vn'][0]/r['vn'][1]*100,r['mu'][0]/r['mu'][1]*100,np.median(A),np.percentile(A,90),np.percentile(A,99)
if __name__=='__main__':
    R0=[];print('arms above 90 degrees:',len(up),'poses',sorted({N[i][0] for i in up}))
    with Pool(4) as po:
        a=po.map(back,[(d,i) for d in O for i in up[::2]]);b=po.map(rest,[(d,i) for d in O for i in range(0,len(B),4)])
    for d in O:
        q=np.array([z[1:] for z in a if z[0]==d]);w=np.array([z[1:] for z in b if z[0]==d]);print(d,'| seen from behind: bone %.2f %% (max %.1f), black holes %.2f %% (max %.1f) | from the front: bone %.2f %% (max %.1f), black holes %.2f %% (max %.1f)'%tuple(v for c in range(4) for v in(q[:,c].mean(),q[:,c].max())),'| through the skin: vessels and nerves %.2f %% (max %.1f), muscles %.2f %% (max %.1f)'%(w[:,0].mean(),w[:,0].max(),w[:,1].mean(),w[:,1].max()),'| muscle origin drift from bone mm: median %.2f p90 %.2f p99 %.1f'%tuple(w[:,2:].mean(0)))
