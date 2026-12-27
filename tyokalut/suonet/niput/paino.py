# paino.py <in> <out> <iterations>: skinning weights of the skin and of the soft parts under it are refitted so that nothing comes through the posed skin.
# For every pose a point that is out gives a wanted displacement (to the point: inwards, to the skin over it: outwards); the weights change by least squares over all poses, evenly in space.
import re,sys,time,shutil,os;from lib import *
IN,OUT,NIT=sys.argv[1],sys.argv[2],int(sys.argv[3]);d=D(IN);X=d.X;W0=dense(d.W).astype('f4');T0=time.time();lg=lambda *a:print('%4.0f s'%(time.time()-T0),*a,flush=True)
sst=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
fs=tri(SKIN);sk=sl(SKIN);xs=X[sk]
if len(sys.argv)>4: W=dense(D(sys.argv[4]).W).astype('f4')
else: W=W0.copy()
nerve=lambda k:P[k]['s'] in('sense','tooth','skin','nerve') or 'silmä' in P[k]['n'].lower() or P[k]['id']=='FMA59815'
cont=np.array([not nerve(k) for k in range(len(P))]);q=np.flatnonzero(cont[OW]);z,ti,cp=sd(X[q],xs,fs);m=z>-32;q=q[m];z=z[m];ti=ti[m];cp=cp[m];ears=(np.abs(X[q][:,0])>55)&(X[q][:,2]>1470);out0=(z>.4)|ears;q=q[~out0];z=z[~out0];ti=ti[~out0];cp=cp[~out0]
# samples: one point per 5 mm cell of each part, 3 mm near the skin
h=np.where(z>-9,4.5,9.);key=np.c_[OW[q],np.floor(X[q]/h[:,None])].astype(np.int64);_,i0=np.unique(key,axis=0,return_index=True);S_=q[i0];zs=z[i0];tis=ti[i0];cps=cp[i0];lg('pisteitä',len(q),'näytteitä',len(S_))
def bary(p,t,V):
    a,b,c=V[t[:,0]],V[t[:,1]],V[t[:,2]];e0,e1,e2=b-a,c-a,p-a;d00,d01,d11,d20,d21=[(u*v).sum(1) for u,v in((e0,e0),(e0,e1),(e1,e1),(e2,e0),(e2,e1))];n=d00*d11-d01**2+1e-12;v=(d11*d20-d01*d21)/n;w=(d00*d21-d01*d20)/n;return np.stack([1-v-w,v,w],1)
ht=fs[tis];hb=bary(cps,ht,xs)
SY=np.array([P[k]['s'] for k in OW[S_]]);fixed=np.isin(SY,('bone','cart'))
bx=np.concatenate([X[sl(k)] for k,p in enumerate(P) if p['s'] in('bone','cart')]);tb=cKDTree(bx);db=tb.query(X[S_])[0];att=np.isin(SY,('muscle','lig'));LIG=np.array([P[k]['s']=='lig' or P[k]['id'].startswith('nivelrusto') or P[k]['id'] in('spinal_cord','spinal_n_L','spinal_n_R','cauda') or 'kierukka' in P[k]['n'].lower() for k in OW[S_]])
be=np.where(fixed|LIG,0,np.where(att,sst((db-1.2)/7),1.)) # attachments stay on their bones
ARM=[i for g,i in GI.items() if g[:-1] in('hum','ulna','rad','hand') or g[0]=='d' and g[1].isdigit()];armw=W0[sk][:,ARM].sum(1)
x=xs;free=np.ones(len(x));free*=1-sst((x[:,2]-1395)/45) # head and neck
trunk=armw<.5;free[trunk]*=(1-sst((x[trunk,2]-545)/40)*sst((1010-x[trunk,2])/40)) # under the shorts the skin stays as it is
free*=np.where(armw>.5,sst((x[:,2]-835)/50),1);free*=sst((x[:,2]-60)/60) # hands and feet: fitted to grips and ground
if len(sys.argv)>5:free[:]=0 # the skin stays
lg('iho liikkuu',(free>.5).mean())
_,wi=np.unique(np.round(xs*50),axis=0,return_inverse=True);wi=wi.ravel();cw=np.bincount(wi)
def cand(Xp,Wp,n=6): # candidate groups: those present in the neighbourhood
    r=np.random.default_rng(0).choice(len(X),40000,replace=False);t=cKDTree(X[r]);a,b=t.query(Xp,k=60,workers=2);g=np.exp(-(a/30)**2);A=np.zeros((len(Xp),NG),'f4')
    for s in range(0,len(Xp),20000):A[s:s+20000]=np.einsum('nk,nkj->nj',g[s:s+20000],W0[r][b[s:s+20000]])
    A=A/A.sum(1,keepdims=True).clip(1e-9)+2*Wp;o=np.argsort(-A,1)[:,:n];ok=np.take_along_axis(A,o,1)>.02;return o,ok
