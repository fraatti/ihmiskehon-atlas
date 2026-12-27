# Fuses the measured auricle (AudioEar3D, CC BY 4.0) with the head skin. python3 korva.py <tmp folder> <auricle npz> <raaka npz with the canal axis>
# Reads the decoded skin (FMA7163.v16 .w8 .i .l, vanha.bin), writes per side and level a dense patch with all vertex data; liita.mjs thins and packs it.
import sys,json,pickle,numpy as np,trimesh,igl,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree,Delaunay
from scipy.interpolate import RBFInterpolator
from scipy import ndimage as nd
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
import shapely.geometry as sg,shapely
from shapely import contains_xy
T,NPZ,RAAKA=sys.argv[1:4];j=json.load(open(T+'/FMA7163.json'));KI=j['ika']
raw=np.fromfile(T+'/FMA7163.v16','u1').reshape(-1,16);X0=raw.view('<u2').reshape(-1,8)[:,:3]/65535*j['sc']+np.array(j['lo']);N0=raw[:,8:11].view('i1')/127.
W0=np.fromfile(T+'/FMA7163.w8','u1').reshape(-1,8);FI=np.fromfile(T+'/FMA7163.i','<u4').reshape(-1,3).astype(int);LI=np.fromfile(T+'/FMA7163.l','<u4').reshape(-1,3).astype(int);VA=np.fromfile(T+'/vanha.bin','i1').reshape(-1,4)
z=np.load(NPZ);EV,EF=z['v'].astype(float),z['f'].astype(int);KAY=np.load(RAAKA)['kay']
nrm=lambda a:a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-12);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def adj(F,n):
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;return A
def loops(F): # directed boundary loops
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);s=set(map(tuple,e));b=[t for t in s if t[::-1] not in s];nx={}
    for a,c in b:
        assert a not in nx,'pinched border';nx[a]=c
    out=[]
    while nx:
        a=next(iter(nx));l=[a];c=nx.pop(a)
        while c!=a:l.append(c);c=nx.pop(c)
        out.append(np.array(l))
    return sorted(out,key=len,reverse=True)
def compo(F):
    n=F.max()+1;l=sp.csgraph.connected_components(adj(F,n),directed=False)[1];return l[F[:,0]]
def clip(V,F,ph,extra): # keeps ph>0, cuts triangles along ph=0
    ph=np.where(np.abs(ph)<.02,.02,ph);V=[*V];ex=[*extra];mid={};out=[]
    def m(a,b):
        k=(min(a,b),max(a,b))
        if k not in mid:a,b=k;t=ph[a]/(ph[a]-ph[b]);V.append(V[a]*(1-t)+V[b]*t);ex.append(ex[a]*(1-t)+ex[b]*t);mid[k]=len(V)-1
        return mid[k]
    for t in F:
        p=ph[t]>0;c=p.sum()
        if c==3:out.append(t)
        elif c:
            i=int(np.argmax(p if c==1 else ~p));a,b,d=t[i],t[(i+1)%3],t[(i+2)%3];q,r=m(a,b),m(a,d)
            if c==1:out.append([a,q,r])
            else:out+=[[q,b,d],[q,d,r]]
    return np.array(V),np.array(out),np.array(ex)
def tidy(V,F,lim): # collapse the shortest border and inner edges left by the cut
    for _ in range(12):
        V=np.array(V);e=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);l=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);bd=np.zeros(len(V),bool)
        for q in loops(F):bd[q]=1
        k=np.flatnonzero((l<lim)&(bd[e[:,0]]|bd[e[:,1]]));k=k[np.argsort(l[k])]
        if not len(k):break
        A=adj(F,len(V));to=np.arange(len(V));used=np.zeros(len(V),bool);fa=[[] for _ in range(len(V))]
        for f,t in enumerate(F):
            for v in t:fa[v].append(f)
        for i in k:
            a,b=e[i]
            if bd[b] and not bd[a]:a,b=b,a
            na,nb=A.indices[A.indptr[a]:A.indptr[a+1]],A.indices[A.indptr[b]:A.indptr[b+1]];co=np.intersect1d(na,nb)
            border=bd[a] and bd[b];isb=border and len(co)==1
            if used[a] or used[b] or used[na].any() or used[nb].any() or len(co)!=(1 if isb else 2) or (border and not isb):continue
            pn=(V[a]+V[b])/2 if isb else V[a];ok=1
            for f in {*fa[a],*fa[b]}:
                t=F[f]
                if a in t and b in t:continue
                Pq=[pn if v in(a,b) else V[v] for v in t];n0=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]);n1=np.cross(Pq[1]-Pq[0],Pq[2]-Pq[0])
                if n0@n1<.5*np.linalg.norm(n0)*np.linalg.norm(n1):ok=0;break
            if not ok:continue
            V[a]=pn
            to[b]=a;used[a]=used[b]=1;used[na]=used[nb]=1
        if (to==np.arange(len(V))).all():break
        F=to[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    return V,F
def compact(V,F,*ex):
    u,i=np.unique(F,return_inverse=True);return (V[u],i.reshape(-1,3),*[x[u] for x in ex])
def clean_hole(F,keepfar): # no saw teeth, no pinches: triangles are taken off the border until it is one simple loop
    for _ in range(40):
        e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);n=F.max()+1;c=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();b=np.asarray(c[e[:,1],e[:,0]]).ravel()==0;b=b.reshape(3,-1).T
        nb=(b&~keepfar[F[:,[0,1,2]]]).sum(1);bad=nb>=2;o=np.zeros(n,int);np.add.at(o,np.c_[F[:,0],F[:,1],F[:,2]][b],1);p=(o>1)&~keepfar[:n];bad|=p[F].any(1)
        if not bad.any():return F
        F=F[~bad]
    raise SystemExit('hole does not settle')
