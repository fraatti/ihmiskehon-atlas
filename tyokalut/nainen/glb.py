"""Own minimal GLB reader (no Draco). load(path)->[(name,parents,v world Nx3,f Mx3)]"""
import json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(path):
    b=open(path,'rb').read();assert b[:4]==b'glTF'
    n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);o=20+n;ln=struct.unpack('<I',b[o:o+4])[0];B=b[o+8:o+8+ln]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']];s=v.get('byteStride') or t.itemsize*c;o=v.get('byteOffset',0)+a.get('byteOffset',0)
        r=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',offset=o,count=s*(a['count']-1)+t.itemsize*c),(a['count'],t.itemsize*c),(s,1))
        return np.ascontiguousarray(r).view(t).reshape(-1,c)
    out=[]
    def mat(n):
        if 'matrix' in n:return np.array(n['matrix'],float).reshape(4,4).T
        M=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        M[:3,:3]=R*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
    def rec(i,P,par):
        n=g['nodes'][i];M=P@mat(n)
        if 'mesh' in n:
            V=[];F=[];k=0
            for p in g['meshes'][n['mesh']]['primitives']:
                v=acc(p['attributes']['POSITION']).astype(float);f=acc(p['indices']).astype(np.int64).reshape(-1,3);V.append(v);F.append(f+k);k+=len(v)
            v=np.concatenate(V)@M[:3,:3].T+M[:3,3];f=np.concatenate(F)
            if np.linalg.det(M[:3,:3])<0:f=f[:,::-1]
            u,ix=np.unique(np.round(v,7),axis=0,return_inverse=True);f=ix.reshape(-1)[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
            out.append((n.get('name',str(i)),par,u,f))
        for c in n.get('children',[]):rec(c,M,par+[n.get('name',str(i))])
    for r in g['scenes'][g.get('scene',0)]['nodes']:rec(r,np.eye(4),[])
    return out