CS=cand(X[S_],W0[S_]);CK=cand(xs,W0[sk]);lg('ehdokkaat')
def kern(Xp,Wp,k,s): # neighbours that move alike
    a,b=cKDTree(Xp).query(Xp,k=k,workers=3);g=np.exp(-(a/s)**2/2).astype('f4')
    for c in range(0,len(Xp),10000):
        w=np.abs(Wp[c:c+10000,None]-Wp[b[c:c+10000]]).sum(2);g[c:c+10000]*=np.exp(-(w/.5)**2/2)
    return b,g
KS=kern(X[S_],W0[S_],36,8.);uq=np.unique(wi,return_index=True)[1];KK=kern(xs[uq],W0[sk][uq],56,8.);lg('naapurit')
C,N=clips(11);C1,N1=clips(1);ex=[i for i,n in enumerate(N1) if n[0]=='ojentajat' or n[0] in('pystypunnerrus','nosto','jooga') and i%2==0 and tuple(n) not in {tuple(t) for t in N}][:18];C=list(C)+[C1[i] for i in ex];PW=np.array([5. if re.match('kasi (90|120|145)',n) else 1. for n in syn()]+[1.]*(len(C)-len(ex))+[4.]*len(ex));G=list(syn().values())+list(C);G=np.array(G);lg(len(G),'asentoa');GF=G.reshape(len(G),NG,12)
def top4(A):
    v=-np.sort(-A,1)[:,4:5];A=np.maximum(A-v,0);return A/A.sum(1,keepdims=True)
fnorm=lambda V:(lambda n:n/np.linalg.norm(n,axis=1,keepdims=True).clip(1e-9))(np.cross(V[fs[:,1]]-V[fs[:,0]],V[fs[:,2]]-V[fs[:,0]]))
flip=np.sign(((X[S_]-cps)*fnorm(xs)[tis]).sum(1)[zs<-1].mean())*-1;lg('suunta',flip)
need=np.minimum(np.maximum(-zs,0)*.4,1.2) # depth to keep in the poses
def solve(Xp,Wp,cd,items,lam):
    """items: per pose (index, displacement, weight) ; least squares for the change of the weights"""
    o,ok=cd;n,J=o.shape;A=np.zeros((n,J,J),'f4');b=np.zeros((n,J),'f4');Xh=np.c_[Xp,np.ones(n)];hit=np.zeros(n);act=np.zeros(n,bool)
    for i,_,_ in items:act[i]=True
    ia=np.flatnonzero(act);inv=np.full(n,-1);inv[ia]=np.arange(len(ia));A=np.zeros((len(ia),J,J));b=np.zeros((len(ia),J))
    for g,(i,dl,w) in enumerate(items):
        M=GF[g][o[ia]].reshape(len(ia),J,3,4);Y=np.einsum('njab,nb->nja',M,Xh[ia]);y=np.einsum('nj,nja->na',np.take_along_axis(Wp[ia],o[ia],1),Y);R=Y-y[:,None]
        w=w*PW[g];r=np.full(len(ia),.12);D_=np.zeros((len(ia),3));k=inv[i];r[k]=w;D_[k]=dl
        A+=np.einsum('n,nja,nka->njk',r,R,R);b+=np.einsum('n,nja,na->nj',r,R,D_)
    A+=np.eye(J)*(lam*len(items)+1e-3);b*=ok[ia];A+=np.einsum('nj,jk->njk',(~ok[ia])*1e6,np.eye(J));x_=np.linalg.solve(A,b[:,:,None])[:,:,0];s=np.abs(x_).sum(1);x_*=np.minimum(1,.35/s.clip(1e-9))[:,None];out=np.zeros((n,NG),'f4');np.put_along_axis(out,o[ia]*0+o[ia],0,1) if 0 else None
    tmp=np.zeros((len(ia),NG),'f4');np.put_along_axis(tmp,o[ia],x_.astype('f4'),1);out[ia]=tmp;return out,act
def spread(K,D_,act): # the change is shared by the neighbours that move alike
    b,g=K;gw=g*act[b];s=gw.sum(1)/g.sum(1);r=np.zeros_like(D_)
    for c in range(0,len(b),10000):r[c:c+10000]=np.einsum('nk,nkj->nj',gw[c:c+10000],D_[b[c:c+10000]])
    return r/gw.sum(1).clip(1e-9)[:,None]*np.clip(s*3.,0,1)[:,None]
