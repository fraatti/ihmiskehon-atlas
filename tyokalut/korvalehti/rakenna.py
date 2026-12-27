import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *;import igl;from scipy import ndimage as nd;from scipy.spatial import cKDTree;from skimage.measure import marching_cubes;from fast_simplification import simplify
nimi=sys.argv[1];z=np.load('poisson24.npz');M=trimesh.Trimesh(z['v'],z['f'],process=False);q=z['q'];Pm=z['P'];so=json.load(open('sovitus.json'))['vapaa'];R=np.array(so['R']);MS=np.array([-13,-10.5,-1.5])
if nimi=='nykyinen':s=so['s'];T=np.array(so['T'])
else:s=1.;T=np.array([61.,-92.5,1518])-R@MS
F=lambda x:s*x@R.T+T;M.apply_transform(np.vstack([np.c_[s*R,T],[0,0,0,1]]));Pt=F(Pm);meatus=F(MS);print(nimi,'s',s,'T',T.round(2),'meatus',meatus.round(1))
# faces of the measured sheet: near points, plus gaps that do not touch the edge of the reconstruction
sk=nyky('FMA7163');kan=nyky('korva_kaytava_L').vertices
ok=q[M.faces].max(1)<.9;adj=M.face_adjacency;b=~ok;import scipy.sparse as sp;e=adj[b[adj].all(1)];lab=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(b),)*2))[1]
yz=z['v'][:,1:];reuna=(np.abs(yz).max(1)>36.9);bad=np.unique(lab[b&reuna[M.faces].any(1)]);sheet=ok|(b&~np.isin(lab,bad))
S=M.submesh([np.where(sheet)[0]],append=True);C=sorted(S.split(only_watertight=False),key=lambda c:-len(c.faces));S=C[0];print('levy',len(S.faces),'aukkoja taytetty',int((sheet&~ok).sum()))
h=.45;lo=np.array([48.,-122,1474])-0;hi=np.maximum(Pt.max(0)+3,0);lo[1]=Pt[:,1].min()-9;lo[2]=Pt[:,2].min()-6;n=np.ceil((hi-lo)/h).astype(int);G=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo
kev=lambda m,k:(lambda r:trimesh.Trimesh(r[0],r[1],process=True))(simplify(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.int32),target_count=k));Mk,Sk=kev(M,50000),kev(S,50000);tt0=__import__('time').time()
I=lambda m:(np.asarray(m.vertices,float),np.asarray(m.faces).astype(np.int64))
cf=f'et_{nimi}.npz'
if os.path.exists(cf):sd,dS=[np.load(cf)[k].astype(float) for k in('a','b')]
else:
    sd=np.concatenate([igl.signed_distance(g,*I(Mk),igl.SIGNED_DISTANCE_TYPE_PSEUDONORMAL)[0] for g in np.array_split(G,6)])
    dS=np.concatenate([np.sqrt(igl.point_mesh_squared_distance(g,*I(Sk))[0]) for g in np.array_split(G,6)])
    np.savez(cf,a=sd.astype('f4'),b=dS.astype('f4'))
