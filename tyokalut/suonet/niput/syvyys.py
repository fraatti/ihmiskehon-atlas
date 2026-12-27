# syvyys.py <dirs>: how deep the walls of vessels and nerves are inside each other
import sys;from verkko import *;from saannot import *
SY=('artery','vein','nervep');KS=[k for k,p in enumerate(P) if p['s'] in SY];Q0=np.concatenate([np.arange(VO[k],VO[k+1]) for k in KS]);own=OW[Q0];s_=np.array([p['s'] for p in P])
grp=dict(kylki=('kylkiväli',(1,1)),polvi=('polvitaive|säärihermo|yhteinen pohje',0),sääri=('sääri|pohje',0))
for dn in sys.argv[1:]:
    X=D(dn).X;r=[]
    for a in KS:
        v=X[sl(a)];i=np.flatnonzero(((X[Q0]>v.min(0))&(X[Q0]<v.max(0))).all(1)&(s_[own]!=s_[a]))
        if len(i):
            i=i[np.abs(wn(X[Q0[i]],v,tri(a)))>.5]
            if len(i):r+=[(a,own[j],d_) for j,d_ in zip(i,near(X[Q0[i]],v,tri(a))[0])]
    n=[P[a]['n']+'|'+P[b]['n'] for a,b,_ in r];z=np.array([t[2] for t in r]);mv=np.array([liikkuu(a) or liikkuu(b) for a,b,_ in r])
    for g,rx in(('kaikki','.'),('liikkuvat',None),('kylkiväli','kylkiväli.*\|.*kylkiväli'),('polvitaive','(polvitaive|säärihermo).*\|.*(polvitaive|säärihermo)'),('sääri','sääri.*\|.*sääri|pohje.*\|.*sääri|sääri.*\|.*pohje'),('reisi','(reisi|safeen|iskias).*\|.*(reisi|safeen|iskias)')):
        m=mv if rx is None else np.array([bool(re.search(rx,x,re.I)) for x in n]);print(dn,g,'pisteitä',m.sum(),'yli 0,5 mm syvällä',(m&(z>.5)).sum(),'yli 1 mm',(m&(z>1)).sum(),'syvin %.1f'%(z[m].max() if m.any() else 0))
