from mal import *
from scipy.signal import butter,filtfilt
from scipy.linalg import solveh_banded
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ortho(R): U,_,V=np.linalg.svd(R); return U@V
def lp(x,fs,fc): b,a=butter(2,fc/(fs/2)); return filtfilt(b,a,x,axis=0)
LEG=np.linalg.norm(JP['knee']['L']-JP['hip']['L'])+np.linalg.norm(JP['ankle']['L']-JP['knee']['L'])
HIPC=(JP['hip']['L']+JP['hip']['R'])/2
def frame(f,x): f=nz(f); x=nz(x-(x*f).sum(-1,keepdims=True)*f); return np.stack([x,f,np.cross(x,f)],-1)
F0={s:frame(JP['toe'][s]-JP['ankle'][s],np.array([1.,0,0])) for s in'LR'}
FLAT=np.degrees(np.arctan2(-40,115)) # model ankle->toe pitch
TH0={s:nz(JP['ix'][s]-JP['pk'][s]) for s in'LR'}
def interp(x,fs,ts): # x sampled at fs from t=0
    i=np.clip(ts*fs,0,len(x)-1.001); k=i.astype(int); w=(i-k).reshape((-1,)+(1,)*(x.ndim-1)); return x[k]*(1-w)+x[k+1]*w
def src_bvh(name,a,b,fc=8,headp=10,turn=0):
    """targets at 30 fps; frames a..b of the take (120 fps)"""
    B=Bvh_(name); fs=1/B.ft; R,P=B.fk(1); s=LEG/B.leg(); P=P*s; R=ortho(lp(R,fs,fc)); P=lp(P,fs,fc); ix=B.ix; g=lambda n:P[:,ix[n]]; r=lambda n:R[:,ix[n]]
    T={'pel':r('Hips'),'chest':r('Spine1'),'head':r('Head')@expm(np.array([-headp*D,0,0])),'scale':s,'fs':fs}
    T['t']=(g('LeftUpLeg')+g('RightUpLeg'))/2
    for s_,S_ in(('L','Left'),('R','Right')):
        T['thigh'+s_]=nz(g(S_+'Leg')-g(S_+'UpLeg'));T['shin'+s_]=nz(g(S_+'Foot')-g(S_+'Leg'))
        f=nz(g(S_+'ToeBase')-g(S_+'Foot')); x=r(S_+'Foot')[...,0]
        z=np.minimum(g(S_+'Foot')[:,2],g(S_+'ToeBase')[:,2]); v=np.linalg.norm(np.gradient(g(S_+'ToeBase'),axis=0),axis=1)*fs+np.linalg.norm(np.gradient(g(S_+'Foot'),axis=0),axis=1)*fs
        c=(v<150)&(z<np.percentile(z[v<150],20)+30) if (v<150).sum()>10 else np.zeros(len(v),bool)
        pit=np.degrees(np.arcsin(f[:,2])); fl=np.median(pit[c]) if c.sum()>10 and turn==0 else -20; T['flat'+s_]=fl
        # re-pitch so that the measured flat foot equals the model's flat foot
        x=nz(x-(x*f).sum(-1,keepdims=True)*f); d=(FLAT-fl)*D; up=np.cross(x,f); up=up*np.sign((up*r(S_+'Foot')[...,2]).sum(-1,keepdims=True)); f=nz(f*np.cos(d)+up*np.sin(d))
        T['foot'+s_]=f; Rf=frame(f,x)@F0[s_].T; T['Rf'+s_]=Rf; T['ank'+s_]=g(S_+'Foot')
        T['ua'+s_]=nz(g(S_+'ForeArm')-g(S_+'Arm'));T['fa'+s_]=nz(g(S_+'Hand')-g(S_+'ForeArm')); T['ha'+s_]=nz(g(S_+'HandIndex1_end')-g(S_+'Hand')); th=-r(S_+'Hand')[...,1]; T['th'+s_]=nz(th-(th*T['ha'+s_]).sum(-1,keepdims=True)*T['ha'+s_])
        T['hp'+s_]=g(S_+'HandIndex1_end'); T['wr'+s_]=g(S_+'Hand')
    pass
    return T
from moc import Bvh as Bvh_
def ang(T): return T
def read_mot(f):
    L=open(S+'ext_src/'+f).read().split('\n');i=[k for k,l in enumerate(L) if l.startswith('time')][0];h=L[i].split();d=np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()]); return {n:d[:,k] for k,n in enumerate(h)}
