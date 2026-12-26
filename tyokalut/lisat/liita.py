#!/usr/bin/env python3
"""liita.py <site> [--kirjoita]: adds the 50 measured / Z-Anatomy parts to the male atlas of <site>.
Without --kirjoita everything is worked out and checked, but <site> is left as it is.
Reads muodot.npz + tiedot.json + painot.npz (made by siisti.py, viim.py, harvenna.py, tiedot.py, painot.py). All bytes of parts that do not change are copied as they are.
New chunk data/lisat.bin: vessels, thoracic duct, lymph nodes, eyelid plates. The 14 nerves whose trunk was schematic are rewritten inside data/hermosto.bin under their old ids."""
import sys,os,json,subprocess,shutil,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
if len(sys.argv)<2: sys.exit(__doc__)
SITE=os.path.abspath(sys.argv[1]);GO='--kirjoita' in sys.argv;T=H+'/tyo/ajo'
shutil.rmtree(T,ignore_errors=True);os.makedirs(T)
from scipy.spatial import cKDTree
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
from leikkaus import CUT,NERVE,jaa,kompo
M=json.load(open(SITE+'/data/osat.json'))
if any(p['id']=='sga_L' for p in M['parts']): sys.exit('Osat ovat jo sivustossa, mitään ei muutettu.')
assert np.allclose(M['lo'],[-329.3791198730469,-239.2875982115683,-12.45927320393757]) and abs(M['sc']-1685.38296)<1e-3,'the frame of the atlas has changed: the new parts must be fitted again'
subprocess.run(['node',H+'/pura.mjs',SITE,T],check=True,cwd=H)
from luku import lue
a=lue(SITE,T);TI=json.load(open(H+'/tiedot.json'));Z=np.load(H+'/muodot.npz');lo,sc=a.lo,a.sc
G={i:(Z[i+'.v'].astype(float),Z[i+'.f'].astype(np.int64),Z[i+'.c']) for i in TI}
ORDER={'artery':0,'vein':1,'lymf':2,'lig':3};NEW=sorted([i for i in TI if 'into' not in TI[i]],key=lambda i:(ORDER[TI[i]['s']],i));MER={TI[i]['into']:i for i in TI if 'into' in TI[i]}
for i in MER: assert i in a.I and a.I[i]['s']=='nervep',i
def vn(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);r=np.zeros_like(v)
    for k in range(3): np.add.at(r,f[:,k],n)
    return r/(np.linalg.norm(r,axis=1,keepdims=True)+1e-12)
def outw(v,f): # each closed piece has its faces outwards
    f=f.copy();l=kompo(v,f)
    for c in np.unique(l):
        m=l==c;x=v[f[m]]-v[f[m]].mean((0,1))
        if np.einsum('ij,ij->i',x[:,0],np.cross(x[:,1],x[:,2])).sum()<0: f[m]=f[m][:,::-1]
    return f
G={i:(v,outw(v,f),c) for i,(v,f,c) in G.items()};NO={i:vn(v,f) for i,(v,f,c) in G.items()}
# ---- ambient shading: own shape and the family of the part, as in bake.py
S=np.random.default_rng(1).normal(size=(4000,3));S/=np.linalg.norm(S,axis=1,keepdims=True)
def ao(mi,v,n,N,far):
    out=np.zeros(len(v));m=len(v)
    for k in range(N):
        d=S[(np.arange(m)*7+k*131)%4000]+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True);loc,ri,_=mi.intersects_location(v+n*.12+d*.05,d,multiple_hits=False);out[ri]+=np.clip(1-np.linalg.norm(loc-v[ri],axis=1)/far,0,1)**.7
    return 1-out/N
def mesh(L):
    o=0;V=[];F=[]
    for v,f in L: V.append(v);F.append(f+o);o+=len(v)
    return RMI(trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False))
