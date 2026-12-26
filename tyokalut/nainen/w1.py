import json,numpy as np,sys
M=json.load(open('raw.json'));rig=json.load(open('rig.json'));g=[x['n'] for x in rig['groups']]
raw=np.fromfile('raw.v',np.uint8).reshape(-1,16);X=raw[:,:6].copy().view('<u2')/65535*M['sc']+np.array(M['lo']);w=np.fromfile('raw.w',np.uint8).reshape(-1,8);IX=np.fromfile('raw.i','<u4');P=M['parts'];vo=np.cumsum([0]+[p['v'] for p in P]);fo=np.cumsum([0]+[p['f'] for p in P])
for n in sys.argv[1:]:
  for k,p in enumerate(P):
    if p['en']==n:
      x=X[vo[k]:vo[k+1]];W=np.zeros(61);q=w[vo[k]:vo[k+1]]
      for j in range(4): np.add.at(W,q[:,j],q[:,4+j]/255)
      f=IX[fo[k]:fo[k+1]].astype(int);print(k,n,p['v'],p['f'],x.min(0).round(),x.max(0).round(),'idx',f.min(),f.max(),vo[k],{g[i]:round(W[i]/p['v'],3) for i in np.argsort(-W)[:9] if W[i]>0},p['fi'] if 'fi' in p else p['n'])
