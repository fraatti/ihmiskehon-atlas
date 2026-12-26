import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/sis/liike')
from moc import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
out=sys.argv[1];K=16;T=sys.argv[2:]
fig,ax=plt.subplots(len(T)*2,K,figsize=(K*1.25,len(T)*3))
for r,t in enumerate(T):
    t,_,w=t.partition(':'); b=Bvh(t); n=len(b.d); a0,a1=(map(int,w.split('-')) if w else (1,n-1)); f=np.linspace(a0,min(a1,n-1),K).astype(int); R,P=b.fk(); P=P/b.leg()
    for c,i in enumerate(f):
        o=P[i,0]
        fw=R[i,0]@np.array([0,-1,0.]); h=np.arctan2(fw[1],fw[0]); fx=np.array([np.cos(h),np.sin(h),0]); lx=np.array([-np.sin(h),np.cos(h),0])
        for v,(u) in enumerate((fx,lx)):
            x=ax[r*2+v,c]
            for p,q in SEG:
                A,Bb=P[i,b.ix[p]],P[i,b.ix[q]]; col='#c33' if 'Right' in q else '#27c' if 'Left' in q else '#333'
                x.plot([(A-o)@u,(Bb-o)@u],[A[2],Bb[2]],c=col,lw=1.3)
            x.set_xlim(-1.3,1.3);x.set_ylim(min(-.1,o[2]-1.5),max(2.5,o[2]+1.3) if o[2]>1.3 else 2.5);x.set_aspect('equal');x.axis('off');x.axhline(0,c='#aaa',lw=.5)
            if v==0:x.set_title(f'{t} {i}' if c==0 else str(i),fontsize=7)
plt.subplots_adjust(0,0,1,.98,0,0);plt.savefig(out,dpi=75)
