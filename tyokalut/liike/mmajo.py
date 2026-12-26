import sys,pickle,json; from ajo import *
A=pickle.load(open('mmavg.pkl','rb')); MIR=[0,4,5,6,1,2,3,7,8,9,10,14,15,16,11,12,13]
def cyc(n,half=False,sym=True,h=3):
    """symmetrised, harmonically smoothed mean cycle on 30 fps"""
    J,d,*_=A[n]; K=len(J); J=J-J[:,:1]
    if sym:
        X=J[:,MIR]*[-1,1,1]; X=np.roll(X,K//2,0) if half else X; J=(J+X)/2
    N=int(round(d)); f=np.fft.rfft(J,axis=0); f[h+1:]=0; n_=np.zeros((N//2+1,)+f.shape[1:],complex); n_[:h+1]=f[:h+1]; J=np.fft.irfft(n_*N/K,N,axis=0); return J,N
def rep3(T,N):
    if 't' not in T:
        lg={s:(T['pel']@(JP['hip'][s]-HIPC))+T['thigh'+s]*np.linalg.norm(JP['knee'][s]-JP['hip'][s])+T['shin'+s]*np.linalg.norm(JP['ankle'][s]-JP['knee'][s]) for s in'LR'}
        z=51-np.minimum(lg['L'][:,2],lg['R'][:,2]); T=dict(T); T['t']=np.stack([0*z,0*z,z],-1)
        if '_sup' in T: # stay over the stationary foot
            T['t'][:,:2]=-np.where(T['_sup'][:,None]>0,lg['L'][:,:2],lg['R'][:,:2]); 
        T={k:v for k,v in T.items() if k[0]!='_'}
    o={k:(np.concatenate([v]*3) if isinstance(v,np.ndarray) else v) for k,v in T.items()}; o.update(fs=30.,scale=1.); o['t']=np.zeros((3*N,3)) if 't' not in T else o['t']
    for s in'LR': o.setdefault('ank'+s,np.zeros((3*N,3)))
    return o
Rx=lambda a: expm(np.stack([a,0*a,0*a],-1)) # +a = lean forward
sg={'L':1,'R':-1}
def base(N,pel,ch,head=None,kf=None,thigh=None,shin=None,wid=8,out=8):
    """trunk pitches (deg arrays), standing legs"""
    o=np.ones(N); T={'pel':Rx(pel*o*D),'chest':Rx(ch*o*D)}; T['head']=Rx((head if head is not None else ch*.35)*o*D)
    for s in'LR':
        T['thigh'+s]=nz(np.stack([sg[s]*np.sin(wid*D)*o,-np.sin((thigh if thigh is not None else 2)*o*D),-np.cos((thigh if thigh is not None else 2)*o*D)],-1)); T['shin'+s]=nz(np.stack([sg[s]*np.sin(wid*.6*D)*o,np.sin((shin if shin is not None else 4)*o*D),-np.cos((shin if shin is not None else 4)*o*D)],-1))
        r=ry_z(sg[s]*out*D)@F0[s][:,1]; T['foot'+s]=np.tile(r,(N,1))
    return T
def ry_z(a): return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
def armw(T,s,ua,fa,th,world=True):
    R=None if world else T['chest']; f=lambda v:nz(v if world else np.einsum('fij,fj->fi',R,v)); m_=np.array([sg[s],1,1])
    ua,fa,th=(f(np.broadcast_to(np.asarray(v,float),(len(T['pel']),3))*m_) for v in(ua,fa,th)); T['ua'+s]=ua;T['fa'+s]=fa;T['ha'+s]=fa; T['th'+s]=nz(th-(th*fa).sum(-1,keepdims=True)*fa)
st=lambda *a:np.stack(np.broadcast_arrays(*a),-1).astype(float)
def dirv(el,az): # elevation from hanging down, azimuth 0=side, 90=front (deg), left side
    return st(np.sin(el*D)*np.cos(az*D),-np.sin(el*D)*np.sin(az*D),-np.cos(el*D))
def elb(J,s): a,b,c=(11,12,13) if s=='L' else (14,15,16); return np.degrees(np.arccos(np.clip((nz(J[:,b]-J[:,a])*nz(J[:,c]-J[:,b])).sum(-1),-1,1)))
n01=lambda x:(x-x.min())/(x.max()-x.min())
allc=lambda *k:(lambda F:{a+s:[(0,F-1,0.)] for a in(k or('heel','ball')) for s in'LR'})
def curls():
    J,N=cyc('bicep_curls',half=True); T=base(N,0,0,5)
    for s in'LR':
        e=n01(elb(J,s)); fl=12+118*e; up=2+14*e; armw(T,s,st(.14,-np.sin(up*D),-np.cos(up*D)),st(.10,-np.sin((up+fl)*D),-np.cos((up+fl)*D)),(1,-.15,0))
    return T,N
def press():
    J,N=cyc('dumbbell_shoulder_press'); h=n01(J[:,13,2]-J[:,8,2]); T=base(N,0,-2,0)
    for s in'LR': el=62+93*h; armw(T,s,dirv(el,30+10*h),st(-.03-.22*np.sin(np.pi*h)**2-.1*h,-.06,1),(-1,0,0))
    return T,N
def raises():
    J,N=cyc('lateral_shoulder_raises'); h=n01(J[:,12,2]-J[:,11,2]); T=base(N,2,3,3)
    for s in'LR': el=12+76*h; armw(T,s,dirv(el,18),nz(dirv(el-3,18)+[-.03,-.22,0]),(0,-1,0))
    return T,N
def rows():
    J,N=cyc('dumbbell_rows'); h=n01(elb(J,'L')); T=base(N,46,48,24,thigh=14,shin=12)
    for s in'LR': el=h*68; armw(T,s,nz(st(.12+.55*h,np.sin(el*D)*.75+(-.05)*(1-h),-np.cos(el*D))),st(.02,-.05,-1),(-.45*0+.0,-1,0))
    return T,N
def triceps():
    J,N=cyc('tricep_extensions'); h=n01(elb(J,'L')); T=base(N,-2,-4,2)
    for s in'LR': fl=15+95*h; el=150-6*h; a=(el+fl); armw(T,s,nz(st(.10,-np.sin(el*D),-np.cos(el*D))),nz(st(-.30,-np.sin(a*D),-np.cos(a*D))),(0,.3,-1) if 0 else st(0,np.cos((180-a)*D)*1.,np.sin((180-a)*D)*-1))
    return T,N
def legs(T,J,s):
    a=(4,5,6) if s=='L' else (1,2,3); T['thigh'+s]=nz(J[:,a[1]]-J[:,a[0]]);T['shin'+s]=nz(J[:,a[2]]-J[:,a[1]])
def squats():
    J,N=cyc('squats'); p=lambda a,b:np.degrees(np.arctan2(-(J[:,b]-J[:,a])[:,1],(J[:,b]-J[:,a])[:,2])); pe=p(0,7)+3; ch=p(0,8)-11; T=base(N,ch-3,ch,ch*.35+3,out=14)
    d=n01(-(J[:,0]-J[:,6])[:,2])
    for s in'LR':
        legs(T,J,s); armw(T,s,nz(dirv(28+42*d,72)),nz(st(-.45,-.75-.2*d,.25)),st(0,-.2,1))
    return T,N
def lunges():
    J,N=cyc('lunges',half=True); T=base(N,0,2,4,out=3); hz=J[:,0,2]-np.minimum(J[:,3,2],J[:,6,2])
    # which foot is in front
    dy=J[:,6,1]-J[:,3,1]; T['_front']=dy; T['_sup']=dy; dep=n01(-hz); T['_d']=dep
    for s in'LR':
        legs(T,J,s); rear=np.clip((dy if s=='L' else -dy)/250,0,1)*dep; a=55*D*rear; f=F0[s][:,1]; T['foot'+s]=np.stack([np.full(N,f[0]),f[1]*np.cos(a)-f[2]*np.sin(a),f[1]*np.sin(a)+f[2]*np.cos(a)],-1)
        armw(T,s,st(.17,-.03,-1),st(.10,-.10,-1),(0.1,-1,0))
    return T,N
def situps():
    J,N=cyc('situps'); p=lambda a,b:np.degrees(np.arctan2(-(J[:,b]-J[:,a])[:,1],(J[:,b]-J[:,a])[:,2])); h=n01(p(0,8)); pe=-86+68*h**1.15; ch=-88+94*h**.9; T=base(N,pe,ch,np.minimum(ch+18,20),out=4)
    for s in'LR':
        legs(T,J,s); T['thigh'+s][:,0]=sg[s]*.08; T['thigh'+s]=nz(T['thigh'+s]); T['shin'+s][:,0]=0; T['shin'+s]=nz(T['shin'+s]); armw(T,s,dirv(88,38),nz(st(-.35,.10,.93)),(-.5,.5,0) ,world=False)
    t=np.zeros((N,3)); t[:,2]=95; T['t']=t; return T,N
def pushups():
    J,N=cyc('pushups'); e=n01((elb(J,'L')+elb(J,'R'))/2); fl=(12+83*e)*D
    # rigid plank turning about the balls of the feet; the hands stay put under the shoulders
    Lu=np.linalg.norm(JP['elb']['L']-JP['sho']['L']); Lf=np.linalg.norm(JP['wri']['L']-JP['elb']['L']); hw=70.
    q0=REST.copy(); q0[[DI['nFL'],DI['nFR']]]=18*D; 
    pv=SOLE['L'][1:].mean(0); sh=JP['sho']['L']; vec=np.array([sh[1]-pv[1],sh[2]-0]) # (y,z) from pivot, standing
    r=np.hypot(*vec); a0=np.arctan2(-vec[0],vec[1]) # current lean of the pivot->shoulder line
    X=sh[0]+75; # hands a little wider than the shoulders
    def shoulder(a): return np.array([-r*np.sin(a),r*np.cos(a)])
    d=np.sqrt(Lu**2+Lf**2+2*Lu*Lf*np.cos(fl)); # shoulder-wrist distance
    yh=None; al=np.zeros(N)
    top=d.max(); 
    # wrist sits right under the shoulder in the top position
    aa=np.linspace(40,89.5,4000)*D; S_=np.stack([-r*np.sin(aa),r*np.cos(aa)],-1); i=np.argmin(np.abs(np.sqrt(np.maximum(top**2-75**2,0))+hw-S_[:,1])); yh=S_[i,0]
    dd=np.sqrt((S_[:,0]-yh)**2+(S_[:,1]-hw)**2+75**2)
    for k in range(N): al[k]=aa[np.argmin(np.abs(dd-d[k])+(aa<aa[i]-1e-6)*1e3)]
    pit=(al-a0)/D; T=base(N,pit,pit,pit-12,out=0,wid=3)
    B=Rx(pit*D)
    for s in'LR':
        for k,(a,b) in dict(thigh=('hip','knee'),shin=('knee','ankle')).items(): T[k+s]=nz(B@(JP[b][s]-JP[a][s]))
        # toes tucked: ball on the floor, sole near vertical
        T['foot'+s]=nz(Rx(np.minimum(pit,72)*0+(pit-14)*D)@F0[s][:,1])
        sh_=np.stack([np.full(N,sg[s]*sh[0]),-r*np.sin(al),r*np.cos(al)],-1); w=np.array([sg[s]*X,yh,hw]); v=w-sh_; L=np.linalg.norm(v,axis=1); u=v/L[:,None]; ca=(Lu**2+L**2-Lf**2)/(2*Lu*L); 
        pole=nz(np.array([sg[s]*.8,.9,.1])); pp=nz(pole-(u@pole)[:,None]*u); el=sh_+u*(Lu*ca)[:,None]+pp*(Lu*np.sqrt(np.maximum(1-ca**2,0)))[:,None]
        T['ua'+s]=nz(el-sh_); T['fa'+s]=nz(w-el); T['ha'+s]=T['fa'+s]; th=np.array([-sg[s]*.5,-.9,0.]); T['th'+s]=nz(th-(T['fa'+s]@th)[:,None]*T['fa'+s])
    tt=pv+np.einsum('fij,j->fi',B,HIPC*[0,1,1]-pv*[0,1,1]); T['t']=np.stack([0*al,tt[:,1],tt[:,2]],-1); return T,N
def deadlift():
    N=120; t=np.arange(N)/30.; sm5=lambda a:np.clip(a,0,1)**3*(10-15*np.clip(a,0,1)+6*np.clip(a,0,1)**2)
    h=sm5((t-.35)/1.35)-sm5((t-2.15)/1.6) # 0 = floor, 1 = standing
    kn=65*(1-h)**1.25+3; hp=105*(1-h)**.92+2; sh=np.clip(14*(1-h)**1.2,0,14); th=kn-sh; pel=hp-th
    T=base(N,pel,pel+3,pel*.6,thigh=th,shin=sh,wid=5)
    for s in'LR': armw(T,s,st(.13,-.02,-1),st(.10,-.02,-1),(-1,-.15,0))
    return T,N
def lung_con(T,N):
    d=T['_front'];dep=T['_d']; F=np.arange(N-6,2*N+1)%N; out={}
    for s in'LR':
        front=(d<0) if s=='L' else (d>0); mv=dep>.12   # this foot travels while it is the front foot and the body is between standing and deep
        J=A['lunges']; 
    return out
SRC="MM-Fit (Strömbäck, Huang & Radu 2020), CC BY 4.0"
C={}
def add(id,fn,**k):
    T,N=fn(); C[id]=dict(id=id,take='mm:'+id if id!='maastaveto' else 'kirj',a=0,b=0,fixN=N,fn=lambda:rep3(T,N),con=k.pop('con',allc()),T=T,**k)
fist={'fF':.9}
add('hauiskaanto',curls,**fist); add('pystypunnerrus',press,**fist); add('vipunosto',raises,**fist); add('kulmasoutu',rows,com=(.015,20,'hand'),**fist); add('ojentajat',triceps,**fist)
add('kehonpainokyykky',squats,com=(.02,0,'none')); 
add('istumaannousu',situps,back=True); 
def pc(F): d=allc('ball')(F); d.update({'fist'+s:[(0,F-1,0.)] for s in'LR'}); return d
add('punnerrus',pushups,con=pc,fF=1.,fistc=True); add('maastaveto',deadlift,com=(.01,80,'hand'),bar=True,**fist)
def lc(T,N):
    # stance: a foot is planted except while it steps out or back
    J,_=cyc('lunges',half=True); rel=(J[:,6]-J[:,3])[:,1]; v=np.gradient(np.r_[rel,rel,rel])[N:2*N]; 
    def con(F):
        idx=np.arange(N-6,N-6+F)%N; out={}
        for s in'LR':
            fr=(rel<-60) if s=='L' else (rel>60); mv=(np.abs(v)>9)&fr; rear=(rel>60) if s=='L' else (rel<-60)
            def iv(m_): 
                r=[];i=0
                while i<F:
                    if m_[i]:
                        e=i
                        while e+1<F and m_[e+1]: e+=1
                        if e-i>=2: r.append((i,e,0.))
                        i=e+1
                    else:i+=1
                return r
            out['ball'+s]=iv(~mv[idx]); out['heel'+s]=iv((~mv&~(rear&(T['_d']>.15)))[idx])
        return out
    return con
def lun():
    T,N=lunges(); return T,N
T_,N_=lunges(); add('askelkyykkykuorma',lun,con=lc(T_,N_),w={'foot':.5},wt=1.,**fist)
if __name__=='__main__':
    for i in sys.argv[1:] or C:
        r=run(C[i]); r.pop('srcT'); r['cfg']={k:v for k,v in r['cfg'].items() if k not in('fn','con','T')}; pickle.dump(r,open(f'{OUT}/{i}.pkl','wb')); m=dict(r['m']); m.pop('con',0); m.pop('floor_nocontact',0); print(i,json.dumps(m,default=str),flush=True)
