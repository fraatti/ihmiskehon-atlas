# kiinteat.py <in> <out>: solid pairs: plantaris out of the femur, thymus out of the sternum, rectum out of the sacrum
import shutil,sys,os,scipy.sparse.linalg as sla;from lib import *
d=D(sys.argv[1]);X=d.X.copy()
def ulos(parts,obst,ELL,gap,dirn=None,its=8,avoid=()):
    idx=np.concatenate([np.arange(VO[k],VO[k+1]) for k in parts]);x0=X[idx].copy();_,fi,w=np.unique(np.round(x0*50).astype(np.int64),axis=0,return_index=True,return_inverse=True);w=w.ravel();x=x0[fi];N=len(x);off=np.cumsum([0]+[P[k]['v'] for k in parts]);f=np.vstack([w[tri(k)+o] for k,o in zip(parts,off)]);e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:],f[:,[2,0]]]),1),axis=0);e=e[e[:,0]!=e[:,1]]
    pr=cKDTree(x).query_pairs(1.5,output_type='ndarray');e=np.unique(np.vstack([e,pr]),axis=0);l=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1).clip(.3);A=sp.coo_matrix((np.r_[1/l,1/l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(N,N)).tocsr();Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A;mm=np.zeros(N);np.add.at(mm,e.ravel(),np.repeat(l/2,2))
    ov=np.vstack([X[sl(k)] for k in obst]);of=np.vstack([tri(k)+o for k,o in zip(obst,np.cumsum([0]+[P[k]['v'] for k in obst]))]);z0=sd(x,ov,of)[0];y=x.copy()
    for it in range(its):
        z,_,cp=sd(y,ov,of);need=gap-z;m=need>.05;g=(y-cp)*np.sign(z)[:,None];g/=np.linalg.norm(g,axis=1,keepdims=True).clip(1e-9)
        if dirn is not None:g=g*.25+np.array(dirn);g/=np.linalg.norm(g,axis=1,keepdims=True)
        if not m.any():break
        K=sp.diags(mm/ELL**2+np.where(m,4.,0))+Lp;u=sla.splu(K.tocsc()).solve(np.where(m,4.*need.clip(0),0)[:,None]*g);y+=u
    z1=sd(y,ov,of)[0];X[idx]=x0+(y-x)[w];print([nm(k) for k in parts],'sisällä',(z0<-.3).sum(),'%.1f mm ->'%max(0,-z0.min()),(z1<-.3).sum(),'%.1f mm'%max(0,-z1.min()),'siirto enint %.1f'%np.linalg.norm(y-x,axis=1).max(),flush=True)
def paalla(parts,ks,Xa): # how deep are the parts inside the neighbours
    r=[]
    for a in parts:
        for b in ks:
            for p,q in((a,b),(b,a)):
                x,v=Xa[sl(p)],Xa[sl(q)];m=((x>v.min(0))&(x<v.max(0))).all(1)
                if m.any():z=sd(x[m],v,tri(q))[0];(z<-1).sum()>2 and r.append((round(float(-z.min()),1),int((z<-1).sum()),P[p]['n'],P[q]['n']))
    return sorted(r)[::-1][:9]
NB=lambda parts:[k for k,p in enumerate(P) if p['s'] in('artery','vein','bone','uro','digest','heart','resp','endo','muscle','lig','cart') and k not in parts and (X[sl(k)].min(0)<X[sl(parts[0])].max(0)+2).all() and (X[sl(k)].max(0)>X[sl(parts[0])].min(0)-2).all()]
I=lambda *a:[ID[i] for i in a]
if len(sys.argv)<4:
  for parts,obst,ELL,gap,dr in((I('FMA22560'),I('FMA24474'),9.,.1,None),(I('FMA22561'),I('FMA24475'),9.,.1,None),(I('FMA71194','FMA71195'),I('FMA7486','FMA7487'),14.,.8,(0,1,0)),(I('FMA14544'),I('FMA16202'),16.,.8,(0,-1,0))):
    b=NB(parts);print('ennen',paalla(parts,b,X));ulos(parts,obst,ELL,gap,dr);print('jälkeen',paalla(parts,b,X))
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for f in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+f,H+sys.argv[2])
