# laatu.py dirs: stretch and flips of the skin and the muscles, attachments, volume, in arms-up / squat / other poses
import sys;from lib import *
S=syn();C,N=clips(20);GG={k:S[k] for k in ('kasi 90/0','kasi 145/0','kasi 145/90','kasi 90/108','kyynar 130','polvi 120','kyykky','lonkka 115','selka eteen')};GG.update({f'{n[0]}|{n[1]}|{n[2]}':g for n,g in zip(N,C)})
MU=[k for k,p in enumerate(P) if p['s']=='muscle'];BO=[k for k,p in enumerate(P) if p['s']=='bone'];bx=None
for dn in sys.argv[1:]:
    d=D(dn);X,W=d.X,d.W;bx=np.concatenate([X[sl(k)] for k in BO]);bw=np.concatenate([W[sl(k)] for k in BO]);tb=cKDTree(bx);AT=[]
    for k in MU:
        a,j=tb.query(X[sl(k)]);m=np.flatnonzero(a<1.);AT.append((k,m,j[m]))
    vi=np.concatenate([VO[k]+m for k,m,_ in AT]);ji=np.concatenate([j for _,_,j in AT]);R=[];T=[]
    for ks in ([SKIN],MU):
        f=np.concatenate([tri(k)+VO[k] for k in ks]);e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:]]),1),axis=0);l0=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1);e=e[l0>.6];l0=l0[l0>.6];n0=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]);big=np.linalg.norm(n0,axis=1)>.5;T.append((e,l0,f[big],n0[big]))
    tot=[];
    for n,g in GG.items():
        Y=pose(X,W,g);r=[]
        for e,l0,f,n0 in T:
            s=np.linalg.norm(Y[e[:,0]]-Y[e[:,1]],axis=1)/l0;A=np.einsum('nk,nkab->nab',W[f[:,0]][:,4:]/255.,g[W[f[:,0]][:,:4]])[:,:,:3];q=np.cross(Y[f[:,1]]-Y[f[:,0]],Y[f[:,2]]-Y[f[:,0]]);r+=[(s>2).mean()*100,(s>3).sum(),(np.einsum('nab,nb,na->n',A,n0,q)<0).mean()*100]
        dr=np.linalg.norm(Y[vi]-(np.einsum('nk,nkab->nab',bw[ji][:,4:]/255.,g[bw[ji][:,:4]])@np.c_[X[vi],np.ones(len(vi))][:,:,None])[:,:,0],axis=1);r+=[np.median(dr),np.percentile(dr,95)]
        V=lambda Z,k:abs(np.einsum('ij,ij->i',Z[tri(k)[:,0]+VO[k]],np.cross(Z[tri(k)[:,1]+VO[k]],Z[tri(k)[:,2]+VO[k]])).sum()/6);r+=[sum(V(Y,k) for k in MU)/sum(V(X,k) for k in MU)];tot.append(r)
        if n in S:print(dn,'%-12s'%n,'iho: särmät yli 2x %.2f %%, yli 3x %d, kääntyneet %.2f %% | lihas %.2f %%, %d, %.2f %% | kiinnitys p50 %.2f p95 %.2f mm | tilavuus %.3f'%tuple(r))
    print(dn,'KAIKKI       iho: särmät yli 2x %.2f %%, yli 3x %d, kääntyneet %.2f %% | lihas %.2f %%, %d, %.2f %% | kiinnitys p50 %.2f p95 %.2f mm | tilavuus %.3f'%tuple(np.mean(tot,0)))
