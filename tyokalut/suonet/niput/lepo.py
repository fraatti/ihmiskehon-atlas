import sys;from lib import *;d=D(sys.argv[1]);X=d.X;xs=X[sl(SKIN)];fs=tri(SKIN)
_,wi=np.unique(np.round(xs*50),axis=0,return_inverse=True);e=np.sort(np.vstack([wi.ravel()[fs][:,[0,1]],wi.ravel()[fs][:,[1,2]],wi.ravel()[fs][:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);print('ihon reunasärmiä',(c==1).sum())
m=~np.isin(OW,[SKIN,ID['FMA70751'],ID['FMA71098']]);q=np.flatnonzero(m);z,ti,cp=sd(X[q],xs,fs);SD=np.full(len(X),-99.);SD[q]=z;np.save(H+sys.argv[1]+'/sd.npy',SD)
R=[]
for k in range(len(P)):
    s=SD[sl(k)];o=s>0
    if o.sum() and k!=SKIN:R.append((s.max(),o.sum(),o.mean()*100,nm(k),X[sl(k)][s.argmax()].round().tolist()))
T={}
for k,p in enumerate(P):
    a=T.setdefault(p['s'],[0,0,0,0]);s=SD[sl(k)];a[0]+=len(s);a[1]+=(s>0).sum();a[2]+=(s>1).sum();a[3]=max(a[3],s.max())
for k,a in T.items():print(f"{k:8s} ulkona {a[1]} ({a[1]/a[0]*100:.2f} %)  yli 1 mm {a[2]}  suurin {a[3]:.1f}")
R.sort(reverse=True)
for r in R[:int(sys.argv[2])]:print('%.1f mm  %d kpl %.1f %%  %s %s'%r)
