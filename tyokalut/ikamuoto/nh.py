import csv,sys,json,collections,math
D='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_nh/z/nh_99-06/'
R=csv.reader(open(D+'MainTable.csv',encoding='latin1'));h=next(R);ix={k:i for i,k in enumerate(h)}
bm=[k for k in h if k.startswith('BMX')];print(bm,[k for k in h if 'WTM' in k or 'WTI' in k],[k for k in h if k in('SDDSRVYR','RIAGENDR','female','male','RIDAGEYR')])
sx='female' if 'female' in ix else 'RIAGENDR'
def fl(x):
    try: return float(x)
    except: return None
use=[k for k in('BMXWT','BMXHT','BMXBMI','BMXWAIST','BMXARMC','BMXTHICR','BMXCALF','BMXTRI','BMXSUB','BMXARML','BMXLEG') if k in ix]
bins=[(20,29),(25,34),(30,39),(40,49),(50,59),(60,69),(70,79),(80,85)]
A={b:{k:[0,0.,0.,0.] for k in use} for b in bins}
wk='WTMEC2YR'
import re
for r in R:
    if sx=='RIAGENDR' and fl(r[ix[sx]])!=1 or sx=='female' and fl(r[ix[sx]])!=0: continue
    a=fl(r[ix['RIDAGEYR']]);w=fl(r[ix[wk]])
    if a is None or not w: continue
    for b in bins:
        if b[0]<=a<=b[1]:
            for k in use:
                x=fl(r[ix[k]])
                if x is not None: s=A[b][k];s[0]+=1;s[1]+=w;s[2]+=w*x;s[3]+=w*x*x
out={}
print('age',*use)
for b in bins:
    o={k:(round(s[2]/s[1],2) if s[1] else None,s[0]) for k,s in A[b].items()};out['%d-%d'%b]=o;print(b,*[f'{o[k][0]}({o[k][1]})' for k in use])
json.dump(out,open('/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/nhanes_men.json','w'))
