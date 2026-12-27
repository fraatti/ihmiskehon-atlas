# liitos.py <in> <out>: joints between parts that were together in the original and have come apart are closed; the thinner branch bends smoothly over about 35 mm
import sys,os,shutil;from verkko import *;d=D(sys.argv[1]);X=d.X.copy();X0=D('d0').X;SY=('artery','vein','nervep');OLD=('spinal_cord','spinal_n_L','spinal_n_R','cauda')
KS=[k for k,p in enumerate(P) if p['s'] in SY and p['id'] not in OLD];idx=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS]);own=OW[idx];q=np.unique(np.c_[own,np.round(X0[idx]*50)].astype(np.int64),axis=0,return_index=True)[1];idx=idx[q];own=own[q]
sy=np.array([SY.index(p['s']) if p['s'] in SY else 9 for p in P])
vol=lambda k:len(X0[sl(k)])
rad={k:float(np.median(tube(k,X0)[3])) for k in KS}
for rnd in range(3):
    pr=cKDTree(X0[idx]).query_pairs(1.3,output_type='ndarray');m=(own[pr[:,0]]!=own[pr[:,1]])&(sy[own[pr[:,0]]]==sy[own[pr[:,1]]]);pr=pr[m];u,pi=np.unique(np.sort(own[pr],1),axis=0,return_inverse=True);pi=pi.ravel();l=np.linalg.norm(X[idx[pr[:,0]]]-X[idx[pr[:,1]]],axis=1);n=0
    for j,(a,b) in enumerate(u):
        # every separate joint place of the pair
        r=np.flatnonzero(pi==j);pa=np.where(own[pr[r,0]]==a,idx[pr[r,0]],idx[pr[r,1]]);pb=np.where(own[pr[r,0]]==a,idx[pr[r,1]],idx[pr[r,0]]);vx,vi=np.unique(np.round(X0[pa]/5.).astype(int),axis=0,return_inverse=True);vi=vi.ravel();vp=cKDTree(vx).query_pairs(1.8,output_type='ndarray').reshape(-1,2);nc,lv=connected_components(sp.coo_matrix((np.ones(len(vp)),(vp[:,0],vp[:,1])),shape=(len(vx),)*2),False);lb=lv[vi]
        for c in range(nc):
            i=np.flatnonzero(lb==c);gap=np.linalg.norm(X[pa[i]]-X[pb[i]],axis=1).min()
            if gap<1.5:continue
            t=cKDTree(X[sl(a)]);tt=cKDTree(X[sl(b)])
            mv,to,pm,pt=(a,b,pa[i],pb[i]) if rad[a]<rad[b] else (b,a,pb[i],pa[i]);D_=near(X[pm],X[sl(to)],tri(to));k_=D_[0].argmin()
            if D_[0].min()<1.:continue
            v=D_[2][k_]-X[pm][k_];v=v*(1+.5/np.linalg.norm(v));x,w,cc,rr,e=tube(mv,X);le=np.linalg.norm(cc[e[:,0]]-cc[e[:,1]],axis=1)+1e-3;Gm=sp.coo_matrix((le,(e[:,0],e[:,1])),shape=(len(x),)*2).tocsr();src=np.unique(w[pm-VO[mv]]);dd=dijkstra(Gm,False,src,min_only=True)[w];L=max(35,2.5*np.linalg.norm(v));f=np.where(dd<L,np.cos(np.pi/2*np.minimum(dd/L,1))**2,0);X[sl(mv)]+=f[:,None]*v;n+=1;print(rnd,'rako %.1f mm suljettu: %s -> %s'%(D_[0].min(),nm(mv),nm(to)),flush=True)
    if not n:break
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
