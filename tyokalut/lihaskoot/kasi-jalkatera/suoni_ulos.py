"""a vein lost in the middle of a muscle is led out through one common side: python suoni_ulos.py vein muscle"""
import sys;a_,b_=sys.argv[1:3];A9=sys.argv[3:];import siisti_apu as S;from siisti_apu import *;import trimesh
v=V[a_];tm=trimesh.Trimesh(V[b_],F[b_],process=True);o=mesh(B[a_])[0]
sd=trimesh.proximity.signed_distance(tm,v);h=sd>.5;c=np.array([57,-102,19.]) if not A9 else np.array([float(q) for q in A9[0].split(',')]);h&=np.linalg.norm(v-c,axis=1)<16
print('sisällä',h.sum(),'syvin %.1f'%sd[h].max(),'laatikko',v[h].min(0).round(),v[h].max(0).round());p=v[h]
best=None;g=np.random.default_rng(0).normal(size=(300,3));g/=np.linalg.norm(g,axis=1)[:,None]
for d in g: # how far to go in this direction to get out
    loc,r,_=tm.ray.intersects_location(p,np.repeat(d[None],len(p),0),multiple_hits=False);l=np.zeros(len(p));l[r]=np.linalg.norm(loc-p[r],axis=1);q=np.quantile(l,.97)
    if best is None or q<best[0]: best=(q,d,l)
print('matka %.1f suuntaan'%best[0],best[1].round(2),'nykyinen siirto alkuperäisestä',np.linalg.norm((v-o)[h],axis=1).max().round(1))
if len(A9)<2: sys.exit()
l=np.maximum(best[2]+.1-.6,0);t=cKDTree(p);dd,ii=t.query(v,k=min(30,len(p)));w=np.exp(-(dd/3.5)**2);sh=(w*l[ii]).sum(1)/np.maximum(w.sum(1),1e-9)*np.exp(-(np.maximum(dd[:,0]-1,0)/5)**2);v2=v+best[1]*sh[:,None]*1.1;save(a_,v2);print('jälkeen syvin %.1f'%trimesh.proximity.signed_distance(tm,v2).max(),'siirto alkup. %.1f'%np.linalg.norm(v2-o,axis=1).max())
