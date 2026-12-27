# Growth in linear elasticity on the 10 mm grid. A cell of a muscle swells across its surface, a cell of free space in the belly swells every way; bone stays, organs are stiff. -> mh/kasvu.npz (displacement at the nodes)
import igl
from geo import *
from scipy.spatial import cKDTree
import re,sys
z=np.load('mh/vox10.npz');L=z['L'];O=z['O'];h=float(z['h']);N=np.array(L.shape);n=N+1
# volume ratio of steroid users to recreationally active men, Fuchs 2026 table
CON=dict(quad=2364,ham=903,add=1189,pec=458,lat=492,es=782,trap=275,delt=514,bi=269,tri=538);USE=dict(quad=3829,ham=1418,add=1809,pec=1029,lat=1203,es=1262,trap=530,delt=959,bi=541,tri=1113);NAT=dict(quad=3069,ham=1184,add=1511,pec=832,lat=899,es=979,trap=383,delt=747,bi=442,tri=896)
RX=dict(quad='vastus|rectus femoris',ham='semitendinosus|semimembranosus|biceps femoris',add='adductor (longus|brevis|magnus|minimus)|gracilis',pec='pectoralis major',lat='latissimus|teres major',es='iliocostalis|longissimus',trap='trapezius',delt='deltoid',bi='biceps brachii',tri='triceps brachii')
def ratio(p):
    e=p['en'] or '';
    for k,r in RX.items():
        if re.search(r,e): return USE[k]/CON[k],k
    c=part(p)[0].mean(0)
    if re.search('glute|tensor fasc|piriform|obturator|gemell|quadratus fem|sartor|pectine|psoas|iliacus',e): return 1.57,'lonkka'       # as the thigh muscles
    if re.search('gastroc|soleus|tibialis|perone|fibular|popliteus|plantaris',e) and c[2]>60 or 60<c[2]<460: return 1.35,'saari'
    if re.search('brachialis|coracobrach|anconeus',e): return 2.0,'olkavarsi'
    if abs(c[0])>150 and 830<c[2]<1080: return 1.6,'kyynarvarsi'
    if re.search('supraspin|infraspin|subscap|teres minor|rhomb|serratus ant|pectoralis minor|levator scap',e): return 1.6,'lapa'
    if re.search('sternocleid|splenius|semispin|scalen',e): return 1.5,'kaula'
    if re.search('multifid|spinalis|rotator|quadratus lumb|intertrans|interspin',e): return 1.6,'selka'
    if re.search('rectus abd|oblique|transvers.* abd',e) and c[2]<1300: return 1.35,'vatsa'
    return 1.,'ei'
U={};Rk={}
for k,p in enumerate(P):
    if p['s']=='muscle': Rk[k],g=ratio(p);U.setdefault(g,[0,Rk[k],set()]);U[g][0]+=(L==100+k).sum()*h**3/1e6;U[g][2].add(re.sub('left |right ','',p['en'] or '?'))