KEEP={}
for i,n in MER.items():
    k,s=n.rsplit('_',1);v,f=a.D[i];K,X=jaa(v,f,CUT[k][s=='R']);assert len(X)>=len(CUT[k][s=='R']),(n,'the old trunk was not found: has the nerve been changed already?')
    m=np.zeros(len(f),bool)
    for q,_ in K: m|=q
    u=np.unique(f[m]);mp=np.full(len(v),-1);mp[u]=np.arange(len(u));KEEP[i]=(u,mp[f[m]])
fam={'nervep':'x'};other=[a.D[i] for i,p in a.I.items() if p['s'] in('artery','vein','digest','uro','endo','resp','heart')]
Mo=mesh(other+[G[i][:2] for i in NEW]);Mx=mesh([a.D[i] for i,p in a.I.items() if p['s']=='nervep' and i not in MER]+[(a.D[i][0][KEEP[i][0]],KEEP[i][1]) for i in MER]+[G[n][:2] for n in MER.values()])
AO={i:(ao(mesh([(v,f)]),v,NO[i],28,min(60,max(6,np.ptp(v,axis=0).max()*.5))),ao(Mx if 'into' in TI[i] else Mo,v,NO[i],28,45)) for i,(v,f,c) in G.items()}
# ---- distance along the vessel or nerve (for the pulse and the nerve signal)
def tree(s):
    I=[i for i,p in a.I.items() if p['s']==s];return cKDTree(np.concatenate([a.D[i][0] for i in I])),np.concatenate([a.raw[i][:,12:14].copy().view('<u2').ravel()/10 for i in I])
FT={s:tree(s) for s in('artery','vein','nervep')};FL={}
for i,(v,f,c) in G.items():
    s=TI[i]['s']
    if s not in FT: FL[i]=np.zeros(len(v));continue
    if s=='vein': c=c[::-1]
    t,fl=FT[s];r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];d,j=t.query(c[0],k=8);FL[i]=np.median(fl[j])+r[cKDTree(c).query(v)[1]]
def raw(i):
    v,f,c=G[i];q=np.zeros((len(v),16),np.uint8);u=np.round((v-lo)/sc*65535);assert u.min()>=0 and u.max()<=65535;q[:,:6]=u.astype('<u2').view(np.uint8).reshape(-1,6)
    for k in(0,1): q[:,6+k]=np.round(np.clip(AO[i][k],0,1)*255)
    q[:,8:11]=np.round(NO[i]*127).astype(np.int8).view(np.uint8);q[:,12:14]=np.clip(np.round(FL[i]*10),0,65535).astype('<u2').view(np.uint8).reshape(-1,2);return q
RAW={i:raw(i) for i in G}
# ---- skin weights (painot.py), checked against the bone groups of this site
WP=np.load(H+'/painot.npz');gr=[g['n'] for g in json.load(open(SITE+'/data/luusto.json'))['groups']];assert list(WP['ryhmat'])==gr,'the bone groups have changed: run painot.py again'
SW={i:WP[i] for i in G};assert all(len(SW[i])==len(G[i][0]) for i in G),'run painot.py again: the shapes have changed'
# ---- merged nerves: branches as they were + the new trunk
FV,FF,FW,FR={},{},{},{}
from scipy.sparse import coo_matrix,diags
def follow(v,f,w,tv,tw):
    """branches beside the new trunk move with it, and their own bends are evened out along the surface, so that a thin branch is not drawn into a ribbon"""
    D=np.zeros((len(v),len(gr)));E=np.zeros((len(tv),len(gr)))
    for k in range(4): np.add.at(D,(np.arange(len(v)),w[:,k]),w[:,4+k]/255.);np.add.at(E,(np.arange(len(tv)),tw[:,k]),tw[:,4+k]/255.)
    d,j=cKDTree(tv).query(v);b=np.clip((16-d)/12,0,1)[:,None];b=b*b*(3-2*b);D=D*(1-b)+E[j]*b
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);n=len(v);A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A.data[:]=1;A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(30): D=.45*D+.55*(A@D)
    j=np.argsort(-D,1)[:,:4];q=np.take_along_axis(D,j,1);q=np.round(q/q.sum(1,keepdims=True)*255).astype(int);q[:,0]+=255-q.sum(1);return np.concatenate([np.where(q>0,j,0),q],1).astype(np.uint8)
