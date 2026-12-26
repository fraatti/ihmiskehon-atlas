import sys,pickle,os
from fit import *
OUT='olka' if os.environ.get('OLKA') else 'ulos'
CMU="Carnegie Mellon University Graphics Lab Motion Capture Database, "
def cfgs():
    c={}
    def add(id,take,a,b,**k): c[id]=dict(id=id,take=take,a=a,b=b,**k)
    add('kavely','mot:walk',0,3.45,loop=(1.0,1.4),loco=True)
    add('juoksu','mot:run',0,4,loop=(.6,.85),loco=True)
    add('kyykky','mot:squat',0,7.9,loop=(1.2,4.5),com=(.02,60,'back'))
    add('askelkyykky','144_17',100,1330,loop=(1.6,5))
    add('haaraperus','22_16',60,430,loop=(1.0,3.0))
    add('korkeushyppy','118_15',215,500)
    add('hyppyheitto','124_05',225,470)
    add('vapaaheitto','124_04',360,660)
    add('kuljetus','06_02',200,700,loop=(1.0,2.8),loco=True)
    add('layup','124_06',165,540)
    add('potku','10_02',215,520,face=.5)
    add('syotto','124_01',200,570)
    add('nosto','26_10',60,470)
    add('nostoselka','26_11',50,450,w={'th':.15})
    add('vapaauinti','126_10',150,1240,loop=(1.0,4),vesi=True)
    add('rintauinti','125_03',1000,4000,loop=(1.0,5),vesi=True)
    add('selkauinti','126_01',700,2300,loop=(1.0,5),vesi=True)
    add('perhosuinti','126_06',100,2300,loop=(1.0,5),vesi=True)
    add('portaat','13_35',200,570,steps=True)
    add('jooga','144_30',990,1950,hands=True,w={'ha':.3,'th':.3})
    add('karrynpyora','49_06',110,400,hands=True,vh=700,hh=170,w={'ha':.3,'th':.3})
    add('tanssi','05_14',280,640)
    return c
def source(c):
    k=c['take']
    if c.get('fn'): return c['fn']()
    if k=='mot:run': return src_mot('osm/Pipelines/Hamner/outputReference/ResultsIK/subject02_running_ik.mot')
    if k=='mot:squat': 
        T=src_mot('g/squat.mot',fc=6,scale='fit',lgain=.15); Lu=np.linalg.norm(JP['elb']['L']-JP['sho']['L']); Lf=np.linalg.norm(JP['wri']['L']-JP['elb']['L'])
        for s,sg in(('L',1),('R',-1)): # hands on the bar across the shoulders
            v=np.array([sg*345,-15,1392.])-JP['sho'][s]; L=np.linalg.norm(v); u=v/L; ca=(Lu**2+L**2-Lf**2)/(2*Lu*L); p=np.array([sg*.35,.25,-1.]); p=nz(p-(p@u)*u); e=u*Lu*ca+p*Lu*np.sqrt(max(0,1-ca**2)); f=nz(v-e)
            for k,w in(('ua',nz(e)),('fa',f),('ha',f)): T[k+s]=T['chest']@w
            th=np.array([-sg*1.,0,0]); T['th'+s]=T['chest']@nz(th-(th@f)*f)
        return T
    if k=='mot:walk':
        T=src_mot('osm/Pipelines/Gait2392_Simbody/subject01_walk1_ik.mot',lumb0=-9); A=src_bvh('07_01',1,316)
        def phase(T): # gait phase from fore-aft ankle difference in the pelvis heading frame
            d=T['ankL']-T['ankR']; f=-T['pel'][...,1]; f=nz(f*[1,1,0]); y=(d*f).sum(-1); y=y-y.mean(); n=len(y); fs=T['fs']; tt=np.arange(n)/fs; best=None
            for w in np.linspace(.7,1.3,241)*2*np.pi:
                M=np.c_[np.cos(w*tt),np.sin(w*tt)]; q,e,*_=np.linalg.lstsq(M,y,rcond=None); e=((M@q-y)**2).sum()
                if best is None or e<best[0]: best=(e,w,np.arctan2(-q[1],q[0]))
            return best[1]*tt+best[2],best[1]
        pt_,wt=phase(T); pa,wa=phase(A); print('walk cadence cycles/s',wt/2/np.pi,'arm source',wa/2/np.pi)
        ph=np.mod(pt_-pa[20],2*np.pi)+pa[20]; ia=np.interp(ph,pa,np.arange(len(pa))); cyc=2*np.pi/wa*A['fs']
        for s in'LR':
            for n in('ua','fa','ha','th'):
                loc=np.einsum('fji,fj->fi',A['chest'],A[n+s]); 
                def at(i): k=np.clip(i,0,len(loc)-1.001); j=k.astype(int); w=(k-j)[:,None]; return loc[j]*(1-w)+loc[j+1]*w
                # blend the two ends of the borrowed cycle so that it is periodic
                fr=np.clip((ia-20-cyc*.75)/(cyc*.25),0,1)[:,None]; v=at(ia)*(1-fr)+at(ia-cyc)*fr; T[n+s]=nz(np.einsum('fij,fj->fi',T['chest'],nz(v)))
        return T
    return src_bvh(k,1,None,**c.get('src',{}))
