# 5: skin: fewer triangles, then the new surface left by the cut is made smooth (it was never seen), measured skin is not moved
from taivuta import *;import subprocess,sys,scipy.sparse as sp,scipy.sparse.linalg as sl,time
t0=time.time();what=sys.argv[1];K=int(sys.argv[2]);Z_=np.load(what+'_n.npz');v,f=Z_['v'],Z_['f'];v.astype('<f4').tofile(what+'.sv');f.astype('<u4').tofile(what+'.si')
subprocess.run(['node','-e',f"""const fs=require('fs');import('../npm/node_modules/meshoptimizer/index.module.js').then(async({{MeshoptSimplifier:S}})=>{{await S.ready;const rd=f=>new Uint8Array(fs.readFileSync(f)).buffer;const a=S.simplify(new Uint32Array(rd('{what}.si')),new Float32Array(rd('{what}.sv')),3,{K}*3,1.2,['ErrorAbsolute']);fs.writeFileSync('{what}.so',a[0]);console.log(a[0].length/3,a[1])}})"""],check=True)
f=np.fromfile(what+'.so','<u4').reshape(-1,3).astype(int);u,i=np.unique(f,return_inverse=True);v=v[u];f=i.reshape(-1,3)
# distance to the old surface tells what is new
from scipy.spatial import cKDTree;import igl
old=[p for p in asento.W['parts'] if p['en']==('skin' if what=='iho' else 'subcutaneous fat')][0];d=np.sqrt(igl.point_mesh_squared_distance(v,old['V'],old['F'].astype(np.int64))[0]);n=len(v)
e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();new=d>(1.1 if what=='iho' else 1.6)
D=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
for _ in range(2):new=(D@new.astype(float))>.6 # specks out
for _ in range(4):new=(A@new.astype(float)>0)|new
print(what,n,len(f),'uutta pintaa',new.sum(),time.time()-t0,flush=True)
np.savez(what+'_s.npz',v=v,f=f,new=new)
