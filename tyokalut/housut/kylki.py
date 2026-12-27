"""The flank under the arm. In the scan the arm hangs against the trunk and the two skins run through each other; when the arm lifts, the hidden part of the trunk shows as a lump with a crease round it.
Only skin that cannot be seen from any direction at rest is moved: it is laid as the smoothest continuation of the visible skin round it. Same vertices, same triangles, same weights.
   python3 kylki.py <new dir>   (a.v of FMA7163: position, normal, shading; housut.py puts the changed vertices into data/housut.bin, iho.bin stays as it is)"""
from lib import *
import sys,trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
from teepainot import SHEET,sst
from scipy.sparse import coo_matrix,diags,identity
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
TOP=float(os.environ.get('TOP',1240));out=sys.argv[1];o=load(H+'/d8');k=o.k['FMA7163'];s=sl(o,k);X=o.X[s].astype(float);V=o.V[s].copy();F=tri(o,k);n=len(X)
e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);e=np.r_[e,e[:,::-1]];A=coo_matrix((np.ones(len(e)),e.T),shape=(n,n)).tocsr();A.data[:]=1
N=V[:,8:11].view(np.int8).astype(float);N/=np.linalg.norm(N,axis=1,keepdims=True)
C=np.nonzero((X[:,2]>1040)&(X[:,2]<1330)&(abs(X[:,0])>95))[0];i=np.arange(900)+.5;ph=np.arccos(1-2*i/900);th=np.pi*(1+5**.5)*i;D=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
rm=RMI(trimesh.Trimesh(X,F,process=False));esc=np.zeros(n,int);esc[:]=9999;c=np.zeros(len(C),int)
for d in D: q=N[C]@d>-.2;c[q]+=rm.intersects_first(X[C[q]]+N[C[q]]*.4+d*.2,np.tile(d,(q.sum(),1)))<0
esc[C]=c;cnt=np.full(n,900);cnt[C]=(N[C]@D.T>-.2).sum(1);hid=esc<cnt*float(os.environ.get('SEE','.3'))
vis=~hid;ring=np.asarray((A@vis.astype(float))).ravel()>0;free=hid&~ring;ring2=np.asarray((A@(~free).astype(float))).ravel()>0;print('hidden',hid.sum(),'free',free.sum())
free&=X[:,2]<TOP
from scipy.spatial import cKDTree
R0,R1=float(os.environ.get('WT','34')),float(os.environ.get('WA','14'));d=np.full(n,99.) # the rim of the crease goes along: so many mm on the trunk and on the arm
for sh in((0,),(1,),(2,)): a_=np.isin(SHEET,sh);d[a_]=cKDTree(X[free&a_]).query(X[a_])[0] if (free&a_).any() else 99
free|=(d<np.where(SHEET==0,R0,R1))&(X[:,2]<TOP)&(X[:,2]>1040)&(abs(X[:,0])>95)
l=connected_components(A[free][:,free],directed=False)[1];f=np.nonzero(free)[0]
for j in np.unique(l):
    if (l==j).sum()<30: free[f[l==j]]=False
f=np.nonzero(free)[0];l=connected_components(A[free][:,free],directed=False)[1]
for j in np.unique(l): q=f[l==j];print('patch',len(q),'sheet',np.bincount(SHEET[q].astype(int)+1),X[q].min(0).round(),X[q].max(0).round())
Dg=diags(1/np.asarray(A.sum(1)).ravel());L=identity(n)-Dg@A;Q=(L.T@L).tocsr();fx=np.nonzero(~free)[0];Y=X.copy();M=Q[f][:,f].tocsc();rhs=-Q[f][:,fx]@X[fx]
Y[f]=np.stack([spsolve(M,rhs[:,a]) for a in range(3)],1);print('moved mm median %.1f max %.1f'%(np.median(np.linalg.norm(Y-X,axis=1)[f]),np.linalg.norm(Y-X,axis=1).max()))
m=trimesh.Trimesh(Y,F,process=False);m2=trimesh.Trimesh(X,F,process=False);nn=np.asarray(m.vertex_normals)
rg=np.nonzero(np.asarray((A@free.astype(float))).ravel()>0)[0];V[rg,8:11]=np.round(nn[rg]*127).astype(np.int8).view(np.uint8) # the ring round it stays where it is, only its normals follow
C2=np.round((Y[f]-np.array(o.M['lo']))/o.M['sc']*65535).astype('<u2').view(np.uint8).reshape(-1,6);V[f,:6]=C2;V[f,8:11]=np.round(nn[f]*127).astype(np.int8).view(np.uint8);V[f,6]=np.maximum(V[f,6],246);V[f,7]=np.maximum(V[f,7],250)
os.makedirs(out,exist_ok=True);a=o.V.copy();a[s]=V;a.tofile(out+'/a.v')
for c in 'wij':
    if not os.path.exists(out+'/a.'+c): os.symlink(os.path.abspath('d8/a.'+c),out+'/a.'+c)
np.save(out+'/siirretyt.npy',np.union1d(f,rg))
