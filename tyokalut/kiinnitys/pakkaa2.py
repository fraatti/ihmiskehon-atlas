# old areas + uudet.pkl -> pa.* for pakkaa2.mjs, and the state of each muscle's two ends -> hermotus.json
import re; exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/pohja.py').read())
s=open(T+'skr/mallinna.py').read(); exec(s[s.index("EI={"):s.index("PRE=")])
_,LA=load_areas(T+'lahde0.muoto.json'); O=pickle.load(open(T+'uudet.pkl','rb')); X=[(a['bone'],a['r'],a['m'],a['v'],a['f'],0,1) for a in LA]+[(a['bone'],a['r'],a['m'],a['v'],a['f'],a['src'],0) for a in O]
json.dump([dict(k=k,r=r,m=m,nv=len(v),nf=len(f),s=s_,old=o) for k,r,m,v,f,s_,o in X],open(T+'pa.json','w'))
np.concatenate([x[3] for x in X]).astype('<f4').tofile(T+'pa.v'); np.concatenate([x[4] for x in X]).astype('<u4').tofile(T+'pa.f')
H=json.load(open(T+'hermotus0.json')); Lt=json.load(open(T+'j/data/lihastiedot.json')); A={};B={};ST={}
for k,r,m,v,f,s_,o in X:
    B[k]=B.get(k,0)+1
    for i in m: A.setdefault(i,[0,0])['ak'.index(r)]+=1; ST.setdefault((i,r),set()).add('zlm'[s_])
H['a']=A;H['b']=B;e={};t={};C={}
for i,p in enumerate(P):
    if p['s']!='muscle': continue
    q=''
    for r in 'ak':
        s_=ST.get((p['id'],r)); c='e' if not s_ and p['n'] in EI[r] else '-' if not s_ else ''.join(sorted(s_)); c={'z':'z','l':'l','m':'m','mz':'y','lm':'k','lz':'l','lmz':'k'}.get(c,c); q+=c; C[c]=C.get(c,0)+1
        if c=='e': x=Lt[p['n']][{'a':'alku','k':'kiinnitys'}[r]]; t.setdefault(p['n'],{})[r]=x
    e[p['id']]=q
H['e']=e;H['t']=t; json.dump(H,open(T+'uusi/data/hermotus.json','w'),ensure_ascii=False,separators=(',',':')); print('päiden tila',C)
print('lihasosia ilman yhtään aluetta',sum(p['s']=='muscle' and p['id'] not in A for p in P),'molemmat päät',sum(min(a)>0 for a in A.values()),'nimet, joilla puute',sorted({P[ID[i]]['n'] for i,q in e.items() if '-' in q}))
from collections import Counter; print('alueita lähteittäin',Counter(x[5] for x in X))
nm={}
for i,q in e.items(): nm.setdefault(P[ID[i]]['n'],[]).append(q)
full=lambda L:all('-' not in q for q in L); print('nimiä',len(nm),'kunnossa nyt',sum(map(full,nm.values())),'joista kokonaan lähteestä',sum(all(set(q)<=set('zle') for q in L) for L in nm.values()),'ei luuta kummassakaan',[n for n,L in nm.items() if all(q=='ee' for q in L)])
