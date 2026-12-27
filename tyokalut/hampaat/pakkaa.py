# packs all changed parts to paketti/ for asenna.mjs
import sys,subprocess,os;from lue import *;from rakenna import simp,sd,man,tri;from scipy.spatial import cKDTree;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
src=open(S+'kat/nainen/skriptit/nainen_koosta.py').read();i=src.index('def fn(v,f)');j=src.index('def clean(v,f)');rng=np.random.default_rng(3);SPH=rng.normal(size=(4000,3));SPH/=np.linalg.norm(SPH,axis=1)[:,None];ns={'np':np,'S':SPH};exec(src[i:j],ns);vn,ao=ns['vn'],ns['ao']
D=H+'paketti/';os.makedirs(D,exist_ok=True)
import tempfile
def light(v,f,n,err=.5):
    with tempfile.TemporaryDirectory() as d:
        np.ascontiguousarray(v,'<f4').tofile(d+'/v');np.ascontiguousarray(f,'<u4').tofile(d+'/i')
        subprocess.run(['node','-e',f"const fs=require('fs');import('{S}npm/node_modules/meshoptimizer/index.module.js').then(async({{MeshoptSimplifier:M}})=>{{await M.ready;const r=f=>new Uint8Array(fs.readFileSync('{d}/'+f)).buffer;const a=M.simplify(new Uint32Array(r('i')),new Float32Array(r('v')),3,{n}*3,{err},['ErrorAbsolute'])[0];fs.writeFileSync('{d}/o',a)}})"],check=True);return np.fromfile(d+'/o','<u4').reshape(-1,3).astype(int)
Q=[];O=[]
def put(rec,v,f,n1,cren=28,rad=45,sc=6,cl=150,crease=None,err=.5):
    v=np.asarray(v,float);f=np.asarray(f,int);t=trimesh.Trimesh(v,f,process=False)
    if t.volume<0:f=f[:,::-1]
    if crease: # hard edges: split points where faces meet at more than `crease` degrees
        t=trimesh.Trimesh(v,f,process=False);t=trimesh.graph.smooth_shade(t,angle=np.radians(crease)) ;f1=None
        v0,f0=v,f;v,f=np.asarray(t.vertices),np.asarray(t.faces);nn=np.asarray(t.vertex_normals)
        l=light(v0,f0,n1,err);kt=cKDTree(v);b=kt.query(v0[l])[1]
    else:nn=vn(v,f);b=light(v,f,n1,err)
    b=b[(b[:,0]!=b[:,1])&(b[:,1]!=b[:,2])&(b[:,0]!=b[:,2])]
    a=np.round(ao(RM(trimesh.Trimesh(v*sc,f,process=False)),v*sc,nn,cren,rad)*255).clip(cl,255).astype(np.uint8) if cren else np.full(len(v),235,np.uint8)
    rec.update(v=len(v),f=len(f)*3,f1=len(b)*3);Q.append(rec);O.append(b''.join((v.astype('<f4').tobytes(),np.round(nn*127).clip(-127,127).astype(np.int8).tobytes(),a.tobytes(),f.astype('<u4').tobytes(),b.astype('<u4').tobytes())));return v,f
