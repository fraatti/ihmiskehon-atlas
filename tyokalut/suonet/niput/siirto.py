# siirto.py <in dir> <out dir>: vessels, nerves and thin scalp sheets that come out through the skin are moved smoothly under it (rest pose)
import sys,shutil,os;from lib import *;import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
d=D(sys.argv[1]);X=d.X.copy();X0=X.copy();xs=X[sl(SKIN)];fs=tri(SKIN)
en=lambda k:(P[k]['en'] or P[k]['n'])
def solid(ks): return trimesh.Trimesh(np.concatenate([X0[sl(k)] for k in ks]),np.concatenate([tri(k)+o for k,o in zip(ks,np.cumsum([0]+[P[k]['v'] for k in ks]))]),process=False)
SH=[ID[i] for i in('FMA46768','FMA46763','FMA46764','FMA46759','FMA46760','FMA46761','FMA46762')] # galea and its thin muscles
MU=[k for k,p in enumerate(P) if p['s'] in('muscle','bone','cart') and k not in SH]
ms=solid(MU);rs=RMI(ms);bo=solid([k for k,p in enumerate(P) if p['s']=='bone']);rb=RMI(bo)
fn=np.cross(xs[fs[:,1]]-xs[fs[:,0]],xs[fs[:,2]]-xs[fs[:,0]]);vn=np.zeros_like(xs);[np.add.at(vn,fs[:,i],fn) for i in range(3)]
_,wi=np.unique(np.round(xs*20),axis=0,return_inverse=True);wi=wi.ravel();q=np.zeros((wi.max()+1,3));np.add.at(q,wi,vn);vn=q[wi];vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
tr=cKDTree(xs);a,b=tr.query(xs,k=24);g=np.exp(-(a/6)**2);vn2=(vn[b]*g[:,:,None]*((vn[b]*vn[:,None]).sum(2)>.2)[:,:,None]).sum(1);vn2/=np.linalg.norm(vn2,axis=1,keepdims=True)+1e-12
s_=np.sign((fn/np.linalg.norm(fn,axis=1,keepdims=True).clip(1e-9)*1).sum()) # outward winding check
test=np.array([[0,-60,1700.]]);out=np.sign((vn2[tr.query([[0,-40,1640.]])[1][0]])[2]);vn2*=out
def room(cp,n,r): # inward distance from the skin to the first muscle or bone
    o=cp-n*.05;h=np.full(len(o),40.);l,ri,_=r.intersects_location(o,-n,multiple_hits=False);h[ri]=np.minimum(np.linalg.norm(l-o[ri],axis=1),40);return h
def ear(x): return (np.abs(x[:,0])>55)&(x[:,2]>1470)&(x[:,2]<1570)&(x[:,1]>-125)&(x[:,1]<-55)
def radius(k): # local caliber of a tube part from volume and area of its surroundings
    x=X0[sl(k)];f=tri(k);A=np.linalg.norm(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]),axis=1).sum()/2;V=abs(np.einsum('ij,ij->i',x[f[:,0]],np.cross(x[f[:,1]],x[f[:,2]])).sum()/6);return float(np.clip(2*V/max(A,1e-6),.4,4))
