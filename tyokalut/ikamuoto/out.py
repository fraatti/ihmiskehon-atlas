import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import pickle,json,numpy as np,trimesh,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
from trimesh.ray.ray_pyembree import RayMeshIntersector
from mh import FB; from r import *; from wr import fields,norwood
H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/';d=pickle.load(open(H+'fit2.pkl','rb'))
Y,D,yb,vis,ear=(d[k] for k in('Y','D','yb','vis','ear'))
S,O=pickle.load(open(H+'skin.pkl','rb'));parts,info=pickle.load(open(H+'../parts.pkl','rb'))
av,af,_=S['FMA7163'];oz=np.load(H+'outer.npz');of=oz['f'];ou=np.unique(of);rem=-np.ones(len(av),int);rem[ou]=np.arange(len(ou));AV=av[ou];AF=rem[of];AN=vn(AV,AF);NA=len(AV)
WR,WD=fields(d)      # on the fitted model
# --- correspondence atlas outer vertex -> fitted model (dense samples, position + normal)
fk=(vis[FB].min(1)>3)&~ear[FB].any(1);F=FB[fk];bc=np.array([(a,b,1-a-b) for a in np.linspace(0,1,5) for b in np.linspace(0,1,5) if a+b<=1.001])
SF=np.repeat(F,len(bc),0);SB=np.tile(bc,(len(F),1));n=vn(Y,FB)
SP=(Y[SF]*SB[:,:,None]).sum(1);SN=(n[SF]*SB[:,:,None]).sum(1);SN/=np.linalg.norm(SN,axis=1,keepdims=True)+1e-9
tr=cKDTree(np.c_[SP,SN*22]);q,i=tr.query(np.c_[AV,AN*22],k=12);w=np.exp(-(q/(q[:,:1]+1.5))**2);w/=w.sum(1,keepdims=True)
pick=lambda a:((a[SF[i]]*SB[i][:,:,:,None]).sum(2)*w[:,:,None]).sum(1)
DA=pick(D);wa=pick(WR[:,None])[:,0];wd=pick(WD)
dist=np.linalg.norm(SP[i[:,0]]-AV,axis=1);print('corr dist med/p95/max',np.percentile(dist,[50,95,100]))
E=trimesh.Trimesh(AV,AF,process=False).edges_unique;le=np.linalg.norm(AV[E[:,0]]-AV[E[:,1]],axis=1);wE=1/np.maximum(le,1)
A=sp.coo_matrix((np.r_[wE,wE],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NA,NA)).tocsr();P=sp.diags(1/np.asarray(A.sum(1)).ravel())@A;L=sp.eye(NA)-P
# genitals and other places without a counterpart: harmonic fill
gen=(abs(AV[:,0])<40)&(AV[:,2]>690)&(AV[:,2]<835)&(AV[:,1]<-120)
bad=gen|(dist>14);print('filled',bad.sum())
face=np.clip((AV[:,2]-1410)/20,0,1)
DA[gen]=0;c=np.where(gen,2.,np.where(bad,0,np.where(face>0,25.,4.)));M=sp.diags(c+1e-6)+2*(L.T@L);DA=sl.splu(M.tocsc()).solve(c[:,None]*DA)
# --- clamp against deeper parts
sel=lambda *k:[(a[2],a[3]) for a in [(p[0],info[p[0]][2],np.asarray(p[1],float),np.asarray(p[2])) for p in parts] if a[1] in k]
def cat(x):
    o=0;V=[];G=[]
    for v,f in x: V.append(v);G.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(G)
hard=cat(sel('bone','cart','tooth','sense'));mus=cat(sel('muscle'))
def depth(m,V,N,mx=130.):
    R=RayMeshIntersector(trimesh.Trimesh(*m,process=False));o=np.full(len(V),mx);loc,ri,_=R.intersects_location(V+N*6,-N,multiple_hits=False)
    o[ri]=np.linalg.norm(loc-(V+N*6)[ri],axis=1)-6;return o
nD=AN.copy()
db,dmu=depth(hard,AV,nD),depth(mus,AV,nD)
kb=cKDTree(trimesh.sample.sample_surface(trimesh.Trimesh(*hard,process=False),150000,seed=1)[0]);db=np.minimum(db,kb.query(AV)[0]+0.0)
lim=np.minimum(np.maximum(db-1.5,0),np.maximum(dmu-.5,0)+.13*np.maximum(np.minimum(db,130)-np.maximum(dmu,0),0)+1.)
nd=(DA*nD).sum(1);over=np.maximum(-nd-lim,0);print('clamped',(over>.2).sum(),'of',NA,'max',over.max())
DA0=DA.copy();DA=DA+over[:,None]*nD
for _ in range(6):  # smooth only the clamped neighbourhood, re-clamp
    k=np.clip(over/2,0,1);k=np.maximum(k,P@k);DA=DA+(k*.5)[:,None]*(P@DA-DA);nd=(DA*nD).sum(1);DA+=np.maximum(-nd-lim,0)[:,None]*nD
