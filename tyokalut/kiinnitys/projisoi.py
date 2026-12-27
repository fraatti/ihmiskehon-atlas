exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/kartta.py').read())
import trimesh
from scipy.spatial import cKDTree
fit=pickle.load(open(T+'sovitus.pkl','rb')); G=fit.pop('G'); byk={}
for n,r in fit.items(): byk.setdefault(r['k'],[]).append(n)
def ap(B,x): return np.c_[x,np.ones(len(x))]@B
bones=[k for k in byk]
S={}  # dense samples of our bones
def dens(k):
    if k not in S:
        v,f=mesh(k); me=trimesh.Trimesh(v,f,process=False); n=int(np.clip(me.area/1.0,4000,60000)); q,i=trimesh.sample.sample_surface(me,n,seed=1); S[k]=(np.asarray(q),me.face_normals[i],cKDTree(q),me.triangles[i])
    return S[k]
allp=[];alli=[]
for k in bones:
    q=dens(k)[0][::10]; allp.append(q); alli.append(np.full(len(q),k))
allp=np.concatenate(allp); alli=np.concatenate(alli); AT=cKDTree(allp)
mtree={}
def mt(k):
    if k not in mtree:
        v,f=mesh(k); me=trimesh.Trimesh(v,f,process=False); n=int(np.clip(me.area/6,1500,20000)); mtree[k]=cKDTree(np.r_[v,trimesh.sample.sample_surface(me,n,seed=1)[0]])
    return mtree[k]
mus=[i for i,p in enumerate(P) if p['s']=='muscle']
def norms(v,f): 
    m_=trimesh.Trimesh(v,f,process=False); return m_.vertex_normals
def project(k,x,nr): # exact nearest point on the bone, only on faces that look the same way as the area
    q,n,t,tr=dens(k); d,i=t.query(x,k=60); c=np.einsum('ijk,ik->ij',n[i],nr)>.25; none=~c.any(1); c[none,0]=True
    o=np.argsort(~c,axis=1,kind='stable')[:,:10]; I=np.take_along_axis(i,o,1); ok=np.take_along_axis(c,o,1); m_=I.size
    cp=trimesh.triangles.closest_point(tr[I.ravel()],np.repeat(x,I.shape[1],0)).reshape(*I.shape,3); e=np.linalg.norm(cp-x[:,None],axis=2); e[~ok]=1e9; j=e.argmin(1); a=np.arange(len(x)); return cp[a,j],n[I[a,j]],e[a,j]
def smooth(me): # midpoint subdivision, outline rounded as in Loop's scheme
    from collections import defaultdict
    E=np.sort(me.edges,axis=1); u,c=np.unique(E,axis=0,return_counts=True); nb=defaultdict(list)
    for a,b in u[c==1]: nb[a].append(b); nb[b].append(a)
    V0=np.asarray(me.vertices); v,f=trimesh.remesh.subdivide(V0,me.faces); v=np.asarray(v).copy(); n=len(V0)
    t=cKDTree(v); 
    for a,L in nb.items():
        if len(L)==2: v[t.query(V0[a])[1]]=.75*V0[a]+.125*(V0[L[0]]+V0[L[1]])
    return trimesh.Trimesh(v,f,process=False)

