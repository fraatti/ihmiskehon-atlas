"""Which parts reach outside the skin? (ray parity towards the front; mm of the worst point)"""
import sys,os,json,numpy as np;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/skriptit');import nainen_koosta as K,trimesh
from scipy.spatial import cKDTree
P,_=K.load();s=[p for p in P if p[0]['s']=='skin'][0];mi=K.RM(trimesh.Trimesh(s[1],s[2],process=False));t=cKDTree(s[1]);rng=np.random.default_rng(0);n=K.vn(s[1],s[2])
for o,v,f in P:
    if o['s']=='skin':continue
    q=v[rng.choice(len(v),min(800,len(v)),False)];d,j=t.query(q);out=((q-s[1][j])*n[j]).sum(1)>.5
    if out.mean()>.01:print(o['id'],o['n'],f'{out.mean()*100:.0f} % ulkona, pahin {d[out].max():.1f} mm, z',q[out][:,2].mean().round())