for i in NEW: FV[i],FF[i],FW[i],FR[i]=G[i][0],G[i][1],SW[i],RAW[i]
for i,n in MER.items(): u,f=KEEP[i];FV[i]=np.concatenate([a.D[i][0][u],G[n][0]]);FF[i]=np.concatenate([f,G[n][1]+len(u)]);FW[i]=np.concatenate([follow(a.D[i][0][u],f,a.w[i][u],G[n][0],SW[n]),SW[n]]);FR[i]=np.concatenate([a.raw[i][u],RAW[n]])
CH=list(MER)+NEW
def one(i): return dict(id=i,s='nervep' if i in MER else TI[i]['s'],v=len(FV[i]),f=int(FF[i].size))
json.dump(dict(lo=M['lo'],sc=sc,parts=[one(i) for i in CH]),open(T+'/raw.json','w'))
for x,D in(('v',FR),('i',{i:FF[i].astype('<u4') for i in CH}),('w',FW)): np.concatenate([D[i].reshape(-1) if x!='i' else D[i].ravel() for i in CH]).tofile(f'{T}/raw.{x}')
subprocess.run(['node',H+'/koodaa.mjs',SITE,T],check=True,cwd=H);ENC={e['id']:e for e in json.load(open(T+'/enc.json'))};EB=open(T+'/enc.bin','rb').read()
# ---- what touches what: the rule of contact2.py (0.35 points / mm2, 2.6 mm, at least 8 pairs, at most 18)
P=M['parts'];ix={p['id']:k for k,p in enumerate(P)}
for i in NEW: ix[i]=len(ix)
rng=np.random.default_rng(3)
def samp(v,f):
    A=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2;m=int(min(60000,max(60,A.sum()*.35)));j=rng.choice(len(f),m,p=A/A.sum());u=rng.random((m,2));q=u.sum(1)>1;u[q]=1-u[q];o=v[f[j]];return o[:,0]+u[:,:1]*(o[:,1]-o[:,0])+u[:,1:]*(o[:,2]-o[:,0])
PS=[];II=[]
for i,k in ix.items():
    if i in a.I and a.I[i]['s']=='skin': continue
    s=samp(FV[i],FF[i]) if i in FV else samp(*a.D[i]);PS.append(s);II.append(np.full(len(s),k))
PS=np.concatenate(PS);II=np.concatenate(II);chg=np.isin(II,[ix[i] for i in CH]);near=cKDTree(PS[chg]).query(PS,distance_upper_bound=2.7)[0]<2.7;q=PS[near];qi=II[near];_,j=cKDTree(PS).query(q,k=14,distance_upper_bound=2.6);r=np.repeat(np.arange(len(q)),14);j=j.ravel();ok=j<len(PS);r,j=r[ok],j[ok];x,y=qi[r],II[j];m=x!=y;x,y,pt=x[m],y[m],q[r[m]]
key=np.minimum(x,y).astype(np.int64)*4000+np.maximum(x,y);uq,inv,cn=np.unique(key,return_inverse=True,return_counts=True);mid=np.stack([np.bincount(inv,pt[:,d]) for d in range(3)],1)/cn[:,None];chk={ix[i] for i in CH};PAIR={}
for k,c,p in zip(uq.tolist(),cn.tolist(),mid):
    s,t=divmod(k,4000)
    if c>=8 and (s in chk or t in chk):
        for u,w in((s,t),(t,s)): PAIR.setdefault(u,[]).append((c,w,p.round().astype(int).tolist()))
