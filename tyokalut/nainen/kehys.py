import zipfile,numpy as np,pickle,sys
from scipy.spatial import cKDTree
z=zipfile.ZipFile('lataukset/du_vhf/Final 3D STL Models-stl.zip');dt=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
print(z.read('Final 3D STL Models-stl/README.txt').decode('latin1')[:2500])
def stl(n):return np.frombuffer(z.read('Final 3D STL Models-stl/'+n),dt,offset=84)['v'].reshape(-1,3).astype(float)
D=pickle.load(open('data/hra.pkl','rb'));T=lambda v:np.stack([1000*v[:,0],-1000*v[:,2]-60,1000*v[:,1]+795],1)
def hra(k,pat):return np.concatenate([T(v) for n,_,v,f in D[k] if any(p in n for p in pat)])
rng=np.random.default_rng(0);sub=lambda v,n=6000:v[rng.choice(len(v),min(n,len(v)),False)]
def fit(a,b):
    ca,cb=a.mean(0),b.mean(0);U,S,V=np.linalg.svd((a-ca).T@(b-cb));d=np.sign(np.linalg.det(V.T@U.T));R=V.T@np.diag([1,1,d])@U.T;return R,cb-R@ca
def icp(a,b,R0):
    a=sub(a);t=cKDTree(b);R=R0;x=a@R.T;s=b.mean(0)-x.mean(0)
    for i in range(80):
        y=a@R.T+s;d,j=t.query(y);m=d<=np.percentile(d,85);R,s=fit(a[m],b[j[m]])
    d=t.query(a@R.T+s)[0];return R,s,np.percentile(d,[50,90])
P=np.concatenate([stl(f'{s}/VHF_{s}_Bone_Pelvis_smooth.stl') for s in('Left','Right')]+[stl('Left/VHF_Left_Bone_Sacrum_smooth.stl')]);print('DU lantio',P.min(0).round(),P.max(0).round())
H=hra('VH_F_Pelvis',['compact','sacrum']);print('HRA',H.min(0).round(),H.max(0).round())
best=None
import itertools
for p in itertools.permutations(range(3)):
    for s in itertools.product([1,-1],repeat=3):
        R=np.zeros((3,3));R[range(3),p]=s
        if np.linalg.det(R)<0:continue
        r=icp(sub(P,1500),H,R)
        if best is None or r[2][0]<best[2][0]:best=r
R,s,e=icp(P,H,best[0]);print('jäykkä',R.round(3).tolist(),s.round(1).tolist(),'virhe mm p50,p90',e.round(2))
np.savez('data/du_hra.npz',R=R,s=s)
for n,k,p in(('Left/VHF_Left_Bone_Femur_smooth.stl','VH_F_Knee_L',['femur_L']),('Right/VHF_Right_Bone_Femur_smooth.stl','VH_F_Knee_R',['femur_R']),('Left/VHF_Left_Bone_Tibia_smooth.stl','VH_F_Knee_L',['tibia']),('Right/VHF_Right_Bone_Tibia_smooth.stl','VH_F_Knee_R',['tibia'])):
    a=stl(n)@R.T+s;b=hra(k,p);d=cKDTree(b).query(sub(a))[0];print(n[5:30],'HRA:n kanssa mm',np.percentile(d,[50,90]).round(1),'z',a[:,2].min().round(),a[:,2].max().round(),'HRA z',b[:,2].min().round(),b[:,2].max().round())
import sys;sys.path.insert(0,'skriptit');import glb
v=T(glb.load('lataukset/hra_vhf/VH_F_Skin_v1.1.glb')[0][2]);t=cKDTree(v)
