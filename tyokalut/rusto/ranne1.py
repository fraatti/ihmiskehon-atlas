# finds for every separate body of the two lumps (wrist, hand) the named object of the source it comes from
from rk import *
import pickle,re
O=pickle.load(open(H+'t/za.pkl','rb')); O={k:v for k,v in O.items() if 'V' in v}
Zm=lambda k:(O[k]['V']*1000.,O[k]['F'])
pairs={'Scaphoid bone.r':'right scaphoid','Lunate bone.r':'right lunate','Triquetrum bone.r':'right triquetral','Capitate bone.r':'right capitate','Hamate bone.r':'right hamate','Trapezium bone.r':'right trapezium'}
nm=[p.get('en') or '' for p in P]
bz=[k for k in O if k.endswith('.r') and re.search('metacarpal bone|Scaphoid|Lunate|Triquetr|Pisiform|Trapez|Capitate|Hamate|phalanx',k) and 'liga' not in k and 'foot' not in k.lower() and 'toe' not in k]
print(bz[:40]); mine=[(i,n) for i,n in enumerate(nm) if re.search('right (.* metacarpal|scaphoid|lunate|triquetr|pisiform|trapez|capitate|hamate)',n) and P[i]['s']=='bone']; print(mine)
from scipy.interpolate import RBFInterpolator as RB
FI={'first':'thumb','second':'index finger','third':'middle finger','fourth':'ring finger','fifth':'little finger'}
def bone(k):
    k=k[:-2]; m=re.match('(Proximal|Middle|Distal) phalanx of (\\w+) finger',k)
    if m: return next(i for i,n in enumerate(nm) if n==f'{m[1].lower()} phalanx of right {FI[m[2]]}')
    w=re.match('(\\w+)( metacarpal)? bone$',k)
    if not w: return None
    return nm.index(('right '+w[1].lower()+(' metacarpal bone' if w[2] else '')).replace('triquetrum','triquetral'))
bk={k:bone(k) for k in bz}; bk={k:i for k,i in bk.items() if i is not None}
mid=lambda a:a.min(0)*.5+a.max(0)*.5
f=RB(np.array([mid(Zm(k)[0]) for k in bk]),np.array([mid(np.array(osa(i).vertices)) for i in bk.values()]),kernel='thin_plate_spline',smoothing=1)
for it in range(4):
    X,Y=[],[]
    for k,i in bk.items():
        s=Zm(k)[0]; s=s[np.random.default_rng(it).permutation(len(s))[:70]]; X.append(s);Y.append(near(f(s),osa(i))[1])
    X,Y=np.vstack(X),np.vstack(Y); f=RB(X,Y,kernel='thin_plate_spline',smoothing=3)
print('bones left',np.median(np.linalg.norm(f(X)-Y,axis=1)))
LG=[k for k in O if re.search('ligament|retinac|disc of distal radio|Articular capsules of (dist|meta|prox)|Articular capsule of radio|fibrous sheath',k) and np.linalg.norm(O[k]['V'].mean(0)-O['Scaphoid bone.r']['V'].mean(0))<.13 and k[-2:] in('.r','nt')]
G={k:trimesh.Trimesh(f(Zm(k)[0]),Zm(k)[1],process=False) for k in LG}
from collections import defaultdict
res={}
for pid,e in(('Z230d6','R'),('Zd0db5','L'),('Z93cc5','R'),('Z601a6','L')):
    i=next(i for i,p in enumerate(P) if p['id']==pid); v,fa=raw(i); v=np.array(v,float); x=-1 if e=='L' else 1; u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); t=trimesh.Trimesh(u,inv.reshape(-1)[fa],process=False)
    C=trimesh.graph.connected_components(t.face_adjacency,nodes=np.arange(len(fa)),min_len=1); T=v*[x,1,1]; mc=T[fa].mean(1); lab=np.empty(len(fa),object); tab=defaultdict(lambda:[0,0,[]])
    K=list(G); D=np.array([np.linalg.norm(near(mc,G[k])[1]-mc,axis=1) for k in K])
    for c in C:
        m=np.median(D[:,c],1); b=m.argmin(); lab[c]=K[b]; r=tab[K[b]]; r[0]+=len(c); r[1]+=1; r[2].append((len(c),round(float(m[b]),1),round(float(np.sort(m)[1]),1),K[m.argsort()[1]][:30]))
    res[pid]={k:np.where(lab==k)[0].tolist() for k in tab}
    print(pid,len(C),{k:r[0] for k,r in tab.items()} if e=='L' else '')
    if e=='R':
        [print('  ',k,r[0],r[1],sorted(r[2],reverse=True)[:3]) for k,r in sorted(tab.items(),key=lambda q:-q[1][0])]; print('  missing:',[k for k in K if k not in tab])
pickle.dump((res,X,Y),open(H+'t/ranne_osat.pkl','wb'))