# ---- records
def fields(p,n):
    t=TI[n];p['d']=t['d'];p['mo']=t['mo'];p['mi']=t['mi'];p['lah']=t['lah']
    if t['vertailu']: p['vertailu']=t['vertailu']
old=json.dumps([p for p in P if p['id'] not in MER],ensure_ascii=False)
for i,n in MER.items():
    p=P[ix[i]];d=p['d'];fields(p,n);p['d']=TI[n]['d']
for i in NEW:
    t=TI[i];p=dict(id=i,n=t['n'],l=t['l'],s=t['s'],d='',e=t['e'],v=0,f=0,c=[],x=0,k=int(t['s'] in('artery','vein')),en='');fields(p,i);P.append(p)
for k in chk: P[k]['c']=[[w,*p] for c,w,p in sorted(PAIR.get(k,[]),key=lambda z:-z[0])[:18]]
for k,L in PAIR.items():
    if k in chk: continue
    c=P[k]['c'];have={x[0]:x for x in c}
    for n,w,p in sorted(L,key=lambda z:-z[0]):
        if w not in chk or w in have: continue
        if len(c)>=18: # a full list gives up its weakest contacts, at most three
            if sum(x[0]>=len(M['parts'])-len(NEW) for x in c)>=3: break
            q=[z for z in range(len(c)) if c[z][0]<len(P)-len(NEW)][-1];c.pop(q)
        c.append([w,*p])
for k,p in enumerate(P): # a nerve whose schematic trunk is gone may no longer touch a neighbour
    if k not in chk: p['c']=[x for x in p['c'] if x[0] not in chk or any(w==x[0] for _,w,_ in PAIR.get(k,[]))]
# ---- bytes
CN={c['f']:n for n,c in enumerate(M['chunks'])};g=CN['data/hermosto.bin'];src=open(SITE+'/data/hermosto.bin','rb').read();out=[];off=0
def setenc(p,e,o,g): p['v'],p['f'],p['f1'],p['b'],p['g'],p['o']=e['v'],e['f'],e['f1'],e['b'],g,o
for p in sorted([p for p in P if p.get('g')==g],key=lambda p:p['o']):
    if p['id'] in MER: e=ENC[p['id']];b=EB[e['o']:e['o']+sum(e['b'])];setenc(p,e,off,g)
    else: b=src[p['o']:p['o']+sum(p['b'])];p['o']=off
    out.append(b);off+=len(b)
HB=b''.join(out);M['chunks'][g]['n']=len(HB);out=[];off=0;ng=len(M['chunks'])
for i in NEW: e=ENC[i];b=EB[e['o']:e['o']+sum(e['b'])];setenc(P[ix[i]],e,off,ng);out.append(b);off+=len(b)
LB=b''.join(out);M['chunks'].append(dict(f='data/lisat.bin',n=len(LB)))
KEY=['id','n','l','s','d','e','v','f','c','x','k','en','f1','g','o','b']
def rowj(p): return json.dumps({**{k:p[k] for k in KEY if k in p},**{k:v for k,v in p.items() if k not in KEY}},ensure_ascii=False,separators=(',',':'))
head={k:v for k,v in M.items() if k!='parts'};OS=json.dumps(head,ensure_ascii=False,separators=(',',':'))[:-1]+',"parts":[\n'+',\n'.join(map(rowj,P))+'\n]}'
json.loads(OS)
# ---- code: small changes at fixed places; each place must be found exactly once
def sub(f,L):
    t=open(SITE+'/'+f,encoding='utf-8').read()
    for x,y,*soft in L:
        if y in t or soft and t.count(x)!=1: continue
        assert t.count(x)==1,(f,x[:70],t.count(x));t=t.replace(x,y)
    return t
