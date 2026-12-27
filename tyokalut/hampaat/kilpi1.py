import sys;sys.path.insert(0,'sk')
from nii import nii
from lue import *;from scipy import ndimage as nd;from skimage.measure import marching_cubes
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
def kap(i,w):
    a,pd,A,_=nii(f'lataus/ts/{i}_{w}.nii.gz');return a>0,pd,A
f,x=p.subplots(3,6,figsize=(30,15))
for r,i in enumerate(('s0556','s0667','s0476')):
    try:m,pd,A=kap(i,'thyroid_gland');t,_,_=kap(i,'trachea')
    except Exception as e:print(i,e);continue
    print(i,A[:, :3].round(2).tolist());m=nd.binary_dilation(m) & m;l,n=nd.label(m,np.ones((3,3,3)));c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax();b=nd.find_objects(m.astype(int))[0];b=tuple(slice(max(0,s.start-6),s.stop+6) for s in b);m,t=m[b],t[b]
    print(i,m.sum()*np.prod(pd)/1000,'koko mm',[(s.stop-s.start-12)*1.5 for s in b])
    x[r,0].imshow(m.sum(1),origin='lower');x[r,1].imshow(m.sum(2),origin='lower')
    for q,z in zip(x[r,2:],np.linspace(8,m.shape[0]-9,4).astype(int)):q.imshow(m[z]*2+t[z]*1.);q.set_title(z)
p.tight_layout();p.savefig('sk/kilpi1.png',dpi=35)
print({n:tm(i).bounds.round(0).tolist() for n,i in dict(trakea=1181,kilpirusto=256,rengasrusto=272,kilpi=1232).items()})
