# names every separate body of the wrist and hand lumps: two-way distance to the separate bodies of the source's named objects
from rk import *
import pickle,re
from scipy.interpolate import RBFInterpolator as RB
from scipy.optimize import linear_sum_assignment as LSA
O=pickle.load(open(H+'t/za.pkl','rb')); O={k:v for k,v in O.items() if 'V' in v}; _,X,Y=pickle.load(open(H+'t/ranne_osat.pkl','rb')); f=RB(X,Y,kernel='thin_plate_spline',smoothing=3)
LG=[k for k in O if re.search('ligament|retinac|disc of distal radio|Articular capsules of (dist|meta|prox)|Articular capsule of radio|fibrous sheath',k) and np.linalg.norm(O[k]['V'].mean(0)-O['Scaphoid bone.r']['V'].mean(0))<.13 and k[-2:] in('.r','nt')]
def comps(v,fa,tol=2):
    u,inv=np.unique(np.round(v,tol),axis=0,return_inverse=True); t=inv.reshape(-1)[fa]; A=igl.adjacency_matrix(I64(t)).tocsr(); _,l=connected_components(A); return l[t[:,0]]
Z=[]
for k in LG:
    v=f(O[k]['V']*1000.).astype(float); fa=O[k]['F']; l=comps(v,fa)
    for q in np.unique(l): m=trimesh.Trimesh(v,fa[l==q],process=True); Z.append((k,m,m.sample(200)))
def bones(pts):
    r=[]
    for i,p in enumerate(P):
        if p['s']=='bone' and p['e']=='R' and i in BB: d=near(pts,BB[i])[0]; r.append(((d<2.2).mean(),np.percentile(d,5),p['n']))
    return sorted(r,key=lambda q:q[1])
BB={}
for i,p in enumerate(P):
    if p['s']=='bone' and p['e']=='R' and re.search('metacarpal bone|phalanx of (right|the)|scaphoid|lunate|triquetr|pisiform|trapez|capitate|hamate|radius|ulna',p.get('en') or ''): BB[i]=osa(i)
OUT={}
for pid,e in(('Z230d6','R'),('Zd0db5','L'),('Z93cc5','R'),('Z601a6','L')):
    i=next(i for i,p in enumerate(P) if p['id']==pid); v,fa=raw(i); v=np.array(v,float)*[(-1 if e=='L' else 1),1,1]; l=comps(v,fa); big=[q for q in np.unique(l) if (l==q).sum()>=20]; 
    S=[trimesh.Trimesh(v,fa[l==q] if e=='R' else fa[l==q][:,::-1],process=False) for q in big]; C=np.array([[np.median(near(s.sample(120,seed=0),z[1])[0])+np.median(near(z[2],s)[0]) for z in Z] for s in S])
    a,b=LSA(np.minimum(C,30)); own={}
    for q in range(len(S)): own[q]=C[q].argmin()
    for q,z in zip(a,b):
        if C[q,z]<C[q].min()+.6: own[q]=z
    # loose pieces go with the nearest named body
    small=[q for q in np.unique(l) if q not in big]; lab=np.full(len(fa),-1)
    for n,q in enumerate(big): lab[l==q]=n
    if small:
        k=lab<0; mc=v[fa[k]].mean(1); D=np.array([near(mc,s)[0] for s in S]); lab[k]=D.argmin(0)
    rows=[]
    for n in range(len(S)):
        w=bones(S[n].sample(150,seed=1)); s2=np.sort(C[n]); rows.append(dict(z=Z[own[n]][0],cost=float(C[n,own[n]]),next=float(s2[1]),faces=np.where(lab==n)[0].tolist(),bones=[(x[2],round(float(x[1]),1)) for x in w[:4]],c=S[n].vertices[np.unique(S[n].faces)].mean(0).round(1).tolist(),ext=np.ptp(S[n].vertices[np.unique(S[n].faces)],0).round().tolist()))
    OUT[pid]=rows; print('##',pid,len(rows),'loose',len(small))
    if e=='R':
        for r in sorted(rows,key=lambda r:(r['z'],r['c'][0])): print('%-52s %.1f/%.1f n%4d'%(r['z'][:52],r['cost'],r['next'],len(r['faces'])),r['ext'],'; '.join('%s %.1f'%b for b in r['bones']))
        print('unused',sorted({z[0] for n,z in enumerate(Z)}-{r['z'] for r in rows}))
json.dump(OUT,open(H+'t/ranne_nimet.json','w'))
