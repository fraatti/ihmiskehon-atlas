"""teepainot.py <out dir>: samples the movement field (kentta.npz) for the soft parts and writes new weights (a.w); everything else is a copy of d0"""
import sys,shutil;from lib import *;from multiprocessing import Pool
from scipy.sparse import coo_matrix,diags,identity;from scipy.sparse.linalg import splu;from scipy.spatial import cKDTree
o=load(H+'/d0');Z=np.load(H+'/'+os.environ.get('K','kentta2')+'.npz');U,s,I,lo,h,n,arm,SHEET,LG=[Z[k] for k in('U','s','I','lo','h','n','arm','sheet','LG')];h=float(h);ZA=float(Z['ZA']);id_=np.full(tuple(n),-1,np.int64);id_[tuple(I.T.astype(int))]=np.arange(len(I))
AX=[GI[a] for a in('pelvis','L5','L4','L3','L2','chest','neck','head')];LGI=np.array([GI[g] for g in LG]);C=lo+(I+.5)*h;TR=[cKDTree(C[arm==0]),cKDTree(C[arm>0])];TI=[np.flatnonzero(arm==0),np.flatnonzero(arm>0)]
F=np.c_[U,s].astype(np.float64);BUR=set(json.load(open(H+'/../site0/data/piilossa.json')))
def sample(x,side): # side 0 trunk, 1 arm, -1 whatever the voxel is
    q=(x-lo)/h-.5;i0=np.floor(q).astype(int);t=q-i0;out=np.zeros((len(x),F.shape[1]));wt=np.zeros(len(x))
    for c in range(8):
        d=np.array([c&1,c>>1&1,c>>2&1]);i=np.clip(i0+d,0,n-1);j=id_[tuple(i.T)];w=np.prod(np.where(d,t,1-t),1);ok=j>=0;ok&=(side<0)|((arm[j]>0)==(side>0));w=w*ok;out+=w[:,None]*F[j];wt+=w
    m=wt>1e-3;out[m]/=wt[m,None]
    for v in(0,1):
        b=~m&((side==v)|((side<0)&(v==0)))
        if b.any(): d,j=TR[v].query(x[b],k=4);g=1/(d+.5);g/=g.sum(1,keepdims=True);out[b]=(F[TI[v][j]]*g[:,:,None]).sum(1)
    return out
def smooth(x,f,Y,ell): # screened harmonic evening along the surface, vertices at the same place are one
    _,wi=np.unique(np.round(x*20),axis=0,return_inverse=True);wi=wi.ravel();m=wi.max()+1;cnt=np.bincount(wi);X=np.stack([np.bincount(wi,x[:,k]) for k in range(3)],1)/cnt[:,None];y=np.zeros((m,Y.shape[1]));np.add.at(y,wi,Y);y/=cnt[:,None]
    e=edges(wi[f]);e=e[e[:,0]!=e[:,1]];l=np.maximum(np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1),.5);g=1/l
    ar=np.zeros(m);np.add.at(ar,e.ravel(),np.repeat(l/2,2));ar=np.maximum(ar/2,1e-6) # graph with conductance 1/l and mass l/2 per edge end, about a surface Laplacian
    A=coo_matrix((np.r_[g,g],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(m,m)).tocsr();K=diags(np.asarray(A.sum(1)).ravel())-A;ell=np.broadcast_to(ell,m) if np.ndim(ell)==0 else np.bincount(wi,ell)/cnt
    S=diags(ar/ell**2)+K;return splu(S.tocsc()).solve((ar/ell**2)[:,None]*y)[wi]
def scrotum(): # the skin sheet of the scrotum and penis: cut free from the thighs as high as it hangs by itself
    from scipy.sparse.csgraph import connected_components
    k=o.k['FMA7163'];x=o.X[sl(o,k)];f=tri(o,k)
    for z in range(766,700,-2):
        m=x[:,2]<z;q=f[m[f].all(1)];e=np.r_[q[:,:2],q[:,1:]];l=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(x),)*2),directed=False)[1];g=(l==l[np.argmin(np.linalg.norm(x-[0,-165,695],axis=1))])|(l==l[np.argmin(np.linalg.norm(x-[0,-200,712],axis=1))])&m
        if x[g,1].max()<-100 and np.ptp(x[g,0])<80: break
    print('genital sheet below',z,g.sum(),x[g].min(0).round(),x[g].max(0).round());return g|((x[:,1]<-168)&(abs(x[:,0])<24)&(x[:,2]>z-6)&(x[:,2]<785)&(x[:,1]<-190+.8*np.maximum(0,x[:,2]-765)*0+8)),z