CO=np.array([[0,0,-1.],[-1,0,0],[0,1,0]]) # OpenSim (x fwd,y up,z right) -> model
def src_mot(f,fc=8,lumb0=0,scale=.85,lgain=1):
    from moc import rx,ry,rz
    M=read_mot(f); fs=1/np.median(np.diff(M['time'])); d=lambda n:lp(M[n]*D,fs,fc) if n in M else 0*M['time']
    kn=-1 if np.median(M['knee_angle_r'])>0 else 1
    pel=rz(d('pelvis_tilt'))@rx(d('pelvis_list'))@ry(d('pelvis_rotation')); c=lambda R:CO@R@CO.T
    T={'fs':fs,'scale':1,'pel':c(pel)}; ch=pel@rz(d('lumbar_extension')*lgain-lumb0*D)@rx(d('lumbar_bending'))@ry(d('lumbar_rotation')*(lgain if lgain==1 else .3)); T['chest']=c(ch)
    # head: gaze kept level half way
    T['head']=None; T['t']=np.stack([M['pelvis_'+k] for k in('tx','ty','tz')],-1)
    for s,S_,g in(('R','r',1),('L','l',-1)):
        th=pel@rz(d('hip_flexion_'+S_))@rx(g*d('hip_adduction_'+S_))@ry(g*d('hip_rotation_'+S_)); sh=th@rz(kn*d('knee_angle_'+S_)); ft=sh@rz(d('ankle_angle_'+S_))
        dn=np.array([0,0,-1.]); T['thigh'+s]=c(th)@dn; T['shin'+s]=c(sh)@dn; T['Rf'+s]=c(ft); T['foot'+s]=c(ft)@F0[s][:,1]
        if 'arm_flex_r' in M:
            ua=ch@rz(d('arm_flex_'+S_))@rx(g*d('arm_add_'+S_))@ry(g*d('arm_rot_'+S_)); a=nz(np.array([g*.226,g*.022,.975])); th_=d('elbow_flex_'+S_)
            fa=ua@rod(a,th_); a2=nz(np.array([g*.056,.998,.02*1])); ps=d('pro_sup_'+S_); ha=fa@rod(a2,g*ps)
            T['ua'+s]=c(ua)@dn; T['fa'+s]=c(fa)@dn; T['ha'+s]=c(ha)@dn; T['th'+s]=c(ha)@np.array([-g*1.,0,0])
    # pelvis origin is front of the hip centre; hips placed with the gait2392 offset
    T['t']=(T['t'][...,None,:]@CO.T)[:,0]*1000; T['t']=T['t']+(T['pel']@(CO@np.array([-.0707,-.0661,0]))*1000)
    leg={s:(T['pel']@(JP['hip'][s]-HIPC))+T['thigh'+s]*np.linalg.norm(JP['knee'][s]-JP['hip'][s])+T['shin'+s]*np.linalg.norm(JP['ankle'][s]-JP['knee'][s]) for s in'LR'}
    if scale=='fit': scale=np.polyfit(T['t'][:,2],-(leg['L']+leg['R'])[:,2]/2,1)[0]
    T['scale']=scale; T['t']=T['t']*scale
    for s in'LR': T['ank'+s]=T['t']+leg[s]
    T['a']=0;T['b']=len(M['time'])-1
    return T
SEGS=[a+s for s in'LR' for a in('thigh','shin','foot','ua','fa','ha','th')]
VEC={}
for s in'LR':
    v=lambda a,b:nz(JP[b][s]-JP[a][s])
    VEC.update({'thigh'+s:('thigh'+s,v('hip','knee')),'shin'+s:('shin'+s,v('knee','ankle')),'foot'+s:('foot'+s,v('ankle','toe')),'ua'+s:('hum'+s,v('sho','elb')),'fa'+s:('rad'+s,v('elb','wri')),'ha'+s:('hand'+s,v('wri','mcp'))})
    h=v('wri','mcp'); t=TH0[s]; VEC['th'+s]=('hand'+s,nz(t-(t@h)*h))
def seg(o,k,s=None):
    g,v=VEC[k]
    # joint-to-joint vectors where a joint sits in the next body (knee glides a little): rest vector rotated is accurate enough
    return o[IX[g]][0]@v
