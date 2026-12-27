# nerve and artery tracing table -> uusi/data/hermotus.json   (part NAMES; the app resolves the side)
import json,re
T='/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/'
P=json.load(open(T+'j/data/osat.json'))['parts']; MT={k:v for k,v in json.load(open(T+'j/data/lihastiedot.json')).items() if k!='_src'}
NM={}
for p in P: NM.setdefault(p['n'],p)
J='Selkäydinhermojen juuret'; HP='Hartiapunos'; LP='Lanne-ristipunos'; VH='Hartiapunoksen vartalohaarat'
# parent of every nerve part, towards the spinal cord
UP={J:'Selkäydin','Ratsuhäntä':'Selkäydin',HP:J,LP:'Ratsuhäntä',VH:HP,'Kylkivälihermot':J,'Nivusseudun hermot':LP,'Pakarahermot':LP,'Häpyhermo':LP,'Reisihermo':LP,'Peittyneen aukon hermo':LP,'Iskiashermo':LP,'Reiden ulompi ihohermo':LP,
 'Säärihermo':'Iskiashermo','Yhteinen pohjehermo':'Iskiashermo','Pinnallinen pohjehermo':'Yhteinen pohjehermo','Syvä pohjehermo':'Yhteinen pohjehermo','Jalkapohjan hermot':'Säärihermo','Safeenushermo':'Reisihermo','Pohkeen ihohermo':'Säärihermo'}
for n in ['Kyynärhermo','Keskihermo','Värttinähermo','Lihas-ihohermo','Kainalohermo','Käsivarren sisemmät ihohermot']: UP[n]=HP
def ch(n):
    o=[n]
    while o[-1] in UP: o.append(UP[o[-1]])
    return o
