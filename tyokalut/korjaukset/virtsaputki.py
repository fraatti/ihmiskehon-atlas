# Male urethra: starts at the neck of the bladder, runs in the middle of the corpus spongiosum and opens at the tip of the glans.
import json,numpy as np;from scipy.spatial import cKDTree
S='/tmp/claude-0/s/453578437598/scratchpad/as/virtsa';V=np.fromfile(S+'.bin','<f4').reshape(-1,3).astype(float);F=np.fromfile(S+'.idx','<u4').reshape(-1,3);P={}
for n,a,k,fa,f in json.load(open(S+'.json')):P[n]=(V[a:a+k],F[fa:fa+f])
u,uf=P['urethra'];sp,_=P['corpus spongiosum of penis'];sk,skf=P['skin']
duct=(u[:,1]>-77)&(u[:,2]>786)|(abs(u[:,0])>3.2)&(u[:,2]>775)
C=np.array([[0,-88,811],[0,-82,790],[0,-81,775],[0,-88,763],[0,-100,760],[0,-120,764],[0,-140,768],[0,-160,762],[0,-172,748],[0,-180,732],[0,-183,715],[0,-183.5,697]],float)
def res(c,n=400):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,c[:,k]) for k in range(3)],1),t
def sm(c,s):
    from scipy.ndimage import gaussian_filter1d;return gaussian_filter1d(c,s,axis=0,mode='nearest')
c,t=res(C)
for it in range(6): # the middle of the tube as it was
    d,j=cKDTree(c).query(u[~duct]);w=u[~duct];new=c.copy()
    for i in range(len(c)):
        m=abs(j-i)<=9
        if m.sum()>5:new[i]=np.r_[w[m].mean(0)]
    new[0]=c[0]*0+new[0];c,t=res(sm(new,5))
# the middle of the spongy body at the same place
T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];n=c.copy();ok=np.zeros(len(c))
for i in range(len(c)):
    r=sp-c[i];a=r@T[i];m=(abs(a)<3)&(np.linalg.norm(r,axis=1)<16)
    if m.sum()>6 and c[i,1]<-90 and c[i,2]>712:n[i]=(sp[m].min(0)+sp[m].max(0))/2;ok[i]=1
i0=np.flatnonzero(ok);print('paisuvaisen osuus',t[i0[0]].round(),t[i0[-1]].round(),'/',t[-1].round())
from scipy.ndimage import gaussian_filter1d as G
D=(n-c);D-=T*(D*T).sum(1)[:,None];idx=np.arange(len(c));D=np.stack([np.interp(idx,i0,D[i0,k]) for k in range(3)],1);w=np.interp(t,[t[i0[0]]-12,t[i0[0]]+4],[0,1]);D=G(D,9,axis=0)*w[:,None]
c2=c+D
# ends: the neck of the bladder, and the skin at the tip of the glans
bl=P['urinary bladder'][0];neck=np.flatnonzero(c2[:,2]<bl[(abs(bl[:,0])<4)&(abs(bl[:,1]+82)<6)][:,2].min()+.8)[0]
near=sk[(np.hypot(sk[:,0]-c2[-1,0],sk[:,1]-c2[-1,1])<3.5)&(sk[:,2]<715)&(sk[:,2]>700)];gl=P['glans penis'][0];g=gl[np.hypot(gl[:,0]-c2[-1,0],gl[:,1]-c2[-1,1])<4];tip=g[:,2].min()-.6;end=np.flatnonzero(c2[:,2]>tip+.4)[-1];print('kaula z',c2[neck].round(1),'kärki',c2[end].round(1),'iho',tip.round(1),'putken alku ja loppu ennen',c[0].round(),c[-1].round())
d,j=cKDTree(c).query(u);j2=np.clip(j,neck,end);off=u-c[j];off-=T[j]*(off*T[j]).sum(1)[:,None]*(j2!=j)[:,None];q=c2[j2]+off;q[duct]=u[duct]
def nrm(v,f):
    a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=np.zeros_like(v)
    for k in range(3):np.add.at(o,f[:,k],a)
    return o/np.maximum(np.linalg.norm(o,axis=1),1e-9)[:,None]
print('siirto enintään',np.linalg.norm(q-u,axis=1).max().round(1));N=nrm(q,uf);z=np.linalg.norm(N,axis=1)<.5;N[z]=[0,0,-1]
np.concatenate([q,N],1).astype('<f4').tofile(S+'_uusi.f32')
V[[a for a in range(len(V))]]=V;a=[x for x in json.load(open(S+'.json')) if x[0]=='urethra'][0];V[a[1]:a[1]+a[2]]=q;V.astype('<f4').tofile(S+'2.bin')