def skirt(Vo,Vi,size): # Vo, Vi: border polygons (n,3) of skin and ear; triangulated in the side view (y,z)
    Po,Pi=Vo[:,1:],Vi[:,1:];D=sg.Polygon(Po,[Pi]);assert D.is_valid,shapely.is_valid_reason(D);B=np.r_[Po,Pi]
    lo=np.linalg.norm(Po-np.roll(Po,-1,0),axis=1);li=np.linalg.norm(Pi-np.roll(Pi,-1,0),axis=1);co=(Po+np.roll(Po,-1,0))/2;ci=(Pi+np.roll(Pi,-1,0))/2
    to,ti=cKDTree(co),cKDTree(ci);h=lambda P:(lambda a,ia,b,ib:np.maximum((lo[ia]*b+np.maximum(li[ib],size*.6)*a)/(a+b+1e-9),size*.6).clip(None,size*2))(*to.query(P),*ti.query(P))
    cm=np.r_[co,ci];rm_=np.r_[lo,li]*.5;big=np.flatnonzero(rm_>np.median(rm_)*0);far=lambda P:(np.min([np.hypot(*(P-cm[i]).T)-rm_[i]*1.03 for i in big],0)>0) # no point inside the circle over a border edge: the triangulation then keeps that edge
    rng=np.random.default_rng(3);x0,y0,x1,y1=D.bounds;C=rng.uniform([x0,y0],[x1,y1],(60000,2));C=C[contains_xy(D,C[:,0],C[:,1])];H=h(C);bt=cKDTree(B);db=bt.query(C)[0];C=C[(db>.75*H)&far(C)];H=h(C);S=[];cell=[]
    Q=[]
    for c,r in zip(C,H):
        if not Q or (np.hypot(*(np.array(Q)-c).T)>.86*r).all():Q.append(c)
    Q=np.array(Q)
    for it in range(30): # Lloyd-like relaxation
        P=np.r_[B,Q];tr=Delaunay(P).simplices;c=P[tr].mean(1);tr=tr[contains_xy(D,c[:,0],c[:,1])];A=adj(tr,len(P));M=(sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A)@P
        if it<29:q=Q+.5*(M[len(B):]-Q);k=contains_xy(D,q[:,0],q[:,1])&(bt.query(q)[0]>.45*h(q))&far(q);Q=np.where(k[:,None],q,Q)
    a=P[tr];ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);tr=tr[np.abs(ar)>1e-6];ar=ar[np.abs(ar)>1e-6];tr[ar<0]=tr[ar<0][:,::-1]
    assert abs(np.abs(ar).sum()/2-D.area)<1e-3*D.area,(np.abs(ar).sum()/2,D.area)
    return Q,tr
def flip(V,Fa_,fixed_edges,it,free): # Delaunay flips in space, only inside the skirt
    zo=free[Fa_].any(1);F=Fa_[zo];n=len(V);fk=np.array([a*n+b for a,b in fixed_edges])
    for _ in range(it):
        e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);op=np.r_[F[:,2],F[:,0],F[:,1]];fi=np.tile(np.arange(len(F)),3);key=np.minimum(*e.T)*n+np.maximum(*e.T);o=np.argsort(key,kind='stable');k=np.flatnonzero(key[o][1:]==key[o][:-1]);p,q=o[k],o[k+1]
        ok=~np.isin(key[p],fk);p,q=p[ok],q[ok];a,b,c,d=e[p,0],e[p,1],op[p],op[q];ang=lambda p,u,v:np.arccos(np.clip((nrm(V[u]-V[p])*nrm(V[v]-V[p])).sum(1),-1,1));s_=ang(c,a,b)+ang(d,a,b)
        n1=np.cross(V[d]-V[c],V[b]-V[c]);n2=np.cross(V[a]-V[c],V[d]-V[c]);m=np.cross(V[b]-V[a],V[c]-V[a])+np.cross(V[a]-V[b],V[d]-V[b]);ok=(s_>np.pi+1e-3)&((n1*m).sum(1)>0)&((n2*m).sum(1)>0)&(free[c]|free[d]);ok&=~np.isin(np.minimum(c,d)*n+np.maximum(c,d),key)
        i=np.flatnonzero(ok);i=i[np.argsort(-s_[i])];used=np.zeros(len(F),bool);made=set();F=F.copy()
        if not len(i):break
        for j in i:
            f,g=fi[p[j]],fi[q[j]];kk=(min(c[j],d[j]),max(c[j],d[j]))
            if used[f] or used[g] or kk in made:continue
            made.add(kk);used[f]=used[g]=1;F[f]=[c[j],d[j],b[j]];F[g]=[c[j],a[j],d[j]]
    return np.vstack([Fa_[~zo],F])
