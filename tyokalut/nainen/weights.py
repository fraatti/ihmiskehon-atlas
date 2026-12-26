import json,re,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from multiprocessing import Pool
M=json.load(open('raw.json'));rig=json.load(open('rig.json'));gi={g['n']:i for i,g in enumerate(rig['groups'])};N=len(gi)
raw=np.fromfile('raw.v',np.uint8).reshape(-1,16);X=raw[:,:6].copy().view('<u2').astype(np.float32)/65535*M['sc']+np.array(M['lo'],np.float32);IX=np.fromfile('raw.i','<u4')
P=M['parts'];vo=np.cumsum([0]+[p['v'] for p in P]);fo=np.cumsum([0]+[p['f'] for p in P])
FD={'thumb':'d1','index finger':'d2','middle finger':'d3','ring finger':'d4','little finger':'d5'};O='first second third fourth fifth'.split()
def rigid(p):
    e,s=p['en'],p['e'];
    if p['s']=='tooth' or p['s']=='sense': return 'head'
    if p['s'] not in('bone','cart'): return None
    if (m_:=re.search(r'(proximal|middle|distal) phalanx of \w+ (thumb|.* finger|.*)$',e)):
        q=m_[2]
        for k,v in FD.items():
            if q==k: return v+({'proximal':'b','distal':'c'} if v=='d1' else {'proximal':'a','middle':'b','distal':'c'})[m_[1]]+s
        return 'toes'+s
    if re.search('first metacarpal',e): return 'd1a'+s
    if re.search('metacarpal|capitate|hamate|lunate|pisiform|scaphoid|trapezi|trapezoid|triquetral',e): return 'hand'+s
    if re.search('metatarsal|calcaneus|cuboid|cuneiform|navicular|talus|sesamoid',e): return 'foot'+s
    for k,v in dict(clavicle='clav',scapula='scap',humerus='hum',ulna='ulna',radius='rad',femur='thigh',tibia='shin',fibula='shin',patella='pat').items():
        if re.search(r'\b'+k+'$',e): return v+s
    if re.search('hip bone|sacrum',e): return 'pelvis'
    if (m_:=re.match(r'(\w+) lumbar vert',e)): return 'L%d'%(O.index(m_[1])+1)
    if re.search('disk',e): return None
    if re.search('thoracic vert|rib$|costal|sternum|manubrium|xiphoid',e): return 'chest'
    if re.search('cervical vert|atlas|axis|hyoid|thyroid cart',e): return None
    return 'head'
R=[rigid(p) for p in P];B={}
for k,r in enumerate(R):
    if r and P[k]['s']!='sense': B.setdefault(r,[]).append(X[vo[k]:vo[k+1]])
T={k:cKDTree(np.concatenate(v)) for k,v in B.items()}
print(len(T),'bone groups; no geometry:',[k for k in gi if k not in T])
ZL=[(925,'pelvis'),(940,'L5'),(970,'L4'),(999,'L3'),(1030,'L2'),(1058,'L1'),(1088,'chest')];ZN=[(1372,'chest'),(1430,'neck'),(1478,'head')]
def zchain(z,C,W,on):
    zs=[a for a,_ in C];q=np.clip(np.interp(z,zs,np.arange(len(C))),0,len(C)-1);i=np.minimum(q.astype(int),len(C)-2);t=q-i;ids=np.array([gi[n] for _,n in C]);r=np.arange(len(z))
    t=t*t*(3-2*t);W[r[on],ids[i[on]]]+=(1-t[on]);W[r[on],ids[i[on]+1]]+=t[on]
