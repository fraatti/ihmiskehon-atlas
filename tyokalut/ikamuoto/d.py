import pickle,numpy as np,trimesh
from r import *
S,O=pickle.load(open('skin.pkl','rb'));v,f,n=S['FMA7163'];vis=np.load('vis.npy')
from trimesh.ray.ray_pyembree import RayMeshIntersector
m=trimesh.Trimesh(v,f,process=False);R=RayMeshIntersector(m)
# face visibility from sample points
rng=np.random.default_rng(1);c=v[f].mean(1);fn=m.face_normals;fv=np.zeros(len(f),int)
for k in range(48):
    b=rng.dirichlet([1,1,1],len(f));p=(v[f]*b[:,:,None]).sum(1)
    d=rng.normal(size=(len(f),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d*=np.sign((d*fn).sum(1))[:,None]
    fv+=~R.intersects_any(p+fn*.05,d)
print([(k,(fv>k).sum()) for k in(0,1,2,4,8,16)])
of=fv>0
g=f[of];mm=trimesh.Trimesh(v,g,process=False)
lab=trimesh.graph.connected_component_labels(mm.face_adjacency,node_count=len(g));cnt=np.bincount(lab);print(np.sort(cnt)[::-1][:12])
main=lab==cnt.argmax();g=g[main];ov=np.unique(g);print('outer',len(g),len(ov))
# close holes: add faces whose 3 neighbours...
np.savez('outer.npz',f=g,v=ov)
h=v[ov];hh=h[h[:,2]>1430];print('head outer v',len(hh))
from matplotlib import pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(20,11))
q=g[(v[g][:,:,2]>1400).all(1)]
fr=q[(v[q].mean(1)[:,1]<-90)&(np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]])[:,1]<0)]
ax[0].triplot(v[:,0],v[:,2],fr,lw=.6);ax[1].triplot(v[:,1],v[:,2],q[v[q].mean(1)[:,0]>0],lw=.6)
for a,xl in zip(ax,((-90,90),(-215,40))): a.set_aspect('equal');a.set_xlim(*xl);a.set_ylim(1420,1600);a.grid(alpha=.4);a.set_yticks(range(1420,1601,10));a.set_xticks(range(xl[0],xl[1]+1,10))
for i,sx,en,p in O:
    if sx=='sense' and abs(p[:,0].mean())<100:
        ax[0].plot(p[::20,0],p[::20,2],'r.',ms=1);ax[1].plot(p[::20,1],p[::20,2],'r.',ms=1)
plt.tight_layout();plt.savefig('d.png',dpi=75)