nz=lambda v:v/(np.linalg.norm(v)+1e-12)
def thin(V,F,free,lim): # collapse short edges of the free zone and split none; border and measured points stay
    for _ in range(6):
        e=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);l=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);k=np.flatnonzero((l<lim)&(free[e].any(1)));k=k[np.argsort(l[k])]
        if not len(k):break
        A=adj(F,len(V));to=np.arange(len(V));used=np.zeros(len(V),bool);fa=[[] for _ in range(len(V))]
        for f in np.flatnonzero(free[F].any(1)):
            for v in F[f]:fa[v].append(f)
        for i in k:
            a,b=e[i]
            if not free[b]:a,b=b,a
            na,nb=A.indices[A.indptr[a]:A.indptr[a+1]],A.indices[A.indptr[b]:A.indptr[b+1]]
            if used[na].any() or used[nb].any() or used[a] or used[b] or len(np.intersect1d(na,nb))!=2:continue
            ok=1
            for f in fa[b]:
                t=F[f]
                if a in t:continue
                n0=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]);q=np.where(t==b,a,t);n1=np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])
                if n0@n1<.2*np.linalg.norm(n0)*np.linalg.norm(n1) and np.linalg.norm(n0)>.02:ok=0;break
            if ok:to[b]=a;used[a]=used[b]=1;used[na]=used[nb]=1
        if (to==np.arange(len(V))).all():break
        F=to[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    return F
def fair(V,F,new,free,rounds,fe,hold,keep): # thin-plate surface that leaves both borders in their own direction; first the new points, then the constructed root too
    V=V.copy();src=np.arange(len(V))
    for r in range(rounds):
        if r in(3,5,8):
            F=thin(V,F,free,.62);u,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);q=-np.ones(len(V),int);q[u]=np.arange(len(u));fe=[{(q[a],q[b]) for a,b in h if q[a]>=0 and q[b]>=0} for h in fe];V,new,free,src=V[u],new[u],free[u],src[u]
        if r in(9,12):
            t=trimesh.Trimesh(V,F,process=False);b=np.zeros(len(V));b[F[((t.face_normals*nrm(t.vertex_normals[F].mean(1))).sum(1)<.55)&~(src[F]<hold).all(1)].ravel()]=1;A=adj(F,len(V));b=((A@(A@b+b))>0)&(src>=hold);far=np.isin(src,keep);free=free|(b&~far)
        fm=new if r<3 else free;fr=np.flatnonzero(fm);fx=np.flatnonzero(~fm)
        if r<3:A=adj(F,len(V)).tocoo();w=1/np.maximum(np.linalg.norm(V[A.row]-V[A.col],axis=1),.25)
        else:A=(igl.cotmatrix(V,F)).tocoo();k=A.row!=A.col;A=sp.coo_matrix((A.data[k],(A.row[k],A.col[k])),A.shape);w=np.clip(A.data,.1,2.5)
        A=sp.coo_matrix((w,(A.row,A.col)),A.shape).tocsr();D_=np.asarray(A.sum(1)).ravel()
        if r<3:K=sp.identity(len(V))-sp.diags(1/D_)@A;m=np.ones(len(V))
        else:K=sp.diags(D_)-A;a=np.asarray(igl.massmatrix(V,F,igl.MASSMATRIX_TYPE_BARYCENTRIC).diagonal());m=1/np.maximum(a,np.median(a[fm])*.6)
        use=np.asarray((A@fm.astype(float)>0)|fm)*m
        B=(K.T@sp.diags(use)@K).tocsr();n=np.asarray(sl.spsolve(B[fr][:,fr].tocsc(),-(B[fr][:,fx]@V[fx])));d=n-V[fr]
        if r<3:V[fr]+=d*(1 if r==0 else .7)
        else:
            N=np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals)[fr];V[fr]+=.7*np.clip((d*N).sum(1),-1,1)[:,None]*N
            A=adj(F,len(V));a=np.asarray(igl.massmatrix(V,F,igl.MASSMATRIX_TYPE_BARYCENTRIC).diagonal());A=(A@sp.diags(a)).tocsr();t=(sp.diags(1/np.asarray(A.sum(1)).ravel())@A@V)[fr]-V[fr];N=np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals)[fr];V[fr]+=.4*(t-(t*N).sum(1)[:,None]*N)
        F=flip(V,F,fe[0] if r<3 else fe[1],2,fm) if r else F
    return V,F,src,free
