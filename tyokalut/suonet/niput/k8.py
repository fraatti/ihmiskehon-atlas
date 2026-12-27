# k8.py <out> <dirs>: muscles with grooves, close views (thigh back without the superficial layer, forearm, neck)
from k3 import *;import re
R=[]
DEEP=re.compile('biceps femoris|semitend|gastrocnemius|sartorius|platysma|trapezius|pectoralis major|deltoid|soleus|brachioradialis',re.I)
for dn in sys.argv[2:]:
    d=D(dn);keep=[k for k,p in enumerate(P) if p['s'] in('bone','artery','vein','nervep','muscle') and not(p['s']=='muscle' and DEEP.search(p.get('e2','')+p['n']+str(p.get('en',''))))]
    V=[];Fc=[];K=[];n=0
    for k in keep:
        x=d.X[sl(k)];V.append(x);Fc.append(tri(k)+n);n+=len(x);K.append(np.tile(COL[P[k]['s']],(len(tri(k)),1)))
    m=trimesh.Trimesh(np.concatenate(V),np.concatenate(Fc),process=False);s=(m,RMI(m),np.concatenate(K));R.append(np.hstack([shoot(s,c,h,a,0,nx=500,asp=1.3) for c,h,a in(((-80,-50,620),260,180),((-80,-50,290),260,180),((-200,-80,1180),200,-120),((-40,-90,1390),200,20))]))
Image.fromarray(np.vstack(R)).save(H+'kuvat/'+sys.argv[1])
