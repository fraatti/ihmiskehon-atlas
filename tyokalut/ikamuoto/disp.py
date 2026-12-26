import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import pickle,json,numpy as np,trimesh,scipy.sparse.csgraph,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree,ConvexHull
from scipy.optimize import least_squares
from mh import FB; from r import *; from nr import lap
H='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/';d=pickle.load(open(H+'fit1.pkl','rb'))
X,Xo,Y,yb,ob,A,vis=(d[k] for k in('X','Xo','Y','yb','ob','A','vis'));NB=len(X)
rg={g['n']:np.array(g['j'][0]['p'] if g['j'] else [0,0,0.]) for g in json.load(open(H+'../rig.json'))['groups']}
def nrot(a,b,v):
    c=np.cross(a,b);dd=np.clip((a*b).sum(1),-.5,1)[:,None];return v+np.cross(c,v)+np.cross(c,np.cross(c,v))/(1+dd)
D=nrot(vn(X,FB),vn(Y,FB),Xo-X)
dm,mi=cKDTree(yb).query(yb*[-1,1,1]);print('mirror err',dm.max())
sym=lambda a:(a+a[mi]*[-1,1,1])/2
D=sym(D);Ys=sym(Y)
L,E=lap(yb,FB,NB);W=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NB,NB)).tocsr();W=sp.diags(1/np.asarray(W.sum(1)).ravel())@W
def smooth(a,n,w=1.):
    w=np.asarray(w)
    if w.ndim: w=w[:,None]
    for _ in range(n): a=a+w*.5*(W@a-a)
    return a
np.set_printoptions(suppress=True,precision=2)
fz=np.clip((Y[:,2]-1395)/30,0,1)  # face/neck mask : keep detail
# body: posture differences left over in the trunk -> remove; smooth the body field
D=smooth(D,12,1-fz)
def girth(V,F,c,ax,rad):
    m=trimesh.Trimesh(V,F,process=False);sg=trimesh.intersections.mesh_plane(m,ax,c)
    u=np.cross(ax,[0,1,0.]);u/=np.linalg.norm(u);w=np.cross(ax,u)
    P=sg.reshape(-1,3);K=np.round(P*50).astype(int);_,iv=np.unique(K,axis=0,return_inverse=True);iv=iv.ravel();e=iv.reshape(-1,2)
    nc,lb=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(iv.max()+1,)*2),directed=False);lb=lb[iv]
    best=None
    for q in range(nc):
        p=np.stack([(P[lb==q]-c)@u,(P[lb==q]-c)@w],1)
        if len(p)<16: continue
        ce=np.linalg.norm((p.max(0)+p.min(0))/2);h=ConvexHull(p)
        if h.area<rad: continue
        if best is None or ce<best[0]: best=(ce,h.area,p.mean(0)@np.stack([u,w])+c)
    return best[1:]
def hullc(V,c,ax,rad): return girth(V,FB,c,ax,rad)
PLACE={}
for s,Sx in((1,'L'),):
    hu,el=rg['hum'+Sx],(rg['ulna'+Sx]+rg['rad'+Sx])/2;wr=rg['hand'+Sx];hp,kn,an=rg['thigh'+Sx],rg['shin'+Sx],rg['foot'+Sx]
    PLACE.update(arm=(hu,el,.5,75),fore=(el,wr,.25,75),wrist=(el,wr,.97,55),thigh=(hp,kn,.42,110),calf=(kn,an,.33,90),ankle=(kn,an,.9,70))
def meas(V):
    o={}
    for n,(a,b,t,rd) in PLACE.items(): o[n]=girth(V,FB,a+(b-a)*t,(b-a)/np.linalg.norm(b-a),rd)[0]
    tr=V.copy()
    for n,z in(('chest',1230),('underchest',1150),('waist',985),('hip',850)):
        o[n]=girth(V,FB,np.array([0,-90,float(z)]),np.array([0,0,1.]),{'chest':185,'underchest':185,'waist':185,'hip':200}[n])[0]
    o['neck']=girth(V,FB,np.array([0,-80,1415.]),np.array([0,.0,1.]),100)[0]
    return o
if __name__=='__main__':
    a=meas(Y);b=meas(Y+D);print({k:(round(a[k]),round(b[k]/a[k],3)) for k in a})
    n=vn(Y,FB);dn=(D*n).sum(1);print('max',np.linalg.norm(D,axis=1).max(),'median',np.median(np.linalg.norm(D,axis=1)))
    P=lambda v,f,a:render(v,f,a,[0,-80,815],1720,380,820)
    save([[P(Y,FB,0),P(Y+D,FB,0),P(Y,FB,90),P(Y+D,FB,90),P(Y,FB,180),P(Y+D,FB,180)]],H+'p0.png')
    Q=lambda v,f,a:render(v,f,a,[0,-100,1525],280,420,420)
    save([[Q(Y,FB,a) for a in(0,45,90)],[Q(Y+D,FB,a) for a in(0,45,90)]],H+'p1.png')
