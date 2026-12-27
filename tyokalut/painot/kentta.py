"""kentta.py: one smooth movement field for all soft tissue. The inside of the body is a 4 mm grid; bone voxels move with their bone, between them the shares are harmonic
(the smoothest transition that exists), and arm/trunk, leg/leg are separated where the body only touches itself. -> kentta.npz"""
from lib import *;import trimesh,time,re
from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix,diags;from scipy.sparse.csgraph import connected_components
import pyamg
t0=time.time();lg=lambda *a:print('%.0f s'%(time.time()-t0),*a,flush=True)
o=load(H+'/d0');h=4.;sk=o.k['FMA7163'];x=o.X[sl(o,sk)].astype(float);f=tri(o,sk)
# ---- the inside: majority of three ray directions (the skin has small holes)
lo=x.min(0)-10;n=np.ceil((x.max(0)+10-lo)/h).astype(int);m=trimesh.Trimesh(x,f,process=False);r=RMI(m);vote=np.zeros(n,np.int8)
for a in range(3):
    b,c=[k for k in range(3) if k!=a];g1,g2=np.meshgrid(np.arange(n[b]),np.arange(n[c]),indexing='ij');O=np.zeros((g1.size,3));O[:,a]=lo[a]-5;O[:,b]=lo[b]+(g1.ravel()+.5)*h+.013;O[:,c]=lo[c]+(g2.ravel()+.5)*h+.017;d=np.zeros((len(O),3));d[:,a]=1
    P,ri,ti=r.intersects_location(O,d,multiple_hits=True);s=-np.sign(m.face_normals[ti][:,a]).astype(np.int16);S=np.zeros((n[a]+1,n[b],n[c]),np.int16);ix=np.clip(np.ceil((P[:,a]-lo[a])/h-.5).astype(int),0,n[a]);np.add.at(S,(ix,g1.ravel()[ri],g2.ravel()[ri]),s);S=np.cumsum(S,0)[:-1]>0;vote+=np.moveaxis(S,0,a).astype(np.int8)
ins=vote>=2;lg('grid',n,'inside',ins.sum())
vi=lambda p:tuple(np.clip(((p-lo)/h).astype(int),0,n-1).T)
# ---- sheets of the skin below the armpit and the crotch
def comps(mask):
    q=f[mask[f].all(1)];e=np.concatenate([q[:,:2],q[:,1:]]);return connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(x),)*2),directed=False)[1]
SHEET=np.zeros(len(x),np.uint8) # 0 trunk/legs, 1 armL, 2 armR, 3 genital
ZA=None
for z in range(1262,1200,-2):
    l=comps(x[:,2]<z);a=l[np.argmin(np.linalg.norm(x-[285,-130,731],axis=1))];b=l[np.argmin(np.linalg.norm(x-[-285,-130,731],axis=1))];c=l[np.argmin(np.linalg.norm(x-[0,-190,1000],axis=1))]
    if a!=c and b!=c: ZA=z;SHEET[(l==a)]=1;SHEET[l==b]=2;break
lg('arm sheets separate below',ZA,(SHEET==1).sum(),(SHEET==2).sum())
for z in range(766,700,-2):
    l=comps(x[:,2]<z);g=l[np.argmin(np.linalg.norm(x-[0,-165,695],axis=1))];q=(l==g)
    if q.sum()<4000 and np.ptp(x[q,0])<110: ZG=z;SHEET[q]=3;break
    ZG=None
lg('genital sheet below',ZG,(SHEET==3).sum(),x[SHEET==3].min(0),x[SHEET==3].max(0))
# ---- labels of voxels: arm or trunk
arms=[i for g,i in GI.items() if re.match(r'(hum|ulna|rad|hand|d\d[abc])[LR]$',g)]
AP=[];TP=[]
for k,p in enumerate(o.P):
    if p['s'] not in('bone','muscle'): continue
    D=dense(o.W[sl(o,k)]).mean(0);xx=o.X[sl(o,k)];a=D[arms].sum()
    if re.search('latissimus|teres major|pectoralis|subscap|teres minor|infrasp',p['en']): TP.append(xx[xx[:,2]<1190]);continue
    (AP if a>.5 else TP).append(xx)
