"""Training shorts of the movement tab: a smooth outward offset of the pelvis and thigh skin -> data/housut.bin (own work, made from the skin surface).
The skin is first opened into a straddle, so that the legs part and the cloth can bridge the groin; the finished cloth is carried back with the same weights.
   python3 kylki.py d9 && python3 housut.py out.bin"""
import sys
from lib import *
from teepainot import SHEET,sst,top4
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
from scipy.sparse import coo_matrix,diags
from skimage.measure import marching_cubes
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
WAIST,HEM,GRID,FIT=967.,580.,5.,10.   # the shader (hou in ydin.js) counts from 962 and 588
o=load(H+'/d8');k=o.k['FMA7163'];X=o.X[sl(o,k)].astype(float);V=o.V[sl(o,k)];W=dense(o.W[sl(o,k)]).astype(float);F=tri(o,k)
ARM=[i for i,n in enumerate(GN) if n[:3] in('hum','uln','rad','han','cla','sca') or n[0]=='d' and n[1:2].isdigit()]
ok=(W[:,ARM].sum(1)<.02)&(X[:,2]>430)&(X[:,2]<1120)
def straddle(ab=27,fl=8): # bone matrices: thighs and all below turned out and slightly forward about the hip joints
    B=np.zeros((NG,3,4));B[:,:,:3]=np.eye(3)
    for s,q in(('L',1),('R',-1)):
        c=np.array(G[GI['thigh'+s]]['j'][0]['p']);a=np.radians(-ab*q);b=np.radians(fl);Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);Rx=np.array([[1,0,0],[0,np.cos(-b),-np.sin(-b)],[0,np.sin(-b),np.cos(-b)]]);R=Ry@Rx
        for n in GN:
            if n[-1]==s and (n[:-1] in('thigh','shin','foot','pat','toes')): B[GI[n],:,:3]=R;B[GI[n],:,3]=c-R@c
    return B
B=straddle();S=pose(X,W,B).astype(float)
gen=(SHEET==3)|((X[:,1]<-128)&(abs(X[:,0])<46)&(X[:,2]>670)&(X[:,2]<835));f=F[ok[F].all(1)&~gen[F].any(1)]
# inside or not: rays in many directions; holes in the skin (the genitals are left out) lose the vote
u=S[np.unique(f)];lo=np.floor(u.min(0))-45;n=np.ceil((u.max(0)+45-lo)/GRID).astype(int);P=np.stack(np.meshgrid(*[lo[i]+GRID*(np.arange(n[i])+.5) for i in range(3)],indexing='ij'),-1).reshape(-1,3)
rm=RMI(trimesh.Trimesh(S,f,process=False));rng=np.random.default_rng(1);D=rng.normal(size=(26,3));D[:,2]*=.35;D/=np.linalg.norm(D,axis=1,keepdims=True)
fn=np.cross(S[f[:,1]]-S[f[:,0]],S[f[:,2]]-S[f[:,0]]);vote=np.zeros(len(P));near=cKDTree(u).query(P,distance_upper_bound=95)[0]<95;I=np.nonzero(near)[0]
sgn=None
for d in D:
    h=rm.intersects_first(P[I],np.tile(d,(len(I),1)));vote[I]+=np.where(h>=0,np.sign(fn[h]@d),0)
if np.median(vote[np.linalg.norm(P-[60,-90,860],axis=1)<20])<0: vote=-vote
occ=(vote>D.shape[0]*.25).reshape(n);print('grid',n,'inside litres',occ.sum()*GRID**3/1e6)
from scipy.ndimage import label
l,c=label(occ);occ=l==np.argmax(np.bincount(l.ravel())[1:])+1
# the front of the groin: a taut sheet from the lower belly to the crotch and the thighs instead of what the skin does there
gx=lo[0]+GRID*(np.arange(n[0])+.5);gy=lo[1]+GRID*(np.arange(n[1])+.5);gz=lo[2]+GRID*(np.arange(n[2])+.5);XX,ZZ=np.meshgrid(gx,gz,indexing='ij');has=occ.any(1);dep=np.where(has,gy[np.argmax(occ,1)],np.nan);hole=((XX/66)**2+((ZZ-775)/88)**2)<1
val=has&~hole;d=np.where(val,dep,-120.);
for _ in range(3000):
    a=np.zeros_like(d);c=np.zeros_like(d)
    for ax in(0,1):
        for s in(1,-1): v=np.roll(val|hole,s,ax);a+=np.where(v,np.roll(d,s,ax),0);c+=v
    d=np.where(hole,a/np.maximum(c,1),d)
