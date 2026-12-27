# the envelope of the abdominal cavity and how much it widens per unit of the belly field
from geo import *;from kentta import *;import igl,trimesh
from scipy.ndimage import gaussian_filter,label,binary_closing
from skimage.measure import marching_cubes
z=np.load('mh/vox4t.npz');L=z['L'];O=z['O'];h=float(z['h']);X=[O[k]+h*(np.arange(L.shape[k])+.5) for k in range(3)]
bb=(L==2)&(abs(X[0])<42)[:,None,None]&(X[1]>-125)[None,:,None];front=np.maximum.accumulate(bb,axis=1)          # bone lies in front of the cell
cav=((L==5)|(L==3))&~front;cav[:,:,X[2]<792]=False;cav[:,:,X[2]>1205]=False
Y,Z=np.meshgrid(X[1],X[2],indexing='ij');cav[:,(Y<-150)&(Z<838)]=False     # the root of the penis and what lies before the pubis
a,k=label(cav);cav=a==np.bincount(a.ravel())[1:].argmax()+1;dome=np.zeros_like(cav)
free=((L==5)&cav).sum()*h**3/1e6;org=((L==3)&cav).sum()*h**3/1e6;print('envelope',cav.sum()*h**3/1e6,'free',free,'organs',org)
c=np.pad(cav,3).astype(float);c=gaussian_filter(binary_closing(c>0,iterations=1).astype(float),.8);v,f,_,_=marching_cubes(c,.5);v=O+h*(v-3+.5)
m=trimesh.Trimesh(v,f[:,::-1] if trimesh.Trimesh(v,f).volume<0 else f,process=True);c_=m.split(only_watertight=False);m=max(c_,key=lambda q:len(q.faces));trimesh.smoothing.filter_taubin(m,iterations=12);print(len(m.vertices),len(m.faces),m.volume/1e6)
r=igl.decimate(np.asfortranarray(np.array(m.vertices,float)),np.asfortranarray(np.array(m.faces,np.int32)),9000,False);V,F=[q for q in r if q.ndim==2 and q.shape[1]==3][:2];F=F.astype(int);M=trimesh.Trimesh(V,F,process=False);print('thinned',len(V),len(F),M.volume/1e6,M.is_watertight);np.savez('mh/ontelo.npz',V=V,F=F,free=free)
k=np.load('mh/kentat.npz');g=Grid(k['O'],k['h'],k['V'].shape[:3]);vol=lambda v,f:(v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum()/6e6
T=[]
for s in(-2,0,2,4,7,10,14,18): T.append((s,vol(V+s*g.at(k['V'],V),F)-vol(V,F)));
print(T);np.save('mh/vtab.npy',np.array(T))
for i in('FMA7197','FMA7208','FMA7207','FMA7148','FMA7204','FMA14543','FMA7196'):
    v,f=part(byid(i));d=g.at(k['V'],v)*10;print(byid(i)['n'],'volume x',round(vol(v+d,f)/vol(v,f),2),'moves mm',np.linalg.norm(d.mean(0)).round(1))