for g,(v,r,s) in U.items(): print(g,round(v,2),round(r,2),list(s)[:12] if g=='ei' else len(s))
tot=sum(v for v,_,_ in U.values());big=sum(v*r for v,r,_ in U.values());print('muscle litres',tot,'mean ratio',big/tot)
if len(sys.argv)>1 and sys.argv[1]=='lista': sys.exit()
el=np.argwhere(L>0);lab=L[tuple(el.T)];cen=O+h*(el+.5)
nid=lambda a:(a[:,0]*n[1]+a[:,1])*n[2]+a[:,2]
co=np.array([(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]);con=np.stack([nid(el+c) for c in co],1)
# element matrices of a cube, 2x2x2 Gauss
nu=.36;lam=nu/((1+nu)*(1-2*nu));mu=1/(2*(1+nu));C=np.zeros((6,6));C[:3,:3]=lam;C[range(3),range(3)]+=2*mu;C[range(3,6),range(3,6)]=mu
def B(x):
    d=np.zeros((8,3))
    for a,c in enumerate(co):
        s=[(x[q] if c[q] else 1-x[q]) for q in range(3)];g=[(1 if c[q] else -1) for q in range(3)]
        d[a]=[g[0]*s[1]*s[2]/h,s[0]*g[1]*s[2]/h,s[0]*s[1]*g[2]/h]
    b=np.zeros((6,24))
    for a in range(8): x_,y_,z_=d[a];b[:,3*a:3*a+3]=[[x_,0,0],[0,y_,0],[0,0,z_],[y_,x_,0],[0,z_,y_],[z_,0,x_]]
    return b
gp=[.5-.5/3**.5,.5+.5/3**.5];BG=[B((a,b,c)) for a in gp for b in gp for c in gp];w=h**3/8;Ke=sum(b.T@C@b for b in BG)*w;Fe=sum(b.T for b in BG)@C*w   # 24x6
E=np.full(len(el),.25);E[lab==5]=.12;E[lab==3]=12;E[lab==4]=.15;E[lab>=100]=1.;E[lab==2]=60
def solve(eps,fixed,it=900):
    f=np.zeros((n.prod(),3));fe=(E[:,None]*(eps@Fe.T)).reshape(-1,8,3)
    for a in range(8): np.add.at(f,con[:,a],fe[:,a])
    dg=np.zeros((n.prod(),3))
    for a in range(8): np.add.at(dg,con[:,a],E[:,None]*np.diag(Ke)[3*a:3*a+3])
    free=(dg>0)&~fixed[:,None];M=np.where(free,1/np.maximum(dg,1e-12),0);cf=con.ravel()
    def A(x):
        y=((x[con].reshape(-1,24)@Ke)*E[:,None]).reshape(-1,3);return np.stack([np.bincount(cf,y[:,q],n.prod()) for q in range(3)],1)*free
    x=np.zeros_like(f);r=f*free;z_=M*r;p=z_.copy();rz=(r*z_).sum();r0=rz
    for i in range(it):
        q=A(p);al=rz/(p*q).sum();x+=al*p;r-=al*q;z_=M*r;rn=(r*z_).sum();p=z_+rn/rz*p;rz=rn
        if rz<1e-9*r0: break
    print('cg',i,rz/r0);return x
bone=np.zeros(n.prod(),bool);bone[con[lab==2].ravel()]=True
# across the nearest surface of the muscle
eps=np.zeros((len(el),6))
for k,r in Rk.items():
    i=np.where(lab==100+k)[0]
    if r==1 or not len(i): continue
    p=P[k];v=part(p)[0];nv=NRM[p['v0']:p['v0']+p['v']];q,j=cKDTree(v).query(cen[i],k=6);m=np.einsum('ija,ijb->ab' if 0 else 'ija,ijb->iab',nv[j],nv[j]);m/=np.trace(m,axis1=1,axis2=2)[:,None,None]+1e-9
    e=(r-1)*m;eps[i]=np.stack([e[:,0,0],e[:,1,1],e[:,2,2],2*e[:,0,1],2*e[:,1,2],2*e[:,0,2]],1)
# soften the cell steps of the growth inside the muscles
from scipy.ndimage import gaussian_filter
g3=np.zeros((*N,6));g3[tuple(el.T)]=eps;ms=np.zeros(N);ms[tuple(el.T)]=(lab>=100);den=gaussian_filter(ms,.9);g3=np.stack([gaussian_filter(g3[...,q],.9)/np.maximum(den,1e-3) for q in range(6)],-1);eps=g3[tuple(el.T)]*(lab>=100)[:,None]
uM=solve(eps,bone)
# the belly pushes the wall forward and to the sides: the back and its muscles hold, the ribs give way as stiff bone but are not nailed down
rib=np.zeros(len(el),bool)
for p in P:
    if re.search('rib$|costal cart|sternum|xiph|manubr',p['en'] or ''):
        v=part(p)[0];q,_=cKDTree(v).query(cen,distance_upper_bound=9);rib|=np.isfinite(q)
rib&=(lab==2);print('rib cells',rib.sum());bone=np.zeros(n.prod(),bool);bone[con[(lab==2)&~rib].ravel()]=True
E[(lab!=5)&(lab!=3)&(cen[:,1]>-75)&(cen[:,2]>880)&(cen[:,2]<1150)&(abs(cen[:,0])<150)]=40;E[rib]=8
wz=np.clip((cen[:,2]-860)/70,0,1);
e2=np.zeros((len(el),6));e2[lab==5,:3]=1/3.;e2*=wz[:,None];uV=solve(e2,bone)
np.savez('mh/kasvu.npz',M=uM.reshape(*n,3),V=uV.reshape(*n,3),used=np.isin(np.arange(n.prod()),con).reshape(n),O=O,h=h)
for q in(uM,uV): print('max',np.linalg.norm(q,axis=1).max())