Y3=gy[None,:,None];cut=hole[:,None,:]&(Y3<d[:,None,:]);occ&=~cut;occ|=(hole&(ZZ>757))[:,None,:]&(Y3>=d[:,None,:])&(Y3<-70)
R=22;big=edt(~occ)*GRID<=R;clo=edt(big)*GRID>R # closing: a ball of this radius cannot enter the groin, the cleft and the folds
occ=occ|clo;sd=(edt(~occ)-edt(occ))*GRID;g=np.exp(-((P[:,0]/60)**2+((P[:,1]+165)/60)**2+((P[:,2]-745)/95)**2)).reshape(n);g=np.minimum(1,g*1.6);sd=gaussian_filter(sd,2.)*(1-g)+gaussian_filter(sd,4.5)*g
Z=P[:,2].reshape(n);pz=P.reshape(*n,3);legz=np.where(Z<800,1,0)
off=float(os.environ.get("WB","4.0"))+(4.5-float(os.environ.get("WB","4.0")))*sst(960,900,Z)+(FIT-4.5)*sst(800,610,Z);y,q,_,_=marching_cubes(np.pad(sd-off,1,constant_values=50),0.);y=lo+GRID*(y-1+.5)
m=trimesh.Trimesh(y,q,process=True);m=max(m.split(only_watertight=False),key=lambda a:len(a.faces));import fast_simplification as fs
y,q=np.asarray(m.vertices,float),np.asarray(m.faces)
def adj(q,n): e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]);e=np.r_[e,e[:,::-1]];A=coo_matrix((np.ones(len(e)),e.T),shape=(n,n)).tocsr();A.data[:]=1;return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
CR=lambda y:8+14*sst(690,745,y[:,2])*(1-sst(800,850,y[:,2]))
def field(y): # weights and body-shape bytes of the nearest skin, mixed over 9 mm
    g=np.nonzero(ok&~gen)[0];d,j=cKDTree(S[g]).query(y,k=24);w=np.exp(-((d-d[:,:1])/9)**2);w/=w.sum(1,keepdims=True);j=g[j];return np.einsum('nk,nkg->ng',w,W[j]),np.einsum('nk,nkg->ng',w,V[j][:,:,12:15].copy().view(np.int8).astype(float))
A=adj(q,len(y));w,sh=field(y)
for _ in range(10): w=.5*w+.5*(A@w);sh=.5*sh+.5*(A@sh)
for s,t in(('L',1),('R',-1)): # one leg never pulls the other's cloth
    for b in('thigh','shin','pat'): g=GI[b+s];e=w[:,g]*(1-sst(-8,CR(y),y[:,0]*t));w[:,g]-=e;w[:,GI['pelvis']]+=e
w=top4(w);Mi=lambda w:np.einsum('ng,gij->nij',w,B)
def back(y,w): M=Mi(w);return np.linalg.solve(M[:,:,:3],(y-M[:,:,3])[...,None])[...,0]
r=back(y,w);print('cloth surface',len(y),r.min(0).round(),r.max(0).round())
# cut at the waist and the hems along lines of the rest height: triangles across the line are split
def clip(y,q,at,level,keep):
    s=(at-level)*keep;Y=[y];Q=[];new={};n=len(y);ats=[at]
    def mid(a,b):
        nonlocal n
        key=(min(a,b),max(a,b))
        if key not in new: t=s[a]/(s[a]-s[b]);Y.append((y[a]+t*(y[b]-y[a]))[None]);new[key]=n;n+=1
        return new[key]
    for t in q:
        c=s[t]>0;k=c.sum()
        if k==3: Q.append(t)
        elif k: 
            i=int(np.argmax(c) if k==1 else np.argmin(c));a,b,d=t[i],t[(i+1)%3],t[(i+2)%3]
            if k==1: Q.append([a,mid(a,b),mid(a,d)])
            else: p,z=mid(a,b),mid(a,d);Q+=[[p,b,d],[p,d,z]]
    return np.concatenate(Y),np.array(Q)
def tidy(y,q): u,i=np.unique(q,return_inverse=True);return y[u],i.reshape(q.shape)
wa=lambda r:r[:,2]-14*sst(-60,20,r[:,1])   # the back of the waist sits a little higher
y,q=tidy(*clip(y,q,wa(r),WAIST,-1));w,_=field(y)
GUS=float(os.environ.get('GUS','1'))
def settle(y,q):
    A=adj(q,len(y));w,sh=field(y) # the shape bytes stay close to those of the skin below, or an aged belly comes through the waistband
    for _ in range(10): w=.5*w+.5*(A@w)
    for _ in range(int(os.environ.get('SM','0'))): sh=.5*sh+.5*(A@sh)
    for s,t in(('L',1),('R',-1)):
        for b in('thigh','shin','pat'): g=GI[b+s];e=w[:,g]*(1-sst(-8,CR(y),y[:,0]*t));w[:,g]-=e;w[:,GI['pelvis']]+=e
    c=np.exp(-((y[:,0]/75)**2+((y[:,2]-748)/75)**2)**2)[:,None]*GUS;m=w.copy() # the gusset where the legs meet follows both thighs and the pelvis softly
    for _ in range(160): m=.4*m+.6*(A@m);m=w*(1-np.minimum(1,c*1.6))+m*np.minimum(1,c*1.6)
    return top4(m),sh