def rays(m,V,N,n=192,far=45.,seed=1): # share of open sky, cosine weighted (as in bake.py)
    rng=np.random.default_rng(seed);d=nrm(rng.normal(size=(n,3)));o=np.zeros(len(V));w=np.zeros(len(V))
    for k in d:
        c=N@k;i=np.flatnonzero(c>.05);l,r,_=m.intersects_location(V[i]+N[i]*.08,np.tile(k,(len(i),1)),multiple_hits=False);t=np.zeros(len(i));t[r]=np.maximum(0,1-np.linalg.norm(l-V[i[r]],axis=1)/far)**.5;o[i]+=c[i]*(1-t);w[i]+=c[i]
    return o/np.maximum(w,1e-9)
RES={};RES_H={}
def LIFT(r): # byte 7 near the ears: not darker than the skin's own shade where no hair grows
    X=X0;w=(1-ss(28,50,np.hypot(X[:,1]+88,X[:,2]-1520)))*ss(40,50,np.abs(X[:,0]))*(1-ss(0,40,r[:,15].astype(float)));return np.round(r[:,7]*(1-w)+np.maximum(r[:,7],r[:,6].astype(float)*.97)*w)
for side,s in(('L',1),('R',-1)):
    M=np.array([s,1.,1.]);X=X0*M;N=N0*M;win=(X[:,0]>42)&(np.abs(X[:,1]+90)<54)&(np.abs(X[:,2]-1517)<80)
    fl=lambda F:F if s>0 else F[:,::-1]
    sk=trimesh.Trimesh(X,fl(FI),process=False)
    # 1. the head without its ear: heights of the side of the head, the place of the old ear filled by a smooth surface
    gy,gz=np.arange(-140,-40,1.5),np.arange(1462,1578,1.5);G=np.stack(np.meshgrid(gy,gz,indexing='ij'),-1);P=G.reshape(-1,2);O=np.c_[np.full(len(P),150.),P];l,ri,_=RM(sk).intersects_location(O,np.tile([-1.,0,0],(len(O),1)),multiple_hits=False);xh=np.full(len(P),np.nan);xh[ri]=l[:,0]
    u=(P-[-90,1514])/[27,37];okp=(np.hypot(*u.T)>1)&~np.isnan(xh)
    for _ in range(2):
        k=np.flatnonzero(okp);k=k[(np.hypot(*u[k].T)<2.2)];k=k[::5];rb=RBFInterpolator(P[k],xh[k],kernel='thin_plate_spline',smoothing=2.);fi=rb(P);dv=np.abs(xh-fi)>.8;okp&=~(dv&(np.hypot(*u.T)<1.35))
    head=(lambda rb:lambda V:rb(np.atleast_2d(V)[:,1:]))(rb);RES_H[side]=head
    # 2. the auricle: canal cut to a short pit, base and everything under the head surface taken away
    V,F=EV.copy(),EF.copy();EN=np.asarray(trimesh.Trimesh(V,F,process=False).vertex_normals);g=V[:,0]-head(V)
    front=RM(trimesh.Trimesh(V,F,process=False)).intersects_any(V+EN*.35,np.tile([-1.,0,0],(len(V),1)))
    dk,ik=cKDTree(KAY).query(V);front|=(dk<8)&(((KAY[ik]-V)*EN).sum(1)>0);kan=(dk<5.2)&(V[:,0]<60.5);line=np.array([(-94,1470),(-95,1484),(-100.5,1487.5),(-104.2,1490),(-106.8,1496),(-109,1503),(-107,1513),(-106.6,1524),(-106.4,1530),(-103.5,1536.5),(-99.6,1541),(-95,1544.5),(-93,1547),(-90,1560)]);pf=V[:,1]-np.interp(V[:,2],line[:,1],line[:,0])+1.2*np.maximum(g-4,0)
    LEV=2.6;ph=np.where(kan,V[:,0]-54.2,np.where(front,99.,g-LEV));ph=np.minimum(ph,np.where(kan,99.,pf))
    ex=np.c_[z['mitattu'],~front].astype(float);V,F,mit=clip(V,F,ph,ex);c=compo(F);F=F[c==np.bincount(c).argmax()];V,F,mit=compact(V,F,mit)
    V,F=tidy(V,F,.6);V,F,mit=compact(V,F,mit);back=mit[:,1]*(mit[:,0]<.5);lp=loops(F);print(side,'reunat',[len(q) for q in lp],[V[q].mean(0).round(1).tolist() for q in lp],flush=True)
    RES[side]=dict(V=V,F=F,lp=lp,P=P,xh=xh,fi=fi,okp=okp)
    # 3. hole in the skin: the old ear and the root of the new one with a margin
    Ein,Can=lp[0],lp[1];ol=[sg.box(a-.8,b-.8,a+.8,b+.8) for (a,b) in P[(np.abs(xh-fi)>.8)&(np.hypot(*u.T)<1.3)]];old=max(getattr(q:=shapely.union_all(ol),'geoms',[q]),key=lambda q:q.area)
    hole0=shapely.union_all([sg.Polygon(V[Ein][:,1:]).buffer(0).buffer(6.5),old.buffer(4.5),sg.Point(-109,1486).buffer(13.5)]).buffer(10).buffer(-10)
    def cut(Fs,poly,need):
        Fs=fl(Fs);c=X[Fs].mean(1);t=win[Fs].all(1)&(c[:,0]>45);Pp=X[Fs][:,:,1:];ins=np.zeros(len(Fs),bool);k=np.flatnonzero(t);ins[k]=contains_xy(poly,c[k,1],c[k,2]);ins[k]|=contains_xy(poly.buffer(-.5),Pp[k].reshape(-1,2)[:,0],Pp[k].reshape(-1,2)[:,1]).reshape(-1,3).any(1)
        # what hangs loose after that (rim of the old ear) goes too
        K=np.flatnonzero(~ins);c2=compo(Fs[K]);big=np.bincount(c2).argmax();loc=win[Fs[K]].all(1);K=K[(c2==big)|~loc];keepfar=~win.copy();b=Fs[K];lc=win[b].all(1);R_=clean_hole2(b,keepfar);return K[R_],Fs
    def clean_hole2(F_,far): # border triangles with two free sides and pinched corners are taken off
        al=np.ones(len(F_),bool)
        for _ in range(60):
            Q=F_[al];n=len(X);e=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,0]]]);c=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();b=(np.asarray(c[e[:,1],e[:,0]]).ravel()==0)&win[e].all(1);o=np.zeros(n,int);np.add.at(o,e[b,0],1);b=b.reshape(3,-1).T;bad=(b.sum(1)>=2)|(o>1)[Q].any(1)
            if not bad.any():return al
            al[np.flatnonzero(al)[bad]]=False
        raise SystemExit('hole does not settle')
    def border(Q):
        e=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,0]]]);e=e[win[e].all(1)];S_=set(map(tuple,e));nx={a:b for a,b in S_ if (b,a) not in S_};L_=[]
        while nx:
            a=next(iter(nx));l=[a];c=nx.pop(a)
            while c!=a and c in nx:l.append(c);c=nx.pop(c)
            L_.append(l)
        return np.array(max(L_,key=len)),[len(l) for l in L_]
    KF,FF=cut(FI,hole0,0);BF,nf=border(FF[KF]);KL,FL=cut(LI,hole0.buffer(5),0);BL,nl=border(FL[KL]);
    for nm,K,Fs in(('hieno',KF,FF),('kevyt',KL,FL)):
        g_=np.setdiff1d(np.arange(len(Fs)),K);print('  poistettu alue',nm,X[Fs[g_]].reshape(-1,3).min(0).round(0),X[Fs[g_]].reshape(-1,3).max(0).round(0),'osia',len(np.unique(compo(Fs[g_]))),[ (X[Fs[g_]][compo(Fs[g_])==q].mean((0,1)).round(0).tolist(),int((compo(Fs[g_])==q).sum())) for q in np.unique(compo(Fs[g_]))][:6])
    print(side,'pois hieno/kevyt',len(FI)-len(KF),len(LI)-len(KL),'reuna',nf,nl,flush=True)
    for nm,K,Fs,Bo in(('hieno',KF,FF,BF),('kevyt',KL,FL,BL)):
        Bo=Bo[::-1] # as seen from the skirt
        Q,tr=skirt(X[Bo],V[Ein],.7 if nm=='hieno' else 1.6)
        ring=Fs[K];ne=np.zeros(len(X),bool);ne[Bo]=1;sel=np.zeros(len(ring),bool)
        for _ in range(3):sel=ne[ring].any(1);ne[ring[sel]]=1
        RF=ring[sel];ru=np.unique(RF);ru=np.r_[Bo,np.setdiff1d(ru,Bo)];mp=-np.ones(len(X),int);mp[ru]=np.arange(len(ru))
        # joint mesh: skin ring | auricle | new points
        nr,ne_=len(ru),len(V);VV=np.vstack([X[ru],V,np.c_[head(np.c_[Q[:,0]*0,Q]),Q]]);ix=np.r_[np.arange(len(Bo)),nr+Ein,nr+ne_+np.arange(len(Q))];FS=ix[tr];FA=np.vstack([mp[RF],F+nr,FS]);new=np.zeros(len(VV),bool);new[nr+ne_:]=1;free=new.copy();gv=V[:,0]-head(V);free[nr:nr+ne_]=(back>.5)&((gv<8.5)|(np.linalg.norm(V-[71,-97,1486],axis=1)<7))|(cKDTree(V[Ein]).query(V)[0]<1.) # the constructed root and a dent under the lobule are faired with the skirt
        e0=np.vstack([mp[RF],F+nr]);fe={(min(a,b),max(a,b)) for t in e0 for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))};fe=[fe,{e for e in fe if not(free[e[0]] and free[e[1]])}]
        v2,f2,src,free=fair(VV,FA,new,free,16,fe,nr,nr+np.union1d(Can,np.flatnonzero(cKDTree(V[Ein]).query(V)[0]>6)));A=adj(f2,len(v2));Pm=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
        for _ in range(25): # single folded triangles are ironed out
            t=trimesh.Trimesh(v2,f2,process=False);b=(t.face_normals*nrm(t.vertex_normals[f2].mean(1))).sum(1)<.72;i=np.unique(f2[b]);i=i[(src[i]>=nr)&~np.isin(src[i],nr+Can)&((src[i]>=nr+ne_)|(cKDTree(V[Ein]).query(v2[i])[0]<6))]
            if not len(i):break
            v2[i]+=.6*((Pm@v2)[i]-v2[i])
        me=np.flatnonzero((src>=nr)&(src<nr+ne_));me=me[back[src[me]-nr]<.5];sh=np.sqrt(igl.point_mesh_squared_distance(v2[me],EV,EF.astype(np.int64))[0]);print('  mitattu pinta siirtyi: pisteita yli 0.05 mm',int((sh>.05).sum()),'/',len(me),'enintaan mm',sh.max().round(2),'etaisyys leikkausreunasta enintaan mm',(cKDTree(V[Ein]).query(V[src[me[sh>.05]]-nr])[0].max() if (sh>.05).any() else 0));RES[side][nm]=dict(V=v2,F=f2,src=src,free=free,nr=nr,ne=int((src<nr+ne_).sum())-nr,ru=ru,K=K,Bo=Bo,RF=mp[RF]);assert (src[:nr]==np.arange(nr)).all();tm=trimesh.Trimesh(v2,f2,process=False);print(side,nm,'helma',len(FS),'kaantyneita',int(((tm.face_normals*nrm(tm.vertex_normals[f2].mean(1))).sum(1)<.3).sum()),flush=True)
    RES[side]['Can']=Can;RES[side]['fl']=s;RES[side]['back']=back
