# New skin of the male external genitals, made from the parts inside it: scrotum round the testes, loose skin over the shaft and the glans.
import json,numpy as np,igl;from skimage.measure import marching_cubes;from scipy.spatial import cKDTree;from scipy import ndimage as nd;import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
S='/tmp/claude-0/s/453578437598/scratchpad/as/';V=np.fromfile(S+'suku.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile(S+'suku.idx','<u4').reshape(-1,3).astype(int);P={n:(V[a:a+k],F[fa:fa+f]) for n,a,k,fa,f in json.load(open(S+'suku.json'))}
print({n:(x[0].min(0).round().tolist(),x[0].max(0).round().tolist()) for n,x in P.items() if n!='skin'})
v,f=P['skin'];u,i=np.unique(v.round(2),axis=0,return_inverse=True);i=i.ravel();g=i[f];N=len(u);l=cc(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(N,N)),False)[1];main=l[g[:,0]]==np.bincount(l[g[:,0]]).argmax();print('vanhoja kolmioita pois',(~main).sum())
h=1.0;o=np.array([-52.,-216,668]);n=np.array([105,150,150]);X=np.stack(np.meshgrid(*[o[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3)
def sd(p,fr=None):
    a,b=p;return igl.signed_distance(X,a,b.astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
def smin(a,b,k):
    t=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-t)+a*t-k*t*(1-t)
def cap(a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float);t=np.clip((X-a)@(b-a)/((b-a)@(b-a)),0,1);return np.linalg.norm(X-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)
near=(abs(v[f][:,:,0]).max(1)<95)&(v[f][:,:,2].min(1)>610)&(v[f][:,:,2].max(1)<880)&main
body=igl.signed_distance(X,v,f[main].astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
sh=smin(sd(P['corpus cavernosum of penis']),sd(P['corpus spongiosum of penis']),4)-1.9;gl=sd(P['glans penis'])-1.5;pen=smin(sh,gl,3.5)
# the skin of the shaft ends a little beyond the glans: a small opening at the tip
tip=np.array([-.5,-182.6,705.2]);pen=-smin(-pen,np.linalg.norm((X-tip)/np.array([1.,1.3,1.]),axis=1)-1.8,1.2)
scr=None;R={}
for s in('left','right'):
    a=sd(P[s+' testis']);b=P[s+' testis'][0];c=b.mean(0);sx=np.sign(c[0])
    for q in P:
        if s in q and 'epididym' in q:a=np.minimum(a,sd(P[q]))
    a=a-4.2;top=cap(c+[0,1,6],[sx*13,-138,760],15,11);a=smin(a,top,14);R[s]=a;scr=a if scr is None else smin(scr,a,9)
mid=cap([0,-143,716],[0,-132,755],10,12);scr=smin(scr,mid,14)
al=smin(scr,pen,2.5);tot=smin(al,body,9)
fld=nd.gaussian_filter(tot.reshape(n),.8)
m,t,_,_=marching_cubes(fld,0,spacing=(h,)*3);m+=o
bd=body.reshape(n);B=lambda q:nd.map_coordinates(bd,((q-o)/h).T,order=1)
b=B(m);keep=(b[t].max(1)>.12)&(b[t].min(1)>-1);al3=al.reshape(n);a_=nd.map_coordinates(al3,((m-o)/h).T,order=1);keep&=a_[t].max(1)<9;t=t[keep] # where it only follows the old skin it is not needed
E=np.r_[t[:,[0,1]],t[:,[1,2]]];L=cc(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(m),)*2),False)[1];t=t[L[t[:,0]]==np.bincount(L[t[:,0]]).argmax()]
if np.einsum('ij,ij->i',np.cross(m[t[:,1]]-m[t[:,0]],m[t[:,2]]-m[t[:,0]]),m[t].mean(1)-np.array([0,-160,735])).sum()<0:t=t[:,::-1]
from skimage.measure import mesh_surface_area
import trimesh;M=trimesh.Trimesh(m,t,process=True);print('uusi',len(M.vertices),len(M.faces),M.bounds.round().tolist());np.savez(S+'pussi.npz',v=M.vertices,f=M.faces,body=B(M.vertices),main=main)
for s in('left','right'):
    q=P[s+' testis'][0];print(s,'kives ihon sisällä, pienin etäisyys',-nd.map_coordinates(fld,((q-o)/h).T,order=1).max().round(1))
q=P['glans penis'][0];print('terska',-nd.map_coordinates(fld,((q-o)/h).T,order=1).max().round(1))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig=plt.figure(figsize=(26,12));Lt=np.array([.4,-.6,.5]);w=M.vertices;ff=M.faces;ns=M.vertex_normals[ff].mean(1)
for i,(el,az) in enumerate(((5,-90),(-45,-90),(-10,-30),(5,0))):
    ax=fig.add_subplot(1,4,i+1,projection='3d');ax.add_collection3d(Poly3DCollection(w[ff],facecolors=np.array((.9,.65,.5))*(.3+.7*np.clip(ns@Lt,0,1))[:,None]));ax.set_xlim(-50,50);ax.set_ylim(-210,-110);ax.set_zlim(685,785);ax.set_box_aspect((1,1,1));ax.view_init(el,az)
plt.tight_layout();plt.savefig(S+'pussi.png',dpi=55)
