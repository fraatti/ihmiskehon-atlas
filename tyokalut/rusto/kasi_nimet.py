# names + face lists of the separate hand ligaments -> kasi_osat.json (input of lisaa_kasi.mjs)
# run with the unsplit site: cp ../site/data/{*.bin,osat.json} site/data/; node lonkka.mjs site/; node pura.mjs site/ t/
import json,re,numpy as np
exec(open('sormet1.py').read().split('OUT={}')[0])
T={ # source object: id, Finnish, Latin, short text
'Articular capsule of radiocarpal joint':('kapseli','Ranteen nivelkapseli','Capsula articularis articulationis radiocarpalis','Ympäröi ranteen nivelen ja pitää nivelnesteen sisällään.'),
'Articular disc of distal radio-ulnar joint':('nivellevy','Ranteen kolmiorusto (TFC)','Discus articularis articulationis radioulnaris distalis','Rustolevy kyynärluun pään ja ranneluiden välissä. Se siirtää kuormaa ja on osa TFCC-rakennetta.'),
'Ulnolunate ligament':('kyynar_varttina_kammen','Alemman värttinä-kyynärluunivelen kämmenpuolen side','Lig. radioulnare palmare','Pitää värttinäluun ja kyynärluun alapäät yhdessä, kun kämmentä käännetään. Osa TFCC-rakennetta.'),
'Dorsal radio-ulnar ligament':('kyynar_varttina_selka','Alemman värttinä-kyynärluunivelen selkäpuolen side','Lig. radioulnare dorsale','Pitää värttinäluun ja kyynärluun alapäät yhdessä, kun kämmentä käännetään. Osa TFCC-rakennetta.'),
'Radial collateral ligament of wrist joint':('sivu_sade','Ranteen värttinäluun puoleinen sivuside','Lig. collaterale carpi radiale','Tukee rannetta peukalon puolelta.'),
'Ulnar collateral ligament of wrist joint':('sivu_kyynar','Ranteen kyynärluun puoleinen sivuside','Lig. collaterale carpi ulnare','Tukee rannetta pikkusormen puolelta.'),
'Radiocapitate ligament':('varttina_iso','Värttinäluun ja ison ranneluun välinen kämmenpuolen side','Lig. radiocapitatum','Kulkee kämmenen puolella ja estää rannetta taipumasta liikaa taaksepäin.'),
'Radioscaphocapitate ligament':('varttina_vene_iso','Värttinäluun, veneluun ja ison ranneluun välinen side','Lig. radioscaphocapitatum','Kulkee veneluun yli isoon ranneluuhun ja tukee veneluuta.'),
'Dorsal radiocarpal ligament':('varttina_selka','Värttinäluun ja ranneluiden välinen selkäpuolen side','Lig. radiocarpale dorsale','Kulkee värttinäluusta kolmioluuhun ja tukee rannetta selkäpuolelta.'),
'Dorsal ulnocarpal ligament':('kyynar_selka','Kyynärluun ja ranneluiden väliset selkäpuolen siteet','Ligg. ulnocarpalia dorsalia','Yhdistävät kyynärluun ranneluihin selkäpuolella.'),
'Ulnocapitate ligament':('kyynar_iso','Kyynärluun ja ison ranneluun välinen side','Lig. ulnocapitatum','Yhdistää kyynärluun isoon ranneluuhun kämmenen puolella.'),
'Ulnotriquetral ligament':('kyynar_kolmio','Kyynärluun ja kolmioluun välinen side','Lig. ulnotriquetrum','Tukee ranteen pikkusormen puolta kämmenen puolelta.'),
'Ulnopisiform ligament':('kyynar_herne','Kyynärluun ja herneluun välinen side','Lig. ulnopisiforme','Yhdistää kyynärluun herneluuhun.'),
'Scapholunate interosseous ligament':('vene_puolikuu','Veneluun ja puolikuuluun välinen side (SL-side)','Lig. scapholunatum interosseum','Pitää veneluun ja puolikuuluun yhdessä. Repeämä voi syntyä, kun kaadutaan ojennetun käden varaan.'),
'Lunotriquetral interosseous ligament':('puolikuu_kolmio','Puolikuuluun ja kolmioluun välinen side (LT-side)','Lig. lunotriquetrum interosseum','Pitää puolikuuluun ja kolmioluun yhdessä.'),
'Palmar lunotriquetral ligament':('puolikuu_kolmio_kammen','Puolikuuluun ja kolmioluun välinen kämmenpuolen side','Lig. lunotriquetrum palmare','Vahvistaa puolikuuluun ja kolmioluun liitosta kämmenen puolelta.'),
'Palmar scaphotriquetral ligament':('vene_kolmio_kammen','Veneluun ja kolmioluun välinen kämmenpuolen side','Lig. scaphotriquetrum palmare','Kulkee poikittain veneluusta kolmioluuhun kämmenen puolella.'),
'Dorsal scaphotriquetral ligament':('vene_kolmio_selka','Veneluun ja kolmioluun välinen selkäpuolen side','Lig. scaphotriquetrum dorsale','Kulkee poikittain veneluusta kolmioluuhun selkäpuolella.'),
'Dorsal intercarpal ligaments':('valiset_selka','Ranneluiden väliset selkäpuolen siteet','Ligg. intercarpalia dorsalia','Sitovat ranneluut toisiinsa selkäpuolella.'),
'Radiate carpal ligament':('sateittainen','Ranteen säteittäinen side','Lig. carpi radiatum','Lähtee isosta ranneluusta säteittäin viereisiin luihin kämmenen puolella.'),
'Scaphocapitate ligament':('vene_iso','Veneluun ja ison ranneluun välinen side','Lig. scaphocapitatum','Pitää veneluun ja ison ranneluun yhdessä.'),
'Scaphotrapeziotrapezoidal ligament':('vene_monikulma','Veneluun ja monikulmaluiden välinen side','Lig. scaphotrapeziotrapezoideum','Yhdistää veneluun isoon ja pieneen monikulmaluuhun.'),
'Triquetrocapitate ligament':('kolmio_iso','Kolmioluun ja ison ranneluun välinen side','Lig. triquetrocapitatum','Yhdistää kolmioluun isoon ranneluuhun kämmenen puolella.'),
'Triquetrohamate ligament':('kolmio_haka','Kolmioluun ja hakaluun välinen side','Lig. triquetrohamatum','Yhdistää kolmioluun hakaluuhun kämmenen puolella.'),
'Pisohamate ligament':('herne_haka','Herneluun ja hakaluun välinen side','Lig. pisohamatum','Kulkee herneluusta hakaluun koukkuun.'),
'Pisometacarpal ligament':('herne_kammen','Herneluun ja 5. kämmenluun välinen side','Lig. pisometacarpale','Kulkee herneluusta viidennen kämmenluun tyveen.'),
'Capitohamate interosseous ligament':('iso_haka','Ison ranneluun ja hakaluun välinen side','Lig. capitohamatum interosseum','Pitää ison ranneluun ja hakaluun yhdessä.'),
'Palmar capitohamate ligament':('iso_haka_kammen','Ison ranneluun ja hakaluun välinen kämmenpuolen side','Lig. capitohamatum palmare','Vahvistaa ison ranneluun ja hakaluun liitosta kämmenen puolelta.'),
'Trapeziotrapezoidal interosseous ligament':('monikulmat','Ison ja pienen monikulmaluun välinen side','Lig. trapeziotrapezoideum interosseum','Pitää ison ja pienen monikulmaluun yhdessä.'),
'Trapezoideocapitate interosseous ligament':('pienimonikulma_iso','Pienen monikulmaluun ja ison ranneluun välinen side','Lig. trapezoideocapitatum interosseum','Pitää pienen monikulmaluun ja ison ranneluun yhdessä.'),
'Palmar trapezoideocapitate ligament':('pienimonikulma_iso_kammen','Pienen monikulmaluun ja ison ranneluun välinen kämmenpuolen side','Lig. trapezoideocapitatum palmare','Vahvistaa pienen monikulmaluun ja ison ranneluun liitosta kämmenen puolelta.'),
'Dorsal carpometacarpal ligaments':('kammen_selka','Ranne- ja kämmenluiden väliset selkäpuolen siteet','Ligg. carpometacarpalia dorsalia','Kiinnittävät kämmenluut ranneluihin selkäpuolella.'),
'Palmar carpometacarpal ligaments':('kammen_kammen','Ranne- ja kämmenluiden väliset kämmenpuolen siteet','Ligg. carpometacarpalia palmaria','Kiinnittävät kämmenluut ranneluihin kämmenen puolella.'),
'Dorsal metacarpal ligaments':('luut_selka','Kämmenluiden tyvien väliset selkäpuolen siteet','Ligg. metacarpalia dorsalia','Sitovat kämmenluiden tyvet toisiinsa selkäpuolella.'),
'Palmar metacarpal ligaments':('luut_kammen','Kämmenluiden tyvien väliset kämmenpuolen siteet','Ligg. metacarpalia palmaria','Sitovat kämmenluiden tyvet toisiinsa kämmenen puolella.'),
'Interosseous metacarpal ligaments':('luut_valiset','Kämmenluiden tyvien väliset luuvälisiteet','Ligg. metacarpalia interossea','Sitovat kämmenluiden tyvet toisiinsa luiden välissä.'),
'Deep transverse metacarpal ligament':('poikittainen_syva','Kämmenluiden syvä poikittainen side','Lig. metacarpale transversum profundum','Yhdistää 2.–5. kämmenluun päät ja estää kämmentä leviämästä.'),
'Superficial transverse metacarpal ligament':('poikittainen_pinta','Kämmenen pinnallinen poikittainen side','Lig. metacarpale transversum superficiale','Kulkee poikittain ihon alla sormien tyvien kohdalla.'),
}
W=json.load(open(H+'t/ranne_nimet.json')); OUT=[]
for pid,e in(('Z230d6','R'),('Zd0db5','L')):
    g={}
    for r in W[pid]: g.setdefault(re.sub(r'\.r$','',r['z']),[]).extend(r['faces'])
    for k in T: OUT.append(dict(old=pid,e=e,id='ranne_'+T[k][0]+'_'+e if k!='Articular capsule of radiocarpal joint' else pid,n=T[k][1],l=T[k][2],d=T[k][3],f=sorted(g.pop(k))))
    assert not g,g
