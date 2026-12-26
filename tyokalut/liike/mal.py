# batched port of site/liike.js Body.fk
import json,numpy as np
from moc import S
J=json.load(open(S+'site/data/luusto.json')); G=J['groups']; IX={g['n']:i for i,g in enumerate(G)}; D=np.pi/180
MID=['sFE','sLB','sAR','hN','hY','hT']
LIM=dict(aE=(1,145),aP=(-11,108),aR=(-80,57),eF=(0,130),pS=(-88,80),wF=(-45,45),wD=(-10,25),hF=(-30,115),hA=(-45,28),hR=(-40,40),kF=(-2,120),nF=(-40,30),tF=(-30,30),sFE=(-75,25),sLB=(-30,30),sAR=(-20,20),hN=(-45,45),hY=(-75,75),hT=(-35,35))
import os
if os.environ.get('OLKA'): LIM['aP']=(-70,108)
DOFS=['h'+a+s for s in'LR' for a in('F','A','R')]
DOFS=[k+s for s in 'LR' for k in('hF','hA','hR','kF','nF')]+['sFE','sLB','sAR','hN','hY','hT']+[k+s for s in 'LR' for k in('aE','aP','aR','eF','pS','wF','wD')]
DI={k:i for i,k in enumerate(DOFS)}; base=lambda k:k if k in MID else k[:-1]
LO=np.array([LIM[base(k)][0] for k in DOFS])*D; HI=np.array([LIM[base(k)][1] for k in DOFS])*D
REST=np.array([J['rest'].get(base(k),0) for k in DOFS])
NEED=[IX[n] for n in['pelvis','L5','L4','L3','L2','L1','chest','neck','head']+[a+s for s in'LR' for a in('clav','scap','hum','ulna','rad','hand','thigh','shin','foot')]]; NEED.sort()
def poly(c,x):
    v=0*x
    for a in reversed(c): v=v*x+a
    return v
JN={i:[(j['t'],DI[j['d']],np.array(j['a'],float),np.array(j.get('p') or [0,0,0],float),j['c'],poly(j['c'],np.array(J['rest'].get(base(j['d']),0))),) for j in G[i]['j'] if j['d'] in DI] for i in NEED}
def rod(a,th):
    x,y,z=a;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);aa=np.outer(a,a)
    c,s=np.cos(th)[...,None,None],np.sin(th)[...,None,None]; return c*np.eye(3)+s*K+(1-c)*aa
def expm(w):
    th=np.linalg.norm(w,axis=-1); n=w/np.maximum(th,1e-12)[...,None]; x,y,z=n[...,0],n[...,1],n[...,2];o=0*x
    K=np.stack([o,-z,y,z,o,-x,-y,x,o],-1).reshape(w.shape[:-1]+(3,3)); c,s=np.cos(th)[...,None,None],np.sin(th)[...,None,None]
    return np.eye(3)+s*K+(1-c)*(K@K)
def logm(R):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R).as_rotvec()
def fk(q,R0,t0,only=None):
    # q (...,nd), R0 (...,3,3), t0 (...,3) -> dict group-> (R,t)
    o={}
    for i in (NEED if only is None else only):
        p=G[i]['p']; R,t=(R0,t0) if p<0 else o[p]
        for ty,d,a,pt,c,z in JN[i]:
            v=poly(c,q[...,d])-z
            if ty=='t': t=t+(R@a)*v[...,None]
            else:
                r=rod(a,v); t=t+(R@pt[:,None])[...,0]-(R@(r@pt)[...,None])[...,0]; R=R@r
        o[i]=(R,t)
    return o
def pt(o,g,p): R,t=o[IX[g]]; return R@np.asarray(p,float)+t
m=lambda p:np.array([-p[0],p[1],p[2]],float)
JP=dict(hip=[79,-94,817],knee=[76,-71,425],ankle=[82,-62,51],toe=[95,-176,11],sho=[163,-72,1325],elb=[211,-67,1052],wri=[246,-115,815],mcp=[268,-135,732],ix=[286,-136,731],pk=[230,-138,744],tip=[277,-185,652])
JP={k:{'L':np.array(v,float),'R':m(v)} for k,v in JP.items()}
SOLE={'L':np.array([[78,-18,-3],[70,-165,-1],[95,-150,-1.]])}; SOLE['R']=SOLE['L']*[-1,1,1]
