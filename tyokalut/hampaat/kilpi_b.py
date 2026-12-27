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
v_=__import__('lue').v;z_=np.load('valmis/kv.npz');pen,v=z_['pen'],z_['v']

from scipy.optimize import minimize
pen=pen.reshape(n)
for i,sg in((875,-1),(878,1),(873,-1),(879,1)):
    q=v_(i);print(P[i]['n'],P[i]['e'],q[:,2].min().round(),q[:,2].max().round())
XC=[]
for sg,ids in((-1,(875,873)),(1,(878,879))):
    c_=[]
    for zv in A[2]:
        w=np.vstack([v_(i) for i in ids]);w=w[(abs(w[:,2]-zv)<3)&(w[:,0]*sg>0)];c_.append(w[:,0].mean() if len(w)>2 else np.nan)
    c_=np.array(c_);k_=~np.isnan(c_);XC.append(nd.gaussian_filter1d(np.interp(A[2],A[2][k_],c_[k_]),6))
xx=A[0][:,None,None];pen=np.maximum(pen,np.where(xx<0,XC[0][None,None,:]-xx,xx-XC[1][None,None,:])+.5);yy=A[1][None,:,None];pen=np.maximum(pen,-yy-np.minimum(119.,124-.5*np.abs(xx)));pen=np.maximum(pen,(A[2][None,None,:]-1421)*.7);pen=np.maximum(pen,(1376-A[2][None,None,:])*.7);pen=np.maximum(pen,(yy+91)*.8)
pg=nd.gaussian_filter(pen,1.);T_=nd.gaussian_filter(-nd.gaussian_filter(v,0),0)
idx=np.argwhere(m);PT=(idx+np.random.default_rng(1).random(idx.shape)-.5);PF=PT;PT=PT[::4]   # patient voxels as points
hp=PT[:,0]-z0;Lx=-(PT[:,2]-np.polyval(px,hp))*1.5;Ly=-(PT[:,1]-np.polyval(py,hp))*1.5;Lz=hp*1.5
def pose(q):
    sx,sy,sz,tx,ty,tz,ax_,tw=q;c_,s_=np.cos(ax_),np.sin(ax_);y=Ly*sy+ty;z=Lz*sz+tz;h=z*c_-y*s_*0+0*z;yy=y+s_*z
    c2,s2=np.cos(tw),np.sin(tw);x=Lx*sx;x,yy=x*c2-(yy)*s2,x*s2+yy*c2
    return np.c_[np.polyval(bx,h)+x+tx,np.polyval(by,h)+yy,ZI+h]
def cost(q):
    X_=pose(q);d=nd.map_coordinates(pen,((X_-lo)/U).T,order=1,mode='nearest');o=np.maximum(d,0);S_=np.array(q[:3]);return (np.minimum(o,4)**1.5).mean()+ 0*d.mean() + 6*((np.log(S_/.94)/.12)**2).sum()*.02+.4*(q[6]/.35)**2*.1+.02*(q[3]/2)**2+.03*(q[4]/5)**2+.02*(q[5]/6)**2+.05*(q[7]/.1)**2
best=None
for ty in(0,3,6):
    for ax_ in(0,-.25,.25):
        r=minimize(cost,[.94,.94,.94,0,ty,0,ax_,0],method='Nelder-Mead',options=dict(maxiter=700,initial_simplex=None,xatol=.005,fatol=1e-4))
        if best is None or r.fun<best.fun:best=r
print('asento',best.x.round(3),best.fun);PT=PF;hp=PT[:,0]-z0;Lx=-(PT[:,2]-np.polyval(px,hp))*1.5;Ly=-(PT[:,1]-np.polyval(py,hp))*1.5;Lz=hp*1.5;X_=pose(best.x)
dn=np.zeros(n);k=np.round((X_-lo)/U).astype(int);np.add.at(dn,tuple(k.T),np.prod(best.x[:3])*(1.5/U)**3);dn=nd.gaussian_filter(dn,1.5/U*.75);f=nd.gaussian_filter((.5-dn)*4.5,.8)
V0=(f<0).sum()*U**3/1000;print('til',V0)

D0=nd.distance_transform_edt(f>0)*U
Xm=X[(np.abs(X[:,0])<16)&(X[:,2]>1366)&(X[:,2]<1406)&(X[:,1]<-98)];dt=np.full(n,9.);ii=((np.abs(X[:,0])<16)&(X[:,2]>1366)&(X[:,2]<1406)&(X[:,1]<-98)).reshape(n);dt[ii]=sd(Xm,tm(1181))
ist=np.where((np.abs(xx)<14)&(yy<-101),dt-np.interp(np.abs(xx),[0,7,14],[4.1,4.6,9.]),-9.);pen=np.maximum(pen,ist);pen=np.maximum(pen,np.where((D0-6)>0,(D0-6)*.5,-9))
def smooth(F):return nd.gaussian_filter(F,1.2)
F=f.copy()
for it in range(30):
    c=np.maximum(smooth(F),pen);V=(c<0).sum()*U**3/1000
    if V>12.7:break
    F=np.maximum(c-.12,pen-.1)
F=np.maximum(nd.gaussian_filter(np.maximum(nd.gaussian_filter(c,1.),pen),.7),pen-.12)
print('kasvatettu',it,'til',V,(F<0).sum()*U**3/1000)
import trimesh
v3,q,_,_=marching_cubes(np.pad(F,2,constant_values=5.).astype('f4'),0,gradient_direction='ascent');t=trimesh.Trimesh((v3-2)*U+lo,q,process=True);t=max(t.split(only_watertight=False),key=lambda z:abs(z.volume));t.volume<0 and t.invert()
import trimesh.smoothing as ts;ts.filter_taubin(t,iterations=10)
from rakenna import simp
t=simp(t.vertices,t.faces,5200,.06);print('verkko',len(t.faces),t.is_watertight,'til ml',t.volume/1000,'mitat',t.extents.round(1),t.bounds.round(1).tolist())
V_=t.vertices
for nm,k in(('oikea',V_[:,0]<-9),('kannas',abs(V_[:,0])<5),('vasen',V_[:,0]>9)):w=V_[k];print(nm,'korkeus',np.ptp(w[:,2]).round(1),'syvyys',np.ptp(w[:,1]).round(1),'leveys',np.ptp(w[:,0]).round(1))
bad=[]
for i_ in range(len(P)):
    a=v_(i_)
    if i_==1232 or P[i_]['s'] in('skin',) or (a.max(0)<t.bounds[0]).any() or (a.min(0)>t.bounds[1]).any():continue
    T_=tm(i_)
    s_=sd(V_,T_);k=(s_<-.05).sum()
    if k:bad.append((P[i_]['n'],P[i_]['e'],i_,int(k),round(float(s_.min()),2)))
print('sisäkkäin (kärkiä, syvin)',bad)
np.savez('valmis/kilpi_t.npz',f=F,pen=pen,lo=lo,U=U);np.savez('valmis/kilpi.npz',v=V_,f=t.faces)
