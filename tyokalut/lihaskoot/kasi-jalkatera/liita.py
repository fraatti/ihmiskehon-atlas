"""the relief of the drawn old surface (varm/osat26) within a narrow band of the measured shape (varm/osat25), as one clean surface: python liita.py id,...
Other parts are walls wherever the measured shape did not already lie."""
import sys,json;ids=sys.argv[1].split(',');sys.argv=['x','hand'];from verkot import attrs;import siisti_apu as S;from siisti_apu import *;from kasvu import _vox;import scipy.sparse as sp,fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as G_,label
h=.28;rd=lambda k,i:(lambda z:(np.array(z['V']).reshape(-1,3),np.array(z['F']).reshape(-1,3)))(json.load(open('varm/%s/%s.json'%(k,i))));T={i:rd('osat24',i) for i in Z};RR={i:rd('osat26',i) for i in Z if i in MU};SUON={'artery','vein','nervep','nerve','lymf'}
for i in ids:
    tv,tf=T[i];rv,rf=rd('osat26',i);lo=np.minimum(tv.min(0),rv.min(0))-2;hi=np.maximum(tv.max(0),rv.max(0))+2;n=np.ceil((hi-lo)/h).astype(np.int64)
    A=_vox(tv,tf,lo,h,n);R=_vox(rv,rf,lo,h,n);sd=lambda a:np.where(a,edt(a)-.5,.5-edt(~a))*h;BL=np.zeros_like(A);VE=np.zeros_like(A);BO=np.zeros_like(A);OT=np.full(A.shape,-9.,np.float32);hand=tv[:,2].mean()>500;o1=OFF['hand' if hand else 'foot'];tw=L[(B[i]['n'],'L')]
    for m in M:
        if m['id'] in(i,tw) or m['v']==0 or m['s'] in('skin','iho','fat'): continue
        if m['id'] in RR:
            x,t=RR[m['id']]
            if m['e']=='R' and not((x.max(0)<lo).any() or (x.min(0)>hi).any()): OT=np.maximum(OT,sd(_vox(x,t,lo,h,n)))
            continue
        x,t=shape(m)
        if (x.max(0)-x.min(0)).max()>900 : continue
        for x1,t1 in((x,t),((x+o1)*MIR,t[:,::-1])):
            if (x1.max(0)<lo).any() or (x1.min(0)>hi).any(): continue
            q=_vox(x1,t1,lo,h,n)
            if m['s'] in SUON: VE|=q
            else:
                BL|=q
                if m['s']=='bone': BO|=q
    a=sd(A);r=sd(R)
    if i=='FMA37459':
        a5=sd(_vox(*rd('osat25',i),lo,h,n));gr=np.stack(np.meshgrid(*[lo[c]+(np.arange(n[c])+.5)*h for c in range(3)],indexing='ij'),-1);wt=np.exp(-(np.linalg.norm((gr-np.array([-60,-110,25.]))/np.array([1,1.5,1.]),axis=-1)/17)**4);r=r*(1-wt)+a5*wt
    q=BL&~A;w=np.where(q,-1.,edt(~q)*h-.15);w=np.minimum(w,sd(VE)*-1.+np.where(A,3.,.25)) if VE.any() else w
    c0=np.where(OT>-8,(r-OT)/2+.04,9.);f=np.minimum(np.maximum(np.minimum(r,a+2.2),a-.6*np.clip(edt(~BO)*h-1.2,0,9)),c0);w=np.minimum(w,np.where(OT>0,c0+.1,np.minimum(-OT-.02,9.)));v0=int(R.sum())
    s0=0;f=G_(np.clip(f,-1.5,1.5).astype(np.float32),.7)
    for _ in range(25): s=(np.minimum(f+s0,w)>0).sum();s0+=np.clip((v0-s)/v0,-.2,.2)*.6
    g=np.minimum(f+s0,np.clip(w,-1,3));g=G_(g.astype(np.float32),1.);from scipy.ndimage import maximum_filter as MF;th=MF(np.where(A,a,0).astype(np.float32),size=19);ohut=np.clip((1.5-th)/.3,0,1);g=np.maximum(g,np.minimum(G_(np.clip(a,-2,2).astype(np.float32),.5)+.05,c0+.1)-3*(1-ohut));l,c=label(g>0);sz=np.bincount(l.ravel());bad=[k for k in range(1,c+1) if sz[k]*h**3<.02*v0*h**3 and sz[k]*h**3<20]
    g[np.isin(l,bad)]=-.05;p,t,_,_=marching_cubes(np.pad(g,1,constant_values=-1.),0.);v=lo+(p-1+.5)*h;t=t.astype(int);E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);D=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();D=((D+D.T)>0).astype(float);D=sp.diags(1/np.asarray(D.sum(1)).ravel())@D
    for _ in range(10): v=v+.5*(D@v-v);v=v-.53*(D@v-v)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    goal=int(max(B[i]['f'],len(tf))*1.15)
    for ag in(3,5,7,8):
        if len(t)<goal*1.1: break
        v,t=fs.simplify(np.array(v,np.float32,order='C'),np.array(t,np.int32,order='C'),target_reduction=1-goal/len(t),agg=ag)
    v=v.astype(float);t=t.astype(int);print(i,B[i]['n'],'%.2f -> %.2f'%(v0*h**3/1e3,vol(v,t)),'kolmioita',B[i]['f'],len(tf),len(t),'kappaleita',label(A)[1],'->',c-len(bad),flush=True)
    for a_,x,y in((i,v,t),(tw,v*MIR-o1,t[:,::-1])):
        raw,w1=attrs(B[a_],x,y);z=Z[a_];z.update(V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=y.ravel().tolist());json.dump(z,open('osat/%s.json'%a_,'w'));json.dump(z,open('varm/osat4/%s.json'%a_,'w'))
