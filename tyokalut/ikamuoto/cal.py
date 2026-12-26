import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
from disp import *
TG={'arm':.885,'thigh':.840,'calf':.890,'waist':1.059,'hip':.968}   # set so that the ATLAS skin (after clamping) meets NHANES men 25-34 -> 80+: .89 .853 .910 1.055 .978
n=vn(Y,FB);B=d['B'];Wb=d['W'];bi=lambda f:Wb[:,[j for j,b in enumerate(B) if f(b)]].sum(1)
NM=lambda *k:(lambda b:any(b.startswith(q) for q in k))
trunk=bi(NM('spine','neck','clavicle','shoulder01','breast','pelvis','root'))
# 1. residual posture in the trunk (thoracic kyphosis comes from the rig): remove the slice shift of the back midline
def slice_shift(z,sel,q=9.):
    zz=np.arange(860,1470,10.);o=np.zeros((len(zz),))
    for i,h in enumerate(zz):
        w=np.exp(-((Y[:,2]-h)/q)**2)*sel;o[i]=(w*D[:,1]).sum()/(w.sum()+1e-9)
    return zz,o
bm=(abs(Y[:,0])<70)&(n[:,1]>.6)&(trunk>.6);zz,sh=slice_shift(0,bm.astype(float),14)
nk=(abs(Y[:,0])<75)&(Y[:,2]>1385)&(Y[:,2]<1470)&(bi(NM('neck'))>.3);_,s2=slice_shift(0,nk.astype(float),12)
tk=(trunk>.7).astype(float);_,s3=slice_shift(0,tk,12);t=np.clip((zz-1040)/100,0,1);sh=sh*(1-t)+s3*t;t=np.clip((zz-1370)/40,0,1);sh=sh*(1-t)+s2*t;sh*=np.clip((zz-900)/80,0,1)*np.clip((1470-zz)/30,0,1);sh=np.convolve(np.pad(sh,3,'edge'),np.ones(7)/7,'valid')
print('posture shift y',dict(zip(zz[::6].astype(int),sh[::6].round(1))))
D[:,1]-=np.interp(Y[:,2],zz,sh)*np.clip(trunk,0,1)
# shoulders: skeleton keeps its place -> no net shift of the deltoid cap
hu=rg['humL']
for s in(1,-1):
    c=hu*[s,1,1];w=np.exp(-(np.linalg.norm(Y-c,axis=1)/75)**2);w[Y[:,0]*s<60]=0
    m=(w[:,None]*D).sum(0)/w.sum();print('shoulder shift',m);D-=w[:,None]*m
D=smooth(D,3,1-fz)
# 2. girths
rad={}
def limb(a,b,sel,tn,pn):
    ax=(b-a);l=np.linalg.norm(ax);ax=ax/l;t=(Y-a)@ax/l
    ts=np.linspace(-.02,1.05,24);C=[]
    for q in ts:
        w=np.exp(-((t-q)/.03)**2)*sel;C.append((w[:,None]*(Y+D)).sum(0)/(w.sum()+1e-9))
    C=np.stack([np.interp(t,ts,np.array(C)[:,k]) for k in range(3)],1);p=np.interp(t,tn,pn)*sel
    r_=(Y+D)-C;r_-=(r_@ax)[:,None]*ax;return p[:,None]*r_
lb={s:{'arm':bi(lambda b:b in('upperarm01.'+s,'upperarm02.'+s,'lowerarm01.'+s))+.8*bi(lambda b:b=='shoulder01.'+s),'leg':bi(lambda b:b in('upperleg01.'+s,'upperleg02.'+s,'lowerleg01.'+s,'lowerleg02.'+s)),'sh':0} for s in 'LR'}
def centre(a,b,sel,g):   # keep the segment on its bone: remove the drift of the slice centres
    ax=(b-a);l=np.linalg.norm(ax);ax=ax/l;t=(Y-a)@ax/l;ts=np.linspace(-.02,1.02,22);C=[]
    for q in ts:
        w=np.exp(-((t-q)/.04)**2)*(sel>.5)*(sel);C.append((w[:,None]*D).sum(0)/(w.sum()+1e-9))
    C=np.stack([np.interp(t,ts,np.array(C)[:,k]) for k in range(3)],1);C-=(C@ax)[:,None]*ax;return -g*np.clip(sel,0,1)[:,None]*C