def sm(a): return a*a*(3-2*a)
def run(c):
    Ts=source(c); mot=c['take'][:3] in('mot','mm:','kir'); fs=Ts['fs']; a,b=(c['a'],c['b']) if mot else ((c['a']-1)/120,(c['b']-1)/120); cfg=dict(c)
    if c.get('loco') and mot: # treadmill belt speed: the way planted soles move
        V=[]
        for s in'LR':
            p=Ts['ank'+s]+Ts['Rf'+s]@(SOLE[s][1:].mean(0)-JP['ankle'][s]); v=np.gradient(p,axis=0)*fs; z=p[:,2]; V.append(v[z<np.percentile(z,25)])
        v=np.median(np.concatenate(V),0); cfg['belt']=[-v[0],-v[1],0.]; print('belt mm/s',v.round())
    if c.get('fixN'): N=c['fixN'];B=c.get('B',6); ts=np.arange(N-B,2*N+1)/30.+1e-9
    elif c.get('loop'):
        t=np.arange(a,b,1/30); X=resample(Ts,t); f=np.concatenate([X[k]*{'th':.3,'ha':.6}.get(k[:-1],1) for k in SEGS]+[X['chest'][:,:,1],X['pel'][:,:,1],X['pel'][:,:,0],(X['t'][:,2:]/300)],-1); v=np.gradient(f,axis=0)*4; f=np.c_[f,v]; best=None; B=c.get('B',6)
        for N in range(int(c['loop'][0]*30),int(c['loop'][1]*30)+1):
            for i in range(B,len(t)-N-1):
                e=((f[i-B//2]-f[i-B//2+N])**2).sum()+.5*((f[i-B]-f[i-B+N])**2).sum()+.5*((f[i]-f[i+N])**2).sum()
                if best is None or e<best[0]: best=(e,i,N)
        e,i,N=best; ts=t[i-B:i+N+1]; print(c['id'],'loop start',t[i],'len',N/30,'mismatch',e**.5)
    else: B=0; ts=np.arange(a,b,1/30)
    x,T,R0,t_src,con=solve(Ts,ts,cfg); R=R0@expm(x[:,:3]); t=t_src+x[:,3:6]*100-(R@HIPC); q=x[:,6:]; o=fk(q,R,t); tf=tf_angles(o)
    F=len(ts); m={}
    if not c.get('vesi'):
        lowest=np.stack([pt(o,'foot'+s,p)[:,2] for s in'LR' for p in SOLE[s]],-1); m['pen']=float(min(0,lowest.min())); m['pen_frames']=int((lowest.min(1)<-5).sum())
        sl=[];hz=[];fl=lowest.min(1)
        for k,iv in con.items():
            if k[:4] in('hand','fist'): 
                continue
            p=pt(o,'foot'+k[-1],SOLE[k[-1]][0] if k[:4]=='heel' else SOLE[k[-1]][1:].mean(0))
            for i,e,z in iv: sl.append(np.linalg.norm(p[i:e+1,:2]-np.median(p[i:e+1,:2],0),axis=1).max()); hz.append(np.abs(p[i:e+1,2]-z).max())
        m['slide_max']=float(max(sl or[0])); m['float_max']=float(max(hz or[0])); on=np.zeros(F,bool)
        for k,iv in con.items():
            for i,e,z in iv: on[i:e+1]=1
        m['air_frames']=int((~on).sum()); m['air_max']=float(fl.max()); m['floor_nocontact']=[int(v) for v in np.where(~on)[0]]
        hd=[]
        for s in'LR':
            for i,e,z in con.get('hand'+s,[]): p=np.stack([pt(o,'hand'+s,v) for v in HP[s]],1); hd.append((s,i,e,float(p[i:e+1].min(1)[:,2].min().round()),float(p[i:e+1,:,2].min(1).max().round())))
        if hd: m['hands']=hd
        m['con']={k:[(i,e,round(z)) for i,e,z in v] for k,v in con.items()}
    err={}
    for k in SEGS: err.setdefault(k[:-1],[]).append(np.degrees(np.arccos(np.clip((seg(o,k)*T[k]).sum(-1),-1,1))))
    for g,k in(('chest','chest'),('head','head')): err[k]=[np.degrees(np.linalg.norm(logm(np.einsum('fji,fjk->fik',o[IX[g]][0],T[k])),axis=-1))]
    m['rms']={k:round(float(np.sqrt(np.mean(np.square(v)))),1) for k,v in err.items()}; m['max']={k:round(float(np.max(v))) for k,v in err.items()}
    main=[v for k in('thigh','shin','foot','ua','fa') for v in err[k]]; m['RMS']=round(float(np.sqrt(np.mean(np.square(main)))),1)
    cl={k:[round(100*float((q[:,i]<=LO[i]+1e-4).mean())),round(100*float((q[:,i]>=HI[i]-1e-4).mean()))] for i,k in enumerate(DOFS)}; m['clip']={k:v for k,v in cl.items() if max(v)>0}
    Q=np.c_[q,tf['tFL'],tf['tFR']]; t0=t.copy()
    m['root_dev']=float(np.abs(x[:,3:6]*100).max())
    if B: # loop: remove travel, cross-fade the end into the lead-in
        N=F-B-1; v=(np.median(t[N:N+B+1]-t[:B+1],0))/N; 
        if c.get('vesi') or c.get('loco'): t=t-np.arange(F)[:,None]*v*[1,1,1 if c.get('vesi') else 0]; m['speed']=float(np.linalg.norm(v[:2])*30/1000)
        w=sm((np.arange(B)+1)/(B+1.)); # frames B..B+N-1 are kept; the last B fade into frames 0..B-1
        k=np.arange(B); e=N+k; dr=logm(np.einsum('fij,fkj->fik',R[k],R[e])); R=R.copy(); R[e]=expm(dr*w[:,None])@R[e]; t[e]+= (t[k]-t[e])*w[:,None]; Q[e]+=(Q[k]-Q[e])*w[:,None]
        R,t,Q=R[B:B+N],t[B:B+N],Q[B:B+N]
    if (c.get('loop') or c.get('fixN')) and not c.get('loco') and not c.get('vesi'):
        k0=int(np.argmax((t+R@HIPC)[:,2]+1e-3*(R@HIPC)[:,2])) if np.ptp((t+R@HIPC)[:,2])>5 else 0; R,t,Q=(np.roll(v,-k0,0) for v in(R,t,Q)); roll=k0
    else: roll=0
    # heading to the front (-y), centred
    if c.get('vesi'): f=np.mean(R@[0,0,1.],0)
    elif c.get('loco'): f=np.mean(T['chest']@[0,-1.,0]+T['pel']@[0,-1.,0],0) if mot else (t0[-1]-t0[0])
    else:
        i=int(c.get('face',0)*(len(R)-1)); f=R[i]@[0,-1.,0]
    h=np.arctan2(f[0],-f[1]); Z=np.array([[np.cos(h),np.sin(h),0],[-np.sin(h),np.cos(h),0],[0,0,1]]); Z=rot_to_front(f)
    R=Z@R; t=t@Z.T; hc=t+R@HIPC; mid=(hc.min(0)+hc.max(0))/2; t[:,0]-=mid[0]; t[:,1]-=mid[1]+94
    if c.get('vesi'): t[:,2]-=mid[2]-900
    hc=t+R@HIPC; m['extent']=[round(float(v)) for v in (hc.max(0)-hc.min(0))]; m['f']=len(R)
    return dict(id=c['id'],Q=Q,R=R,t=t,m=m,ts=np.roll(ts[B:B+len(R)],-roll) if B else ts,cfg=c,srcT=Ts if not mot else None,Z=Z)
def rot_to_front(f):
    a=np.arctan2(f[1],f[0]); d=-np.pi/2-a; return np.array([[np.cos(d),-np.sin(d),0],[np.sin(d),np.cos(d),0],[0,0,1]])
if __name__=='__main__':
    C=cfgs(); os.makedirs(OUT,exist_ok=True)
    for i in sys.argv[1:] or C:
        r=run(C[i]); r.pop('srcT'); pickle.dump(r,open(f'{OUT}/{i}.pkl','wb')); m=dict(r['m']); m.pop('con',0); m.pop('floor_nocontact',0); print(i,json.dumps(m,default=str),flush=True)
