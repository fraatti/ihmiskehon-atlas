# bonus: the fitted model surface itself as a finer skin (atlas skin has only ~250 vertices in the face)
import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import pickle,numpy as np,trimesh
from mh import FB; from r import *; from wr import fields,norwood
H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/';d=pickle.load(open(H+'fit2.pkl','rb'));Y,D,vis=d['Y'],d['D'],d['vis'];S,O=pickle.load(open(H+'skin.pkl','rb'))
WR,WD=fields(d);hs=S['FMA70751'][0]
F=FB[vis[FB].max(1)>0]
def loop(V,F):
    "one Loop step on attribute columns V"
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,iv,ct=np.unique(E,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel();n=len(V)
    op=np.concatenate([F[:,2],F[:,0],F[:,1]]);so=np.zeros((len(u),V.shape[1]));np.add.at(so,iv,V[op])
    e=np.where((ct==2)[:,None],.375*(V[u[:,0]]+V[u[:,1]])+.125*so,.5*(V[u[:,0]]+V[u[:,1]]))
    b=ct!=2;bv=np.zeros(n,bool);bv[u[b].ravel()]=1
    k=np.zeros(n);sm=np.zeros_like(V)
    for a,c in((0,1),(1,0)): np.add.at(k,u[:,a],1);np.add.at(sm,u[:,a],V[u[:,c]])
    kk=np.maximum(k,1);be=np.where(k==3,3/16,3/(8*kk));v=V*(1-kk*be)[:,None]+sm*be[:,None];v[bv|(k==0)]=V[bv|(k==0)]
    m=len(F);e0,e1,e2=n+iv[:m],n+iv[m:2*m],n+iv[2*m:]
    return np.concatenate([v,e]),np.concatenate([np.stack([F[:,0],e0,e2],1),np.stack([F[:,1],e1,e0],1),np.stack([F[:,2],e2,e1],1),np.stack([e0,e1,e2],1)])
A,G=loop(np.c_[Y,Y+D,WR,WD],F)
us=np.unique(G);r_=-np.ones(len(A),int);r_[us]=np.arange(len(us));A=A[us];G=r_[G]
V,U=A[:,:3],A[:,3:6]-A[:,:3];wd=A[:,7:10];n=vn(V,G);wd-=(wd*n).sum(1)[:,None]*n;wd/=np.linalg.norm(wd,axis=1,keepdims=True)+1e-9;nw=norwood(V,hs,True)
np.savez_compressed(H+'iho_tarkka.npz',v=V.astype(np.float32),f=G.astype(np.int32),disp=U.astype(np.float32),wr=np.clip(A[:,6],0,1).astype(np.float32),wdir=wd.astype(np.float32),norw=nw.astype(np.float32))
print('hi',len(V),len(G),'head verts',(V[:,2]>1420).sum())
parts=pickle.load(open(H+'../parts.pkl','rb'));ey=[p for p in parts[0] if parts[1][p[0]][0] in('Kovakalvo (silmä)','Värikalvo')]
def scene(t,hair=0):
    L=[(V+t*U,G,(.86,.74,.66))]+[(np.asarray(p[1],float),np.asarray(p[2]),(.95,.95,.93) if 'Kova' in parts[1][p[0]][0] else(.3,.25,.2)) for p in ey]
    Z=np.load(H+'ika.npz');ks=['FMA71098']
    for k in ks: L.append((S[k][0]+t*Z['disp_'+k],S[k][1],(.35,.3,.27) if t==0 else(.7,.68,.66)))
    k=0;a=[];b=[];c=[]
    for v,f,q in L: a.append(v);b.append(f+k);c.append(np.tile(q,(len(v),1)));k+=len(v)
    return np.concatenate(a),np.concatenate(b),np.concatenate(c)
rows=[]
for t in(0,1):
    a,b,c=scene(t);rows.append([render(a,b,q,[0,-100,1525],260,520,520,col=c) for q in(0,40,90)])
save(rows,H+'h1.png')
P=lambda v:[render(v,G,a,[0,-80,815],1720,380,820) for a in(0,90,180)];save([P(V)+P(V+U)],H+'h0.png')
from matplotlib import pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(21,9))
for a,(i,s,hw,c0,z0,sg) in zip(ax,((0,1,1,0,1515,None),(1,0,1,-110,1515,1),(0,1,-1,250,770,None))):
    k=(n[:,s]*(-1 if (s==1 and hw==1) else 1)>.15)&(abs(V[:,i]-c0)<110)&(abs(V[:,2]-z0)<115)
    k&=vis_ if 0 else True
    a.quiver(V[k,i],V[k,2],wd[k,i],wd[k,2],np.clip(A[k,6],0,1),cmap='viridis',headwidth=0,headlength=0,headaxislength=0,pivot='mid',scale=70,width=.0012);a.set_aspect('equal')
plt.tight_layout();plt.savefig(H+'h2.png',dpi=65)
