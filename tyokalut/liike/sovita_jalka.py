# Strength of the thigh and hip muscles from measured joint torques. One factor for each group of muscles that do the same job; inside a group the source model's proportions stay.
# python3 sovita_jalka.py [kyky file]   (kyky_<dir>.json from kyky.mjs gives each muscle's greatest torque in every test pose with the factors of that dir)
import json,re,sys,numpy as np
from scipy.optimize import least_squares
K=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'kyky_ennen.json'))
now=[('^(vas|recfem)',1.01),('^(bflh|semi|bfsh|glmax|iliacus|psoas|sart|tfl|add|grac|glm|piri)',1.4)]  # factors in the dir that kyky was run on
G=json.loads(sys.argv[2]) if len(sys.argv)>2 else ['^vas','^recfem','^(bflh|semi|bfsh|glmax|addmag)','^(iliacus|psoas|sart|tfl)','^(glmed|glmin|piri)','^(addlong|addbrev|grac)']
T=[t for t in K if t['dir'][0] in('hF','hA','kF')]
FIXED=re.compile(sys.argv[3]) if len(sys.argv)>3 else None
def f0(b):
    if FIXED and FIXED.search(b): return None
    for r,v in now:
        if re.search(r,b):return v
    return None
B=np.zeros((len(T),len(G)));fix=np.zeros(len(T))
for i,t in enumerate(T):
    for b,v in t['m'].items():
        j=next((j for j,g in enumerate(G) if re.search(g,b)),None)
        if j is None or f0(b) is None: fix[i]+=v
        else: B[i,j]+=v/f0(b)
w=np.array([t['w'] for t in T])**.5;tt=np.array([t['t'] for t in T])
res=lambda x:w*np.log((B@np.exp(x)+fix)/tt)
s=least_squares(res,np.zeros(len(G))).x;k=np.exp(s);P=B@k+fix
for i,t in enumerate(T):print(t['n'].ljust(22),'paino %.1f mitattu %4.0f malli %4.0f (%.2f)'%(t['w'],tt[i],P[i],P[i]/tt[i]),'ennen %4.0f'%t['s'])
print({g:round(float(v),2) for g,v in zip(G,k)})
