import numpy as np,json,pickle,re,os,igl,trimesh,base64,gzip,struct
from scipy.spatial import cKDTree
T='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/'
P=json.load(open(T+'j/data/osat.json'))['parts']; ix=json.load(open(T+'d/ix.json'))
V=np.fromfile(T+'d/v.bin',np.float32).reshape(-1,3); F=np.fromfile(T+'d/f.bin',np.uint32).reshape(-1,3)
def mesh(k): a,n,b,m=ix[k]; return V[a:a+n].astype(float),F[b:b+m].astype(int)
ID={p['id']:i for i,p in enumerate(P)}
def dist(q,k): v,f=mesh(k); d,i,c=igl.point_mesh_squared_distance(q,v,f.astype(np.int64)); return np.sqrt(d),i,c
NAMES={}
for i,p in enumerate(P): NAMES.setdefault(p['n'],[]).append(i)
def load_areas(f):
    b=gzip.decompress(base64.b64decode(json.load(open(f))['data'])); n=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+n]); B=np.frombuffer(b,np.uint8); o=4+n; nv=sum(a[3] for a in h['a']); nt=sum(a[4] for a in h['a']); X=[]
    for c in range(3):
        z=B[o:o+nv].astype(int)|(B[o+nv:o+2*nv].astype(int)<<8); o+=nv*2; s=(z>>1)^-(z&1); out=[]; i=0
        for a in h['a']: out.append((np.cumsum(s[i:i+a[3]])&65535)*h['q']+h['lo'][c]); i+=a[3]
        X.append(out)
    z=B[o:o+nt*3].astype(int)|(B[o+nt*3:o+nt*6].astype(int)<<8); L=[]; i=0
    for j,a in enumerate(h['a']):
        f=[];hi=0
        for d in z[i:i+a[4]*3]:
            f.append(hi-d)
            if d==0: hi+=1
        i+=a[4]*3; L.append(dict(bone=a[0],r=a[1],m=a[2],v=np.stack([X[c][j] for c in range(3)],1),f=np.array(f).reshape(-1,3),raw=a))
    return h,L
