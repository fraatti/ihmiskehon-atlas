from mm import *
import pickle
def cycles(P,s,e,r,n):
    X=P[s:e]; y,N=reps(X,r); alt=n in('bicep_curls','lunges')
    # best period by autocorrelation of all joints
    F=lpf(X,5); f=(F-F.mean(0)).reshape(len(F),-1); L0=len(X)/r*(2 if alt else 1); best=None
    for N in range(int(L0*.8),int(L0*1.25)+1):
        if N>=len(f)*.6: break
        d=((f[N:]-f[:-N])**2).sum(1).mean()
        if best is None or d<best[0]: best=(d,N)
    return F,y,best[1]
def average(n,ws,K=64,maxsets=99):
    """time-normalised mean cycle over all good sets; returns joints (K,17,3), median duration in frames"""
    R=[];D=[];src=set(); alt=n in('bicep_curls','lunges'); ref=None; W=[]
    for w,P,sets in ws:
        for s,e,r,m in sets:
            if m!=n or e>len(P): continue
            F,y,N=cycles(P,s,e,r,n)
            # heading: mean hip axis (standing) -> +x left
            h=(F[:,4]-F[:,1]).mean(0); a=np.arctan2(h[1],h[0]); c,q=np.cos(-a),np.sin(-a); F=F@np.array([[c,-q,0],[q,c,0],[0,0,1]]).T
            if n in('pushups','situps'): # hip axis is unreliable when lying: head-feet axis -> front/back
                v=(F[:,8]-(F[:,3]+F[:,6])/2).mean(0); a=np.arctan2(v[1],v[0]); d=(-np.pi/2 if n=='pushups' else np.pi/2)-a; c,q=np.cos(d),np.sin(d); F=F@np.array([[c,-q,0],[q,c,0],[0,0,1]]).T
            i=0
            while i+N<=len(F):
                t=np.linspace(0,N,K,endpoint=False)+i; k=np.clip(t.astype(int),0,len(F)-2); u=(t-k)[:,None,None]; R.append(F[k]*(1-u)+F[k+1]*u); D.append(N); W.append((w,s)); i+=N
    R=np.array(R); src=sorted({w for w,_ in W})
    # align phases to a running mean by cyclic shift, starting from the medoid
    mean=R[len(R)//2]
    for it in range(6):
        out=[]
        for x in R:
            fx=np.fft.fft((x-x.mean(0)).reshape(K,-1),axis=0); fm=np.fft.fft((mean-mean.mean(0)).reshape(K,-1),axis=0); cc=np.fft.ifft((fm*fx.conj()).sum(1)).real; out.append(np.roll(x,int(cc.argmax()),0))
        out=np.array(out); d=np.sqrt(((out-mean)**2).sum((2,3)).mean(1)); keep=d<=np.median(d)*1.3; mean=np.median(out[keep],0)
    print(n,'reps',len(R),'kept',int(keep.sum()),'workouts',src,'cycle s',np.median(D)/30,'spread mm',round(float(np.sqrt(((out[keep]-mean)**2).sum(-1).mean())))); return mean,float(np.median(D)),int(keep.sum()),src
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    ws=pickle.load(open('mmws.pkl','rb')); A={n:average(n,ws) for n in ORD}; pickle.dump(A,open('mmavg.pkl','wb')); K=10
    fig,ax=plt.subplots(20,K,figsize=(16,36))
    for i,n in enumerate(ORD):
        M=A[n][0]
        for k in range(K):
            p=M[k*64//K]; z=min(p[3,2],p[6,2])
            for v,(u,sg) in enumerate(((1,-1),(0,1))):
                x=ax[2*i+v,k]
                for a,b in BN: x.plot([sg*p[a,u],sg*p[b,u]],[p[a,2],p[b,2]],c='#d22' if b in(1,2,3,14,15,16) else '#15c' if b in(4,5,6,11,12,13) else '#333',lw=1.6)
                x.set_aspect('equal');x.set_xlim(-1000,1000);x.set_ylim(-1000,1050);x.axis('off')
                if v==0:x.set_title(n if k==0 else '',fontsize=7)
    plt.subplots_adjust(0,0,1,.99,0,0);plt.savefig('m1.png',dpi=55)