OHUT='Mallissa hartiapunoksen ohuet haarat vartalon lihaksiin ovat yhtenä osana, joten juuri tämän lihaksen haara ei erotu.'
def ei(x): return f'{x} puuttuu mallista, joten sen kulkua ei voi näyttää.'
# rule = (regex on our innervation text, target parts, note)
R=[(r'^Pääosin kiertäjähermo',['Kiertäjähermo'],'Mallissa on kiertäjähermon runko, mutta ei sen haaroja suulakeen. '+ei('Alaleukahermo')),
 (r'^Kieli-nieluhermo',['Kiertäjähermo'],'Mallissa on kiertäjähermon runko, mutta ei sen haaroja nieluun. '+ei('Kieli-nieluhermo')),
 (r'^Kiertäjähermon haarat',['Kiertäjähermo'],'Mallissa on kiertäjähermon runko, mutta ei sen haaroja kurkunpäähän.'),
 (r'^Kiertäjähermo',['Kiertäjähermo'],'Mallissa on kiertäjähermon runko, mutta ei sen haaroja nieluun.'),
 (r'Silmän liikehermo.*telahermo',['Silmän liikehermo','Telahermo'],ei('Silmän loitontajahermo')),(r'^Silmän liikehermo',['Silmän liikehermo'],0),
 (r'Kasvohermo',['Kasvohermo ohimoluussa'],'Mallissa on vain kasvohermon ohimoluussa kulkeva osa. Haarat kasvojen lihaksiin puuttuvat mallista.'),
 (r'^Alaleukahermon',[],ei('Alaleukahermo')),(r'Kielen liikehermo \(XII\)',[],ei('Kielen liikehermo')),
 (r'Ylin kaulahermo',[],ei('Tämä haara')),(r'Kaulasilmukka',[],ei('Kaulasilmukka')),
 (r'^Lisähermo',[J],ei('Lisähermo')+' Mallissa näkyvät vain selkäydinhermojen juuret, joista asentotunto kulkee.'),
 (r'^Palleahermo',[J],ei('Palleahermo')+' Mallissa näkyvät vain juuret, joista se lähtee.'),
 (r'^Takaraivonalushermo|^Niskahermo|^Kaulahermojen|^Selkäydinhermojen taka|^Lannehermojen|^Rintahermojen takahaarat|^Ylimmän kaulahermon',[J],'Mallissa näkyvät vain selkäydinhermojen juuret. Ohut haara lihakseen puuttuu.'),
 (r'^Kaulahermot \(C3–C4\) ja lapaluun',[J,VH],OHUT),
 (r'^Rinta-selkähermo',[HP],ei('Rinta-selkähermo')+' Mallissa näkyy hartiapunos, josta se lähtee.'),
 (r'^Lapaluun|lavanalushermo|^Pitkä rintahermo|^Solislihaksen|rintalihashermo',[VH],OHUT),
 (r'^Kainalohermo',['Kainalohermo'],0),(r'^Lihas-ihohermo.*värttinähermo',['Lihas-ihohermo','Värttinähermo'],0),(r'^Lihas-ihohermo',['Lihas-ihohermo'],0),
 (r'^Värttinähermo',['Värttinähermo'],0),(r'^Keskihermo.*ja kyynärhermo',['Keskihermo','Kyynärhermo'],0),(r'^Keskihermo',['Keskihermo'],0),(r'^Kyynärhermo',['Kyynärhermo'],0),
 (r'^Iskiashermon säärihermo',['Iskiashermo'],0),(r'^Iskiashermon yhteinen',['Iskiashermo','Yhteinen pohjehermo'],0),
 (r'jalkapohjahermo',['Jalkapohjan hermot'],0),(r'^Säärihermo',['Säärihermo'],0),(r'^Syvä pohjehermo',['Syvä pohjehermo'],0),(r'^Pinnallinen pohjehermo',['Pinnallinen pohjehermo'],0),
 (r'^Reisihermo, joskus',['Reisihermo','Peittyneen aukon hermo'],0),(r'^Reisihermo',['Reisihermo'],0),(r'^Peittyneen aukon hermo.*iskias',['Peittyneen aukon hermo','Iskiashermo'],0),(r'^Peittyneen aukon hermo',['Peittyneen aukon hermo'],0),
 (r'pakarahermo',['Pakarahermot'],0),(r'^Sisemmän peittäjä|^Nelikulmaisen reisi|^Päärynälihaksen',[LP],'Mallissa tämä lyhyt haara on osa lanne-ristipunosta.'),
 (r'^Lannepunoksen haarat',[LP],'Mallissa näkyy lanne-ristipunos. Lyhyet haarat lihakseen eivät erotu.'),(r'^Ristihermot',[LP],'Mallissa näkyy lanne-ristipunos. Ohut haara lihakseen ei erotu.'),
 (r'häpyhermo',['Häpyhermo'],0),(r'^Häpyhermo',['Häpyhermo'],0),
 (r'nivusseudun hermot',['Kylkivälihermot','Nivusseudun hermot'],0),(r'^Rinta- ja lannehermojen',[J,LP],'Ohuet haarat lihakseen eivät erotu mallissa.'),
 (r'^Kylkiluunalushermo',['Kylkivälihermot'],'Mallissa alin rintahermo kuuluu kylkivälihermoihin.'),(r'^Kylkivälihermot|^Rintahermojen etuhaarat',['Kylkivälihermot'],0)]
L={};miss=[]
for n,v in MT.items():
    h=v['hermo']
    for r,t,e in R:
        if re.search(r,h): L[n]=[t,e or '']; break
    else: miss.append((n,h))
print('ilman saantoa',miss)
for t,_ in L.values():
    for x in t: assert x in NM,x
