# reads the separate bodies of the source's thumb parts: which are the capsule, the two side ligaments and the plate
from lue import *
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
out={}
for s,e,x in(('left','L',1),('right','R',-1)):
    for pid,(ha,hb) in {'peukalo_rysty_':('@ first metacarpal bone','proximal phalanx of @ thumb'),'peukalo_karki_':('proximal phalanx of @ thumb','distal phalanx of @ thumb')}.items():
        i=next(i for i,p in enumerate(P) if p['id']==pid+e); v,f=raw(i); a,n,_,_,l0,ln=ix[i]; u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); inv=inv.reshape(-1)
        t=trimesh.Trimesh(u,inv[f],process=False); C=trimesh.graph.connected_components(t.face_adjacency,nodes=np.arange(len(f)),min_len=1); flab=np.zeros(len(f),int); k=len(C)
        for q,c in enumerate(C): flab[c]=q
        lab=flab; vf=v[f].mean(1)
        d=osa(en(hb.replace('@',s))).centroid-osa(en(ha.replace('@',s))).centroid; d*=[x,1,1]; d/=np.linalg.norm(d); pal=np.array([-.75,-.66,.01]); pal=pal-pal@d*d; uln=np.array([-.56,.63,-.54]); uln=uln-uln@d*d
        big=[q for q in range(k) if (lab==q).sum()>25]; big.sort(key=lambda q:-(lab==q).sum()); caps=max(big,key=lambda q:np.linalg.norm(np.ptp(vf[lab==q],0))) if False else big[0]
        cc=vf[lab==caps].mean(0); r={'kapseli':[]}
        for q in big[1:]:
            w=(vf[lab==q].mean(0)-cc)*[x,1,1]; p_,u_=w@pal,w@uln; nm='levy' if p_>abs(u_) else 'kyynar' if u_>0 else 'sade'; r[nm]=[int(q)]; print(pid+e,nm,(lab==q).sum(),'palmar %.1f ulnar %.1f'%(p_,u_),np.ptp(vf[lab==q],0).round(1))
        used={q for t in r.values() for q in t}; r['kapseli']=[int(q) for q in range(k) if q not in used]; out[pid+e]={nm:np.where(np.isin(lab,qs))[0].tolist() for nm,qs in r.items()}
for q in out.values():
    if 'rysty' in [k for k,v in out.items() if v is q][0]: q['kapseli']=sorted(sum(q.values(),[])) # the new ligaments replace nothing of the capsule: all of the source's sheet stays
json.dump(out,open(H+'t/peukalo_osat.json','w'))