skip=lambda k:'silmä' in P[k]['n'].lower()
CORDP=[ID[i] for i in('FMA19235','FMA19236','Z4139b','Zb2ef8','Z50af3','Za3790','Z9efca','Z6d2a9')]
import scipy.sparse.linalg as sla
def push(T,depth,ELL,its=5,grow=True,link=True,lim=-.3,back=False):
    """moves the walls that are out of the skin (or touch it) under it; the move fades along the walls with the length ELL"""
    idx=np.concatenate([np.arange(VO[k],VO[k+1]) for k in T]);RA=np.concatenate([np.full(P[k]['v'],radius(k)) for k in T]);SD=np.load(H+'d0/sd.npy')[idx];m=SD>-30;idx=idx[m];RA=RA[m];MAXT={'vein':2.5,'nervep':2.5,'artery':3.,'lymf':3.};TP=np.array([MAXT.get(P[k]['s'],1.) for k in OW[idx]])
    # graph of the walls: edges of the parts, and links where two parts touch
    xx=X[idx];_,wd=np.unique(np.c_[OW[idx],np.round(X0[idx]*20)].astype(np.int64),axis=0,return_inverse=True);wd=wd.ravel();N=wd.max()+1;first=np.zeros(N,int);first[wd]=np.arange(len(wd))
    loc=np.full(len(X0),-1);loc[idx]=wd;E=[]
    for k in T:
        f=loc[tri(k)+VO[k]];f=f[(f>=0).all(1)];E+=[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]
    E=np.vstack(E);E=E[E[:,0]!=E[:,1]];E=np.unique(np.sort(E,1),axis=0);xf=xx[first];ow=OW[idx][first];l=np.linalg.norm(xf[E[:,0]]-xf[E[:,1]],axis=1).clip(.15);c=1/l;mm=np.zeros(N);np.add.at(mm,E.ravel(),np.repeat(l/2,2))
    if link:pr=cKDTree(xf).query_pairs(1.,output_type='ndarray');pr=pr[ow[pr[:,0]]!=ow[pr[:,1]]];E=np.vstack([E,pr]);c=np.r_[c,np.full(len(pr),1.)]
    A=sp.coo_matrix((np.r_[c,c],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(N,N)).tocsr();Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A
    mm=np.maximum(mm,.05);RA=RA[first];TP=TP[first];Sx=sp.diags(mm/ELL**2)+Lp
    x=xf.copy();CORD=np.isin(ow,CORDP)&(np.abs(xf[:,0])<40)&(xf[:,2]>712)&(xf[:,2]<792) # spermatic cord: its place is right, the skin fold behind the root of the penis is too deep there
    BOX=ear(x)|CORD;tk=cKDTree(xf)
    for it in range(its):
        z,ti,cp=sd(x,xs,fs);n=vn2[tr.query(cp)[1]];dr=np.where(z[:,None]>.3,cp-x,-n);dr/=np.linalg.norm(dr,axis=1,keepdims=True).clip(1e-9)
        if it==0:rm=room(cp,n,rs)
        lo=depth(rm,RA,TP)*(1,.7,.5,.4,.3,.3,.3,.3)[it];bad=(z>lim)&~BOX;j=np.flatnonzero(bad);print('kierros',it,'ulkona',(z>0).sum(),'siirrettäviä',len(j),'suurin',z[~BOX].max().round(1),flush=True)
        if not len(j):break
        req=z+lo;tg=np.zeros(N);dv=np.zeros((N,3));tj=cKDTree(x[j])
        if grow: # the whole section of a tube moves, so its caliber stays
            for i in np.unique(np.concatenate(tk.query_ball_point(xf[j],8.)).astype(int)):
                q=np.array(tj.query_ball_point(x[i],2*RA[i]+.6),int)
                if len(q):q=j[q];q=q[ow[q]==ow[i]]
                if len(q):tg[i]=req[q].max();dv[i]=(dr[q]*req[q][:,None]).sum(0)
        else:tg[j]=req[j].clip(.02);dv[j]=dr[j]
        tg[CORD]=0;h=np.flatnonzero(tg>0);dv[h]/=np.linalg.norm(dv[h],axis=1,keepdims=True).clip(1e-9);U=np.zeros((N,3));U[h]=dv[h]*tg[h,None]
        K=Sx+sp.diags(np.where(CORD,50.,np.where(tg>0,5.,0)));x=x+sla.splu(K.tocsc()).solve(np.where(tg>0,5.,0)[:,None]*U)
    if back: # no deeper than needed: the smallest share of the move that keeps the whole section under the skin
        m=np.linalg.norm(x-xf,axis=1)>.3;q=np.flatnonzero(m);al=np.zeros(N);al[q]=1;ok_=np.ones(len(q),bool);l0=depth(rm,RA,TP)[q]
        for t in np.arange(.9,-.01,-.1):
            z=sd(xf[q]+t*(x-xf)[q],xs,fs)[0];ok_&=(z<-.8*l0);al[q[ok_]]=t
        tq=cKDTree(xf[q]);b=np.zeros(N)
        for i in q:
            r=np.array(tq.query_ball_point(xf[i],2*RA[i]+1.5),int);b[i]=al[q[r[ow[q[r]]==ow[i]]]].max()
        g=sla.splu((sp.diags(mm/6.**2)+Lp).tocsc()).solve(mm/6.**2*b);b=np.clip(np.maximum(g,b*.9),0,1);print('  siirtoa palautettu, osuus jäljellä keskim. %.2f'%b[q].mean());x=xf+(x-xf)*b[:,None]
    X[idx]=X[idx]+(x-xf)[wd]
push([k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep','lymf') and not skip(k)]+[ID['FMA19235'],ID['FMA19236']],lambda rm,ra,tp:np.clip(.35*(rm-2*ra),.35,tp),14.,back=True)
push([k for k,p in enumerate(P) if p['s'] in('artery','vein','nervep','lymf') and not skip(k)],lambda rm,ra,tp:np.clip(.25*(rm-2*ra),.3,1.),8.,4)
# scalp sheets: depth order kept, squeezed between skull and skin
for rep in range(3):
  for k in SH:
    x=X[sl(k)];z,_,cp=sd(x,xs,fs);n=vn2[tr.query(cp)[1]];rm=room(cp,n,rb);t=cKDTree(x);nb=t.query(x,k=40,distance_upper_bound=9)[1];zz=np.r_[z,np.nan];lo=np.nanmin(-zz[nb],1);hi=np.nanmax(-zz[nb],1);th=np.maximum(hi-lo,.3)
    top=np.clip(.35*(rm-th),.15,2.);bot=np.minimum(top+th,np.maximum(rm-.1,top+.15));need=np.clip((top-lo+.2)/.4,0,1);r_=np.r_[rm,np.nan]
    nd=top+(-z-lo)/th*(bot-top);a,b=t.query(x,k=30);g=np.exp(-(a/4)**2);g/=g.sum(1,keepdims=True);sh=(g*((nd+z)*need)[b]).sum(1);X[sl(k)]=x-n*sh[:,None];rep==2 and print(nm(k),'jää ulos %.1f'%sd(X[sl(k)],xs,fs)[0].max())
# the rest: a few vertices of muscles, ligaments and bones, less than about 2 mm
Z0=np.load(H+'d0/sd.npy');R_=[k for k,p in enumerate(P) if (p['s'] in('muscle','lig','bone','cart','lymf') and not skip(k)) and (Z0[sl(k)]>-.15).any()];print(len(R_),'muuta osaa');push(R_,lambda rm,ra,tp:np.full(len(rm),.25),4.,6,False,False,-.12)
u=np.linalg.norm(X-X0,axis=1);ch=[k for k in range(len(P)) if u[sl(k)].max()>.05]
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
q=np.flatnonzero(u>.3);bv,bf=np.asarray(ms.vertices),np.asarray(ms.faces);w0=np.abs(wn(X0[q],bv,bf))>.5;w1=np.abs(wn(X[q],bv,bf))>.5;Z0=np.load(H+'d0/sd.npy');zz=sd(X[q],xs,fs)[0];np.savez(H+sys.argv[2]+'/siirto.npz',q=q,u=X[q]-X0[q])
print('siirtyneitä osia',len(ch),'lihaksen/luun sisällä siirretyistä %.1f -> %.1f %%'%(w0.mean()*100,w1.mean()*100))
for k in sorted(ch,key=lambda k:-u[sl(k)].max())[:60]:
    m=OW[q]==k
    if not m.any():continue
    e=edges=np.unique(np.sort(np.vstack([tri(k)[:,[0,1]],tri(k)[:,[1,2]]]),1),axis=0);x0,x1=X0[sl(k)],X[sl(k)];l0=np.linalg.norm(x0[e[:,0]]-x0[e[:,1]],axis=1);l1=np.linalg.norm(x1[e[:,0]]-x1[e[:,1]],axis=1);r=l1[l0>.3]/l0[l0>.3];b=np.argmax(u[sl(k)])
    print('siirto %.1f mm (ulkona %.1f -> %.1f), pisteitä %d %%, sisällä lihaksessa/luussa %.0f -> %.0f %%, särmät p1 %.2f p99 %.2f  %s @%s'%(u[sl(k)].max(),Z0[sl(k)].max(),zz[m].max(),m.sum()/P[k]['v']*100,w0[m].mean()*100,w1[m].mean()*100,*np.percentile(r,[1,99]),nm(k),x0[b].round().astype(int).tolist()))
