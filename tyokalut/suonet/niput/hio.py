# hio.py <in> <out> <iterations>: courses of vessels and nerves polished. Unknown = displacement of the sections from the ORIGINAL tubes; whole sections move and turn, so the tubes stay round.
# Constraints: out of bone and cartilage, under the skin, not inside each other (order kept: popliteal and rib bundles), out of muscles they do not pierce, superficial veins outside the muscles, patellar network on top of the tendon
import os,shutil,sys,time,scipy.sparse.linalg as sla;from verkko import *;from saannot import *;T0=time.time()
d=D(sys.argv[1]);X=d.X.copy();O=np.load(H+'orig.npy');NIT=int(sys.argv[3]);SYS=('artery','vein','nervep')
KS=[k for k,p in enumerate(P) if (p['s'] in SYS and p['id']!='cauda') or p['id'] in JOHDIN];sy=np.array([3]*len(P));
for i,s in enumerate(SYS):
    for k,p in enumerate(P):
        if p['s']==s:sy[k]=i
G=graph(KS,O,link=0.);C0,R,K,E,VN=G['C'],G['R'].clip(.2,12),G['K'],G['E'],G['VN'];n=len(C0);no=np.concatenate([VN[k] for k in KS]);iv=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS])
cnt=np.bincount(no,minlength=n);u=np.stack([np.bincount(no,(X-O)[iv][:,a],n) for a in range(3)],1)/cnt.clip(1)[:,None]
Ln=np.linalg.norm(C0[E[:,0]]-C0[E[:,1]],axis=1).clip(1.);A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();deg=np.asarray(A.sum(1)).ravel()
if (cnt==0).any(): # sections without an own vertex: from their neighbours
    q=cnt==0
    for _ in range(20):u[q]=((A@u)/deg.clip(1)[:,None])[q]
wl=sp.coo_matrix((np.r_[1/Ln,1/Ln],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();Lp=sp.diags(np.asarray(wl.sum(1)).ravel())-wl;M=np.zeros(n);np.add.at(M,E.ravel(),np.repeat(Ln/2,2));M=M.clip(1)
# joints between parts and pieces, from the present geometry
xc=D('d0').X[iv];pr=cKDTree(xc).query_pairs(1.2,output_type='ndarray');_,pl=connected_components(A,False);q=no[pr];q=q[(pl[q[:,0]]!=pl[q[:,1]])&(sy[K[q[:,0]]]==sy[K[q[:,1]]])];J=np.unique(np.sort(q,1),axis=0);print('solmuja',n,'liitoksia',len(J),flush=True)
LJ=sp.coo_matrix((np.ones(2*len(J)),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,0]])),shape=(n,n)).tocsr();LJ=sp.diags(np.asarray(LJ.sum(1)).ravel())-LJ
mk=np.array([liikkuu(k) and P[k]['id'] not in NIKAMA for k in range(len(P))]);mv=mk[K];C=C0+u
rt=np.vstack([X[sl(ID[i])] for i in('spinal_n_L','spinal_n_R')]);mv&=~((cKDTree(rt).query(C)[0]<3)&(sy[K]==2));el=np.vstack([X[sl(ID[i])] for i in('FMA7204','FMA7205','FMA15900')]);mv&=~((sy[K]==3)&(cKDTree(el).query(C)[0]<4))
mv&=~((np.abs(C[:,0])<40)&(C[:,2]>712)&(C[:,2]<792)&(C[:,1]<-120))&~((np.abs(C[:,0])>55)&(C[:,2]>1470)&(C[:,1]>-125)&(C[:,1]<-55))
nid=np.flatnonzero;nam=np.array([nimi(k) for k in range(len(P))]);has=lambda r:np.array([bool(re.search(r,x,re.I)) for x in nam])
# obstacles
BO=[k for k,p in enumerate(P) if (p['s'] in('bone','cart') or p['id'].startswith('nivelrusto') or 'kierukka' in p['n'].lower() or p['n'] in('Säären luuvälikalvo','Kyynärvarren luuvälikalvo','Nivusside'))];mesh=lambda ks:(np.vstack([X[sl(k)] for k in ks]),np.vstack([tri(k)+o for k,o in zip(ks,np.cumsum([0]+[P[k]['v'] for k in ks]))]))
bv,bf=mesh(BO);tb=cKDTree(bv);xs,fs=X[sl(SKIN)],tri(SKIN);MUS=[k for k,p in enumerate(P) if p['s']=='muscle'];mm=mesh(MUS);RM=RMI(trimesh.Trimesh(*mm,process=False));LT=[k for k,p in enumerate(P) if p['n'] in('Polvilumpion jänne','Polvilumpion tukikalvot')];RL=RMI(trimesh.Trimesh(*mesh(LT),process=False))
RA=RMI(trimesh.Trimesh(*mesh(MUS+[k for k,p in enumerate(P) if p['s']=='lig' and 300<X[sl(k)][:,2].min()<520]),process=False))
# trunks
dd_=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)+.3;ea=np.vstack([E,J]);la=np.r_[dd_,np.full(len(J),.5)];T=minimum_spanning_tree(sp.coo_matrix((la,(ea[:,0],ea[:,1])),shape=(n,n)).tocsr());T=T+T.T;nc,lb=connected_components(T,False);root=np.array([q[np.argmax(R[q])] for q in np.split(np.argsort(lb,kind='stable'),np.cumsum(np.bincount(lb))[:-1])]);dj,pred,_=dijkstra(T,False,root,min_only=True,return_predecessors=True);far=np.zeros(n)
for i in np.argsort(dj)[::-1]:
    if pred[i]>=0:far[pred[i]]=max(far[pred[i]],far[i]+dj[i]-dj[pred[i]])
