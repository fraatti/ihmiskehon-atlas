import json,struct,numpy as np
F='ext_src/amr/full_body'
b=open(F+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);bin_=b[20+n+8:]
man=json.load(open(F+'.json'))
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5121:'u1',5120:'i1',5123:'<u2'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0);sz=np.dtype(t).itemsize*c;st=v.get('byteStride',sz)
    r=np.lib.stride_tricks.as_strided(np.frombuffer(bin_,np.uint8,count=st*(a['count']-1)+sz,offset=o),(a['count'],sz),(st,1)).copy();return r.view(t).reshape(-1,c)
def system(k):
    nd=next(x for x in g['nodes'] if x.get('name')==k);p=g['meshes'][nd['mesh']]['primitives'][0]
    v=acc(p['attributes']['POSITION'])*1000;v=np.stack([v[:,0],-v[:,2],v[:,1]],1)   # to atlas axes, mm
    return v,acc(p['indices']).reshape(-1,3),acc(p['attributes']['_STRUCTURE']).ravel().round().astype(int)
