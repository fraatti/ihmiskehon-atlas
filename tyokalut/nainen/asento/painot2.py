# 2: slit between arm and trunk, then how much every point of flesh follows each bone (harmonic weights inside the body)
from jako import *;import scipy.ndimage as nd
Z=np.load('u.npz');u,occ,lab,o,h=Z['u'],Z['occ'],Z['lab'],Z['o'],float(Z['h']);t0=time.time()
G,own=pickle.load(open('pose.pkl','rb'));N=['body']+[k+s for s in'RL' for k in('clav','scap','hum','ulna','rad','hand','leg','foot')];ix={k:i for i,k in enumerate(N)};n=occ.shape
z=o[2]+h*np.arange(n[2]);ZA=1350.;arm=(u>.5)&occ;below=np.zeros(n,bool);below[:,:,z<ZA]=True
fix=np.zeros(n,bool);g=np.zeros(n,np.int16)
import re
FIX=lambda p:p['s'] in('heart','resp','digest','uro','endo','nerve','fatv','tooth','sense') or p['s']=='cart' and re.search('disc|costal',p['en']) or p['s']=='bone' and p['en'] not in own
def key(p):
    if p['en'] in own:
        k=own[p['en']];return ix['hand'+k[-1]] if k[:-1] in('mc1',) or re.match(r'f\d[pmd]',k) else ix[k]
    return 0 if FIX(p) else None
for p in W['parts']:
    k=key(p)
    if k is None:continue
    m=fill(p['V'],p['F'],o,h,n);q=np.round((p['V']-o)/h).astype(int);m[tuple(q.T)]=True
    if k==0:m&=~fix
    g[m]=k;fix|=m
occ|=fix;arm=np.where(fix&below,np.isin(g,[ix[k+s] for s in'RL' for k in('hum','ulna','rad','hand')]),arm)
# the legs lie against each other at the knees and heels: which leg a cell belongs to comes from the first solution
W1=np.load('w.npz');lw=W1['w'];iL=[ix['legL'],ix['footL']];iR=[ix['legR'],ix['footR']];LL=lw[...,iL].astype(float).sum(3);RR=lw[...,iR].astype(float).sum(3);_=nd.distance_transform_edt((LL+RR)<20,return_distances=False,return_indices=True);u2=(LL/np.maximum(LL+RR,1))[tuple(_)];u2=nd.gaussian_filter(u2,1.);ZL=700.;belowL=np.zeros(n,bool);belowL[:,:,z<ZL]=True;legL=u2>.5
if not __import__('os').path.exists('u2.npz') :np.savez('u2.npz',u=u2,o=o,h=h)
# slit: cells of the two sides are not neighbours below the armpit
val=np.zeros(n+(len(N),),np.float32);val[fix,g[fix]]=1
def lap2(mask,fix,val,side,z0,z1,leg):
    s=slice(z0,z1);mask,fix,val,side,bl,leg,bL=mask[:,:,s],fix[:,:,s],val[:,:,s],side[:,:,s],below[:,:,s],leg[:,:,s],belowL[:,:,s];free=mask&~fix;ix_=-np.ones(mask.shape,int);ix_[free]=np.arange(free.sum());M=int(free.sum());K=[k for k in range(val.shape[3]) if val[...,k].any()];b=np.zeros((M,len(K)));dg=np.zeros(M)+1e-7;I=[];J=[]
    for ax in range(3):
        for d in(1,-1):
            ok=np.roll(mask,-d,ax)&((np.roll(side,-d,ax)==side)|~(bl&np.roll(bl,-d,ax)))&((np.roll(leg,-d,ax)==leg)|~(bL&np.roll(bL,-d,ax)));r=np.where(ok,np.roll(ix_,-d,ax),-1);rf=np.roll(fix,-d,ax)&ok;a=ix_[free];q=r[free];e=q>=0;I.append(a[e]);J.append(q[e]);dg[a[e]]+=1;k=rf[free]
            rv=np.roll(val,-d,ax)[free][k][:,K];b[a[k]]+=rv;dg[a[k]]+=1
    I=np.concatenate(I);J=np.concatenate(J);A=sp.csr_matrix((-np.ones(len(I)),(I,J)),(M,M))+sp.diags(dg);ml=pyamg.smoothed_aggregation_solver(A,max_coarse=500);print('tuntemattomia',M,time.time()-t0,flush=True)
    from concurrent.futures import ThreadPoolExecutor as TP
    X=list(TP(4).map(lambda k:ml.solve(b[:,k],tol=1e-4,accel='cg'),range(len(K))));out=val.copy();f=np.zeros((M,val.shape[3]),np.float32);f[:,K]=np.stack(X,1);out[free]=f;return out
zc=int((900-o[2])/h) # arms above, legs below; both see the pelvis at the border
out=lap2(occ,fix,val,arm,0,n[2],legL);s=out.sum(3);out/=np.maximum(s,1e-6)[...,None]
# cells outside take the nearest inside of the same side
np.savez('w2.npz',leg=legL,w=(out*255).round().astype(np.uint8),occ=occ,arm=arm,g=g,fix=fix,o=o,h=h,N=np.array(N));print('valmis',time.time()-t0)
