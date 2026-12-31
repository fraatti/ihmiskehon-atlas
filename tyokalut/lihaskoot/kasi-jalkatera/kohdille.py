"""the muscles back onto their areas of the bones and to the neighbours they touched, no farther than in the old model; folded places get a clean surface. python kohdille.py [rounds] ; right side first, the left is its mirror image"""
import os,sys,re;K=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 12;sys.argv=['x','foot'];import siisti_apu as S;from siisti_apu import *
ar=json.load(open('alueet.json'));NB=[('FMA46020',('FMA24507','FMA45097','varvas1_tyvi_kapseli_R')),('FMA46121',('FMA24468','FMA24466'))]
def smp(v,t,st=.5):
    q=v[t];a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);n=int(a.sum()/2/st**2)+50;r=np.random.default_rng(0);i=r.choice(len(q),n,p=a/a.sum());b=r.random((n,2));b[b.sum(1)>1]=1-b[b.sum(1)>1];return np.concatenate([v,q[i,0]+b[:,:1]*(q[i,1]-q[i,0])+b[:,1:]*(q[i,2]-q[i,0])])
def work(i):
    j=L[(B[i]['n'],'L')];off=OFF['hand' if V[i][:,2].mean()>500 else 'foot'];C=[]
    for sd,k in(('R',i),('L',j)):
        ot=cKDTree(smp(*mesh(B[k]),.3))
        for a in ar:
            if k in a[2]:
                Z_=np.array(a[3]);d=ot.query(Z_)[0];ok=d<8
                if ok.any(): C.append(((Z_+off)*MIR if sd=='L' else Z_,d,ok))
    for m_,L_ in NB:
        if m_==i:
            for o in L_:
                if o in B: z=smp(*mesh(B[o]),1.);d=cKDTree(smp(*mesh(B[i]),.3)).query(z)[0];ok=d<1.5;C.append((z,d,ok)) if ok.any() else 0
    P=np.concatenate([c[0][c[2]] for c in C]) if C else np.zeros((0,3));D=np.concatenate([c[1][c[2]] for c in C]) if C else np.zeros(0);v=V[i].copy();t=F[i];st=[]
    if not len(P): return i,v,0,0
    for r in range(K):
        s=smp(v,t);d,q=cKDTree(s).query(P);more=d-np.maximum(D,.35);st.append((more>.5).mean());h=more>.15
        if not h.any(): break
        mv=(P[h]-s[q[h]])/np.maximum(d[h],1e-6)[:,None]*np.minimum(more[h],1.)[:,None]*.6;g=cKDTree(s[q[h]]);nn=nor(v,t);dd,ii=g.query(v,k=min(40,h.sum()),distance_upper_bound=6);dd=dd.reshape(len(v),-1);ii=ii.reshape(len(v),-1);w=np.where(np.isfinite(dd),np.exp(-(np.minimum(dd,99)/2.2)**2),0);ii=np.where(np.isfinite(dd),ii,0);mm=mv[ii];w=w*np.clip((nn[:,None]*mm).sum(2)/np.maximum(np.linalg.norm(mm,axis=2),1e-9)*2+.5,0,1);v+=(mm*w[...,None]).sum(1)/np.maximum(w.sum(1),1e-9)[:,None]*np.minimum(w.max(1),1)[:,None]
    return i,v,st[0],st[-1]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as PP
    with PP(4) as p:
        for i,v,a,b in p.map(work,[i for i in Z if i in MU and B[i]['e']=='R' and (not os.environ.get('VAIN') or i in os.environ['VAIN'].split(','))]):
            j=L[(B[i]['n'],'L')];off=OFF['hand' if V[i][:,2].mean()>500 else 'foot'];save(i,v);save(j,v*MIR-off);print('%-44s kauempana kuin ennen %.0f %% -> %.0f %%'%(B[i]['n'],a*100,b*100))
