"""round vessels back into osat/ : python tuo1.py x2"""
import sys;f_=sys.argv[1];sys.argv=['x','hand'];from ker import *;import os
LO=json.load(open(W+'/lo.json'));Y=np.fromfile(W+'/'+f_).reshape(-1,3)
for m in M:
    f='osat/%s.json'%m['id']
    if m['s'] in('artery','vein','nervep','lymf') and os.path.exists(f):
        z=json.load(open(f));v=Y[m['v0']:m['v0']+m['v']];raw=np.array(z['raw'],np.uint8).reshape(-1,16);u=np.round((v-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2');raw[:,:6]=np.ascontiguousarray(u).view(np.uint8).reshape(-1,6)
        t=np.array(z['F']).reshape(-1,3);n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);_,k=np.unique(X[m['v0']:m['v0']+m['v']].round(3),axis=0,return_inverse=True);k=k.ravel();N=np.zeros((k.max()+1,3));[np.add.at(N,k[t[:,c]],n) for c in range(3)];N=(N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None])[k]
        raw[:,8:11]=np.round(N*127).astype(np.int8).view(np.uint8);z['V']=v.round(3).ravel().tolist();z['raw']=raw.ravel().tolist();json.dump(z,open(f,'w'))
