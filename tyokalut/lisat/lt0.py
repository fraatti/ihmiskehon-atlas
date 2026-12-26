from luku import *;from sisa import *
import json,re
a=lue('site0','tyo');A=json.load(open('tyo/asennot.json'));V=json.load(open('tiedot.json'));new=[t['into'] for t in V.values() if 'into' in t]+[i for i,p in a.I.items() if re.search('^(Polvitaive(valtimo|laskimo)|Solislaskimo)',p['n'])]
def pose(v,w,G): 
    G=np.array(G).reshape(-1,3,4);x=np.c_[v,np.ones(len(v))];return sum((w[:,4+k]/255)[:,None]*np.einsum('nij,nj->ni',G[w[:,k]],x) for k in range(4))
def st(v0,v1,f):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);l0=np.linalg.norm(v0[e[:,0]]-v0[e[:,1]],axis=1);l1=np.linalg.norm(v1[e[:,0]]-v1[e[:,1]],axis=1);return (l1/np.maximum(l0,.8)),l1-l0,e
import sys
for nm,G in A.items():
    if len(sys.argv)>1 and nm not in sys.argv[1:]: continue
    X={i:(pose(a.D[i][0],a.w[i],G),a.D[i][1]) for i,p in a.I.items() if p['s'] in('bone','nervep','artery','vein','lymf','lig') or p['id']=='FMA7163'};bn=comptri(X,[i for i,p in a.I.items() if p['s']=='bone']);sk=comptri(X,['FMA7163'])
    b0=comptri(a.D,[i for i,p in a.I.items() if p['s']=='bone'])
    old=[(st(a.D[i][0],X[i][0],X[i][1])[0].max().round(1),p['n']+p['e']) for i,p in a.I.items() if p['s'] in('nervep','artery','vein') and i not in new];old.sort(reverse=True);print('==',nm,'old worst',old[:6],'median of old',np.median([o[0] for o in old]))
    for i in new:
        v,f=X[i];r,d,e=st(a.D[i][0],v,f);k=d.argmax();ins,wh=inside(v,near_(bn,v.min(0),v.max(0)));i0,_=inside(a.D[i][0],near_(b0,a.D[i][0].min(0),a.D[i][0].max(0)));out=~inside(v,sk)[0]
        if r.max()>2.5 or (ins&~i0).sum()>0 or out.sum()>3: print(' ',a.I[i]['n'],a.I[i]['e'],'edge x%.1f'%r.max(),'+%.0f mm at'%d[k],a.D[i][0][e[k,0]].round().tolist(),'| in bone, new:',int((ins&~i0).sum()),{a.I[q]['n']:c for q,c in wh.items()} if (ins&~i0).any() else '','| outside skin',int(out.sum()),'of',len(v))
