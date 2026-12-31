"""my parts from the old base (m0_vanha) onto a newer one (m0): muscles as they are, vessels keep their shift"""
import json,numpy as np,glob,os
def base(w):
    M=json.load(open(w+'/osat.json'));X=np.fromfile(w+'/x').reshape(-1,3);return {m['id']:m for m in M},X
O,XO=base('m0_vanha');N,XN=base('m0');LO=json.load(open('m0/lo.json'));RAW=np.fromfile('m0/raw',np.uint8).reshape(-1,16);WG=np.fromfile('m0/w',np.uint8).reshape(-1,8)
for f in sorted(glob.glob('varm/osat15/*.json')):
    z=json.load(open(f));i=z['id'];v=np.array(z['V']).reshape(-1,3)
    if N[i]['s']!='muscle':
        o,n=O[i],N[i];assert o['v']==n['v'] and o['f']==n['f'],i;b=slice(n['v0'],n['v0']+n['v']);d=v-XO[o['v0']:o['v0']+o['v']];v=XN[b]+d;raw=RAW[b].copy();z['W']=WG[b].ravel().tolist();print(N[i]['n'],N[i]['e'],'%.1f'%np.linalg.norm(d,axis=1).max(),'pohja %.1f'%np.linalg.norm(XN[b]-XO[o['v0']:o['v0']+o['v']],axis=1).max())
    else: raw=np.array(z['raw'],np.uint8).reshape(-1,16)
    raw[:,:6]=np.ascontiguousarray(np.round((v-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2')).view(np.uint8).reshape(-1,6);z['V']=v.round(3).ravel().tolist();z['raw']=raw.ravel().tolist();json.dump(z,open('osat/'+i+'.json','w'))
