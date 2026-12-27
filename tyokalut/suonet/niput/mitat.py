# mitat.py <dirs>: checks of the moved vessels: joints, mutual overlap, section size, landmarks
import sys;from verkko import *;from saannot import *
SY=('artery','vein','nervep');KS=[k for k,p in enumerate(P) if p['s'] in SY];X0=D('d0').X
idx=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS]);own=OW[idx]
q=np.unique(np.c_[own,np.round(X0[idx]*50)].astype(np.int64),axis=0,return_index=True)[1];idx=idx[q];own=own[q]
pr=cKDTree(X0[idx]).query_pairs(1.3,output_type='ndarray');sy=np.array([SY.index(P[k]['s']) if P[k]['s'] in SY else 9 for k in range(len(P))]);m=(own[pr[:,0]]!=own[pr[:,1]])&(sy[own[pr[:,0]]]==sy[own[pr[:,1]]]);pr=pr[m];_,pi=np.unique(own[pr],axis=0,return_inverse=True);pi=pi.ravel()
for dn in sys.argv[1:]:
    X=D(dn).X;l=np.linalg.norm(X[idx[pr[:,0]]]-X[idx[pr[:,1]]],axis=1);g=np.full(pi.max()+1,99.);np.minimum.at(g,pi,l);print(dn,'liitoksia osien välillä',len(g),'rako yli 1,5 mm',(g>1.5).sum(),'suurin %.1f'%g.max(),[(nm(own[pr[np.flatnonzero(pi==j)[0],0]]),nm(own[pr[np.flatnonzero(pi==j)[0],1]]),round(g[j],1)) for j in np.argsort(-g)[:6] if g[j]>1.5])
    tot={};wo=[]
    for a in KS: # walls inside a vessel or nerve of another kind
        va=X[sl(a)];bb=((X[idx]>va.min(0))&(X[idx]<va.max(0))).all(1)&(sy[own]!=sy[a]);j=np.flatnonzero(bb)
        if len(j):
            j=j[np.abs(wn(X[idx[j]],va,tri(a)))>.5]
            if len(j):tot[(sy[a])]=tot.get(sy[a],0)+len(j);wo.append((len(j),nm(a),nm(np.bincount(own[j]).argmax())))
    print(dn,'toisen putken sisällä: pisteitä',sum(tot.values()),'/',len(idx),sorted(wo)[::-1][:28])
    r=[]
    for k in KS:
        if not liikkuu(k):continue
        f=tri(k);v=lambda Y:abs(np.einsum('ij,ij->i',Y[sl(k)][f[:,0]]-Y[VO[k]],np.cross(Y[sl(k)][f[:,1]]-Y[VO[k]],Y[sl(k)][f[:,2]]-Y[VO[k]])).sum()/6);r.append((v(X)/v(X0),nm(k),np.linalg.norm(X[sl(k)]-X0[sl(k)],axis=1).max().round(1)))
    a=np.array([t[0] for t in r]);print(dn,'tilavuussuhde p2 %.2f p50 %.2f p98 %.2f'%tuple(np.percentile(a,[2,50,98])),sorted(r)[:4],sorted(r)[-3:],'| suurimmat siirrot',sorted([(t[2],t[1]) for t in r])[::-1][:10])
