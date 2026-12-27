# labels of 10 mm cells: 0 air, 1 other soft tissue / subcutaneous fat, 2 bone, 3 organ, 4 lung, 5 free space of the abdominal cavity, 100+ muscle number
import igl,trimesh
from geo import *
from scipy.spatial import cKDTree
import re,sys
h=float(sys.argv[1]) if len(sys.argv)>1 else 10.;O=np.array([-340.,-260.,-25.]);N=(np.array([680,330,1690])/h).astype(int)
if len(sys.argv)>2: O=np.array([-150.,-230.,740.]);N=(np.array([300,240,480])/h).astype(int)
c=[O[k]+h*(np.arange(N[k])+.5) for k in range(3)];Q=np.stack(np.meshgrid(*c,indexing='ij'),-1).reshape(-1,3);L=np.zeros(len(Q),np.int16);gw=np.zeros((len(Q),3),np.float32)
def inside(v,f,q): return igl.fast_winding_number(v,f,q)>.5 if len(q) else np.zeros(0,bool)
def near(v,pad=0): return np.where(((Q>=v.min(0)-pad)&(Q<=v.max(0)+pad)).all(1))[0]
v,f=part(byid('FMA7163'));i=near(v);i=i[inside(v,f,Q[i])];L[i]=1;print('body',len(i)*h**3/1e6)
def fill(sel,lab,over=()):
    for k,p in enumerate(P):
        if not sel(p): continue
        v,f=part(p);i=near(v)
        if not len(i): continue
        i=i[L[i]>0];i=i[inside(v,f,Q[i])]
        L[i]=100+k if lab is None else lab
fill(lambda p:p['s']=='muscle',None)
fill(lambda p:p['s']=='resp',4)
fill(lambda p:p['s'] in('digest','uro','heart','endo') ,3)
fill(lambda p:p['s'] in('artery','vein') and re.search('aorta|vena cava|iliac',p['en'] or ''),3)
fill(lambda p:p['s'] in('bone','cart','tooth') or p['id']=='FMA7131x',2)
# the abdominal cavity: below the dome of the diaphragm, wall or bone met in nearly every direction
from trimesh.ray.ray_pyembree import RayMeshIntersector
wall=[part(p) for p in P if p['s'] in('muscle','bone','cart')and not re.search('radial|ulna|hand|finger|foot|toe|tibia|fibula',p['en'] or '')];o=0;V=[];F=[]
for v,f in wall:
    if v[:,2].max()<740 or v[:,2].min()>1250: continue
    V.append(v);F.append(f+o);o+=len(v)
R=RayMeshIntersector(trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False))
dv,df=part(byid('FMA13295'));RD=RayMeshIntersector(trimesh.Trimesh(dv,df,process=False))
i=np.where((L==1)&(Q[:,2]>770)&(Q[:,2]<1210)&(abs(Q[:,0])<140)&(Q[:,1]>-205)&(Q[:,1]<-20))[0]
g=np.pi*(3-5**.5);k=np.arange(60);zz=1-(2*k+1)/60;D=np.stack([np.cos(g*k)*np.sqrt(1-zz**2),np.sin(g*k)*np.sqrt(1-zz**2),zz],1);hit=np.zeros(len(i))
for d in D: hit+=R.intersects_any(Q[i],np.tile(d,(len(i),1)))
up=RD.intersects_any(Q[i],np.tile([0,0,1.],(len(i),1)));dn=RD.intersects_any(Q[i],np.tile([0,0,-1.],(len(i),1)))
cav=(hit>=57)&(up|(Q[i][:,2]<1050))&~((dn)&~up);q=Q[i];cav&=(q[:,1]<-48)&((q[:,2]>870)|(abs(q[:,0])<58))&((q[:,2]>800)|(q[:,1]<-60));L[i[cav]]=5;print('cavity free litres',(L==5).sum()*h**3/1e6,'organs in belly',((L==3)&(Q[:,2]>780)&(Q[:,2]<1200)).sum()*h**3/1e6)
np.savez('mh/vox%g%s.npz'%(h,'t' if len(sys.argv)>2 else ''),L=L.reshape(N),O=O,h=h);print({k:round((L==k).sum()*h**3/1e6,2) for k in range(6)},'muscle',(L>=100).sum()*h**3/1e6)
