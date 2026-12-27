# Limits every layer to the room in the joint, closes the solids, fits the menisci, bakes the shading and writes t/uudet.bin + t/uudet.json
from rk import *
import pickle,sys,os
sys.path.insert(0,H+'kirj')
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
def tm(v,f): return trimesh.Trimesh(v,f,process=False)
L=[]
for k in('polvi','pallot','kyynar','nilkka','kasi'):
    if os.path.exists(H+f't/L_{k}.pkl'): L+=pickle.load(open(H+f't/L_{k}.pkl','rb'))
MEN=pickle.load(open(H+'t/kierukat_raaka.pkl','rb'))
SID={'L':'left','R':'right'}
soft={'femH':['Reisiluun pään side','Lonkkamaljan rustoreunus'],'acet':['Reisiluun pään side'],'humH':['Olkanivelen rustoreunus'],'femD':['Eturistiside','Takaristiside'],'tibM':['Eturistiside','Takaristiside'],'tibL':['Eturistiside','Takaristiside']}
rep=[];SOL={}
for l in L:
    V,F,T=l['V'],l['F'],l['T']; N=normals(V,F,4); b=osa(l['bone']); lim=np.full(len(V),9.); bg=np.full(len(V),9.)
    base=near(V,b)[1]; V=base
    for o in l['opp']:
        m=osa(o); d=sdist(V,m); bg=np.minimum(bg,d); lim=np.minimum(lim,np.maximum(d,0)*l['share']-.03)
    nm,e=l['name'][:-1],l['name'][-1]
    for sn in soft.get(nm,[]):
        for i,p in enumerate(P):
            if p['n']==sn and p['e']==e:
                m=osa(i); r=RI(m); ds=sdist(V,m); q=V+N*.01; loc,ri,_=r.intersects_location(q,N,multiple_hits=False); up=np.full(len(V),9.); up[ri]=((loc-q[ri])*N[ri]).sum(1); lim=np.minimum(lim,np.where(ds<.03,0,np.maximum(up,0))-.05)
    if nm=='femH': lim=np.maximum(lim,np.minimum(.14,np.maximum(bg,0)*l['share'])) # the soft lip of the socket touches the bone in places: the layer stays whole there
    lim=np.maximum(lim,.0); t=np.minimum(T,lim); A=Lap(F,len(V))
    for _ in range(4): t=np.minimum(A@t,lim)
    # the bone's own facets may bulge between the points; keep the layer thin rather than broken where the joint has no room
    t=np.maximum(t,.02); v,f,h=layer(V,F,t,N,b,.3,5 if len(V)>1200 else 2,None,np.maximum(lim,.02)); n=len(V)
    a=igl.doublearea(Fl(V),I64(F))/200; fa=a/a.sum(); w=np.bincount(F.ravel(),np.repeat(a,3)/3,len(V)); w/=w.sum()
    inn=rim(V,F)[0]>2.5 if a.sum()>4 else np.ones(len(V),bool); l.update(v=v,f=f,nn=n,h=h)
    rep.append((l['name'],P[l['bone']]['n'],round(a.sum(),1),round((w*T).sum(),2),round((w*h).sum(),2),round(h.max(),2),round(w[h<.6*T].sum()*100),round(w[lim<.05].sum()*100),round(np.median(bg),1)))
    SOL[l['name']]=tm(v,f)
print('part, bone, area cm2, wanted mean, got mean, max, % of area under 60 % of wanted, % without room, median gap')
for r in rep: print(*r)
# menisci
KI={}
for s,e in(('left','L'),('right','R')):
    for k,q in(('MNS-M','Sisempi nivelkierukka'),('MNS-L','Ulompi nivelkierukka')):
        v,f=MEN[s,k]; v=v+(np.array([1.3 if e=='L' else -1.3,0,0]) if k=='MNS-M' else 0); i=next(i for i,p in enumerate(P) if p['n']==q and p['e']==e); m=tm(v,f)
        # the menisci lie on the cartilage of the shin bone and under that of the thigh bone: points inside a cartilage are moved to its surface
        m0=trimesh.Trimesh(v,f,process=True); v=np.array(m0.vertices);f=np.array(m0.faces); A=Lap(f,len(v)); Q=[SOL['femD'+e],SOL[('tibM' if k=='MNS-M' else 'tibL')+e],osa(en(s+' femur')),osa(en(s+' tibia'))]; mvd=np.zeros(len(v)); v0=v.copy()
        for it in range(12):
            for M in Q:
                d=sdist(v,M); j=np.where(d<.04)[0]
                if len(j): c=near(v[j],M)[1]; u=c-v[j]; u/=np.maximum(np.linalg.norm(u,axis=1),1e-6)[:,None]; g=np.where(d[j]<0,1,-1)[:,None]; v[j]=c+u*g*.05
            if it<9: D=v-v0; v=v0+A@(A@D)
        d=np.min([sdist(v,M) for M in Q],axis=0); mv=np.linalg.norm(v-v0,axis=1); m=tm(v,f)
        print(s,q,'moved mean %.2f max %.2f'%(mv.mean(),mv.max()),'inside others %.3f'%(d<-.05).mean(),'deepest %.2f'%d.min(),'volume cm3 %.2f'%(abs(m.volume)/1000),'to femur cartilage %.2f'%np.percentile(sdist(v,Q[0]),5)); KI[i]=(v,f)