W=dict(thigh=2,shin=2,foot=1.5,ua=2,fa=2,ha=.8,th=.4)
def resample(T,ts):
    o={}
    for k,v in T.items():
        if isinstance(v,np.ndarray) and v.ndim>1:
            x=interp(v,T['fs'],ts); o[k]=ortho(x) if v.ndim==3 else (x if k in('t',) or k[:3] in('ank') or k[:2] in('hp','wr') else nz(x))
    return o
ARM=['clav','scap','hum','ulna','rad','hand']
def arm_init(T,s,chestR):
    F=len(chestR); ks=[DI[k+s] for k in('aE','aP','aR','eF','pS','wF','wD')]; only=[IX[a+s] for a in ARM]; lo,hi=LO[ks],HI[ks]
    seeds=np.array([[e,p,r,0,ps,0,5] for e in(15,60,110) for p in(5,50,100) for r in(-50,20) for ps in(-60,30)])*D; K=len(seeds)
    x=np.tile(seeds[None],(F,1,1)); x[...,3]=np.arccos(np.clip((T['ua'+s]*T['fa'+s]).sum(-1),-1,1))[:,None]; x=np.clip(x,lo,hi)
    names=['ua'+s,'fa'+s,'ha'+s,'th'+s]; tg=np.concatenate([T[n]*W[n[:-1]] for n in names],-1)[:,None]
    def res(x):
        q=np.broadcast_to(REST,x.shape[:-1]+(len(REST),)).copy(); q[...,ks]=x; Rc=chestR.reshape((F,)+(1,)*(x.ndim-2)+(3,3)); Rc=np.broadcast_to(Rc,x.shape[:-1]+(3,3))
        o={IX['chest']:(Rc,np.zeros(x.shape[:-1]+(3,)))}
        for i in only: o.update(fk_part(q,o,i))
        return np.concatenate([seg(o,n)*W[n[:-1]] for n in names],-1)
    lam=np.full((F,K,1,1),.05); r=res(x)-tg; c=(r**2).sum(-1)
    for it in range(14):
        Jm=np.stack([(res(x+1e-4*np.eye(7)[j])-tg-r)/1e-4 for j in range(7)],-1); A=np.einsum('...ki,...kj->...ij',Jm,Jm); g=np.einsum('...ki,...k->...i',Jm,r)
        fr=~(((x<=lo+1e-6)&(g>0))|((x>=hi-1e-6)&(g<0))); A=A*fr[...,None]*fr[...,None,:]; g=g*fr
        d=-np.linalg.solve(A+(lam+1e-3)*np.eye(7),g[...,None])[...,0]; d=np.clip(d,-.6,.6); y=np.clip(x+d,lo,hi); r2=res(y)-tg; c2=(r2**2).sum(-1); ok=c2<c
        x=np.where(ok[...,None],y,x); r=np.where(ok[...,None],r2,r); c=np.where(ok,c2,c); lam=np.where(ok[...,None,None],lam*.4,lam*4)
    # Viterbi over local solutions; jumps weighted
    wj=np.array([1,.5,.5,1,.4,.3,.3])*1.; cost=c[0]*4; bk=[]
    for f in range(1,F):
        dq=((x[f][:,None]-x[f-1][None])*wj); tr=(dq**2).sum(-1)*3+cost[None]; b=tr.argmin(1); bk.append(b); cost=tr[np.arange(K),b]+c[f]*4
    k=int(cost.argmin()); path=[k]
    for b in reversed(bk): k=int(b[k]); path.append(k)
    path=path[::-1]; return x[np.arange(F),path], np.sqrt(c.min(1))
def fk_part(q,o,i):
    p=G[i]['p']; R,t=o[p]
    for ty,d,a,pt_,c,z in JN[i]:
        v=poly(c,q[...,d])-z; r=rod(a,v); t=t+(R@pt_[:,None])[...,0]-(R@(r@pt_)[...,None])[...,0]; R=R@r
    return {i:(R,t)}
