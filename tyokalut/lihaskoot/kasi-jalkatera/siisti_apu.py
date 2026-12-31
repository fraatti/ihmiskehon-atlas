"""the last touches: python siisti.py kerros.txt  - at each place testit/kerros.mjs found, the muscle gives way a little and the vessel moves out; every muscle stays the mirror image of its twin"""
import sys,re;sys.argv=['x','foot'];from ker import *;import os,glob
LO=json.load(open(W+'/lo.json'));B={m['id']:m for m in M};N={};MIR=np.array([-1.,1,1])
OFF={r:np.array([float(q) for q in re.search(r'peilikuvan ero mm \S+ \[([^\]]*)\]',open('o_%s.txt'%r).read()).group(1).split()]) for r in('hand','foot')}
Z={};V={};V0={}
for f in glob.glob('osat/*.json'):
    z=json.load(open(f));i=z['id'];Z[i]=z;V[i]=np.array(z['V']).reshape(-1,3);V0[i]=np.array(json.load(open('varm/osat4/%s.json'%i))['V']).reshape(-1,3)
F={i:np.array(z['F']).reshape(-1,3) for i,z in Z.items()};MU={i for i in Z if B[i]['s']=='muscle'};L={(B[i]['n'],B[i]['e']):i for i in Z};name={m['n']+' '+m['e']:m for m in M}
def nor(v,t):
    u,k=np.unique(v.round(3),axis=0,return_inverse=True);k=k.ravel();n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);A=np.zeros_like(u);[np.add.at(A,k[t[:,c]],n) for c in range(3)];return (A/np.maximum(np.linalg.norm(A,axis=1),1e-9)[:,None])[k]
def shape(m): return (V[m['id']],F[m['id']]) if m['id'] in V else mesh(m)
def out(m,p): # the way out of part m from the place p inside it
    v,t=shape(m);c=v[t].mean(1);b=np.concatenate([v[t].reshape(-1,3),c]);d,j=cKDTree(b).query(p);return (b[j]-p)/max(d,1e-6),d
from scipy.spatial import cKDTree
def save(i,v):
    z=Z[i];raw=np.array(z['raw'],np.uint8).reshape(-1,16);u=np.round((v-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2');raw[:,:6]=np.ascontiguousarray(u).view(np.uint8).reshape(-1,6)
    if i in MU: raw[:,8:11]=np.round(nor(v,F[i])*127).astype(np.int8).view(np.uint8)
    z['V']=v.round(3).ravel().tolist();z['raw']=raw.ravel().tolist();json.dump(z,open('osat/%s.json'%i,'w'))