CC='Pereira ym. 2020, neljän hampaan mikrotomografia, CC BY 4.0 https://doi.org/10.5281/zenodo.3877625';ZE='Sender ja Strait, viisaudenhampaan mikrotomografia, CC0 https://doi.org/10.5281/zenodo.8111165'
ST='Wang ym. 2025, STS-Tooth, hampaiston kartiokeilakuvat, CC BY 4.0 https://doi.org/10.5281/zenodo.10597292'
KIIN=['Coolidge 1937, juurikalvon paksuuden mittaukset','Zander ja Hürzeler 1958, juurisementin paksuuden mittaukset'];RO='Rojo-Sanchis ym. 2021, hammaskuopan ulkoseinämän paksuus https://doi.org/10.1186/s12903-021-01498-9'
L=[('kiille','Hammaskiille','Enamelum','tooth','Kehon kovin kudos. Peittää hampaan kruunun eikä uusiudu, koska sitä tuottaneet solut katoavat hampaan puhjetessa.','enamel',460),
('hammasluu','Hammasluu','Dentinum','tooth','Muodostaa hampaan rungon kiilteen ja juurisementin alla. Siinä kulkee ohuita kanavia hammasytimeen, ja siksi paljastunut hammasluu vihloo.','dentine',350),
('ydin','Hammasydin','Pulpa dentis','tooth','Hampaan sisällä oleva pehmytkudos, jossa on verisuonia ja hermoja. Jatkuu juurikanavaa pitkin juuren kärkeen.','dental pulp',180),
('juurisementti','Juurisementti','Cementum','tooth','Ohut luun kaltainen kerros juuren pinnalla. Juurikalvon säikeet kiinnittyvät siihen.','cementum',330),
('juurikalvo','Juurikalvo','Desmodontium','lig','Noin 0,2 millimetrin paksuinen sidekudoskerros, joka ripustaa hampaan hammaskuoppaan ja vaimentaa puremisen iskuja.','periodontal ligament',300)]
MIKRO=dict(central_incisor='alaetuhampaasta',lateral_incisor='alaetuhampaasta',second_molar='viisaudenhampaasta')
old8=[('second_molar','lower'),('central_incisor','lower'),('lateral_incisor','lower'),('canine','upper')]
todo=[(sd_,ul,k) for sd_ in('left','right') for k,ul in old8]+[(sd_,ul,k) for sd_ in('left','right') for ul in('upper','lower') for k in T if (k,ul) not in old8]
what=sys.argv[1] if len(sys.argv)>1 else 'kaikki'
for sd_,ul,k in todo:
    ti=ham(sd_,ul,k);e='L' if sd_=='left' else 'R';z=np.load(H+f'valmis/k_{sd_}_{ul}_{k}.npz');pz=np.load(H+f'valmis/p_{sd_}_{ul}_{k}.npz');tn=P[ti]['n'][0].lower()+P[ti]['n'][1:];mc=ul=='lower' and k in MIKRO
    ten=P[ti]['en'].replace(' tooth','');jaw='mandible' if ul=='lower' else P[157 if sd_=='left' else 156]['en'];sm={}
    for q,(c,n,l,s,d,en,n1) in enumerate(L):
        v_,f_=(pz['v'],pz['f']) if c=='juurikalvo' else (z[c+'_v'],z[c+'_f'])
        if c in('juurisementti','juurikalvo'):mi='Kerros on mallinnettu hampaan juuren pinnalle mitattujen keskipaksuuksien mukaan.';lah=KIIN
        elif mc:mi=f'Rakenne on mitattu toisen ihmisen {MIKRO[k]} mikrotomografialla ja muovattu tämän hampaan ulkomuotoon.'+(' Oikea hammas on vasemman peilikuva.' if e=='R' else '');lah=[ZE if k=='second_molar' else CC]
        else:
            mi='Rakenne on mitattu toisen ihmisen samasta hampaasta kartiokeilakuvasta, jonka tarkkuus on 0,15 millimetriä. Se on muovattu tämän hampaan ulkomuotoon. '+('Juurikanavan pää on mallinnettu, koska se on kuvan tarkkuutta ohuempi.' if c=='ydin' else 'Kiilteen alaraja on mallinnettu julkaistujen kruunun mittojen mukaan.')
            if (e=='L')!=(k=='lateral_incisor'):mi+=' Vasen hammas on oikean peilikuva.' if e=='L' else ' Oikea hammas on vasemman peilikuva.'
            lah=[ST]
        v2,f2=put(dict(id=f'hammas_{k}_{ul}_{c}_{e}',n=n+', '+tn,l=l,s=s,d=d,e=e,en=en+' of '+ten,mi=mi,lah=lah,ham=P[ti]['id'],luut=jaw,c=[],w='luu'),v_,f_,n1,cren=16 if c in('kiille','hammasluu') else 0)
        sm[c]=trimesh.sample.sample_surface(trimesh.Trimesh(v2,f2,process=False),2500,seed=1)[0]
    B=Q[-5:];ks=[a[0] for a in L]
    for x,y in((0,1),(1,2),(1,3),(3,4)):
        dd,q=cKDTree(sm[ks[y]]).query(sm[ks[x]]);c=dd<.5;pt=(sm[ks[x]][c] if c.any() else sm[ks[x]]).mean(0).round(1).tolist();B[x]['c'].append([B[y]['id'],*pt]);B[y]['c'].append([B[x]['id'],*pt])
    B[4]['c'].append([P[146 if ul=='lower' else 157 if e=='L' else 156]['id'],*sm['juurikalvo'].mean(0).round(1).tolist()])
