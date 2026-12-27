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

np.savez('valmis/kv.npz',pen=pen,v=v)
