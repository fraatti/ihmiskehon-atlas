import sys; sys.path.insert(0,sys.path[0] or '.')
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/yht.py').read())
import trimesh
from scipy.spatial import cKDTree
A=[k for k in za if re.search(r'\.[oe]\d*[lr]$',k)]
par=sorted({za[k]['par'] for k in A}); print('ei vastinetta',[p for p in par if bone(p) is None])
print([p['en'] for p in P if p['s']=='cart' and 'cost' in p['en']][:14])
rng=np.random.default_rng(1)
def samp(v,f,n=6000):
    m=trimesh.Trimesh(v,f,process=False); q,i=trimesh.sample.sample_surface(m,n,seed=1); return np.asarray(q),m.face_normals[i]
res={}
names=[k for k in za if za[k]['ty']=='MESH' and len(za[k]['F'])>30 and bone(k) is not None]
def fit(n):
    k=bone(n)
    v=za[n]['V'].astype(float)*1000; f=za[n]['F']; a,an=samp(v,f); b,bn=samp(*mesh(k),12000); t=cKDTree(b)
    X=np.c_[a,np.ones(len(a))]; c0=(mesh(k)[0].min(0)+mesh(k)[0].max(0))/2-(v.min(0)+v.max(0))/2; B=np.r_[np.eye(3),c0[None]] if G is None else G; x=X@B
    st=float(np.median(t.query(x)[0]))
    if G is None or 'ostal cart' not in n:
      for it in range(40):
        d,i=t.query(x); tb=cKDTree(x); e,j=tb.query(b[:6000])
        o1=d<=max(3.,2.5*np.median(d)); o2=e<=max(3.,2.5*np.median(e)); p=np.r_[a[o1],a[j[o2]]]; q=np.r_[b[i[o1]],b[:6000][o2]]
        if it<15 or G is None:
            cp,cq=p.mean(0),q.mean(0);H=(p-cp).T@(q-cq);U_,S_,Vt=np.linalg.svd(H);D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U_.T))]);R=Vt.T@D@U_.T;s=(S_*np.diag(D)).sum()/((p-cp)**2).sum();B=np.c_[s*R,cq-s*R@cp].T
        else: B=np.linalg.lstsq(np.c_[p,np.ones(len(p))],q,rcond=None)[0]
        x=X@B
    d=t.query(x)[0]; back=cKDTree(x).query(b)[0]
    return dict(k=k,B=B,med=float(np.median(d)),p95=float(np.quantile(d,.95)),bmed=float(np.median(back)),b95=float(np.quantile(back,.95)),d0=st,sc=np.linalg.svd(B[:3])[1],s=(a,b,t))
G=None
use=[n for n in names if P[bone(n)]['s'] in('bone','cart')]
R0=[r for r in (fit(n) for n in use if n.split('.')[0] in('Femur','Tibia','Humerus','Hip bone','Scapula','Occipital bone','Sacrum','Ulna','Fibula','Calcaneus','Vertebra T6'))]
p=np.concatenate([r['s'][0][::4] for r in R0]); q=np.concatenate([(np.c_[r['s'][0],np.ones(len(r['s'][0]))]@r['B'])[::4] for r in R0]); G=np.linalg.lstsq(np.c_[p,np.ones(len(p))],q,rcond=None)[0]; print('G',G.round(4), 'jäännös',np.percentile(np.linalg.norm(np.c_[p,np.ones(len(p))]@G-q,axis=1),[50,95,100]).round(2))
for n in use: res[n]=fit(n); del res[n]['s']
res['G']=G
pickle.dump(res,open(T+'sovitus.pkl','wb'))
R1={k:v for k,v in res.items() if k!='G'}
m=np.array([r['med'] for r in R1.values()]);q=np.array([r['p95'] for r in R1.values()]);print(len(res),'med',np.median(m),m.max(),'p95',np.median(q),q.max())
for n,r in sorted(R1.items(),key=lambda x:-x[1]['p95'])[:30]: print(n,P[r['k']]['en'],*(round(r[k],2) for k in('d0','med','p95','bmed','b95')),r['sc'].round(3))
print([ (n) for n in par if n not in res])