HP={'L':np.array([[262,-150,730],[277,-185,652],[246,-125,800.]])}; HP['R']=HP['L']*[-1,1,1]   # mcp pad, finger tip, wrist pad
MS=70/sum(g['m'] for g in G); GRIP={'L':np.array([255,-146,752.]),'R':np.array([-255,-146,752.])}
BACK=[('pelvis',[0,-14,900]),('pelvis',[60,5,850]),('pelvis',[-60,5,850]),('L3',[0,-18,1000]),('chest',[70,11,1200]),('chest',[-70,11,1200]),('chest',[60,20,1290]),('chest',[-60,20,1290]),('head',[0,8,1550])]
KNU={'L':np.array([268,-148,728.]),'R':np.array([-268,-148,728.])}
KN={'L':np.array([[78,-125,415]])}; KN['R']=KN['L']*[-1,1,1]
def contacts(T30,Ts,ts,cfg):
    """planted intervals of heel/ball (and hands) from the source at its own rate"""
    fs=Ts['fs']; belt=np.array(cfg.get('belt',[0,0,0.])); n=len(Ts['t']); tt=np.arange(n)[:,None]/fs*belt; pts={}
    for s in'LR':
        for j,nme in((0,'heel'),(1,'ball')):
            p=SOLE[s][0] if j==0 else SOLE[s][1:].mean(0); pts[nme+s]=Ts['ank'+s]+(Ts['Rf'+s]@(p-JP['ankle'][s]))+tt
    v={k:np.linalg.norm(np.gradient(lp(p,fs,10),axis=0),axis=1)*fs for k,p in pts.items()}
    a,b=int(ts[0]*fs),int(ts[-1]*fs)+1
    allz=np.concatenate([pts[k][a:b][v[k][a:b]<200,2] for k in pts]) if cfg.get('floor',True) else np.array([0])
    if len(allz)<5: allz=np.concatenate([pts[k][a:b,2] for k in pts])
    lo=np.percentile(allz,5); z0=np.median(allz[allz<lo+45]); out={}
    for k,p in pts.items():
        h=p[:,2]-z0; c=(v[k]<cfg.get('vc',380))&((h<cfg.get('hc',45))|bool(cfg.get('steps')))
        c30=c[np.clip((ts*fs).round().astype(int),0,n-1)]; iv=[];i=0
        while i<len(ts):
            if c30[i]:
                e=i
                while e+1<len(ts) and (c30[e+1] or (e+2<len(ts) and c30[e+2])): e+=1
                if e-i>=cfg.get('minc',2):
                    zz=np.median(h[int(ts[i]*fs):int(ts[e]*fs)+1]); iv.append((i,e,0. if zz<60 or not cfg.get('steps') else float(zz)))
                i=e+1
            else:i+=1
        out[k]=iv
    if cfg.get('hands'):
        for s in'LR':
            p=np.stack([Ts['hp'+s],Ts['wr'+s]],1); vv=np.linalg.norm(np.gradient(lp(p[:,1],fs,8),axis=0),axis=1)*fs; h=p[...,2].min(1)-z0; c=(vv<cfg.get('vh',300))&(h<cfg.get('hh',110)); c30=c[np.clip((ts*fs).round().astype(int),0,n-1)]; iv=[];i=0
            while i<len(ts):
                if c30[i]:
                    e=i
                    while e+1<len(ts) and c30[min(e+1,len(ts)-1):e+4].any(): e+=1
                    if e-i>=3: iv.append((i,e,0.))
                    i=e+1
                else:i+=1
            out['hand'+s]=iv
    return out,z0
def solve(Ts,ts,cfg):
    T=resample(Ts,ts); F=len(ts); nd=len(DOFS); s=1
    con,z0=(cfg['con'](F),0) if cfg.get('con') else contacts(T,Ts,ts,cfg) if not cfg.get('vesi') else ({},0)
    t_src=T['t']+ts[:,None]*np.array(cfg.get('belt',[0,0,0.])); t_src=t_src-[0,0,z0 if not cfg.get('vesi') else 0]   # hip centre
    R0=T['pel']; x=np.zeros((F,6+nd)); x[:,6:]=REST
    # trunk/legs/head start from closed forms
    rel=np.einsum('fji,fjk->fik',R0,T['chest']); w=logm(rel); x[:,6+DI['sFE']]=-w[:,0]; x[:,6+DI['sLB']]=-w[:,1]; x[:,6+DI['sAR']]=w[:,2]
    if T.get('head') is None: T['head']=ortho(T['chest']*.35+np.eye(3)*.65)
    w=logm(np.einsum('fji,fjk->fik',T['chest'],T['head'])); x[:,6+DI['hN']]=w[:,0];x[:,6+DI['hT']]=w[:,1];x[:,6+DI['hY']]=w[:,2]
    for s in'LR':
        l=np.einsum('fji,fj->fi',R0,T['thigh'+s]); x[:,6+DI['hF'+s]]=np.arctan2(-l[:,1],-l[:,2])*1.; x[:,6+DI['hA'+s]]=0; x[:,6+DI['kF'+s]]=np.arccos(np.clip((T['thigh'+s]*T['shin'+s]).sum(-1),-1,1))
    x[:,6:]=np.clip(x[:,6:],LO,HI); armerr={}
    # chest as the model can actually pose it
    x=core(x,T,R0,t_src,{},cfg,8,arms=False)
    o=fk(x[:,6:],R0@expm(x[:,:3]),np.zeros((F,3))); cR=o[IX['chest']][0]
    for s in'LR':
        a,e=arm_init(T,s,cR); x[:,[6+DI[k+s] for k in('aE','aP','aR','eF','pS','wF','wD')]]=a; armerr[s]=e
    x=core(x,T,R0,t_src,con,cfg,cfg.get('it',22))
    return x,T,R0,t_src,con
