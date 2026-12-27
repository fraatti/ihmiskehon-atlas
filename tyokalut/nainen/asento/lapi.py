from lib import *;import igl,pickle,sys
from concurrent.futures import ThreadPoolExecutor as TP
new=pickle.load(open(S+'as/uudet.pkl','rb'));W=nainen()['parts'];k=next(i for i,p in enumerate(W) if p['s']=='skin');T=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER
def run(o): # all points of the inner parts against the skin
    Y=[(p['V'] if o else x[0])[::4] for p,x in zip(W,new)];V,F=(W[k]['V'],W[k]['F']) if o else new[k];L=[i for i,p in enumerate(W) if p['s'] not in('skin','fat','fatv')];d=igl.signed_distance(np.concatenate([Y[i] for i in L]),V,F.astype(np.int64),sign_type=T)[0];r={};a=0
    for i in L:n=len(Y[i]);r[W[i]['id']]=(int((d[a:a+n]>.5).sum()),round(float(d[a:a+n].max()),1),n);a+=n
    return r
a,b=run(1),run(0);print('ihon läpi ennen',sum(x[0] for x in a.values()),'nyt',sum(x[0] for x in b.values()),'/',sum(x[2] for x in b.values()));print(*[(i,'ennen',a[i],'nyt',b[i]) for i in sorted(b,key=lambda i:-b[i][1])[:24]],sep='\n')
