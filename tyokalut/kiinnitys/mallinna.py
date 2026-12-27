# missing attachment areas: patches of the two datasets (src 1) and the contact of our own muscle with the bone (src 2, modelled) -> uudet.pkl, uudet.txt
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/pohja.py').read())
import scipy.sparse as sp,sys
K=json.load(open(T+'uusi/data/luunkohdat.json')); _,LA=load_areas(T+'lahde0.muoto.json'); MY=pickle.load(open(T+'myo.pkl','rb')); MIR=np.array([-1,1,1.])
def lm(k,n): return [np.array(a[2:5])/10 for a in K.get(P[k]['id'],[]) if a[0]==n]
C={}
def fine(k): # the bone with edges of at most 1.6 mm
    if k not in C:
        v,f=mesh(k); m=trimesh.Trimesh(v,f,process=True); v,f=trimesh.remesh.subdivide_to_size(m.vertices,m.faces,1.6 if m.area<60000 else 2.2,max_iter=12); m=trimesh.Trimesh(v,f,process=True); m.vertex_normals
        e=m.edges_unique; n=len(m.vertices); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); W=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A; C[k]=(m,W)
    return C[k]
def cut(k,field,keep=.12,mn=6,sm=6): # part of the surface where field<0, cut along the zero line
    m,W=fine(k); g=np.clip(field,-6,6)
    for _ in range(sm): g=.5*g+.5*(W@g)
    f=m.faces; v=np.asarray(m.vertices); s=g[f]; n_in=(s<0).sum(1); X=list(); V_=[v]; Fo=[f[n_in==3]]; cache={}; nv=len(v); add=[]
    def mid(a,b):
        nonlocal nv
        key=(min(a,b),max(a,b))
        if key not in cache: t=g[a]/(g[a]-g[b]); add.append(v[a]+t*(v[b]-v[a])); cache[key]=nv; nv+=1
        return cache[key]
    extra=[]
    for t_ in f[(n_in==1)|(n_in==2)]:
        i=[j for j in range(3) if (g[t_[j]]<0)==((g[t_]<0).sum()==1)][0]; a,b,c=t_[i],t_[(i+1)%3],t_[(i+2)%3]
        if g[a]<0: extra.append((a,mid(a,b),mid(a,c)))
        else: p,q=mid(a,b),mid(a,c); extra+=[(p,b,c),(p,c,q)]
    if extra: Fo.append(np.array(extra))
    fo=np.concatenate(Fo)
    if not len(fo): return None
    vv=np.r_[v,np.array(add)] if add else v; r=trimesh.Trimesh(vv,fo,process=False); r.remove_unreferenced_vertices()
    L=trimesh.graph.connected_components(r.face_adjacency,nodes=np.arange(len(r.faces)),min_len=1); ar=r.area_faces; S=[ar[c].sum() for c in L]; mx=max(S); c=np.concatenate([c for c,x in zip(L,S) if x>=max(mn,keep*mx)] or [L[int(np.argmax(S))]])
    if ar[c].sum()<mn: return None
    r=r.submesh([c],append=True,repair=False); return r
MD={}
def md(k,i): # distance of the bone's points from the muscle
    if (k,i) not in MD:
        v=np.asarray(fine(k)[0].vertices); w,_=mesh(i); lo,hi=w.min(0)-8,w.max(0)+8; u=((v>lo)&(v<hi)).all(1); d=np.full(len(v),20.); 
        if u.any(): d[u]=dist(v[u],i)[0]
        MD[k,i]=d
    return MD[k,i]
def VT(k): # frame of a vertebra: middle, canal front and back
    v,f=mesh(k); q=np.asarray(trimesh.sample.sample_surface(trimesh.Trimesh(v,f,process=False),20000,seed=1)[0]); cx=(v[:,0].min()+v[:,0].max())/2; y=np.sort(q[np.abs(q[:,0]-cx)<2][:,1]); g=np.diff(y); j=np.argmax(g); return cx,y[j],y[j+1],(v[:,0].max()-v[:,0].min())/2,v[:,1].max(),v[:,2].min(),v[:,2].max()
