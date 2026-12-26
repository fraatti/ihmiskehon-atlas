from luku import *;from sisa import *
import pickle
a=lue('site','tyo');nid=[i for i,p in a.I.items() if p['s']=='nervep' or i=='spinal_cord']
new={k:pickle.load(open(f'osat/{k}_L.pkl','rb'))[0] for k in('sciatic','tibial','cfibular','radial','axillary','mcn','saphenous')};NT=cKDTree(np.concatenate(list(new.values())))
from t2x import DROP
rest=[]
for i in nid:
    if a.I[i]['e']=='R': continue
    v,f=a.D[i];l=kompo(v,f)
    for c in np.unique(l): rest.append((i,c,v[np.unique(f[l==c])]))
def drop(i,q): return any(i==j and abs(q[:,2].min()-z0)<4 and abs(q[:,2].max()-z1)<4 for j,z0,z1 in DROP)
al=np.concatenate([q for *_,q in rest]);w=np.repeat(np.arange(len(rest)),[len(q) for *_,q in rest]);dr=np.array([drop(i,q) for i,_,q in rest]);T=cKDTree(al);K=~dr[w];TK=cKDTree(al[K]);wK=w[K];TD=cKDTree(al[dr[w]])
for n,(i,c,q) in enumerate(rest):
    if dr[n] or i not in {d[0] for d in DROP}: continue
    d0,j0=TD.query(q);k=d0.argmin();oth=cKDTree(al[K&(w!=n)]).query(q)[0].min();dn,jn=NT.query(q);kk=dn.argmin()
    if d0.min()<6 or oth>4: print(a.I[i]['n'],len(q),'z',int(q[:,2].min()),int(q[:,2].max()),'to dropped %.1f at'%d0[k],q[k].round().tolist(),'other nerve %.1f'%oth,'new %.1f'%dn[kk],'from',q[kk].round().tolist(),'to',NT.data[jn[kk]].round().tolist())
for i,z0,z1 in DROP:
    for n,(j,c,q) in enumerate(rest):
        if j==i and dr[n] and np.linalg.norm(np.ptp(q,axis=0))>60: print(a.I[i]['n'],[ (int(z),q[abs(q[:,2]-z)<6].mean(0)[:2].round().tolist()) for z in range(int(z1),int(z0),-40) if (abs(q[:,2]-z)<6).any()])
