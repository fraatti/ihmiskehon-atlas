# landmarks -> uusi/data/luunkohdat.json
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/yht.py').read())
import trimesh,collections
sf=pickle.load(open(T+'sovitus.pkl','rb')); K=pickle.load(open(T+'kohdat.pkl','rb')); G=sf['G']
WHOLE=set('Hip bone;Ilium;Ischium;Pubis;Femur;Scapula;Sacrum;Humerus;Rib;Vertebra;Fibula;Radius;Tibia;Ulna;Sternum;Manubrium of sternum;Xiphoid process;Cervical vertebra;Thoracic vertebra;Axis (C2);Fifth metatarsal bone;First metatarsal bone;Genion;Gnathion;Annular epiphysis;Uncinate process of first thoracic vertebra;Mandibular dental arch;Maxillary dental arch;Intervertebral foramina;Greater sciatic foramen;Lesser sciatic foramen;Condyle of humerus;Articular surface of medial condyle;Superior articular surface of lateral condyle'.split(';'))
RX=re.compile(r'surfaces? of|^Body of (?!sphen)|border of|margin of|part of (occip|frontal|temporal|sacrum|orbital|transv)|Posteromedial|Anterolateral|Anteromedial|^\(')
KEEP={'Medial border of scapula','Lateral border of scapula','Superior border of scapula','Anterior border of tibia','Auricular surface of ilium','Auricular surface of sacrum','Patellar surface of femur','Popliteal surface of femur','Inferior articular surface of tibia','Inferior articular surface of atlas','Superior articular surface of atlas','Superior articular surfaces of tibia','Petrous part of temporal bone','Squamous part of temporal bone','Tympanic part of temporal bone','Symphysial surface of pubis','Basilar part of occipital bone','Interosseous border of radius','Interosseous border of ulna','Interosseous border of tibia','Body of pubis','Body of ischium','Body of ilium','Zygomatic process of frontal bone'}
LA={'Lateral supracondylar ridge':'Crista supracondylaris lateralis humeri','Medial supracondylar ridge':'Crista supracondylaris medialis humeri','Lamina of thyroid cartilage':'Lamina cartilaginis thyreoideae','Facet for calcaneonavicular part of bifurcate ligament':'Facies articularis partis calcaneonavicularis ligamenti bifurcati','Lateral condyle of femur':'Condylus lateralis ossis femoris'}
# Finnish names: t = Tampere University word list, k = student card decks, a = terms already used in the atlas's checked muscle texts
FI='''Greater trochanter=Iso sarvennoinen|Lesser trochanter=Pieni sarvennoinen|Lateral epicondyle of femur=Reisiluun ulompi sivunasta|Medial epicondyle of femur=Reisiluun sisempi sivunasta
Tibial tuberosity=Sääriluun kyhmy|Iliac crest=Suoliluun harju|Anterior superior iliac spine=Suoliluun etuyläkärki|Anterior inferior iliac spine=Suoliluun etualakärki|Superior angle of scapula=Lapaluun yläkulma|Inferior angle of scapula=Lapaluun alakulma
Medial border of scapula=Lapaluun sisäreuna|Lateral border of scapula=Lapaluun ulkoreuna|Superior border of scapula=Lapaluun yläreuna|Acromion=Olkalisäke|Coracoid process=Korppilisäke|Ischial tuberosity=Istuinkyhmy|Calcaneal tuberosity=Kantaluun kyhmy|Medial malleolus=Sisäkehräs|Lateral malleolus=Ulkokehräs|Head of fibula=Pohjeluun pää|Neck of fibula=Pohjeluun kaula
Spinous process=Okahaarake|Transverse process=Poikkihaarake|Vertebral body=Nikaman runko|Superior articular process of vertebra=Ylempi nivelhaarake|Head of humerus=Olkaluun pää|Head of radius=Värttinäluun pää
Mastoid process=Kartiolisäke|Styloid process of temporal bone=Puikkolisäke|Mastoid notch=Kartiolisäkkeen lovi|Greater tubercle=Olkaluun iso kyhmy|Lesser tubercle=Olkaluun pieni kyhmy|Intertubercular sulcus=Kyhmyjen välinen ura|Crest of greater tubercle=Ison kyhmyn harjanne|Crest of lesser tubercle=Pienen kyhmyn harjanne|Deltoid tuberosity=Hartialihaskyhmy|Radial groove=Värttinähermon ura
Lateral epicondyle of humerus=Olkaluun ulompi sivunasta|Medial epicondyle of humerus=Olkaluun sisempi sivunasta|Spine of scapula=Lapaluun harju|Glenoid fossa=Lapaluun nivelkuoppa|Supraglenoid tubercle=Nivelkuopan yläpuolinen kyhmy|Infraglenoid tubercle=Nivelkuopan alapuolinen kyhmy|Supraspinous fossa=Harjun yläpuolinen kuoppa|Infraspinous fossa=Harjun alapuolinen kuoppa|Subscapular fossa=Lapaluun etupinnan kuoppa
Radial tuberosity=Värttinäluun kyhmy|Radial styloid process=Värttinäluun puikkolisäke|Tuberosity of ulna=Kyynärluun kyhmy|Olecranon=Kyynärlisäke|Coronoid process of ulna=Varislisäke|Ischial spine=Istuinkärki|Pubic tubercle=Häpykyhmy|Pecten pubis=Häpyluun ylähaaran harjanne|Pubic crest=Häpyharju|Iliac fossa=Suoliluun sisäpinnan kuoppa|Acetabulum=Lonkkamalja|Inferior pubic ramus=Häpyluun alahaara|Superior pubic ramus=Häpyluun ylähaara|Body of pubis=Häpyluun runko
Gluteal tuberosity=Pakarakyhmy|Intertrochanteric crest=Sarvennoisten välinen harjanne|Intertrochanteric line=Sarvennoisten välinen linja|Linea aspera=Reisiluun takapinnan karhea harjanne|Head of femur=Reisiluun pää|Neck of femur=Reisiluun kaula|Lateral condyle of femur=Reisiluun ulompi nivelnasta|Medial condyle of femur=Reisiluun sisempi nivelnasta|Adductor tubercle=Sisemmän nivelnastan yläpuolinen kyhmy|Lateral condyle of tibia=Sääriluun ulompi nivelnasta|Medial condyle of tibia=Sääriluun sisempi nivelnasta|Soleal line=Sääriluun takapinnan viisto harjanne
Tuberosity of navicular bone=Veneluun kyhmy|Hook of hamate bone=Hakaluun koukku|Angle of rib=Kylkiluun kulma|Head of rib=Kylkiluun pää|Anterior tubercle of transverse process=Poikkihaarakkeen etukyhmy|Posterior tubercle of transverse process=Poikkihaarakkeen takakyhmy|Anterior arch of atlas=Kannattajanikaman etukaari|Posterior arch of atlas=Kannattajanikaman takakaari|Anterior tubercle of atlas=Etukaaren kyhmy|Posterior tubercle of atlas=Takakaaren kyhmy|Lateral mass=Kannattajanikaman sivuosa
Oblique line of thyroid cartilage=Kilpiruston vino viiva|Superior nuchal line=Ylempi niskaviiva|Inferior nuchal line=Alempi niskaviiva|Jugular process=Kaulalaskimolisäke|Basilar part of occipital bone=Takaraivoluun pohjaosa|Body of hyoid bone=Kieliluun runko|Greater horn of hyoid bone=Kieliluun iso sarvi|Mylohyoid line=Alaleuan sisäpinnan viisto harjanne|Digastric fossa=Alaleuan sisäpinnan kuoppa|Greater wing=Kitaluun iso siipi|Pterygoid process=Siipilisäke|Lateral pterygoid plate=Siipilisäkkeen ulompi levy
Metacarpal base=Kämmenluun tyvi|Base of metatarsal bone=Jalkapöydänluun tyvi'''
fi={a.split('=')[0]:a.split('=')[1] for l in FI.split('\n') for a in l.split('|')}
names={o['e'] for o in K}; print('tuntemattomat:',[e for e in fi if e not in names])
MAIN=set(fi)|{'Foramen magnum','External occipital protuberance','Occipital condyle','Mental foramen','Mental protuberance','Sella turcica','Foramen ovale','Obturator foramen','Greater sciatic notch','Promontory','Vertebral foramen','Dens axis','Trochlea of humerus','Capitulum of humerus','Olecranon fossa','Trochlear notch','Sustentaculum tali','Trochlea of talus','Head of talus','Laryngeal prominence','Conoid tubercle','Intercondylar fossa','Intercondylar eminence','Patellar surface of femur','Ulnar styloid process','Dorsal radial tubercle','Sternal angle','Glabella','Median sacral crest','Ala of sacrum','Foramen transversarium','Posterior superior iliac spine','Tarsal sinus','Head of ulna'}
VI=pickle.load(open(T+'viivat.pkl','rb')); out=collections.defaultdict(list); D=[];n=0;fin=0; REP=[]
HOLE={'Foramen magnum','Obturator foramen','Vertebral foramen','Sacral canal','Foramen transversarium'}
Mx=np.diag([-1,1,1])
for o in K:
    e=o['e']
    if e in WHOLE or (RX.search(e) and e not in KEEP and e not in fi): continue
    la=LA.get(e) or o['l']
    if not la: continue
    J=np.array(VI[e+'.j']); Z=o['z']; todo=[(Z,1)]
    if Z.endswith('.r'):
        if Z[:-2]+'.l' in sf: todo.append((Z[:-2]+'.l',-1))
        else: print('ei vasenta',Z)
    for z,s in todo:
        J2=J*np.array([s,1,1]); X=np.c_[J2*1000,np.ones(len(J2))]@sf[z]['B']; v,f=mesh(sf[z]['k']); tr=v[f].astype(float); best=None
        fn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); ar=np.linalg.norm(fn,axis=1)
        for x in X:
            a=trimesh.triangles.closest_point(tr,np.repeat(x[None],len(tr),0)); dd=np.linalg.norm(a-x,axis=1); i=dd.argmin()
            if best is None or dd[i]<best[0]: best=(dd[i],a[i],x)
        d,q,x=best
        if e in HOLE: p,nn=x,np.zeros(3)
        else:
            if d>6: REP.append((e,z,round(d,1))); continue
            c=tr.mean(1); w=np.linalg.norm(c-q,axis=1)<4; nn=fn[w].sum(0) if w.any() else fn[np.linalg.norm(c-q,axis=1).argmin()]; nn=nn/(np.linalg.norm(nn)+1e-9); p=q; D.append(d)
        out[P[sf[z]['k']]['id']].append([la[0].upper()+la[1:],fi.get(e,0),*[int(round(t*10)) for t in p],*[int(round(t*9)) for t in nn],1 if e in MAIN else 2]); n+=1; fin+=bool(fi.get(e))
D=np.array(D); print('kohtia',n,'nimia',len({a[0] for l in out.values() for a in l}),'suomeksi',fin,'luita',len(out),'etaisyys mediaani %.2f p95 %.2f max %.2f'%(np.median(D),np.percentile(D,95),D.max()),'pois',REP)
import os; os.makedirs(T+'uusi/data',exist_ok=True)
json.dump(out,open(T+'uusi/data/luunkohdat.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize(T+'uusi/data/luunkohdat.json'))
