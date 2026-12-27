"""mittaa.py <decoded dir> <out.npz>: edge stretch, collapsed and flipped triangles of every soft part over all poses (as.f32)"""
import sys;from lib import *;from multiprocessing import Pool
o=load(sys.argv[1]);B,N=poses();SK=['skin','muscle','lig','artery','vein','nervep','lymf','cart']
def one(k):
    p=o.P[k];x=o.X[sl(o,k)];w=o.W[sl(o,k)];f=tri(o,k)
    if p['s'] not in SK or not len(f): return None
    e=edges(f);l0=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1);ok=l0>.4;e=e[ok];l0=l0[ok];n0=np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]);a0=np.linalg.norm(n0,axis=1);ft=a0>.2
    R=np.ones(len(e),np.float32);vb=np.ones(len(x),np.float32);per=np.zeros((len(B),4),np.float32);worst=np.zeros(len(e),np.int32);Ab=np.ones(len(f),np.float32)
    dom=w[f[:,0],0];
    M=[x]
    for b in range(len(B)):
        y=pose(x,w,B[b]);r=np.linalg.norm(y[e[:,0]]-y[e[:,1]],axis=1)/l0;m=r>R;R[m]=r[m];worst[m]=b
        n=np.cross(y[f[:,1]]-y[f[:,0]],y[f[:,2]]-y[f[:,0]])
        # flipped: normal turned against the rest normal carried by the blended rotation of the first corner
        W=dense(w[f[:,0]]) if b==0 else W;Q=np.einsum('nk,kij->nij',W,B[b][:,:,:3]);t=np.einsum('nij,nj->ni',Q,n0);fl=ft&((n*t).sum(1)<0)
        per[b]=[(r>2.5).sum(),((r>2.5)*l0).sum(),fl.sum(),(r-1).max()+1 if len(r) else 1]
    np.maximum.at(vb,e[:,0],R);np.maximum.at(vb,e[:,1],R);return per,vb,int((R>2.5).sum()),float(R.max()) if len(R) else 1,int(worst[R.argmax()]) if len(R) else 0,len(e)
if __name__=='__main__':
    with Pool(3) as po: r=po.map(one,range(len(o.P)),chunksize=8)
    V=np.ones(len(o.X),np.float32);PER=np.zeros((len(o.P),len(B),4),np.float32);S={}
    for k,q in enumerate(r):
        if q is None: continue
        PER[k]=q[0];V[sl(o,k)]=q[1];p=o.P[k];s=S.setdefault(p['s'],[0,0,0,0]);s[0]+=q[0][:,0].sum();s[1]+=q[2];s[2]+=q[0][:,2].sum();s[3]+=q[5]
    np.savez_compressed(sys.argv[2],vb=V,per=PER)
    for s,v in S.items(): print('%-8s edges %7d | ever >2.5x %6d | edge-poses >2.5x %8d | flipped tri-poses %8d'%(s,v[3],v[1],v[0],v[2]))
    L=sorted([(q[2],round(q[3],1),o.P[k]['en'] or o.P[k]['n'],o.P[k]['e'],N[q[4]][:2]) for k,q in enumerate(r) if q],key=lambda z:-z[0])[:45]
    for l in L: print(*l)
