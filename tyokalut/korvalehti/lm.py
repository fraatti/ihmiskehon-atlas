import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
e=nyky('FMA52780');s=nyky('FMA7163');L=e.submesh([np.where(e.triangles_center[:,0]>0)[0]],append=True);z=np.load('poisson24.npz');M=trimesh.Trimesh(z['v'],z['f'],process=False)
fig,ax=plt.subplots(2,3,figsize=(27,18));c=(80,-92,1515)
for x,(m,cc,t) in enumerate([(L,c,'ear'),(s,(75,-85,1515),'skin'),(M,(0,0,0),'024')]):
    for r,d in enumerate([(1,0,0),(1e-6,-1,0)]):
        a=ax[r,x];piirra(a,[m],[[.85,.68,.58]],d,cc);a.axis('on');k=(1,-1)[0];o=[cc[1] if r==0 else cc[0],cc[2]];T=np.arange(-40,41,5);a.set_xticks(T,[f'{o[0]+q:.0f}' for q in T]);a.set_yticks(T,[f'{o[1]+q:.0f}' for q in T]);a.grid(alpha=.4);a.set_title(t)
plt.tight_layout();plt.savefig('lm.png',dpi=58)