trunk=far>45;SUP=has(r'iso ihonalainen|pieni ihonalainen|pinnallinen (kyynär|värttinä)lask|kyynärtaipeen lask')[K]&~(has('pinnallinen kyynärlask')[K]&(C[:,2]>1120));GEN=(has('polvinivelen valtimo')[K])&(C[:,1]<-95);POP=has(r'polvitaive|säärihermo|takimmai(nen|set) sääri|iskiashermo|pohjelask|pohjevaltimo')[K]&(R>1.);RIB=has('kylkiväli')[K]
# samples along the courses for the mutual distances
ts=np.array([0,.25,.5,.75]);sa=np.repeat(E[:,0],4);sb=np.repeat(E[:,1],4);st=np.tile(ts,len(E));Ks=K[sa];sR=R[sa]*(1-st)+R[sb]*st;adjJ=None
def walls(u):
    Y=X.copy();t0=np.zeros((n,3));t1=np.zeros((n,3));Cn=C0+u;q=deg==2;ptr,ind=A.indptr,A.indices
    a=np.full(n,-1);b=a.copy();i=nid(q);a[i]=ind[ptr[i]];b[i]=ind[ptr[i]+1];i1=nid(deg==1);a[i1]=ind[ptr[i1]];b[i1]=i1;ok=a>=0;nz=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True).clip(1e-6);t0[ok]=nz(C0[a[ok]]-C0[b[ok]]);t1[ok]=nz(Cn[a[ok]]-Cn[b[ok]]);ax=np.cross(t0,t1);s=np.linalg.norm(ax,axis=1);co=(t0*t1).sum(1);an=np.where(ok,np.arctan2(s,co),0).clip(0,1.2);an[ok&(np.linalg.norm(C0[a]-C0[b],axis=1)<2.5)]=0;rv=ax/s.clip(1e-9)[:,None]*an[:,None]
    wt=ok.astype(float)
    for _ in range(2):rv=(rv*wt[:,None]+A@(rv*wt[:,None]))/(wt+A@wt).clip(1)[:,None]
    ad2=(A@A+A+sp.eye(n)).tocsr()
    for k in KS:
        if not mk[k]:continue
        x=O[sl(k)];nn=VN[k];c=CV[k];nk=np.unique(nn);kk=min(6,len(nk));dd,j=cKDTree(C0[nk]).query(c,k=kk);dd=dd.reshape(len(x),kk);nb=nk[j.reshape(len(x),kk)];w=(np.exp(-(dd/2.6)**2)+1e-7)*(np.asarray(ad2[np.repeat(nn,kk),nb.ravel()]).reshape(len(x),kk)>0);s=w.sum(1);bad=s<1e-12;w/=s.clip(1e-12)[:,None];uv=(w[:,:,None]*u[nb]).sum(1);rr=(w[:,:,None]*rv[nb]).sum(1);uv[bad]=u[nn[bad]];rr[bad]=0
        o=x-c;th=np.linalg.norm(rr,axis=1,keepdims=True);kx=rr/th.clip(1e-9);o2=o*np.cos(th)+np.cross(kx,o)*np.sin(th)+kx*(kx*o).sum(1,keepdims=True)*(1-np.cos(th));big=np.linalg.norm(o,axis=1)>12;o2[big]=o[big];Y[sl(k)]=c+uv+o2
    return Y
