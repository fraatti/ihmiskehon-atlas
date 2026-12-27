import sys,numpy as np,trimesh,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
from lue import H
from matplotlib.collections import LineCollection
C=dict(kiille='tab:cyan',hammasluu='orange',ydin='red',juurisementti='saddlebrown',juurikalvo='magenta')
N=sys.argv[2:];f,x=p.subplots(2,len(N),figsize=(4.2*len(N),17),squeeze=False)
for j,n in enumerate(N):
    z=np.load(H+f'valmis/k_{n}.npz');c,ax=z['c'],z['ax'];o=c-[0,-150,0];o[2]=0;o-=o@ax[2]*ax[2];o/=np.linalg.norm(o);t=np.cross(ax[2],o)
    for r,(a,b) in enumerate(((o,t),(t,o))):
        for k,col in C.items():
            if k+'_v' not in z:continue
            s=trimesh.intersections.mesh_plane(trimesh.Trimesh(z[k+'_v'],z[k+'_f'],process=False),b,c)
            if len(s):x[r,j].add_collection(LineCollection(np.stack([(s-c)@a,(s-c)@ax[2]],-1),colors=col,linewidths=1.1))
        x[r,j].set_xlim(-7,7);x[r,j].set_ylim(-17,16);x[r,j].set_aspect('equal');x[r,j].set_title(n,fontsize=9)
p.tight_layout();p.savefig(sys.argv[1],dpi=40)