for a,b in UP.items(): assert a in NM and b in NM,(a,b)
# arteries. s: z = text carried by the Z-Anatomy file (Wikipedia/Gray based), p = StatPearls (read as search extracts), a = the atlas's own part text
KH='Kainalovaltimon rinta- ja lapahaarat'; OK='Olkaluuta kiertävät valtimot'; SO='Syvä olkavarsivaltimo'; KK='Kilpi-kaulavaltimorunko haaroineen'; LV='Kyynärvarren luuvälivaltimot'; KV='Käden valtimot ja kämmenkaaret'; SR='Syvä reisivaltimo haaroineen'; PA='Peittyneen aukon valtimo'; AP='Alempi pakaravaltimo'; YP='Ylempi pakaravaltimo'; SL='Sisempi lonkkavaltimo haaroineen'; JV='Jalkaterän valtimot'; UK='Ulompi kaulavaltimo'; VP='Vatsanpeitteiden valtimot'
EK='Mallissa näkyy ulompi kaulavaltimo. Siitä lähtevä haara tähän lihakseen puuttuu tai ei erotu.'
A=[('Hauislihas',['Olkavarsivaltimo'],0,'z'),('Olkalihas$',['Olkavarsivaltimo'],0,'z'),('Hartialihas',[OK,KH,SO],0,'z'),('Kolmipäinen olkalihas, pitkä',[SO,OK],0,'z'),('Kolmipäinen olkalihas',[SO],0,'z'),('Kyynärlihas',[SO],0,'z'),
 ('Iso liereälihas',[OK],0,'zp'),('Pieni liereälihas',[OK,KH],0,'zp'),('(Ylempi|Alempi) lapalihas',[KK],0,'zp'),('Lavanaluslihas',[KH],0,'p'),('Leveä selkälihas',[KH],0,'zp'),('Etummainen sahalihas',[KH],0,'zp'),('Iso rintalihas',[KH],0,'z'),
 ('(Pieni|Iso) suunnikaslihas|Lapaluun kohottaja',[KK],0,'z'),('Epäkäslihas',[KK],0,'z'),
 ('Olka-värttinäluulihas',['Värttinävaltimo'],0,'zp'),('Uloskiertäjälihas',['Värttinävaltimo',LV],0,'zp'),('Liereä sisäänkiertäjä',['Olkavarsivaltimo','Värttinävaltimo','Kyynärvaltimo'],0,'p'),('Ranteen värttinäluunpuoleinen koukistaja|Ranteen kyynärluunpuoleinen koukistaja',['Kyynärvaltimo'],0,'zp'),
 ('Sormien ojentaja|Pikkusormen ojentaja|Etusormen ojentaja|Ranteen kyynärluunpuoleinen ojentaja|Peukalon pitkä loitontaja|Peukalon lyhyt ojentaja',[LV],0,'zp'),('Peukalon pitkä ojentaja|Nelikulmainen sisäänkiertäjä',[LV],0,'z'),
 ('Peukalon lyhyt koukistaja|Peukalon lyhyt loitontaja|Peukalon vasta-asettaja|Käden käämilihakset|Kämmenenpuoleiset luuvälilihakset',[KV],0,'z'),
 ('Iso pakaralihas',[AP,YP],0,'p'),('Keskimmäinen pakaralihas|Pieni pakaralihas|Leveän peitinkalvon jännittäjä',[YP],0,'zp'),('Ylempi kaksoislihas|Alempi kaksoislihas|Päärynälihas|Sisempi peittäjälihas|Nelikulmainen reisilihas',[AP],0,'zp'),
 ('Iso lähentäjälihas',[PA,SR],0,'zp'),('Pitkä lähentäjälihas|Lyhyt lähentäjälihas|Pienin lähentäjälihas|Hoikkalihas|Ulompi peittäjälihas|Harjannelihas',[PA],0,'zp'),
 ('Suoliluulihas|Iso lannelihas|Nelikulmainen lannelihas',[SL],0,'zp'),('(Suora|Ulompi|Keskimmäinen) reisilihas',[SR],0,'p'),('Sisempi reisilihas',[SR,'Reisivaltimo'],0,'p'),('Räätälinlihas',['Reisivaltimo'],0,'p'),
 ('Kaksipäinen reisilihas, pitkä|Puolijänteinen|Puolikalvoinen',[SR,AP],0,'zp'),('Kaksoiskantalihas|Hoikka kantalihas|Polvitaivelihas',['Polvitaivevaltimo'],0,'zp'),('Leveä kantalihas',['Takimmainen säärivaltimo','Polvitaivevaltimo','Pohjevaltimo'],0,'zp'),
 ('Etummainen säärilihas|Isovarpaan pitkä ojentaja|Varpaiden pitkä ojentaja|Kolmas pohjeluulihas',['Etummainen säärivaltimo'],0,'p'),('(Pitkä|Lyhyt) pohjeluulihas',['Pohjevaltimo','Etummainen säärivaltimo'],0,'p'),('Takimmainen säärilihas|Varpaiden pitkä koukistaja',['Takimmainen säärivaltimo'],0,'zp'),('Isovarpaan pitkä koukistaja',['Pohjevaltimo','Takimmainen säärivaltimo'],0,'p'),
 ('(Varpaiden|Isovarpaan) lyhyt ojentaja|Isovarpaan loitontaja|Varpaiden lyhyt koukistaja',[JV],0,'z'),
 ('Suora vatsalihas|Pyramidilihas',[VP],0,'z'),('Ulompi vino vatsalihas',['Kylkivälivaltimot'],0,'z'),('.* kylkivälilihakset',['Kylkivälivaltimot'],0,'z'),('Pallea$',['Palleavaltimo','Sisempi rintavaltimo'],0,'z'),
 ('Päännyökkääjälihas|Ohimolihas|Puremalihas|Poskilihas|Puikkolisäke-kieliluulihas|Leuka-kieliluulihas|Alaleuka-kieliluulihas|Suupielen alasvetäjä|Takaraivolihas',[UK],EK,'z'),
 ('Silmän liikuttajalihakset|Yläluomen kohottaja|Otsalihas',['Silmävaltimo'],0,'z')]
