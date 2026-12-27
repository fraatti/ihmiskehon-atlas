# verkko.py: vessels and nerves -> sections (nodes) with centre and radius, joined to a graph; grids of the obstacles
from lib import *;from scipy.sparse.csgraph import dijkstra,connected_components,minimum_spanning_tree;from scipy.ndimage import distance_transform_edt as edt
import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
def weld(k,X): x=X[sl(k)];_,first,w=np.unique(np.round(x*100).astype(np.int64),axis=0,return_index=True,return_inverse=True);return x[first],w.ravel()
def fine(x,f,L=3.): # conforming split of all wall edges longer than L; the old points keep their numbers
    for _ in range(5):
        e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);ue,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();lg=np.linalg.norm(x[ue[:,0]]-x[ue[:,1]],axis=1)>L
        if not lg.any():break
        nid=np.full(len(ue),-1);nid[lg]=len(x)+np.arange(lg.sum());x=np.vstack([x,x[ue[lg]].mean(1)]);m=nid[iv].reshape(3,-1).T;c=(m>=0).sum(1);out=[f[c==0]]
        for n in(1,2,3):
            q=np.flatnonzero(c==n)
            if not len(q):continue
            F_,M_=f[q],m[q]
            if n==3:a,b,d=F_.T;p,r,s=M_.T;out+=[np.c_[a,p,s],np.c_[p,b,r],np.c_[s,r,d],np.c_[p,r,s]];continue
            j=(M_>=0).argmax(1) if n==1 else ((M_<0).argmax(1)+1)%3;i=np.arange(len(q));a,b,d=F_[i,j],F_[i,(j+1)%3],F_[i,(j+2)%3];p=M_[i,j]
            if n==1:out+=[np.c_[a,p,d],np.c_[p,b,d]]
            else:r=M_[i,(j+1)%3];out+=[np.c_[p,b,r],np.c_[a,p,r],np.c_[a,r,d]]
        f=np.vstack(out)
    return x,f
def tube(k,X): # welded vertices, their section centre and radius (half of the wall to wall distance inwards), edges
    x,w=weld(k,X);f=w[tri(k)];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])];x,f=fine(x,f);n=np.zeros_like(x);c=np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]);[np.add.at(n,f[:,i],c) for i in range(3)]
    n/=np.linalg.norm(n,axis=1,keepdims=True).clip(1e-12);vol=np.einsum('ij,ij->i',x[f[:,0]],np.cross(x[f[:,1]],x[f[:,2]])).sum();n*=np.sign(vol) or 1
    r=np.full(len(x),np.nan);l,ri,_=RMI(trimesh.Trimesh(x,f,process=False)).intersects_location(x-n*.03,-n,multiple_hits=False);r[ri]=np.linalg.norm(l-x[ri],axis=1)/2
    e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:],f[:,[2,0]]]),1),axis=0);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(x),)*2).tocsr()
    r=np.where(np.isfinite(r),r,.8).clip(.15,14);md=[]
    for _ in range(3): # smoothed, robust against rays that run along the tube
        s=A@r;g=np.asarray(A.sum(1)).ravel().clip(1);r=np.minimum(r,1.15*s/g)
    r=(r+A@r)/(1+np.asarray(A.sum(1)).ravel());c=x-n*r[:,None]
    for _ in range(6):c=(c+A@c)/(1+np.asarray(A.sum(1)).ravel())[:,None]
    return x,w,c,r,e
