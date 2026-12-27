# reitti.py <in> <out>: vessels and nerves out of bone, out of muscles they do not pierce, inside the skin. Exact least cost displacement of the whole branching tree, then exact local correction
import time,os,shutil,scipy.sparse.linalg as sla;from verkko import *;from saannot import *;T0=time.time();log=lambda *a:print('%4d s'%(time.time()-T0),*a,flush=True)
import sys
d=D(sys.argv[1]);X=d.X.copy();X0=X.copy();VAIN=sys.argv[3].split(',') if len(sys.argv)>3 else None;ALKU=np.load(H+sys.argv[4]+'/x.npy') if len(sys.argv)>4 else None;h=1.25;G1=np.arange(-8,9)*2.25;NC=len(G1);OFF=np.stack(np.meshgrid(G1,G1,G1,indexing='ij'),-1).reshape(-1,3);MM=(G1[:,None]-G1[None])**2;side=lambda k:{'L':1,'R':-1}.get(P[k]['e'],0)
WD,WS,LEN=.03,3.,4.;LUU,SK,LI=(60.,8.),(60.,8.),(12.,7.)
BONE=[k for k,p in enumerate(P) if p['s'] in('bone','cart') or p['n'] in('Säären luuvälikalvo','Kyynärvarren luuvälikalvo','Nivusside')];MUS=[k for k,p in enumerate(P) if p['s']=='muscle']
# skin: distance grid of the whole body
so,slo=raster(X0[sl(SKIN)],tri(SKIN),2.,4);so=sdg(so,2.).astype('f2');log('iho',so.shape)
solved=[]
TR=np.zeros(len(X0),bool);ELIN=cKDTree(np.vstack([X0[sl(ID[i])] for i in('FMA7204','FMA7205','FMA15900')]))
for sysn in(('artery',),('vein',),('nervep',),('uro',)):
    ALL=[k for k,p in enumerate(P) if (p['s'] in sysn and sysn!=('uro',)) or (sysn==('uro',) and p['id'] in JOHDIN) or (sysn==('nervep',) and p['id']=='spinal_cord')];MOV=[k for k in ALL if liikkuu(k) and (VAIN is None or P[k]['id'] in VAIN)]
    if not MOV:continue
    if VAIN:
        nb=[k for k in ALL if k in MOV or (cKDTree(X0[sl(k)]).query(np.vstack([X0[sl(j)] for j in MOV]))[0].min()<3)];ALL=nb
    G=graph(ALL,X0);mv=np.isin(G['K'],MOV);C,R,K,E=G['C'],G['R'],G['K'],G['E']
    jo=np.zeros(len(E),bool);jo[len(E)-G['nl']:]=1;fx=(np.isin(K,[ID['spinal_cord']])&(C[:,2]>1465))|((ELIN.query(C)[0]<4) if sysn==('uro',) else False);mv&=~fx;keep=mv[E].any(1);jo=jo[keep];E=E[keep];used=np.zeros(len(C),bool);used[E.ravel()]=1;used|=mv;fix=used&~mv;ix=-np.ones(len(C),int);ix[used]=np.arange(used.sum());C,R,K,fix=C[used],R[used],K[used],fix[used];E=ix[E];n=len(C);U=np.zeros((n,NC**3),'f4');log(sysn,'solmuja',n,'kiinteitä',fix.sum())
    R=R.clip(.3,6);prior=np.zeros((n,3));pw=np.zeros(n)
    paks=R>2.6
    if VAIN and sysn==('vein',):R=R+3.*paks # the trunk runs behind the artery
    if solved and not VAIN: # neighbours in the same bundle follow what has been solved already
        qc=np.vstack([s[0] for s in solved]);qd=np.vstack([s[1] for s in solved]);a,b=cKDTree(qc).query(C,k=6,distance_upper_bound=12);w=np.exp(-(np.minimum(a,99)/5)**2);w[~np.isfinite(a)]=0;b=np.minimum(b,len(qc)-1);s=w.sum(1);prior=(w[:,:,None]*qd[b]).sum(1)/s.clip(1e-6)[:,None];pw=np.minimum(s,1);prior*=pw[:,None]
    for a in range(0,n,2000):U[a:a+2000]=WD*((OFF[None]-prior[a:a+2000,None])**2).sum(2)
    # subtree length behind each node: ends of branches may stay inside the muscle they serve
    L=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)+.5;L=np.where(jo,1.4,L);deg=np.bincount(E.ravel(),minlength=n);T=minimum_spanning_tree(sp.coo_matrix((L,(E[:,0],E[:,1])),shape=(n,n)).tocsr());T=T+T.T;nc,lab=connected_components(T,False);root=np.array([np.flatnonzero(lab==c)[(R+100*fix)[lab==c].argmax()] for c in range(nc)])
    dd,pred,_=dijkstra(T,False,root,min_only=True,return_predecessors=True);order=np.argsort(dd)[::-1];far=np.zeros(n)
    for i in order:
        if pred[i]>=0:far[pred[i]]=max(far[pred[i]],far[i]+dd[i]-dd[pred[i]])
    trunk=(far>45);bbC0,bbC1=C-19,C+19;names=[nimi(k) for k in K];uk=np.unique(K);pin=np.array([bool(PINTA.search(x)) for x in names])
    def look(s,lo,hh,i,default): # grid value at the candidate places of the nodes i
        q=np.round((C[i][:,None]+OFF[None]-lo)/hh).astype(np.int32);ok=((q>=0)&(q<np.array(s.shape))).all(2);q=np.where(ok[:,:,None],q,0);v=s[q[:,:,0],q[:,:,1],q[:,:,2]];return np.where(ok,v,default)
    for a in range(0,n,1500):
        i=np.arange(a,min(a+1500,n));s=look(so,slo,2.,i,9.);need=-(R[i]+np.where(pin[i],.5,1.))[:,None];df=np.clip(s-need,0,None);U[i]+=(SK[0]*(df>.8)+SK[1]*np.minimum(df,8)**1.5)
    log('iho laskettu')
    for m in BONE+MUS:
        v=X0[sl(m)];lo_,hi_=v.min(0)-7,v.max(0)+7;q=np.flatnonzero(((bbC1>lo_)&(bbC0<hi_)).all(1)&~fix)
        if not len(q):continue
        bone=P[m]['s']!='muscle'
        if P[m]['id']=='FMA16202':q=q[~np.isin(K[q],[ID['cauda']])] # the sacral canal is closed in this bone
        if not bone:
            okp={k for k in uk if saa_lapi(k,m)}
            q=q[np.array([(K[i] not in okp) for i in q],bool)&(trunk[q]|pin[q])]
            if not len(q):continue
        o,lo=raster(v,tri(m),h,7.5);base=None;rules={}
        for k in np.unique(K[q]):
            rr=tuple((c,(-sg*side(k) if c==0 else sg),e) for a_,b_,c,sg,e in PUOLI if e and a_.search(nimi(k)) and b_.search(nimi(m)));rules.setdefault(rr,[]).append(k)
        for rr,ks in rules.items():
            oo=o;ll=lo
            for ax,sg,e in rr:
                if sg==0:continue
                np_=int(np.ceil(e/h));pad=[(0,0)]*3;pad[ax]=(0,np_) if sg>0 else (np_,0);oo=np.pad(oo,pad);ll=ll.copy()
                if sg<0:ll[ax]-=np_*h
                oo=extrude(oo,ax,sg,np_)
            s=sdg(oo,h)
            if rr: # the added space counts less than the bone itself
                q_=q[np.isin(K[q],ks)]
            else:q_=q[np.isin(K[q],ks)]
            qx=q_[paks[q_]] if VAIN and rr else q_
            for a in range(0,len(qx),1500):
                i=qx[a:a+1500];z=look(s,ll,h,i,99.)
                if bone:df=np.clip((R[i]+.7)[:,None]-z,0,None);U[i]+=(LUU[0]*(df>.8)+LUU[1]*np.minimum(df,10)**1.5)*((1. if VAIN else .35) if rr else 1.)
                else:df=np.clip(.5-z,0,None);U[i]+=LI[0]*(df>.6)+LI[1]*np.minimum(df,9)
            if rr and bone:
                s=sdg(o,h)
                for a in range(0,len(q_),1500):i=q_[a:a+1500];z=look(s,lo,h,i,99.);df=np.clip((R[i]+.7)[:,None]-z,0,None);U[i]+=LUU[0]*(df>.8)+LUU[1]*np.minimum(df,10)**1.5
    log('esteet laskettu');del s
    for k in MOV:TR[VO[k]:VO[k+1]]=(np.r_[trunk|pin,False][ix])[G['VN'][k]]
    zero=NC**3//2;U[fix]=1e5;U[fix,zero]=0
    cost0=U[:,zero].copy()
    def conv(f,lam): # min over the neighbour's displacement, one axis at a time
        A=[]
        for ax in range(3):
            g=np.moveaxis(f,ax,-1);t=g[...,None,:]+lam*MM.astype('f4');j=t.argmin(-1);f=np.moveaxis(np.take_along_axis(t,j[...,None],-1)[...,0],-1,ax);A.append(np.moveaxis(j,-1,ax).astype(np.int8))
        return f,A
    cut=~((pred[E[:,0]]==E[:,1])|(pred[E[:,1]]==E[:,0]))&~fix[E].all(1);dn=None
    for rnd in range(3): # edges that close a loop are not in the tree: their other end pulls in the next round
        F=U.copy()
        if dn is not None:
            lam=np.minimum(WS*LEN/L[cut],WS/.35)*(.5,1.)[rnd-1];pu=np.zeros((n,3));ps=np.zeros(n)
            for a,b in((0,1),(1,0)):np.add.at(pu,E[cut][:,a],dn[E[cut][:,b]]*lam[:,None]);np.add.at(ps,E[cut][:,a],lam)
            tg=pu/ps.clip(1e-9)[:,None];ps=np.minimum(ps,12.)
            for i in np.flatnonzero(ps>0):F[i]+=(ps[i]*((OFF-tg[i])**2).sum(1)).astype('f4')
        F=F.reshape(n,NC,NC,NC);BP={}
        for i in order: # leaves to root
            p=pred[i]
            if p<0:continue
            f,A=conv(F[i],WS/max((dd[i]-dd[p])/LEN,.35));F[p]+=f;BP[i]=A
        ch=np.zeros((n,3),int)
        for i in order[::-1]:
            p=pred[i]
            if p<0:ch[i]=np.unravel_index(F[i].argmin(),(NC,)*3);continue
            a=list(ch[p])
            for ax in(2,1,0):a[ax]=int(BP[i][ax][tuple(a)])
            ch[i]=a
        dn=G1[ch];g=np.linalg.norm(dn[E[cut][:,0]]-dn[E[cut][:,1]],axis=1);log('kierros',rnd,'silmukkasärmiä',cut.sum(),'ero p95 %.1f suurin %.1f'%(np.percentile(g,95),g.max()))
    del F,U,BP;solved.append((C,dn));log('siirto: solmuista yli 1 mm %.1f %%, p95 %.1f, suurin %.1f mm; kustannus alussa keskim. %.1f'%((np.linalg.norm(dn,axis=1)>1).mean()*100,np.percentile(np.linalg.norm(dn,axis=1),95),np.linalg.norm(dn,axis=1).max(),cost0.mean()))
    # displacement of the sections -> walls: least squares on the section graph, whole sections move
    iL=np.where(jo,4.,1/L);A=sp.coo_matrix((np.r_[iL,iL],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A;wd=np.where(fix,50.,.12);u=sla.splu((sp.diags(wd)+Lp).tocsc()).solve(wd[:,None]*dn)
    full=np.zeros((len(ix),3));full[used]=u;cf=G['C']
    for k in MOV:
        no=G['VN'][k];x=X0[sl(k)];nk=np.unique(no);tr=cKDTree(cf[nk]);kk=min(6,len(nk));a,b=tr.query(x,k=kk);a=a.reshape(len(x),kk);b=b.reshape(len(x),kk);nb=nk[b];w=np.exp(-(a/4.)**2)+1e-9
        if kk>1: # only sections joined to the vertex's own one
            adj=sp.coo_matrix((np.ones(len(G['E'])),(G['E'][:,0],G['E'][:,1])),shape=(len(cf),)*2).tocsr() if k==MOV[0] else adj;adj=adj+adj.T if k==MOV[0] else adj;ad2=(adj@adj+adj+sp.eye(len(cf))).tocsr() if k==MOV[0] else ad2;w*=np.asarray(ad2[np.repeat(no,kk),nb.ravel()]).reshape(len(x),kk)>0
        s=w.sum(1);b0=s<1e-8;w/=s.clip(1e-12)[:,None];uv=(w[:,:,None]*full[nb]).sum(1);uv[b0]=full[no[b0]];X[sl(k)]=x+uv
    # one smoothing of the walls' displacement along the mesh
    for k in MOV:
        w=np.unique(np.round(X0[sl(k)]*100).astype(np.int64),axis=0,return_inverse=True)[1].ravel();f=w[tri(k)];N=w.max()+1;e=np.vstack([f[:,:2],f[:,1:],f[:,[2,0]]]);B=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(N,N)).tocsr();s=np.asarray(B.sum(1)).ravel().clip(1);u=np.zeros((N,3));c=np.bincount(w,minlength=N).clip(1)
        for a in range(3):u[:,a]=np.bincount(w,(X[sl(k)]-X0[sl(k)])[:,a],N)/c
        for _ in range(8):u=.5*u+.5*(B@u)/s[:,None]
        X[sl(k)]=X0[sl(k)]+u[w]
    log('seinät siirretty')
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X);VAIN or np.save(H+'runko.npy',TR)
for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
