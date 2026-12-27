# the inner ear mesh of the scala vestibuli also holds the vestibule and the semicircular canals: told apart by thickness and by the plane of each canal
import trimesh,numpy as np,igl,pickle;from scipy import ndimage as nd;from skimage.measure import marching_cubes
S='/tmp/claude-0/s/453578437598/scratchpad/korva/';m=trimesh.load(S+'m/ETA/Scala_Vestibuli.ply');h=.12;o=m.bounds[0]-1;n=np.ceil((m.extents+2)/h).astype(int);X=np.stack(np.meshgrid(*[o[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3)
sd=igl.signed_distance(X,m.vertices,m.faces.astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0].reshape(n);I=sd<0
for r in(.8,.9,1.,1.1,1.2):
    core=sd<-r;l,k=nd.label(core);s=np.bincount(l.ravel())[1:];print('säde',r,'ytimiä',np.sort(s)[::-1][:5])
side,best,B=pickle.load(open(S+'sovitus.pkl','rb'))
np.savez(S+'eteinen.npz',sd=sd,o=o,h=h)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(24,9));q=(m.vertices-m.centroid)@B.T
d=igl.signed_distance(m.vertices-m.vertex_normals*.05,m.vertices,m.faces.astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
# local thickness: how deep the inward ray goes
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
loc,ri,_=RM(m).intersects_location(m.vertices-m.vertex_normals*.02,-m.vertex_normals,multiple_hits=False);t=np.full(len(q),np.nan);t[ri]=np.linalg.norm(loc-m.vertices[ri],axis=1)
for a,(i,j) in zip(ax,((0,1),(0,2),(1,2))):p=a.scatter(q[:,i],q[:,j],c=np.clip(t,0,4),s=2,cmap='turbo');a.set_aspect('equal');a.set_xlabel('sisään eteen ylös'.split()[i]);a.set_ylabel('sisään eteen ylös'.split()[j]);a.grid()
plt.colorbar(p);plt.tight_layout();plt.savefig(S+'eteinen.png',dpi=55)