vt={}
VN={P[i]['n'].split('(')[-1][:-1]:i for i in range(len(P)) if re.search(r'\((C|T|L)\d+\)$',P[i]['n'])}
def zone(k,z):
    m=fine(k)[0]; v=np.asarray(m.vertices); n=np.asarray(m.vertex_normals); k_=k
    if z is None: return np.full(len(v),-9.)
    if callable(z): return z(k,v,n)
    if k_ not in vt: vt[k_]=VT(k)
    cx,y1,y2,hw,ym,z0,z1=vt[k_]; x=np.abs(v[:,0]-cx); y=v[:,1]
    if z=='sp': return np.maximum(x-8,(y2+.35*(ym-y2))-y)
    if z=='lam': return np.maximum(np.maximum(x-14,(y2-4)-y),y-(y2+.55*(ym-y2)))
    if z=='body': return np.maximum(y-(y1+1),(np.abs(n[:,2])-.7)*8)
    if z=='bodytp': return np.minimum(np.maximum(y-(y1+1),(np.abs(n[:,2])-.7)*8),np.maximum(.45*hw-x,-9))
    if z=='tp': return np.maximum(.55*hw-x,(y1-6)-y)
    if z=='tpa': return np.maximum(.55*hw-x,y-(y1+9)) # front side of the neck vertebrae's transverse processes
    if z=='art': return np.maximum(np.maximum(9-x,(y1+4)-y),y-(y2+6))
    if z=='acc': return np.maximum(10-x,(y1+2)-y)
    if z=='mam': return np.maximum(np.maximum(8-x,x-30),(y1+10)-y)
    raise KeyError(z)
def near(points,r): return lambda k,v,n: np.linalg.norm(v[:,None]-np.array(points)[None],axis=2).min(1)-r
def LM(n,r,shift=(0,0,0)): # within r mm of a named point of the bone (the point of the other side mirrored)
    def g(k,v,nn):
        p=lm(k,n); assert p,(P[k]['n'],n); return near([a+np.array(shift)*(1 if P[k]['e']!='R' else MIR) for a in p],r)(k,v,nn)
    return g
