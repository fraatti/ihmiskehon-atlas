import json,os,numpy as np,igl,scipy.sparse as sp
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
M=json.load(open(H+'site/data/osat.json'));P=M['parts'];GR=json.load(open(H+'site/data/luusto.json'))['groups'];GN=[g['n'] for g in GR];GI={n:i for i,n in enumerate(GN)};NG=len(GN)
VO=np.cumsum([0]+[p['v'] for p in P]);FO=np.cumsum([0]+[p['f']//3 for p in P]);LO=np.array(M['lo']);SC=M['sc'];ID={p['id']:i for i,p in enumerate(P)};SKIN=ID['FMA7163']
class D:
    def __init__(s,d): # decoded model: raw vertex bytes, weights, positions
        s.raw=np.fromfile(H+d+'/a.v','u1').reshape(-1,16);s.W=np.fromfile(H+d+'/a.w','u1').reshape(-1,8);s.X=s.raw[:,:6].copy().view('<u2').astype(float)/65535*SC+LO
        if os.path.exists(H+d+'/x.npy'): s.X=np.load(H+d+'/x.npy')
F=np.fromfile(H+'d0/a.i','<u4').reshape(-1,3).astype(np.int64)
sl=lambda k:slice(VO[k],VO[k+1])
tri=lambda k:F[FO[k]:FO[k+1]]
OW=np.repeat(np.arange(len(P)),np.diff(VO))
def clips(step=1): return np.fromfile(H+'as.f32','f4').reshape(-1,NG,3,4)[::step].astype(float),json.load(open(H+'as.json'))[::step]
def syn(): return {k:np.array(m).reshape(-1,3,4) for k,m in json.load(open(H+'syn.json')).items()}
def dense(w):
    A=np.zeros((len(w),NG));r=np.arange(len(w))
    for k in range(4):np.add.at(A,(r,w[:,k]),w[:,4+k]/255.)
    return A
def pose(X,W,g):
    if W.shape[1]==8: A=np.einsum('nk,nkab->nab',W[:,4:]/255.,g[W[:,:4]])
    else: A=(W@g.reshape(NG,12)).reshape(-1,3,4)
    return np.einsum('nab,nb->na',A[:,:,:3],X)+A[:,:,3]
def enc(A):
    k=np.argsort(-A,1,kind='stable')[:,:4];w=np.take_along_axis(A,k,1);w=w/w.sum(1,keepdims=True);q=np.floor(w*255).astype(int);r=255-q.sum(1);o=np.argsort(-(w*255-q),1)
    for t in range(4):q[np.arange(len(q)),o[:,t]]+=(r>t)
    k=np.where(q>0,k,0);return np.c_[k,q].astype('u1')
A_=np.asfortranarray
def wn(Q,V,f): return igl.fast_winding_number(A_(V),A_(f),A_(Q))
def near(Q,V,f): d,i,c=igl.point_mesh_squared_distance(A_(Q),A_(V),A_(f))[:3];return np.sqrt(d),i,c
def sd(Q,V,f): # negative inside
    d,i,c=near(Q,V,f);return np.where(np.abs(wn(Q,V,f))>.5,-d,d),i,c
def nm(i): p=P[i];return f"{i}:{p['id']}:{p['s']}:{p['en'] or p['n']}{'('+p['e']+')' if p['e'] else ''}"
