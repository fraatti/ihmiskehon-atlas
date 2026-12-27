# names of the split ligaments of foot, ankle, elbow, shoulder, hip, knee, pelvis and breast bone -> jako_osat.json (input of lisaa_kasi.mjs)
from rk import *
import re,scipy.optimize as so
J={}
for r in('jalka','olka','kyynar','lantio','polvi'): J.update(json.load(open(H+f't/jako_{r}.json')))
PID={p['id']:i for i,p in enumerate(P)}
# (part id, Finnish, Latin, text)
F={'Anterior talocalcaneal':('tela_kanta_etu','Telaluun ja kantaluun etummainen side','Lig. talocalcaneum anterius','Tukee telaluun ja kantaluun välistä niveltä edestä.'),
'Medial talocalcaneal':('tela_kanta_sisa','Telaluun ja kantaluun sisempi side','Lig. talocalcaneum mediale','Tukee telaluun ja kantaluun välistä niveltä sisäsivulta.'),
'Talocalcaneal interosseous':('tela_kanta_valinen','Telaluun ja kantaluun luuväliside','Lig. talocalcaneum interosseum','Vahva side telaluun ja kantaluun välissä. Estää niitä liukumasta erilleen.'),
'Talonavicular':('tela_vene','Telaluun ja veneluun välinen side','Lig. talonaviculare','Yhdistää telaluun ja veneluun jalan selkäpuolella.'),
'Calcaneonavicular':('kanta_vene','Haarautuva side, kantaluusta veneluuhun','Lig. calcaneonaviculare (lig. bifurcatum)','Haarautuvan siteen sisempi haara jalan selkäpuolella.'),
'Calcaneocuboid':('kanta_kuutio','Haarautuva side, kantaluusta kuutioluuhun','Lig. calcaneocuboideum (lig. bifurcatum)','Haarautuvan siteen ulompi haara jalan selkäpuolella.'),
'Dorsal calcaneocuboid':('kanta_kuutio_selka','Kantaluun ja kuutioluun välinen selkäpuolen side','Lig. calcaneocuboideum dorsale','Yhdistää kantaluun ja kuutioluun jalan selkäpuolella.'),
'Plantar calcaneocuboid':('kanta_kuutio_pohja','Lyhyt jalkapohjaside','Lig. calcaneocuboideum plantare','Yhdistää kantaluun ja kuutioluun jalkapohjassa ja tukee jalan ulkokaarta.'),
'Plantar calcaneonavicular':('kanta_vene_pohja','Jousiside','Lig. calcaneonaviculare plantare','Kulkee kantaluusta veneluuhun telaluun pään alla ja tukee jalan sisäkaarta.'),
'Dorsal cuboideonavicular':('kuutio_vene_selka','Kuutioluun ja veneluun välinen selkäpuolen side','Lig. cuboideonaviculare dorsale','Yhdistää kuutioluun ja veneluun jalan selkäpuolella.'),
'Plantar cuboideonavicular':('kuutio_vene_pohja','Kuutioluun ja veneluun välinen jalkapohjapuolen side','Lig. cuboideonaviculare plantare','Yhdistää kuutioluun ja veneluun jalkapohjassa.'),
'Dorsal cuneocuboid':('vaaja_kuutio_selka','Vaajaluun ja kuutioluun välinen selkäpuolen side','Lig. cuneocuboideum dorsale','Yhdistää ulomman vaajaluun ja kuutioluun jalan selkäpuolella.'),
'Plantar cuneocuboid':('vaaja_kuutio_pohja','Vaajaluun ja kuutioluun välinen jalkapohjapuolen side','Lig. cuneocuboideum plantare','Yhdistää ulomman vaajaluun ja kuutioluun jalkapohjassa.'),
'Dorsal cuneonavicular':('vaaja_vene_selka','Vaajaluiden ja veneluun väliset selkäpuolen siteet','Ligg. cuneonavicularia dorsalia','Yhdistävät vaajaluut veneluuhun jalan selkäpuolella.'),
'Plantar cuneonavicular':('vaaja_vene_pohja','Vaajaluiden ja veneluun väliset jalkapohjapuolen siteet','Ligg. cuneonavicularia plantaria','Yhdistävät vaajaluut veneluuhun jalkapohjassa.'),
'Dorsal intercuneiform':('vaajat_selka','Vaajaluiden väliset selkäpuolen siteet','Ligg. intercuneiformia dorsalia','Sitovat vaajaluut toisiinsa jalan selkäpuolella.'),
'Plantar intercuneiform':('vaajat_pohja','Vaajaluiden väliset jalkapohjapuolen siteet','Ligg. intercuneiformia plantaria','Sitovat vaajaluut toisiinsa jalkapohjassa.'),
'Intercuneiform interosseous':('vaajat_valiset','Vaajaluiden väliset luuvälisiteet','Ligg. intercuneiformia interossea','Sitovat vaajaluut toisiinsa luiden välissä.'),
'Dorsal tarsometatarsal':('nilkka_poyta_selka','Nilkka- ja jalkapöydänluiden väliset selkäpuolen siteet','Ligg. tarsometatarsalia dorsalia','Kiinnittävät jalkapöydänluut nilkan luihin jalan selkäpuolella.'),
'Plantar tarsometatarsal':('nilkka_poyta_pohja','Nilkka- ja jalkapöydänluiden väliset jalkapohjapuolen siteet','Ligg. tarsometatarsalia plantaria','Kiinnittävät jalkapöydänluut nilkan luihin jalkapohjassa.'),
'Cuneometatarsal interosseous':('vaaja_poyta_valiset','Vaaja- ja jalkapöydänluiden väliset luuvälisiteet','Ligg. cuneometatarsalia interossea','Kiinnittävät jalkapöydänluut vaajaluihin luiden välissä. Näihin kuuluu Lisfrancin side.'),
'Dorsal metatarsal':('poyta_selka','Jalkapöydänluiden tyvien väliset selkäpuolen siteet','Ligg. metatarsalia dorsalia','Sitovat jalkapöydänluiden tyvet toisiinsa jalan selkäpuolella.'),
'Plantar metatarsal':('poyta_pohja','Jalkapöydänluiden tyvien väliset jalkapohjapuolen siteet','Ligg. metatarsalia plantaria','Sitovat jalkapöydänluiden tyvet toisiinsa jalkapohjassa.'),
'Metatarsal interosseous':('poyta_valiset','Jalkapöydänluiden tyvien väliset luuvälisiteet','Ligg. metatarsalia interossea','Sitovat jalkapöydänluiden tyvet toisiinsa luiden välissä.'),
'Deep transverse metatarsal':('poikittainen_syva','Jalkapöydänluiden syvä poikittainen side','Lig. metatarsale transversum profundum','Yhdistää jalkapöydänluiden päät ja estää päkiää leviämästä.'),
'Superficial transverse metatarsal':('poikittainen_pinta','Jalkapohjan pinnallinen poikittainen side','Lig. metatarsale transversum superficiale','Kulkee poikittain ihon alla varpaiden tyvien kohdalla.')}
A={} # old right id -> list of (id, fi, la, text, triangles of the right bodies)
Z3='Tukee nilkan ulkosivua.'
A['Z93dca']=[('*','Etummainen tela-pohjeluuside','Lig. talofibulare anterius','Nilkan ulkosivun side. Vaurioituu useimmin, kun nilkka nyrjähtää.',[310]),('nilkka_kanta_pohje','Kanta-pohjeluuside','Lig. calcaneofibulare',Z3,[328]),('nilkka_tela_pohje_taka','Takimmainen tela-pohjeluuside','Lig. talofibulare posterius','Tukee nilkkaa ulkosivulta takaa.',[196])]
A['Z10ef7']=[('*','Nilkan kolmioside, telaluun takaosa','Pars tibiotalaris posterior ligamenti collateralis medialis','Kolmiositeen osa sääriluusta telaluun takaosaan.',[152]),('nilkka_kolmio_kanta','Nilkan kolmioside, kantaluun osa','Pars tibiocalcanea ligamenti collateralis medialis','Kolmiositeen osa sääriluusta kantaluuhun.',[218]),('nilkka_kolmio_vene','Nilkan kolmioside, veneluun osa','Pars tibionavicularis ligamenti collateralis medialis','Kolmiositeen etuosa sääriluusta veneluuta kohti.',[244,342])]
A['Zf3cc0']=[('*','Etummainen sääri-pohjeluuside','Lig. tibiofibulare anterius','Pitää sääri- ja pohjeluun yhdessä nilkan yläpuolella edestä.',[320]),('saari_pohje_taka','Takimmainen sääri-pohjeluuside','Lig. tibiofibulare posterius','Pitää sääri- ja pohjeluun yhdessä nilkan yläpuolella takaa.',[308]),('saari_pohje_poikki','Poikittainen sääri-pohjeluuside','Lig. tibiofibulare transversum','Kulkee poikittain nilkan takana sääri- ja pohjeluun välissä.',[168]),('saari_pohje_ylakapseli','Ylemmän sääri-pohjeluunivelen nivelkapseli','Capsula articularis articulationis tibiofibularis superioris','Ympäröi polven alapuolella olevan sääri- ja pohjeluun nivelen.',[378])]
A['Z15c72']=[('*','Kyynärnivelen värttinäluun puoleinen sivuside','Lig. collaterale radiale','Tukee kyynärniveltä ulkosivulta.',[194]),('kyynar_sivu_kyynar','Kyynärnivelen kyynärluun puoleinen sivuside','Lig. collaterale ulnare','Tukee kyynärniveltä sisäsivulta. Voi vaurioitua heittolajeissa.',[200]),('kyynar_rengas','Värttinäluun rengasside','Lig. anulare radii','Kiertää värttinäluun pään ja pitää sen kiinni kyynärluussa, kun kämmentä käännetään.',[356]),('kyynar_nelio','Kyynärnivelen nelikulmainen side','Lig. quadratum','Yhdistää värttinäluun kaulan kyynärluuhun.',[54]),('kyynar_vino','Kyynärvarren vino side','Chorda obliqua','Ohut side kyynärluun ja värttinäluun yläosien välissä.',[62])]
A['Z9a993']=[('*','Olkanivelen keskimmäinen kapseliside','Lig. glenohumerale medium','Vahvistaa olkanivelen kapselia edestä.',[416]),('olka_yla','Olkanivelen ylempi kapseliside','Lig. glenohumerale superius','Vahvistaa olkanivelen kapselia ylhäältä.',[364]),('olka_ala','Olkanivelen alempi kapseliside','Lig. glenohumerale inferius','Vahvistaa olkanivelen kapselia alhaalta. Estää olkaluuta siirtymästä eteen, kun käsi on nostettu sivulle.',[350]),('olka_korppi','Korppilisäkkeen ja olkaluun välinen side','Lig. coracohumerale','Kulkee korppilisäkkeestä olkaluuhun ja vahvistaa kapselia ylhäältä.',[312]),('olka_poikki','Olkaluun poikittainen side','Lig. transversum humeri','Pitää hauislihaksen pitkän jänteen uomassaan olkaluun etupuolella.',[258])]
A['Zdff25']=[('*','Olkalisäke-solisluunivelen nivelkapseli','Capsula articularis articulationis acromioclavicularis','Ympäröi olkalisäkkeen ja solisluun välisen nivelen.',[935]),('ac_side','Olkalisäkkeen ja solisluun välinen side','Lig. acromioclaviculare','Vahvistaa olkalisäkkeen ja solisluun niveltä. Vaurioituu, kun kaadutaan olkapään päälle.',[68,51]),('ac_levy','Olkalisäke-solisluunivelen nivellevy','Discus articularis articulationis acromioclavicularis','Rustolevy olkalisäkkeen ja solisluun välissä.',[450]),('korppi_kartio','Korppilisäkkeen ja solisluun kartioside','Lig. conoideum','Pitää solisluun alhaalla lapaluun korppilisäkkeen yllä. Toinen kahdesta korppi-solisluusiteestä.',[596]),('korppi_trapetsi','Korppilisäkkeen ja solisluun epäkässide','Lig. trapezoideum','Pitää solisluun kiinni lapaluun korppilisäkkeessä. Toinen kahdesta korppi-solisluusiteestä.',[684]),('korppi_olkalisake','Korppilisäkkeen ja olkalisäkkeen välinen side','Lig. coracoacromiale','Muodostaa katoksen olkanivelen ylle.',[210]),('lapa_yla','Lapaluun ylempi poikittainen side','Lig. transversum scapulae superius','Sulkee lapaluun yläreunan loven, jonka läpi kulkee ylempi lapahermo.',[84]),('lapa_ala','Lapaluun alempi poikittainen side','Lig. transversum scapulae inferius','Kulkee lapaluun harjun tyvestä nivelkuopan reunaan.',[118])]
A['Zbd3e3']=[('*','Rintalasta-solisluunivelen nivelkapseli','Capsula articularis articulationis sternoclavicularis','Ympäröi rintalastan ja solisluun välisen nivelen.',[317]),('sc_etu','Rintalastan ja solisluun etummainen side','Lig. sternoclaviculare anterius','Tukee rintalastan ja solisluun niveltä edestä.',[203]),('sc_taka','Rintalastan ja solisluun takimmainen side','Lig. sternoclaviculare posterius','Tukee rintalastan ja solisluun niveltä takaa.',[198]),('sc_levy','Rintalasta-solisluunivelen nivellevy','Discus articularis articulationis sternoclavicularis','Rustolevy rintalastan ja solisluun välissä.',[232]),('sc_kylki','Kylkiluun ja solisluun välinen side','Lig. costoclaviculare','Kiinnittää solisluun 1. kylkiluuhun.',[238])]
A['Zcb600']=[('*','Solisluiden välinen side','Lig. interclaviculare','Yhdistää solisluut toisiinsa rintalastan yläreunan yli.',[268])]
A['Z9347c']=[('*','Suoliluu-reisiluuside, laskeva osa','Pars descendens ligamenti iliofemoralis','Kehon vahvimman siteen osa. Estää lonkkaa ojentumasta liikaa.',[860]),('lonkka_poikki','Suoliluu-reisiluuside, poikittainen osa','Pars transversa ligamenti iliofemoralis','Kehon vahvimman siteen osa. Estää reittä kiertymästä liikaa ulospäin.',[610]),('lonkka_istuin','Istuinluu-reisiluuside','Lig. ischiofemorale','Vahvistaa lonkkanivelen kapselia takaa.',[322]),('lonkka_hapy','Häpyluu-reisiluuside','Lig. pubofemorale','Vahvistaa lonkkanivelen kapselia edestä ja alhaalta.',[224])]
A['Z926ad']=[('*','Risti-istuinkyhmyside','Lig. sacrotuberale','Kulkee ristiluusta istuinkyhmyyn. Estää ristiluuta kallistumasta kuormituksessa.',[1360]),('risti_istuinkarki','Risti-istuinkärkiside','Lig. sacrospinale','Kulkee ristiluusta istuinluun kärkeen. Estää ristiluuta kallistumasta kuormituksessa.',[302])]
A['Z1c2b4']=[('*','Risti-suoliluunivelen takimmainen side','Lig. sacroiliacum posterius','Kehon vahvimpia siteitä. Siirtää ylävartalon painon selkärangasta lantioon.',[2208]),('si_etu','Risti-suoliluunivelen etummainen side','Lig. sacroiliacum anterius','Tukee risti-suoliluuniveltä edestä.',[382]),('si_lanne','Lannenikaman ja suoliluun välinen side','Lig. iliolumbale','Kiinnittää alimman lannenikaman suoliluuhun.',[866]),('risti_hanta','Ristiluun ja häntäluun sarvien välinen side','Lig. intercornuale','Yhdistää ristiluun ja häntäluun sarvet.',[80])]
A['Z98d78']=[('*','Polven kaareva takaside','Lig. popliteum arcuatum','Vahvistaa polven kapselia takaa ulkosivulta.',[202]),('polvi_vino','Polven vino takaside','Lig. popliteum obliquum','Vahvistaa polven kapselia takaa.',[228]),('polvi_poikki','Polven poikittainen side','Lig. transversum genus','Yhdistää nivelkierukoiden etuosat toisiinsa.',[610])]
A['Z63207']=[('*','Polvilumpion sisempi tukikalvo','Retinaculum patellae mediale','Pitää polvilumpiota urassaan sisäpuolelta.',[186,254]),('polvi_tukikalvo_ulko','Polvilumpion ulompi tukikalvo','Retinaculum patellae laterale','Pitää polvilumpiota urassaan ulkopuolelta.',[124,246])]
LP=dict(Zea72c='Z19a4f',Z93dca='Z600a9',Zf3cc0='Z001a3',Z10ef7='Ze3394',Z9a993='Z694f0',Zdff25='Z2c246',Zbd3e3='Z4ee80',Zcb600=None,Z15c72='Ze6111',Z9347c='Z6091f',Z926ad='Z61bce',Z1c2b4='Zeffd7',Z98d78='Z6b01b',Z63207='Z90f64')
# foot: midfoot by label, toe joints by place
en=lambda n:next(i for i,p in enumerate(P) if p['en']==n)
R=J['Zea72c']; foot={}; toe=[]
for n,r in enumerate(R):
    k=re.sub(r' ligaments?\.r$','',r['z'][0][0]); nt=len(r['faces'])
    if re.search('^Long plantar',k): k='Plantar metatarsal'
    if nt==263 and k=='Dorsal cuboideonavicular': k='Calcaneocuboid'
    if nt==124 and k=='Deep transverse metatarsal': k='Plantar metatarsophalangeal'
    if re.search('interphal|metatarsophal',k): toe.append(n)
    else: foot.setdefault(k,[]).append(n)
