from lib import *;d=D('d0');X=d.X;xs=X[sl(SKIN)];fs=tri(SKIN);SD=np.load(H+'d0/sd.npy')
MU=[k for k,p in enumerate(P) if p['s'] in('muscle','bone')];Vm=np.concatenate([X[sl(k)] for k in MU]);Fm=np.concatenate([tri(k)+o for k,o in zip(MU,np.cumsum([0]+[P[k]['v'] for k in MU]))])
inn=lambda Q:np.abs(wn(Q,xs,fs))>.5
for k in (1214,1213,830,935,1106):
    x=X[sl(k)];s=SD[sl(k)];print(nm(k));e=1 if x[:,0].mean()>0 else -1
    for z in range(700,812,6):
        m=(np.abs(x[:,2]-z)<2)&(np.abs(x[:,0])<40)&(x[:,1]<-110)
        if not m.any():continue
        # clusters by x
        c=x[m];sg=s[m];ctr=c.mean(0);r=[]
        for dv in ([0,1,0],[0,0,-1],[-e,0,0],[-e*.7,.7,0]):
            dv=np.array(dv,float);T=np.arange(0,25,.5);q=ctr+np.outer(T,dv);i=inn(q);r.append(T[i.argmax()] if i.any() else None)
        print(f"  z{z} n{m.sum()} keskus {ctr.round().astype(int).tolist()} hajonta {np.ptp(c,0).round().astype(int).tolist()} ulkona max {sg.max():.1f} min {sg.min():.1f}; matka ihon alle taakse {r[0]} alas {r[1]} keskelle {r[2]} viistoon {r[3]}")