DROP|={'Nasalis muscle'}
for n in ('Transverse','Ascending','Descending'): M[n+' part of trapezius muscle']=(M[n+' part of trapezius muscle'][0],1)
M['Anterior belly of digastric muscle']=(M['Anterior belly of digastric muscle'][0],1); M['Procerus muscle']=(M['Procerus muscle'][0],1)
# against the published description of the muscle: left out
DROP1={('Extensor carpi ulnaris','e',''),('Extensor hallucis longus','e',''),('Patellar ligament','o',''),('Lateral head of flexor hallucis brevis','o',''),('Lateral head of flexor hallucis brevis','o','1'),('Deep head of flexor pollicis brevis','o',''),('Deep head of flexor pollicis brevis','o','1'),('Lateral pterygoid muscle','o',''),('Lateral pterygoid muscle','o','1'),('Flexor pollicis longus','o',''),('Procerus muscle','o','')}
ROLE={('Latissimus dorsi muscle','e',''):'a',('Adductor pollicis','e',''):'a',('External abdominal oblique muscle','o','4'):'k',('External abdominal oblique muscle','o','5'):'k',('Internal abdominal oblique muscle','o',''):'k',('Internal abdominal oblique muscle','o','1'):'k',('Internal abdominal oblique muscle','o','2'):'k',('Internal abdominal oblique muscle','o','4'):'k'}
TO={('Adductor pollicis','e',''):['oblique head of S adductor pollicis'],('Pectoralis major muscle','o'):['clavicular part of S pectoralis major'],('Flexor digitorum superficialis','e'):['humeroulnar head of S flexor digitorum superficialis','radial head of S flexor digitorum superficialis'],('Pronator teres','o'):['humeral head of S pronator teres']}
FACEWISE={'Levator ani','Masseter'}
COMMON={'Triceps surae muscle','Quadriceps femoris muscle','Patellar ligament','Flexor digitorum superficialis','Flexor carpi ulnaris','Biceps brachii muscle','Triceps brachii muscle','Pectoralis major muscle','Deltoid muscle','Biceps femoris muscle','Pronator teres'} # heads that end in one tendon: the insertion belongs to all of them
def mirrored(o): return dict(V=o['V']*np.array([-1,1,1]),F=o['F'][:,::-1])
def load():
    """attachment meshes sorted by the side they really lie on; a pair that lies twice on one side is completed by its mirror image"""
    Q={}
    for z in sorted(za):
        r=re.match(r'(.*)\.([oe])(\d*)([lr])$',z)
        if r and r[1] not in DROP and (r[1],r[2],r[3]) not in DROP1: Q.setdefault((r[1],r[2],r[3]),{})[r[4]]=z
    out=[];note=[]
    for key,d in Q.items():
        X={}
        for s,z in d.items():
            x=za[z]['V'][:,0].mean(); q='l' if x>0 else 'r'
            if q!=s: note.append(z)
            if q in X and q!=s: continue
            X[q]=(z,za[z],s==q)
        for q in 'lr':
            if q in X: out.append((key,q,X[q][0],X[q][1],0,za[X[q][0]]['par']))
            else: 
                z,o,_=X['l' if q=='r' else 'r']; n=za[z]['par']; n=re.sub(r'\.[lr]$','.'+q,n); out.append((key,q,z,mirrored(o),1,n))
    return out,note
