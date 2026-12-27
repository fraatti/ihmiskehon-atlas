import trimesh,json,numpy as np,pickle;from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as R
S='/tmp/claude-0/s/453578437598/scratchpad/korva/';L=lambda n:trimesh.load(S+f'm/ETA/{n}.ply');nz=lambda v:v/np.linalg.norm(v)
A={n:L(n) for n in('Scala_Vestibuli','Scala_Tympani','Tympanic_Drum','Malleus','Incus','Stapes','Cochlear_Vestibular_Nerve','Facial_Nerve','External_Auditory_Canal','Carotis','Chorda_Tympani','Sinus_Dura')}
c={n:m.centroid for n,m in A.items()};ec=A['External_Auditory_Canal'].vertices;st=c['Stapes']
sv=A['Scala_Vestibuli'].vertices;coch=c['Scala_Tympani'];can=sv[np.argsort(-np.linalg.norm(sv-coch,axis=1))[:4000]].mean(0)
med=nz(coch*.5+c['Cochlear_Vestibular_Nerve']*.5-ec.mean(0));ant=coch-can;ant=nz(ant-med*(ant@med));up=(c['Malleus']+c['Incus'])/2-c['Tympanic_Drum'];up=nz(up-med*(up@med));up2=nz(up-ant*(up@ant))
B=np.stack([med,ant,up2]);print('med',med.round(2),'ant',ant.round(2),'up',up.round(2),'up·ant',(up@ant).round(2),'det',np.linalg.det(B).round(2),'-> oikea' if np.linalg.det(B)<0 else '-> vasen')
print({n:(B@(v-st)).round(1).tolist() for n,v in c.items()})
P=np.fromfile(S+'mies.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile(S+'mies.idx','<u4').reshape(-1,3).astype(int);M={n:trimesh.Trimesh(P[a:a+k],F[x:x+y],process=True) for n,a,k,x,y in json.load(open(S+'mies.json'))}
q0=np.load(S+'luu.npy');side='right' if np.linalg.det(B)<0 else 'left';sx=-1 if side=='right' else 1
W=np.stack([[-sx,0,0],[0,-1,0],[0,0,1.]],1) # medial, anterior, up in the atlas
tb=M[f'{side} temporal bone'];rng=np.random.default_rng(0);pts,_=trimesh.sample.sample_surface(tb,30000,seed=0);t=cKDTree(pts)
# only the outer shell of the specimen: the cells inside have no counterpart
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
lu=trimesh.load(S+'m/ETA_luu.ply');idx=rng.choice(len(lu.faces),60000,replace=False);ce=lu.triangles_center[idx];nn=lu.face_normals[idx];hit=RM(lu).intersects_any(ce+nn*.05,nn);nn2=nz(np.array([1,1,1.]));o=~hit;q=ce[o];print('ulkopintaa',len(q));np.save(S+'ulko.npy',np.c_[q,nn[o]])
best=[]
ear=M['ear'].vertices;ear=ear[ear[:,0]*sx>0];print('korvalehti',ear.min(0).round(),ear.max(0).round())
Q0=W@B;c0=(tb.bounds[0]+tb.bounds[1])/2;cq=q.mean(0)
for dz in(-25,0,25):
  for r in(0,1,2,3,4,5,6):
    Q=R.from_rotvec([[0,0,0],[.35,0,0],[-.35,0,0],[0,.35,0],[0,-.35,0],[0,0,.35],[0,0,-.35]][r]).as_matrix()@Q0;T=c0-Q@cq+[0,0,dz]
    for it in range(70):
        x=q[::6]@Q.T+T;d,j=t.query(x);k=d<=np.quantile(d,.55 if it>20 else .75);a=q[::6][k];b=pts[j[k]];ma,mb=a.mean(0),b.mean(0);u,s,v=np.linalg.svd((b-mb).T@(a-ma));Q=u@np.diag([1,1,np.linalg.det(u@v)])@v;T=mb-Q@ma
    x=q@Q.T+T;d=np.sort(t.query(x)[0]);e=np.sort(cKDTree(x).query(pts)[0]);best.append((d[:int(.55*len(d))].mean()+e[:int(.5*len(e))].mean(),d[int(.55*len(d))],np.degrees(np.arccos((np.trace(Q@Q0.T)-1)/2)),Q,T))
best.sort(key=lambda b:b[0])
for b in best[:6]:
    Q,T=b[3],b[4];y=ec@Q.T+T;l=y[np.argsort(y[:,0]*sx)[-200:]].mean(0);print('virhe',round(b[0],2),'q55',round(b[1],2),'kierto',round(b[2],1),'jalustin',(Q@st+T).round(1),'käytävän ulkopää',l.round(1),'simpukka',(Q@coch+T).round(1))
pickle.dump((side,best[:6],B),open(S+'sovitus.pkl','wb'))