AP=np.concatenate(AP);TP=np.concatenate(TP);I=np.argwhere(ins);C=lo+(I+.5)*h;arm=np.zeros(len(I),np.uint8);q=(abs(C[:,0])>105)&(C[:,2]<1330)
arm[q]=(cKDTree(AP).query(C[q],workers=3)[0]<cKDTree(TP).query(C[q],workers=3)[0]);arm[q&(arm==1)&(C[:,0]<0)]=2
# ---- links
id_=np.full(ins.shape,-1,np.int64);id_[ins]=np.arange(len(I));R=[];CC=[];VV=[]
for a in range(3):
    s0=[slice(None)]*3;s1=[slice(None)]*3;s0[a]=slice(0,-1);s1[a]=slice(1,None);u=id_[tuple(s0)].ravel();v=id_[tuple(s1)].ravel();k=(u>=0)&(v>=0);u=u[k];v=v[k];c=np.ones(len(u));z=C[u,2]
    d=(arm[u]!=arm[v]);c[d]=np.clip((z[d]-(ZA-14))/45,1e-6,1)**2
    if a==0: d=(C[u,0]<0)!=(C[v,0]<0);c[d&(z<752)]=1e-6
    R.append(u);CC.append(v);VV.append(c)
R,CC,VV=map(np.concatenate,(R,CC,VV));N=len(I);A=coo_matrix((np.r_[VV,VV],(np.r_[R,CC],np.r_[CC,R])),shape=(N,N)).tocsr();L=diags(np.asarray(A.sum(1)).ravel())-A
# ---- bones
LIMB=['clav','scap','hum','ulna','rad','hand','thigh','shin','pat','foot','toes'];LG=[b+s for b in LIMB for s in 'LR'];AX=['pelvis','L5','L4','L3','L2','L1','chest','neck','head'];gl={GI[g]:i for i,g in enumerate(LG)}
for g,i in GI.items():
    if re.match(r'd\d[abc][LR]$',g): gl[i]=LG.index('hand'+g[-1])
fix=np.zeros((N,len(LG)+2));hit=np.zeros(N) # shares of the limbs, axial share, axial position
for k,p in enumerate(o.P):
    if p['s'] not in('bone','tooth') and not(p['s']=='cart') and not(p['s']=='uro' and o.X[sl(o,k)][:,2].mean()<760): continue
    xx=o.X[sl(o,k)];D=dense(o.W[sl(o,k)]);t=tri(o,k);P=[xx,(xx[t[:,0]]+xx[t[:,1]])/2,(xx[t[:,2]]+xx[t[:,1]])/2,(xx[t[:,0]]+xx[t[:,2]])/2,xx[t].mean(1)];Q=[D,(D[t[:,0]]+D[t[:,1]])/2,(D[t[:,2]]+D[t[:,1]])/2,(D[t[:,0]]+D[t[:,2]])/2,D[t].mean(1)];P=np.concatenate(P);Q=np.concatenate(Q);j=id_[vi(P)]
    k_=j>=0;j=j[k_];Q=Q[k_];Y=np.zeros((len(j),len(LG)+2))
    for g,i in gl.items(): Y[:,i]+=Q[:,g]
    ax=Q[:,[GI[a] for a in AX]];Y[:,-2]=ax.sum(1);Y[:,-1]=ax@np.array([0,.14,.32,.53,.77,1,1,2,3]);np.add.at(fix,j,Y);np.add.at(hit,j,1)
B=hit>0;fix[B]/=hit[B,None];lg('bone voxels',B.sum())
fr=np.flatnonzero(~B);bd=np.flatnonzero(B);Lff=L[fr][:,fr].tocsr();Lfb=L[fr][:,bd].tocsr()
ok=connected_components(Lff+0,directed=False);U=np.zeros((N,len(LG)+1),np.float32);U[bd]=fix[bd][:,:len(LG)+1]
ml=pyamg.ruge_stuben_solver((Lff+diags(np.full(len(fr),1e-9))).tocsr(),max_coarse=500) if 0 else pyamg.smoothed_aggregation_solver((Lff+diags(np.full(len(fr),1e-9))).tocsr(),max_coarse=500);lg('amg')
for i,g in enumerate(LG): U[fr,i]=ml.solve(-Lfb@fix[bd,i],tol=1e-5,accel='cg')
U[fr,-1]=np.clip(1-U[fr,:-1].sum(1),0,1);lg('limbs')
ab=B&(fix[:,-2]>.99);fa=np.flatnonzero(~ab);ba=np.flatnonzero(ab);ml=pyamg.smoothed_aggregation_solver((L[fa][:,fa]+diags(np.full(len(fa),1e-9))).tocsr(),max_coarse=500);s=np.zeros(N);s[ba]=fix[ba,-1];s[fa]=ml.solve(-(L[fa][:,ba]@fix[ba,-1]),tol=1e-6,accel='cg');s=np.interp(s,[0,.14,.32,.53,.77,1,2,3],np.arange(8.));lg('axis',s.min(),s.max())
np.savez(H+'/kentta.npz',U=U.astype(np.float32),s=s.astype(np.float32),I=I.astype(np.int16),lo=lo,h=h,n=n,arm=arm,sheet=SHEET,ZA=ZA,ZG=ZG or 0,LG=np.array(LG));lg('done')
