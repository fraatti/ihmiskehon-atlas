# sisa.py: point-in-mesh by ray parity (3 axes, majority), per closed component, with column prefilter; signed distance
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
def kompo(v,f):
    _,w=np.unique(np.round(v*50),axis=0,return_inverse=True);w=w.ravel();g=w[f];n=w.max()+1;e=np.concatenate([g[:,[0,1]],g[:,[1,2]]]);l=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(n,n)),directed=False)[1];return l[g[:,0]]
def comptri(D,ids):
    o=[]
    for i in ids:
        v,f=D[i];l=kompo(v,f)
        for c in np.unique(l):
            ff=f[l==c]
            if len(ff)>=8: a=v[ff];o.append((i,a.min((0,1)),a.max((0,1)),a,a.min(1),a.max(1)))
    return o
def near_(CT,lo,hi,m=25): return [c for c in CT if (c[1]<hi+m).all() and (c[2]>lo-m).all()]
def inside(p,CT):
    r=np.zeros(len(p),bool);who={};p=np.asarray(p,float)+np.array([1.3e-4,-2.1e-4,1.7e-4])
    for i,lo,hi,a,tl,th in CT:
        m=np.where((p>lo).all(1)&(p<hi).all(1))[0]
        if not len(m): continue
        Q0=p[m];vote=np.zeros(len(m),int);od=np.argsort(Q0[:,2]);m=m[od];Q0=Q0[od]
        for s in range(0,len(m),160):
            q=Q0[s:s+160];ql,qh=q.min(0),q.max(0);ov=(tl<qh)&(th>ql)
            for ax in range(3):
                u,w=(ax+1)%3,(ax+2)%3;K=np.flatnonzero(ov[:,u]&ov[:,w]&(th[:,ax]>ql[ax]))
                if not len(K): continue
                L,H=tl[K],th[K];M=(q[:,None,u]>L[None,:,u])&(q[:,None,u]<H[None,:,u])&(q[:,None,w]>L[None,:,w])&(q[:,None,w]<H[None,:,w])&(q[:,None,ax]<H[None,:,ax]);pi,ti=np.nonzero(M);A=a[K[ti]];x=q[pi]
                e=lambda j,k:(A[:,k,u]-A[:,j,u])*(x[:,w]-A[:,j,w])-(A[:,k,w]-A[:,j,w])*(x[:,u]-A[:,j,u])
                c=np.stack([e(1,2),e(2,0),e(0,1)],1);ok=(c>0).all(1)|(c<0).all(1);S=c.sum(1);z=(c*A[:,:,ax]).sum(1)/np.where(S==0,1,S);ok&=z>x[:,ax];vote[s:s+160]+=np.bincount(pi[ok],minlength=len(q))%2
        h=vote>=2;r[m[h]]=True
        if h.any(): who[i]=who.get(i,0)+int(h.sum())
    return r,who
class Este:
    """obstacle set near a region: signed distance (>0 outside) and the direction out"""
    def __init__(s,CT,lo,hi,dens=1.5,m=14,seed=1):
        s.C=near_(CT,lo,hi,m);rng=np.random.default_rng(seed);P=[np.zeros((0,3))]
        for c in s.C:
            a=c[3];k=((c[4]<hi+m)&(c[5]>lo-m)).all(1);a=a[k]
            if not len(a): continue
            A=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)+1e-9;n=max(30,int(A.sum()/2*dens));k=rng.choice(len(a),n,p=A/A.sum());r=rng.random((n,2));w=r.sum(1)>1;r[w]=1-r[w];P.append(a[k,0]+r[:,:1]*(a[k,1]-a[k,0])+r[:,1:]*(a[k,2]-a[k,0]))
        s.P=np.concatenate(P);s.t=cKDTree(s.P) if len(s.P) else None
    def d(s,q):
        if s.t is None: return np.full(len(q),99.),np.zeros((len(q),3))
        d,j=s.t.query(q);g=np.where(inside(q,s.C)[0],-1,1);u=(q-s.P[j])*g[:,None];return d*g,u/(np.linalg.norm(u,axis=1,keepdims=True)+1e-9)
