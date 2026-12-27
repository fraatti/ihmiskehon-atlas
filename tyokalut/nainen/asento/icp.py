import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/as')
from lib import *;from scipy.spatial import cKDTree;from scipy.spatial.transform import Rotation as R;from multiprocessing import Pool;import pickle
M=mies();W=nainen();F={p['en']:p['V'] for p in W['parts'] if p['s']=='bone'}
def pca(v):
    c=v.mean(0);u,s,vt=np.linalg.svd(v-c,full_matrices=False);
    if np.linalg.det(vt)<0:vt[2]*=-1
    return c,vt
def icp(n):
    a,b=M[n],F[n];rs=np.random.default_rng(0);a=a[rs.choice(len(a),min(1500,len(a)),False)];b=b[rs.choice(len(b),min(6000,len(b)),False)];b2=b[:1500];ca,A=pca(a);cb,B=pca(b);T=cKDTree(b);best=(9e9,)
    starts=[B.T@np.diag(s)@A for s in((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))]+[R.from_rotvec([0,0,t]).as_matrix() for t in(0,)]
    for k in range(-3,5): starts.append(R.from_rotvec(k*np.pi/4*B[0]).as_matrix()@starts[0]);starts.append(R.from_rotvec(k*np.pi/4*B[0]).as_matrix()@starts[1])
    for Q in starts:
        s=np.sqrt(((b-cb)**2).sum(1).mean()/((a-ca)**2).sum(1).mean());t=cb-s*Q@ca
        for it in range(60):
            x=s*a@Q.T+t;d,j=T.query(x);y=b[j];d2,j2=cKDTree(x).query(b2)
            X=np.r_[a,a[j2]];Y=np.r_[y,b2];mx,my=X.mean(0),Y.mean(0);U,D,Vt=np.linalg.svd((Y-my).T@(X-mx));E=np.diag([1,1,np.linalg.det(U@Vt)]);Q=U@E@Vt;s=(D*np.diag(E)).sum()/((X-mx)**2).sum();t=my-s*Q@mx
        e=np.sqrt((d**2).mean())+np.sqrt((d2**2).mean())
        if e<best[0]:best=(e,Q,s,t)
    return n,best
if __name__=='__main__':
    L=[n for n in F if n in M and not any(w in n for w in('toe','cuneiform','rib'))];print('ei miehellä',[n for n in F if n not in M])
    with Pool(4) as p:r=dict(p.map(icp,L,1))
    pickle.dump(r,open(S+'as/icp.pkl','wb'))
    for n,(e,Q,s,t) in r.items():
        v=R.from_matrix(Q).as_rotvec(degrees=True);print(f'{n:42s} virhe {e:5.1f} mitta {s:.2f} kulma {np.linalg.norm(v):5.0f}  {v.round()}')
