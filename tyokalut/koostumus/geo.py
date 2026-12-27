import numpy as np,json
H='/tmp/claude-0/s/453578437598/scratchpad/teht_koostumus/'
M=json.load(open(H+'d/osat.json'));lo=np.array(M['lo']);sc=M['sc'];P=M['parts']
_r=np.fromfile(H+'d/v16',np.uint8).reshape(-1,16);XYZ=_r[:,:6].copy().view('<u2').astype(float)/65535*sc+lo;NRM=_r[:,8:11].view(np.int8).astype(float)/127
W8=np.fromfile(H+'d/w8',np.uint8).reshape(-1,8);IDX=np.fromfile(H+'d/idx','<u4')
def part(p): return XYZ[p['v0']:p['v0']+p['v']],IDX[p['f0']:p['f0']+p['f']].reshape(-1,3).astype(int)
def byid(i): return next(p for p in P if p['id']==i)