ws=W[sk].copy();wc=W[S_].copy();best=None
alive=np.ones(len(S_),bool);seen=np.zeros(len(S_),bool)
for it in range(NIT):
    t1=time.time();IS=[];IK=[];tot=0;big=0;sq=0;fx=0;mxx=[]
    for g in range(len(G)):
        v=(ws@GF[g]).reshape(-1,3,4);v=np.einsum('nab,nb->na',v[:,:,:3],xs)+v[:,:,3];y=(wc@GF[g]).reshape(-1,3,4);y=np.einsum('nab,nb->na',y[:,:,:3],X[S_])+y[:,:,3]
        fnn=fnorm(v)*flip;hp=np.einsum('nk,nka->na',hb,v[ht]);hn=fnn[tis];a0=((y-hp)*hn).sum(1);o=np.zeros(len(y),bool);al=np.flatnonzero(alive);o[al]=np.abs(wn(y[al],v,fs))<.5;seen|=o|((a0>-need-4)&(zs>-16))
        a0[~alive]=-99
        c=np.flatnonzero(o|((a0>-need)&(zs>-14)));r=near(y[c],v,fs);oc=o[c];sz=np.where(oc,r[0],-r[0]);k=sz>-need[c];c=c[k];sz=sz[k];oc=oc[k];cp_=r[2][k];t_=r[1][k]
        if g==5 and it==0:lg('5 asentoa %.1f s'%(time.time()-t1))
        tot+=(sz>1).sum();mxx.append(sz.max() if len(sz) else 0);sq+=PW[g]*(sz.clip(0)**2).sum()
        am=sz+need[c];home=(a0[c]>0)&(a0[c]<3*np.abs(sz)+6);nn=np.where(oc[:,None],(y[c]-cp_),fnn[t_]);nn/=np.linalg.norm(nn,axis=1,keepdims=True).clip(1e-9);nn=np.where(home[:,None],hn[c],nn);am=np.where(home,np.minimum(a0[c]+need[c],am*2+1),am)
        tt=np.where(home[:,None],ht[c],fs[t_]);fr=free[tt].mean(1);share=np.where(fr>.05,1-be[c]*(1-.45*fr),0.);share=np.clip(share,0,1)
        IS.append((c,-nn*(am*np.where(be[c]>0,np.where(fr>.05,1-.45*fr,1.),0))[:,None],1+am/3))
        # skin: largest demand per vertex
        w_=(am*np.maximum(share,.45*fr));j=np.argsort(w_);D_=np.zeros((len(xs),3));H_=np.zeros(len(xs));vi=tt[j].ravel();D_[vi]=np.repeat(nn[j]*w_[j][:,None],3,0);H_[vi]=np.repeat(w_[j],3);i=np.flatnonzero((H_>.05)&(free>.02));IK.append((i,D_[i],1+H_[i]/3))
    lg('kierros',it,'yli 1 mm läpi',tot,'neliösumma %.0f'%sq,'suurin %.1f, asentojen keskim. suurin %.1f'%(max(mxx),np.mean(mxx)))
    sc=sq
    if it==0:alive=seen.copy();lg('seurattavia näytteitä',alive.sum())
    if best is None or sc<best[0]:best=(sc,ws.copy(),wc.copy())
    if it==NIT-1:break
    DS,aS=solve(X[S_],wc,CS,IS,1.2);aS&=be>0;DS=spread(KS,DS,aS)*be[:,None];wc=top4(np.clip(wc+DS,0,None))
    DK,aK=solve(xs,ws,CK,IK,1.2);a=np.zeros((len(cw),NG),'f4');n=np.bincount(wi,aK);np.add.at(a,wi,DK*aK[:,None]);a/=np.maximum(n,1)[:,None];a=spread(KK,a,n>0)[wi]*free[:,None];ws=top4(np.clip(ws+a,0,None))
sc,ws,wc=best;ddc=wc-W0[S_]
# from the samples to all vertices: change of the weights, evenly from the nearest samples that move alike
A_all=q[np.isin(OW[q],np.unique(OW[S_][~fixed]))];tS=cKDTree(X[S_]);nw=d.W.copy();ch=0
for k in np.unique(OW[A_all]):
    if P[k]['s'] in('bone','cart','lig') or P[k]['id'].startswith('nivelrusto') or P[k]['id'] in('spinal_cord','spinal_n_L','spinal_n_R','cauda') or 'kierukka' in P[k]['n'].lower():continue
    v=np.arange(VO[k],VO[k+1]);a,b=tS.query(X[v],k=24);g=np.exp(-(a/4.)**2/2)+1e-12*np.exp(-a/20.);g=g*np.exp(-(np.abs(W0[v][:,None]-W0[S_][b]).sum(2)/.5)**2/2)+1e-30;g/=g.sum(1,keepdims=True)
    dd=np.einsum('nk,nkj->nj',g,ddc[b]);
    if P[k]['s'] in('muscle','lig'):dd*=sst((tb.query(X[v])[0]-1.2)/7)[:,None]
    if np.abs(dd).sum(1).max()<.02:continue
    w=enc(top4(np.clip(W0[v]+dd,0,None)));m=np.abs(dd).sum(1)>.008;nw[v[m]]=w[m];ch+=1
e=enc(ws);m=np.abs(ws-W0[sk]).sum(1)>.008;w=nw[sk];w[m]=e[m];nw[sk]=w;os.makedirs(H+OUT,exist_ok=True);shutil.copy(H+IN+'/a.v',H+OUT)
if os.path.exists(H+IN+'/x.npy'):shutil.copy(H+IN+'/x.npy',H+OUT)
nw.tofile(H+OUT+'/a.w');lg('muuttuneita osia',ch,'ihon pisteitä',m.sum())
