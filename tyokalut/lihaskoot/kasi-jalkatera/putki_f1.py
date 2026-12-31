"""vessels and nerves keep their own light mesh, as only the corners moved: a tube that is simplified again falls apart when seen from afar. python putki_f1.py -> ty/ulos/Z*.json"""
import json,os,sys,numpy as np
os.environ['ATLAS_TYO']='ty';sys.path.insert(0,os.environ['REPO']+'/tyokalut/sukuelimet')
D='raw_b/';M=json.load(open(D+'osat.json'));I=np.fromfile(D+'i.bin',np.uint32).reshape(-1,3);J=np.fromfile(D+'j.bin',np.uint32).reshape(-1,3);v=np.fromfile(D+'v.bin',np.uint16).reshape(-1,8)[:,:3]/65535*M['sc']+np.array(M['lo'])
P={p['id']:p for p in M['osat']}
for f in sorted(os.listdir('osat')):
    i=f[:-5];p=P[i]
    if len(json.load(open('osat/'+f))['V'])//3!=p['v'] : 
        continue
    z=json.load(open('osat/'+f));V=np.array(z['V']).reshape(-1,3);a,_,b,c=p['a'];F=I[b:b+p['f']];G=J[c:c+p['f1']];d=np.linalg.norm(V-v[a:a+p['v']],axis=1)
    same=np.array_equal(np.array(z['F']).reshape(-1,3),F);e=np.linalg.norm(V[F[:,0]]-V[F[:,1]],axis=1);e0=np.linalg.norm((v[a:a+p['v']])[F[:,0]]-(v[a:a+p['v']])[F[:,1]],axis=1)
    print(i,'sama F' if same else 'ERI F',d.max().round(1),np.median(d).round(3),'reunat',np.abs(e-e0).max().round(1))
    if i[0]=='Z' and same: z.update(F1=G.ravel().tolist(),jarj=1);json.dump(z,open('ty/ulos/'+f,'w'))