SCR,ZS=scrotum();SHEET=np.where(SHEET==3,0,SHEET);SHEET[SCR]=3
TAIL=np.array([.05 if g[:-1] in('thigh','shin') else .016 for g in LG]+[.016])
def groups(Q): # limb shares + axial share + axial position -> weights of the bone groups, at most four, the fifth fades out before it is dropped
    Y=np.clip((np.clip(Q[:,:-1],0,1)-TAIL)/(1-2*TAIL),0,1);Q=np.c_[Y/Y.sum(1,keepdims=True),Q[:,-1]] # long faint tails would tug the belly along with the thighs
    W=np.zeros((len(Q),NG));W[:,LGI]=np.clip(Q[:,:-2],0,1);a=np.clip(Q[:,-2],0,1);s=np.clip(Q[:,-1],0,7);i=np.minimum(s.astype(int),6);t=s-i;r=np.arange(len(Q));ax=np.array(AX);W[r,ax[i]]+=a*(1-t);W[r,ax[i+1]]+=a*t
    return top4(W)
def top4(W):
    v=-np.sort(-W,1)[:,4:5];W=np.maximum(W-v,0);return W/W.sum(1,keepdims=True)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
import re
CROSS=re.compile('latissimus|teres major|pectoralis major|long head of (left|right) (triceps|biceps) b|coracobrachialis')
TB=cKDTree(np.concatenate([o.X[sl(o,k)] for k,p in enumerate(o.P) if p['s']=='bone' and re.search('rib|costal|scapula|sternum|vertebra|hip bone|sacrum|clavicle|humerus|ulna|radius',p['en'])]))
SOFT=('muscle','lig','artery','vein','nervep','lymf','skin')
TU=cKDTree(np.concatenate([o.X[sl(o,k)] for k,p in enumerate(o.P) if re.search('testis|epididymis|glans|corpus|deferent',p['en'])]))
COVER=re.compile('latissimus|trapezius|serratus anterior|external oblique|pectoralis major|infraspinatus|teres m|rhomboid')
HP=poses()[0][Z['poses']].astype(float) if 'poses' in Z.files else None
SDF={g:(Z[f'sd_{g}_l'],Z[f'sd_{g}_v']) for g in('chest','scapL','scapR')} if HP is not None else {}
def clear(x,f,W,cap,over=('chest','scapL','scapR')): # the broad back muscles stay on top of the ribs and the shoulder blade
    from scipy.ndimage import map_coordinates
    look=lambda g,y:map_coordinates(SDF[g][1],((y-SDF[g][0])/float(Z['gh'])-.5).T,order=1,mode='nearest')
    even=near3(x)
    for it in range(5):
        for g in over:
            d0=np.minimum(look(g,x),cap if g=='chest' else 2.5);gi=GI[g];al=np.zeros(len(x))
            if look(g,x).min()>40: continue
            for P in HP:
                y=pose(x,W,P);R,t=P[gi,:,:3],P[gi,:,3];l=(y-t)@R;dl=np.linalg.norm(l-x,axis=1);d=d0-look(g,l);d[(l<SDF[g][0]).any(1)|(l>SDF[g][0]+np.array(SDF[g][1].shape)*float(Z['gh'])).any(1)]=0;al=np.maximum(al,np.where(d>.5,np.clip(d/np.maximum(dl,1),0,1),0))
            if g!='chest': al=al*(1-sst(1262,1285,x[:,2]))
            if al.max()<.02: continue
            b=np.clip(even(np.maximum(smooth(x,f,al[:,None],16.)*1.5,smooth(x,f,al[:,None],5.)*1.15))[:,0],0,1)*[.9,.7,.6,.5,.4][it];E=np.zeros(NG);E[gi]=1;W=W*(1-b[:,None])+E*b[:,None]
    return W
def near3(x,r=7.): # both faces of a thin sheet of muscle move alike, so that the inner one never comes out through the outer one
    d,j=cKDTree(x).query(x,k=min(72,len(x)),distance_upper_bound=2.2*r);g=np.where(np.isfinite(d),np.exp(-(d/r)**2/2),0);j=np.where(np.isfinite(d),j,0);g/=g.sum(1,keepdims=True)
    return lambda W:np.einsum('nk,nkg->ng',g,W[j])
