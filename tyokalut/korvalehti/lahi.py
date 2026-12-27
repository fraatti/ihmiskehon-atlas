import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
d=np.load('../ulkokorva/tulos/korvalehti_anatominen_L.npz');E=trimesh.Trimesh(d['v'],d['f'],process=False);r=np.load('../ulkokorva/tulos/korvalehti_anatominen_R.npz');Rr=trimesh.Trimesh(r['v'],r['f'],process=False);print(E.is_watertight,E.euler_number,Rr.volume>0,E.volume)
fig,ax=plt.subplots(1,3,figsize=(27,10));piirra(ax[0],[E],[[.87,.69,.59]],(1,-.35,0),(78,-88,1518),h=70,n=900);piirra(ax[1],[E],[[.87,.69,.59]],(1,.1,0),(65,-92,1517),h=28,n=900);piirra(ax[2],[Rr],[[.87,.69,.59]],(-1,-.35,0),(-78,-88,1518),h=70,n=900);plt.tight_layout();plt.savefig('lahi.png',dpi=48)
