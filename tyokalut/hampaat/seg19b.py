import numpy as np,json,sys
from scipy import ndimage as nd
from skimage.segmentation import watershed
z=np.load('seg/pohja.npz');f,d,mk=z['f'],z['d'],z['mk'].copy();mk[mk==7]=5
bb=np.mgrid[-5:6,-8:9,-8:9];bb=(bb[0]*.15)**2+(bb[1]*.156)**2+(bb[2]*.156)**2<1.2
n2=[(125,90,328,9),(125,107,370,11),(125,143,399,14),(125,50,275,5),(130,45,195,3),(130,40,226,3),(150,30,210,3),(125,173,415,40),(125,200,418,41),(208,35,200,17),(208,45,268,19),(208,63,325,21),(208,88,367,23),(208,113,408,25),(208,146,433,27),(208,188,442,30)]
mk[mk==15]=0
for z_,x_,y_,k_ in n2:
    s=mk[z_-5:z_+6,y_-8:y_+9,x_-8:x_+9];s[bb]=k_
a=np.load('lataus/sts/a19.npy').astype('f4')
import os
if len(sys.argv)<2:
    L=watershed(-d,mk,mask=f).astype('u1');np.save('seg/L.npy',L)
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
    fig,x=p.subplots(1,6,figsize=(40,9))
    for q,z in zip(x,(110,130,150,190,205,240)):q.imshow(L[z,150:480,:300],cmap='tab20')
    p.tight_layout();p.savefig('seg/L.png',dpi=30);sys.exit()
L=np.load('seg/L.npy')
T=dict(lower_first_molar=5,lower_second_premolar=9,lower_first_premolar=11,lower_canine=14,upper_second_molar=17,upper_first_molar=19,upper_second_premolar=21,upper_first_premolar=23,upper_canine=25,upper_lateral_incisor=28,upper_central_incisor=30)
def big(m):
    l,n=nd.label(m)
    if n<2:return m
    c=np.bincount(l.ravel());c[0]=0;return l==c.argmax()