S2={2:('Etusormen','II'),3:('Keskisormen','III'),4:('Nimettömän','IV'),5:('Pikkusormen','V')}
NI=[('tyvi','tyvinivelen','metacarpophalangeae'),('keski','keskinivelen','interphalangeae proximalis'),('karki','kärkinivelen','interphalangeae distalis')]
SI={'kapseli':('nivelkapseli','Capsula articularis','Ympäröi nivelen ja pitää nivelnesteen sisällään.'),'sade':('värttinäluun puoleinen sivuside','Lig. collaterale radiale','Tukee niveltä peukalon puolelta.'),'kyynar':('kyynärluun puoleinen sivuside','Lig. collaterale ulnare','Tukee niveltä pikkusormen puolelta.'),'levy':('kämmenlevy','Lig. palmare','Estää niveltä ojentumasta liikaa. Vaurioituu usein, kun sormi taipuu taaksepäin.')}
for pid,e,s,x in(('Z601a6','L','left',1),('Z93cc5','R','right',-1)):
    i=next(i for i,p in enumerate(P) if p['id']==pid); v,fa=raw(i); v=np.array(v,float)*[x,1,1]; u,inv=np.unique(np.round(v,2),axis=0,return_inverse=True); t=trimesh.Trimesh(u,inv.reshape(-1)[fa],process=False); C=trimesh.graph.connected_components(t.face_adjacency,nodes=np.arange(len(fa)),min_len=1); mid=v[fa].mean(1)
    g=lambda n:(lambda m:trimesh.Trimesh(np.array(m.vertices)*[x,1,1],m.faces,process=False))(osa(en(n))); J={}
    for f,n in FI.items():
        B=[g(f'{s} {OR[n]} metacarpal bone'),g(f'proximal phalanx of {s} {f}'),g(f'middle phalanx of {s} {f}'),g(f'distal phalanx of {s} {f}')]
        for q,(a,b) in enumerate(zip(B,B[1:])): c=near(b.centroid[None],a)[1][0]; c=(c+near(c[None],b)[1][0])/2; J[n,q]=(c,a,b)
    m2,m5=g(f'{s} second metacarpal bone').centroid,g(f'{s} fifth metacarpal bone').centroid; keys=list(J); JC=np.array([J[k][0] for k in keys]); big=[c for c in C if len(c)>=30]; lab=np.full(len(fa),-1); per={}
    for n,c in enumerate(big): lab[c]=n; per.setdefault(keys[np.linalg.norm(JC-mid[c].mean(0),axis=1).argmin()],[]).append(n)
    r=lab<0; from scipy.spatial import cKDTree as KD
    k=KD(mid[~r]).query(mid[r])[1]; lab[r]=lab[~r][k]
    for K in keys:
        ns=per[K]; assert len(ns)==4,(K,len(ns)); a,b=J[K][1:]; ax=b.centroid-a.centroid; rad=m2-m5; ax/=np.linalg.norm(ax); rad=rad-rad@ax*ax; R=[mid[big[n]].mean(0)@rad for n in ns]; cap=max(ns,key=lambda n:len(big[n])); o=[n for _,n in sorted(zip(R,ns)) if n!=cap]; who=dict(kapseli=cap,kyynar=o[0],levy=o[1],sade=o[2])
        for w,n in who.items():
            nm=S2[K[0]]; old=w=='kapseli' and K==(3,0); OUT.append(dict(old=pid,e=e,id=pid if old else f'sormi{K[0]}_{NI[K[1]][0]}_{w}_{e}',n=f'{nm[0]} {NI[K[1]][1]} {SI[w][0]}',l=f'{SI[w][1]} articulationis {NI[K[1]][2]} digiti {nm[1]}',d=SI[w][2],f=np.where(lab==n)[0].tolist()))
