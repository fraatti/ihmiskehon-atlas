# pisteet, jotka vain nollan alan kolmiot tai olemattomat sirut pitävät kaukana osasta: siirretään osan pintaan
from mittaa import *
import json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
U={}
for i,p in enumerate(P):
    X=v(i);T=f(i)
    if len(T)<20:continue
    a=np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)/2
    _,w=np.unique(X.round(2),axis=0,return_inverse=True);w=w.ravel();t=w[T];g=a>1e-3;n=w.max()+1
    if g.sum()<10:continue
    tt=t[g];k,l=connected_components(coo_matrix((np.ones(len(tt)*2),(np.r_[tt[:,0],tt[:,1]],np.r_[tt[:,1],tt[:,2]])),shape=(n,n)),directed=False)
    A=np.bincount(l[tt[:,0]],a[g],k);ok=A>A.sum()*.002;good=np.zeros(n,bool);good[np.unique(tt)]=1;good&=ok[l];gv=good[w]
    d=(np.ptp(X,0)-np.ptp(X[gv],0)).max()
    if d<3:continue
    tr=cKDTree(X[gv]);q=np.where(~gv)[0];dd,ii=tr.query(X[q]);far=dd>1.5
    if A[~ok].max(initial=0)>4: print('  EI (siru',A[~ok].max().round(1),'mm2)',p['id'],p['n'],d.round(1));continue
    Y=X.copy();Y[q[far]]=X[gv][ii[far]];print(i,p['id'],p['n'],np.ptp(X,0).round(),'->',np.ptp(Y,0).round(),'pisteitä',far.sum());U[i]=Y.tolist()
json.dump(U,open('uudet.json','w'))
