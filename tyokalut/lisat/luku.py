# luku.py: reads the decoded atlas (pura.mjs) -> parts with positions in mm, fine triangles, skin weights
import json,sys,numpy as np
sys.path.insert(0,'/'.join(__file__.split('/')[:-2])+'/src' if '/' in __file__ else '../src')
class A: pass
def lue(site,T):
    o=A();o.M=json.load(open(site+'/data/osat.json'));o.P=o.M['parts'];V=np.fromfile(T+'/a.v',np.uint8).reshape(-1,16);W=np.fromfile(T+'/a.w',np.uint8).reshape(-1,8);F=np.fromfile(T+'/a.i','<u4').reshape(-1,3)
    vo=np.cumsum([0]+[p['v'] for p in o.P]);fo=np.cumsum([0]+[p['f']//3 for p in o.P]);X=V[:,:6].copy().view('<u2').astype(float)/65535*o.M['sc']+np.array(o.M['lo']);o.lo=np.array(o.M['lo']);o.sc=o.M['sc']
    o.D={};o.raw={};o.w={};o.k={}
    for k,p in enumerate(o.P): s=slice(vo[k],vo[k+1]);o.D[p['id']]=(X[s],F[fo[k]:fo[k+1]].astype(np.int64));o.raw[p['id']]=V[s];o.w[p['id']]=W[s];o.k[p['id']]=k
    o.I={p['id']:p for p in o.P};return o
