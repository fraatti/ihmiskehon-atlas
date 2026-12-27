# common tools for building a cartilage layer on a bone
from lue import *
import igl,scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra,connected_components
def I64(f): return np.ascontiguousarray(f,np.int64)
def Fl(v): return np.ascontiguousarray(v,np.float64)
def split(V,F,h):
    V=[tuple(x) for x in V]; F=[tuple(f) for f in F]
    for _ in range(14):
        A=np.array(V); mid={};nF=[];n=0
        def e(a,b): return np.sum((A[a]-A[b])**2)>h*h
        def m(a,b):
            k=(a,b) if a<b else (b,a)
            if k not in mid: mid[k]=len(V); V.append(tuple((A[a]+A[b])/2))
            return mid[k]
        for a,b,c in F:
            L=[(np.sum((A[x]-A[y])**2),i) for i,(x,y) in enumerate(((a,b),(b,c),(c,a)))]
            s=[e(a,b),e(b,c),e(c,a)]; k=sum(s)
            if k==0: nF.append((a,b,c));continue
            n+=1
            if k==3: x,y,z=m(a,b),m(b,c),m(c,a); nF+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
            elif k==1:
                while not s[0]: a,b,c=b,c,a; s=s[1:]+s[:1]
                x=m(a,b); nF+=[(a,x,c),(x,b,c)]
            else:
                while s[2]: a,b,c=b,c,a; s=s[1:]+s[:1]
                x,y=m(a,b),m(b,c); nF+=[(x,b,y)]
                if np.sum((A[a]-np.array(V[y]))**2)<np.sum((np.array(V[x])-A[c])**2): nF+=[(a,x,y),(a,y,c)]
                else: nF+=[(a,x,c),(x,y,c)]
        F=nF
        if not n: break
    return np.array(V),np.array(F)
def Lap(F,n,selfw=1.):
    A=igl.adjacency_matrix(I64(F)).tocsr().astype(float); A.data[:]=1
    if A.shape[0]<n: A.resize((n,n))
    A=A+selfw*sp.identity(n); return sp.diags(1/np.asarray(A.sum(1)).ravel())@A
def near(P,M):
    d,_,c=igl.point_mesh_squared_distance(Fl(P),Fl(M.vertices),I64(M.faces))[:3]; return np.sqrt(d),c
def sdist(P,M): return igl.signed_distance(Fl(P),Fl(M.vertices),I64(M.faces))[0]
def fine(bone,keep,h,relax=6):
    """conforming fine mesh of the part of the bone where keep(p) is true; vertices lie on the bone's own surface"""
    V=np.array(bone.vertices);F=np.array(bone.faces); V,F=split(V,F[[keep(V[f]).any() for f in F]] if True else F,h*1.5)
    V,F=split(V,F,h) ; A=Lap(F,len(V)); E=igl.boundary_facets(I64(F)); E=E[0] if isinstance(E,tuple) else E; bd=np.unique(E); mv=np.ones(len(V),bool);mv[bd]=False
    for _ in range(relax): X=A@V; X[~mv]=V[~mv]; V=near(X,bone)[1]
    try:
        l=igl.edge_lengths(Fl(V),I64(F)); F=np.asarray(igl.intrinsic_delaunay_triangulation(l,I64(F))[1]) if False else F
    except Exception: pass
    return V,F
def clip(V,F,phi,snap=.18):
    phi=phi.copy()
    for a,b in np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]):
        if phi[a]*phi[b]<0:
            t=phi[a]/(phi[a]-phi[b])
            if t<snap: phi[a]=0
            elif t>1-snap: phi[b]=0
    V=[*V];src=[(i,i,0.) for i in range(len(V))];cut={};out=[]
    def x(a,b):
        k=(min(a,b),max(a,b))
        if k not in cut: a,b=k;t=phi[a]/(phi[a]-phi[b]);cut[k]=len(V);V.append(V[a]*(1-t)+V[b]*t);src.append((a,b,t))
        return cut[k]
    for f in F:
        q=phi[f]
        if (q<=0).all(): continue
        if (q>=0).all(): out.append(tuple(f));continue
        P=[]
        for i in range(3):
            a,b=f[i],f[(i+1)%3]
            if phi[a]>=0: P.append(a)
            if phi[a]*phi[b]<0: P.append(x(a,b))
        for i in range(1,len(P)-1): out.append((P[0],P[i],P[i+1]))
    V=np.array(V);out=np.array(out);src=np.array(src);u,inv=np.unique(out,return_inverse=True)
    return V[u],inv.reshape(-1,3),src[u]