CV={}
def tibia(sg):
    ks=[k for k,p in enumerate(P) if p['s']=='bone' and p['n']=='Sääriluu' and X[sl(k)][:,0].mean()*sg>0];v=np.vstack([X[sl(k)] for k in ks]);z=np.arange(350,402,2.);y=np.array([v[np.abs(v[:,2]-a)<3][:,1].max() for a in z]);return lambda q:np.interp(q,z,y)
TIB={True:tibia(1),False:tibia(-1)}
for k in KS:
    if mk[k]:x_,w_,c_,r_,e_=tube(k,O);CV[k]=c_[w_]
def ray(Rm,i,dirn,maxd,C): # distance along dirn to the last exit of the obstacle within maxd
    l,ri,_=Rm.intersects_location(C[i],dirn,multiple_hits=True);D_=np.linalg.norm(l-C[i][ri],axis=1);D_[D_>maxd]=0;o=np.zeros(len(i));np.maximum.at(o,ri,D_);return o
LW=float(sys.argv[4]) if len(sys.argv)>4 else 7.;MW=float(sys.argv[5]) if len(sys.argv)>5 else 22.
if __name__=='__main__':
    ELL,d0_=8.,.2;xmu=None
    for it in range(NIT+1):
        C=C0+u;P_=np.zeros((n,3));w=np.zeros(n);st_={}
        def add(i,v,ww): # adds a wanted shift v to the sections i
            for a in range(3):np.add.at(P_[:,a],i,v[:,a]*ww)
            np.add.at(w,i,ww)
        q=nid(mv&(tb.query(C)[0]<R+12));z,_,cp=sd(C[q],bv,bf);need=R[q]+.4-z;m=need>-.5;i=q[m];g=(C[i]-cp[m])*np.sign(z[m])[:,None];g/=np.linalg.norm(g,axis=1,keepdims=True).clip(1e-9);add(i,g*need[m].clip(0,3)[:,None],300.);st_['luu']=((need>.3).sum(),need.max())
        zs,_,cs=sd(C,xs,fs);out=(cs-C)*np.where(zs>0,-1,1)[:,None];out/=np.linalg.norm(out,axis=1,keepdims=True).clip(1e-9);need=zs+R+.5;i=nid(mv&(need>-.4));add(i,-out[i]*need[i].clip(0,3)[:,None],300.);st_['iho']=((need[mv]>.3).sum(),need[mv].max())
        # on top of the patellar tendon and retinaculum; superficial veins on top of the muscles
        i=nid(GEN&mv);h=ray(RL,i,out[i],14,C);m=h>0;add(i[m],out[i[m]]*(h[m]+R[i[m]]+.3).clip(0,3)[:,None],60.);st_['jänne']=(m.sum(),h.max() if len(h) else 0)
        f=i[~m];l,ri,_=RL.intersects_location(C[f],-out[f],multiple_hits=True);D_=np.linalg.norm(l-C[f][ri],axis=1);hh=np.full(len(f),99.);np.minimum.at(hh,ri,D_);on=hh<15;l,ri,_=RA.intersects_location(C[f],-out[f],multiple_hits=True);np.minimum.at(hh,ri,np.linalg.norm(l-C[f][ri],axis=1));m=on&(hh<15)&(hh>R[f]+.8);add(f[m],-out[f[m]]*(hh[m]-R[f[m]]-.5).clip(0,3)[:,None],30.);st_['irti']=(m.sum(),hh[m].max() if m.any() else 0)
        i=nid(SUP&mv);h=ray(RM,i,out[i],14,C);m=h>.2;add(i[m],out[i[m]]*(h[m]+.6*R[i[m]]).clip(0,2)[:,None],40.);st_['pintalaskimo']=(m.sum(),h.max())
        # mutual distances
        Sx=C[sa]*(1-st[:,None])+C[sb]*st[:,None];nov=0;mx=0;tr=[(lambda j:(j,cKDTree(Sx[j])))(nid(sy[Ks]==s)) for s in range(4)]
        for s in range(4):
            for t in range(4):
                if s==t or not len(tr[s][0]):continue
                js,_=tr[s];jt,tt=tr[t];dq,b=tt.query(Sx[js],k=6,distance_upper_bound=16);b=np.minimum(b,len(jt)-1);nd=sR[js][:,None]+sR[jt[b]]+.25-dq;nd[~np.isfinite(dq)]=-99;f=nd.argmax(1);r_=np.arange(len(js));nd=nd[r_,f];o=jt[b[r_,f]];m=nd>-.3;j,o,nd=js[m],o[m],nd[m]
                a,bb=sa[j],sb[j];ow=mv[sa[o]];sh=np.where(ow,(.35,.55,.65,.6)[s],1.)
                v=Sx[j]-Sx[o];l=np.linalg.norm(v,axis=1,keepdims=True);v=v/l.clip(.05);rb=RIB[a]&RIB[sa[o]];rank=(0,-1,1)  # rib groove from above: vein, artery, nerve
                if s<3 and t<3:v[rb]+=np.array([0,0,1.5*np.sign((0,1,-1)[s]-(0,1,-1)[t])])*np.clip(1.3-l[rb]/(nd[rb,None]+l[rb]).clip(.1),0,1)
                po=POP[a]&POP[sa[o]]&(np.abs(Sx[j][:,2]-405)<65)
                if s<3 and t<3:v[po]+=np.array([0,1.5*np.sign(s-t),0])*np.clip(1.3-l[po]/(nd[po,None]+l[po]).clip(.1),0,1)
                v/=np.linalg.norm(v,axis=1,keepdims=True).clip(1e-6);mm_=mv[a];nov+=((nd>.35)&mm_).sum();mx=max(mx,nd[mm_].max() if mm_.any() else 0);V=v*(sh*nd.clip(0,2.5))[:,None]
                for e_,wt in((a,1-st[j]),(bb,st[j])):q=mv[e_]&(wt>.2);add(e_[q],V[q],MW) if q.any() else None
        st_['päällekkäin']=(nov,mx)
        # popliteal order from front to back: artery, vein, nerve
        npo=0;zc=np.abs(C[:,2]-405)<65
        for sg in(1,-1):
            tk=[nid(POP&zc&(sy[K]==s)&(C[:,0]*sg>0)&(R>(3.,3.,2.)[s])&~has('iskias|pohje')[K]) for s in range(3)]
            for s,t in((0,1),(1,2)):
                if not len(tk[s]) or not len(tk[t]):continue
                for a,b,g_ in((s,t,-1),(t,s,1)): # nodes a are pushed in the direction g_ along y
                    i=tk[a];D_=np.abs(C[i][:,None,2]-C[tk[b]][None,:,2])+.05*np.linalg.norm(C[i][:,None]-C[tk[b]][None],axis=2);j=tk[b][D_.argmin(1)];ok=(D_.min(1)<5)&(np.abs(C[i][:,0]-C[j][:,0])<20);gap=(C[j][:,1]-C[i][:,1])*(-g_);nd=.75*(R[i]+R[j])-gap;ok&=(nd>-.5)&mv[i];npo+=(nd[ok]>.5).sum();v=np.zeros((ok.sum(),3));v[:,1]=g_*nd[ok].clip(0,2.5)*.6;add(i[ok],v,25.)
        st_['polvijärjestys']=(npo,0)
        # rib bundles from above: vein, artery, nerve
        nk=0;tk=[nid(RIB&(sy[K]==s)) for s in range(3)]
        for up,lo in((1,0),(0,2),(1,2)):
            for a,b,g_ in((up,lo,1),(lo,up,-1)):
                i=tk[a];q_,j=cKDTree(C[tk[b]]).query(C[i],distance_upper_bound=6);ok=np.isfinite(q_)&mv[i];i=i[ok];j=tk[b][j[ok]];gap=(C[i][:,2]-C[j][:,2])*g_;nd=(.75 if up+lo!=3 else 1.3)*(R[i]+R[j])-gap;m=nd>-.2;nk+=(nd>.6).sum();v=np.zeros((m.sum(),3));v[:,2]=g_*nd[m].clip(0,1.5)*.6;add(i[m],v,40.)
        st_['kylkijärjestys']=(nk,0)
        i=nid(POP&mv&(sy[K]==0)&(R>3)&(np.abs(C[:,2]-378)<22));nd=np.array([TIB[C[a,0]>0](C[a,2]) for a in i])+1.5-C[i,1];m=nd>-.3;v=np.zeros((m.sum(),3));v[:,1]=nd[m].clip(0,2.5);add(i[m],v,25.);st_['sääriluun takana']=((nd>.3).sum(),nd.max())
        if it%2==0 or it==NIT: # muscles that are not pierced
            xmu=[];nm_=0;mxm=0;cand=trunk&mv&~SUP
            for m_ in MUS:
                v=X[sl(m_)];j=nid(cand&((C>v.min(0))&(C<v.max(0))).all(1))
                if len(j):j=j[~np.isin(K[j],[k for k in np.unique(K[j]) if saa_lapi(k,m_)])]
                if not len(j):continue
                zz,_,cc=sd(C[j],v,tri(m_));b=(zz<.3)&(zz>-11);j=j[b];g=(cc[b]-C[j])*np.where(zz[b]<0,1,-1)[:,None];g/=np.linalg.norm(g,axis=1,keepdims=True).clip(1e-6);xmu.append((j,g*(.4-zz[b]).clip(0,2.5)[:,None]));nm_+=(zz[b]<-.5).sum();mxm=max(mxm,-zz.min())
        for j,v in xmu:add(j,v,LW)
        st_['lihas']=(nm_,mxm)
        if it==NIT:
            i=nid(SUP&mv);h=ray(RM,i,out[i],14,C);print('pintalaskimot lihaksessa',[(nm(k),int((h[K[i]]==k).sum())) for k in np.unique(K[i][h>1])][:0],[(nm(k),int((K[i][h>1]==k).sum()),C[i[(h>1)&(K[i]==k)]].mean(0).round().tolist()) for k in np.unique(K[i][h>1])])
        print('%4d s'%(time.time()-T0),it,' '.join('%s %d/%.1f'%(a,*b) for a,b in st_.items()),flush=True)
        if it==NIT:break
        ww=np.where(mv,w,0);tg=np.where((w>0)[:,None],P_/w.clip(1e-9)[:,None],0);dv=np.where(mv,M*d0_,1e6);KP=d0_*ELL**4;B=KP*(Lp@sp.diags(1/M)@Lp)
        # total displacement smooth: minimise bending of u, near the present u, constraints pull
        rhs=ww[:,None]*(u+tg)+dv[:,None]*u+8000.*(LJ@u);u=sla.splu((sp.diags(ww+dv)+B+8000.*LJ).tocsc()).solve(rhs)
    Y=walls(u);keep=np.ones(len(X),bool)
    # added pieces keep the shift of their neighbours; what does not move stays byte for byte
    for k in KS:
        if mk[k]:
            fixd=~mv[VN[k]];s=sl(k);Y[s][fixd]=X[s][fixd]
            t=cKDTree(X[s][fixd]) if fixd.any() else None
            if t is not None:f=np.clip(t.query(X[s])[0]/6,0,1)[:,None];Y[s]=X[s]+(Y[s]-X[s])*f
    os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',Y)
    for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
    nr=np.linalg.norm(Y-X,axis=1);print('siirto tässä vaiheessa enint %.1f, p95 %.1f mm'%(nr.max(),np.percentile(nr[iv],95)),sorted([(round(float(nr[sl(k)].max()),1),nm(k)) for k in KS])[::-1][:10])
