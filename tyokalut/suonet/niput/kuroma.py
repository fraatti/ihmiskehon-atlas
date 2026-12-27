# kuroma.py <dir>: OPTIONAL. The skin fold behind the root of the penis is brought forward over the spermatic cords (z 728-768 mm); measured, not applied by default -> ../kuroma.json
from lib import *;import sys;d=D(sys.argv[1]);X=d.X;xs=X[sl(SKIN)].copy();x0=xs.copy();fs=tri(SKIN);CP=[ID[i] for i in('FMA19235','FMA19236','Z4139b','Zb2ef8','Z50af3','Za3790','Z9efca','Z6d2a9')]
q=np.concatenate([X[sl(k)] for k in CP]);q=q[(np.abs(q[:,0])<34)&(q[:,2]>722)&(q[:,2]<775)];z0=sd(q,xs,fs)[0];print('ennen: ulkona',(z0>0).sum(),'/',len(q),'suurin %.1f'%z0.max())
fn=np.cross(xs[fs[:,1]]-xs[fs[:,0]],xs[fs[:,2]]-xs[fs[:,0]]);vn=np.zeros_like(xs);[np.add.at(vn,fs[:,i],fn) for i in range(3)];_,wi=np.unique(np.round(xs*50),axis=0,return_inverse=True);wi=wi.ravel();a=np.zeros((wi.max()+1,3));np.add.at(a,wi,vn);vn=a[wi]/np.linalg.norm(a[wi],axis=1,keepdims=True).clip(1e-9)
# wall of the body behind the cord: faces forward
wall=(np.abs(xs[:,0])<44)&(xs[:,2]>731)&(xs[:,2]<790)&(vn[:,1]<-.25)&(xs[:,1]>-152)&(xs[:,1]<-120);print('seinän pisteitä',wall.sum())
sst=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1));o=q[z0>-1.5]
for it in range(6):
    z=sd(q,xs,fs)[0];o=q[z>-1.];print(' ',it,(z>0).sum(),'suurin %.1f'%z.max())
    if not len(o):break
    w=np.flatnonzero(wall);u=np.zeros(len(w))
    for i,v in enumerate(w):
        r=np.hypot(xs[v,0]-o[:,0],xs[v,2]-o[:,2]);need=np.maximum(0,xs[v,1]-(o[:,1]-1.));u[i]=(need*(1-sst((r-3)/11))).max() if len(o) else 0
    xs[w,1]-=u
m=np.linalg.norm(xs-x0,axis=1);z=sd(q,xs,fs)[0];print('jälkeen: ulkona',(z>0).sum(),'suurin %.1f'%z.max(),'siirtyneitä ihon pisteitä',(m>.05).sum(),'enint %.1f mm'%m.max())
fn1=np.cross(xs[fs[:,1]]-xs[fs[:,0]],xs[fs[:,2]]-xs[fs[:,0]]);A0=np.linalg.norm(fn,axis=1);A1=np.linalg.norm(fn1,axis=1);t=(m[fs]>.05).any(1);print('kääntyneitä kolmioita',(((fn*fn1).sum(1)<0)&t&(A0>.05)).sum(),'/',t.sum());a[:]=0;[np.add.at(a,wi[fs[:,i]],fn1) for i in range(3)];n1=a[wi]/np.linalg.norm(a[wi],axis=1,keepdims=True).clip(1e-9)
i=np.flatnonzero(m>.05);raw=d.raw[sl(SKIN)][i];new=raw.copy();new[:,:6]=np.round((xs[i]-LO)/SC*65535).astype('<u2').view('u1').reshape(-1,6);sg=np.sign(((raw[:,8:11].copy().view('i1')/127.)*vn[i]).sum());new[:,8:11]=np.round(sg*n1[i]*127).astype('i1').view('u1');json.dump(dict(vanha=[bytes(r[:6]).hex() for r in raw],uusi=[bytes(r[:11]).hex() for r in new]),open(H+'kuroma.json','w'))
