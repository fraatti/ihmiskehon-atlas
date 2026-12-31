"""Keeps the evened-out surface only where it neither folds nor lets go of a bone: python3 sekoita.py <work folder> <unfolded points> <evened-out points> <to> [output of naapurit.mjs]
Each point lies between the two shapes; the share of the evened-out one goes down round each fold and sharp edge, wider each time."""
import json,re,sys,numpy as np
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from mitta import *
from scipy.sparse import coo_matrix,diags
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
W=sys.argv[1]+'/';M=json.load(open(W+'osat.json'));D={m['id']:m for m in M};rd=lambda f:np.fromfile(W+f).reshape(-1,3);A,B=rd(sys.argv[2]),rd(sys.argv[3]);T=np.fromfile(W+'t','<u4').reshape(-1,3).astype(int);cut=lambda m:slice(m['v0'],m['v0']+m['v'])
loose={}
if len(sys.argv)>5:
    for a,_,b in re.findall(r'^  (\w+)\|([ak])\|(\w+)\|1: lihas irti',open(sys.argv[5]).read(),re.M): loose.setdefault(b,set()).add(a)
    for a,b in re.findall(r'\((\w+)\|(\w+)\): kosketti',open(sys.argv[5]).read()): loose.setdefault(a,set()).add(b); loose.setdefault(b,set()).add(a)
BACK=set(sys.argv[6].split(',')) if len(sys.argv)>6 else set() # goes back wholly
def one(i):
    m=D[i];a,b=A[cut(m)],B[cut(m)];k,back,f=weld(a,T[m['f0']:m['f0']+m['f']]);a,b=a[k],b[k];n=len(a);E=edges(f);e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);S=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();S.data[:]=1;L=diags(1/np.maximum(np.asarray(S.sum(1)).ravel(),1))@S
    w=np.ones(n)*(i not in BACK)
    for o in loose.get(i,()):
        d=cKDTree(A[cut(D[o])]).query(a)[0];d-=min(d.min(),6);w=np.minimum(w,np.clip((d-3)/9,0,1))
    fa=folds(a,f)[0];sa=sharp(a,f,E)[0];w0=w.copy();x=b
    for r in range(60):
        x=a+(b-a)*w[:,None];nf,bf=folds(x,f);rr,es=sharp(x,f,E)
        if nf<=fa and rr<=max(sa+4,40): break
        bad=np.concatenate([np.unique(q).astype(int) for q,on in((bf,nf>fa),(es,rr>max(sa+4,40))) if on and len(q)]);h=cKDTree(x[bad]).query(x)[0];w=w*(1-.6*np.exp(-(h/(4+r*.15))**2))
        for _ in range(3): w=np.minimum(w,.5*w+.5*(L@w))
    return i,x[back],f"{m['n']} {m['e']} taitteet {fa} -> {folds(b,f)[0]} -> {nf}, särmä {sa:.0f} -> {sharp(b,f,E)[0]:.0f} -> {rr:.0f}, osuus silotetusta {w.mean():.2f}, kierroksia {r}"
if __name__=='__main__':
    X=B.copy();ids=[m['id'] for m in M if m['s']=='muscle' and np.abs(A[cut(m)]-B[cut(m)]).max()>.02]
    with ProcessPoolExecutor(4) as p:
        for i,x,s in p.map(one,ids): X[cut(D[i])]=x;print(s)
    X.tofile(W+sys.argv[4])
