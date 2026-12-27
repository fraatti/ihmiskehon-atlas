# 4: the pose for flesh: dual quaternion blending with the harmonic weights
from lib import *;import asento,pickle,contextlib,io;from asento import R,H,ap;from scipy import ndimage as nd;from scipy.spatial import cKDTree
Z=np.load(S+'as/w2.npz');ZW,occ,arm,o,h,N=Z['w'],Z['occ'],Z['arm'],Z['o'],float(Z['h']),[str(x) for x in Z['N']];zz=o[2]+h*np.arange(occ.shape[2]);ZA=1350.
UU=np.load(S+'as/u.npz');_i=nd.distance_transform_edt(~UU['occ'],return_distances=False,return_indices=True);U=nd.gaussian_filter(UU['u'][tuple(_i)],1.);UO,UH=UU['o'],float(UU['h']);below=np.zeros(occ.shape,bool);below[:,:,zz<ZA]=True
LEG=Z['leg'];belowL=np.zeros(occ.shape,bool);belowL[:,:,zz<700]=True;_u=np.load(S+'as/u2.npz');U2=_u['u']
def field(side):
    m=occ&(~below|(arm==(side==1)))&(~belowL|(side<2)|(LEG==(side==3)));i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True).astype(np.int32);return i
FI_={s:field(s) for s in range(4)}
def side(q):
    a=(nd.map_coordinates(U,((q-UO)/UH).T,order=1,mode='nearest')>.5)&(q[:,2]<ZA);l=nd.map_coordinates(U2,((q-o)/h).T,order=1,mode='nearest')>.5;return np.where(a,1,np.where(q[:,2]<700,2+l,0))
def weights(q,sd=None):
    sd=side(q) if sd is None else np.broadcast_to(sd,len(q));out=np.zeros((len(q),len(N)),np.float32);x=np.clip((q-o)/h,0,np.array(occ.shape)-1.001);b=x.astype(int);f=x-b
    for s in range(4):
        m=sd==s
        if not m.any():continue
        I=FI_[s];B,Fm=b[m],f[m];a=np.zeros((m.sum(),len(N)),np.float32)
        for c in np.ndindex(2,2,2):
            k=B+np.array(c);wt=np.prod(np.where(np.array(c),Fm,1-Fm),1);j=I[:,k[:,0],k[:,1],k[:,2]];a+=wt[:,None]*ZW[j[0],j[1],j[2]]
        out[m]=a
    l=out.sum(1);out[l<1e-3,0]=1;return out/out.sum(1,keepdims=True)
def dq(M): # rigid 4x4 -> dual quaternion (x y z w)
    r=R.from_matrix(M[:3,:3]).as_quat();t=np.r_[M[:3,3],0];return r,.5*qm(t,r)
def qm(a,b):
    ax,ay,az,aw=np.moveaxis(np.asarray(a),-1,0);bx,by,bz,bw=np.moveaxis(np.asarray(b),-1,0);return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
PAR={'clav':'body','scap':'clav','hum':'scap','ulna':'hum','rad':'ulna','hand':'rad','leg':'body','foot':'leg'}
def quats(G):
    D={'body':dq(np.eye(4))}
    for s in'RL':
        for k in('clav','scap','hum','ulna','rad','hand','leg','foot'):
            r,d=dq(G[k+s]);p=PAR[k];p=D[p if p=='body' else p+s][0];D[k+s]=(r,d) if r@p>=0 else (-r,-d)
    return np.stack([D[n][0] for n in N]),np.stack([D[n][1] for n in N])
def bend(q,w,Q,nr=None):
    r,d=w@Q[0],w@Q[1];l=np.linalg.norm(r,axis=1,keepdims=True);r,d=r/l,d/l;rot=lambda v:v+2*np.cross(r[:,:3],np.cross(r[:,:3],v)+r[:,3:]*v);c=r*np.array([-1,-1,-1,1]);t=2*qm(d,c)[:,:3];x=rot(q)+t;return x if nr is None else (x,rot(nr))
def level(G,sk,ws,J): # soles flat on the floor: the plane through the lowest points of heel and ball
    for s in'RL':
        k=N.index('foot'+s);q=sk[ws[:,k]>.97];an=ap(G['leg'+s],J[s]);tot=np.zeros(2)
        x=ap(G['foot'+s],q);y=x[:,1];L=np.ptp(y);sg=1 if s=='L' else -1;heel=y>y.max()-.22*L;ball=(y<y.min()+.42*L)&(y>y.min()+.22*L);cx=np.median(x[ball,0]);med=ball&((x[:,0]-cx)*sg<0);la=ball&((x[:,0]-cx)*sg>0)
        for it in range(40):
            x=ap(G['foot'+s],q);c=[x[m][np.argsort(x[m,2])[:15]].mean(0) for m in(heel,med,la)];n=np.cross(c[1]-c[0],c[2]-c[0]);n/=np.linalg.norm(n);n*=np.sign(n[2]);a,b=n[1],-n[0] # turn this normal upright
            v=np.array([a,b,0]);l=np.linalg.norm(v);v*=min(1,.05/max(l,1e-9))*.6;tot+=v[:2];G['foot'+s]=H(R.from_rotvec(v).as_matrix(),an)@G['foot'+s]
            if l<.002:break
        print('jalka',s,'kanta/sisä/ulko z',[float(r[2].round(1)) for r in c],'kierrot °',np.degrees(tot).round(1),'askelia',it)
    return G
def joints():
    B=asento.B;c=asento.ct;return {s[0].upper():c(B[f'{s} talus'],B[f'{s} tibia'],60) for s in('right','left')}
def make(abd,sk=None,ws=None):
    with contextlib.redirect_stdout(io.StringIO()):G,own=asento.pose(abd)
    if sk is not None:G=level(G,sk,ws,joints())
    return G,own
