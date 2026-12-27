"""Does skin come through the shorts?  In every pose: the skin that stays drawn under the edges (0-24 mm in) must have cloth outside it; and how far the drawn skin just outside lies."""
from lib import *;import trimesh,sys;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
B,N=poses();o=load(H+'/d8');k=o.k['FMA7163'];X=o.X[sl(o,k)];w=o.W[sl(o,k)];F=tri(o,k);h=np.load(H+'/housut.npz');n=trimesh.Trimesh(X,F,process=False).vertex_normals
ARM=[i for i,g in enumerate(GN) if 8<i<30 or 34<i<56];arm=np.isin(w[:,0],ARM);t=np.clip((X[:,1]+60)/80,0,1);hou=np.minimum(X[:,2]-588,962-X[:,2]+14*t*t*(3-2*t));Z=np.nonzero((hou>1)&(hou<24)&~arm)[0];print('skin vertices in the overlap',len(Z))
bad=np.zeros(len(Z),int);S=dense(w[Z])
for i,P in enumerate(B):
    y=pose(X[Z],w[Z],P);M=(S@P.reshape(NG,12)).reshape(-1,3,4)[:,:,:3];m=np.einsum('nij,nj->ni',M,n[Z]);m/=np.linalg.norm(m,axis=1,keepdims=True);c=pose(h['r'].astype(np.float32),h['w'],P);r=RMI(trimesh.Trimesh(c,h['q'],process=False))
    l,ri,_=r.intersects_location(y-m*.3,m,multiple_hits=False);d=np.full(len(Z),99.);d[ri]=np.linalg.norm(l-y[ri],axis=1);bad+=d>25
print('poses',len(B),'vertex-poses without cloth outside: %.3f %%'%(bad.sum()/len(Z)/len(B)*100));q=np.argsort(-bad)[:12]
for a in q: print(bad[a],X[Z[a]].round(),'hou',hou[Z[a]].round())
