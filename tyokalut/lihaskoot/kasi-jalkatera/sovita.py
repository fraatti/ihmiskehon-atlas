"""the old muscle mesh, with its fine relief, is drawn onto the new shape: python sovita.py id,id,... [finest smoothing mm]  (right side ids)
The displacement is even along the surface, so the place, fullness and size are new and the fine shape is that of the old model."""
import sys;ids=sys.argv[1].split(',');FIN=float(sys.argv[2]) if len(sys.argv)>2 else 5.;sys.argv=['x','hand'];from verkot import attrs;import siisti_apu as S;from siisti_apu import *
import scipy.sparse as sp
def samp(v,t,s=.4):
    q=v[t];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(n,axis=1);r=np.random.default_rng(0);k=r.choice(len(q),int(a.sum()/2/s**2)+50,p=a/a.sum());b=r.random((len(k),2));b[b.sum(1)>1]=1-b[b.sum(1)>1];return q[k,0]+b[:,:1]*(q[k,1]-q[k,0])+b[:,1:]*(q[k,2]-q[k,0]),n[k]/a[k][:,None]
def nr(v,t): n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.zeros_like(v);[np.add.at(N,t[:,c],n) for c in range(3)];return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def vv(x,t): return np.einsum('ij,ij->',x[t[:,0]],np.cross(x[t[:,1]],x[t[:,2]]))/6e3
for i in ids:
    o,t=mesh(B[i]);tv,tf=V[i],F[i]; _,a,k=np.unique(o.round(3),axis=0,return_index=True,return_inverse=True);k=k.ravel();o=o[a];t=k[t];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])]
    if vv(o,t)<0: t=t[:,::-1]
    if vv(tv,tf)<0: tf=tf[:,::-1]
    P,PN=samp(tv,tf);g=vv(tv,tf);T6=cKDTree(np.c_[P,PN*2.5]);E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);l=np.maximum(np.linalg.norm(o[E[:,0]]-o[E[:,1]],axis=1),.4);n=len(o)
    A=sp.coo_matrix((np.r_[1/l,1/l],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr()
    # bundles of one muscle move together: a point also follows its close neighbours in space
    G=cKDTree(o).sparse_distance_matrix(cKDTree(o),2.,output_type='coo_matrix').tocsr();G.data=.25*np.exp(-G.data);A=A+G;L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1e-9))@A;h2=np.median(l)**2
    d=np.zeros_like(o)
    for s in (20,20,16,12,12,9,9,7,7,FIN,FIN,FIN,FIN):
        s=max(s,FIN)
        for _ in range(3):
            y=o+d;N=nr(y,t);q=T6.query(np.c_[y,N*2.5])[1];u=P[q]-y
            # and back: places of the new surface that nothing reaches draw the nearest points
            j=cKDTree(np.c_[y,N*2.5]).query(np.c_[P,PN*2.5])[1];b=np.zeros_like(y);c=np.zeros(n);np.add.at(b,j,P-y[j]);np.add.at(c,j,1);m=c>0;u[m]=.5*u[m]+.5*b[m]/c[m][:,None]
            w=d+u
            for _ in range(int(np.clip((s**2)/h2/2,2,250))): w=.3*w+.7*(L@w)
            d=w
    y=o+d
    for _ in range(5):
        N=nr(y,t);ar=np.linalg.norm(np.cross(y[t[:,1]]-y[t[:,0]],y[t[:,2]]-y[t[:,0]]),axis=1).sum()/2;y=y+N*np.clip((g-vv(y,t))*1e3/ar,-.5,.5)
    e1=cKDTree(P).query(y)[0];e2=cKDTree(samp(y,t)[0]).query(P)[0];print(i,B[i]['n'],'vanha %.2f tavoite %.2f nyt %.2f'%(vv(o,t),g,vv(y,t)),'ero mm %.2f 95%% %.2f max %.2f | %.2f %.2f %.2f'%(e1.mean(),np.quantile(e1,.95),e1.max(),e2.mean(),np.quantile(e2,.95),e2.max()),flush=True)
    j=L_[(B[i]['n'],'L')] if 'L_' in globals() else {(m['n'],m['e']):m['id'] for m in M}[(B[i]['n'],'L')];o1=OFF['hand' if y[:,2].mean()>500 else 'foot']
    for a_,x,f in((i,y,t),(j,y*MIR-o1,t[:,::-1])):
        raw,w1=attrs(B[a_],x,f);z=Z[a_];z.update(V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=f.ravel().tolist());json.dump(z,open('osat/%s.json'%a_,'w'));json.dump(z,open('varm/osat4/%s.json'%a_,'w'))