AL={}
for n in MT:
    for r,t,e,s in A:
        if re.match('(?:'+r+')',n) and not (r.startswith('(Suora') and 0): AL[n]=[t,e or '',s]; break
for r,*_ in A: assert any(AL.get(n) and re.match('(?:'+r+')',n) for n in MT),r
AU={'Aortan kaari':'Nouseva aortta','Rinta-aortta':'Aortan kaari','Vatsa-aortta':'Rinta-aortta','Olkavarren ja pään valtimorunko':'Aortan kaari','Solisvaltimo':'*','Yhteinen kaulavaltimo':'*',UK:'Yhteinen kaulavaltimo','Sisempi kaulavaltimo':'Yhteinen kaulavaltimo','Silmävaltimo':'Sisempi kaulavaltimo',
 'Kainalovaltimo':'Solisvaltimo',KK:'Solisvaltimo','Sisempi rintavaltimo':'Solisvaltimo',KH:'Kainalovaltimo',OK:'Kainalovaltimo','Olkavarsivaltimo':'Kainalovaltimo',SO:'Olkavarsivaltimo','Värttinävaltimo':'Olkavarsivaltimo','Kyynärvaltimo':'Olkavarsivaltimo',LV:'Kyynärvaltimo',KV:'Kyynärvaltimo',
 'Kylkivälivaltimot':'Rinta-aortta','Palleavaltimo':'Vatsa-aortta','Yhteinen lonkkavaltimo':'Vatsa-aortta','Ulompi lonkkavaltimo':'Yhteinen lonkkavaltimo',SL:'Yhteinen lonkkavaltimo',AP:SL,YP:SL,PA:SL,VP:'Ulompi lonkkavaltimo','Reisivaltimo':'Ulompi lonkkavaltimo',SR:'Reisivaltimo','Polvitaivevaltimo':'Reisivaltimo','Etummainen säärivaltimo':'Polvitaivevaltimo','Takimmainen säärivaltimo':'Polvitaivevaltimo','Pohjevaltimo':'Takimmainen säärivaltimo',JV:'Takimmainen säärivaltimo'}
for a,b in AU.items(): assert a in NM and (b=='*' or b in NM),(a,b)
for t,*_ in AL.values():
    for x in t: assert x in AU,x
print('hermo: lihaksia',len(L),'polku koko matkalta ilman huomautusta',sum(not e for t,e in L.values()),'ei osaa',sum(not t for t,e in L.values()),'| valtimo',len(AL),'/',len(MT))
for n in MT:
    if n in AL: pass
print([n for n in MT if n not in AL])
print({n:AL[n][0] for n in ['Olkalihas','Suora reisilihas','Ulompi reisilihas','Sisempi reisilihas','Lyhyt lähentäjälihas']})
json.dump(dict(h=L,hy=UP,v=AL,vy=AU),open(T+'uusi/data/hermotus.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
import base64,gzip,struct,os
H=json.load(open(T+'uusi/data/hermotus.json',encoding='utf8')); b=gzip.decompress(base64.b64decode(json.load(open(T+'uusi/data/kiinnitykset.muoto.json'))['data'])); n=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+n])
a={}; l={}
for bone,k,ms,*_ in h['a']:
    l[bone]=l.get(bone,0)+1
    for m in ms: a.setdefault(m,[0,0])['ak'.index(k)]+=1
H['a']=a; H['b']=l; json.dump(H,open(T+'uusi/data/hermotus.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print(len(a),len(l),os.path.getsize(T+'uusi/data/hermotus.json'), h['a'][0])
