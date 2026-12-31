"""the last touches: python siisti.py kerros.txt  - at each place testit/kerros.mjs found, the muscle gives way a little and the vessel moves out; every muscle stays the mirror image of its twin"""
import sys,re;TX=sys.argv[1];sys.argv=['x','foot'];from ker import *;import os,glob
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
mv={i:[] for i in Z};n=0
for l in open(TX,encoding='utf8'):
    q=re.match(r'\s+(\S+)\|(\S+): osa toisen osan sisällä ([\d.]+) mm, (hyväksytty|raja) ([\d.]+)(?: \(vara [\d.]+\))?, (.+?) osan (.+?) sisällä, kohdassa (-?\d+), (-?\d+), (-?\d+)',l)
    if not q: continue
    x=name.get(q[6]);y=name.get(q[7])
    if not x or not y: print('ei nimeä',q[6],q[7]);continue
    more=min((float(q[3])-float(q[5])-(.1 if q[4]!='raja' else 0)+.12)*float(os.environ.get('KERTAA','1')),3.);p=np.array([float(q[i]) for i in(8,9,10)]);a=x['id'] in Z;b=y['id'] in Z and y['id'] in MU
    if not(a or b): continue
    vx=shape(x)[0];d,j=cKDTree(vx).query(p);p=vx[j] if d<2 else p;s,_=out(y,p);tube=a and x['id'] not in MU;n+=1
    if a: mv[x['id']].append((p,s*more*(.8 if tube else .6 if b else 1.),0))
    if b: mv[y['id']].append((p,-s*more*(.45 if tube else .6 if a else 1.),1))
def field(v,nn,P,R):
    S=np.zeros(len(v));A=np.zeros_like(v);T=np.zeros(len(v))
    for p,d,face in P:
        w=np.exp(-((v-p)**2).sum(1)/R**2)
        if face: w=w*np.clip(-(nn@d)/max(np.linalg.norm(d),1e-9)*2,0,1)
        S+=w;A+=w[:,None]*d;T=np.maximum(T,w)
    return A/np.maximum(S,1e-9)[:,None]*T[:,None]
def cap(new,old,c): d=new-old;l=np.linalg.norm(d,axis=1);return old+d*np.minimum(1,c/np.maximum(l,1e-9))[:,None]
def save(i,v):
    z=Z[i];raw=np.array(z['raw'],np.uint8).reshape(-1,16);u=np.round((v-LO['lo'])/LO['sc']*65535).clip(0,65535).astype('<u2');raw[:,:6]=np.ascontiguousarray(u).view(np.uint8).reshape(-1,6)
    if i in MU: raw[:,8:11]=np.round(nor(v,F[i])*127).astype(np.int8).view(np.uint8)
    z['V']=v.round(3).ravel().tolist();z['raw']=raw.ravel().tolist();json.dump(z,open('osat/%s.json'%i,'w'))
top=0
for i in Z:
    if i in MU:
        if B[i]['e']!='R': continue
        j=L[(B[i]['n'],'L')];off=OFF['hand' if V[i][:,2].mean()>500 else 'foot'];P=mv[i]+[((p+off)*MIR,d*MIR,f) for p,d,f in mv[j]]
        if not P: continue
        v=V[i];nn=nor(v,F[i]);d=field(v,nn,P,3.5)
        # a thin place gives way only a part of its thickness
        tr=cKDTree(v);k=tr.query(v,k=min(60,len(v)))[1];opp=(nn[k]*nn[:,None]).sum(2)<-.3;dist=np.where(opp,np.linalg.norm(v[k]-v[:,None],axis=2),9.).min(1);l=np.linalg.norm(d,axis=1);d*=np.minimum(1,.3*dist/np.maximum(l,1e-9))[:,None]
        new=cap(v+d,V0[i],2.5);top=max(top,np.linalg.norm(new-V0[i],axis=1).max());save(i,new);save(j,new*MIR-off)
    elif mv[i]: new=V[i]+field(V[i],None,mv[i],float(os.environ.get('SADE','8')));save(i,new)
print('kohtia',n,'lihas enintään %.1f mm'%top)
