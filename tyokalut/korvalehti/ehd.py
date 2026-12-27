import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *;from yhteis import *
fig,ax=plt.subplots(3,6,figsize=(24,14));Lt=nz(np.array([-.5,.5,-.6]))
for j,i in enumerate([23,24,26,29,45,48]):
    a=lue(f'../ulkokorva/audioear/{i:03d}/left.ply');P=np.c_[a['x'],a['y'],a['z']].astype(float);N=np.c_[a['nx'],a['ny'],a['nz']];print(i,'normaalit taakse',(N[:,0]>.2).mean().round(3),(N[:,0]>.6).mean().round(3))
    for r,(d,u) in enumerate([((-1,0,0),(0,1,0)),((-.5,0,.87),(0,1,0)),((-.6,0,-.8),(0,1,0))]):
        d=nz(np.array(d));R=np.cross(u,d);s=.2;x=((P@R+32)/s).astype(int);y=((P@np.array(u)+40)/s).astype(int);im=np.zeros((400,320));o=np.argsort(P@d);k=o[(x[o]>=0)&(x[o]<320)&(y[o]>=0)&(y[o]<400)]
        im[y[k],x[k]]=.2+.8*np.clip(N[k]@Lt,0,1);ax[r,j].imshow(im,cmap='gray',origin='lower');ax[r,j].set_title(i);ax[r,j].axis('off')
plt.tight_layout();plt.savefig('ehd.png',dpi=55)
