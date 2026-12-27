from sauma import *;import trimesh
v,f=P['Ze742a'];k=1
u,i=np.unique(v.round(2),axis=0,return_inverse=True);i=i.ravel();g=i[f]
d2,fi,cp=igl.point_mesh_squared_distance(u,*w);d=np.sqrt(d2);sd=igl.signed_distance(u,*w,sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
c=np.array([22,-122,1238.]);h=np.linalg.norm(u-c,axis=1);print('alareuna: matka seinään',np.sort(d[h<np.percentile(h,30)]).round(1)[::6])
lowest=np.percentile(h,4);wt=1-np.clip((h-lowest)/16,0,1);wt=wt*wt*(3-2*wt);mv=(cp-u);l=np.linalg.norm(mv,axis=1)[:,None]+1e-9;mv=mv/l*np.minimum(np.where(sd[:,None]>-.3,l+.5,0),4.5)*wt[:,None]*(d<7)[:,None]
import scipy.sparse as sp
e=np.unique(np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1),axis=0);n=len(u);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();L=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
for _ in range(2):mv=.5*mv+.5*(L@mv)
y=u+mv;print('siirto enintään',np.linalg.norm(mv,axis=1).max().round(1),'matka nyt',np.sort(np.sqrt(igl.point_mesh_squared_distance(y,*w)[0])[h<np.percentile(h,30)]).round(1)[::6])
N=trimesh.Trimesh(y,g,process=False).vertex_normals;O=trimesh.Trimesh(u,g,process=False).vertex_normals
m=json.load(open(S+'../site/data/osat.json'));np.c_[y[i],N[i]].astype('<f4').tofile(S+'runko.f32');print(trimesh.Trimesh(y,g,process=False).volume>0)
