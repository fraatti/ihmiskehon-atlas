# hiusraja seuraa korvan muotoa: hiusten merkki (tavu 15) ihon pisteisiin korvan eteen ja yläpuolelle. Tulos hius.json, vie: hiusraja.mjs
from mittaa import *
import json
from scipy.spatial import cKDTree
n={p['id']:i for i,p in enumerate(P)};si=[k for k,p in enumerate(P) if p['en']=='skin'][0]
X=v(si);r=np.fromfile('iho.raw',np.uint8).reshape(-1,16);m=r[:,15].astype(int);ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
U={}
for e,s in (('L',1),('R',-1)):
    K=v(n['korvalehti_'+e]);d,_=cKDTree(K[:,1:]).query(X[:,1:])
    x,y,z=X[:,0]*s,X[:,1],X[:,2]
    ylä=ss(1549,1556,z)*(y>-124)*(y<-58);eteen=ss(1496,1506,z)*(y>-124)*(y<-95)
    w=np.maximum(ylä,eteen)*ss(2.5,6,d)*(x>50)*(z<1580)
    q=np.where((w*255>m+4))[0]
    for i in q:U[int(i)]=int(min(255,w[i]*255))
    print(e,len(q))
json.dump(U,open('hius.json','w'))
