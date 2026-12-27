"""Does the skin come through the shorts when the body ages? At rest, with the displacement of the skin shader (ageF, body part) at full age."""
from lib import *;import trimesh,sys;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
o=load(H+'/d8');k=o.k['FMA7163'];X=o.X[sl(o,k)].astype(float);V=o.V[sl(o,k)];F=tri(o,k)
b=open(H+'/../housut.bin','rb').read();n,m=np.frombuffer(b,'<u4',2);C=np.frombuffer(b,np.uint8,n*16,8).reshape(-1,16);r=C[:,:6].copy().view('<u2')/65535*o.M['sc']+np.array(o.M['lo']);q=np.frombuffer(b,'<u2',m,8+n*24).reshape(-1,3).astype(int)
fb=lambda V:V[:,12:15].copy().view(np.int8).astype(float)
nr=lambda V:V[:,8:11].copy().view(np.int8)/127.
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def age(q,wx,wy):
    y=q[:,2];z=-q[:,1];ws=ss(770,1000,y)*(1-ss(1080,1290,y))*(1-ss(150,175,abs(q[:,0])));loc=np.where(y<=990,.55+.45*ss(890,990,y),1)*(1+.9*np.exp(-(y-1072)**2/2800)*ss(90,150,z));f=wx+(wy*loc-wx)*ws;h=wx+(min(wy,1)-wx)*ss(770,1290,y);return np.c_[f,f,h]
EXT=float(sys.argv[1]) if len(sys.argv)>1 else 0;K=o.M.get('ika',.2155) if hasattr(o.M,'get') else .2155
t=np.clip((X[:,1]+60)/80,0,1);hou=np.minimum(X[:,2]-588,962-X[:,2]+14*t*t*(3-2*t));Z=np.nonzero((hou>1)&(hou<18)&(abs(X[:,0])<190))[0];u=X[Z,2]>800
for name,wx,wy,ax in(('30 years',0,.2,0),('45',0,1.26,.27),('55',.07,1.59,.45),('65',.21,2.12,.64),('75',.52,1.82,.82),('85',1,1,1)):
    A=X+fb(V)*K*age(X,wx,wy);c=r+fb(C)*K*age(r,wx,wy)+nr(C)*EXT*max(wx,min(wy,1)) # EXT: mm the cloth stands off further with age
    N=np.asarray(trimesh.Trimesh(A,F,process=False).vertex_normals)[Z];l,ri,_=RMI(trimesh.Trimesh(c,q,process=False)).intersects_location(A[Z]+N*60,-N,multiple_hits=False);d=np.full(len(Z),np.nan);d[ri]=60-np.linalg.norm(l-(A[Z]+N*60)[ri],axis=1);d[d<-35]=np.nan
    for a,s in((u,'waist'),(~u,'hem')): print(name,s,'clearance mm min %.1f med %.1f'%tuple(np.nanpercentile(d[a],[0,50])),'under 0:',(d[a]<0).sum(),'no cloth',np.isnan(d[a]).sum(),'of',a.sum())