print('hampaat',len(Q),sum(q['f'] for q in Q)//3,'kevyt',sum(q['f1'] for q in Q)//3,flush=True)
for i in(146,156,157):
    z=np.load(H+f'valmis/leuka_{i}.npz');z=(lambda t:dict(v=t.vertices,f=t.faces))(tri(man(trimesh.Trimesh(z['v'],z['f'],process=False)).simplify(.09 if i!=146 else .06)));put(dict(id=P[i]['id'],kuopat=1,w='lahin',ao='lahin',mi='Hammaskuopat ja hampaiden ympärillä oleva luun reuna on mallinnettu: reuna on 1,8 millimetriä kiilteen alarajan alapuolella, ja ulkoseinämän paksuus on julkaistu keskiarvo.' if i==146 else 'Hammaskuopat ja hampaiden ympärillä oleva luun reuna on mallinnettu: reuna on 1,8 millimetriä kiilteen alarajan yläpuolella, ja ulkoseinämän paksuus on julkaistu keskiarvo.',lah=[RO]),z['v'],z['f'],P[i]['f1']//3,sc=1,cl=60,crease=50,err=.8);print(P[i]['n'],P[i]['f']//3,'->',Q[-1]['f']//3,'kevyt',P[i]['f1']//3,Q[-1]['f1']//3,flush=True)
for i in(1187,1188):
    z=np.load(H+f'valmis/ien_{i}.npz');put(dict(id=P[i]['id'],w='lahin',ao='lahin'),z['v'],z['f'],P[i]['f1']//3+400,sc=1,cl=90,crease=60,err=.5);print(P[i]['n'],P[i]['f']//3,'->',Q[-1]['f']//3,Q[-1]['f1']//3)
# --- thyroid, cord, roots: contacts from distances
def koske(v_,f_,i,lim=1.):
    t=trimesh.Trimesh(v_,f_,process=False);s=trimesh.sample.sample_surface(t,20000,seed=1)[0];lo,hi=v_.min(0)-2,v_.max(0)+2;kt=cKDTree(s);R=[]
    for j,p in enumerate(P):
        if j in NEW or p['s']=='skin' or p['x']!=0 and 0:continue
        if i!=1232 and(p['s'] in('lymf',) or p['n'] in('Peräsuoli',) or 'Keuhko' in p['n'] or 'lohko' in p['n']):continue
        a=v(j)
        if (a.max(0)<lo).any() or (a.min(0)>hi).any():continue
        q=trimesh.sample.sample_surface(tm(j),max(2000,min(40000,int(tm(j).area/1.5))),seed=1)[0] if len(a)>3 else a;q=q[((q>lo)&(q<hi)).all(1)]
        if not len(q):continue
        d,_=kt.query(q);k=d<lim
        if k.sum()>=3:R.append((int(k.sum()),p['id'],*np.median(q[k],0).round().astype(int).tolist()))
    return [r[1:] for r in sorted(R,reverse=True)[:18]]
NEW={1096,1100,1101,1102,1232};G=[]
FROS='Frostell ym. 2016, selkäytimen mitat https://doi.org/10.3389/fneur.2016.00238'
R3={1096:dict(mi='Leveys, paksuus ja jaokkeiden pituudet ovat julkaistuja keskiarvoja. Ydin kulkee tämän kehon omassa selkäydinkanavassa ja on 44 senttimetriä pitkä. Etu-uurre on mallinnettu.',lah=[FROS]),
1100:dict(mi='Kaavamainen. Juuret lähtevät julkaistujen mittojen mukaisista selkäytimen jaokkeista. Niiden paksuus ja järjestys kimpussa on mallinnettu.',lah=[FROS]),
1101:dict(mi='Kaavamainen. Juuret lähtevät julkaistujen mittojen mukaisista selkäytimen jaokkeista ja kulkevat tämän kehon omiin nikama-aukkoihin. Paksuudet on mallinnettu.',lah=[FROS]),
1232:dict(mi='Muoto perustuu 51-vuotiaan miehen tietokonetomografiakuvaan. Se on sovitettu tämän kehon henkitorven ja kaulavaltimoiden väliin, joten lohkot ovat kuvattua ohuemmat. Tilavuus on noin 9 millilitraa. Miehillä keskiarvo on noin 13 millilitraa.',lah=['Wasserthal ym. 2023, TotalSegmentator-aineisto, CC BY 4.0 https://doi.org/10.5281/zenodo.10047292','Berghout ym. 1987, terveiden aikuisten kilpirauhasen tilavuus https://pubmed.ncbi.nlm.nih.gov/3308184/'])}
R3[1102]=dict(R3[1101])
for i in(1096,1100,1101,1102,1232):
    z=np.load(H+(f'valmis/s_{i}.npz' if i!=1232 else 'valmis/kilpi.npz'));put(dict(id=P[i]['id'],w='lahin',ao='osa',**R3[i]),z['v'],z['f'],{1096:1040,1100:1800,1101:1900,1102:1900,1232:1100}[i],sc=2.5,cl=140,err=.7);G.append((Q[-1],z['v'],z['f'],i))
for q,v_,f_,i in G:q['c']=koske(v_,f_,i);q['tark']=1
for a in range(len(G)):
    for b in range(a):
        ka=cKDTree(G[a][1]);d,_=ka.query(G[b][1]);k=d<2.5
        if k.any() and 1232 not in(G[a][3],G[b][3]):
            c=G[b][1][k].mean(0).round().astype(int).tolist();G[a][0]['c'].append([G[b][0]['id'],*c]);G[b][0]['c'].append([G[a][0]['id'],*c])
for q in G:print(q[0]['id'],q[0]['f']//3,q[0]['f1']//3,[(P[ID[c[0]]]['n'],*c[1:]) for c in q[0]['c']])
json.dump(Q,open(D+'muutos.json','w'),ensure_ascii=False);open(D+'muutos.bin','wb').write(b''.join(O));print(len(Q),sum(map(len,O)),'kolmiot',sum(q['f'] for q in Q)//3-sum(P[ID[q['id']]]['f'] for q in Q if q['id'] in ID)//3,'kevyt',sum(q['f1'] for q in Q)//3-sum(P[ID[q['id']]]['f1'] for q in Q if q['id'] in ID)//3)
