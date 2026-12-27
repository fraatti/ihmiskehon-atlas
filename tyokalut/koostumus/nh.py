# men in NHANES 1999-2006 (individual rows, whole-body DXA): how girths follow fat mass and lean mass
import csv,json,numpy as np
D='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_nh/z/nh_99-06/MainTable.csv'
r=csv.reader(open(D,encoding='latin1'));h=next(r);ix={k:i for i,k in enumerate(h)}
sx='female' if 'female' in ix else 'RIAGENDR';print(sx,[k for k in h if k in('RIDRETH1','SDDSRVYR','WTMEC4YR','WTMEC2YR','RIDAGEYR','race')])
K=['RIDAGEYR','WTMEC2YR','BMXWT','BMXHT','BMXBMI','BMXWAIST','BMXTHICR','BMXCALF','BMXTRI','BMXSUB','DXDTOFAT','DXDTOLE','DXXTRFAT','DXDTRLE','DXDTOBMD']
def fl(x):
    try: return float(x)
    except: return np.nan
R=[]
for q in r:
    f=fl(q[ix[sx]])
    if (sx=='female' and f!=0) or (sx!='female' and f!=1): continue
    R.append([fl(q[ix[k]]) for k in K])
R=np.array(R);a=R[:,0];R=R[(a>=20)&(a<60)];np.save('../data/nh.npy',R);print(R.shape)
for i,k in enumerate(K): x=R[:,i];print(k,np.isfinite(x).sum(),np.nanpercentile(x,[1,5,50,95,99]).round(2))
