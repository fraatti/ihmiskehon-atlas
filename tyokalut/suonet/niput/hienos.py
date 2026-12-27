# hienos.py <in> <out>: after reitti.py, exact correction: the wall of every section out of bone (0.3 mm) and under the skin; small steps, whole sections move, move fades along the branch
import os,shutil,sys,scipy.sparse.linalg as sla;from verkko import *;from saannot import *
d=D(sys.argv[1]);X=d.X.copy();X0=D('d0').X;ITS=int(sys.argv[3]) if len(sys.argv)>3 else 7
BO=[k for k,p in enumerate(P) if p['s'] in('bone','cart') or p['n'] in('Säären luuvälikalvo','Kyynärvarren luuvälikalvo','Nivusside')];bv=np.vstack([X[sl(k)] for k in BO]);bf=np.vstack([tri(k)+o for k,o in zip(BO,np.cumsum([0]+[P[k]['v'] for k in BO]))]);import nyky;q_=nyky.esteet();m_=[k for k in BO if P[k]['s'] not in('bone','cart')];bf=np.vstack([q_[1]]+[tri(k)+len(q_[0])+o for k,o in zip(m_,np.cumsum([0]+[P[k]['v'] for k in m_]))]);bv=np.vstack([q_[0]]+[X[sl(k)] for k in m_]);xs,fs=X0[sl(SKIN)],tri(SKIN);tb=cKDTree(bv)
EI=re.compile(r'silmä|kovakalvo|kallonpohja|suonipunos|sepelv|sydän|kammion',re.I)
OSA=lambda k:(liikkuu(k) or (re.search('aivovaltimo|munuais|lisämunu|telahermo|häpy|vatsa-aortta|onttolask|pallea|ulompi kaulavaltimo',nimi(k),re.I) is not None)) and not EI.search(nimi(k))
MUS=[k for k,p in enumerate(P) if p['s']=='muscle'];TR=np.load(H+'runko.npy');X0m=X.copy()
LANN=np.array([bool(re.search('nikama|ristiluu|lonkkaluu',P[k]['n'],re.I)) for k in range(len(P))])
def ear(x): return (np.abs(x[:,0])>55)&(x[:,2]>1470)&(x[:,2]<1570)&(x[:,1]>-125)&(x[:,1]<-55)
UK=[ID['Z584e0'],ID['Zab983']]
def cord(x): return (np.abs(x[:,0])<40)&(x[:,2]>712)&(x[:,2]<792)&(x[:,1]<-120)
OTH=[] # sections of the vessels already settled
for sysn in(('artery',),('vein',),('nervep',),('uro',)):
    ALL=[k for k,p in enumerate(P) if (p['s'] in sysn and sysn!=('uro',)) or (sysn==('uro',) and p['id'] in JOHDIN) or (sysn==('nervep',) and p['id']=='spinal_cord')];MOV=[k for k in ALL if OSA(k)]
    for it in range(ITS):
        G=graph(ALL,X);C,R,K,E=G['C'],G['R'].clip(.25,7),G['K'],G['E'];n=len(C);mv=np.isin(K,MOV)&~cord(C)&~ear(C)&~(np.isin(K,UK)&(C[:,2]>1468))&~(np.isin(K,[ID['spinal_cord']])&(C[:,2]>1465));U=np.zeros((n,3));w=np.zeros(n)
        q=np.flatnonzero(mv&(K!=ID['cauda'])&(tb.query(C)[0]<30));z,_,cp=sd(C[q],bv,bf);need=R[q]+.35-z;m=need>.1;i=q[m];g=(C[i]-cp[m])*np.sign(z[m])[:,None];g/=np.linalg.norm(g,axis=1,keepdims=True).clip(1e-9);U[i]+=g*np.minimum(need[m],3.)[:,None];w[i]=1;nb=m.sum();mb=need.max()
        zs,_,cs=sd(C,xs,fs);need=zs+R+.45;m=(need>.1)&mv;i=np.flatnonzero(m);g=(C[i]-cs[i])*np.sign(zs[i])[:,None];g/=-np.linalg.norm(g,axis=1,keepdims=True).clip(1e-9);U[i]+=-(C[i]-cs[i])/np.linalg.norm(C[i]-cs[i],axis=1,keepdims=True).clip(1e-9)*np.where(zs[i]>0,1,-1)[:,None]*np.minimum(need[i],3.)[:,None];w[i]=1
        nm_=0
        trk=np.zeros(n,bool)
        for k in MOV:trk[G['VN'][k][TR[sl(k)]]]=1
        trk&=mv&(w==0)
        for m_ in MUS:
            v=X0m[sl(m_)];j=np.flatnonzero(trk&((C>v.min(0))&(C<v.max(0))).all(1))
            if len(j):j=j[~np.isin(K[j],[k for k in np.unique(K[j]) if saa_lapi(k,m_)])]
            if not len(j):continue
            zz,_,cc=sd(C[j],v,tri(m_));b=(zz<-.1)&(zz>-9);j=j[b];g=(cc[b]-C[j])/(-zz[b])[:,None];U[j]+=g*np.minimum(-zz[b]+.4,2.)[:,None];w[j]=.35;nm_+=len(j)
        nc=0
        if OTH: # not inside another vessel or nerve: move aside, only from those settled before
            oc=np.vstack([o[0] for o in OTH]);orr=np.concatenate([o[1] for o in OTH]);t=cKDTree(oc)
            for kk in range(4):
                a,b=t.query(C,k=4);v=C-oc[b[:,kk]];l=np.linalg.norm(v,axis=1);need=.8*(R+orr[b[:,kk]])-l;m=(need>.1)&mv&(orr[b[:,kk]]<6);i=np.flatnonzero(m);U[i]+=v[i]/l[i].clip(.05)[:,None]*np.minimum(need[i],2.)[:,None]*.7;w[i]=np.maximum(w[i],.5);nc+=len(i) if kk==0 else 0
        print(sysn[0],it,'lihaksessa',nm_,'päällekkäin',nc,'luussa',nb,'puute enint %.1f'%mb,'| iholla',len(i),'%.1f'%(need[m].max() if len(i) else 0),flush=True)
        if it==ITS-1:OTH.append((C,R));break
        L=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)+.5;iL=1/L;iL[len(E)-G['nl']:]=4.;A=sp.coo_matrix((np.r_[iL,iL],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A;M=np.zeros(n);np.add.at(M,E.ravel(),np.repeat(L/2,2));M=M.clip(1);ELL=11.
        wd=np.where(~mv,1e5,np.where(w>=1,250.,np.where(w>0,16.,M)));B=Lp@sp.diags(1/M)@Lp*ELL**4+Lp*30.;u=sla.splu((sp.diags(wd)+B).tocsc()).solve(wd[:,None]*U)
        adj=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)).tocsr();adj=adj+adj.T;ad2=(adj@adj+adj+sp.eye(n)).tocsr()
        for k in MOV:
            no=G['VN'][k];x=X[sl(k)];nk=np.unique(no);kk=min(6,len(nk));a,b=cKDTree(C[nk]).query(x,k=kk);a=a.reshape(len(x),kk);nb_=nk[b.reshape(len(x),kk)];ww=(np.exp(-(a/4.)**2)+1e-9)*(np.asarray(ad2[np.repeat(no,kk),nb_.ravel()]).reshape(len(x),kk)>0);s=ww.sum(1);b0=s<1e-8;ww/=s.clip(1e-12)[:,None];uv=(ww[:,:,None]*u[nb_]).sum(1);uv[b0]=u[no[b0]]
            uv[cord(x)|ear(x)|((k in UK)&(x[:,2]>1472))]=0;X[sl(k)]=x+uv
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
