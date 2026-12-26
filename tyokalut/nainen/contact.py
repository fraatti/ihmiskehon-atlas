import numpy as np,json
from scipy.spatial import cKDTree
from lm import *
ids=[i for i,en in rows() if en!='set of pubic hairs']
P=[];I=[]
for k,i in enumerate(ids):
    if i in('FMA7163','FMA70751','FMA71098'): continue
    v=np.fromfile(B+i+'.stl',dt,offset=84)['v'];v=np.concatenate([v.reshape(-1,3),v.mean(1)])
    q=np.unique((v/2).round().astype(np.int32),axis=0);P.append(q*2.);I.append(np.full(len(q),k))
P=np.concatenate(P);I=np.concatenate(I);print(len(P))
t=cKDTree(P);C={};X={}
for s in range(0,len(P),200000):
    _,j=t.query(P[s:s+200000],k=20,distance_upper_bound=2.4,workers=4)
    a=np.repeat(I[s:s+200000],20);j=j.ravel();m0=j<len(P);a=a[m0];b=I[j[m0]];m=a!=b
    u,iv,c=np.unique(a[m].astype(np.int64)*2000+b[m],return_inverse=True,return_counts=True)
    pt=P[np.repeat(np.arange(s,min(s+200000,len(P))),20)[m0][m]];w=np.stack([np.bincount(iv,pt[:,d]) for d in range(3)],1)
    for x,y,z in zip(u,c,w): C[int(x)]=C.get(int(x),0)+int(y);X[int(x)]=X.get(int(x),0)+z
N={}
for x,c in C.items():
    a,b=divmod(x,2000)
    c+=C.get(b*2000+a,0)
    if c>=16: N.setdefault(ids[a],[]).append((c,ids[b],((X[x]+X.get(b*2000+a,0))/c).round().astype(int).tolist()))
N={k:[[b,*p] for c,b,p in sorted(v,reverse=True)[:16]] for k,v in N.items()}
json.dump(N,open('contact.json','w'))
E={i:e for i,e in rows()}
for k in ('FMA24474','FMA7197','FMA22328'): print(E[k],[(E[x[0]],x[1:]) for x in N[k]][:6])
print(len(N))