def MYO(names,r): return lambda k,v,n: near([MY[x][1]*(MIR if P[k]['e']=='L' else 1) for x in names],r)(k,v,n)
def AND(*g): return lambda k,v,n: np.max([a(k,v,n) for a in g],0)
lo_=lambda mm:('lo',mm); hi_=lambda mm:('hi',mm)
up=lambda k,v,n:(.15-n[:,2])*8; down=lambda k,v,n:(n[:,2]+.15)*8
def rng(a,i,j): return [VN[f'{a}{x}'] for x in range(i,j+1)]
R_=lambda i,j:[f'{x}. kylkiluu' for x in range(i,j+1)]
MT=[f'{i}. jalkapöydänluu' for i in range(1,6)]; TV=lambda *a:[{1:'Isovarpaan',2:'2. varpaan',3:'3. varpaan',4:'4. varpaan',5:'Pikkuvarpaan'}[i]+' tyvijäsen' for i in a]
back=lambda k,v,n:np.quantile(v[:,1],.45)-v[:,1]
# muscle, end, bones, zone, limits
G=[('Rintalasta-kilpirustolihas','a',['Rintalastan kahva','1. kylkirusto'],None),('Rintalasta-kilpirustolihas','k',['Kilpirusto'],None),
 ('Leveä selkälihas','k',['Olkaluu'],None,('hi',55)),('Leveä selkälihas','a',rng('T',7,12),'sp'),
 ('Iso suunnikaslihas','a',rng('T',2,5),'sp'),('Pieni suunnikaslihas','a',[VN['C7'],VN['T1']],'sp'),('Takimmainen kylkiluunkannattajalihas','k',['2. kylkiluu'],None),
 ('Ylempi takimmainen sahalihas','a',[VN['C7']]+rng('T',1,3),'sp'),('Alempi takimmainen sahalihas','a',rng('T',11,12)+rng('L',1,2),'sp'),('Solislihas','a',['1. kylkiluu','1. kylkirusto'],None),
 ('Ulompi peittäjälihas','k',['Reisiluu'],LM('Fossa trochanterica',15)),('Pieni pakaralihas','k',['Reisiluu'],MYO(['glmin1-P2_r','glmin2-P2_r','glmin3-P2_r'],16)),
 ('Iso lannelihas','a',[VN['T12']]+rng('L',1,5),'bodytp'),('Poikittainen vatsalihas','a',['7. kylkirusto','Alemmat kylkirustot'],lambda k,v,n:np.zeros(len(v))-9),
 ('Poikittainen vatsalihas','k',['Lonkkaluu'],LM('Tuberculum pubicum',20),('ext',2)),('1. jalan käämilihas','k',TV(2),None),('2. jalan käämilihas','k',TV(3),None),('3. jalan käämilihas','k',TV(4),None),('4. jalan käämilihas','k',TV(5),None),
 ('Pyramidilihas','a',['Lonkkaluu'],None),('Nelikulmainen lannelihas','a',['Lonkkaluu'],None),('Nelikulmainen lannelihas','k',['12. kylkiluu'],None),('Nelikulmainen lannelihas','k',rng('L',1,4),'tp'),
 ('Lyhyt lähentäjälihas','a',['Lonkkaluu'],None),('Lyhyt lähentäjälihas','k',['Reisiluu'],None),('Pienin lähentäjälihas','a',['Lonkkaluu'],None),('Pienin lähentäjälihas','k',['Reisiluu'],None),
 ('Isovarpaan pitkä ojentaja','k',['Isovarpaan kärkijäsen'],None),('Pitkä pohjeluulihas','k',['Sisempi vaajaluu','1. jalkapöydänluu'],None),('Hoikka kantalihas','k',['Kantaluu'],None),
 ('Kaulan ohjaslihas','a',rng('T',3,6),'sp'),('Pään ohjaslihas','a',[VN['C7']]+rng('T',1,4),'sp'),('Pään ohjaslihas','k',['Ohimoluu','Takaraivoluu'],None),
 ('Suoliluu-kylkiluulihas, lanneosa','k',R_(7,12),None),('Suoliluu-kylkiluulihas, rintaosa','a',R_(7,12),None),('Suoliluu-kylkiluulihas, rintaosa','k',R_(1,6),None),('Suoliluu-kylkiluulihas, kaulaosa','a',R_(3,6),None),
 ('Pitkä selkälihas, rintaosa','a',['Ristiluu'],None),('Pitkä selkälihas, rintaosa','a',rng('L',1,5),'tp'),('Pitkä selkälihas, pään osa','a',rng('T',1,5),'tp'),('Pitkä selkälihas, pään osa','a',rng('C',4,7),'art'),('Pitkä selkälihas, pään osa','k',['Ohimoluu'],None),
 ('Pitkä selkälihas, kaulaosa','a',rng('T',1,5),'tp'),('Pitkä selkälihas, kaulaosa','k',rng('C',2,6),'tp'),('Okahaarakelihas, rintaosa','a',rng('T',11,12)+rng('L',1,2),'sp'),('Okahaarakelihas, rintaosa','k',rng('T',2,8),'sp'),
 ('Okahaarakelihas, kaulaosa','a',rng('C',6,7)+rng('T',1,2),'sp'),('Okahaarakelihas, kaulaosa','k',rng('C',2,4),'sp'),('Puoliokalihas, rintaosa','a',rng('T',6,10),'tp'),('Puoliokalihas, rintaosa','k',rng('C',6,7)+rng('T',1,4),'sp'),
 ('Puoliokalihas, kaulaosa','a',rng('T',1,6),'tp'),('Puoliokalihas, kaulaosa','k',rng('C',2,5),'sp'),('Puoliokalihas, pään osa','a',rng('T',1,6),'tp'),('Puoliokalihas, pään osa','a',rng('C',4,7),'art'),
 ('Monihalkoinen selkälihas','a',['Ristiluu'],None),('Monihalkoinen selkälihas','a',rng('L',1,5),'mam'),('Monihalkoinen selkälihas','a',rng('T',1,12),'tp'),('Monihalkoinen selkälihas','a',rng('C',4,7),'art'),('Monihalkoinen selkälihas','k',rng('C',2,7)+rng('T',1,12)+rng('L',1,5),'sp'),
 ('Rintarangan kiertäjälihakset','a',rng('T',1,12),'tp'),('Rintarangan kiertäjälihakset','k',[VN['C7']]+rng('T',1,11),'lam'),('Lannerangan kiertäjälihakset','a',rng('L',1,5),'mam'),('Lannerangan kiertäjälihakset','k',rng('T',11,12)+rng('L',1,4),'lam'),
 ('Kaularangan kiertäjälihakset','a',rng('C',3,7),'art'),('Kaularangan kiertäjälihakset','k',rng('C',2,6),'lam'),('Ylempi vino päänlihas','a',[VN['C1']],'tp'),
 ('Epäkäslihas, alaosa','a',rng('T',4,12),'sp'),('Epäkäslihas, keskiosa','a',[VN['C7']]+rng('T',1,3),'sp'),
 ('Pikkuvarpaan loitontaja','a',['Kantaluu'],None),('Nelikulmainen jalkapohjalihas','a',['Kantaluu'],None),('Pikkuvarpaan lyhyt koukistaja','a',['5. jalkapöydänluu'],lambda k,v,n:np.quantile(v[:,1],.62)-v[:,1]),
 ('Leveä kaulalihas','k',['Alaleuka'],lambda k,v,n:(n[:,2]+.1)*8),('Puikkolisäke-kieliluulihas','a',['Ohimoluu'],None),('Puikkolisäke-kieliluulihas','k',['Kieliluu'],None),
 ('Häpyluu-häntäluulihas','a',['Lonkkaluu'],None),('Häpyluu-häntäluulihas','k',['Ristiluu'],None),('Suoliluu-häntäluulihas','k',['Ristiluu'],None),('Häntäluulihas','a',['Lonkkaluu'],None),('Häntäluulihas','k',['Ristiluu'],None),
 ('Isovarpaan lyhyt koukistaja, sisempi pää','a',['Kuutioluu','Ulompi vaajaluu'],None),('Isovarpaan lyhyt koukistaja, ulompi pää','a',['Kuutioluu','Ulompi vaajaluu'],None),
 ('Pitkä kaulalihas, ylempi vino osa','a',rng('C',3,5),'tpa'),('Pitkä kaulalihas, ylempi vino osa','k',[VN['C1']],None),('Pitkä kaulalihas, pystysuora osa','a',rng('C',5,7)+rng('T',1,3),'body'),('Pitkä kaulalihas, pystysuora osa','k',rng('C',2,4),'body'),
 ('Pitkä kaulalihas, alempi vino osa','a',rng('T',1,3),'body'),('Pitkä kaulalihas, alempi vino osa','k',rng('C',5,6),'tpa'),('Kaksirunkoinen leukalihas, takaosa','a',['Ohimoluu'],None),
 ('Pitkä päänlihas','a',rng('C',3,6),'tpa'),('Ulompi suora päänlihas','a',[VN['C1']],'tp'),('Alaleuka-kieliluulihas','k',['Kieliluu'],None),
 ('Kulmakarvojen rypistäjä','a',['Otsaluu'],lambda k,v,n:np.abs(v[:,0])-16),('Nenälihas','a',['Yläleuka'],lambda k,v,n:v[:,2]-1507),
 ('Ulompi siipilihas, alempi pää','a',['Kitaluu'],None),('Ulompi siipilihas, alempi pää','k',['Alaleuka'],None),('Ulompi siipilihas, ylempi pää','a',['Kitaluu'],None),('Ulompi siipilihas, ylempi pää','k',['Alaleuka'],None),
 ('Varpaiden lyhyt ojentaja','a',['Kantaluu'],None),('Isovarpaan lyhyt ojentaja','k',['Isovarpaan tyvijäsen'],None),
 ('Takimmainen säärilihas','k',['Veneluu (jalka)','Sisempi vaajaluu','Keskimmäinen vaajaluu','Ulompi vaajaluu','2. jalkapöydänluu','3. jalkapöydänluu','4. jalkapöydänluu'],None),
 ('Lanteen okahaarakevälilihakset','a',rng('L',1,5),('sp',up)),('Lanteen okahaarakevälilihakset','k',[VN['T12']]+rng('L',1,4),('sp',down)),('Rintarangan okahaarakevälilihakset','a',rng('T',2,3),('sp',up)),('Rintarangan okahaarakevälilihakset','k',rng('T',1,2),('sp',down)),
 ('Kaulan okahaarakevälilihakset','a',rng('C',3,7),('sp',up)),('Kaulan okahaarakevälilihakset','k',rng('C',2,6),('sp',down)),
 ('Kaulan etummaiset poikkihaarakevälilihakset','a',rng('C',2,7),('tp',up)),('Kaulan etummaiset poikkihaarakevälilihakset','k',rng('C',1,6),('tp',down)),('Kaulan takimmaiset poikkihaarakevälilihakset','a',rng('C',2,7),('tp',up)),('Kaulan takimmaiset poikkihaarakevälilihakset','k',rng('C',1,6),('tp',down)),
 ('Lanteen ulommat poikkihaarakevälilihakset','a',rng('L',2,5),('tp',up)),('Lanteen ulommat poikkihaarakevälilihakset','k',rng('L',1,4),('tp',down)),('Lanteen sisemmät poikkihaarakevälilihakset','a',rng('L',2,5),('acc',up)),('Lanteen sisemmät poikkihaarakevälilihakset','k',rng('L',1,4),('acc',down)),
 ('Kylkiluiden pitkät kohottajat','a',rng('T',7,10),'tp'),('Kylkiluiden lyhyet kohottajat','a',[VN['C7']]+rng('T',1,11),'tp'),('Kylkiluiden lyhyet kohottajat','k',R_(1,12),None),
 ('Jalan selänpuoleiset luuvälilihakset','a',MT,None),('Jalan selänpuoleiset luuvälilihakset','k',TV(2,3,4),None),('Pikkuvarpaan vasta-asettaja','k',['5. jalkapöydänluu'],lambda k,v,n:v[:,1]-np.quantile(v[:,1],.6)),
 ('Ulommat kylkivälilihakset','a',R_(1,11),down),('Ulommat kylkivälilihakset','k',R_(2,12),up),('Sisemmät kylkivälilihakset','a',R_(2,12),up),('Sisemmät kylkivälilihakset','k',R_(1,11),down),('Sisimmät kylkivälilihakset','a',R_(2,12),up),('Sisimmät kylkivälilihakset','k',R_(1,11),down),
 ('Poikittainen rintalihas','k',[f'{i}. kylkirusto' for i in range(2,7)],None),
 ('Nielun kurojalihakset','a',['Kitaluu','Alaleuka','Kieliluu','Kilpirusto'],None),('Nielun kohottajalihakset','a',['Ohimoluu'],None),('Kielen ulkoiset lihakset','a',['Alaleuka','Kieliluu'],None),('Pehmeän suulaen lihakset','a',['Kitaluu','Ohimoluu'],None),
 ('Silmän liikuttajalihakset','a',['Kitaluu'],lambda k,v,n:near([p*np.array([s,1,1]) for p in lm(k,'Canalis opticus') for s in(1,-1)],12)(k,v,n)),('Yläluomen kohottaja','a',['Kitaluu'],None),
 ('Liereä sisäänkiertäjä, kyynärluupää','a',['Kyynärluu'],None,('hi',18)),('Peukalon lyhyt loitontaja','k',['Peukalon tyvijäsen'],None),('Peukalon lyhyt koukistaja, pinnallinen pää','a',['Iso monikulmaluu'],None),('Peukalon lyhyt koukistaja, pinnallinen pää','k',['Peukalon tyvijäsen'],None),('Peukalon lyhyt koukistaja, syvä pää','a',['Pieni monikulmaluu','Iso ranneluu'],None),('Peukalon lyhyt koukistaja, syvä pää','k',['Peukalon tyvijäsen'],None),
 ('Kämmenenpuoleiset luuvälilihakset','k',['Pikkusormen tyvijäsen'],None),('Käden selänpuoleiset luuvälilihakset','k',['Etusormen tyvijäsen','Keskisormen tyvijäsen','Nimettömän tyvijäsen'],None),
 ('Ranteen kyynärluunpuoleinen ojentaja, olkaluupää','k',['5. kämmenluu'],None,('lo',14)),('Ranteen kyynärluunpuoleinen ojentaja, kyynärluupää','k',['5. kämmenluu'],None,('lo',14)),('Ranteen värttinäluunpuoleinen koukistaja','k',['2. kämmenluu'],None,('lo',14))]
