import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
z=np.load('poisson24.npz');M=trimesh.Trimesh(z['v'],z['f'],process=False)
from matplotlib.colors import hsv_to_rgb
fig,ax=plt.subplots(1,2,figsize=(30,17))
x=M.triangles_center[:,0];cm=plt.get_cmap('turbo')((x-x.min())/(x.max()-x.min()))[:,:3]
for a,co in zip(ax,([.85,.7,.6],cm)):
    piirra(a,[M],[co],(1,0,0),(0,0,0),n=1000);a.axis('on');T=np.arange(-40,41,2.5);a.set_xticks(T,[f'{t:g}' if i%2==0 else '' for i,t in enumerate(T)]);a.set_yticks(T,[f'{t:g}' if i%2==0 else '' for i,t in enumerate(T)]);a.grid(alpha=.35);a.set_xlim(-26,24);a.set_ylim(-37,39)
plt.tight_layout();plt.savefig('iso.png',dpi=62)
