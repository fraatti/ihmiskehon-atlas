import json,numpy as np
M=json.load(open('raw.json'));raw=np.fromfile('raw.v',np.uint8).reshape(-1,16);X=raw[:,:6].copy().view('<u2')/65535*M['sc']+np.array(M['lo']);P=M['parts'];vo=np.cumsum([0]+[p['v'] for p in P]);o={}
for k,p in enumerate(P):
    e=p['en']
    if 'left' in e and any(z in e for z in('second metacarpal','third metacarpal','fifth metacarpal','first metacarpal','humerus','ulna')) and p['s']=='bone':
        x=X[vo[k]:vo[k+1]];i=np.argsort(x[:,2]);print(e,'prox',x[i[-40:]].mean(0).round(),'dist',x[i[:40]].mean(0).round())
r=json.load(open('rig.json'))
for g in r['groups']:
    if g['n'] in('humL','ulnaL','radL','handL','d2aL','clavL','scapL'):print(g['n'],[(j['d'],j['a'],[round(v) for v in j['p']]) for j in g['j']])
