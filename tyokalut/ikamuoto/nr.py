import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import pickle,numpy as np,trimesh,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
from mh import FB; from r import *
H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/';d=pickle.load(open(H+'fit0.pkl','rb'))
X,AV,AF,A,vis,yb=(d[k] for k in('X','AV','AF','A','vis','yb'));NB=len(X)
def lap(v,f,n):
    E=trimesh.Trimesh(v,f,process=False).edges_unique;w=1/np.maximum(np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1),.5)
    M=sp.coo_matrix((np.r_[w,w],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();D=np.asarray(M.sum(1)).ravel();D[D==0]=1
    return sp.eye(n)-sp.diags(1/D)@M,E
if __name__=='__main__':
    L,E=lap(yb,FB,NB)
    # data mask: visible, no ears / nostril / lips interior / eyeball sockets
    ear=(abs(yb[:,0])>66)&(yb[:,2]>750)&(yb[:,2]<812)&(yb[:,1]>-62)&(yb[:,1]<-25)
    w0=(vis>5).astype(float);w0[ear]=0
    q=(abs(yb[:,0])<47)&(abs(yb[:,0])>14)&(yb[:,2]>787)&(yb[:,2]<815)&(yb[:,1]>-133);w0[q]=0
    P=np.array([yb[7796],yb[6812],yb[1104],yb[28]]);ec=np.array([(P[0]+P[1])/2,(P[2]+P[3])/2])
    for e in ec: w0*=np.clip((np.linalg.norm((yb-e)*[.8,.3,1.2],axis=1)-15)/8,.0,1)
    mo=yb[520];dm=np.linalg.norm((yb-mo)*[.55,.5,1.],axis=1);w0*=np.clip((dm-15)/8,0.05,1)
    no=yb[343];dn=np.linalg.norm(yb-no,axis=1);w0*=np.clip((dn-11)/6,.05,1)
    pr=[(7796,1104),(6812,28),(11753,5139),(7129,369)]
    for a,b in pr:
        a_,b_=A[a].copy(),A[b]*[-1,1,1];q=(a_+b_)/2;A[a]=q;A[b]=q*[-1,1,1]
    ez=A[7796][1];A[7796][1]=A[1104][1]=-168.5;A[6812][1]=A[28][1]=-163.;A[11753][1]=A[5139][1]=-186
    # crotch: atlas has genitals, the model none
    rgA=trimesh.Trimesh(AV,AF,process=False)
    samp=np.concatenate([AV]+[ (AV[AF]*np.array(b)[None,:,None]).sum(1) for b in((.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(1/3,1/3,1/3))]);an=vn(AV,AF);fn=rgA.face_normals
    sn=np.concatenate([an,fn,fn,fn,fn]);sf=np.r_[np.full(len(AV),-1),np.tile(np.arange(len(AF)),4)]
    gen=lambda p:(abs(p[:,0])<42)&(p[:,2]>700)&(p[:,2]<835)&(p[:,1]<-125)
    lm=np.array(list(A));lt=np.array([A[i] for i in lm])
    fs=1+12*np.exp(-((np.minimum(np.linalg.norm(yb-ec[0],axis=1),np.linalg.norm(yb-ec[1],axis=1))/22)**4))+6*np.exp(-(dm/20)**4)+6*np.exp(-(dn/14)**4)
    u=np.zeros_like(X);sched=[(60,.5),(40,.5),(25,.7),(15,.8),(8,1),(4,1),(2,1),(1.,1),(.6,1),(.4,1),(.3,1),(.3,1)]
    tr=cKDTree(np.c_[samp,sn*25.])
    for it,(al,_) in enumerate(sched):
        Y=X+u;n=vn(Y,FB);dd,i=tr.query(np.c_[Y,n*25.],k=1)
        c=samp[i];nn=sn[i]; # point-to-plane-ish target
        c=Y+((c-Y)*nn).sum(1)[:,None]*nn*.8+(c-Y)*.2
        w=w0*np.clip((n*nn).sum(1),0,1)**2*(np.linalg.norm(samp[i]-Y,axis=1)<(80 if it<5 else 40))
        w[gen(Y)]=0
        wl=np.zeros(NB);wl[lm]=30 if it<8 else 12
        t=c-X;t[lm]=(lt-X[lm]);ww=w.copy();ww[lm]=wl[lm]
        M=al*al*(L.T@(sp.diags(fs)@L))*20+al*.02*(L.T+L)*.5+sp.diags(ww+1e-5)
        s=sl.splu(M.tocsc());u=np.stack([s.solve(ww*t[:,k]) for k in range(3)],1)
        Y=X+u;r_=np.linalg.norm(samp[tr.query(np.c_[Y,vn(Y,FB)*25.])[1]]-Y,axis=1)[w0>0];print(it,al,'med %.2f p95 %.2f'%(np.median(r_),np.percentile(r_,95)))
    fn0=np.cross(X[FB[:,1]]-X[FB[:,0]],X[FB[:,2]]-X[FB[:,0]]);fn1=np.cross(Y[FB[:,1]]-Y[FB[:,0]],Y[FB[:,2]]-Y[FB[:,0]]);print('flips',((fn0*fn1).sum(1)<0).sum())
    d['Y']=Y;pickle.dump(d,open(H+'fit1.pkl','wb'))
    P=lambda v,f,a:render(v,f,a,[0,-80,815],1720,380,820)
    save([[P(AV,AF,0),P(Y,FB,0),P(AV,AF,90),P(Y,FB,90),P(AV,AF,180),P(Y,FB,180)]],H+'n0.png')
    Q=lambda v,f,a:render(v,f,a,[0,-100,1525],280,420,420)
    save([[Q(AV,AF,a) for a in(0,45,90)],[Q(Y,FB,a) for a in(0,45,90)]],H+'n1.png')
