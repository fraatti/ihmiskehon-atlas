# one common strength factor for the muscles that cross only the shoulder; deltoid parts split by this body's volume / fibre length
import json,re,numpy as np,sys
from scipy.optimize import minimize_scalar
K=json.load(open('kyky_ennen.json'));raw=json.load(open('ennen/data/lihasmalli.json'))
F0={m['n']:m['F'] for m in raw['arm']['m']};l0={m['n']:m['l0'] for m in raw['arm']['m']}
now={'DELT1':2.08,'DELT2':2.17,'DELT3':6.27,'SUPSP':2.86}
def cur(b):
    if b in now:return now[b]
    if re.match('PEC',b):return 1.95
    if re.match('LAT|TMAJ',b):return 2.05
    if b=='CORB':return 1.83
    return 1.6
GH=re.compile('^(DELT|PEC|LAT|TMAJ|TMIN|CORB|SUPSP|INFSP|SUBSC)')
V={'DELT1':65.3,'DELT2':92.2,'DELT3':172.9};P={k:V[k]/l0[k] for k in V};tot=sum(F0[k] for k in V);rel={k:tot*P[k]/sum(P.values())/F0[k] for k in V} if len(sys.argv)<2 else {k:1 for k in V}
if len(sys.argv)>1 and sys.argv[1]=='35': rel={'DELT1':1,'DELT2':1,'DELT3':3.5}
T=[t for t in K if t['dir'][0] in('aE','aP')]
def parts(t):
    a=o=0
    for b,v in t['m'].items():
        if GH.match(b): a+=v/cur(b)*rel.get(b,1)
        else: o+=v
    return a,o
def cost(c): return sum(t['w']*np.log((c*parts(t)[0]+parts(t)[1])/t['t'])**2 for t in T)
c=minimize_scalar(cost,bounds=(.5,6),method='bounded').x
print('c',round(c,3),'osien suhteet',{k:round(v,3) for k,v in rel.items()},'kertoimet',{k:round(c*v,2) for k,v in rel.items()})
for t in T: a,o=parts(t);print(t['n'].ljust(22),'mitattu %4.0f malli %4.0f (%.2f)'%(t['t'],c*a+o,(c*a+o)/t['t']),'nyt %.0f'%t['s'])
