import numpy as np,glob,os,sys
from scipy.signal import find_peaks,butter,filtfilt
S='/tmp/claude-0/s/453578437598/scratchpad/ext_src/mm/mm/mm-fit/'
MIR=[0,4,5,6,1,2,3,7,8,9,10,14,15,16,11,12,13]
BN=[(0,1),(1,2),(2,3),(0,4),(4,5),(5,6),(0,7),(7,8),(8,9),(9,10),(8,11),(11,12),(12,13),(8,14),(14,15),(15,16)]
def rotv(a,b): # rotation taking a to b
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def lpf(x,fc=5): b,a=butter(2,fc/15); return filtfilt(b,a,x,axis=0)
def load(w):
    a=np.load(S+f'{w}/{w}_pose_3d.npy'); P=a[:,:,1:].transpose(1,2,0); fr=a[0,:,0]; L=[l.strip().split(',') for l in open(S+f'{w}/{w}_labels.csv')]; sets=[(int(s)-int(fr[0]),int(e)-int(fr[0]),int(r),n) for s,e,r,n in L if int(s)>=fr[0]]
    # camera pitch: standing body axis (ankles to thorax) in the lateral raises / presses must be vertical
    U=[]
    for s,e,r,n in sets:
        if n=='bicep_curls' and e<len(P): X=P[s:e]; U.append(np.median(X[:,8]-(X[:,3]+X[:,6])/2,0))
    u=np.mean(U,0); T=rotv(u,np.array([0,-.05,1.])) ; return P@T.T,sets,np.degrees(np.arctan2(-u[1],u[2]))
def reps(X,n):
    """cut into cycles that start in the rest posture; returns list of (i,j)"""
    F=lpf(X-X[:,:1],4).reshape(len(X),-1); F=F-F.mean(0); u,s,v=np.linalg.svd(F,full_matrices=False); y=u[:,0]*s[0]; N=len(X)/n
    k=int(N*.15); 
    if np.median(np.abs(y-np.percentile(y,5)))>np.median(np.abs(y-np.percentile(y,95))): y=-y # most time is spent near rest
    return y,N
ORD='bicep_curls dumbbell_shoulder_press lateral_shoulder_raises dumbbell_rows tricep_extensions lunges squats pushups situps jumping_jacks'.split()
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    ws=[]
    for w in sorted(os.listdir(S)):
        try: P,sets,t=load(w); print(w,len(P),'tilt',round(t,1)); ws.append((w,P,sets))
        except Exception as e: print(w,'ERR',str(e)[:80])
    import pickle; pickle.dump(ws,open('mmws.pkl','wb'))
    fig,ax=plt.subplots(len(ORD),1,figsize=(16,20))
    for i,n in enumerate(ORD):
        for j,(w,P,sets) in enumerate(ws[:5]):
            q=[s for s in sets if s[3]==n and s[1]<len(P)]; 
            if q: s,e,r,_=q[0]; y,N=reps(P[s:e],r); ax[i].plot(y/np.abs(y).max()+j*2.2)
        ax[i].set_title(n,fontsize=8)
    plt.tight_layout();plt.savefig('m0.png',dpi=60)
