"""ote_tarkistus.py dirs…: bar on the back in the squat (distance of the surface from the bar's surface, mm, + = gap), hands on the bar, attachments"""
import sys;from lib import *
B,N=poses();BAR={'muscle':(26,1360),'skin':(40,1360)}
OLD=load('d0')
for d in sys.argv[1:]:
    o=load(d);print('==',d)
    for v in('muscle','skin'):
        ks=[o.k['FMA7163']] if v=='skin' else [k for k,p in enumerate(o.P) if p['s']=='muscle' and 'trapezius' in p['en']]
        R=[]
        for i,q in enumerate(N):
            if q[0]!='kyykky' or q[2]!=v: continue
            P=B[i];c=P[GI['chest']];r=[]
            for k in ks:
                f=tri(o,k);y=pose(o.X[sl(o,k)],o.W[sl(o,k)],P);y=np.concatenate([y,y[f].mean(1),(y[f[:,0]]+y[f[:,1]])/2,(y[f[:,1]]+y[f[:,2]])/2]);l=(y-c[:,3])@c[:,:3];m=abs(l[:,0])<170;r.append(np.c_[l[m,0],np.hypot(l[m,1]-BAR[v][0],l[m,2]-BAR[v][1])-14])
            r=np.concatenate(r);R.append([r[:,1].min()]+[r[(r[:,0]>a)&(r[:,0]<a+34),1].min() for a in range(-170,170,34)])
        R=np.array(R);print(v,'bar-surface gap, min over |x|<170, per frame',R[:,0].round(1),'| across the bar',np.median(R[:,1:],0).round(1))
    ch=0
    for k,p in enumerate(o.P):
        x=o.X[sl(o,k)];m=(x[:,2]<785)&(abs(x[:,0])>200);ch+=(dense(o.W[sl(o,k)][m])!=dense(OLD.W[sl(o,k)][m])).any(1).sum()
    print('hand vertices with other weights than before',ch)
