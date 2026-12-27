# real thyroid of a 51-year-old man (TotalSegmentator s0556) set on this body's trachea
import sys;sys.path.insert(0,'sk')
from nii import nii
from lue import *;from scipy import ndimage as nd;from skimage.measure import marching_cubes;import igl
def sd(Q,t):return igl.signed_distance(np.asfortranarray(Q),np.asfortranarray(np.asarray(t.vertices,float)),np.asfortranarray(np.asarray(t.faces,np.int64)),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
m,pd,_=[*nii('lataus/ts/s0556_thyroid_gland.nii.gz')][:3];t=nii('lataus/ts/s0556_trachea.nii.gz')[0]>0;m=m>0;l,n=nd.label(m,np.ones((3,3,3)));c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax()
g=nd.gaussian_filter(m.astype('f4'),.8)
SC=float(sys.argv[1]) if len(sys.argv)>1 else .94;TV=14.3
# patient: index (z,y,x), x to the patient's right?, y forward. NIfTI RAS+: +x right... world mm
def cl(mask):return {z:np.array(nd.center_of_mass(mask[z])) for z in range(mask.shape[0]) if mask[z].any()}
C=cl(t);iz=np.where(m.any((1,2)))[0];mid={z:[abs(np.argwhere(m[z])[:,1]-C[z][1]).min() if z in C else 99] for z in iz};ist=[z for z in iz if mid[z][0]<1.5];z0=np.mean(ist);print('kannas z-viipaleet',ist[0],ist[-1],'rauhanen',iz[0],iz[-1])
zz=np.arange(iz[0]-2,min(iz[-1],max(C))+1);pc=np.array([[C[z][1],C[z][0]] for z in zz if z in C]);zc=np.array([z for z in zz if z in C]);px=np.polyfit(zc-z0,pc[:,0],1);py=np.polyfit(zc-z0,pc[:,1],1);print('potilaan henkitorven kallistus',px[0],py[0])
TR=tm(1181);bz=np.arange(1372,1412,2.);bc=[]
for z in bz:
    s=TR.section([0,0,1],[0,0,z]);b=s.bounds;bc.append((b[0]+b[1])[:2]/2)
bc=np.array(bc);ZI=1387.;bx=np.polyfit(bz-ZI,bc[:,0],1);by=np.polyfit(bz-ZI,bc[:,1],1);print('oma henkitorvi',bx,by,'leveys',b[1]-b[0])
wp=[t[int(z0)].any(0).sum()*1.5,t[int(z0)].any(1).sum()*1.5];print('potilaan henkitorvi LR/AP mm',wp)
U=.6;lo=np.array([-40.,-140,1355]);hi=np.array([40,-70,1445]);n=((hi-lo)/U).astype(int);A=[lo[i]+U*np.arange(n[i]) for i in range(3)];X=np.stack(np.meshgrid(*A,indexing='ij'),-1).reshape(-1,3)
h=X[:,2]-ZI;dx=(X[:,0]-np.polyval(bx,h))/SC;dy=(X[:,1]-np.polyval(by,h))/SC;hp=h/SC/1.5
I=np.stack([z0+hp,np.polyval(py,hp)-dy/1.5,np.polyval(px,hp)-dx/1.5])     # body +x = left = patient -x ; body -y = front = patient +y
v=nd.map_coordinates(g,I,order=1).reshape(n);f=nd.gaussian_filter((.5-v)*4,1.3)
near=(np.abs(X[:,0])<34)&(X[:,1]>-126)&(X[:,1]<-76)&(X[:,2]>1364)&(X[:,2]<1434)
hard=[i for i,p in enumerate(P) if i!=1232 and p['s'] not in('skin','lymf','nerve','nervep') and (lambda b:(b[0]<[36,-72,1425]).all() and (b[1]>[-36,-125,1362]).all())(np.array([v_.min(0) for v_ in [np.asarray(__import__('lue').v(i))]]+[__import__('lue').v(i).max(0)]))]
pen=np.full(len(X),-9.);tab=[]
for i in hard:
    T_=tm(i)
    if len(T_.faces)<8:continue
    d=np.full(len(X),9.);d[near]=sd(X[near],T_);ov=((d<0)&(f.ravel()<0)).sum()*U**3
    if ov>5:tab.append((round(ov),P[i]['n'],P[i]['e'],P[i]['s'],i))
    pen=np.maximum(pen,.35-d)
from scipy.spatial import ConvexHull;from matplotlib.path import Path
XY=np.stack(np.meshgrid(A[0],A[1],indexing='ij'),-1).reshape(-1,2);tub=np.zeros(n,bool);cr_=[tm(i) for i in(1181,272,256)]
for kz,zv in enumerate(A[2]):
    for t_ in cr_:
        s_=t_.section([0,0,1],[0,0,zv+.003])
        if s_ is not None:q_=np.asarray(s_.vertices)[:,:2];tub[:,:,kz]|=Path(q_[ConvexHull(q_).vertices]).contains_points(XY).reshape(n[:2])
dt=nd.distance_transform_edt(~tub)*U-nd.distance_transform_edt(tub)*U;pen=np.maximum(pen,(.35-dt).ravel());print('putki',tub.sum())
print(sorted(tab,reverse=True)[:40]);np.savez('valmis/kilpi_t.npz',f=f,pen=pen.reshape(n),lo=lo,U=U)

from scipy.optimize import minimize
pen=pen.reshape(n);pg=nd.gaussian_filter(pen,1.);T_=nd.gaussian_filter(-nd.gaussian_filter(v,0),0)
idx=np.argwhere(m);PT=(idx+np.random.default_rng(1).random(idx.shape)-.5);PT=np.repeat(PT,1,0)   # patient voxels as points
hp=PT[:,0]-z0;Lx=-(PT[:,2]-np.polyval(px,hp))*1.5;Ly=-(PT[:,1]-np.polyval(py,hp))*1.5;Lz=hp*1.5
def pose(q):
    sx,sy,sz,tx,ty,tz,ax_,tw=q;c_,s_=np.cos(ax_),np.sin(ax_);y=Ly*sy+ty;z=Lz*sz+tz;h=z*c_-y*s_*0+0*z;yy=y+s_*z
    c2,s2=np.cos(tw),np.sin(tw);x=Lx*sx;x,yy=x*c2-(yy)*s2,x*s2+yy*c2
    return np.c_[np.polyval(bx,h)+x+tx,np.polyval(by,h)+yy,ZI+h]
def cost(q):
    X_=pose(q);d=nd.map_coordinates(pen,((X_-lo)/U).T,order=1,mode='nearest');o=np.maximum(d,0);S_=np.array(q[:3]);return (np.minimum(o,4)**1.5).mean()+ .06*(np.maximum(-d-1.5,0)).mean() + 6*((np.log(S_/.94)/.12)**2).sum()*.02+.4*(q[6]/.35)**2*.1+.02*(q[3]/2)**2+.05*(q[4]/5)**2+.02*(q[5]/6)**2+.05*(q[7]/.1)**2
best=None
for ty in(0,3,6):
    for ax_ in(0,-.25,.25):
        r=minimize(cost,[.94,.94,.94,0,ty,0,ax_,0],method='Nelder-Mead',options=dict(maxiter=700,initial_simplex=None,xatol=.005,fatol=1e-4))
        if best is None or r.fun<best.fun:best=r
print('asento',best.x.round(3),best.fun);X_=pose(best.x)
dn=np.zeros(n);k=np.round((X_-lo)/U).astype(int);np.add.at(dn,tuple(k.T),np.prod(best.x[:3])*(1.5/U)**3);dn=nd.gaussian_filter(dn,1.5/U*.75);f=nd.gaussian_filter((.5-dn)*4.5,.8)
V0=(f<0).sum()*U**3/1000;print('til',V0)
g0=f.copy()
def cut(o):return np.maximum(f-o,pen)
for o in(0,.3,.6,.9,1.2,1.6,2):print(o,round((cut(o)<0).sum()*U**3/1000,2))
np.savez('valmis/kilpi_t.npz',f=f,pen=pen,lo=lo,U=U)
