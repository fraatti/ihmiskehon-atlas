"""evens a lumpy muscle: python tasoita.py id,id [mm] (right side ids; env SILTA=ids: thin bridges between two bellies are cut)
Hollows, holes and grooves fill only where no other part is; bumps go down; thin tendons and the places that lie on bone stay; the volume is kept."""
import sys,os;ids=sys.argv[1].split(',');S0=float(sys.argv[2]) if len(sys.argv)>2 else 1.5;RO=float(os.environ.get('AVAUS','0'));SILTA=os.environ.get('SILTA','').split(',')
sys.argv=['x','hand'];from verkot import attrs;import siisti_apu as S;from siisti_apu import *;from kasvu import _vox;import scipy.sparse as sp,fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as G_,label,binary_dilation as bd
h=.3
for i in ids:
    v0,f0=V[i],F[i];lo=v0.min(0)-3.5;n=np.ceil((v0.max(0)+3.5-lo)/h).astype(np.int64);hi=lo+n*h;A=_vox(v0,f0,lo,h,n);vol0=A.sum();BL=np.zeros_like(A);BO=np.zeros_like(A)
    for m in M:
        if m['s'] in os.environ.get('OHITA','').split(',') or m['id']==i or m['s'] in('skin','iho') or m['v']==0 or 'iho' in m['n'].lower() and m['s'] not in('muscle','bone'): continue
        if m['id']==L[(B[i]['n'],'L')]: continue
        x,t=shape(m);o1=OFF['hand' if v0[:,2].mean()>500 else 'foot']
        for sd,x1 in((0,x),(1,(x+o1)*MIR)): # the twin's neighbours too, as the left muscle is the mirror image
            a,b=x1.min(0),x1.max(0)
            if (b<lo).any() or (a>hi).any(): continue
            q=_vox(x1,t,lo,h,n);BL|=q
            if m['s'] in('bone','cart') and not sd: BO|=q
    BL&=~A;free=edt(~BL)*h # room to the neighbours
    if i in SILTA:
        op=edt(~(edt(A)*h>1.3))*h<=1.3;l,k=label(op&A);sz=np.bincount(l.ravel());big=[c for c in range(1,k+1) if sz[c]*h**3>250];thin=A&~op;tl,tk=label(thin,np.ones((3,3,3)));cut=0
        for c in range(1,tk+1):
            r=np.unique(l[bd(tl==c,iterations=1)]);r=[x for x in r if x in big]
            if len(r)>1: # keep what lies near its own belly, cut the middle
                d=[edt(l!=x)*h for x in r];s=np.sort(d,0);A&=~((tl==c)&(s[1]-s[0]<1.2));cut+=1
        l,k=label(A);sz=np.bincount(l.ravel());A&=np.isin(l,[c for c in range(1,k+1) if sz[c]*h**3>8]);print('siltoja',cut,'lihasvatsoja',len(big))
    if RO: # tongues and hooks that the old muscle did not have go, the rest takes their room back
        o_=_vox(*mesh(B[i]),lo,h,n);op=edt(~(edt(A)*h>RO))*h<=RO;N_=A&(op|(edt(~o_)*h<.9));l,k=label(N_);sz=np.bincount(l.ravel());N_&=np.isin(l,[c for c in range(1,k+1) if sz[c]*h**3>20 or (o_&(l==c)).sum()*h**3>4]);print('pois %.2f cm3'%((A&~N_).sum()*h**3/1000));A=N_;l,k=label(A);sz=np.bincount(l.ravel());bg=[c for c in range(1,k+1) if sz[c]*h**3>60];ST=A&(edt(~o_)*h<.9)
        if len(bg)>1 and i in SILTA: d=np.sort([edt(l!=c)*h for c in bg],0);BL|=(d[1]-d[0]<.9)&~A;print('lihasvatsoja',len(bg))
        free=np.minimum(edt(~BL)*h,9.)
    for ps in range(int(os.environ.get('KERRAT','1'))):
        th=G_(np.where(A,edt(A)*h,0),2./h)/np.maximum(G_(A.astype(float),2./h),1e-3);keep=np.clip((1.5-th)/.6,0,1) # thin: as it is
        keep=np.maximum(keep,np.clip(1.2-edt(~BO)*h,0,1)*.8);keep=G_(np.where(A,keep,0),1./h)/np.maximum(G_(A.astype(float),1./h),1e-3);keep=np.clip(keep,0,1)
        a=A.astype(np.float32);f1=G_(a,.35/h);f2=G_(a,S0/h);f=keep*f1+(1-keep)*f2;ok=free>.25
        lv0,lv1=.15,.75
        for _ in range(14):
            lv=(lv0+lv1)/2;s=(f+.5-(keep*.5+(1-keep)*lv)>.5)&(ok|A);lv0,lv1=(lv,lv1) if s.sum()>vol0 else (lv0,lv)
        s=s&~BL|(ST if RO else False);A=s;print('  kierros',ps+1,'%.2f'%(A.sum()*h**3/1000),end='')
        if A.sum()>.985*vol0: break
    print()
    if os.environ.get('PUOLI'): # only the side seen from outside changes, the deep side with its vessels stays
        A0=_vox(v0,f0,lo,h,n);ix=np.arange(n[0])[:,None,None];c=A0.sum(0).astype(float);md=G_((A0*ix).sum(0),3/h)/np.maximum(G_(c,3/h),1e-3);md=np.where(G_(c,3/h)>.5,md,n[0]);s=np.where(ix>md[None]+float(os.environ['PUOLI'])/h,s,A0);print('puoli',A0.sum()*h**3/1000,s.sum()*h**3/1000)
    s&=~BL;l,k=label(s);sz=np.bincount(l.ravel());s&=np.isin(l,[c for c in range(1,k+1) if sz[c]*h**3>(150 if RO else 8) and (not RO or (ST&(l==c)).sum()*h**3>5)])
    p,t,_,_=marching_cubes(np.pad(G_(s.astype(np.float32),.8),1),.5);v=lo+(p-1+.5)*h;t=t.astype(int)
    E=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);D=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();D=((D+D.T)>0).astype(float);D=sp.diags(1/np.asarray(D.sum(1)).ravel())@D
    for r in range(15): v=v+.5*(D@v-v);v=v-.53*(D@v-v)
    if (v[t[:,0]]*np.cross(v[t[:,1]],v[t[:,2]])).sum()<0: t=t[:,::-1]
    goal=len(f0)
    for ag in (4,6,7,8):
        if len(t)<goal*1.1: break
        v,t=fs.simplify(np.array(v,np.float32,order='C'),np.array(t,np.int32,order='C'),target_reduction=1-goal/len(t),agg=ag)
    v=v.astype(float);t=t.astype(int);j=L[(B[i]['n'],'L')];off=OFF['hand' if v[:,2].mean()>500 else 'foot'];e=np.linalg.norm(v-0,axis=1)
    for k,x,y in((i,v,t),(j,v*MIR-off,t[:,::-1])):
        raw,w1=attrs(B[k],x,y);z=Z[k];z.update(V=x.round(3).ravel().tolist(),raw=raw.ravel().tolist(),W=w1.ravel().tolist(),F=y.ravel().tolist());json.dump(z,open('osat/%s.json'%k,'w'));json.dump(z,open('varm/osat4/%s.json'%k,'w'))
    print(i,B[i]['n'],len(f0),'->',len(t),'tilavuus %.2f -> %.2f'%(vol(v0,f0),vol(v,t)),'kappaleita',label(s)[1],flush=True)
