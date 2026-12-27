# how far the root of a hair lies from the skin it grows on: karvat.js keeps only the 4 largest groups of its triangle's mixed weights
from lib import *
import sys
B,N=poses();R=np.random.default_rng(1);PS=B[::12]
for d in sys.argv[1:]:
    o=load(d);k=o.k['FMA7163'];x=o.X[sl(o,k)].astype(float);f=tri(o,k);W=dense(o.W[sl(o,k)]);c=R.dirichlet((1,1,1),len(f));p=(x[f]*c[...,None]).sum(1);w=(W[f]*c[...,None]).sum(1)
    q=np.argsort(-w,1)[:,:4];t=np.zeros_like(w);np.put_along_axis(t,q,np.take_along_axis(w,q,1),1);t=np.round(t/t.sum(1,keepdims=True)*255)/255;t/=t.sum(1,keepdims=True)
    e=np.zeros(len(p))
    for P in PS:
        a=pose(p,t,P) if 0 else np.einsum('ng,gij,nj->ni',t,P[:,:,:3],p)+t@P[:,:,3];v=np.einsum('ng,gij,nj->ni',W,P[:,:,:3],x)+W@P[:,:,3];e=np.maximum(e,np.linalg.norm(a-(v[f]*c[...,None]).sum(1),axis=1))
    ax=(abs(p[:,0])>110)&(abs(p[:,0])<200)&(p[:,2]>1180)&(p[:,2]<1320);el=(abs(p[:,0])>175)&(p[:,2]>950)&(p[:,2]<1100)
    print(d,len(PS),'poses; root offset mm, median/p99/max: all',np.percentile(e,[50,99,100]).round(2),'armpit',np.percentile(e[ax],[50,99,100]).round(2),'elbow',np.percentile(e[el],[50,99,100]).round(2))