# bones each piece is fastened to (nearest point), as ids
BO=[i for i,p in enumerate(P) if p['s']=='bone' and re.search('metacarpal bone|phalanx of|scaphoid|lunate|triquetr|pisiform|trapez|capitate|hamate|radius|ulna',p.get('en') or '') and 'toe' not in p['en']]
RAW={}
for o in OUT:
    if o['old'] not in RAW: RAW[o['old']]=raw(next(i for i,p in enumerate(P) if p['id']==o['old']))
    v,fa=RAW[o['old']]; v=np.array(v,float); q=v[np.unique(np.array(fa)[o['f']])]; c=[]
    for i in BO:
        if P[i]['e']!=o['e']: continue
        d,pt=near(q,osa(i)); 
        if d.min()<(1.2 if 'kapseli' in o['id'] or 'poikittainen' in o['id'] or o['id'][0]=='Z' else .9): c.append([float((d<1).mean()),P[i]['id'],P[i]['n'],*pt[d.argmin()].round().astype(int).tolist()])
    c.sort(reverse=True); o['c']=[z[1:2]+z[3:] for z in c[:18]]; o['cn']=[z[2] for z in c]
    if o['e']=='R': print(o['id'],'|',o['n'],'|',len(o['f']),'|',', '.join(o['cn']))
