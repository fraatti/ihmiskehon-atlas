# sillat_matka.py: the short joining tubes made earlier got direction bytes where the distance from the heart belongs; gives them the distance of their ends -> returns {part: raw}
from lib import *;from scipy.sparse.csgraph import connected_components as cc
def fix(d):
    out={};fl=d.raw[:,12:14].copy().view('<u2').ravel().astype(float);BR=np.zeros(len(d.raw),bool);C=[]
    for k,p in enumerate(P):
        if not p.get('silta') or p['s'] not in('artery','vein','nervep'):continue
        f=tri(k);n,l=cc(sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(p['v'],)*2),directed=False)
        for c in range(n):
            v=np.flatnonzero(l==c)
            if len(v)%8 or len(v)<24 or v[-1]-v[0]!=len(v)-1:continue
            r=d.raw[VO[k]+v][:,12:16];
            if not (r.reshape(-1,8,4)[:,:,:]==r.reshape(-1,8,4)[:,:1]).all() or (r[:,3]!=r[0,3]).any():continue
            t=r[:,:3].astype('u1').view('i1')/127.
            if np.abs(np.linalg.norm(t,axis=1)-1).max()>.03:continue
            BR[VO[k]+v]=True;C.append((k,VO[k]+v))
    for sysn in(('artery',),('vein',),('nervep',)):
        A=np.flatnonzero(np.isin(OW,[k for k,p in enumerate(P) if p['s'] in sysn])&~BR);t=cKDTree(d.X[A])
        for k,v in C:
            if P[k]['s'] not in sysn:continue
            m=d.X[v].reshape(-1,8,3).mean(1);a=np.flatnonzero(OW[A]==k);ta=cKDTree(d.X[A[a]]);f0=fl[A[a[ta.query(m[0])[1]]]];f1=fl[A[t.query(m[-1])[1]]];r=out.setdefault(k,d.raw[sl(k)].copy());r[v-VO[k],12:14]=np.repeat(np.round(np.linspace(f0,f1,len(m))).astype('<u2'),8).view('u1').reshape(-1,2)
    print('siltoja',len(C),'osissa',len(out));return out
if __name__=='__main__':
    d=D('d0');o=fix(d);j0=j1=0
    for k,r in o.items():
        f=tri(k);x=d.X[sl(k)];e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:]]),1),axis=0);L=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)*4+30
        g=lambda q:(lambda w:(np.abs(w[e[:,0]]-w[e[:,1]])>L).sum())(q[:,12:14].copy().view('<u2').ravel()/10.);j0+=g(d.raw[sl(k)]);j1+=g(r)
    print('hyppäyksiä särmissä',j0,'->',j1)