print('etaisyydet',time.time()-tt0,len(G),flush=True);
gg=G[:,0]>Pt[:,0].max()+1.5;pass
rel=lambda Y,Z:((Y-meatus[1])/s,(Z-meatus[2])/s)
gy,gz=rel(G[:,1],G[:,2]);t=s*(3.+1.3*np.clip((-14-gz)/8,0,1)) # thickness: 3 mm, lobule 4.3 mm (assumed)
sm=lambda a,b,k:(lambda w:b*(1-w)+a*w-k*w*(1-w))(np.clip(.5+.5*(b-a)/k,0,1)) # smooth union
korva=np.maximum(sd,dS-t)
# head surface without its own ear: smooth quadratic through points around the ear
O=np.array([[150.,yy,zz] for yy in np.arange(-128,-45,2.) for zz in np.arange(1475,1565,2.)]);l,r,_=RM(sk).intersects_location(O,np.tile([-1.,0,0],(len(O),1)),multiple_hits=False);u=(l[:,1:]-[-90,1520])/40
rr=(l[:,1]<-111)|(l[:,1]>-62)|(l[:,2]>1556)|(l[:,2]<1484);B=lambda u:np.c_[np.ones(len(u)),u,u**2,u[:,:1]*u[:,1:],u[:,:1]**3,u[:,1:]**3];K=np.linalg.lstsq(B(u[rr]),l[rr,0],rcond=None)[0];print('paan pinnan sovite jaannos',np.abs(B(u[rr])@K-l[rr,0]).mean().round(2));xs=B((G[:,1:]-[-90,1520])/40)@K
# silhouette
hy=n[1];hz=n[2];im=np.zeros((hy,hz),bool);pk=~((Pm[:,1]<-8)&(Pm[:,2]<-31.2));Pt=Pt[pk];p=((Pt[:,1:]-lo[1:])/h).round().astype(int);im[p[:,0],p[:,1]]=1;im=nd.binary_fill_holes(nd.binary_closing(im,iterations=10));ds=nd.gaussian_filter((nd.distance_transform_edt(~im)-nd.distance_transform_edt(im))*h,1.6/h)+.7;ij=nd.distance_transform_edt(~im,return_indices=True)[1]
top=np.full(hy*hz,-1e3);np.maximum.at(top,p[:,0]*hz+p[:,1],Pt[:,0]);top=top.reshape(hy,hz);v=top>0;k2=nd.distance_transform_edt(~v,return_indices=True)[1];top=nd.gaussian_filter(top[tuple(k2)],3);kor=top[tuple(ij)]
Gi=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);dd=ds[Gi[:,1],Gi[:,2]];kk=kor[Gi[:,1],Gi[:,2]]
zb=np.array([-34,-29,-22,-10,0,12,19,24,29,34]);yb=np.array([-22,-10,-1,7,11,10,4,-6,-20,-40]);taka=(gy-np.interp(gz,zb,yb))*s # attachment line on the back
lev=9*s;H=np.maximum(kk-xs,0);w=np.clip(dd/lev,0,1);katto=np.where(dd>0,xs+H*(1-w)**2-.2-1.5*w,1e3)
jalka=np.maximum.reduce([taka,sd,dd-s*np.interp(gz,[-31,-25,14,22],[.8,5,5,.3]),xs-5-G[:,0]])
f=np.maximum(sm(np.maximum(-sm(-korva,-dd,1.5),korva),jalka,2.5),sd)
# ear canal: from the bottom of the concha to the lateral end of the canal part
e1=kan[np.abs(kan[:,0]-52.6)<.8].mean(0);e0=kan[np.abs(kan[:,0]-47)<1].mean(0);ax=nz(e1-e0);p0=meatus+[4*s,-.5,0];p3=e1-ax*1.5;L=np.linalg.norm(p3-p0);p1=p0-[L*.4,0,0];p2=p3+ax*L*.35;tt=np.linspace(0,1,60)[:,None];kay=(1-tt)**3*p0+3*(1-tt)**2*tt*p1+3*(1-tt)*tt**2*p2+tt**3*p3;d,j=cKDTree(kay).query(G);sade=np.interp(j/59,[0,.35,1],[3.6*s,3.3,2.9]);putki=d-sade;m1=G[:,0]>e1[0]-.3
f=sm(f,np.where(m1&(G[:,0]<meatus[0]+4),np.maximum(d-sade-1.3,sd+.2),9),1.);f=np.maximum(f,-putki)
f=f.reshape(n);f2=nd.gaussian_filter(f,.8);
V,Fa,_,_=marching_cubes(np.pad(f2,1,constant_values=5.),0.,spacing=(h,)*3);V=V+lo-h;W=trimesh.Trimesh(V,Fa[:,::-1],process=True)
if W.volume<0:W.invert()
C=W.split(only_watertight=False);W=max(C,key=lambda c:len(c.faces));print(time.time()-tt0,'osia',len(C),len(W.faces),W.is_watertight,'euler',W.euler_number)
# the front follows the measured surface exactly
V=np.asarray(W.vertices).copy();N0=W.vertex_normals
def etu(V,N):
    d2,fi,cp=igl.point_mesh_squared_distance(V,*I(S));nn=S.face_normals[fi];dk=cKDTree(kay).query(V)[0];return np.sqrt(d2),cp,(np.einsum('ij,ij->i',nn,N)>.35)&(dk>4.6*s)
