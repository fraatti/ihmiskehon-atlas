# pyor.py <dirs>: roundness and size of the tube sections against the original (orig.npy)
import sys;from verkko import *;from saannot import *
O=np.load(H+'orig.npy');KS=[k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep') and liikkuu(k)];G=graph(KS,O,link=0.);VN,R,K,n=G['VN'],G['R'],G['K'],len(G['C']);iv=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS]);no=np.concatenate([VN[k] for k in KS]);cnt=np.bincount(no,minlength=n)
def ax(Y):
    y=Y[iv];m=np.stack([np.bincount(no,y[:,a],n) for a in range(3)],1)/cnt.clip(1)[:,None];d=y-m[no];C=np.zeros((n,9));q=(d[:,:,None]*d[:,None]).reshape(-1,9)
    for a in range(9):C[:,a]=np.bincount(no,q[:,a],n)
    return np.sqrt(np.linalg.eigvalsh((C/cnt.clip(1)[:,None]).reshape(-1,3,3)).clip(1e-9))
e=ax(O);ok=(cnt>=6)&(R>1.2)
for dn in sys.argv[1:]:
    f=ax(D(dn).X);b=np.sqrt((f[:,1:]**2).sum(1)/(e[:,1:]**2).sum(1));g=np.where(np.abs(np.log(f[:,1:]/e[:,1:]))[:,0]>np.abs(np.log(f[:,1:]/e[:,1:]))[:,1],f[:,1]/e[:,1],f[:,2]/e[:,2])[ok];bad=(g<.8)|(g>1.25);wo=[(int(bad[K[ok]==k].sum()),nm(k)) for k in np.unique(K[ok])]
    print(dn,'poikkileikkauksia',ok.sum(),'muoto suhteessa alkuperäiseen p1 %.2f p5 %.2f p95 %.2f p99 %.2f'%tuple(np.percentile(g,[1,5,95,99])),'yli viidenneksen muuttuneita %.2f %%'%(100*bad.mean()),sorted(wo)[::-1][:5])