pickle.dump({s:{k:v for k,v in r.items() if k not in('head','rb')} for s,r in RES.items()},open(T+'/res.pkl','wb'))

# 4. data of the new vertices
newX,newRow,newW,newVA=[],[],[],[];nbase=len(X0);OF,OL=[],[];raw2=raw.copy();far_=lambda P,Q:cKDTree(Q).query(P)[0];OLDF=FI
def harm(A,fix,val): # values spread smoothly from the fixed vertices
    L=sp.diags(np.asarray(A.sum(1)).ravel())-A;fr=np.flatnonzero(~fix);o=val.astype(float).copy();o[fr]=sl.spsolve(L.tocsr()[fr][:,fr].tocsc(),-(L.tocsr()[fr][:,fix]@o[fix])).reshape(len(fr),-1);return o
patches=[]
for side,s in(('L',1),('R',-1)):
    r=RES[side];M=np.array([s,1.,1.]);first=None
    for nm in('hieno','kevyt'):
        q=r[nm];V,F,nr,src,ru=q['V'],q['F'],q['nr'],q['src'],q['ru']
        c=np.flatnonzero(np.isin(src,nr+r['Can']));lp=[l for l in loops(F) if np.isin(l,c).all()][0][::-1];n=len(lp);m=V[lp].mean(0) # the canal ends in a shallow bowl
        r1=V[lp]*.55+m*.45+[-.7,0,0];V=np.vstack([V,r1,m+[-1.,0,0]]);i=np.arange(n);k=(i+1)%n;b=len(V)-n-1;F=np.vstack([F,np.c_[lp[i],lp[k],b+k],np.c_[lp[i],b+k,b+i],np.c_[b+i,b+k,np.full(n,len(V)-1)]]);src=np.r_[src,-np.ones(n+1,int)]
        key=lambda t:np.sort(t,1)@np.array([1<<40,1<<20,1]);ring=(F<nr).all(1)&np.isin(key(F),key(q['RF']));tm=trimesh.Trimesh(V,F,process=False);NN=np.asarray(tm.vertex_normals).copy();patches.append(dict(side=side,nm=nm,V=V,F=F[~ring],N=NN,nr=nr,ru=ru,src=src,s=s,Bo=q['Bo'],ringF=F[ring],free=q['free'],Kn=len(q['K'])))
