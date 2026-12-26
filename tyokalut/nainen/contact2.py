import pickle,json,numpy as np
from scipy.spatial import cKDTree
parts,info=pickle.load(open('parts.pkl','rb'));rng=np.random.default_rng(3);P=[];I=[];ids=[p[0] for p in parts]
for k,(i,v,f,n) in enumerate(parts):
    if info[i][2]=='skin' or 'mandible' in info[i][5] and 0: continue
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;m=int(min(60000,max(60,ar.sum()*.35)));j=rng.choice(len(f),m,p=ar/ar.sum());u=rng.random((m,2));q=u.sum(1)>1;u[q]=1-u[q]
    P.append(a[j]+u[:,:1]*(b-a)[j]+u[:,1:]*(c-a)[j]);I.append(np.full(m,k))
P=np.concatenate(P);I=np.concatenate(I);print(len(P));t=cKDTree(P);C={};X={}
for s in range(0,len(P),200000):
    e=min(s+200000,len(P));_,j=t.query(P[s:e],k=14,distance_upper_bound=2.6,workers=2);a=np.repeat(I[s:e],14);j=j.ravel();ok=j<len(P);pt=np.repeat(np.arange(s,e),14)[ok];a=a[ok];b=I[j[ok]];m=a!=b
    u,iv,c=np.unique(a[m].astype(np.int64)*4000+b[m],return_inverse=True,return_counts=True);w=np.stack([np.bincount(iv,P[pt[m]][:,d]) for d in range(3)],1)
    for x,y,z in zip(u.tolist(),c.tolist(),w): C[x]=C.get(x,0)+y;X[x]=X.get(x,0)+z
N={}
for x,c in C.items():
    a,b=divmod(x,4000);c+=C.get(b*4000+a,0)
    if c>=8: N.setdefault(ids[a],[]).append((c,ids[b],((X[x]+X.get(b*4000+a,0))/c).round().astype(int).tolist()))
N={k:[[b,*p] for c,b,p in sorted(v,key=lambda q:-q[0])[:18]] for k,v in N.items()};json.dump(N,open('contact.json','w'));print(len(N),'of',len(ids))
for k in N:
    if info[k][5] in('left femur','liver') or info[k][0]=='Eturistiside' and info[k][4]=='L': print(info[k][0],[info[x[0]][0] for x in N[k]])
