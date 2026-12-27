# silea.py <base> <refit> <out> <rounds>: the change of the skin weights is made even over the skin; other parts as in the refit
import sys,os,shutil;from lib import *
a,b=D(sys.argv[1]),D(sys.argv[2]);s=sl(SKIN);x=a.X[s];f=tri(SKIN);_,fi,wi=np.unique(np.round(x*50),axis=0,return_index=True,return_inverse=True);wi=wi.ravel();n=len(fi);f=wi[f]
e=np.unique(np.sort(np.vstack([f[:,:2],f[:,1:],f[:,[2,0]]]),1),axis=0);e=e[e[:,0]!=e[:,1]];A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A=sp.diags(1/np.asarray(A.sum(1)).ravel().clip(1))@A
W0=dense(a.W[s]);d=(dense(b.W[s])-W0)[fi]
for _ in range(int(sys.argv[4])):d=.5*d+.5*(A@d)
w=np.clip(W0+d[wi],0,None);v=-np.sort(-w,1)[:,4:5];w=np.maximum(w-v,0);w/=w.sum(1,keepdims=True);m=np.abs(d[wi]).sum(1)>.01;nw=b.W.copy();t=a.W[s].copy();t[m]=enc(w)[m];nw[s]=t
os.makedirs(H+sys.argv[3],exist_ok=True)
for g in('a.v','x.npy'):shutil.copy(H+sys.argv[1]+'/'+g,H+sys.argv[3])
nw.tofile(H+sys.argv[3]+'/a.w');print('ihon pisteitä',m.sum())
