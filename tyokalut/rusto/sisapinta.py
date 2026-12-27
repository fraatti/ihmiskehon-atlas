# after viimeistele.py: lifts the inner side of every cartilage 0.1 mm further off the bone (simplifying no longer pushes it into the bone) and gives it full light, so the hairline seen in a cut is pale
import json,pickle,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/t/'; J=json.load(open(H+'uudet.json')); rep,L=pickle.load(open(H+'valmis.pkl','rb')); by={l['name']:l for l in L}; B=bytearray(open(H+'uudet.bin','rb').read())
if J[0].get('sisa'): raise SystemExit('jo tehty')
at=0; T=np.array
for j in J:
    n=j['v']; x=np.frombuffer(B,np.float32,n*3,at).reshape(-1,3).copy(); a0=at+n*15; at+=n*19+j['f']*4
    if j.get('rep') is not None: continue
    ls=[]; o=0
    # pieces in file order: match by first vertex
    while o<n:
        l=next(l for l in L if len(l['v'])<=n-o and np.abs(T(l['v'][:3])-x[o:o+3]).max()<.01); m=len(l['v'])//2; assert m==len(l['V']),(l['name'],m,len(l['V']))
        O,Q=x[o:o+m],x[o+m:o+2*m]; d=O-Q; h=np.linalg.norm(d,axis=1); k=h>.15; Q[k]+=d[k]/h[k,None]*np.minimum(.1,.25*h[k])[:,None]
        for q in(a0,a0+n): 
            A=np.frombuffer(B,np.uint8,n,q); 
            A[o+m:o+2*m]=235
        o+=2*m
    B[at-n*19-j['f']*4:at-n*19-j['f']*4+n*12]=x.astype(np.float32).tobytes()
J[0]['sisa']=1; open(H+'uudet.bin','wb').write(B); json.dump(J,open(H+'uudet.json','w')); print('ok')
