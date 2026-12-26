import pickle,numpy as np
p,i=pickle.load(open('../parts.pkl','rb'))
S={a[0]:(np.asarray(a[1],float),np.asarray(a[2]),a[3]) for a in p if i[a[0]][2]=='skin'}
O=[(a[0],i[a[0]][2],i[a[0]][5] if len(i[a[0]])>5 else '',np.asarray(a[1],np.float32)) for a in p if i[a[0]][2] in('bone','muscle','cart','lig','sense','tooth')]
pickle.dump((S,O),open('skin.pkl','wb'))
v,f,n=S['FMA7163'];print(np.abs(n).max(),n[:2],f.min(),f.max())
import trimesh
m=trimesh.Trimesh(v,f,process=False);cc=trimesh.graph.connected_components(m.edges_unique,nodes=np.arange(len(v)));print(sorted([len(c) for c in cc])[::-1][:20],m.is_watertight,m.volume/1e6)
u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True);print('uniq',len(u))
print('edge',np.percentile(m.edges_unique_length,[5,50,95]))
from r import *
save([[render(v,f,a,[0,-60,815],1720,400,860) for a in(0,90,180)]],'a_body.png')
save([[render(v,f,a,[0,-90,1530],300,500,500) for a in(0,45,90,180)]],'a_head.png')
V=np.concatenate([s[0] for s in S.values()]);k=0;F=[]
for s in S.values(): F.append(s[1]+k);k+=len(s[0])
save([[render(V,np.concatenate(F),a,[0,-90,1530],320,500,500) for a in(0,45,90,180)]],'a_headh.png')
