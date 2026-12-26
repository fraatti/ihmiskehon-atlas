import re,pickle
from am import *
from lm import V
from base import rows
from reg import icp
from scipy.spatial import cKDTree
from multiprocessing import Pool
SY={'artery':'arteres','vein':'veines','nervep':'nerfs','lig':'ligaments','cart':'organes','digest':'organes','nerve':'organes','sense':'organes','muscle':'muscles'}
def rules():
    R={};k=None
    for l in open('fi2.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l[0]=='#': k=l[1:];R[k]=[];continue
        a,b=l.split('=>');R[k].append((re.compile(a),b.split('|')))
    return R
def al(a):
    k,v4=a;v3=np.concatenate([V(k)]);s0=np.ptp(v3,0).max()/np.ptp(v4,0).max()
    # rough fit by bounding box, then similarity ICP; keep the better of rigid and scaled
    r=icp(v4,v3,it=45);p=r[1]*v4@r[0].T+r[2];return k,v4,p,r[3],r[1]
if __name__=='__main__':
    S=man['structures'];Vs={k:system(k) for k in('os','muscles','organes','arteres','veines','nerfs','ligaments')}
    en3={en.replace(', nsn','') for _,en in rows()};jobs=[]
    for x in S:
        if x['system'] in('os','muscles','organes','arteres','veines') and x['en'] in en3:
            v,f,s=Vs[x['system']];q=v[s==x['index']]
            if 40<len(q): jobs.append((x['en'],q))
    with Pool(4) as po: A=po.map(al,jobs,chunksize=4)
    good=[a for a in A if a[3]<2.2 and .85<a[4]<1.15];print(len(A),'shared,',len(good),'well aligned; median rms',np.median([a[3] for a in good]).round(2))
    P4=np.concatenate([a[1] for a in good]);D=np.concatenate([a[2] for a in good])-P4;T=cKDTree(P4)
    # robust, smooth displacement field
    j=T.query(P4,k=60,workers=4)[1];D=np.median(D[j],1)
    def warp(p):
        d,j=T.query(p,k=48,workers=4);w=1/(d+4)**2.5;w/=w.sum(1,keepdims=True);return p+(D[j]*w[...,None]).sum(1)
    chk=[]
    for a in good[::9]: q=warp(a[1]);chk.append(np.sqrt(np.mean((q-a[2])**2)*3))
    print('field error mm median/max',np.median(chk).round(2),np.max(chk).round(2))
    R=rules();out={};miss={}
    for sy,rs in R.items():
        v,f,s=Vs[SY[sy]]
        for x in S:
            if x['system']!=SY[sy]: continue
            en=x['en'];sd='L' if re.search(r'\bleft\b',en) else 'R' if re.search(r'\bright\b',en) else '';b=re.sub(r'\b(left|right) ','',en)
            if re.search('content of|hepatovenous',b) : continue
            if sy=='muscle' and re.search('intercost',b): continue
            hit=next((n for r,n in rs if r.search(b)),None)
            if hit is None:
                if SY[sy] in('arteres','veines','nerfs','ligaments') and b not in('optic nerve','optic chiasm','optic tract'): miss.setdefault(sy,set()).add(b)
                continue
            if hit[0]=='X': continue
            if sy in('cart','digest','nerve','sense','muscle') and en in en3: continue
            fi,la,de=hit
            fc=f[s[f[:,0]]==x['index']];u,iv=np.unique(fc,return_inverse=True);p=warp(v[u])
            mid=fi in('Sepelvaltimot','Sydämen laskimot','Kallonpohjavaltimo','Kovakalvon laskimoveriviemärit','Porttilaskimo haaroineen','Maksalaskimot','Maksavaltimo haaroineen','Mahalaukun valtimot','Mahalaukun laskimot','Ylempi suolilievevaltimo haaroineen','Alempi suolilievevaltimo haaroineen','Ylempi suolilievelaskimo haaroineen','Alempi suolilievelaskimo haaroineen','Haiman ja pohjukaissuolen valtimot','Häpyliitos','Sappitiehyet','Rengasrusto ja kannurustot','Äänijänteet','Kurkunpään siteet','Kurkunpään lihakset','Nielun kurojalihakset','Pariton ja puolipariton laskimo','Selkäydinvaltimo','Vatsa-aorta','Rinta-aorta','Aortan kaari','Pernavaltimo','Pernalaskimo','Kieli')
            if not sd and not mid and sy in('lig','nervep','artery','vein'): m=p[:,0].mean();sd='L' if m>12 else 'R' if m<-12 else ''
            k=(fi,la,sy,de,'' if mid else sd);o=out.setdefault(k,[[],[],0]);o[0].append(p);o[1].append(iv.reshape(-1,3)+o[2]);o[2]+=len(u)
    print({k:sorted(x)[:60] for k,x in miss.items()})
    res=[(k,np.concatenate(o[0]).astype(float),np.concatenate(o[1])) for k,o in out.items()]
    print(len(res),'parts',sum(len(r[2]) for r in res),'tris');c={}
    for k,v,f in res: c[k[2]]=c.get(k[2],0)+len(f)
    print(c);pickle.dump(res,open('add.pkl','wb'))
    # fibre directions + tendon mask of the muscles, warped
    v,f,s=Vs['muscles'];nd=next(x for x in g['nodes'] if x.get('name')=='muscles');at=g['meshes'][nd['mesh']]['primitives'][0]['attributes']
    fb=acc(at['_FIBER']).astype(np.float32)[:,:3]/127;fb=np.stack([fb[:,0],-fb[:,2],fb[:,1]],1);tn=acc(at['_TENDON']).ravel()/255
    pickle.dump({x['en']:(warp(v[s==x['index']]),fb[s==x['index']],tn[s==x['index']]) for x in S if x['system']=='muscles'},open('fib.pkl','wb'))