mk=lambda K,Fs,extra:trimesh.Trimesh(np.vstack([X0]+[p['V']*[p['s'],1,1] for p in extra]),np.vstack([K]+[ (p['F'] if p['s']>0 else p['F'][:,::-1])+o for p,o in zip(extra,np.cumsum([len(X0)]+[len(p['V']) for p in extra])[:-1])]),process=False)
fin=[p for p in patches if p['nm']=='hieno'];lig=[p for p in patches if p['nm']=='kevyt'];kF=np.intersect1d(RES['L']['hieno']['K'],RES['R']['hieno']['K']);kL=np.intersect1d(RES['L']['kevyt']['K'],RES['R']['kevyt']['K'])
new_=RM(mk(FI[kF],None,fin));old_=RM(trimesh.Trimesh(X0,FI,process=False))
raw2=raw.copy()
for p in patches:
    s=p['s'];M=np.array([s,1.,1.]);r=RES[p['side']];V=p['V'];nr=p['nr'];ru=p['ru'];nv=len(V);new=np.arange(nr,nv);Bp=V[:len(p['Bo'])];d=cKDTree(Bp).query(V)[0];A=adj(np.vstack([p['F'],p['ringF']]),nv);A=A.tocoo();A=sp.coo_matrix((1/np.maximum(np.linalg.norm(V[A.row]-V[A.col],axis=1),.2),(A.row,A.col)),A.shape).tocsr();fix=np.arange(nv)<nr
    g=V[:,0]-np.interp(0,[0,1],[0,1])*0;hd=RES_H[p['side']](V);g=V[:,0]-hd
    val=np.zeros((nv,5));val[:nr,0]=raw[ru,11];val[:nr,1:4]=raw[ru,12:15].view('i1');val[:nr,4]=raw[ru,15];o=harm(A,fix,val);ear=ss(1.5,9,np.abs(g))*(p['src']<nr+10**9)
    # ageing: the root follows the head, the auricle grows longer (men 65 mm at 20, 78 mm after 70 years, Niemitz 2007; this ear is 70 mm)
    D=o[:,1:4]*KI*M;top,bot=V[nr:,2][np.argsort(V[nr:,2])[[-1,0]]];E_=V[ear>.9];zt,zl=E_[:,2].max(),E_[:,2].min();za=zt-.25*(zt-zl);D[:,2]+=ear*(78/70-1)*(V[:,2]-za);D[:nr]=raw[ru,12:15].view('i1')*KI*M
    # ambient occlusion: rays against the new skin, tied to the baked values at the border
    a=np.ones(nv);a[nr:]=rays(new_,V[nr:]*M,p['N'][nr:]*M);p['ao']=a
    ka=rays(old_,X0[ru],N0[ru]);rt=np.zeros((nv,1));rt[:nr,0]=raw[ru,6]/255/np.maximum(ka,.05);print(p['side'],p['nm'],'ao suhde',np.percentile(rt[:nr],[5,50,95]).round(2),'normaalien ero reunassa',np.degrees(np.arccos(np.clip((p['N'][:len(Bp)]*N0[p['Bo']]*M).sum(1),-1,1))).max().round(1),flush=True)
    rt=harm(A,fix,rt)[:,0];w=1-ss(0,9,d);ao=np.clip(a*(rt*w+np.median(rt[:nr])*(1-w)),0,1);ao*=1-.9*ss(.5,5,61-V[:,0])*(cKDTree(KAY).query(V)[0]<4.6)*(~fix) # the canal goes on into the dark
    b7=harm(A,fix,np.where(fix,LIFT(raw)[ np.r_[ru,np.zeros(nv-nr,int)]],0)[:,None].astype(float))[:,0]
    b7=b7*w+255*np.minimum(ao*1.02,1)*(1-w)
    W=np.zeros((nv,256));[np.add.at(W[:nr],(np.arange(nr),W0[ru,k]),W0[ru,4+k]) for k in range(4)];us=np.flatnonzero(W.any(0));Wh=harm(A,fix,W[:,us])
    wt=np.zeros((nv,8),np.uint8);oi=np.argsort(-Wh,1,kind='stable')[:,:4];wv=np.take_along_axis(Wh,oi,1);wv/=wv.sum(1,keepdims=True);wi=np.floor(wv*255+.5).astype(int);wi[:,0]+=255-wi.sum(1);nb=oi.shape[1];wt[:,:nb]=np.where(wi>0,us[oi],0);wt[:,4:4+nb]=wi
    Y=V+D;n2=np.asarray(trimesh.Trimesh(Y,np.vstack([p['F'],p['ringF']]),process=False).vertex_normals);n1=np.asarray(trimesh.Trimesh(V,np.vstack([p['F'],p['ringF']]),process=False).vertex_normals)
    va=np.zeros((nv,3));va[:nr]=VA[ru,:3]*M;va=harm(A,fix,va);wd=(1-ss(0,8,d))[:,None];va=va*wd+(n2-n1)*127*(1-wd)
    pit=(ss(2.,6.,61-V[:,0])*(cKDTree(KAY).query(V)[0]<4.6)*(~fix))[:,None];p['N']=nrm(p['N']*(1-pit)+[0,0,-1.]*pit) # its end is turned away from the light
    f0=np.cross(V[p['F'][:,1]]-V[p['F'][:,0]],V[p['F'][:,2]]-V[p['F'][:,0]]);f1=np.cross(Y[p['F'][:,1]]-Y[p['F'][:,0]],Y[p['F'][:,2]]-Y[p['F'][:,0]]);print('  vanhana kaantyvia',int(((f0*f1).sum(1)<0).sum()),'siirtyma max',np.linalg.norm(D[nr:],axis=1).max().round(1),'painot',us.tolist(),flush=True)
    R=np.zeros((nv,16),np.uint8);xq=np.round((V*M-np.array(j['lo']))/j['sc']*65535).astype('<u2');R[:,:6]=xq.view('u1').reshape(nv,6);R[:,6]=np.round(ao*255);R[:,7]=np.clip(np.round(b7),0,255);i8=lambda v:np.clip(np.round(v),-127,127).astype('i1').view('u1');R[:,8:11]=i8(p['N']*M*127);R[:,11]=np.round(o[:,0]);R[:,12:15]=i8(D*M/KI);R[:,15]=np.clip(np.round((o[:,4]-40)*1.18),0,255)*(p['src']>=nr+len(r['V'])) # no hair on the ear
    p.update(R=R,W=wt,va=np.c_[i8(va*M).reshape(nv,3),np.zeros(nv,'u1')])
