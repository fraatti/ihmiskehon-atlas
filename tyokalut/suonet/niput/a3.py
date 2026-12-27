from lib import *;d=D('d0');e=D('d1');k=ID['Zd120c'];x=d.X[sl(k)];y=e.X[sl(k)];xs=d.X[sl(SKIN)];fs=tri(SKIN);f=tri(k)
_,w=np.unique(np.round(x*20),axis=0,return_inverse=True);w=w.ravel()
from scipy.sparse.csgraph import connected_components as cc
n,l=cc(sp.coo_matrix((np.ones(len(f)*2),(np.r_[w[f[:,0]],w[f[:,1]]],np.r_[w[f[:,1]],w[f[:,2]]])),shape=(w.max()+1,)*2),directed=False);l=l[w];s=sd(x,xs,fs)[0];s1=sd(y,xs,fs)[0]
print('kokonaan',x.min(0).round(),x.max(0).round(),n,[(i,(l==i).sum(),x[l==i].min(0).round().tolist(),x[l==i].max(0).round().tolist()) for i in range(n)])
MU=[k for k,p in enumerate(P) if p['s'] in('muscle','bone')];Vm=np.concatenate([d.X[sl(k)] for k in MU]);Fm=np.concatenate([tri(k)+o for k,o in zip(MU,np.cumsum([0]+[P[k]['v'] for k in MU]))]);
for a in range(-6,1):pass
o=np.argsort(x[:,0]);m0=sd(x,Vm,Fm)[0];m1=sd(y,Vm,Fm)[0]
for i in o[::12]:print(l[i],x[i].round().astype(int),y[i].round().astype(int),'iho %.1f -> %.1f  lihas %.1f -> %.1f'%(s[i],s1[i],m0[i],m1[i]))
