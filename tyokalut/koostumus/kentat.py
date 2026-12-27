# the fields on the 10 mm grid: F fat shape, M muscle, V belly; R weight of each region. -> mh/kentat.npz
from mitta import *;from kentta import *
z=np.load('mh/levitetty.npz');M,V=z['M'],z['V'];O=z['O'];h=float(z['h']);n=M.shape[:3];
from scipy.ndimage import gaussian_filter;sg=lambda A,s:np.stack([gaussian_filter(A[...,k],s) for k in range(3)],-1);MS,VS=sg(M,1.1),sg(V,1.8);M,V=sg(M,.6),sg(V,1.2)
g=Grid(O,h,n)
f=np.load('mh/F.npz');A=f['V'];D=f['D'];ok=f['ok'];out=f['out']
X=np.stack(np.meshgrid(*[O[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3)
t=cKDTree(A[ok]);q,i=t.query(X,k=24,distance_upper_bound=24);w=np.where(np.isfinite(q),np.exp(-(q/7.)**2),0);i=np.where(np.isfinite(q),i,0);s=w.sum(1);kn=s>1e-3
F=np.where(kn[:,None],(D[ok][i]*w[...,None]).sum(1)/np.maximum(s,1e-9)[:,None],0).reshape(*n,3);F=spread(F,kn.reshape(n),60)
F=F*np.clip((1500-X[:,2])/40,0,1).reshape(*n,1)*np.clip((X[:,2]-70)/40,0,1).reshape(*n,1)      # the face above the cheeks and the feet keep their shape
F=(F+F[::-1]*[-1,1,1])/2 if abs(O[0]+h*(n[0]-1)/2)<1e-6 else F
# regions from the bones of the nearest skin vertex, softened
RN=['waist','chest','hip','thigh','calf','arm','fore','neck'];p=byid('FMA7163');b=W8[p['v0']:p['v0']+p['v']][out]
def G(*k): j=[a for a,s in enumerate(gn) if any(s.startswith(q) for q in k)];return (np.isin(b[:,:4],j)*b[:,4:]).sum(1)/np.maximum(b[:,4:].sum(1),1)
arm,fore,th,ca=G('hum'),G('ulna','rad','hand','d1','d2','d3','d4','d5'),G('thigh'),G('shin','pat','foot','toes');tr=np.clip(1-arm-fore-th-ca,0,1);zz=A[:,2];S=lambda a,b:np.clip((zz-a)/(b-a),0,1)**2*(3-2*np.clip((zz-a)/(b-a),0,1))
nk=S(1350,1410);ch=S(1090,1170)*(1-nk);hi=1-S(860,940);wa=1-nk-ch-hi
R=np.stack([tr*wa,tr*ch,tr*hi+th*S(760,830),th*(1-S(760,830)),ca,arm,fore,tr*nk],1);print(R.sum(1).min(),R.sum(1).max())
q,i=cKDTree(A).query(X,k=60);w=np.exp(-(q/np.maximum(q[:,:1]*1.3,30))**2);R=((R[i]*w[...,None]).sum(1)/w.sum(1)[:,None]).reshape(*n,8)
np.savez('mh/kentat.npz',F=F,M=M,V=V,MS=MS,VS=VS,R=R,O=O,h=h)
b0=meas(SK)
for a in(-.1,.5,1.): q=meas(SK+a*g.at(F,SK));print(a,{k:'%d→%d'%(b0[k],q[k]) for k in b0})
