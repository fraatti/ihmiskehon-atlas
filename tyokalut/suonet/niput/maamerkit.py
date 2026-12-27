# maamerkit.py <dirs>: textbook side of landmarks, both sides of the body, before and after
import sys,re;from verkko import *
g=lambda n,e:next(k for k,p in enumerate(P) if p['n']==n and p['e']==e)
def at(X,k,z,big=True,near_=None): # centre of the largest section of part k at height z
    x=X[sl(k)];m=np.abs(x[:,2]-z)<4
    if m.sum()<3:return np.array([np.nan]*3)
    q=x[m]
    if near_ is not None:q=q[np.linalg.norm(q[:,:2]-near_[:2],axis=1)<np.linalg.norm(q[:,:2]-near_[:2],axis=1).min()+6]
    return q.mean(0)
def ext(X,k,z,ax,f,x0=None,w=99): x=X[sl(k)];m=(np.abs(x[:,2]-z)<6);m&=(np.abs(x[:,0]-x0)<w) if x0 is not None else True;return f(x[m,ax]) if m.any() else np.nan
for dn in sys.argv[1:]:
    X=D(dn).X;R=[];t=lambda s,ok,v='':R.append((s,bool(ok),v))
    for e,s in(('L',1),('R',-1)):
        A,V,N=g('Polvitaivevaltimo',e),g('Polvitaivelaskimo',e),g('Säärihermo',e);T,F,Fe=g('Sääriluu',e),g('Pohjeluu',e),g('Reisiluu',e);a=at(X,A,400,near_=np.array([82*s,-42,0]));v=at(X,V,400,near_=a);n=at(X,g('Iskiashermo',e),430) if False else at(X,N,400,near_=a)
        t(e+' polvitaive: valtimo sääriluun takana (z 385)',at(X,A,385)[1]>ext(X,T,385,1,np.max,at(X,A,385)[0],8),'%.1f'%(at(X,A,385)[1]-ext(X,T,385,1,np.max,at(X,A,385)[0],8)));t(e+' polvitaive edestä taakse valtimo, laskimo, hermo',a[1]<v[1]<n[1],'%.0f %.0f %.0f'%(a[1],v[1],n[1]))
        M=g('Säären luuvälikalvo',e);E_=g('Etummainen säärivaltimo',e)
        for z in(200,250,300):
            q=at(X,E_,z);xm=X[sl(M)];c=xm[np.abs(xm[:,2]-z)<6];my=np.interp(q[0]*s,*(lambda o:(c[o,0]*s,c[o,1]))(np.argsort(c[:,0]*s)));t(e+' etummainen säärivaltimo kalvon edessä, luiden välissä z %d'%z,q[1]<my and ext(X,T,z,0,lambda u:np.median(u))*s<q[0]*s<ext(X,F,z,0,lambda u:np.median(u))*s,'%.1f mm'%(my-q[1]))
        q=at(X,g('Pinnallinen pohjehermo',e),250,near_=np.array([115*s,-75,250]));t(e+' pinnallinen pohjehermo pohjeluun ulko/etupuolella z 250',q[0]*s>np.median(X[sl(F)][np.abs(X[sl(F)][:,2]-250)<6][:,0])*s or q[1]<np.median(X[sl(F)][np.abs(X[sl(F)][:,2]-250)<6][:,1]),str(q.round()))
        U=g('Virtsanjohdin',e);PS=g('Iso lannelihas',e)
        for z in(980,1010):q=at(X,U,z);t(e+' virtsanjohdin lannelihaksen edessä z %d'%z,not q[1]>ext(X,PS,z,1,np.min,q[0],5),'%.1f'%(ext(X,PS,z,1,np.min,q[0],5)-q[1]))
        h,a,v=[at(X,g(n_,e),835,near_=np.array([p_*s,-140,835])) for n_,p_ in(('Reisihermo',68),('Reisivaltimo',47),('Reisilaskimo',35))];v=at(X,g('Ulompi lonkkalaskimo',e),835,near_=np.array([35*s,-140,835])) if np.isnan(v[0]) else v;t(e+' nivustaive ulkoa sisään hermo, valtimo, laskimo',h[0]*s>a[0]*s>v[0]*s,'%.0f %.0f %.0f'%(h[0]*s,a[0]*s,v[0]*s))
        G_=g('Iso ihonalainen alaraajan laskimo',e);q=at(X,G_,75);mm=ext(X,T,75,1,np.min);t(e+' iso ihonalainen laskimo sisäkehräksen edessä',q[1]<np.median(X[sl(T)][np.abs(X[sl(T)][:,2]-75)<6][:,1]),str(q.round()))
        q=at(X,N,75,near_=np.array([60*s,-40,75]));t(e+' säärihermo sisäkehräksen takana',q[1]>np.median(X[sl(T)][np.abs(X[sl(T)][:,2]-75)<6][:,1]),str(q.round()))
        IS=g('Iskiashermo',e);AM=g('Iso lähentäjälihas',e);BF=g('Kaksipäinen reisilihas, pitkä pää',e)
        for z in(600,650,700):q=at(X,IS,z,near_=np.array([68*s,-62,z]));t(e+' iskiashermo ison lähentäjän takana z %d'%z,q[1]>ext(X,AM,z,1,np.max,q[0],5)-1,'%.1f'%(q[1]-ext(X,AM,z,1,np.max,q[0],5)))
        HU=g('Olkaluu',e);xh=X[sl(HU)];c=xh[np.abs(xh[:,2]-1200)<6].mean(0);q=at(X,g('Värttinähermo',e),1200,near_=c);t(e+' värttinähermo olkaluun takana z 1200',q[1]>c[1],'%.0f'%(q[1]-c[1]))
        c=xh[np.abs(xh[:,2]-1060)<8];me=c[c[:,0]*s<np.percentile(c[:,0]*s,15)].mean(0);q=at(X,g('Kyynärhermo',e),1060,near_=me);t(e+' kyynärhermo sisänastan takana',q[1]>me[1],'%.0f'%(q[1]-me[1]))
        cl=X[sl(g('Solisluu',e))];sv=at(X,g('Solislaskimo',e),0) ;x=X[sl(g('Olkavarren ja pään laskimo',e))];q=x[np.abs(x[:,2]-1345)<5].mean(0);c=cl[np.abs(cl[:,0]-q[0])<5];t(e+' olkavarren ja pään laskimo solisluun takana',not len(c) or q[1]>np.median(c[:,1]),'%.0f'%(q[1]-np.median(c[:,1])) if len(c) else '')
        RI=[k for k,p in enumerate(P) if p['e']==e and re.fullmatch(r'([3-9]|10)\. kylkiluu',p['n'])] if 're' in globals() else []
        for nm_ in('Kylkivälilaskimot','Kylkivälivaltimot','Kylkivälihermot'):
            y=X[sl(g(nm_,e))];lo=hi=0
            for k in RI: # below or above the nearest rib
                b=X[sl(k)];tt=cKDTree(b);a_,j=tt.query(y);m=(a_<7)&(np.abs(y[:,0])>45);ctr=np.array([b[np.linalg.norm(b-b[i],axis=1)<9].mean(0)[2] for i in np.unique(j[m])]) if m.any() else [];mp=dict(zip(np.unique(j[m]),ctr));dz=np.array([y[i,2]-mp[j[i]] for i in np.flatnonzero(m)]);lo+=(dz<0).sum();hi+=(dz>=0).sum()
            t(e+' '+nm_+' lähimmän kylkiluun keskikohdan alapuolella',lo>hi,'%.0f %%'%(100*lo/max(1,lo+hi)))
    print(dn,'kunnossa',sum(r[1] for r in R),'/',len(R));print('  EI:',[(r[0],r[2]) for r in R if not r[1]]);print('  arvoja:',[(r[0],r[2]) for r in R if 'kylkiluun' in r[0] or 'polvitaive: ' in r[0] or 'virtsan' in r[0] or 'iskias' in r[0]])
