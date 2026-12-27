# Ligaments of the thumb as parts of their own. Bands are laid on the bones from published attachment places and sizes;
# the ligaments and the plate of the end joint and the capsules are the separate bodies that the source had.
from rk import *
import sys; sys.path.insert(0,H+'kirj')
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
U=lambda v:v/np.linalg.norm(v)
def mirror(m): return trimesh.Trimesh(np.array(m.vertices)*[-1,1,1],np.array(m.faces)[:,::-1],process=False)
def band(O,I,z,W,th,bones,**k):
    q=W # the width is measured along the surface, so a band that bends round the bone is not made too wide
    for _ in range(4): r=band_(O,I,z,q,th,bones,**k); q*=W/r[3]
    return r
def band_(O,I,z,W,th,bones,flat=2.4,nx=26,ny=11,taut=True,ends=.8):
    """closed band from O to I, W wide and th thick, lying on the bones, seen along z (outwards)"""
    z=U(z);x=I-O;x=x-x@z*z;L=np.linalg.norm(x);x/=L;y=np.cross(z,x);m=trimesh.util.concatenate(bones);R=RI(m)
    s=np.linspace(-ends,L+ends,nx);w=np.linspace(-.5,.5,ny); S_,T_=np.meshgrid(s,w,indexing='ij'); prof=1-np.clip((np.minimum(s-s[0],s[-1]-s)/1.6),0,1); Wd=W*(1-.25*prof[:,None]**2)
    P0=O+S_[...,None]*x+(T_*Wd)[...,None]*y; P0=P0-((P0-O)@z)[...,None]*z; o=P0.reshape(-1,3)+z*14; loc,ri,_=R.intersects_location(o,np.tile(-z,(len(o),1)),multiple_hits=False); h=np.full(len(o),np.nan);h[ri]=(loc-O)@z; h=h.reshape(nx,ny)
    base=min(0,(I-O)@z)-2.5; h=np.where(np.isnan(h)|(h<base),base,h)
    if taut: # between its ends the band is stretched over the hollows
        for j in range(ny):
            hull=[0]
            for i in range(1,nx):
                while len(hull)>1 and (h[hull[-1],j]-h[hull[-2],j])*(s[i]-s[hull[-2]])<=(h[i,j]-h[hull[-2],j])*(s[hull[-1]]-s[hull[-2]]): hull.pop()
                hull.append(i)
            h[:,j]=np.interp(s,s[hull],h[hull,j])
    lim=h[:,ny//2][:,None]-(abs(T_)*Wd*.8+.15); h=np.maximum(h,lim)
    hs=h.copy()
    for _ in range(6): q=np.pad(hs,1,'edge'); hs=(4*hs+q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/8; 
    hs=np.maximum(hs,h-.1)
    t=th*(1-np.abs(2*T_)**flat)**(1/flat)*(1-.86*prof[:,None]**2)
    top=P0+(hs+t)[...,None]*z; bot=P0+(hs-.12-.35*prof[:,None])[...,None]*z; V=np.vstack([top.reshape(-1,3),bot.reshape(-1,3)]);n=nx*ny;F=[]
    g=lambda i,j:i*ny+j
    for i in range(nx-1):
        for j in range(ny-1): a,b,c,d=g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1);F+=[(a,b,c),(a,c,d),(a+n,c+n,b+n),(a+n,d+n,c+n)]
    rimv=[g(0,j) for j in range(ny)]+[g(i,ny-1) for i in range(1,nx)]+[g(nx-1,j) for j in range(ny-2,-1,-1)]+[g(i,0) for i in range(nx-2,0,-1)]
    for a,b in zip(rimv,rimv[1:]+rimv[:1]): F+=[(a,b+n,b),(a,a+n,b+n)] if True else 0
    F=np.array(F);M=trimesh.Trimesh(V,F,process=False)
    trimesh.repair.fix_normals(M); F=np.array(M.faces); assert M.volume>0 and M.is_winding_consistent
    mid=top[:,ny//2]; length=np.linalg.norm(np.diff(mid[(s>=0)&(s<=L)],axis=0),axis=1).sum(); u=np.clip(np.r_[S_.ravel(),S_.ravel()]/L,0,1)
    return M,u,length,np.linalg.norm(np.diff((P0+hs[...,None]*z)[nx//4:-nx//4],axis=1),axis=2).sum(1).mean()
def pick(m,want): # separate bodies of a source part: [(point rule)]
    v=np.array(m.vertices);A=igl.adjacency_matrix(I64(m.faces)).tocsr();A.resize((len(v),len(v)));_,l=connected_components(A); return l
BODY=json.load(open(H+'t/peukalo_osat.json')) if os.path.exists(H+'t/peukalo_osat.json') else {}
out=[]
for s,e,x in(('left','L',1),('right','R',-1)):
    g=lambda n:osa(en(n)) if x>0 else mirror(osa(en(n)))
    mc,pp,dp,tz,m2=[g(n.replace('@',s)) for n in('@ first metacarpal bone','proximal phalanx of @ thumb','distal phalanx of @ thumb','@ trapezium','@ second metacarpal bone')]
    ax=lambda m,t:(lambda d:d*np.sign(d@t))(np.linalg.svd(np.array(m.vertices)-m.vertices.mean(0),full_matrices=False)[2][0])
    dm,dp_=ax(mc,mc.centroid-tz.centroid),ax(pp,pp.centroid-mc.centroid); pal0=np.array([-.75,-.66,.01]); uln0=np.array([-.56,.63,-.54])
    def fr(d): p=U(pal0-pal0@d*d);u=np.cross(d,p);return p,u*np.sign(u@uln0)
    pm,um=fr(dm);pp_,up=fr(dp_)
    Vm,Vp=np.array(mc.vertices),np.array(pp.vertices)
    def onmc(from_dorsal,from_joint,side): # place on the side of the head of the metacarpal, measured as in the paper
        d=(Vm@dm).max()-from_joint; k=abs(Vm@dm-d)<1.6; dors=(Vm[k]@pm).min(); return dm*d+pm*(dors+from_dorsal)+um*(np.median(Vm[k]@um)+side*np.ptp(Vm[k]@um)/2)
    def onpp(from_volar,from_joint,side):
        k0=abs(Vp@pp_-np.median(Vp@pp_))<3; d=np.percentile(Vp@dp_,1.5)+from_joint; k=abs(Vp@dp_-d)<1.6; vol=(Vp[k]@pp_).max(); return dp_*d+pp_*(vol-from_volar)+up*(np.median(Vp[k]@up)+side*np.ptp(Vp[k]@up)/2)
    B=[mc,pp]; res={}
    # palmar plate: borders 8.5/8.8 mm along, 7.5/7.8 mm across, 2.2 mm thick
    k=abs(Vp@dp_-(np.percentile(Vp@dp_,1.5)+1.6))<1.4; base=dp_*(np.percentile(Vp@dp_,1.5)+1.2)+pp_*(Vp[k]@pp_).max()+up*np.median(Vp[k]@up); z=U(pm+pp_); d=U(dm+dp_); d=U(d-d@z*z); start=base-d*8.65
    res['levy']=band(start,base,z,7.7,2.2,B,flat=5,ends=.0,taut=False)
    for key,side,a,b,W,th in(('kyynar',1,(4.2,5.3),(2.8,3.4),6.,2.15),('sade',-1,(3.5,3.3),(2.8,2.6),6.,1.45)):
        O,I=onmc(*a,side),onpp(*b,side); L0=band(O,I,U(side*(um+up)),W,th,B)[2]; res[key]=band(O,I,U(side*(um+up)),W,th,B,ends=(12.6-L0)/2)
        # accessory ligament: from just palmar of the proper one to the side border of the plate
        O2=O+pm*4.2; E=(start+base)/2+(um+up)/2*side*3.4+z*.6; res['lisa_'+key]=band(O2+dm*.3,E,U(side*(um+up)+.9*z),3.6,th*.5,B+[],flat=2.2,ends=.3)
    # base joint: Ladd 2012, length width thickness; the place round the joint is given as palmar and ulnar parts
    jc=(near(tz.centroid[None],mc)[1][0]+near(near(tz.centroid[None],mc)[1][0][None],tz)[1][0])/2; Bt=[tz,mc]
    def cmc(o,i,L,W,th):
        o,i=[U(pm*p+um*q) for p,q in(o,i)]; z=U(o+i); lo,hi=1.,14.
        for _ in range(14): # slide the attachments until the measured length is met
            q=(lo+hi)/2; r=band(jc-dm*q*.5+(o-o@z*z)*6.5,jc+dm*q*.5+(i-i@z*z)*6.5,z,W,th,Bt); lo,hi=(q,hi) if r[2]<L else (lo,q)
        return r
    res['tyvi_dorsoradiaali']=cmc((-.78,-.62),(-.62,-.78),9.75,5.,1.86); res['tyvi_dorsaali']=cmc((-.97,-.1),(-.97,-.1),9.18,4.92,1.95); res['tyvi_takavino']=cmc((-.92,.40),(-.25,.97),13.03,5.95,1.71)
    res['tyvi_etuvino']=cmc((.95,-.30),(.98,.15),9.38,4.68,.71); res['tyvi_kyynar']=cmc((.72,.70),(.55,.83),9.36,4.27,.98)
    # between the first and second metacarpal: the ends of the source's own band, Ladd's size
    a=near((jc+dm*5+um*6)[None],m2)[1][0]; b=near(a[None],mc)[1][0]; zz=U(np.cross(b-a,dm)); zz*=np.sign(zz@-pm); lo,hi=0,8.
    for _ in range(14):
        q=(lo+hi)/2; v=U(b-a); r=band(a-v*q*.6-zz*0,b+v*q*.4,zz,2.2,.79,[mc,m2]); lo,hi=(q,hi) if r[2]<10.29 else (lo,q)
    res['tyvi_valiside']=r
    # capsule: the source's sheet, read again as one closed layer round the joint; under the new ligaments it stays below their outer side
    ad=U(dm+dp_); jc2=near(pp.centroid[None],mc)[1][0]; i=next(i for i,p in enumerate(P) if p['id']=='peukalo_rysty_'+e); kv=(raw(i)[0].astype(float))*[x,1,1]; c0=jc2+ad*0; mid=(kv.mean(0)-c0); c0=c0+mid-mid@ad*ad
    KM=RI(trimesh.Trimesh(kv,raw(i)[1],process=False)); LG=RI(trimesh.util.concatenate([res[k][0] for k in('levy','kyynar','sade','lisa_kyynar','lisa_sade')])); BO=RI(trimesh.util.concatenate([mc,pp]))
    k_=(kv-c0)@ad; ns,nt=21,56; sg_=np.linspace(k_.min()+.4,k_.max()-.4,ns); e1=U(np.cross(ad,[.3,.5,.8])); e2=np.cross(ad,e1); an=np.linspace(0,2*np.pi,nt,endpoint=False); D=np.cos(an)[:,None]*e1+np.sin(an)[:,None]*e2
    O=(c0+sg_[:,None]*ad)[:,None]+np.zeros((ns,nt,3)); DD=np.broadcast_to(D,(ns,nt,3)).reshape(-1,3); O=O.reshape(-1,3)
    def farhit(r):
        l,ri,_=r.intersects_location(O,DD,multiple_hits=True); h=np.full(len(O),-1.); np.maximum.at(h,ri,((l-O[ri])*DD[ri]).sum(1)); return h.reshape(ns,nt)
    K_,G_,B_=farhit(KM),farhit(LG),farhit(BO); lo=np.maximum(B_,0); R_=np.where(K_>0,np.maximum(K_,lo+.25),lo+.25)
    for _ in range(5):
        q=np.pad(R_,((1,1),(0,0)),'edge'); R_=np.maximum((2*R_+q[:-2]+q[2:]+np.roll(R_,1,1)+np.roll(R_,-1,1))/6,lo+.15)
    nb=lambda A:[np.pad(A,((1,1),(0,0)),'edge')[:-2],np.pad(A,((1,1),(0,0)),'edge')[2:],np.roll(A,1,1),np.roll(A,-1,1)]; Lm=np.where(G_>0,G_-.3,99.)
    for _ in range(6): Lm=np.minimum(Lm,np.min(nb(Lm),0)+.3) # it slopes down to the ligaments
    lo2=np.maximum(lo+.12,np.max(nb(lo),0)*.6+lo*.4+.05)
    for _ in range(4): R_=np.maximum(np.minimum(R_,Lm),lo2); R_=(3*R_+sum(nb(R_)))/7
    R_=np.maximum(np.minimum(R_,Lm+.15),np.maximum(lo+.1,np.where(G_>0,np.minimum(lo2,Lm+.25),lo2+.12))); w_=np.minimum(np.arange(ns),np.arange(ns)[::-1])[:,None]; R_=np.where(w_==0,lo+.02,R_)
    In=np.maximum(R_-.6,lo-.1); In=np.minimum(In,R_-.12); Vc=np.vstack([O+DD*R_.reshape(-1,1),O+DD*In.reshape(-1,1)]); n=ns*nt; F=[]
    for q in range(ns-1):
        for j in range(nt): a,b,c,d=q*nt+j,(q+1)*nt+j,(q+1)*nt+(j+1)%nt,q*nt+(j+1)%nt; F+=[(a,b,c),(a,c,d),(a+n,c+n,b+n),(a+n,d+n,c+n)]
    for q in(0,ns-1):
        for j in range(nt): a,d=q*nt+j,q*nt+(j+1)%nt; F+=[(a,d,d+n),(a,d+n,a+n)]
    M=trimesh.Trimesh(Vc,np.array(F),process=False); trimesh.repair.fix_normals(M); u=np.tile(np.clip(((np.repeat(sg_,nt)-(jc2-c0)@ad)+3)/6,0,1),2); res['kapseli']=(M,u,sg_[-1]-sg_[0],0); print('  capsule outer minus source sheet, median %.2f mm'%np.median((R_-K_)[K_>0]))
    print(s); bid={'mc':en(s+' first metacarpal bone'),'pp':en(f'proximal phalanx of {s} thumb'),'dp':en(f'distal phalanx of {s} thumb'),'tz':en(s+' trapezium'),'m2':en(s+' second metacarpal bone')}
    for k,(M,u,L,Wr) in res.items():
        ob=[mc,pp] if not k.startswith('tyvi') else [m2,mc] if 'vali' in k else [tz,mc]; ab=ao(np.array(M.vertices),np.nan_to_num(np.array(igl.per_vertex_normals(Fl(M.vertices),I64(M.faces)))),M,trimesh.util.concatenate([mc,pp,tz,m2,M])); ins=np.mean([(sdist(np.array(M.vertices)[:len(u)//2],b)<-.15).mean() for b in ob])
        print('  ',k,'length %.1f width %.1f'%(L,Wr),'watertight',M.is_watertight,'top inside bone %.3f'%ins); two=('mc','pp') if not k.startswith('tyvi') else ('m2','mc') if 'vali' in k else ('tz','mc')
        v=np.array(M.vertices)*[x,1,1];f=np.array(M.faces)[:,::x]; out.append(dict(e=e,k=k,ao=[t.tolist() for t in ab],n=(np.nan_to_num(np.array(igl.per_vertex_normals(Fl(v),I64(f))))*127).round().astype(int).tolist(),len=round(float(L),1),v=v.round(3).tolist(),f=f.tolist(),u=(u*0+.8 if k=='levy' else u if k=='kapseli' else u*.75+.0 if k.startswith('lisa') else np.clip((u-.25)/.5,0,1)).round(3).tolist(),b=[bid[t] for t in two]))
json.dump(out,open(H+'t/siteet.json','w'))