if __name__=='__main__':
    L0,note=load(); print('väärällä puolella',len(note)); out=[]; dropped=[]
    for key,q,z,o,mir,par in L0:
        v=o['V'].astype(float)*1000; me=trimesh.Trimesh(v,o['F'],process=True); me.update_faces(me.nondegenerate_faces()); me.remove_unreferenced_vertices()
        me2=smooth(me)
        if np.median(me2.edges_unique_length)>4 and len(me2.faces)<2500: me2=smooth(me2)
        # which bone each face lies on: the bone named in the source, unless another one is clearly nearer
        if re.sub(r'.*\.([lr])$',r'\1',par) in 'lr' and par.endswith(('.l','.r')): par=par[:-1]+q
        pk=bone(par); c=ap(G,me2.triangles_center); d,i=AT.query(c); fk=alli[i].copy()
        if pk is not None and pk in byk: dp=dens(pk)[2].query(c)[0]; dn=np.array([0.]*len(c)); 
        for k in np.unique(fk): u=fk==k; dn[u]=dens(k)[2].query(c[u])[0]
        fk[dp<dn+2.]=pk
        for _ in range(3): # even out the border between two bones
            a=me2.face_adjacency; 
            for k in np.unique(fk):
                n=np.bincount(a.ravel(),weights=(fk[a[:,::-1]]==k).ravel(),minlength=len(fk)); t_=np.bincount(a.ravel(),minlength=len(fk)); fk[(n>t_/2)&(n>=2)]=k
        side={'l':'left','r':'right'}[q]
        Lm,rev=M[key[0]]; Lm=TO.get(key,TO.get(key[:2],Lm)); ro0={'o':'a','e':'k'}[key[1]]
        if rev==1: ro0='k' if ro0=='a' else 'a'
        ro0=ROLE.get(key,ro0)
        if Lm==['?']: Lm=[{'':'first','1':'second','2':'third'}[key[2]]+' plantar interosseous of S foot']
        tg=[en.get(l.replace('S ',side+' ',1),en.get(l)) for l in Lm]
        for k in np.unique(fk):
            u=fk==k; A_=me2.area_faces
            if A_[u].sum()<max(12,.06*A_.sum()) and (~u).any(): continue
            sub=me2.submesh([np.where(u)[0]],append=True,repair=False)
            B=fit[byk[k][0]]['B'] if len(byk[k])==1 else G; x=ap(B,sub.vertices); nr=norms(x,sub.faces); q0=dens(k); dd,ii=q0[2].query(x); fc=sub.faces.copy()
            if np.mean(np.einsum('ij,ij->i',q0[1][ii],nr))<0: nr=-nr; fc=fc[:,::-1]
            y,yn,pd=project(k,x,nr)
            bad=(pd>6)[fc].any(1); e=np.linalg.norm(y[fc]-y[fc[:,[1,2,0]]],axis=2).max(1); e0=np.linalg.norm(x[fc]-x[fc[:,[1,2,0]]],axis=2).max(1); bad|=e>e0*2.5+2
            fc=fc[~bad]
            if bad.mean()>.5 and 'abdom' not in z: dropped.append((z,P[k]['n'],'pääosin luiden välissä')); continue
            if len(fc)<4: dropped.append((z,P[k]['n'],'ei osu luuhun')); continue
            fn=np.cross(y[fc[:,1]]-y[fc[:,0]],y[fc[:,2]]-y[fc[:,0]]); fl=np.einsum('ij,ij->i',fn,yn[fc].mean(1))<0; fc[fl]=fc[fl][:,::-1]; mm=trimesh.Trimesh(y,fc,process=False); ro=ro0
            if rev==2: ro='a' if P[k]['en'].endswith('hip bone') else 'k'
            smp=mm.triangles_center; w=mm.area_faces/mm.area; D={}
            for t_ in tg:
                h=mt(t_).query(smp)[0]; o_=np.argsort(h); D[t_]=(float(h[o_][np.searchsorted(np.cumsum(w[o_]),.5)]),float(h.min()),h)
            if key[0] in FACEWISE and len(tg)>1:
                best=np.array([D[t_][2] for t_ in tg]).argmin(0)
                for j,t_ in enumerate(tg):
                    b_=best==j
                    if w[b_].sum()<.05: continue
                    out.append(dict(z=z,k=k,ro=ro,tg=[t_],v=y,n=yn,f=fc[b_],pd=float(np.median(pd)),pdx=float(np.quantile(pd,.95)),D={t_:(float(np.median(D[t_][2][b_])),float(D[t_][2][b_].min()))},mir=mir))
                continue
            out.append(dict(z=z,k=k,ro=ro,tg=tg,v=y,n=yn,f=fc,pd=float(np.median(pd)),pdx=float(np.quantile(pd,.95)),D={a:b[:2] for a,b in D.items()},mir=mir,bad=float(bad.mean()),common=key[0] in COMMON))
    # keep a muscle only if its own end is there
    ten={'left':[i for i,p in enumerate(P) if 'calcane' in p['l'].lower() and p['s']=='lig' and p['e']=='L'],'right':[i for i,p in enumerate(P) if 'calcane' in p['l'].lower() and p['s']=='lig' and p['e']=='R']}
    flag=[]
    for a in out:
        near={t_:d for t_,d in a['D'].items() if d[0]<=15}
        if not near and 'Triceps surae' in a['z']:
            s='left' if a['v'][:,0].mean()>0 else 'right'; dd=[float(np.median(mt(i).query(a['v'])[0])) for i in ten[s]]; print('akillesjänne',a['z'],dd,[P[i]['n'] for i in ten[s]]); near=a['D'] if min(dd)<=15 else {}
        if a.get('common') and near: near=a['D']
        for t_ in a['tg']:
            if t_ not in near: flag.append((a['z'],a['ro'],P[t_]['lab'] if 'lab' in P[t_] else P[t_]['n']+' '+P[t_]['e'],P[a['k']]['n'],round(a['D'][t_][0],1),round(a['D'][t_][1],1)))
        a['tg0']=a['tg']; a['tg']=[t_ for t_ in a['tg'] if t_ in near]
    al=[d for a in out for d in a['D'].values()]; x=np.array([d[0] for d in al]); print('alueita',len(out),'pareja',len(al),'mediaani',np.median(x).round(2),'<=5 mm',(x<=5).mean().round(3),'<=15',(x<=15).mean().round(3))
    keep=[a for a in out if a['tg']]; kd=np.array([a['D'][t_][0] for a in keep for t_ in a['tg']]); print('jäi',len(keep),'lihaksia',len({t for a in keep for t in a['tg']}),'/',len(mus),'molemmat päät',len({t for a in keep if a['ro']=='a' for t in a['tg']}&{t for a in keep if a['ro']=='k' for t in a['tg']}),'projektio mediaani',np.median([a['pd'] for a in keep]),'p95',np.quantile([a['pdx'] for a in keep],.95),'tris',sum(len(a['f']) for a in keep))
    print('pudonneet kasvot >10%',[(a['z'],round(a['bad'],2),P[a['k']]['n']) for a in keep if a.get('bad',0)>.1])
    print('HYLÄTTY'); [print(f) for f in sorted(flag) ]; print(dropped)
    pickle.dump(keep,open(T+'alueet.pkl','wb'))
    tab={}
    for a in keep:
        for t_ in a['tg']:
            if P[t_]['e']!='R': tab.setdefault(t_,{'a':[],'k':[]})[a['ro']].append(P[a['k']]['n']+f"({a['D'][t_][0]:.0f})")
    lt=json.load(open(T+'j/data/lihastiedot.json')); f_=open(T+'taulu.txt','w')
    for t_ in mus:
        if P[t_]['e']=='R': continue
        n=P[t_]['n']; r=tab.get(t_); f_.write(f"{n} | L: {', '.join(r['a']) if r else '-'} [{lt.get(n,{}).get('alku')}] | K: {', '.join(r['k']) if r else '-'} [{lt.get(n,{}).get('kiinnitys')}]\n")