V=1;U=.078125;R={}
for nm,k in T.items():
    if nm not in sys.argv[1:]:continue
    m=L==k;b=nd.find_objects(m.astype('u1'))[0];b=tuple(slice(max(0,s.start-6),min(N,s.stop+6)) for s,N in zip(b,m.shape));t=big(m[b]);A=a[b]
    # resample 2x to isotropic .078 mm
    zf=(.15/U,2,2);ap=nd.zoom(A,zf,order=1);oth=(L[b]>0)&~t
    tt=nd.zoom(nd.gaussian_filter(t.astype('f4'),.5),zf,order=1)>.45
    # outer surface at half height between soft tissue and tooth
    tt=nd.binary_dilation(tt,iterations=2)&(nd.gaussian_filter(ap,.8)>700)&~(nd.zoom(oth.astype('f4'),zf,order=1)>.5)
    tt=big(nd.binary_opening(tt,iterations=3));tt=nd.binary_closing(np.pad(tt,8),iterations=6)[8:-8,8:-8,8:-8]
    for ax in range(3):tt=np.moveaxis(np.stack([nd.binary_fill_holes(s) for s in np.moveaxis(tt,ax,0)]),0,ax)
    tt=nd.gaussian_filter(tt.astype('f4'),1.5)>.5;tt=big(tt)
    D=nd.distance_transform_edt(tt)*U
    inn=(D>.7);den=np.median(ap[inn&(ap>900)&(ap<1700)])
    w=(inn&(ap>den*.85)&(ap<den*1.18)).astype('f4');s=nd.gaussian_filter(w,12);loc=np.where(s>1e-3,nd.gaussian_filter(ap*w,12)/np.maximum(s,1e-3),den)
    en=np.percentile(ap[tt],98.5);  # enamel plateau
    # enamel: half way; the blurred outer rim follows what lies under it
    hi=ap>(loc+en)/2;hi=hi&tt;hi=nd.binary_opening(hi,iterations=1);l,n=nd.label(hi);c=np.bincount(l.ravel());c[0]=0;hi=np.isin(l,np.where(c>4000)[0])
    lowd=(D>.55)&~hi
    i=nd.distance_transform_edt(~(hi|lowd),return_distances=False,return_indices=True);E=hi[tuple(i)]&tt
    # pulp: dark volume, area conserving
    df=np.clip((loc-ap)/(loc-150),0,1);z0=np.where(tt.any((1,2)))[0]
    mx=np.maximum(D.max((1,2)),1e-3)[:,None,None];core=(D>.45)&((D>.45*mx)|(D>1.1));cand=core&~nd.binary_dilation(E,iterations=3);seed=cand&(df>.3);l,n=nd.label(seed);c=np.bincount(l.ravel());c[0]=0;p0=np.isin(l,np.where(c>150)[0])
    near=nd.binary_dilation(p0,iterations=4)&core;tot=(df*near*(df>.06)).sum()
    q=np.sort(df[near])[::-1];th=q[min(int(tot),len(q)-1)];P=near&(df>th);l,n=nd.label(nd.binary_dilation(P));c=np.bincount((l*P).ravel());c[0]=0;P&=np.isin(l,np.where(c>150)[0])
    vv=U**3
    # canals: from each root tip along the darkest way to the pulp found so far
    from skimage.graph import MCP_Geometric
    up=nm.startswith('upper');zz=range(z0[-1],z0[0],-1) if up else range(z0[0],z0[-1]);act=[]
    mid=(z0[0]+z0[-1])//2;prev=None
    for z in zz:
        if (z-mid)*(1 if up else -1)<0:break
        l,n=nd.label(tt[z])
        for j in range(1,n+1):
            q=l==j
            if q.sum()<60:continue
            hit=[t_ for t_ in act if (q&t_['m']).any()]
            if not hit:c=np.argwhere(q*D[z]==(q*D[z]).max())[0];act.append(dict(m=q,tip=(z,)+tuple(c),n=1))
            else:
                for t_ in hit:t_['m']=q;t_['n']+=1
                if len(hit)>1:
                    for t_ in hit:t_['jo']=1
    tips=[t_['tip'] for t_ in act if t_['n']*U>2.5];cost=np.where(tt&(D>.25),np.exp(-7*df)+.04+.25*np.exp(-D/.4),1e4)
    M=MCP_Geometric(cost);PB=big(nd.binary_closing(P,iterations=2));M.find_costs(np.argwhere(PB&~nd.binary_erosion(PB)).tolist());Q=np.zeros_like(P);inf=[]
    dir=1 if up else -1
    for tp in tips:
        # start .6 mm inside the tip
        z=tp[0]-dir*round(.6/U);l,_=nd.label(tt[z]);y,x_=tp[1:];l0=l[max(y-6,0):y+7,max(x_-6,0):x_+7].max();q=(l==l0)*D[z] if l0 else D[z];st=(z,)+tuple(np.argwhere(q==q.max())[0])
        w_=np.array(M.traceback(st));w_=w_[::-1];sm=nd.gaussian_filter1d(w_.astype(float),6,axis=0,mode='nearest');inf.append(round(len(w_)*U,1))
        for u_,c in enumerate(sm):
            r=(.14+.05*min(1,u_*U/3))/U;lo=np.maximum(np.floor(c-r-1).astype(int),0);g_=np.mgrid[lo[0]:lo[0]+7,lo[1]:lo[1]+7,lo[2]:lo[2]+7]
            ok_=((g_-c[:,None,None,None])**2).sum(0)<=r*r;i_=[np.minimum(g_[k_][ok_],Q.shape[k_]-1) for k_ in range(3)];Q[tuple(i_)]=1
    P=P|(Q&tt);P=big(nd.gaussian_filter(P.astype('f4'),.6)>.4);R.setdefault(nm,{});print(nm,'juuria',len(tips),'jatkettu mm',inf)
    up=nm.startswith('upper');zP=np.where(P.any((1,2)))[0];zE=np.where(E.any((1,2)))[0]
    R[nm]=dict(juuria=len(tips),tilavuus=round(tt.sum()*vv,1),kiille=round(E.sum()*vv,1),ydin=round(P.sum()*vv,1),kynnys=round(float(th),2),dentiini_HU=round(float(den)),kiille_HU=round(float(en)),pituus=round(len(z0)*U,1),kruunu=round(len(zE)*U,1),ydin_z=[round((zP[0]-z0[0])*U,1),round((z0[-1]-zP[-1])*U,1)],osia=int(n))
    d2=nd.distance_transform_edt(~(tt&~E))*U;s=E&~nd.binary_erosion(tt);R[nm]['kiille_ka_mm']=round(float(d2[s].mean()),2)
    print(nm,R[nm],flush=True);np.savez_compressed(f'seg/{nm}.npz',t=tt,E=E,P=P,U=U)
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
    fig,x=p.subplots(1,6,figsize=(30,9));cy,cx=[int(v) for v in nd.center_of_mass(tt)[1:]];cz=[int(z0[0]+len(z0)*h) for h in(.2,.4,.6,.8)]
    for q,(im,M) in zip(x,[(ap[:,cy],[tt[:,cy],E[:,cy],P[:,cy]]),(ap[:,:,cx],[tt[:,:,cx],E[:,:,cx],P[:,:,cx]])]+[(ap[z],[tt[z],E[z],P[z]]) for z in cz]):
        q.imshow(im,cmap='gray',vmin=0,vmax=2900,origin='lower')
        for M_,c_ in zip(M,('lime','cyan','red')):
            if M_.any():q.contour(M_,[.5],colors=c_,linewidths=1)
    p.suptitle(nm);p.tight_layout();p.savefig(f'seg/{nm}.png',dpi=30);p.close()
for nm in R:json.dump(R[nm],open(f'seg/{nm}.json','w'),default=float)