def graph(K,X,step=4.,link=1.3): # nodes of all the parts K: dict
    C,R,KN,cnt=[],[],[],0;VN={};E=[];wx,wn_,wc=[],[],[]
    for k in K:
        x,w,c,r,e=tube(k,X);N=len(x);le=np.linalg.norm(c[e[:,0]]-c[e[:,1]],axis=1)+.03*np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)+1e-4;G=sp.coo_matrix((le,(e[:,0],e[:,1])),shape=(N,N)).tocsr();nc,lab=connected_components(G,False);D=np.zeros(N)
        order=np.argsort(lab,kind='stable');st=np.searchsorted(lab[order],np.arange(nc+1));src=order[st[:-1]];d=dijkstra(G,False,src,min_only=True);far=np.array([order[st[i]:st[i+1]][d[order[st[i]:st[i+1]]].argmax()] for i in range(nc)]);d=dijkstra(G,False,far,min_only=True)
        b=np.floor(d/step).astype(int);m=b[e[:,0]]==b[e[:,1]];nn,no=connected_components(sp.coo_matrix((np.ones(m.sum()),(e[m,0],e[m,1])),shape=(N,N)),False)
        
        for thr in(1.2,1.8,2.2): # fragments of the same section are joined
            z=np.bincount(no,minlength=nn).astype(float);cc=np.stack([np.bincount(no,c[:,i],nn)/z for i in range(3)],1);a=np.unique(np.sort(no[e[no[e[:,0]]!=no[e[:,1]]]],1),axis=0);a=a[np.linalg.norm(cc[a[:,0]]-cc[a[:,1]],axis=1)<thr];n2,l2=connected_components(sp.coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),shape=(nn,nn)),False);no=l2[no];nn=n2
        m=no[e[:,0]]==no[e[:,1]]
        z=np.bincount(no,minlength=nn).astype(float);cc=np.stack([np.bincount(no,c[:,i],nn)/z for i in range(3)],1);C.append(cc);R.append(np.bincount(no,r,nn)/z);KN.append(np.full(nn,k));a=no[e[~m]]+cnt;E.append(np.unique(np.sort(a,1),axis=0));VN[k]=(no[w]+cnt);wx.append(x);wn_.append(no+cnt);wc.append(np.full(N,k));cnt+=nn
    C=np.vstack(C);R=np.concatenate(R);KN=np.concatenate(KN);wx=np.vstack(wx);wn_=np.concatenate(wn_);wc=np.concatenate(wc)
    pr=cKDTree(wx).query_pairs(link,output_type='ndarray');pr=pr[wn_[pr[:,0]]!=wn_[pr[:,1]]];E0=np.vstack(E);nc,l=connected_components(sp.coo_matrix((np.ones(len(E0)),(E0[:,0],E0[:,1])),shape=(cnt,cnt)),False)
    q=wn_[pr];q=q[l[q[:,0]]!=l[q[:,1]]] # joints between separate pieces
    if len(q):q=np.unique(np.sort(q,1),axis=0)
    return dict(C=C,R=R,K=KN,E=np.vstack([E0,q]) if len(q) else E0,nl=len(q),VN=VN)
def raster(V,f,h,pad,ext=None): # occupancy grid of a closed mesh by signed crossings of columns along z
    lo=V.min(0)-pad;lo=lo+np.array([.137,.211,.173])*h;n=np.ceil((V.max(0)+pad-lo)/h).astype(int)+1;T=(V[f]-lo)/h;a=np.ceil(T[:,:,:2].min(1)).astype(int).clip(0);b=np.floor(T[:,:,:2].max(1)).astype(int);s=(b-a+1).clip(0);m=s[:,0]*s[:,1];i=np.flatnonzero(m);g=np.zeros(n+[0,0,1],np.int8)
    for q in np.array_split(i,max(1,int(m.sum()//4e6))):
        r=np.repeat(q,m[q]);o=np.arange(len(r))-np.repeat(np.cumsum(m[q])-m[q],m[q]);px=a[r,0]+o//s[r,1];py=a[r,1]+o%s[r,1];t=T[r];u=t[:,1]-t[:,0];v=t[:,2]-t[:,0];det=u[:,0]*v[:,1]-u[:,1]*v[:,0];ok=np.abs(det)>1e-12;det=np.where(ok,det,1);x=px-t[:,0,0];y=py-t[:,0,1]
        l1=(x*v[:,1]-y*v[:,0])/det;l2=(u[:,0]*y-u[:,1]*x)/det;ok&=(l1>=0)&(l2>=0)&(l1+l2<=1);z=np.ceil(t[:,0,2]+l1*u[:,2]+l2*v[:,2]).astype(int).clip(0,n[2]);np.add.at(g,(px[ok],py[ok],z[ok]),-np.sign(det[ok]).astype(np.int8))
    g=np.cumsum(g,2,dtype=np.int8)[:,:,:-1];return g!=0,lo
def extrude(o,ax,sg,n): # adds to the obstacle the space on one side of it, so the way out is on the other side
    o=o.copy();s=1
    while s<=n:
        q=np.zeros_like(o);a=[slice(None)]*3;b=[slice(None)]*3
        if sg>0:a[ax]=slice(s,None);b[ax]=slice(None,-s)
        else:a[ax]=slice(None,-s);b[ax]=slice(s,None)
        q[tuple(a)]=o[tuple(b)];o|=q;s*=2
    return o
sdg=lambda o,h:((edt(~o)-.5*(~o)-edt(o)+.5*o)*h).astype('f4') # signed distance of a grid, negative inside