print({k:len(v) for k,v in foot.items()},'toe bodies',len(toe)); assert set(foot)==set(F),(set(foot)^set(F))
NM={1:('Isovarpaan','I','big','first'),2:('2. varpaan','II','second','second'),3:('3. varpaan','III','third','third'),4:('4. varpaan','IV','fourth','fourth'),5:('Pikkuvarpaan','V','little','fifth')}
JN={'tyvi':('tyvinivelen','metatarsophalangeae'),'keski':('keskinivelen','interphalangeae proximalis'),'karki':('kärkinivelen','interphalangeae distalis')}
B={}; 
for n,(g,_,b,m) in NM.items():
    c=[osa(en(f'right {m} metatarsal bone'))]+[osa(en(f'{s} phalanx of right {b} toe')) for s in(('proximal','distal') if n==1 else ('proximal','middle','distal'))]
    for j,(x,y) in zip(('tyvi','karki') if n==1 else ('tyvi','keski','karki'),zip(c,c[1:])): u=near(y.centroid[None],x)[1][0]; B[n,j]=((u+near(u[None],y)[1][0])/2,x,y)
ks=list(B); JC=np.array([B[k][0] for k in ks]); per={}
C=np.array([[np.linalg.norm(np.array(R[t]['c'])-c) for c in JC] for t in toe])
# four bodies for every joint
i,j=so.linear_sum_assignment(np.repeat(C,4,1)); print('largest distance to its joint',C[i,j//4].max().round(1))
for a,b in zip(i,j): per.setdefault(ks[b//4],[]).append(toe[a])
SI={'kapseli':('nivelkapseli','Capsula articularis','Ympäröi nivelen ja pitää nivelnesteen sisällään.'),'sisa':('sisempi sivuside','Lig. collaterale mediale','Tukee niveltä isovarpaan puolelta.'),'ulko':('ulompi sivuside','Lig. collaterale laterale','Tukee niveltä pikkuvarpaan puolelta.'),'pohja':('jalkapohjalevy','Lig. plantare','Estää niveltä ojentumasta liikaa.')}
SI1={'sisa':'Tukee niveltä jalan sisäsyrjän puolelta.','ulko':'Tukee niveltä toisen varpaan puolelta.'}
T=[]
for (n,jt) in ks:
    q=per[n,jt]; x,y=B[n,jt][1:]; ax=y.centroid-x.centroid; ax/=np.linalg.norm(ax); lat=np.cross(ax,[0,0,1]); lat*=np.sign(lat[0]); up=np.cross(lat,ax); up*=np.sign(up[2]); cap=max(q,key=lambda t:len(R[t]['faces'])); o=sorted([t for t in q if t!=cap],key=lambda t:np.dot(R[t]['c'],lat)); w=dict(kapseli=cap,ulko=o[0],pohja=o[1],sisa=o[2]); h={k:float(np.dot(np.array(R[t]['c'])-R[cap]['c'],up)) for k,t in w.items()}
    if min(h,key=h.get)!='pohja': print('check',n,jt,h,{k:R[t]['c'] for k,t in w.items()},{k:len(R[t]['faces']) for k,t in w.items()})
    lj=JN[jt][1] if n>1 or jt!='karki' else 'interphalangeae'
    for k,t in w.items(): T.append((f'varvas{n}_{jt}_{k}',f'{NM[n][0]} {JN[jt][0]} {SI[k][0]}',f'{SI[k][1]} articulationis {lj} {"hallucis" if n==1 else "digiti "+NM[n][1]+" pedis"}',SI1.get(k,SI[k][2]) if n==1 else SI[k][2],[t]))
rows={'Zea72c':[('*' if k=='Plantar calcaneonavicular' else 'jalka_'+F[k][0],*F[k][1:],foot[k]) for k in F]+T}
for old,l in A.items():
    U=list(range(len(J[old]))); rr=[]
    for t in l:
        g=[]
        for z in t[4]: q=next(n for n in U if len(J[old][n]['faces'])==z); U.remove(q); g.append(q)
        rr.append((*t[:4],g))
    assert not U,(old,U); rows[old]=rr
OUT=[]
for old,l in rows.items():
    for e,pid in(('R',old),('L',LP[old])):
        if not pid: continue
        a,b=J[old],J[pid]; mp=list(range(len(a)))
        if e=='L': C=np.array([[np.linalg.norm(np.array(x['c'])-y['c'])+3*abs(np.log(len(x['faces'])/len(y['faces'])))+.3*np.abs(np.array(x['ext'])-y['ext']).sum() for y in b] for x in a]); i,j=so.linear_sum_assignment(C); mp=j.tolist()
        used=set()
        for id_,n,la,d,g in l:
            f=[]; [f.extend(b[mp[q]]['faces']) for q in g]; used|={mp[q] for q in g}
            OUT.append(dict(old=pid,e=e if LP[old] else '',id=pid if id_=='*' else id_+'_'+e,n=n,l=la,d=d,f=sorted(f)))
        assert len(used)==len(b),pid
BO=[i for i,p in enumerate(P) if p['s']=='bone']; bb={i:osa(i).bounds for i in BO}; RAW={}
for o in OUT:
    if o['old'] not in RAW: RAW[o['old']]=raw(PID[o['old']])
    v,fa=RAW[o['old']]; v=np.array(v,float); F_=np.array(fa)[o['f']]; ix,inv=np.unique(F_,return_inverse=True); q=v[ix]; ff=inv.reshape(-1,3); c=[]
    for i in BO:
        if o['e'] and P[i]['e'] not in('',o['e']) or (q.min(0)>bb[i][1]+3).any() or (q.max(0)<bb[i][0]-3).any(): continue
        d,pt=near(q,osa(i))
        if d.min()<1.6: c.append([float((d<1.6).mean()),i,*pt[d.argmin()].round().astype(int).tolist()])
    c.sort(reverse=True); o['c']=[[P[z[1]]['id'],*z[2:]] for z in c[:18]]
    if o['e']!='L': print(o['id'],'|',o['n'],'|',len(o['f']),'|',', '.join(P[z[1]]['n'] for z in c))
    if 'Capsula' in o['l']: continue
    u,w=np.unique(np.round(q,2),axis=0,return_inverse=True); w=w.reshape(-1); T=u[w[ff]]-u.mean(0); G=w[ff]
    if np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()<-6: o['kaanna']=1; G=G[:,::-1]; print('inside out:',o['id'],o['n']) # turned the right way round by the splitter
    m=trimesh.Trimesh(u,G,process=False); N=np.nan_to_num(np.array(igl.per_vertex_normals(Fl(u),I64(G)))); nb=trimesh.util.concatenate([osa(z[1]) for z in c]+[m]); a,b=ao(u,N,m,nb); L_=Lap(G,len(u)); a,b=[(L_@(L_@(L_@x.astype(float)))).round().astype(int) for x in(a,b)]; o['ao']=[ix.tolist(),np.asarray(a)[w].tolist(),np.asarray(b)[w].tolist()]
assert len({o['id'] for o in OUT})==len(OUT); json.dump(OUT,open('jako_osat.json','w'),ensure_ascii=False); print(len(OUT))
