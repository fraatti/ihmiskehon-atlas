import numpy as np,trimesh
from geo import *
from trimesh.ray.ray_pyembree import RayMeshIntersector
v,f=part(byid('FMA7163'));m=trimesh.Trimesh(v,f,process=False);R=RayMeshIntersector(m);n=NRM[byid('FMA7163')['v0']:][:len(v)];n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9);rng=np.random.default_rng(0);c=np.zeros(len(v),int)
for k in range(40):
    d=rng.normal(size=v.shape);d/=np.linalg.norm(d,axis=1,keepdims=True);d*=np.sign((d*n).sum(1))[:,None];c+=~R.intersects_any(v+n*.15+d*.01,d)
print([(k,(c>k).sum()) for k in(0,2,4,8)],len(v));np.savez('mh/vis.npz',c=c,n=n)
