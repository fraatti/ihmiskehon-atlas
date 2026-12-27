# Carves the 28 tooth sockets (built from each root plus the measured ligament width) into the jaw bones.
import sys,json,numpy as np;sys.path.insert(0,'../kiinni');sys.argv=['x']
import manifold3d as mf,trimesh,glob,os
from scipy.spatial import cKDTree
R='../tark/hampaat/valmis/rakennettu_kiinnitys_';m=json.load(open('../site/data/osat.json'))
raw=np.fromfile('raw.bin','u1');out={}
P=m['parts'];LO=np.array(m['lo']);SC=m['sc'];at=json.load(open('kohdat.json'))
def M_(v,f):
    t=trimesh.Trimesh(v,f,process=False);t.merge_vertices(merge_tex=True,merge_norm=True)
    if t.volume<0:t.invert()
    return mf.Manifold(mf.Mesh64(np.asarray(t.vertices,float),np.asarray(t.faces,np.uint64))) if hasattr(mf,'Mesh64') else mf.Manifold(mf.Mesh(np.asarray(t.vertices,'f4'),np.asarray(t.faces,'u4'))),t
for i,sides in ((146,['left_lower','right_lower']),(156,['right_upper']),(157,['left_upper'])):
    o=at[str(i)];V=np.frombuffer(raw[o['v']:o['v']+P[i]['v']*16].tobytes(),'<u2').reshape(-1,8)[:,:3]/65535*SC+LO;F=np.frombuffer(raw[o['f']:o['f']+P[i]['f']*4].tobytes(),'<u4').reshape(-1,3)
    J,t=M_(V,F);print(P[i]['n'],P[i]['e'],J.status(),'tilavuus',round(J.volume()),t.is_watertight)
    for f in sorted(glob.glob(R+'*.npz')):
        k=os.path.basename(f)[len('rakennettu_kiinnitys_'):-4]
        if not any(k.startswith(s) for s in sides):continue
        d=np.load(f);A,ta=M_(d['v_alveoli'],d['f_alveoli']);X=A^J;print(' ',k,A.status(),'kuoppa',round(A.volume()),'luussa',round(X.volume()));J=J-A
    r=J.to_mesh64() if hasattr(J,'to_mesh64') else J.to_mesh();v=np.asarray(r.vert_properties)[:,:3];f=np.asarray(r.tri_verts);print('  ->',len(v),len(f),J.volume());np.savez(f'leuka_{i}.npz',v=v,f=f)