rs=lambda V:(V-T)@R/s
dv=nd.map_coordinates(ds,((V[:,1:]-lo[1:])/h).T,order=1)
d,cp,sam=etu(V,N0);k=(dv<-.3)&sam&(d<.9*s);w=np.clip((.9*s-d)/(.35*s),0,1)*np.clip((-.3-dv)/.8,0,1)*k
A=W.edges_unique;nv=len(V);Ad=sp.coo_matrix((np.ones(2*len(A)),(np.r_[A[:,0],A[:,1]],np.r_[A[:,1],A[:,0]])),(nv,nv)).tocsr();D=sp.diags(1/np.asarray(Ad.sum(1)).ravel())@Ad
w=D@(D@w)*(w>0)
for _ in range(30):V=V*w[:,None]+cp*0+ (1-w[:,None])*V;break
V=V+(cp-V)*w[:,None]
# smooth only what is constructed (Taubin); light smoothing on scan noise
for _ in range(25):
    for c in(.5,-.52):V=V+c*(D@V-V)*(1-w)[:,None]
for _ in range(3):
    for c in(.5,-.52):V=V+c*(D@V-V)*(.6*w)[:,None]
Q=rs(V);la=np.zeros(len(V))
for (cy,cz,ry,rz) in [(7.5,3.5,4,6.5),(4.5,-14.5,3.5,2.5),(1.5,19.5,2.5,2.8),(-5,-7,3,5),(4,-3,2,4),(16.5,16,3,8)]:la=np.maximum(la,np.clip(1.5*(1-((Q[:,1]-cy)/ry)**2-((Q[:,2]-cz)/rz)**2),0,1))
la*=(Q[:,0]>-14)&(w>0)
for _ in range(25):V=V+.5*(D@V-V)*(la*.9)[:,None]
W=trimesh.Trimesh(V,W.faces,process=False);print('tiheä',len(W.faces),W.is_watertight,W.volume.round(0))
v2,f2_=simplify(V.astype(np.float32)-V.mean(0).astype(np.float32),np.asarray(W.faces,np.int32),target_count=int(sys.argv[2]) if len(sys.argv)>2 else 20000);Y=trimesh.Trimesh(v2+V.mean(0),f2_,process=True);print('kevennetty',len(Y.faces),len(Y.vertices),Y.is_watertight,Y.is_winding_consistent,'euler',Y.euler_number)
d,cp,sam=etu(np.asarray(Y.vertices),Y.vertex_normals);
e=np.sqrt(igl.point_mesh_squared_distance(Pt[::50],*I(Y))[0]);print('mittauspisteet -> valmis pinta mm ka/med/p95/max',e.mean().round(3),np.median(e).round(3),np.quantile(e,.95).round(3),e.max().round(2))
np.savez(f'raaka_{nimi}.npz',v=Y.vertices,f=Y.faces,mit=(sam&(d<.35*s)),kay=kay,s=s,R=R,T=T,meatus=meatus,virhe=[e.mean(),np.median(e),np.quantile(e,.95),e.max()],xs=0)
np.save('paa_kerroin.npy',K)
co=[.87,.69,.59];fig,ax=plt.subplots(2,4,figsize=(26,13));c=meatus+[8,8,3]
for x,dr in enumerate([(1,0,0),(.6,-.8,.1),(.5,.85,0),(-.2,1,.0)]):piirra(ax[0,x],[Y],[co],dr,c,h=80,n=560);piirra(ax[1,x],[Y,sk],[co,[.6,.7,.9]],dr,c,h=80,n=560)
plt.tight_layout();plt.savefig(f'r_{nimi}.png',dpi=48)
