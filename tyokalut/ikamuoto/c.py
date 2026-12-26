import pickle,numpy as np,trimesh
from r import *
S,O=pickle.load(open('skin.pkl','rb'));v,f,n=S['FMA7163']
m=trimesh.Trimesh(v,f,process=False)
for z,y in((1200,-90),(1600,-90),(600,-90),(900,-90),(1000,-90)):
    loc,_,_=m.ray.intersects_location([[-500,y,z]],[[1,0,0]],multiple_hits=True);print(z,np.sort(loc[:,0]).round(1))
loc,_,_=m.ray.intersects_location([[3,-500,1200]],[[0,1,0]],multiple_hits=True);print(np.sort(loc[:,1]).round(1))
cc=trimesh.graph.connected_components(m.edges_unique,nodes=np.arange(len(v)))
big=max(cc,key=len);
sm=[c for c in cc if len(c)<100];print(len(cc),[ (v[c].mean(0).round(),len(c)) for c in sm[:10]])
# visibility: cast outward rays
from trimesh.ray.ray_pyembree import RayMeshIntersector
R=RayMeshIntersector(m);nn=vn(v,f);print('n agree',(nn*n).sum(1).mean())
rng=np.random.default_rng(0);vis=np.zeros(len(v))
for k in range(24):
    d=rng.normal(size=(len(v),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d*=np.sign((d*nn).sum(1))[:,None]
    vis+=~R.intersects_any(v+nn*.05+d*.01,d)
print('vis0',(vis==0).mean(),(vis<4).mean());np.save('vis.npy',vis)
# midline profile
from trimesh.intersections import mesh_plane
s=mesh_plane(m,[1,0,0],[0.5,0,0]);p=s.reshape(-1,3);p=p[(p[:,2]>1390)&(p[:,1]<-120)]
for z in np.arange(1400,1640,4):
    q=p[abs(p[:,2]-z)<2.5]; print(z,q[:,1].min().round(1) if len(q) else None,end='; ')