json.dump(OUT,open('kasi_osat.json','w'),ensure_ascii=False)
# light on the parts that used to lie under the capsule: worked out again without the capsule (alone, and among the bones)
def valot(OUT):
    for o in OUT:
        if o['id'][0]=='Z' or 'kapseli' in o['id']: continue
        v,fa=RAW[o['old']]; v=np.array(v,float); F=np.array(fa)[o['f']]; ix,inv=np.unique(F,return_inverse=True); q=v[ix]; ff=inv.reshape(-1,3)
        u,w=np.unique(np.round(q,2),axis=0,return_inverse=True); w=w.reshape(-1); m=trimesh.Trimesh(u,w[ff],process=False); N=np.nan_to_num(np.array(igl.per_vertex_normals(Fl(u),I64(w[ff]))))
        nb=trimesh.util.concatenate([osa(next(i for i,p in enumerate(P) if p['id']==c[0])) for c in o['c']]+[m]); a,b=ao(u,N,m,nb); o['ao']=[ix.tolist(),np.asarray(a)[w].tolist(),np.asarray(b)[w].tolist()]
        if o['e']=='L' and o['id'].startswith('ranne'): print(o['id'],np.mean(a).round(),np.mean(b).round())
valot(OUT); json.dump(OUT,open('kasi_osat.json','w'),ensure_ascii=False)