def resid(x,T,R0,t_src,con,cfg,anch,arms=True):
    R=R0@expm(x[...,:3]); th=t_src+x[...,3:6]*100; t=th-(R@HIPC); o=fk(x[...,6:],R,t); r=[3*x[...,:3]]
    for k in SEGS:
        if not arms and k[:2] in('ua','fa','ha','th') and k[:3]!='thi': continue
        r.append((seg(o,k)-T[k])*W[k[:-1]]*cfg.get('w',{}).get(k[:-1],1))
    r.append(((o[IX['chest']][0]-T['chest'])*cfg.get('wch',3)).reshape(x.shape[:-1]+(9,))); r.append(((o[IX['head']][0]-T['head'])*.7).reshape(x.shape[:-1]+(9,)))
    if arms and cfg.get('com'):
        w_,kg,at=cfg['com']; c=0;M=0
        for i in NEED:
            m_=G[i]['m']*MS
            if m_>0: c=c+pt(o,G[i]['n'],G[i]['c'])*m_; M+=m_
        if at=='back': c=c+pt(o,'chest',[0,22,1398])*kg; M+=kg
        elif kg:
            for s in'LR': c=c+pt(o,'hand'+s,GRIP[s])*kg/2; M+=kg/2
        mid=sum(pt(o,'foot'+s,SOLE[s][0])*.45+pt(o,'foot'+s,SOLE[s][1:].mean(0))*.55 for s in'LR')/2; r.append((c/M-mid)[...,:2]*w_*[.3,1])
    if arms and cfg.get('bar'):
        mid=sum(pt(o,'foot'+s,SOLE[s][0])*.45+pt(o,'foot'+s,SOLE[s][1:].mean(0))*.55 for s in'LR')/2
        for s in'LR': r.append((pt(o,'hand'+s,GRIP[s])-mid)[...,1:2]*.05)
    if cfg.get('back'): # lying on the back: the trunk may not sink through the floor
        for g_,p in BACK: r.append(.15*np.minimum(0,pt(o,g_,p)[...,2:]))
    if not cfg.get('vesi'):
        wp=.3
        for s in'LR':
            for p in SOLE[s]: r.append(wp*np.minimum(0,pt(o,'foot'+s,p)[...,2:]))
            for p in KN[s]: r.append(wp*np.minimum(0,pt(o,'shin'+s,p)[...,2:]))
            for p in ([] if cfg.get('fistc') else HP[s]): r.append(wp*np.minimum(0,pt(o,'hand'+s,p)[...,2:]-3))
            r.append(wp*np.minimum(0,pt(o,'uln'+'a'+s,JP['elb'][s]+[0,45,0])[...,2:]))
        for k,(m_,a) in anch.items():
            s=k[-1]
            if k[:4]=='fist': p=pt(o,'hand'+s,KNU[s]); r.append((p-a)*m_*.1)
            elif k[:4]=='hand': p=pt(o,'hand'+s,HP[s][1]); r.append((p-a)*m_*.04)
            else:
                p=pt(o,'foot'+s,SOLE[s][0] if k[:4]=='heel' else SOLE[s][1:].mean(0)); r.append((p-a)*m_*np.array([.08,.08,.12]))
    return np.concatenate(r,-1),o