CODE={'atlas.js':sub('atlas.js',[
 ("  skin:   {a:'#d0a187'","  lymf:   {a:'#9fb86a', b:'#7c954c', r:.42, cc:.4,  kind:0},\n  skin:   {a:'#d0a187'"),
 ("  {k:'umr',n:'Rauhaset ja perna',c:'#dba04f',s:['endo']},\n","  {k:'umr',n:'Rauhaset ja perna',c:'#dba04f',s:['endo']},\n  {k:'imu',n:'Imusolmukkeet ja imutiet',c:'#a9c46c',s:['lymf']},\n"),
 ("nervep:[13,.5,.6], heart","nervep:[13,.5,.6], lymf:[9,.35,.6], heart"),
 ("nervep:.42, sense:.6","nervep:.42, lymf:.5, sense:.6"),
 ("if (nainen.on) nainen.source(p, e, html);","if (nainen.on || p.mi) nainen.source(p, e, html);"),
 ("p.e === 'R' ? ', oikea' : ''); p.q = fold(","p.e === 'R' ? ', oikea' : '') + (!nainen.on && p.mo === 'mitoista' ? ' (mallinnettu)' : ''); p.q = fold("),
 ]),'nainen.js':sub('nainen.js',[
 ("export function source(p, e, html) {if (MADE[p.mo]) {","export function source(p, e, html) {if (p.mi) {const x = html('p'); x.className = 'k'; x.textContent = p.mi; e.append(x); for (const q of p.lah || []) {const u = /https:\\/\\/[^\\s,;)]+/.exec(q)?.[0], y = html('p'); y.className = 'k'; y.textContent = 'Lähde: '; if (u) {const a = html('a'); a.href = u; a.target = '_blank'; a.rel = 'noopener'; a.textContent = u.replace('https://', '').replace(/\\/$/, ''); y.append(a, q.replace(u, ''));} else y.append(q); e.append(y);}} else if (MADE[p.mo]) {"),
 ("(ref ? `(vaihtelu ${span})` : span)","(ref ? `(${/^[\\d−-]/.test(span) ? 'vaihtelu ' : ''}${span})` : span)",'soft'),
 ]),'index.html':sub('index.html',[
 ("Z-Anatomy), CC BY-SA 4.0</li>\n","Z-Anatomy), CC BY-SA 4.0</li>\n      <li><a href=\"https://www.z-anatomy.com/\">Z-Anatomy</a>: imusolmukkeiden, pakaran ja lantion valtimoiden, ulomman kaulalaskimon, luomien tukilevyjen ja hermorunkojen paikat, CC BY-SA 4.0. Muodot on sovitettu tähän kehoon.</li>\n"),
 ])}
osz=os.path.getsize;grow=len(HB)-osz(SITE+'/data/hermosto.bin')+len(LB)+len(OS.encode())-osz(SITE+'/data/osat.json')
print('uusia osia',len(NEW),'yhdistettyjä hermoja',len(MER),'osia yhteensä',len(P));print('hermosto.bin',osz(SITE+'/data/hermosto.bin'),'->',len(HB),'| lisat.bin',len(LB),'| osat.json +',len(OS.encode())-osz(SITE+'/data/osat.json'),'| kasvu yhteensä',round(grow/1e6,3),'Mt')
print('suurin särmän venymä koeasennoissa, mm:',{(MER.get(e['id']) or e['id']):e['venyma'] for e in ENC.values() if e['venyma']>4});print('ilman kontakteja:',[P[k]['n'] for k in chk if not P[k]['c']])
assert json.dumps([p for p in P[:len(P)-len(NEW)] if p['id'] not in MER],ensure_ascii=False)!='' and grow<2e6
if GO:
    open(SITE+'/data/hermosto.bin','wb').write(HB);open(SITE+'/data/lisat.bin','wb').write(LB);open(SITE+'/data/osat.json','w',encoding='utf-8').write(OS)
    for f,t in CODE.items(): open(SITE+'/'+f,'w',encoding='utf-8').write(t)
    print('kirjoitettu:',SITE)
else: print('koeajo: mitään ei kirjoitettu (lisää --kirjoita)')
