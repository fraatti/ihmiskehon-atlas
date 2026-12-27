import numpy as np,json,igl,scipy.sparse as sp,re
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.spatial import cKDTree
T='/tmp/claude-0/s/453578437598/scratchpad/tark/';K=T+'kiinni/'
M=json.load(open(T+'osat.json'));P=M['parts'];IX=json.load(open(K+'ix.json'))
V=np.fromfile(K+'v.bin','<f4').reshape(-1,3).astype(float);SK=np.fromfile(__import__('os').environ.get('PAINOT',K+'s.bin'),'u1').reshape(-1,8);F=np.fromfile(K+'i.bin','<u4').reshape(-1,3).astype(np.int64)
def v(i): a,n,_,_=IX[i];return V[a:a+n]
def s(i): a,n,_,_=IX[i];return SK[a:a+n]
def f(i): _,_,a,n=IX[i];return F[a:a+n]
def side(i):
    x=v(i)[:,0];e=(P[i].get('en') or '');
    if 'left' in e or P[i]['id'].endswith('_L'):return 'L'
    if 'right' in e or P[i]['id'].endswith('_R'):return 'R'
    m=np.median(x);return 'L' if x.min()>-8 and m>4 else 'R' if x.max()<8 and m<-4 else ''
def nm(i): return f"{i}:{P[i]['id']}:{(P[i].get('en') or P[i]['n'])[:48]}{'('+side(i)+')' if not P[i].get('en') else ''}"
_w={}
def weld(i):
    if i in _w:return _w[i]
    X=v(i);q=np.round(X/0.03).astype(np.int64);u,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();fx=inv[f(i)]
    e=np.vstack([fx[:,[0,1]],fx[:,[1,2]],fx[:,[2,0]]]);e=e[e[:,0]!=e[:,1]];W=X[ix]
    g=sp.coo_matrix((np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1)+1e-6,(e[:,0],e[:,1])),shape=(len(W),)*2).tocsr();n,l=connected_components(g,False)
    _w[i]=(W,fx,g,n,l,ix,inv);return _w[i]
def pdist(Q,i,VV=None):
    d,ti,c=igl.point_mesh_squared_distance(np.asfortranarray(np.atleast_2d(Q)),np.asfortranarray(v(i) if VV is None else VV),np.asfortranarray(f(i)))[:3];return np.sqrt(d),ti,c
def inside(Q,i): return np.abs(igl.fast_winding_number(np.asfortranarray(v(i)),np.asfortranarray(f(i)),np.asfortranarray(np.atleast_2d(Q))))>.5