def anchors(o,con,F):
    A={}
    for k,iv in con.items():
        s=k[-1]; p=pt(o,'hand'+s,KNU[s]) if k[:4]=='fist' else pt(o,'hand'+s,HP[s][1]) if k[:4]=='hand' else pt(o,'foot'+s,SOLE[s][0] if k[:4]=='heel' else SOLE[s][1:].mean(0)); mk=np.zeros((F,1)); a=np.zeros((F,3))
        for i,e,z in iv: mk[i:e+1]=1; a[i:e+1]=np.r_[np.median(p[i:e+1,:2],0),z+(4 if k[:4]=='hand' else 0)]
        if k[:4] in('heel','ball'): d=np.linalg.norm((p-a)*[1,1,1],axis=1)[:,None]; mk=mk*np.maximum(1/(1+(d/22)**2)**.5,.0 if k[:4]=='heel' else .4) # robust: a joint limit may lift the heel
        A[k]=(mk,a)
    return A
def core(x,T,R0,t_src,con,cfg,iters,arms=True):
    F,n=x.shape; lo=np.r_[-.35*np.ones(3),-9*np.ones(3),LO]; hi=np.r_[.35*np.ones(3),9*np.ones(3),HI]
    w2=np.r_[1*np.ones(3),np.array(cfg.get('wt',1.5))*np.ones(3),np.array([{'aP':.12,'aR':.12,'aE':.12,'pS':.15,'wF':.25,'wD':.3}.get(base(k),.15) for k in DOFS])]*cfg.get('ws',1); w0=np.r_[np.zeros(3),.05*np.ones(3),np.array([.45 if base(k)in('wD',) else .15 if base(k)=='wF' else .015 for k in DOFS])]
    ref=np.r_[np.zeros(6),np.clip(REST,LO,HI)]; w1=np.r_[np.zeros(6),np.full(nd_:=n-6,.03)]
    D2=np.zeros((F,5,)) # diag blocks of the second difference operator
    I=np.eye(F); d2=np.diff(I,2,axis=0); d1=np.diff(I,axis=0); S2=d2.T@d2; S1=d1.T@d1; lam=1e-3
    prev=None
    for it in range(iters):
        if it%1==0:
            r0,o=resid(x,T,R0,t_src,con,cfg,{},arms); an=anchors(o,con,F)
        r,o=resid(x,T,R0,t_src,con,cfg,an,arms); Jm=np.empty(r.shape+(n,)); h=1e-4
        for a in range(0,n,8):
            jj=range(a,min(n,a+8)); X=np.stack([x+h*np.eye(n)[j] for j in jj]); rr,_=resid(X,T,R0,t_src,con,cfg,an,arms); Jm[...,a:a+8]=np.moveaxis((rr-r)/h,0,-1)
        A=np.einsum('fki,fkj->fij',Jm,Jm); g=np.einsum('fki,fk->fi',Jm,r)+w0**2*(x-ref)+w2**2*(S2@x)+w1**2*(S1@x)
        fr=~(((x<=lo+1e-7)&(g>0))|((x>=hi-1e-7)&(g<0)))
        A=A*fr[...,None]*fr[:,None,:]; A[:,range(n),range(n)]+=w0**2+lam+(~fr)*1.
        g=(g*fr).ravel(); bw=2*n; ab=np.zeros((bw+1,F*n))
        for i in range(n):
            for j in range(i+1): ab[i-j,np.arange(F)*n+j]+=A[:,i,j]
        for k in(0,1,2):
            off=np.zeros((F,n)); dk2=np.r_[np.diagonal(S2,-k),np.zeros(k)]; dk1=np.r_[np.diagonal(S1,-k),np.zeros(k)]; f2=np.ones((F,n),bool); 
            if k: f2[:-k]=fr[k:]
            off=(dk2[:,None]*w2**2+dk1[:,None]*w1**2)*fr*f2; ab[k*n]+=off.ravel()
        d=-solveh_banded(ab,g,lower=True).reshape(F,n); m_=np.abs(d[:,6:]).max(); st=min(1,.5/max(m_,1e-9)); x=np.clip(x+d*st,lo,hi)
        if it>4 and np.abs(d).max()<2e-3: break
    return x
def tf_angles(o):
    q={}
    for s in'LR':
        R,t=o[IX['foot'+s]]; b=(R@SOLE[s][1:].mean(0)+t)[...,2]; f=R@np.array([0,-1.,0]); pit=np.arcsin(np.clip(f[...,2],-1,1)); w=np.clip((45-b)/35,0,1); q['tF'+s]=np.clip(-pit,0,30*D)*w
    return q