def flips(V,G,U): 
    f0=np.cross(V[G[:,1]]-V[G[:,0]],V[G[:,2]]-V[G[:,0]]);W=V+U;f1=np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]);return (f0*f1).sum(1)<0
for it in range(30):
    b=flips(AV,AF,DA)
    if it==0: print('flips outer first',b.sum())
    if not b.any(): break
    k=np.zeros(NA);k[AF[b].ravel()]=1;k=np.maximum(k,.6*(P@k>0));DA=DA+k[:,None]*.6*(P@DA-DA)
print('flips outer',flips(AV,AF,DA).sum(),'it',it)
nd=(DA*nD).sum(1)
print('muscle poke: now',(dmu<0).mean().round(4),'aged, muscle unshrunk',((dmu+nd)<0).mean().round(4),'max',-(dmu+nd).min().round(2),'| hard: now',(db<1).mean().round(4),'aged',((db+nd)<0.0).mean().round(4))
out={}
tree=cKDTree(AV)
def follow(V,k=8,s=6.):
    q,i=tree.query(V,k=k);w=np.exp(-(q/(q[:,:1]+s))**2);w/=w.sum(1,keepdims=True);return i,w
def give(V,k=8,s=6.):
    i,w=follow(V,k,s);return (DA[i]*w[:,:,None]).sum(1),(wa[i]*w).sum(1),(wd[i]*w[:,:,None]).sum(1)
FD,FW,FR=give(av,20,9.);FD[ou],FW[ou],FR[ou]=DA,wa,wd
nrm=lambda a,al:(lambda l:np.where(l>1e-3,a/np.maximum(l,1e-9),al))(np.linalg.norm(a,axis=1,keepdims=True))
hs=S['FMA70751'][0]
def put(id,Dv,W,R,N): out['disp_'+id]=Dv.astype(np.float32);out['wr_'+id]=np.clip(W,0,1).astype(np.float32);out['wdir_'+id]=nrm(R,[1.,0,0]).astype(np.float32);out['norw_'+id]=N.astype(np.float32)
put('FMA7163',FD,FW,FR,norwood(av,hs,True))
for id in('FMA70751','FMA71098'):
    V=S[id][0];a,b,c_=give(V,12,8.);put(id,a,b*0,c_,norwood(V,hs,False) if id=='FMA70751' else np.ones(len(V)))
# ears (system 'sense', bonus): follow skin at the root + measured lengthening 65->78 mm
ep=next(np.asarray(p[1],float) for p in parts if p[0]=='FMA52780');Q=np.zeros_like(ep)
for s in(1,-1):
    m=ep[:,0]*s>0;z=ep[m][:,2];za=z.max()-.25*np.ptp(z);b=give(ep[m],12,10.)[0].mean(0);Q[m]=b*[1,1,.5];Q[m,2]+=.1724*(z-za)
put('FMA52780',Q,np.full(len(ep),.15),np.tile([0,0,1.],(len(ep),1)),np.ones(len(ep)))
np.savez_compressed(H+'ika.npz',**out)
inn=np.ones(len(av),bool);inn[ou]=False
Ei=trimesh.Trimesh(av,af,process=False).edges_unique;Ai=sp.coo_matrix((np.ones(2*len(Ei)),(np.r_[Ei[:,0],Ei[:,1]],np.r_[Ei[:,1],Ei[:,0]])),(len(av),)*2).tocsr();Pi=sp.diags(1/np.maximum(np.asarray(Ai.sum(1)).ravel(),1))@Ai
for it in range(60):
    b=flips(av,af,FD)
    if it==0: print('flips whole first',b.sum())
    if not b.any(): break
    k=np.zeros(len(av));k[af[b].ravel()]=1;k=np.maximum(k,.7*(Pi@k>0))*inn;FD=FD+k[:,None]*.7*(Pi@FD-FD)
out['disp_FMA7163']=FD.astype(np.float32);np.savez_compressed(H+'ika.npz',**out)
b=flips(av,af,FD);mo=np.linalg.norm(DA,axis=1);print('flips whole',b.sum(),'/',len(af),'disp outer max/med',mo.max(),np.median(mo),AV[mo.argmax()])
pickle.dump(dict(av=av,af=af,FD=FD,AV=AV,AF=AF,DA=DA,wa=wa,wd=wd,ou=ou),open(H+'res.pkl','wb'))
