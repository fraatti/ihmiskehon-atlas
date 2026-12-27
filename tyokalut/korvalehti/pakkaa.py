import numpy as np,trimesh,sys
S='/tmp/claude-0/s/453578437598/scratchpad/ulkokorva/tulos/'
z=np.load(S+'korvalehti_anatominen_L.npz');v,f,n=z['v'].astype('f4'),z['f'].astype('u4'),z['n'].astype('f4')
m=trimesh.Trimesh(v,f,process=False)
fn=(m.face_normals*n[f].mean(1)).sum(1).mean();print('suunta',fn)
rng=np.random.default_rng(1);N=128;d=rng.normal(size=(N,3));d/=np.linalg.norm(d,axis=1)[:,None]
occ=np.zeros(len(v));w=np.zeros(len(v))
for k in d:
    c=n@k;i=c>.05;o=v[i]+n[i]*.05
    h=m.ray.intersects_any(o,np.repeat(k[None],i.sum(),0));occ[i]+=c[i]*(~h);w[i]+=c[i]
a=np.clip(occ/w,0,1);print('ao',a.min(),a.mean())
np.savez(S+'pakattava.npz');open(S+'v.bin','wb').write(v.tobytes());open(S+'f.bin','wb').write(f.tobytes());open(S+'n.bin','wb').write((np.clip(n,-1,1)*127).round().astype('i1').tobytes());open(S+'a.bin','wb').write((a*255).round().astype('u1').tobytes())
