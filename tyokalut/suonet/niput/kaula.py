# kaula.py <in> <out>: the fork of the common carotid from z 1405 to z 1438 (upper border of the thyroid cartilage, C3-C4). The carotid tubes and the first branches slide along their own course
import shutil,sys;from verkko import *
d=D(sys.argv[1]);X=d.X.copy();N0=D('d0').X # the outer carotids as they are in the present site (rerouted in front of the ear)
for i in('Z584e0','Zab983'):X[sl(ID[i])]=N0[sl(ID[i])]
from scipy.interpolate import PchipInterpolator as PC
for com,inn,ext in(('Z6402c','Zac835','Z584e0'),('Z97d4f','Z5f556','Zab983')):
    def path(ids): # centre line as a function of height
        L=[]
        for i in ids:
            G=graph([ID[i]],X);L.append(G['C'])
        C=np.vstack(L);z=np.arange(np.floor(C[:,2].min()),1500,2.);q=np.array([[np.average(C[:,a],weights=np.exp(-((C[:,2]-t)/2.5)**2)+1e-30) for a in(0,1)] for t in z]);return lambda t:np.c_[np.interp(t,z,q[:,0]),np.interp(t,z,q[:,1])]
    pi,pe=path([com,inn]),path([ext]);z0=X[sl(ID[com])][:,2].min()+6;f=PC([z0-40,z0,1381,1405,1425,1474,1600],[z0-40,z0,1424,1438,1451,1474,1600]);s=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
    for i in(com,inn,ext):
        k=ID[i];x=X[sl(k)].copy();z=x[:,2];m=(z>z0)&(z<1474);t=x[m,2];zn=f(t);a=pe if i==ext else pi;tr=pi(zn)
        if i==ext:b=s((zn-1440)/30)[:,None];tr=(1-b)*pi(zn)+b*pe(zn)
        else:b=s((zn-z0)/25)[:,None];tr=(1-b)*(pi(t))+b*pi(zn)
        x[m,:2]+=tr-a(t);x[m,2]=zn;print(nm(k),'siirto enint %.1f mm'%np.linalg.norm(x-X[sl(k)],axis=1).max(),'z %.0f-%.0f'%(x[:,2].min(),x[:,2].max()));X[sl(k)]=x
import os;os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X)
for q in('a.v','a.w'):shutil.copy(H+sys.argv[1]+'/'+q,H+sys.argv[2])
