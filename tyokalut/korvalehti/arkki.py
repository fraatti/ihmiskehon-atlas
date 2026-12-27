import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from yhteis import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
D=sys.argv[1];fig,ax=plt.subplots(7,8,figsize=(20,22))
for i in range(56):
    a=lue(f'{D}/{i+1:03d}/left.ply');P=np.c_[a['x'],a['y'],a['z']];N=np.c_[a['nx'],a['ny'],a['nz']]
    if i<6 or 1:print(i+1,len(P),P.min(0).round(1),P.max(0).round(1),(P.max(0)-P.min(0)).round(0),N.mean(0).round(2))
    s=.25;lo=P.min(0);u=((P[:,1]-lo[1])/s).astype(int);w=((P[:,2]-lo[2])/s).astype(int);im=np.zeros((w.max()+1,u.max()+1))
    sg=np.sign(N[:,0].mean());o=np.argsort(P[:,0]*sg);L=np.array([sg*.6,.35,.7]);L/=np.linalg.norm(L);im[w[o],u[o]]=.15+.85*np.clip(N[o]@L,0,1)
    x=ax.flat[i];x.imshow(im,cmap='gray',origin='lower');x.set_title(str(i+1));x.axis('off')
plt.tight_layout();plt.savefig('arkki.png',dpi=60)
