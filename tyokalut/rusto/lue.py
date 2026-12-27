import numpy as np,json,trimesh,os
H=os.path.dirname(os.path.abspath(__file__))+'/'
ix=json.load(open(H+'t/ix.json'));V=np.fromfile(H+'t/v.bin',np.float32).reshape(-1,3).astype(float);F=np.fromfile(H+'t/f.bin',np.uint32).reshape(-1,3).astype(int);A=np.fromfile(H+'t/a.bin',np.uint8).reshape(-1,16);W=np.fromfile(H+'t/w.bin',np.uint8).reshape(-1,8)
P=json.load(open(H+'site/data/osat.json'))['parts']
def raw(i): a,n,b,m=ix[i][:4]; return V[a:a+n],F[b:b+m]
def osa(i):
    v,f=raw(i); u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); f=inv.reshape(-1)[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; return trimesh.Trimesh(u,f,process=False)
def en(s): return next(i for i,p in enumerate(P) if p.get('en')==s)
