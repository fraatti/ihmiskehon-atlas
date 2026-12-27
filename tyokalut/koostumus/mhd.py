# fat shape: MakeHuman (CC0) little muscle, much weight minus little muscle, average weight; carried to the outer skin of the atlas -> mh/F.npz
import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import pickle,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,trimesh
from scipy.spatial import cKDTree
from mh import FB; from r import *
import disp
from geo import part,byid
H=disp.H;d=pickle.load(open(H+'fit1.pkl','rb'));Y=d['Y'];X=d['X'];vis=d['vis'];yb=d['yb']
o={v:pickle.load(open('mh/fit_%s.pkl'%v,'rb'))['Xo'] for v in('max','average')}
D=disp.nrot(vn(X,FB),vn(Y,FB),o['max']-o['average']);D=disp.sym(D);D=disp.smooth(D,5)
n=vn(Y,FB);print('normal mm',np.percentile((D*n).sum(1)[vis>5],[1,10,50,90,99]).round(1))
P=lambda v,a:render(v,FB,a,[0,-80,815],1720,300,660)
save([[P(Y+D*k,a) for k in(0,.5,1.) ] for a in(0,90,180)],'mh/d.png')
# to the skin of the atlas: the vertices that see daylight
av,af=part(byid('FMA7163'));z=np.load('mh/vis.npz');out=np.where(z['c']>4)[0];AV=av[out];AN=z['n'][out]
ear=(abs(yb[:,0])>66)&(yb[:,2]>750)&(yb[:,2]<812)&(yb[:,1]>-62)&(yb[:,1]<-25);fk=(vis[FB].min(1)>3)&~ear[FB].any(1);F=FB[fk]
bc=np.array([(a,b,1-a-b) for a in np.linspace(0,1,5) for b in np.linspace(0,1,5) if a+b<=1.001]);SF=np.repeat(F,len(bc),0);SB=np.tile(bc,(len(F),1))
SP=(Y[SF]*SB[:,:,None]).sum(1);SN=(n[SF]*SB[:,:,None]).sum(1);SN/=np.linalg.norm(SN,axis=1,keepdims=True)+1e-9
q,i=cKDTree(np.c_[SP,SN*22]).query(np.c_[AV,AN*22],k=12);w=np.exp(-(q/(q[:,:1]+1.5))**2);w/=w.sum(1,keepdims=True)
DA=((D[SF[i]]*SB[i][:,:,:,None]).sum(2)*w[:,:,None]).sum(1);dist=np.linalg.norm(SP[i[:,0]]-AV,axis=1);print('dist',np.percentile(dist,[50,95,100]).round(1),len(out))
gen=(abs(AV[:,0])<42)&(AV[:,2]>690)&(AV[:,2]<800)&(AV[:,1]<-120)
np.savez('mh/F.npz',V=AV,N=AN,D=DA,ok=(dist<14)&~gen,out=out)