# old vertices round the ear: their shade follows the new shape; the dark box that stood for a sheet of hair is lifted where no hair grows
raw2[:,7]=LIFT(raw)
for s in(1,-1):
    P_=np.vstack([p['V'][p['nr']:]*[p['s'],1,1] for p in fin if p['s']==s]);kk=np.intersect1d(np.unique(FI[kF]),np.flatnonzero((X0[:,0]*s>30)&(np.abs(X0[:,1]+90)<80)&(np.abs(X0[:,2]-1517)<90)));d=cKDTree(P_).query(X0[kk])[0];kk,d=kk[d<32],d[d<32]
    f_=np.clip(rays(new_,X0[kk],N0[kk])/np.maximum(rays(old_,X0[kk],N0[kk]),.05),.3,1.6);f_=1+(f_-1)*(1-ss(20,32,d));raw2[kk,6]=np.clip(np.round(raw[kk,6]*f_),0,255);raw2[kk,7]=np.clip(np.round(raw2[kk,7]*f_),0,255);print('varjo muuttui',len(kk),f_.min().round(2),f_.max().round(2))
on=np.asarray(trimesh.Trimesh(X0,FI,process=False).vertex_normals)
for p in fin: # border vertices: their normal turns as much as the surface round them did
    b=p['Bo'];v=nrm(N0[b]+p['N'][:len(b)]*[p['s'],1,1]-on[b]);raw2[b,8:11]=np.round(v*127).astype('i1').view('u1')
