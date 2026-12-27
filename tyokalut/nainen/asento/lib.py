import json,numpy as np
S='/tmp/claude-0/s/453578437598/scratchpad/';N=S+'kat/nainen/data/'
def nainen():
    m=json.load(open(N+'nainen.json'));V=np.fromfile(N+'nainen.v',np.uint8).reshape(-1,16);I=np.fromfile(N+'nainen.i','<u4');lo=np.array(m['lo']);vo=io=0
    for p in m['parts']:
        r=V[vo:vo+p['v']];p['V']=r[:,:6].copy().view('<u2').astype(float)*m['sc']/65535+lo;p['raw']=r;p['F']=I[io:io+p['f']].reshape(-1,3);p['vo']=vo;vo+=p['v'];io+=p['f']
    return m
def mies():
    J=json.load(open(S+'as/mies.json'));B=np.fromfile(S+'as/mies.bin','<f4').reshape(-1,3).astype(float);return {n:B[a:a+k] for n,a,k in J}
