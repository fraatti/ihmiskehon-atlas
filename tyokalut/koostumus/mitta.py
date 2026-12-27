import numpy as np,trimesh,json
from scipy.spatial import ConvexHull,cKDTree
import scipy.sparse as sp
from geo import *
rg={g['n']:np.array(g['j'][0]['p'] if g['j'] else [0,0,0.]) for g in json.load(open(H+'../rig.json'))['groups']}
def section(V,F,c,ax,rad,keep=None):
    d=(V-c)@ax;s=d[F];cr=(s.min(1)<0)&(s.max(1)>=0)&(np.linalg.norm(V[F].mean(1)-c,axis=1)<rad*2.2);G=F[cr];sg=trimesh.intersections.mesh_plane(trimesh.Trimesh(V,G,process=False),ax,c)
    u=np.cross(ax,[0,1,0.]);u/=np.linalg.norm(u);w=np.cross(ax,u);P=sg.reshape(-1,3);K=np.round(P*20).astype(int);_,iv=np.unique(K,axis=0,return_inverse=True);iv=iv.ravel();e=iv.reshape(-1,2)
    nc,lb=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(iv.max()+1,)*2),directed=False);lb=lb[iv];best=None
    for q in range(nc):
        p=np.stack([(P[lb==q]-c)@u,(P[lb==q]-c)@w],1)
        if len(p)<12: continue
        h=ConvexHull(p)
        if best is None or h.volume>best[1]: best=(h.area,h.volume,p)
    return best
SK,SF=part(byid('FMA7163'));HT=1.6384+.0123
# outer trunk without arms: by bones of the weights
_b=W8[byid('FMA7163')['v0']:][:byid('FMA7163')['v']];gn=[g['n'] for g in json.load(open(H+'../rig.json'))['groups']]
SITES=dict(vyotaro=([0,-85,968.],[0,0,1.],260),vyo_kapein=([0,-85,1040.],[0,0,1.],260),rinta=([0,-90,1218.],[0,0,1.],260),lantio=([0,-85,800.],[0,0,1.],260),kaula=([0,-85,1425.],[0,-.2,.98],120))
def seg(a,b,t): a,b=rg[a],rg[b];d=b-a;return a+d*t,d/np.linalg.norm(d)
TS=float(np.load(H+'d/dummy.npy')) if False else 0
def meas(V):
    o={}
    tr=trunkF
    for k,(c,ax,r) in SITES.items(): o[k]=section(V,tr if k!='kaula' else NF,np.array(c),np.array(ax),r)[0]
    for k,a,b,t,r in(('reisi','thighL','shinL',.46,110),('pohje','shinL','footL',.32,80),('olkavarsi','humL','ulnaL',.55,75),('kyynarvarsi','radL','handL',.2,65)):
        c,ax=seg(a,b,t);o[k]=section(V,limbF[k[0]],c,ax,r)[0]
    return o
def grp(f): return np.isin(np.array([f(gn[i]) if i<len(gn) else False for i in range(256)])[_b[:,0]],[True])
armv=grp(lambda n:any(n.startswith(q) for q in('hum','ulna','rad','hand','car','d1','d2','d3','d4','d5')))
SIDE=SK[:,0]>0
NF=SF[(SK[SF][:,:,2]>1300).all(1)];trunkF=SF[~armv[SF].any(1)];limbF={'r':SF[(SIDE&~armv)[SF].all(1)],'p':SF[(SIDE&~armv)[SF].all(1)],'o':SF[(SIDE&armv)[SF].all(1)],'k':SF[(SIDE&armv)[SF].all(1)]}
