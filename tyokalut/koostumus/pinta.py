# share of the skin's movement that a vessel or nerve in the fat under the skin takes: 0 at the muscle, 1 at the skin
from geo import *;from scipy.spatial import cKDTree;import igl
z=dict(np.load('mh/kentat.npz'));O=z['O'];h=float(z['h']);n=z['F'].shape[:3];A=np.load('mh/F.npz')['V']
X=np.stack(np.meshgrid(*[O[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3)
m=cKDTree(np.concatenate([part(p)[0][::2] for p in P if p['s'] in('muscle','bone','organ','tendon')]));t=cKDTree(A);b,i=t.query(X,distance_upper_bound=60);near=np.isfinite(b);sv,sf=part(byid('FMA7163'))
f=np.zeros(len(X));k=np.where(near)[0];ins=igl.fast_winding_number(sv,sf.astype(np.int64),X[k])>.5;f[k[~ins]]=1
j=k[ins];a,_=m.query(X[j]);q=A[i[j]];ok=np.ones(len(j),bool)
for s in(.35,.6): d,_=m.query(X[j]+(q-X[j])*s);ok&=d>np.minimum(4,b[j]*.25)
f[j]=np.where(ok&(b[j]<45),a/(a+b[j]+1e-6),0);z['S']=f.reshape(*n,1);np.savez('mh/kentat.npz',**z)
v=np.concatenate([part(p)[0][::10] for p in P if p['s'] not in('muscle','bone','skin')]);print(f.mean(),(f[near]>0).mean())
from collections import Counter;print(Counter(p['s'] for p in P))