def thick(x,W): a=near3(x);return top4(a(a(W)))
def new(k):
    p=o.P[k];x=o.X[sl(o,k)].astype(float);f=tri(o,k);w0=o.W[sl(o,k)]
    if p['s'] not in SOFT or p['id'] in BUR or p['id'] in('FMA70751','FMA71098') or x[:,2].min()>1485: return w0
    skin=p['id']=='FMA7163';side=np.full(len(x),-1)
    if skin: side=np.where(np.isin(SHEET,(1,2)),1,np.where(x[:,2]<ZA,0,-1))
    else:
        j=id_[tuple(np.clip(((x-lo)/h).astype(int),0,n-1).T)];low=x[:,2]<1228;side[low]=0 if re.search('latiss|teres major|pectoralis|serratus',p['en']) else np.where(j[low]>=0,arm[j[low]]>0,TR[1].query(x[low])[0]<TR[0].query(x[low])[0])
    Q=sample(x,side)
    if skin: ell=20+44*np.exp(-((x[:,2]-1230)/55)**2)*sst(80,110,abs(x[:,0]))*(1-sst(190,215,abs(x[:,0])))
    elif CROSS.search(p['en']): ell=8+52*sst(9,30,TB.query(x)[0])
    else: ell=8.
    # what hangs in front of the pubic bone goes with the pelvis, not with the thighs
    g=(SHEET==3)*1. if skin else (1-sst(4,11,TU.query(x)[0]))*(1-sst(735,765,x[:,2]))*(1-sst(24,36,abs(x[:,0])))*(p['s'] in('artery','vein','nervep') and not re.search('Reisi|Peittyneen|Iskias|Safeenus|Pakara|alaraajan',p['n']))
    if skin: ell=ell-10*(SHEET==3)
    elif g.mean()<.3 and 'Kives' not in p['n']: g=g*0
    if g.any(): E=np.zeros(Q.shape[1]);E[-2]=1;Q=Q*(1-g[:,None])+E*g[:,None]
    Q=smooth(x,f,Q,ell)
    W=groups(Q)
    if CROSS.search(p['en']) or COVER.search(p['en']) or re.search('deltoid|gluteus|subscap|rhomb|levator scap|abdominal|oblique',p['en']): W=thick(x,W)
    if COVER.search(p['en']) : W=clear(x,f,W,24. if re.search('(sternocostal|abdominal).*pectoralis major',p['en']) else 13. if re.search('latissimus|ascending part',p['en']) else 2.5)
    b=(1-sst(800,850,x[:,2]))*(abs(x[:,0])>175)*(np.isin(SHEET,(1,2)) if skin else TR[1].query(x)[0]<TR[0].query(x)[0]) # the hand keeps the weights with which its grips were solved
    if b.any(): W=W*(1-b[:,None])+dense(w0)*b[:,None];W=top4(W)
    return enc(W)
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    with Pool(4) as po: r=po.map(new,range(len(o.P)),chunksize=4)
    ids={p['en']:i for i,p in enumerate(o.P)}
    for q,s in(('clavicular part of %s pectoralis major','clavicular part of %s deltoid'),('clavicular part of %s pectoralis major','sternocostal part of %s pectoralis major'),('%s latissimus dorsi','ascending part of %s trapezius')): # muscles that lie edge to edge or on each other: where they touch, both move alike
        for side in('left','right'):
            a,b=ids[q%side],ids[s%side];xa,xb=(o.X[sl(o,k)].astype(float) for k in(a,b));X=np.concatenate([xa,xb]);W=np.concatenate([dense(r[a]),dense(r[b])]);S=near3(X,9.);m=S(S(W))
            c=1-sst(5,16,np.concatenate([cKDTree(xb).query(xa)[0],cKDTree(xa).query(xb)[0]]));c=S(c[:,None]);W=W*(1-c)+m*c
            W=enc(top4(W));r[a],r[b]=W[:len(xa)],W[len(xa):]
    np.concatenate(r).tofile(out+'/a.w')
    for c in 'vij': 
        if not os.path.exists(f'{out}/a.{c}'): os.symlink(os.path.abspath('d0')+f'/a.{c}',f'{out}/a.{c}')
    print('changed vertices',(np.concatenate(r)!=o.W).any(1).sum())