w,sh=settle(y,q);r=back(y,w);y,q=tidy(*clip(y,q,r[:,2],HEM,1));y,q=fs.simplify(y.astype(np.float32),q.astype(np.int32),target_count=9000,agg=7);y=y.astype(float);q=q.astype(np.int64)
m=trimesh.Trimesh(y,q,process=True);m=max(m.split(only_watertight=False),key=lambda a:len(a.faces));y,q=np.asarray(m.vertices,float),np.asarray(m.faces);nv=np.asarray(m.vertex_normals)
if np.sum(nv*(y-S[ok][cKDTree(S[ok]).query(y)[1]]))<0: q=q[:,::-1];nv=-nv
w,sh=settle(y,q);r=back(y,w)
A=adj(q,len(y));e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]);key={tuple(t) for t in e.tolist()};fix=np.unique([t for t in e.tolist() if (t[1],t[0]) not in key]);free=np.ones(len(y),bool);free[fix]=False
for _ in range(12): # smooth without shrinking
    for s in(.5,-.52): d=A@y-y;y[free]+=s*d[free]
nv=np.asarray(trimesh.Trimesh(y,q,process=False).vertex_normals);w,sh=settle(y,q);r=back(y,w)
# rims: turned in, so that the cloth has a thickness
e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]);key={tuple(t) for t in e.tolist()};bd=np.array([t for t in e.tolist() if (t[1],t[0]) not in key]);rim=np.unique(bd);print('rim edges',len(bd));up=r[rim,2]>800
hem=np.where(r[:,2]>800,cKDTree(r[rim[up]]).query(r)[0],cKDTree(r[rim[~up]]).query(r)[0]);kind=r[:,2]>800
ix=-np.ones(len(y),int);ix[rim]=len(y)+np.arange(len(rim));dz=np.where(up,-9.,9.);M=Mi(w[rim]);inn=y[rim]-2.2*nv[rim]+np.einsum('nij,j->ni',M[:,:,:3],[0,0,1.])*dz[:,None]
Q2=[];
for a,b in bd: Q2+=[[b,a,ix[a]],[b,ix[a],ix[b]]]
y=np.r_[y,inn];q=np.r_[q,np.array(Q2)];w=np.r_[w,w[rim]];sh=np.r_[sh,sh[rim]];nv=np.r_[nv,-nv[rim]];hem=np.r_[hem,np.zeros(len(rim))];kind=np.r_[kind,up]
r=back(y,w)
A=adj(q,len(y));c=(sst(605,630,r[:,2])*(1-sst(790,840,r[:,2]))*(1-sst(75,115,abs(r[:,0]))))[:,None] # the way back from the straddle leaves a crease at the top of the inner thigh: smoothed in the still pose as well
for _ in range(int(os.environ.get('RS','40'))):
    for g in(.5,-.51): r+=g*c*(A@r-r)
for _ in range(int(os.environ.get('RL','6'))): r+=.5*c*(A@r-r)
M=Mi(w);y=np.einsum('nij,nj->ni',M[:,:,:3],r)+M[:,:,3];nr=np.asarray(trimesh.Trimesh(y,q[:-len(Q2)],process=False).vertex_normals).copy();nr[-len(rim):]=-nr[rim] # without the turned-in rims
nr=np.einsum('nji,nj->ni',M[:,:,:3],nr);nr/=np.linalg.norm(nr,axis=1,keepdims=True) # normals of the opened shape: at rest the cloth of the crotch is pressed together and its own normals mislead
C=np.zeros((len(y),24),np.uint8);C[:,:6]=np.round((r-np.array(o.M['lo']))/o.M['sc']*65535).clip(0,65535).astype('<u2').view(np.uint8).reshape(-1,6);C[:,6:8]=255
C[:,8:11]=np.round(nr*127).astype(np.int8).view(np.uint8);C[:,11]=(hem*3).clip(0,255);C[:,12:15]=np.round(sh).clip(-127,127).astype(np.int8).view(np.uint8);C[:,15]=0;C[:,16:]=enc(w)
# the flank under the arm as kylki.py lays it: the skin vertices that differ, in the byte layout of the part files
fl=np.load(H+'/d9/siirretyt.npy');FV=np.fromfile(H+'/d9/a.v',np.uint8).reshape(-1,16)[sl(o,k)]
open(sys.argv[1],'wb').write(np.array([len(y),q.size],'<u4').tobytes()+C[:,:16].tobytes()+C[:,16:].tobytes()+q.astype('<u2').tobytes()+(b'\0\0' if q.size%2 else b'')+np.uint32(len(fl)).tobytes()+fl.astype('<u4').tobytes()+FV[fl].tobytes());print('vertices',len(y),'triangles',len(q),'bytes',8+C.size+2*q.size)
np.savez(H+'/housut.npz',r=r,q=q,w=C[:,16:],y=y)