def one(k):
    x=X[vo[k]:vo[k+1]];n=len(x);W=np.zeros((n,N),np.float32);p=P[k]
    if R[k]: W[:,gi[R[k]]]=1;return enc(W)
    e=p['en'];ax=abs(x[:,0]);z=x[:,2];trunk=np.zeros(n)
    if re.search('disk|cervical vert|atlas|^axis|hyoid|thyroid cart',e) or p['id']=='thyroid':
        zc=np.full(n,z.mean()); zchain(zc,ZL if z.mean()<1200 else ZN,W,np.ones(n,bool));return enc(W)
    organ=p['s'] in('heart','resp','digest','uro','endo','nerve') or (p['s'] in('artery','vein') and ax.max()<(150 if re.search('uoli|aksa|erna|ahalau|euhko|unuai|isus|Aort|aort',p['n']) else 60) and not re.search('subclav|external iliac',e))
    if organ:
        up=z>1250;zchain(z,ZN,W,up);zchain(z,ZL,W,~up);return enc(W)
    con=[R[c[0]] for c in p['c']];s=np.where(x[:,0]>0,'L','R')
    thr=np.interp(z,[0,1000,1290,1400],[185,185,138,110])
    # candidates by inverse distance
    D=np.full((n,N),1e4,np.float32);both=ax<14
    onlytrunk=p['s'] in('muscle','lig') and con and not any(c and re.match('scap|clav|hum|ulna|rad|hand|d\\d|thigh|shin|pat|foot|toes',c) for c in con) and ax.max()<150 and z.min()>800
    headonly=(p['s'] in('muscle','lig') and z.min()>1470) or (p['s'] in('artery','vein','nervep') and z.min()>1485)
    if headonly: W[:,gi['head']]=1;return enc(W)
    noarm=False
    if p['s']!='skin': # what belongs to the trunk or a leg must not follow a hand that merely hangs beside it
        arm=np.min([t.query(x[::3])[0] for g,t in T.items() if re.match('(ulna|rad|hum|hand|d\\d.?|clav|scap)[LR]$',g)],0);oth=np.min([T[g].query(x[::3])[0] for g in('pelvis','thighL','thighR','shinL','shinR')],0);noarm=np.median(arm-oth)>0 and z.max()<1300
    for g,t in T.items():
        q=g[-1] if g[-1] in 'LR' and g not in('L1','L2','L3','L4','L5') else '';b=g[:-1] if q else g
        ok=np.ones(n,bool)
        if noarm and re.match(r'ulna|rad|hum|hand|d\d',b): continue
        if q: ok&=(s==q)
        if onlytrunk and q: continue
        if b in('hum',): ok&=(z>1000)&(ax>105)
        elif b in('ulna','rad'): ok&=(z<1140)&(ax>140)
        elif b=='hand' or b[0]=='d' and b[1:2].isdigit(): ok&=(z<840)&(ax>175)
        elif b in('clav','scap'): ok&=(z>1165)
        elif b in('thigh','pat'): ok&=(z<880)&(ax<190)
        elif b in('shin','foot','toes'): ok&=(z<450)&(ax<190)
        elif b=='pelvis': ok&=(z<980)&(z>620)&(ax<thr+4)
        elif b=='chest': ok&=(z>1060)&((ax<np.where(z<1130,168,thr+6))|(z>1290))
        elif b in('L1','L2','L3','L4','L5'): continue
        elif b=='head': ok&=(z>1440)
        if ok.any(): D[ok,gi[g]]=t.query(x[ok],workers=1)[0]+(np.clip(765-z[ok],0,None)*1.1 if b=='pelvis' else np.clip(z[ok]-820,0,None)*.6 if b=='thigh' else 0)
    hold={'patella':1};near=D.min(1)
    D0=D.copy();D[:]=np.where(D>near[:,None]*4+14,1e4,D)
    W=1/(D+2.)**3.2;W[D>=1e4]=0
    tot=W.sum(1,keepdims=True);ok=tot[:,0]>0;W[ok]/=tot[ok]
    armv=(np.min([D0[:,gi[g]] for g in gi if re.match('(ulna|rad|hum|hand)[LR]$',g)],0)<(34 if p['s']=='skin' else 48))&(ax>150)&(not noarm)
    # spine: between pelvis and ribs, and in the neck, the bend is spread along the height
    zz=np.zeros_like(W);mid=(z>900)&(z<1110)&(ax<thr)&~armv;zchain(z,ZL,zz,mid);a=np.where(mid,np.minimum(np.clip((z-895)/40,0,1),np.clip((1115-z)/35,0,1)),0)[:,None]
    keep=np.zeros(N,bool)
    W=W*(1-a)+zz*a
    zz[:]=0;nk=(z>1372)&(ax<100);zchain(z,ZN,zz,nk);a=(np.where(nk,np.clip((z-1372)/30,0,1)*np.clip((100-ax)/25,0,1),0))[:,None];W=W*(1-a)+zz*a
    if re.search('latissimus dorsi|(abdominal|sternocostal) part of (left|right) pectoralis major',e): # a broad sheet: stays on the trunk and is drawn towards the arm only near its tendon
        q='L' if x[:,0].mean()>0 else 'R';dh=T['hum'+q].query(x)[0];c0=x[np.argsort(dh)[:max(20,n//200)]].mean(0);d=np.linalg.norm(x-c0,axis=1);a=np.clip(1-(d-22)/(150 if 'lat' in e else 115),0,1);a=(a*a*(3-2*a))[:,None]
        tr=np.zeros_like(W);zchain(z,ZL,tr,np.ones(n,bool));hw=np.zeros_like(W);hw[:,gi['hum'+q]]=1;W=tr*(1-a)+hw*a
    bad=W.sum(1)<1e-6
    if bad.any(): W[bad,gi['chest']]=1
    # relax along the surface so that bends stay smooth
    f=IX[fo[k]:fo[k+1]].reshape(-1,3).astype(np.int64);_,wi=np.unique(np.round(x*20),axis=0,return_inverse=True);wi=wi.ravel();m=wi.max()+1
    e2=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e2=wi[e2];A=coo_matrix((np.ones(len(e2)*2),(np.r_[e2[:,0],e2[:,1]],np.r_[e2[:,1],e2[:,0]])),shape=(m,m)).tocsr();A.data[:]=1
    dg=np.asarray(A.sum(1)).ravel();A=diags(1/np.maximum(dg,1))@A;C=coo_matrix((np.ones(n),(wi,np.arange(n))),shape=(m,n)).tocsr();C=diags(1/np.asarray(C.sum(1)).ravel())@C
    Y=C@W
    for _ in range(14 if n<9000 else 24): Y=.45*Y+.55*(A@Y)
    return enc(Y[wi])
def enc(W):
    j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);j=np.where(q>0,j,0);return np.concatenate([j,q],1).astype(np.uint8)
if __name__=='__main__':
    with Pool(4) as po: r=po.map(one,range(len(P)),chunksize=6)
    # the iliotibial tract lies on the hip and thigh muscles: it moves exactly with the ones beneath it
    for sd in('left','right'):
        k=[i for i,p in enumerate(P) if p['en']==sd+' iliotibial tract'][0];U=[i for i,p in enumerate(P) if re.match(sd+' (gluteus maximus|gluteus medius|tensor fasciae|rectus femoris|vastus lateralis|tibialis anterior|tibia$|hip bone)',p['en'])]
        xs=np.concatenate([X[vo[i]:vo[i+1]] for i in U]);ws=np.concatenate([r[i] for i in U]);x=X[vo[k]:vo[k+1]];d,j=cKDTree(xs).query(x,k=16);g=1/(d+1.5)**2;g/=g.sum(1,keepdims=True);W=np.zeros((len(x),N))
        for a in range(16):
            for b in range(4): np.add.at(W,(np.arange(len(x)),ws[j[:,a],b]),g[:,a]*ws[j[:,a],4+b]/255)
        q=cKDTree(x).query(x,k=12)[1]
        for _ in range(2): W=W[q].mean(1)
        r[k]=enc(W)
    a=np.concatenate(r);a.tofile('raw.w');print(a.shape,len(X))