# do any two layers cut each other?
for l in L:
    nm,e=l['name'][:-1],l['name'][-1]; V=l['v'][:l['nn']]; w=[]
    for o in l['opp']:
        d=sdist(V,osa(o)); w.append('%s %.2f (%.1f%%)'%(P[o]['n'],d.min(),(d<-.03).mean()*100))
        for k in L:
            if k['bone']==o and l['bone'] in k['opp']: d=sdist(V,SOL[k['name']]); w.append('%s %.2f (%.1f%%)'%(k['name'],d.min(),(d<-.03).mean()*100)) if d.min()<-.03 else 0
    if any(float(x.split()[-2])<-.03 for x in w): print('cuts:',l['name'],w)
# merge pieces into parts
PA=[]
def put(key,ls): PA.append((key,ls))
by={l['name']:l for l in L}
for e in 'LR':
    for k in('femD','tibM','tibL','pat','femH','acet','humH','glen','humD','radH','radD','tal','tibD','fibD'): put(k+e,[by[k+e]])
    put('ulna'+e,[by['ulna'+e],by['ulnaR'+e]])
    hd=[l for l in L if '_h_' in l['name'] or '_c_' in l['name'] or l['name'].startswith('cmc')]; hd=[l for l in hd if P[l['bone']]['e']==e]
    if hd: put('kasi'+e,hd)
rng=np.random.default_rng(1);n=56;u=rng.random((n,2));ph=2*np.pi*u[:,0];zr=np.sqrt(1-u[:,1]);rr=np.sqrt(u[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),zr]
def ao(v,N,me,near_,R=45):
    a,b,c=[np.array(x) for x in zip(*[(lambda t,q:(q,np.cross(t,q),t))(t,(lambda z:z/np.linalg.norm(z))(np.cross(t,[.3,.5,.81]))) for t in N])]
    D=(a[:,None]*HS[None,:,:1]+b[:,None]*HS[None,:,1:2]+c[:,None]*HS[None,:,2:]).reshape(-1,3); O=np.repeat(v+N*.12,n,0); out=[]
    for m in(me,near_): l,ri,_=RI(m).intersects_location(O,D,multiple_hits=False); h=np.zeros(len(O)); h[ri]=np.clip(1-np.linalg.norm(l-O[ri],axis=1)/R,0,1); out.append(1-h.reshape(-1,n).mean(1))
    return [np.clip(x*255,1,255).astype(np.uint8) for x in out]
buf=[];J=[]
def emit(key,v,f,bones,con,rep_=None):
    m=tm(v,f); N=np.array(igl.per_vertex_normals(Fl(v),I64(f)));N=np.nan_to_num(N);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    nb=trimesh.util.concatenate([tm(np.array(osa(i).vertices),osa(i).faces) for i in con]+[m]); a,b=ao(v,N,m,nb)
    for x in(v.astype(np.float32),np.round(N*127).astype(np.int8),a,b,np.array(bones,np.uint16),f.astype(np.uint32)): buf.append(x.tobytes())
    J.append(dict(key=key,v=len(v),f=f.size,rep=rep_,bones=sorted({int(x) for x in bones})))
for key,ls in PA:
    v=np.vstack([l['v'] for l in ls]);o=np.cumsum([0]+[len(l['v']) for l in ls]);f=np.vstack([l['f']+o[i] for i,l in enumerate(ls)]);bones=np.concatenate([np.full(len(l['v']),l['bone']) for l in ls]); con=sorted({l['bone'] for l in ls}|{x for l in ls for x in l['opp']}); emit(key,v,f,bones,con)
    c=[]
    for i in con: d,_=near(v,osa(i)); c.append([i,*[int(round(t)) for t in v[d.argmin()] ]])
    if key[:-1]!='kasi': 
        c=[[i,*np.round(near(ls[0]['V'].mean(0)[None],osa(i))[1][0]).astype(int).tolist()] for i in con]
    J[-1]['c']=c; J[-1]['h']=[round(float(np.concatenate([l['h'] for l in ls]).mean()),2)]
for i,(v,f) in KI.items(): t=en({'L':'left','R':'right'}[P[i]['e']]+' tibia'); emit(P[i]['id'],v,f,np.full(len(v),t),[t,en({'L':'left','R':'right'}[P[i]['e']]+' femur')],i)
open(H+'t/uudet.bin','wb').write(b''.join(buf)); json.dump(J,open(H+'t/uudet.json','w')); print(len(J),'parts, tris',sum(j['f'] for j in J)//3); pickle.dump((rep,L),open(H+'t/valmis.pkl','wb'))
