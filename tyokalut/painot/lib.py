import json,os,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
class A: pass
def load(d,site=None):
    o=A();o.M=json.load(open((site or H+'/../site0')+'/data/osat.json'));o.P=o.M['parts'];V=np.fromfile(d+'/a.v',np.uint8).reshape(-1,16);o.W=np.fromfile(d+'/a.w',np.uint8).reshape(-1,8);F=np.fromfile(d+'/a.i','<u4').reshape(-1,3)
    o.V=V;o.vo=np.cumsum([0]+[p['v'] for p in o.P]);o.fo=np.cumsum([0]+[p['f']//3 for p in o.P]);o.X=(V[:,:6].copy().view('<u2').astype(np.float64)/65535*o.M['sc']+np.array(o.M['lo'])).astype(np.float32);o.F=F
    o.k={p['id']:i for i,p in enumerate(o.P)};o.en={}
    for i,p in enumerate(o.P): o.en.setdefault(p['en'] or p['n'],[]).append(i)
    return o
def sl(o,k): return slice(o.vo[k],o.vo[k+1])
def tri(o,k): return o.F[o.fo[k]:o.fo[k+1]].astype(np.int64)
G=json.load(open(H+'/../site0/data/luusto.json'))['groups'];GN=[g['n'] for g in G];GI={n:i for i,n in enumerate(GN)};NG=len(GN)
def poses(f=H+'/as'): return np.fromfile(f+'.f32',np.float32).reshape(-1,NG,3,4),json.load(open(f+'.json'))
def dense(w):
    D=np.zeros((len(w),NG),np.float32);r=np.arange(len(w))
    for k in range(4): np.add.at(D,(r,w[:,k]),w[:,4+k]/255.)
    return D
def enc(W):
    j=np.argsort(-W,1,kind='stable')[:,:4];w=np.take_along_axis(W,j,1);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);j=np.where(q>0,j,0);return np.concatenate([j,q],1).astype(np.uint8)
def pose(x,w,B): # x (n,3), w (n,8) or dense (n,NG), B (NG,3,4)
    h=np.c_[x,np.ones(len(x),np.float32)].astype(np.float32)
    if w.shape[1]==8: M=sum((w[:,4+k,None]/np.float32(255))*B.reshape(NG,12)[w[:,k]] for k in range(4))
    else: M=w@B.reshape(NG,12)
    return np.einsum('nij,nj->ni',M.reshape(-1,3,4),h)
def edges(f):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);return np.unique(np.sort(e,1),axis=0)