# ends that are not on bone: tendons, fascia, skin, organs. The card tells where they end.
EI={'k':['Pallea','Leveän peitinkalvon jännittäjä','Pyramidilihas','Peräaukon ulompi sulkijalihas','Nelikulmainen jalkapohjalihas','Pitkä kämmenlihas','Pikkusormen ojentaja','Käden käämilihakset','Häpyluu-peräsuolilihas','Kaksirunkoinen leukalihas, etuosa','Kaksirunkoinen leukalihas, takaosa','Otsalihas','Takaraivolihas','Ohimo-päälakilihas','Silmän kehälihas, silmäkuoppaosa','Silmän kehälihas, luomiosa','Kulmakarvojen rypistäjä','Ylähuulen ja sieraimen kohottaja','Ylähuulen kohottaja','Iso poskiluulihas','Pieni poskiluulihas','Alahuulen alasvetäjä','Suupielen kohottaja','Leukalihas','Suupielen alasvetäjä','Poskilihas','Naurulihas','Suun kehälihas','Nenälihas','Nenän väliseinän alasvetäjä','Hoikka nenälihas','Kurkunpään lihakset','Nielun kurojalihakset','Nielun kohottajalihakset','Kielen ulkoiset lihakset','Pehmeän suulaen lihakset','Silmän liikuttajalihakset','Yläluomen kohottaja'],
 'a':['Peräaukon ulompi sulkijalihas','4. jalan käämilihas','3. jalan käämilihas','1. jalan käämilihas','2. jalan käämilihas','Käden käämilihakset','Leveä kaulalihas','Otsalihas','Ohimo-päälakilihas','Silmän kehälihas, luomiosa','Naurulihas','Kurkunpään lihakset']}
