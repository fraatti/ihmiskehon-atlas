# 1: which flesh belongs to an arm; the contact surface between arm and trunk; body volume with a slit along it
from vox import *;import pickle,time,re,pyamg,scipy.sparse as sp;from scipy import ndimage as nd
W=nainen();t0=time.time();h=3.;sk=[p for p in W['parts'] if p['en']=='skin'][0];o,n=grid(sk['V'],h);occ=fill(sk['V'],sk['F'],o,h,n);print(n,occ.sum(),time.time()-t0)
def lap(mask,fix,val): # harmonic function inside mask with fixed cells
    free=mask&~fix;ix=-np.ones(mask.shape,int);ix[free]=np.arange(free.sum());N=int(free.sum());b=np.zeros((N,)+val.shape[3:]);dg=np.zeros(N);I=[];J=[]
    for ax in range(3):
        for s in(1,-1):
            r=np.roll(ix,-s,ax);rf=np.roll(fix&mask,-s,ax);rv=np.roll(val,-s,ax)
            a=ix[free];q=r[free];g=q>=0;I.append(a[g]);J.append(q[g]);dg[a[g]]+=1;k=rf[free];b[a[k]]+=rv[free][k];dg[a[k]]+=1
    dg+=1e-6;I=np.concatenate(I);J=np.concatenate(J);A=sp.csr_matrix((-np.ones(len(I)),(I,J)),(N,N))+sp.diags(dg);ml=pyamg.smoothed_aggregation_solver(A,max_coarse=500);B=b.reshape(N,-1);X=np.stack([ml.solve(B[:,k],tol=1e-5,accel='cg') if B[:,k].any() else np.zeros(N) for k in range(B.shape[1])],1).reshape(b.shape);out=np.where((fix&mask).reshape(mask.shape+(1,)*(val.ndim-3)),val,0.);out[free]=X;return out
if __name__=='__main__':
    ARM=re.compile(r'humerus|radius|ulna|carpal|scaphoid|lunate|triquetral|pisiform|trapezi(um|oid)|capitate|hamate|phalanx of (left|right) (thumb|index|middle|ring|little)|biceps brachii|brachialis|triceps|forearm');NO=re.compile('^skin$|subcutaneous fat|deltoid|axillary|pectoralis|latissimus|spinatus|subscap|clavicle')
    lab=np.zeros(n,np.uint8)
    for p in W['parts']:
        a=ARM.search(p['en']) and not NO.search(p['en'])
        if NO.search(p['en']) and not re.search('latissimus|pectoralis|subscap|infraspin',p['en']):continue
        f=fill(p['V'],p['F'],o,h,n)&occ
        if a:lab[f]=2
        else:lab[f&(lab==0)]=1
    # thin parts: their own points too
    for p in W['parts']:
        if p['s']=='bone':q=np.round((p['V']-o)/h).astype(int);lab[tuple(q.T)]=2 if ARM.search(p['en']) else 1
    occ|=lab>0;u=lap(occ,lab>0,(lab==2).astype(float));print('u',time.time()-t0);np.savez_compressed('u.npz',u=u.astype('f4'),occ=occ,lab=lab,o=o,h=h)
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;fig,ax=plt.subplots(2,5,figsize=(28,8));ax=ax.ravel()
    for a,z in zip(ax,(1400,1350,1300,1250,1200,1100,1050,1000,960,920)):
        k=int((z-o[2])/h);m=np.where(occ[:,:,k],u[:,:,k],np.nan);a.imshow(m.T,origin='lower',cmap='coolwarm');a.contour(lab[:,:,k].T,[.5,1.5],colors='k',linewidths=.4);a.contour(np.nan_to_num(m).T,[.5],colors='lime',linewidths=1);a.set_title(z)
    plt.tight_layout();plt.savefig('u.png',dpi=60)
