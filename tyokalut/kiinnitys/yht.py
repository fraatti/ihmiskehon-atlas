import numpy as np,json,pickle,re,os
T='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/'
za=pickle.load(open(T+'za.pkl','rb'))
O=json.load(open(T+'j/data/osat.json')); P=O['parts']; ix=json.load(open(T+'d/ix.json'))
V=np.fromfile(T+'d/v.bin',np.float32).reshape(-1,3); F=np.fromfile(T+'d/f.bin',np.uint32).reshape(-1,3); W=np.fromfile(T+'d/w.bin',np.uint8).reshape(-1,8)
def mesh(k): a,n,b,m=ix[k]; return V[a:a+n].astype(float),F[b:b+m].astype(int)
ORD={'First':'first','Second':'second','Third':'third','Fourth':'fourth','Fifth':'fifth'}
FIN={'first':'thumb','second':'index finger','third':'middle finger','fourth':'ring finger','fifth':'little finger'}
TOE={'first':'big toe','second':'second toe','third':'third toe','fourth':'fourth toe','fifth':'little toe'}
en={p['en']:i for i,p in enumerate(P) if p['en']}
NUM=dict(T1='first',T2='second',T3='third',T4='fourth',T5='fifth',T6='sixth',T7='seventh',T8='eighth',T9='ninth',T10='tenth',T11='eleventh',T12='twelfth',L1='first',L2='second',L3='third',L4='fourth',L5='fifth',C3='third',C4='fourth',C5='fifth',C6='sixth',C7='seventh')
def bone(n):
    m=re.match(r'(.*?)(?:\.([lr]))?$',n); b=m.group(1); s={'l':'left','r':'right',None:''}[m.group(2)]
    x=b.lower()
    r=re.match(r'(proximal|middle|distal) phalanx of (\w+) finger of (hand|foot)',x)
    if r: c=[f"{r[1]} phalanx of {s} {(FIN if r[3]=='hand' else TOE)[r[2]]}"]
    elif b.startswith('Vertebra'): v=(b.split()+['?'])[1]; c=[NUM.get(v,'?')+{'C':' cervical vertebra','T':' thoracic vertebra','L':' lumbar vertebra'}.get(v[0],'?')]
    else:
        x=x.replace(' (c1)','').replace(' (c2)','').replace('manubrium of sternum','manubrium').replace('triquetrum bone','triquetral').replace('sesamoid bones of foot','sesamoid bone of %s foot'%s).replace('inferior nasal concha','inferior nasal concha').replace('navicular bone','navicular bone of %s foot'%s).replace('ethmoid bone','ethmoid')
        r=re.match(r'costal cartilage of (\w+) rib',x)
        if r: x=''; c=[f'{s} {r[1]} costal cartilage',f'costal cartilage of {s} {r[1]} rib',f'{s} costal cartilage' if r[1] in ('eighth','ninth','tenth') else '?']
        else: c=[x,f'{s} {x}',f'{s} {x}'.replace(' bone','')]
    for q in c:
        q=q.strip()
        if q in en: return en[q]
    return None