for s,q in(('L',1),('R',-1)):
    m=[q,1,1];h,e=rg['humL']*m,(rg['ulnaL']+rg['radL'])/2*m
    D=D+centre(h,e,lb[s]['arm'],1.)+centre(rg['thighL']*m,rg['shinL']*m,bi(lambda b:b in('upperleg01.'+s,'upperleg02.'+s)),.5)
bk=np.clip(n[:,1],0,1)*(trunk>.3)*np.clip((Y[:,2]-1060)/60,0,1)*np.clip((1400-Y[:,2])/60,0,1);D[:,1]-=.6*bk*np.maximum(D[:,1],0)   # rest of the kyphosis
def zones():
    Z={k:np.zeros_like(Y) for k in('arm','thigh','calf')}
    for s,q in(('L',1),('R',-1)):
        m=[q,1,1];h,e=rg['humL']*m,(rg['ulnaL']+rg['radL'])/2*m;hp,kn,an=(rg[k+'L']*m for k in('thigh','shin','foot'))
        Z['arm']+=limb(h,e,lb[s]['arm'],[-.3,-.05,.15,.3,.65,.9,1.05],[0,1.6,2.2,1.3,1,.35,0])
        Z['thigh']+=limb(hp,kn,lb[s]['leg'],[-.15,.0,.2,.6,.85,1.],[0,.35,.85,1,.45,.0])
        Z['calf']+=limb(kn,an,lb[s]['leg'],[0,.12,.25,.5,.8,1],[0,.55,1,.9,.3,0])
    # waist and hip act on the trunk
    zc=np.arange(780,1120,10.);co=[]
    tl=trunk+bi(NM('upperleg'))
    for h in zc:
        w=np.exp(-((Y[:,2]-h)/9)**2)*(tl>.5);co.append((w*(Y+D)[:,1]).sum()/w.sum())
    r_=(Y+D)-np.c_[np.zeros(NB),np.interp(Y[:,2],zc,co),Y[:,2]];tw=np.clip(tl,0,1)
    fr=np.clip(-n[:,1],0,1)**.7   # a man's extra waist sits mostly in front and on the flanks
    Z['waist']=r_*(tw*np.exp(-((Y[:,2]-985)/62)**2)*(.25+.95*fr+.35*abs(n[:,0])))[:,None]
    Z['hip']=r_*(tw*np.exp(-((Y[:,2]-840)/55)**2)*(.35+1.2*np.clip(n[:,1],0,1)))[:,None]
    return Z
Dg=np.zeros_like(D);K=dict.fromkeys(TG,0.);y0=meas(Y);Z=zones()
for it in range(14):
    D1=D+sum(K[k]*Z[k] for k in K);m=meas(Y+D1)
    for k in K: K[k]+=(TG[k]-m[k]/y0[k])*(1. if k in('arm','thigh','calf','hip') else 1.6)
D=D+sum(K[k]*Z[k] for k in K);m=meas(Y+D);print('gains',{k:round(v,3) for k,v in K.items()});print({k:(round(y0[k]),round(m[k]/y0[k],3)) for k in y0})
for q in(1,-1):   # deltoid cap: thins like the measured upper arm instead of the model's wider pose residue
    c=hu*[q,1,1]+np.array([q*18,-8,0]);w=np.exp(-(np.linalg.norm(Y-c,axis=1)/58)**4);D=D*(1-w[:,None])+w[:,None]*(-.11*42)*n
D=smooth(D,4,1-fz)
# 3. face: measured inter-landmark ratios, men 20-40 -> 61-83 y (Sci Rep 2022, PMC9759541, table 3)
def near(p):
    c=np.where(vis>5)[0];return int(c[np.linalg.norm((yb[c]-p)*[1,.3,1],axis=1).argmin()])
