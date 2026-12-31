import json,sys,numpy as np,scipy.sparse as sp,glob
D=sys.argv[1:]
for f in sorted(glob.glob('osat/FMA*.json')):
    r=[];n=''
    for d in D:
        try: z=json.load(open(d+f[4:]))
        except Exception: r.append('-');continue
        v=np.array(z['V']).reshape(-1,3);t=np.array(z['F']).reshape(-1,3);u,k=np.unique(v.round(2),axis=0,return_inverse=True);k=k.ravel();e=k[t];A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(len(u),)*2);l=sp.csgraph.connected_components(A,directed=False)[1];b=np.bincount(l);r.append('%d:%s'%(len(b),','.join(map(str,sorted(b)[-6:]))))
    if len(set(x.split(':')[0] for x in r))>1: print(f[5:-5],' | '.join(r))
