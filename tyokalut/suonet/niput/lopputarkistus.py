# lopputarkistus.py: the trial installation ../koe against the present site: only the listed parts differ, order and counts stay
import json,numpy as np,subprocess,os,sys
S='/tmp/claude-0/s/453578437598/scratchpad/';H=S+'teht_iholapi/'
subprocess.run(['node','pura.mjs',H+'koe',H+'koe_d'],check=True)
a=json.load(open(H+'uusi/osat.json'))['parts'];b=json.load(open(H+'koe/data/osat.json'))['parts'];R=lambda d,f,n:np.fromfile(H+d+'/'+f,'u1').reshape(-1,n)
va,vb,wa,wb=R('uusi','a.v',16),R('koe_d','a.v',16),R('uusi','a.w',8),R('koe_d','a.w',8);ia=np.cumsum([0]+[p['v'] for p in a]);ib=np.cumsum([0]+[p['v'] for p in b]);J={r['id'] for r in json.load(open(H+'paketti/muutos.json'))};print('osia',len(a),len(b),'järjestys sama',[p['id'] for p in a]==[p['id'] for p in b]);out=[];mv=[];wt=[];d=[]
for k,(p,q) in enumerate(zip(a,b)):
    x,y=va[ia[k]:ia[k+1]],vb[ib[k]:ib[k+1]];n=len(x);c=(x!=y[:n]).any();w=(wa[ia[k]:ia[k+1]]!=wb[ib[k]:ib[k+1]][:n]).any()
    if (c or w) and p['id'] not in J:out.append(p['id'])
    if c:mv.append(p['id']);X=lambda r:r[:,:6].copy().view('<u2').astype(float)/65535*1685.383;d.append((np.linalg.norm(X(x)-X(y[:n]),axis=1).max(),p['id']))
    if w:wt.append(p['id'])
    if len(y)!=n:print('lisätty',p['id'],len(y)-n)
    if p['id']=='FMA7163':print('iho paikat samat',(x[:,:6]==y[:,:6]).all())
print('muuttuneet geometriat',len(mv),'painot',len(wt),'luvattomat',out);from collections import Counter;s={p['id']:p['s'] for p in a};print(Counter(s[i] for i in mv),Counter(s[i] for i in wt));print('tiedostokoko',[ (f,os.path.getsize(S+'site/data/'+f),os.path.getsize(H+'koe/data/'+f)) for f in sorted(os.listdir(H+'koe/data')) if f.endswith('.bin') and os.path.getsize(S+'site/data/'+f)!=os.path.getsize(H+'koe/data/'+f)])
json.dump(dict(geometria=mv,painot=wt),open(H+'paketti/muuttuneet_osat.json','w'),ensure_ascii=False)