ps,pi=near([31,-141,805.8]),near([31,-141,797.6]);print('lids',yb[ps],yb[pi]);zy=near([68,-80,790])
P={'en':7796,'ex':6812,'ps':ps,'pi':pi,'al':11753,'ch':7129,'zy':zy};P.update({k+'r':mi[v] for k,v in list(P.items())});P.update(n=133,prn=294,sn=343,ls=5342,li=492,pg=5162)
R=[('ex','en',(25.66+25.81)/(29.14+29.46)),('en','enr',37.02/34.13),('ex','exr',88.15/91.47),('ps','pi',(9.30+9.22)/(9.76+9.69)),('n','prn',49.53/48.63),('al','alr',37.38/34.72),('prn','sn',23.16/19.99),('sn','ls',19.63/16.76),('n','sn',54.26/53.91),('prn','pg',71.81/71.44),('ch','chr',52.68/51.28),('ls','li',9.17/14.68),('n','pg',110.46/107.98),('pg','sn',56.75/55.89),('zy','zyr',119.31/118.37),('ex','n',(48.54+48.08)/(51.63+51.98))]
R+=[(a+'r' if a+'r' in P else a,b+'r' if b+'r' in P else b,q) for a,b,q in R if (a+'r' in P) and not b.endswith('r')]
ks=list(P);ix=np.array([P[k] for k in ks]);pos={k:i for i,k in enumerate(ks)}
def dist(U): return np.array([np.linalg.norm(U[pos[a]]-U[pos[b]]) for a,b,_ in R])
d0=dist(Y[ix]);tq=d0*np.array([r_[2] for r_ in R]);D0=D[ix]
print('face before',{a+'-'+b:(round(x,1),round(z/x,2),round(q,2)) for (a,b,q),x,z in zip(R,d0,dist(Y[ix]+D0)) if not a.endswith('r')})
f=lambda x:np.r_[(dist(Y[ix]+x.reshape(-1,3))-tq)*3,(x.reshape(-1,3)-D0).ravel()*.35]
s=least_squares(f,D0.ravel()).x.reshape(-1,3);dl=s-D0
hd=(Y[:,2]>1400);ear=(abs(yb[:,0])>66)&(yb[:,2]>750)&(yb[:,2]<812)&(yb[:,1]>-62)&(yb[:,1]<-25)
wl=np.zeros(NB);wl[ix]=40;tl=np.zeros((NB,3));tl[ix]=dl
M=sp.diags(wl+.004+5*(~hd))+3*(L.T@L);C=sl.splu(M.tocsc()).solve(wl[:,None]*tl);C=sym(C);D=D+C
print('face after',{a+'-'+b:(round(z/x,2),round(q,2)) for (a,b,q),x,z in zip(R,d0,dist(Y[ix]+D[ix])) if not a.endswith('r')},'max corr',np.linalg.norm(C,axis=1).max())
# 4. ear length: men 65 mm (20 y) -> 78 mm (>70 y) => x1.16 from age 30 (Niemitz 2007)
EAR=1+(78-65)/(76-20)*50/(65+(78-65)/(76-20)*10);print('ear',EAR)
ez=Y[ear][:,2];za=ez.max()-.25*np.ptp(ez);we=smooth(ear.astype(float),1)
De=np.zeros_like(D);De[:,2]=(EAR-1)*(Y[:,2]-za);loc=np.array([(D[(np.linalg.norm(Y-Y[ear&(Y[:,0]*s>0)].mean(0),axis=1)<45)&~ear]).mean(0) for s in(1,-1)])
De+=np.where(Y[:,:1]>0,loc[0],loc[1]);D=D*(1-we[:,None])+De*we[:,None]
D=sym(D)
E_=trimesh.Trimesh(Y,FB,process=False);
def flips(a,b,F):
    f0=np.cross(a[F[:,1]]-a[F[:,0]],a[F[:,2]]-a[F[:,0]]);f1=np.cross(b[F[:,1]]-b[F[:,0]],b[F[:,2]]-b[F[:,0]]);return (f0*f1).sum(1)<0
if __name__=='__main__':
    bad=flips(Y,Y+D,FB);print('flips',bad.sum(),'visible',(bad&(vis[FB].min(1)>8)).sum())
    print('disp max/med',np.linalg.norm(D[vis>5],axis=1).max(),np.median(np.linalg.norm(D[vis>5],axis=1)))
    d['D']=D;d['ear']=ear;d['vis']=vis;pickle.dump(d,open(H+'fit2.pkl','wb'))
    P=lambda v,f,a:render(v,f,a,[0,-80,815],1720,380,820)
    save([[P(Y,FB,0),P(Y+D,FB,0),P(Y,FB,90),P(Y+D,FB,90),P(Y,FB,180),P(Y+D,FB,180)]],H+'p0.png')
    Q=lambda v,f,a:render(v,f,a,[0,-100,1525],280,420,420)
    save([[Q(Y,FB,a) for a in(0,45,90)],[Q(Y+D,FB,a) for a in(0,45,90)]],H+'p1.png')