def biggest(V,F,seed=None,n=1):
    A=igl.adjacency_matrix(I64(F)).tocsr();A.resize((len(V),len(V)));k,l=connected_components(A); s=np.bincount(l)
    keep=np.argsort(-s)[:n] if seed is None else [l[np.linalg.norm(V-x,axis=1).argmin()] for x in seed]
    m=np.isin(l,keep);f=F[m[F].all(1)];u,inv=np.unique(f,return_inverse=True);return V[u],inv.reshape(-1,3),u
def rim(V,F):
    E=igl.boundary_facets(I64(F)); E=E[0] if isinstance(E,tuple) else E; bd=np.unique(E); e=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); w=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1)
    G=sp.coo_matrix((np.r_[w,w],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),len(V))).tocsr(); return dijkstra(G,indices=bd,min_only=True),bd
def normals(V,F,it=4):
    N=igl.per_vertex_normals(Fl(V),I64(F));N=np.nan_to_num(np.array(N));A=Lap(F,len(V))
    for _ in range(it): N=A@N
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def layer(V,F,t,N,bone,sink=.3,smooth=6,tmin=None,cap=None):
    """closed solid: outer = bone + t along the normal, faired; inner = slightly inside the bone. cap = biggest allowed distance from the bone"""
    A=Lap(F,len(V)); d,bd=rim(V,F); fix=np.zeros(len(V),bool);fix[bd]=True
    O=V+N*t[:,None]
    for _ in range(smooth): X=A@O; X[fix]=O[fix]; O=X
    # fairing may not eat the layer nor thicken it over the limit
    h=((O-V)*N).sum(1); lo=.45*t if tmin is None else tmin; hi=np.maximum(t*1.25,0) if cap is None else np.minimum(cap,t*1.6+.05); g=np.clip(h,np.minimum(lo,hi),hi); O=O+N*(g-h)[:,None]
    O[fix]=V[fix]+N[fix]*.02; h=((O-V)*N).sum(1); Q=V+N*np.where(h>.15,np.minimum(.12,.4*h),-sink)[:,None] # just off the bone, so that a cut shows bone up to the cartilage
    Q[fix]=V[fix]-N[fix]*sink
    n=len(V);E=igl.boundary_facets(I64(F));E=E[0] if isinstance(E,tuple) else E
    d2={(a,b) for f in F for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))}
    side=[]
    for a,b in E:
        if (a,b) not in d2: a,b=b,a
        side+=[(b,a,a+n),(b,a+n,b+n)]
    G=np.vstack([F,F[:,::-1]+n,np.array(side)]); return np.vstack([O,Q]),G,g
def area(V,F): return igl.doublearea(Fl(V),I64(F)).sum()/200
rng=np.random.default_rng(1);n=56;u=rng.random((n,2));ph=2*np.pi*u[:,0];zr=np.sqrt(1-u[:,1]);rr=np.sqrt(u[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),zr]
def ao(v,N,me,near_,R=45):
    a,b,c=[np.array(x) for x in zip(*[(lambda t,q:(q,np.cross(t,q),t))(t,(lambda z:z/np.linalg.norm(z))(np.cross(t,[.3,.5,.81]))) for t in N])]
    D=(a[:,None]*HS[None,:,:1]+b[:,None]*HS[None,:,1:2]+c[:,None]*HS[None,:,2:]).reshape(-1,3); O=np.repeat(v+N*.12,n,0); out=[]
    for m in(me,near_): l,ri,_=__import__('trimesh.ray.ray_pyembree',fromlist=['x']).RayMeshIntersector(m).intersects_location(O,D,multiple_hits=False); h=np.zeros(len(O)); h[ri]=np.clip(1-np.linalg.norm(l-O[ri],axis=1)/R,0,1); out.append(1-h.reshape(-1,n).mean(1))
    return [np.clip(x*255,1,255).astype(np.uint8) for x in out]
