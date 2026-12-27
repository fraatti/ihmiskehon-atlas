import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
d=np.load(f'raaka_{sys.argv[1]}.npz');Y=trimesh.Trimesh(d['v'],d['f'],process=False);sk=nyky('FMA7163');ka=nyky('korva_kaytava_L');z=np.load('poisson24.npz');M=trimesh.Trimesh(float(d['s'])*z['v']@d['R'].T+d['T'],z['f'],process=False)
fig,ax=plt.subplots(2,3,figsize=(24,16))
for a,zz in zip(ax.flat,[1545,1532,1524,1518,1505,1492]):
    for m,c in((Y,'r'),(sk,'b'),(M,'k'),(ka,'g')):
        for s in trimesh.intersections.mesh_plane(m,[0,0,1],[0,0,zz]):a.plot(s[:,0],s[:,1],c,lw=1.2 if c!='k' else .6)
    a.set_xlim(45,95);a.set_ylim(-125,-55);a.set_aspect('equal');a.invert_yaxis();a.set_title(zz)
plt.tight_layout();plt.savefig('leik.png',dpi=48)
