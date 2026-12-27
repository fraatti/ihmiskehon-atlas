import json,numpy as np,trimesh,igl;from scipy.spatial import cKDTree;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
S='/tmp/claude-0/s/453578437598/scratchpad/as/';J=json.load(open(S+'iho0.json'));raw=np.fromfile(S+'iho0.v',np.uint8).reshape(-1,16);w=np.fromfile(S+'iho0.w',np.uint8).reshape(-1,8);f0=np.fromfile(S+'iho0.i0','<u4').reshape(-1,3).astype(int);lo=np.array(J['lo']);v=raw[:,:6].copy().view('<u2')*J['sc']/65535+lo
Z=np.load(S+'pussi.npz');gone=np.unique(f0[~Z['main']]);m=trimesh.Trimesh(Z['v'],Z['f'],process=False)
fm=f0[Z['main']]
import subprocess;np.asarray(m.vertices,'<f4').tofile(S+'pu.v');np.asarray(m.faces,'<u4').tofile(S+'pu.i')
subprocess.run(['node','-e',"""const fs=require('fs');import('../npm/node_modules/meshoptimizer/index.module.js').then(async({MeshoptSimplifier:S})=>{await S.ready;const v=new Float32Array(new Uint8Array(fs.readFileSync('pu.v')).buffer),x=new Uint32Array(new Uint8Array(fs.readFileSync('pu.i')).buffer);const a=S.simplify(x,v,3,4500*3,.35,['ErrorAbsolute'])[0],b=S.simplify(a,v,3,1100*3,1.5,['ErrorAbsolute'])[0];fs.writeFileSync('pu.a',a);fs.writeFileSync('pu.b',b);console.log(a.length/3,b.length/3)})"""],cwd=S,check=True)
a=np.fromfile(S+'pu.a','<u4').reshape(-1,3);b=np.fromfile(S+'pu.b','<u4').reshape(-1,3);us=np.unique(np.r_[a.ravel(),b.ravel()]);mp=-np.ones(len(m.vertices),int);mp[us]=np.arange(len(us));a,b=mp[a],mp[b];q=np.array(m.vertices)[us];n=np.array(m.vertex_normals)[us];bd=Z['body'][us]
t0=cKDTree(v[np.unique(fm)]);ids=np.unique(fm)
d,c,fc=igl.signed_distance(q,v,fm.astype(np.int64))[:3] if False else (None,None,None)
e=np.sort(np.concatenate([a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]]),1);uq,cn=np.unique(e,axis=0,return_counts=True);rim=np.unique(uq[cn==1]);T=trimesh.Trimesh(v,fm,process=False)
r=igl.point_mesh_squared_distance(q,v,fm.astype(np.int64));cl=r[2];fi=r[1];nb=T.face_normals[fi]
q[rim]=cl[rim]-nb[rim]*.35 # the edge dives just under the skin of the body
nr=np.minimum(1,np.maximum(0,(6-bd)/6))[:,None];k,j=t0.query(q);nn=np.stack([raw[ids[j]].view(np.int8)[:,8+i]/127. for i in range(3)],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;n=n*(1-nr)+nn*nr;n/=np.linalg.norm(n,axis=1)[:,None]
A=trimesh.Trimesh(np.r_[v,q],np.r_[fm,a+len(v)],process=False);R=RM(A);rs=np.random.default_rng(1);K=48;g=rs.normal(size=(K,3));g/=np.linalg.norm(g,axis=1)[:,None];D=n[:,None]+g[None]*.98;D/=np.linalg.norm(D,axis=2)[:,:,None];P=np.repeat(q+n*.6,K,0);D=D.reshape(-1,3);h=R.intersects_first(P,D);loc=np.where(h>=0,np.linalg.norm(A.triangles_center[h]-P,axis=1),1e9);ao=1-((loc<45)*np.clip(1-loc/45,0,1)).reshape(-1,K).mean(1)*1.0
o=np.zeros((len(q),16),np.uint8);o[:,:6]=np.round((q-lo)/J['sc']*65535).astype('<u2').view(np.uint8).reshape(-1,6);ab=np.clip(ao*255,60,255).astype(np.uint8);o[:,6]=ab;o[:,7]=ab;o[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8);o[:,11]=40
ow=np.zeros((len(q),8),np.uint8);ow[:,4]=255;pr=bd<5;ow[pr]=w[ids[j[pr]]]
W0=lambda x:x
f1=np.fromfile(S+'iho0.i1','<u4').reshape(-1,3).astype(int);g1=np.isin(f1,gone).any(1);print('kevyt pois',g1.sum(),'uusia pisteitä',len(q),'ao',ab.min(),int(ab.mean()))
np.r_[raw,o].tofile(S+'iho.v');np.r_[w,ow].tofile(S+'iho.w');np.r_[fm,a+len(v)].astype('<u4').tofile(S+'iho.i0');np.r_[f1[~g1],b+len(v)].astype('<u4').tofile(S+'iho.i1')
va=np.fromfile(S+'../varmuus/vanha_ennen_pussi.bin',np.uint8);assert len(va)==len(v)*4;np.r_[va,np.zeros(len(q)*4,np.uint8)].tofile(S+'../site/data/vanha.bin')
