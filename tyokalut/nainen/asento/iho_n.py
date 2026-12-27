# 3: her skin and the fat under it with the slit cut open: rebuilt from volume between the neck and the thighs, the original mesh elsewhere
from vox import *;import igl,trimesh,pickle,time;from scipy import ndimage as nd;from skimage.measure import marching_cubes;from scipy.spatial import cKDTree
t0=time.time();W=nainen();Z=np.load('u.npz');u,occ,o0,h0=Z['u'],Z['occ'],Z['o'],float(Z['h']);w=np.load('w.npz');arm=w['arm']
ZA=1350.
# signed "which side" field spread out of the body, for a smooth contact surface
lab=np.where(occ,u,np.nan);i=nd.distance_transform_edt(~occ,return_distances=False,return_indices=True);U=nd.gaussian_filter(u[tuple(i)],1.)
def sdf(v,f,o,h,n,band): # exact near the surface, filled inside/outside further away
    O=fill(v,f,o,h,n);d=np.where(O,-nd.distance_transform_edt(O),nd.distance_transform_edt(~O))*h;m=abs(d)<band;X=np.argwhere(m)*h+o;s=igl.signed_distance(X,v,f.astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0];d[m]=np.where(abs(s)<band*2,s,d[m]);return d.astype(np.float32)
L2=np.load('u2.npz');U2=L2['u'];O2=L2['o'];H2=float(L2['h'])
def slit(d,o,h,n,half,top,U=U,o0=o0,h0=h0): # carve along the contact surface below the armpit
    g=[(o[k]+h*np.arange(n[k])-o0[k])/h0 for k in range(3)];G=np.stack(np.meshgrid(*g,indexing='ij'));q=nd.map_coordinates(U,G,order=1,mode='nearest');S_=q>.5
    dist=np.where(S_,nd.distance_transform_edt(S_),nd.distance_transform_edt(~S_)).astype(np.float32)*h-h/2 # to the contact surface
    gr=np.sqrt(sum(x**2 for x in np.gradient(q,h)))+1e-4;fine=np.minimum(abs(q-.5)/gr,60);dist=np.where(dist<4*h,fine,dist)
    z=o[2]+h*np.arange(n[2]);up=(z-top)[None,None,:];c=np.where(up>0,np.sqrt(dist**2+up**2),dist)-half # rounded top
    return np.maximum(d,-c),S_
def build(p,h,half,z0,z1,top):
    v,f=p['V'],p['F'].astype(np.int64);o=np.array([v[:,0].min()-8,v[:,1].min()-8,z0])+.011;n=tuple(np.ceil((np.array([v[:,0].max()+8,v[:,1].max()+8,z1])-o)/h).astype(int));d=sdf(v,f,o,h,n,3*h);d,S_=slit(d,o,h,n,half,top);d,_=slit(d,o,h,n,half,696.,U2,O2,H2);d=nd.gaussian_filter(d,.45);m,t,_,_=marching_cubes(d,0,spacing=(h,)*3);m+=o;t=t[:,::-1] if trimesh.Trimesh(m,t,process=False).volume<0 else t;return m,t
if __name__=='__main__':
    import sys;P={p['en']:p for p in W['parts']};what=sys.argv[1]
    if what=='iho':
        sk=P['skin'];m,t=build(sk,1.5,1.3,sk['V'][:,2].min()-6,1430,ZA);T=trimesh.Trimesh(m,t,process=True)
    else:
        fa=P['subcutaneous fat'];m,t=build(fa,2.,4.2,fa['V'][:,2].min()-6,fa['V'][:,2].max()+6,ZA+3);T=trimesh.Trimesh(m,t,process=True)
    from scipy.sparse.csgraph import connected_components as cc;import scipy.sparse as sp
    f=T.faces;v=T.vertices;l=cc(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),)*2),False)[1][f[:,0]];c=np.bincount(l);print(what,len(v),len(f),'osia',np.sort(c)[-6:],time.time()-t0)
    k=np.isin(l,np.argsort(c)[-1:] if what=='iho' else np.flatnonzero(c>1500));f=f[k];u,i=np.unique(f,return_inverse=True);np.savez(what+'_n.npz',v=v[u],f=i.reshape(-1,3))
