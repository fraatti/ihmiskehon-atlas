# Measured floor forces of the two OpenSim recordings -> per frame of the clips (body weights; pressure point as a share of foot length from the back of the heel; sideways in foot lengths, + = body's left)
import numpy as np,json
def mot(f):
    L=open('lahde/'+f).read().split('\n') if not f.startswith('/') else open(f).read().split('\n');i=[k for k,l in enumerate(L) if l.strip().startswith('time')][0];h=L[i].split();d=np.array([[float(x) for x in l.split()] for l in L[i+1:] if l.strip()]);return {n:d[:,k] for k,n in enumerate(h)}
def trc(f):
    L=open('lahde/'+f).read().split('\n');h=[x for x in L[3].strip('\r').split('\t') if x][2:];out={};rows=[]
    for l in L[5:]:
        c=l.strip('\r\n').split('\t')
        if len(c)<5 or not c[0].strip():continue
        rows.append([float(x) if x.strip() else np.nan for x in c])
    m=min(map(len,rows));d=np.array([r[:m] for r in rows]);t=d[:,1]
    for k,n in enumerate(h):
        if 4+3*k<m: out[n]=d[:,2+3*k:5+3*k]
    return t,out
W='/tmp/claude-0/s/453578437598/scratchpad/ext_src/osm/Pipelines/Gait2392_Simbody/'
from scipy.signal import butter,filtfilt
def ip(t,T,X): return np.array([np.interp(t,T,X[:,k]) for k in range(X.shape[1])]).T if X.ndim>1 else np.interp(t,T,X)
out={}
for cid,g,tr,t0,N,mass,names in(('kavely',mot(W+'subject01_walk1_grf.mot'),trc('subject01_walk1.trc'),.7333333,37,72.6,None),('juoksu',mot('subject02_running_grf.mot'),trc('subject02_running.trc'),2.5,21,None,None)):
    T=g['time'];fs=1/np.median(np.diff(T));tm,mk=tr
    F={};P={}
    print(cid,'fs',fs,T[0],T[-1],[k for k in g if 'force' in k and k.endswith('vy') or k.endswith('px')])
    for s,p in(('R',''),('L','1_')):
        F[s]=np.stack([g[p+'ground_force_v'+a] for a in'xyz'],1);P[s]=np.stack([g[p+'ground_force_p'+a] for a in'xyz'],1)*1000
    tot=F['R'][:,1]+F['L'][:,1];w=(T>=t0)&(T<t0+N/30);print(' mean total force N over the cycle',tot[w].mean());BW=tot[w].mean();out[cid]=dict(bw=round(float(BW),1))
    if mass: print(' subject weight',mass*9.81)
    tt=t0+(np.arange(N+6)-6)/30 # with six lead-in frames for the loop seam, blended as in ajo.py
    for s in'RL':
        h,to=mk[s+'.Heel'],mk[s+'.Toe.Tip'];ok=~np.isnan(h[:,0]);
        H=ip(tt,tm,h);O=ip(tt,tm,to);L=np.median(np.linalg.norm(to-h,axis=1));ax=(O-H)/np.linalg.norm(O-H,axis=1)[:,None]
        # force averaged over one clip frame (1/30 s)
        f=np.array([F[s][np.abs(T-x)<=1/60+1e-6].mean(0) for x in tt])/BW
        c=[]
        for x in tt:
            k=np.abs(T-x)<=1/60+1e-6;w_=np.maximum(F[s][k][:,1],0);w_=np.where(w_>.03*BW,w_,0);c.append((P[s][k]*w_[:,None]).sum(0)/w_.sum() if w_.sum()>0 else [np.nan]*3)
        c=np.array(c);u=((c-H)*ax).sum(1)/L;lat=np.cross(ax,[0,1,0]);lat/=np.linalg.norm(lat,axis=1)[:,None];v=-((c-H)*lat).sum(1)/L # lat = subject's right
        X=np.c_[f[:,0],-f[:,2],f[:,1],u,v] # forward, left, up
        X[X[:,2]<.03,:3]=0
        b=(np.arange(6)+1)/7.;b=b*b*(3-2*b);Y=X[6:].copy();a,e=X[:6],Y[-6:]  # last six frames fade into the lead-in
        for k in range(6):
            fa,fe=a[k],Y[N-6+k];r=(1-b[k])*fe[:3]+b[k]*fa[:3]
            q=np.nanmean([fe[3:],fa[3:]],0) if np.isnan(fe[3]) or np.isnan(fa[3]) else (1-b[k])*fe[3:]+b[k]*fa[3:]
            Y[N-6+k]=np.r_[r,q]
        out[cid][s]=[[round(float(z),3) if z==z else 0 for z in r] for r in Y];print(s,'foot',round(L));print(np.round(Y[:,[0,1,2,3,4]],2).tolist())
json.dump(out,open('grf.json','w'))