PRE={'Pikkuvarpaan vasta-asettaja'}
if __name__=='__main__':
    out=[];log=[]; have={(m,a['r'],a['bone']) for a in LA for m in a['m']}; muscles=[i for i,p in enumerate(P) if p['s']=='muscle']
    def emit(i,ro,k,r,src,dm): out.append(dict(bone=P[k]['id'],r=ro,m=[P[i]['id']],v=np.asarray(r.vertices),f=np.asarray(r.faces),src=src,area=float(r.area),dm=float(dm)))
    # 1. the datasets, on the right side, mirrored to the left through the bones' own surfaces
    def field_patch(k,v,f): # inside where the nearest point of the patch is not on its edge
        m,_=fine(k); q=np.asarray(m.vertices); u=np.linalg.norm(q-v.mean(0),axis=1)<np.linalg.norm(v-v.mean(0),axis=1).max()+14; F_=np.full(len(q),6.); pm=trimesh.Trimesh(v,f,process=True); e=np.sort(pm.edges,axis=1); un,c=np.unique(e,axis=0,return_counts=True); E=un[c==1]; a,b=pm.vertices[E[:,0]],pm.vertices[E[:,1]]; B=np.concatenate([a+(b-a)*t for t in(0,.25,.5,.75)]); d,_,cp=igl.point_mesh_squared_distance(q[u],np.asarray(pm.vertices),np.asarray(pm.faces).astype(np.int64)); db=cKDTree(B).query(cp)[0]; dq=cKDTree(B).query(q[u])[0]; inner=db>.35; F_[u]=np.where(inner,-np.minimum(dq,db+.3),np.sqrt(d)+.2); F_[u]=np.where(np.sqrt(d)>9,6,F_[u]); return F_
    P2=pickle.load(open(T+'siirtoA.pkl','rb'))[:1]+[x for x in pickle.load(open(T+'siirtoB.pkl','rb')) if not re.match('Ranteen',x[0])]; grp={}
    alt={'Veneluu (ranne)':['Veneluu (ranne)','Iso monikulmaluu']}
    for n,ro,e,k,v,f in P2:
        for bn in alt.get(P[k]['n'],[P[k]['n']]):
            for e in 'RL':
                kk=[i for i in NAMES[bn] if P[i]['e']==e][0]; vv=v if e=='R' else v*MIR; ff=f if e=='R' else f[:,::-1]
                dd,ii,cp=dist(vv,kk); 
                if np.median(dd)>8: continue
                w=cp-vv; vv=vv+np.median(w,0) # to the surface of the bone as a whole
                grp.setdefault((n,ro,kk),[]).append((vv,ff))
    S1={}
    for (n,ro,k),L in grp.items():
        i=[j for j in NAMES[n] if P[j]['e']==P[k]['e']][0]; fd=np.min([field_patch(k,v,f) for v,f in L],0); r=cut(k,fd,keep=.02,mn=2.5,sm=1)
        S1.setdefault((n,ro,P[k]['n']),[]).append((i,k,r,99 if r is None else np.median(dist(np.asarray(r.vertices),i)[0])))
    for (n,ro,b),L in S1.items(): # a patch is used only when it succeeds on both sides and lies near our own muscle
        lim=10; bad=len(L)<2 or max(x[3] for x in L)>lim or min(x[2].area for x in L)<4
        if bad: log.append(f'HYLÄTTY lähdealue {n} {ro} {b} '+' '.join(f'{x[3]:.1f}' for x in L)); continue
        for i,k,r,d in L: emit(i,ro,k,r,1,d); have.add((P[i]['id'],ro,P[k]['id']))
    # 2. two plantar interossei of the right foot: mirror image of the left ones (Z-Anatomy)
    for a in LA:
        for m in a['m']:
            n=P[ID[m]]['n']
            if n in('1. jalkapohjan luuvälilihas','2. jalkapohjan luuvälilihas') and a['r']=='k' and P[ID[m]]['e']=='L':
                k=[i for i in NAMES[P[ID[a['bone']]]['n']] if P[i]['e']=='R'][0]; i=[j for j in NAMES[n] if P[j]['e']=='R'][0]; v=a['v']*MIR; cp=dist(v,k)[2]; out.append(dict(bone=P[k]['id'],r='k',m=[P[i]['id']],v=cp,f=a['f'][:,::-1],src=0,area=0,dm=float(np.median(dist(cp,i)[0]))))
    EX={}; trimmed=[]
    # 3. contact of our own muscle
    for g in G:
        n,ro,bones,zn=g[:4]; end=g[4] if len(g)>4 else None
        if n in PRE: pass
        for i in NAMES[n]:
            w,_=mesh(i); got=0
            for b in bones:
                ks=[b] if isinstance(b,int) else [k for k in NAMES[b] if not P[i]['e'] or P[k]['e'] in('',P[i]['e'])]
                for k in ks:
                    if (P[i]['id'],ro,P[k]['id']) in have: continue
                    d=md(k,i); m=fine(k)[0]; v=np.asarray(m.vertices)
                    if isinstance(zn,tuple): q=np.maximum(zone(k,zn[0]),zn[1](k,v,np.asarray(m.vertex_normals)))
                    else: q=zone(k,zn)
                    if end and end[0]!='ext': q=np.maximum(q,(v[:,2]-(w[:,2].min()+end[1])) if end[0]=='lo' else ((w[:,2].max()-end[1])-v[:,2]))
                    if P[i]['e'] and not P[k]['e']: q=np.maximum(q,(-v[:,0] if P[i]['e']=='L' else v[:,0])-1.5) # own side of a bone in the midline
                    ok=q<0
                    if not ok.any(): log.append(f'EI ALUETTA {n} {ro} {P[k]["n"]}'); continue
                    d0=d[ok].min()
                    if d0>6: log.append(f'KAUKANA {n} {P[i]["e"]} {ro} {P[k]["n"]} {d0:.1f}'); continue
                    thr=min(max(d0+(end[1] if end and end[0]=='ext' else 1.2),2.),6.5); r=cut(k,np.maximum(d-thr,q))
                    if r is None: log.append(f'PIENI {n} {P[i]["e"]} {ro} {P[k]["n"]} {d0:.1f}'); continue
                    if P[k]['id'] not in EX: # the source areas of the other muscles come first
                        L=[(a['v'],a['f']) for a in LA if a['bone']==P[k]['id']]+[(a['v'],a['f']) for a in out if a['bone']==P[k]['id'] and a['src']==1]
                        EX[P[k]['id']]=np.min([np.sqrt(igl.point_mesh_squared_distance(v,np.asarray(x,float),np.asarray(y,np.int64))[0]) for x,y in L],0) if L else None
                    ex=EX[P[k]['id']]
                    if ex is not None:
                        r2=cut(k,np.maximum(np.maximum(d-thr,q),(.9-ex)*3))
                        if r2 is not None and (r2.area>.4*r.area or r2.area>40): 
                            if r2.area<.97*r.area: trimmed.append(r2.area/r.area)
                            r=r2
                        else: log.append(f'PÄÄLLEKKÄIN lähdealueen kanssa {n} {P[i]["e"]} {ro} {P[k]["n"]}')
                    emit(i,ro,k,r,2,d0); got+=1
            if not got and (P[i]['id'],ro) not in {(a['m'][0],a['r']) for a in out}: log.append(f'### JÄI PUUTTUMAAN {n} {P[i]["e"]} {ro}')
    pickle.dump(out,open(T+'uudet.pkl','wb')); print(len(out),'uutta aluetta, rajattu',len(trimmed),np.median(trimmed)); print('\n'.join(log))
    E={(m,a['r']) for a in LA for m in a['m']}; E2=E|{(a['m'][0],a['r']) for a in out}; ei={(P[i]['id'],r) for r in EI for n in EI[r] for i in NAMES[n]}
    print('ristiriita ei-luuta',[(P[ID[m]]['n'],r) for m,r in ei&E2]); al=[(P[i]['id'],r) for i in muscles for r in 'ak']
    print('puuttuu',[(P[ID[m]]['n'],P[ID[m]]['e'],r) for m,r in al if (m,r) not in E2 and (m,r) not in ei]); print('päitä',len(al),'ennen',sum(x in E for x in al),'nyt',sum(x in E2 for x in al),'ei luussa',sum(x in ei for x in al))
    with open(T+'uudet.txt','w') as o:
        for a in out: 
            i=ID[a['m'][0]]; o.write(f"{P[i]['n']} {P[i]['e']} {a['r']} {P[ID[a['bone']]]['n']} lähde{a['src']} {a['area']:.0f}mm2 lihas{a['dm']:.1f} {a['v'].mean(0).round(0).tolist()} mitat{sorted((a['v'].max(0)-a['v'].min(0)).round(0).tolist())}\n")
