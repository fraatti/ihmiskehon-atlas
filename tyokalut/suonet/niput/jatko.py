# jatko.py <dir>: the anterior tibial vein, which stops above the ankle, is continued along the measured anterior tibial and dorsalis pedis arteries to the veins of the back of the foot -> ../jatko.json
import p1,cl;from lib import *;import sys;d=D(sys.argv[1]);cl.X=p1.X=d.X;cl.d=p1.d=d;OUT={};xs=d.X[sl(SKIN)];fs=tri(SKIN)
MU=[k for k,p in enumerate(P) if p['s'] in('muscle','bone','lig')]
def seg(k,a,b): # centre line of the artery piece between two points
    best=None
    for L in cl.center(k,None,3.):
        C=np.array([l[0] for l in L]);i=np.linalg.norm(C-a,axis=1).argmin();j=np.linalg.norm(C-b,axis=1).argmin();c=np.linalg.norm(C[i]-a)+np.linalg.norm(C[j]-b)
        if best is None or c<best[0]:best=(c,C[i:j+1] if i<j else C[j:i+1][::-1])
    return best[1]
for e,ve,ar,fo,fv in ((-1,'Z8392a',886,892,977),(1,'Z70449',887,893,978)):
    k=ID[ve];x=d.X[sl(k)];z0=x[:,2].min();en=x[x[:,2]<z0+2.5].mean(0);up=x[(x[:,2]>z0+5)&(x[:,2]<z0+9)].mean(0)
    A=seg(ar,np.array([e*75,-85,104.]),np.array([e*68.5,-77,72.]));B=seg(fo,np.array([e*69.,-77,71]),np.array([e*80.,-137,43]));C=np.vstack([A,B]);
    for _ in range(6):C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);n=near(C,xs,fs);out=n[2]-C;out/=np.linalg.norm(out,axis=1,keepdims=True);side=np.cross(T,out);side/=np.linalg.norm(side,axis=1,keepdims=True)
    if (side[0]*(en-C[0])).sum()<0:side=-side
    ra=1.6;Q=C+side*3.2 # beside the artery: radii of the artery and the vein together
    V=d.X[sl(fv)];tv=cKDTree(V);dd,j=tv.query(Q);cut=len(Q)-1;h=np.linalg.norm(V-Q[-1],axis=1).argmin();end=V[np.linalg.norm(V-V[h],axis=1)<3].mean(0);Q=np.vstack([up*.5+en*.5,en,Q[1:],end])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];t=np.arange(0,s[-1]+2.5,2.5).clip(0,s[-1]);Q=np.stack([np.interp(t,s,Q[:,i]) for i in range(3)],1)
    for _ in range(8):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    r0=np.linalg.norm(x[(x[:,2]>z0+3)&(x[:,2]<z0+9)]-x[(x[:,2]>z0+3)&(x[:,2]<z0+9)].mean(0),axis=1).mean();r0=min(max(r0*.8,.9),1.5);rr=np.full(len(Q),r0)
    for _ in range(4): # stays under the skin
        z,_,cp=sd(Q,xs,fs);dr=Q-cp;dr*=np.where(z>0,-1,1)[:,None];dr/=np.linalg.norm(dr,axis=1,keepdims=True).clip(1e-6);p=np.maximum(0,z+r0+1.)
        for _ in range(6):p[1:-1]=np.maximum(p[1:-1],(p[:-2]+p[2:])/2)
        Q[1:-1]+=(dr*p[:,None])[1:-1]
    z=sd(Q,xs,fs)[0];Va=np.concatenate([d.X[sl(ar)],d.X[sl(fo)]]);Wa=np.concatenate([d.W[sl(ar)],d.W[sl(fo)]]);ga=cKDTree(Va).query(Q)[0]
    bo=[b for b in MU if P[b]['s']=='bone'];Vb=np.concatenate([d.X[sl(b)] for b in bo]);Fb=np.concatenate([tri(b)+o for b,o in zip(bo,np.cumsum([0]+[P[b]['v'] for b in bo]))]);print(P[k]['n'],e,'pituus %.0f mm, säde %.1f, syvyys ihosta %.1f..%.1f, matka valtimon seinään %.1f..%.1f, luun sisällä %d/%d'%(t[-1],r0,-z.max(),-z.min(),ga.min(),ga.max(),(np.abs(wn(Q,Vb,Fb))>.5).sum(),len(Q)),'päät',Q[0].round(),Q[-1].round())
    Tn=np.gradient(Q,axis=0);Tn/=np.linalg.norm(Tn,axis=1,keepdims=True);N0=np.cross(Tn[0],[.3,.5,.8]);K=8;VV=[];NN=[]
    for i in range(len(Q)):
        N0=N0-Tn[i]*(N0@Tn[i]);N0/=np.linalg.norm(N0);b=np.cross(Tn[i],N0);a=np.arange(K)*2*np.pi/K;dd_=np.outer(np.cos(a),N0)+np.outer(np.sin(a),b);VV.append(Q[i]+dd_*rr[i]);NN.append(dd_)
    VV=np.vstack(VV);NN=np.vstack(NN);n=len(Q);F_=[]
    for i in range(n-1):
        for y in range(K):a,b=i*K+y,i*K+(y+1)%K;F_+=[[a,b,a+K],[b,b+K,a+K]]
    for y in range(1,K-1):F_+=[[0,y+1,y],[(n-1)*K,(n-1)*K+y,(n-1)*K+y+1]]
    iv=VO[k]+x[:,2].argmin();R=np.repeat(d.raw[iv][None],len(VV),0).copy();fl0=int(d.raw[iv,6:8].copy().view('<u2')[0]);j=tv.query(Q[-1])[1];fl1=int(d.raw[VO[fv]+j,6:8].copy().view('<u2')[0]);
    R[:,:6]=np.round((VV-LO)/SC*65535).astype('<u2').view('u1').reshape(-1,6);R[:,8:11]=np.round(NN*127).astype('i1').view('u1');f0=int(d.raw[iv,12:14].copy().view('<u2')[0]);f1=int(d.raw[VO[fv]+tv.query(Q[-1])[1],12:14].copy().view('<u2')[0]);U=np.repeat(t/t[-1],K);R[:,12:14]=np.round(f0+(f1-f0)*U).astype('<u2').view('u1').reshape(-1,2) # distance along the vein from the heart
    for z_ in(6,7):R[:,z_]=np.round(d.raw[iv,z_]*(1-U)+d.raw[VO[fv]+tv.query(Q[-1])[1],z_]*U)
    print('   etäisyys sydämestä mm',f0/10,f1/10)
    j=tv.query(Q[-1])[1];w=dense(Wa[cKDTree(Va).query(Q)[1]]);u=np.linspace(0,1,n)[:,None];wa=dense(d.W[iv][None]);wb=dense(d.W[VO[fv]+j][None]);a0=np.clip(1-t/12,0,1)[:,None];a1=np.clip(1-(t[-1]-t)/12,0,1)[:,None];w=w*(1-a0-a1)+wa*a0+wb*a1
    for _ in range(4):w[1:-1]=(w[:-2]+2*w[1:-1]+w[2:])/4
    OUT[ve]=dict(v=R.ravel().tolist(),w=np.repeat(enc(w),K,0).ravel().tolist(),f=np.array(F_).ravel().tolist(),mi='Laskimon alin osa nilkasta jalkapöydän laskimoihin on mallinnettu kulkemaan etummaisen säärivaltimon ja jalkapöydän valtimon vieressä.')
json.dump(OUT,open(H+'jatko.json','w'))
