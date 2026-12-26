import pickle,numpy as np
from r import *
from matplotlib import colormaps
R=pickle.load(open('res.pkl','rb'));S,O=pickle.load(open('skin.pkl','rb'));Z=np.load('ika.npz')
AV,AF,DA=R['AV'],R['AF'],R['DA']
P=lambda v,f,a,c=None:render(v,f,a,[0,-80,815],1720,380,820,col=c)
save([[P(AV,AF,0),P(AV+DA,AF,0),P(AV,AF,90),P(AV+DA,AF,90),P(AV,AF,180),P(AV+DA,AF,180)]],'q0.png')
Q=lambda v,f,a,c=None:render(v,f,a,[0,-100,1525],280,420,420,col=c)
ear=next(p for p in pickle.load(open('../parts.pkl','rb'))[0] if p[0]=='FMA52780')
def comb(t,hair=True):
    L=[(AV+t*DA,AF)]+[(S[k][0]+t*Z['disp_'+k],S[k][1]) for k in(['FMA70751','FMA71098'] if hair else['FMA71098'])]+[(np.asarray(ear[1],float)+t*Z['disp_FMA52780'],np.asarray(ear[2]))]
    k=0;V=[];F=[]
    for v,f in L: V.append(v);F.append(f+k);k+=len(v)
    return np.concatenate(V),np.concatenate(F)
rows=[]
for t in(0,1): v,f=comb(t,False);rows.append([Q(v,f,a) for a in(0,45,90)])
save(rows,'q1.png')
# maps: wrinkle weight and norwood
cm=lambda x:colormaps['viridis'](x)[:,:3]
v,f=comb(0);nz=np.concatenate([Z['norw_FMA7163'][R['ou']],Z['norw_FMA70751'],Z['norw_FMA71098'],Z['norw_FMA52780']])
save([[Q(AV,AF,a,cm(R['wa'])) for a in(0,45,90)]+[P(AV,AF,a,cm(R['wa']))[200:620] for a in(0,180)],[render(v,f,a,[0,-90,1550],280,420,420,col=cm(nz)) for a in(0,45,90,180)]+[np.full((420,340,3),255,np.uint8)]],'q2.png')