raw2.tofile(T+'/uusi.v16');np.save(T+'/kF.npy',kF);FI[kF].astype('<u4').tofile(T+'/uusi.i');LI[kL].astype('<u4').tofile(T+'/uusi.l')
meta=[]
for q,p in enumerate(patches):
    F=p['F'] if p['s']>0 else p['F'][:,::-1];nr=p['nr'];lock=np.zeros(len(p['V']),'u1');lock[:nr]=1
    p['R'].tofile(f'{T}/p{q}.v16');p['W'].tofile(f'{T}/p{q}.w8');p['va'].tofile(f'{T}/p{q}.va');F.astype('<u4').tofile(f'{T}/p{q}.i');lock.tofile(f'{T}/p{q}.lock');p['ru'].astype('<u4').tofile(f'{T}/p{q}.ru')
    mm=(p['src']>=nr)&(p['src']<nr+len(RES[p['side']]['V']));fr=np.r_[p['free'],np.ones(len(p['V'])-len(p['free']),bool)];sid=np.where(mm&~fr,p['src']-nr,-1);sid.astype('<i4').tofile(f'{T}/p{q}.sid')
    (p['V']*[p['s'],1,1]).astype('<f4').tofile(f'{T}/p{q}.x');meta.append(dict(side=p['side'],taso=p['nm'],nr=int(nr),nv=len(p['V']),nf=len(F)))
json.dump(meta,open(T+'/paikat.json','w'));print(meta)

for s in(1,-1): # skin round each ear, for the solid ear part that lies just under it
    p=[p for p in fin if p['s']==s][0];np.savez(f"{T}/iho_{p['side']}.npz",v=p['V']*[s,1,1],f=np.vstack([p['F'],p['ringF']])[:,::s])
