import json,pickle,numpy as np,os,re
D='/tmp/claude-0/s/453578437598/scratchpad/'
parts,info=pickle.load(open(D+'parts.pkl','rb'));V={p[0]:np.array(p[1]) for p in parts}
NB='https://www.ncbi.nlm.nih.gov/books/';PM='https://pubmed.ncbi.nlm.nih.gov/'
S={
'drakos':("Drakos 2010, NBA-vammat 17 vuoden ajalta","https://pmc.ncbi.nlm.nih.gov/articles/PMC3445097"),
'difiori':('Herzog 2019, nilkan nyrjähdykset NBA:ssa','https://pubmed.ncbi.nlm.nih.gov/31389712/'),
'ncaab':("Morris 2021, miesten yliopistokoripallon vammat (NCAA)",PM+"34280288/"),
'kak':("Kakouris 2021, juoksuvammojen systemaattinen katsaus",PM+"33862272"),
'fivb':("Bere 2015, FIVB:n lentopallovammojen seuranta","https://pmc.ncbi.nlm.nih.gov/articles/PMC4552924"),
'uefa':('Ekstrand 2011, lihasvammat jalkapallon ammattilaisilla','https://pubmed.ncbi.nlm.nih.gov/21335353/'),
'uefah':("Ekstrand 2023, takareisivammat UEFA:n seuratutkimuksessa","https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9985757/"),
'uefaw':("Hallén 2024, UEFA:n naisten seuratutkimus",PM+"38182274/"),
'flo':("Pasanen 2018, nuorten salibandyliigan äkilliset vammat",PM+"28716691"),
'nhl':('Boltz 2021, miesten yliopistojääkiekon vammat (NCAA)','https://pubmed.ncbi.nlm.nih.gov/34280280/'),
'swiss':("Ornon 2020, ammattijääkiekon vammat seitsemän vuoden ajalta","https://pmc.ncbi.nlm.nih.gov/articles/PMC7647969/"),
'fis':('Flørenes 2009, alppihiihdon maailmancupin vammat','https://pubmed.ncbi.nlm.nih.gov/19945979/'),
'fis2':('Bere 2011, eturistisidevammaan johtavat tapahtumat alppihiihdossa','https://pubmed.ncbi.nlm.nih.gov/22067283/'),
'bere':('Bere 2011, eturistisidevammojen mekanismit alppihiihdossa','https://pubmed.ncbi.nlm.nih.gov/21515807/'),
'rg':('Montalvan 2024, Ranskan avointen vammat 2011–2022','https://pmc.ncbi.nlm.nih.gov/articles/PMC11015763/'),
'tenup':('Chung 2017, yläraajavammat tennispelaajilla, katsaus','https://pmc.ncbi.nlm.nih.gov/articles/PMC5125509/'),
'wl':('Tung 2024, painonnoston ja voimanoston vammat, päivitetty katsaus','https://pmc.ncbi.nlm.nih.gov/articles/PMC11624822/'),
'aasa':("Aasa 2017, painonnoston ja voimanoston vammat",PM+"27707741/"),
'pl':('Strömbäck 2018, voimanoston vammat','https://pmc.ncbi.nlm.nih.gov/articles/PMC5954586/'),
'swm':('Boltz 2021, miesten yliopistouinnin vammat 2014–2019 (NCAA)','https://pubmed.ncbi.nlm.nih.gov/34280272/'),
'sww':('Chandran 2021, naisten yliopistouinnin vammat 2014–2019 (NCAA)','https://pubmed.ncbi.nlm.nih.gov/34280282/'),
'sein':("Sein 2010, huippu-uimarien olkapääkipu",PM+"18463295/"),
'gym':('Marshall 2007, naisten yliopistovoimistelun vammat 1988–2004 (NCAA)','https://pubmed.ncbi.nlm.nih.gov/17710171/'),
'gym2':('Kerr 2015, naisten yliopistovoimistelun vammat 2009–2014 (NCAA)','https://pubmed.ncbi.nlm.nih.gov/26196702/'),
'vbw':('Chandran 2021, naisten yliopistolentopallon vammat (NCAA)','https://pubmed.ncbi.nlm.nih.gov/34280268/'),
'lian':("Lian 2005, hyppääjän polven yleisyys huippu-urheilijoilla",PM+"15722279/"),
'breda':('Breda 2021, jännekuormitusharjoittelu hyppääjän polvessa','https://pubmed.ncbi.nlm.nih.gov/33219115/'),
'yeh':('Yeh 2012, kierukkavammat NBA:ssa','https://pubmed.ncbi.nlm.nih.gov/22130472/'),
'tern':('Heder Ternell 2025, naisammattilaisten eturistisidevammat koripallossa','https://pubmed.ncbi.nlm.nih.gov/40189839/'),
'grin':("Grindem 2016, urheiluun paluu eturistisideleikkauksen jälkeen","https://pmc.ncbi.nlm.nih.gov/articles/PMC4912389"),
'mri':("Ekstrand 2012, takareisivammojen magneettikuvat ja pelipaluu",PM+"22144005/"),
'afl':('Pietsch 2024, etureiden revähdykset australialaisessa jalkapallossa','https://pubmed.ncbi.nlm.nih.gov/37994173/'),
'lemme':('Lemme 2018, akillesjänteen repeämät Yhdysvalloissa','https://pmc.ncbi.nlm.nih.gov/articles/PMC6259075/'),
'zell':('Zellers 2016, pelipaluu akillesjänteen repeämän jälkeen','https://pubmed.ncbi.nlm.nih.gov/27259751/'),
'khan':("Khan 2018, alaraajan rasitusvammat koripalloammattilaisilla","https://pmc.ncbi.nlm.nih.gov/articles/PMC5857731/"),
'conc':('Patel 2019, aivotärähdykset NBA:ssa 1999–2018','https://pubmed.ncbi.nlm.nih.gov/31276004/'),
'ams':("Patricios 2023, urheilun aivotärähdysten konsensuslausuma",PM+"37316210/"),
'mcm':("McMaster 2023, aivotärähdyslausuman tiivistelmä","https://healthsci.mcmaster.ca/?p=13489"),
'pot':("Potilaan Lääkärilehti 2017, tenniskyynärpää","https://www.potilaanlaakarilehti.fi/site/assets/files/0/24/08/783/sll402017-2235.pdf"),
'itbr':("Sanchez-Alvarado 2024, suoliluu-säärisiteen kiputilan hoito juoksijoilla","https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11377285/"),
'rad':("Radiopaedia, iliotibial band syndrome","https://radiopaedia.org/articles/iliotibial-band-syndrome"),
'jukola':("Jukola, nilkan nyrjähdyksen ohjeet","https://jukola.com/wp-content/uploads/sites/27/2025/06/nilkannyrjahdys_ohjeet.pdf"),
'aafpp':("AAFP 2019, plantar fasciitis","https://www.aafp.org/pubs/afp/issues/2019/0615/p744.html"),
'aapmr':("AAPM&R, lumbar strain","https://now.aapmr.org/lumbar-strain/"),
'back':("StatPearls, mechanical back strain","https://www.statpearls.com/articlelibrary/viewarticle/24813/"),
'nhlsh':("Benvegnu 2024, olkapään sijoiltaanmenon hoito NHL:ssä","https://pmc.ncbi.nlm.nih.gov/articles/PMC11639009/"),
'mtss':("StatPearls, medial tibial stress syndrome",PM+"30860714/"),
'fing':("StatPearls, finger dislocation",NB+"NBK551508/"),
'merckf':("MSD Manual, finger dislocations","https://www.msdmanuals.com/professional/injuries-poisoning/dislocations/finger-dislocations"),
'mal':("StatPearls, mallet finger injuries","https://statpearls.com/kb/viewarticle/24690"),
}
for k,n,b in[('pfp','patellofemoral syndrome','NBK557657'),('acl','anterior cruciate ligament injury','NBK499848'),('mcl','medial collateral ligament injury','NBK431095'),('men','knee meniscal tears','NBK431067'),('add','adductor strain','NBK493166'),('at','Achilles tendinopathy','NBK538149'),('atr','Achilles tendon rupture','NBK430844'),('pat','patellar tendinopathy','NBK532969'),('pf','plantar fasciitis','NBK431073'),('sho','anterior shoulder dislocation','NBK459125'),('ac','acromioclavicular joint injury','NBK493188'),('lat','lateral epicondylitis','NBK431092'),('str','stress reaction and fractures','NBK507835'),('rc','rotator cuff tendonitis','NBK532270')]: S[k]=("StatPearls, "+n,NB+b+"/")
for k,n,u in[('ham','hamstring strain','https://www.statpearls.com/point-of-care/22513')]:S[k]=("StatPearls, "+n,u)
S.update({k:(l,PM+str(i)+'/') for k,l,i in[
('lem','Lempke 2021, naisten yliopistokoripallon vammat 2014–2019 (NCAA)',34280270),('benn','Bennell 1996, kilpayleisurheilijoiden rasitusmurtumat',8775123),('gym3','Chandran 2021, naisten yliopistovoimistelun vammat 2014–2019 (NCAA)',34280287),
('lund','Lundblad 2019, polven sisemmän sivusiteen vammat jalkapallossa',30949749),('wald','Waldén 2013, nilkkavammat miesten huippujalkapallossa',23813486),
('wern','Werner 2009, lonkan ja nivusen vammat miesten huippujalkapallossa',19945984),('silb','Silbernagel 2011, akillesjänteen kiputilan viiden vuoden seuranta',21084657),
('ikon','Ikonen 2022, tenniskyynärpään kulku ilman hoitoa',34874323),('peng','Pengel 2003, äkillisen alaselkäkivun ennuste',12907487),
('putu','Putukian 2023, toipuminen urheilun aivotärähdyksestä',37316183),('shoi','StatPearls, anterior shoulder instability',30855822)]});S.update({k:('Terveyskirjasto, '+n,'https://www.terveyskirjasto.fi/'+i) for k,(i,n) in {'tnil': ('dlk01052', 'nilkan nyrjähdys'), 'tpol': ('dlk00772', 'polvivammat'), 'tpk': ('dlk00797', 'polvikipu'), 'taki': ('dlk00901', 'akillesjänteen kipeytyminen'), 'tjan': ('dlk00270', 'jännevammat'), 'tlih': ('dlk00295', 'lihasrevähdys'), 'tpen': ('dlk00317', 'rasitusperäinen lihasaitio-oireyhtymä'), 'tkan': ('dlk01098', 'kantapääkipu'), 'tras': ('dlk00771', 'rasitusmurtuma'), 'tyla': ('dlk00349', 'yläraajan vammat'), 'tolk': ('dlk00651', 'olkapään sijoiltaanmeno'), 'tkie': ('dlk01041', 'kiertäjäkalvosinoireyhtymä'), 'tten': ('dlk00335', 'tenniskyynärpää'), 'tsel': ('khp00002', 'alaselkäkipu'), 'taiv': ('dlk00641', 'aivotärähdys ja pään vammat')}.items()});S['kh']=('Käypä hoito, alaselkäkipu (Current Care Guideline)','https://www.kaypahoito.fi/ccs00106');S['str3']=('StatPearls, stress fractures',NB+'NBK554538/');S['ebm']=('EBMG, lateral and medial epicondylitis','https://evidence.unboundmedicine.com/evidence/view/EBMG/452474/all/images/')
def src(ks): return [dict(t=S[k][0],u=S[k][1]) for k in ks]
lajit=[]
def L(i,n,t,*k): lajit.append(dict(id=i,n=n,t=t,src=src(k)))
L('koripallo','Koripallo',"NBA:n 17 kauden aineistossa yleisin yksittäinen vamma oli nilkan ulkosivun nyrjähdys, 13,2 % kaikista vammoista. Seuraavina olivat polvilumpion alueen kiputila 11,9 % ja alaselän venähdys 7,9 %. Miesten yliopistokoripallossa kehon alueista eniten vammoja oli nilkassa, 22,2 %. Naisten yliopistokoripallossa yleisimmät yksittäiset vammat olivat nilkan nyrjähdys 14,3 %, aivotärähdys 7,5 % ja eturistisiteen repeämä 2,5 %.",'drakos','ncaab','lem')
L('jalkapallo','Jalkapallo',"Miesten eurooppalaisissa huippuseuroissa takareisivammat olivat keskimäärin 19 % kaikista vammoista, ja viime kausina osuus on noussut 24 prosenttiin. Naisten huippuseuroissa takareisivammoja oli 12 % ja etureisivammoja 11 %. Eniten poissaolopäiviä naisilla aiheuttivat eturistisidevammat.",'uefah','uefaw')
L('juoksu','Juoksu',"Juoksuvammat painottuvat polveen, nilkkaan ja sääreen. Systemaattisessa katsauksessa uusista vammoista yleisimpiä olivat akillesjänteen kiputila 10,3 %, säären sisäreunan rasituskipu 9,4 % ja polvilumpion alueen kipu 6,3 %.",'kak')
L('lentopallo','Lentopallo',"Kansainvälisissä turnauksissa eniten vammoja oli nilkassa, 25,9 %. Polven osuus oli 15,2 %, sormien ja peukalon 10,7 % ja alaselän 8,9 %. Luvut kertovat kehon alueen kaikista vammoista, eivät yhdestä diagnoosista.",'fivb')
L('salibandy','Salibandy',"Suomalaisessa nuorten liigan kolmen vuoden seurannassa äkillisistä vammoista 37 % oli nilkassa, 18 % polvessa ja 14 % reidessä. Peleissä vammoja sattui 26,87 tuhatta pelituntia kohti ja joukkueharjoituksissa 1,25 tuhatta tuntia kohti.",'flo')
L('jaakiekko','Jääkiekko',"Miesten yliopistojääkiekossa yleisimmät yksittäiset vammat olivat aivotärähdys 9,6 %, olkalisäke-solisluunivelen vamma 7,3 % ja polven sisemmän sivusiteen repeämä 3,7 %. Peleissä vammoja sattui noin 6,5 kertaa niin usein kuin harjoituksissa.",'nhl')
L('alppihiihto','Alppihiihto',"Maailmancupissa kausina 2006–2008 polvi oli yleisin vamma-alue, 36 % kaikista äkillisistä vammoista. Polvivammoja oli 68, ja niistä 37 oli vakavia. Vammojen määrä kasvoi vauhdin mukana: syöksyssä niitä sattui 17,2 ja pujottelussa 4,9 tuhatta laskua kohti.",'fis')
L('tennis','Tennis',"Ranskan avoimissa vuosina 2011–2022 kirjattiin 750 vammaa. Yleisimmät alueet olivat reisi 12,3 %, olkapää 11,9 % ja polvi 10,4 %. Alaselän osuus oli 9,3 %.",'rg')
L('voimailu','Voimanosto ja painonnosto',"Painonnostossa vammoja sattuu 2,4–3,3 ja voimanostossa 1,0–4,4 tuhatta harjoitustuntia kohti. Painonnostossa tavallisimmat alueet ovat polvi, alaselkä, olkapää ja käsi, voimanostossa alaselkä ja lantio, olkapää sekä kyynärpää.",'wl','aasa')
L('uinti','Uinti',"Yliopistouimareilla olkapään osuus kaikista vammoista oli miehillä 27,0 % ja naisilla 33,0 %. Rasitusvammojen osuus oli miehillä 42,6 % ja naisilla 51,3 %.",'swm','sww')
L('voimistelu','Voimistelu',"Naisten yliopistovoimistelussa kausina 2014–2019 yleisin yksittäinen vamma oli aivotärähdys, 8,4 %. Kausina 2009–2014 nilkan osuus kaikista vammoista oli 17,9 %, ja vammoja sattui 9,22 tuhatta harjoitus- tai kilpailukertaa kohti. Kausina 1988–2004 polven sisäisiä vaurioita sattui kilpailuissa lähes kuusi kertaa niin usein kuin harjoituksissa.",'gym3','gym2','gym')
vam=[]
R='#d6282b';O='#f08a24';Y='#f2c230'
def W(id,n,la,t,oire,hoito,laj,show,hot,marks,cam,clin,pose={}):
    ks=[]
    for _,_,_,k,*a in laj:
        if k not in ks: ks.append(k)
    for k in clin:
        if k not in ks: ks.append(k)
    lj=[]
    for i,tx,sh,k,*a in laj:
        e=dict(id=i,t=tx,share=sh,src=ks.index(k))
        if a:e['alue']=True
        lj.append(e)
    m=[]
    for part,p,r,c,k,b in marks:
        v=V[part];d=np.linalg.norm(v-np.array(p,float),axis=1);j=d.argmin();print(id,part,p,v[j].round(),round(d[j]));assert d[j]<20
        m.append(dict(p=[int(x) for x in v[j].round()],r=r,c=c,k=k,b=b))
    vam.append(dict(id=id,n=n,la=la,t=t,oire=oire,hoito=hoito,laj=lj,show=list(dict.fromkeys(show+hot)),hot=hot,marks=m,cam=cam,pose=pose,src=src(ks)))
F,T,FI,PA='FMA24475','FMA24478','FMA24481','FMA24487'
ACL,PCL,MCL,LCL,MM,LM,PT='Z7d91c','Z660ed','Z167d1','Z33051','Z13d71','Zf62f8','Zad4a2'
knee=[F,T,FI,PA,ACL,PCL,MCL,LCL,MM,LM,PT]
foot=['FMA24483','FMA24498','FMA24501','FMA24529','FMA24522','FMA24524','FMA24526','FMA24508','FMA24510','FMA24512','FMA24514','FMA24516']
sh=['FMA13323','FMA13396','FMA23131']
arm=['FMA23131','FMA23465','FMA23468']
quad=['FMA38929','FMA38931','FMA38933','FMA38935']
ca=['FMA45958','FMA45961','FMA22559','FMA264844']
W('nilkan_nyrjahdys','Nilkan ulkosivun nyrjähdys','Distorsio tali lateralis, lateral ankle sprain',
"Jalkaterä kääntyy äkisti sisäänpäin, ja nilkan ulkosivun nivelsiteet venyvät tai repeävät. Useimmin vaurioituu telaluun ja pohjeluun etummainen side, joka on ulkositeistä heikoin. Tyypillinen tilanne on alastulo hypystä toisen pelaajan jalan päälle.",
"Kipu, turvotus ja mustelma nilkan ulkosivulla. Varaaminen voi tuntua kivuliaalta ja nilkka epävakaalta.",
"Lievä nyrjähdys paranee usein 1–2 viikossa, mutta hankalammasta toipuminen voi kestää jopa vuoden. NBA:ssa 56 % nyrjähdyksistä ei aiheuttanut yhtään poissaoloa otteluista. Tasapaino- ja voimaharjoittelu tukee toipumista.",
[('koripallo','13,2 % vammoista (NBA, 17 kautta). Naisten yliopistokoripallossa nilkan nyrjähdyksiä oli 14,3 % vammoista (NCAA, naiset, 2014–2019)',13.2,'drakos'),('lentopallo','Nilkan alueen kaikki vammat yhteensä 25,9 % (FIVB)',25.9,'fivb',1),('salibandy','Nilkan alueen kaikki vammat yhteensä 37 % äkillisistä vammoista (nuorten liiga)',37,'flo',1),('jalkapallo','Nilkan alueen kaikki vammat yhteensä 13 % (UEFA:n seurat, miehet). Niistä 51 % oli ulkosivun nyrjähdyksiä',13,'wald',1),('juoksu','Nilkan nyrjähdys 5,8 % uusista juoksuvammoista',5.8,'kak'),('voimistelu','Nilkan alueen kaikki vammat yhteensä 17,9 % (NCAA, naiset)',17.9,'gym2',1)],
[T,FI]+foot+['Ze3394','Z001a3'],['Z600a9'],[('Z600a9',[97,-70,50],13,R,'repeama',4),('Z600a9',[98,-45,35],9,O,'venytys',2)],[1,-0.55,0.1],['lem','difiori','tnil'])
W('hyppaajan_polvi','Hyppääjän polvi','Patellar tendinopathy, jumper’s knee',
"Polvilumpion jänne ärtyy toistuvista hypyistä, alastuloista ja suunnanmuutoksista. Kyse on pääosin jänteen rakenteen muutoksesta eikä varsinaisesta tulehduksesta. Kipukohta on yleensä polvilumpion alakärjessä.",
"Paikallinen kipu polvilumpion alakärjessä, etenkin hypyissä, kyykyssä ja portaissa.",
"Hoito perustuu kuormituksen säätelyyn ja asteittain kovenevaan jänneharjoitteluun. Yhdessä tutkimuksessa 43 % oli palannut aiemmalle tasolleen 24 viikon jänneharjoittelun jälkeen, joten toipuminen on usein hidasta.",
[('lentopallo','Oireita 44,6 %:lla huippupelaajista. Luku on esiintyvyys, ei osuus vammoista (Norja)',None,'lian'),('koripallo','Oireita 31,9 %:lla huippupelaajista. Luku on esiintyvyys, ei osuus vammoista (Norja)',None,'lian')],
[F,T,FI,PA,'Z90f64']+quad,[PT],[(PT,[82,-114,394],11,R,'tulehdus',3)],[0.25,-1,0],['pat','breda','tpk'],{'hFL':45,'kFL':60})
W('polvilumpion_kipu','Polvilumpion alueen kipu','Patellofemoral pain syndrome',
"Polvilumpion ja reisiluun välinen nivel kipeytyy, kun kuormitus ylittää kudosten sietokyvyn. Taustalla voi olla nopeasti lisätty harjoittelu tai lonkan ja reiden lihasten heikkous. Mikään yksittäinen rakenne ei välttämättä ole rikki.",
"Kipu polven etuosassa tai polvilumpion ympärillä, tyypillisesti kyykyssä, portaissa ja pitkään istuessa.",
"Lonkan ja polven lihasten yhdistetty voimaharjoittelu on ensisijainen hoito. Useimmat hyötyvät siitä, mutta oireet voivat kestää pitkään.",
[('koripallo','Polvilumpion alueen tulehduksellinen kiputila 11,9 % vammoista (NBA, 17 kautta)',11.9,'drakos'),('juoksu','6,3 % uusista juoksuvammoista',6.3,'kak')],
[F,T,FI,PT,'Z90f64']+quad,[PA],[(PA,[82,-116,417],20,O,'paine',2)],[0.3,-1,0.1],['pfp','tpk'],{'hFL':50,'kFL':70})
W('eturistiside','Eturistisiteen repeämä','Ruptura ligamenti cruciati anterioris, ACL tear',
"Polven sisällä kulkeva eturistiside repeää usein äkillisessä jarrutuksessa, suunnanmuutoksessa tai hypyn alastulossa. Polvi on silloin lähes suorana, kiertyy ja painuu sisäänpäin. Suoraa iskua polveen ei yleensä tarvita.",
"Napsahdus polvessa, nopeasti kehittyvä turvotus ja pettämisen tunne.",
"Hoito on kuntoutus joko leikkauksen kanssa tai ilman. Leikkauksen jälkeen uusintavamman riski pieneni 51 % jokaista kuukautta kohti, jonka urheiluun paluuta lykättiin yhdeksään kuukauteen asti.",
[('koripallo','2,5 % vammoista (NCAA, naiset, 2014–2019). Naisammattilaisten videoanalyysissa 44 % repeämistä syntyi ilman kontaktia',2.5,'lem'),('jalkapallo','Aiheutti naisten huippuseuroissa suurimman vammataakan. Osuutta kaikista vammoista ei kerrota tässä',None,'uefaw'),('salibandy','8 repeämää 144 äkillisestä vammasta, kaikki naispelaajilla (nuorten liiga)',None,'flo'),('alppihiihto','Polven kaikki vammat olivat yhteensä 36 % maailmancupin vammoista 2006–2008. Eturistisiteen omaa osuutta ei kerrota',None,'fis'),('voimistelu','Polven sisäisiä vaurioita sattui kilpailuissa lähes kuusi kertaa niin usein kuin harjoituksissa (NCAA, naiset). Mukana on muitakin kuin eturistisidevammoja',None,'gym')],
[F,T,FI,PCL,MCL,LCL,MM,LM],[ACL],[(ACL,[76,-68,414],9,R,'repeama',3)],[0.15,-1,0],['tern','fis2','bere','grin','acl','tpol'],{'hFL':50,'kFL':70})
W('sisempi_sivuside','Polven sisemmän sivusiteen repeämä','Ruptura ligamenti collateralis tibialis, MCL tear',
"Polvi vääntyy sisäänpäin, usein kun isku osuu polven ulkosivulle. Sisäsivulla kulkeva side venyy tai repeää osittain tai kokonaan. Samalla voi vaurioitua myös eturistiside tai kierukka.",
"Kipu ja arkuus polven sisäsivulla, joskus turvotusta ja epävakauden tunnetta.",
"Lievät ja keskivaikeat repeämät hoidetaan yleensä ilman leikkausta kuntoutuksella. Täydellinen repeämä voidaan hoitaa leikkauksella tai ilman, ja toipuminen kestää silloin pidempään.",
[('jaakiekko','3,7 % vammoista (NCAA, miehet)',3.7,'nhl'),('jalkapallo','3 % vammoista (UEFA:n seurat, miehet)',3,'lund')],
[F,T,FI,PA,ACL,PCL,MM,PT],[MCL],[(MCL,[32,-68,410],12,R,'repeama',4)],[-1,-0.45,0],['mcl','tpol'])
W('kierukka','Nivelkierukan repeämä','Ruptura menisci, meniscus tear',
"Kierukat ovat polven rustoisia iskunvaimentimia. Repeämä syntyy usein, kun koukistettu ja kuormitettu polvi kiertyy voimakkaasti. Iän myötä kierukka voi haurastua ja revetä ilman selvää vammaa.",
"Kipu nivelraon kohdalla ja vuorokauden aikana kehittyvä turvotus. Polvi voi lukkiutua, naksua tai pettää.",
"Alkuhoito on tavallisesti kuormituksen kevennys ja kuntoutus, ja osa repeämistä leikataan. NBA-pelaajat olivat poissa keskimäärin noin 41–44 päivää.",
[('koripallo','129 erillistä repeämää 21 NBA-kaudella: 59,7 % ulommassa ja 40,3 % sisemmässä kierukassa. Luvut eivät ole osuuksia kaikista vammoista',None,'yeh')],
[T,FI,ACL,PCL,MCL,LCL],[LM,MM],[(LM,[104,-72,411],9,R,'repeama',2),(MM,[42,-70,409],9,R,'repeama',2)],[0.25,-0.8,0.75],['men','tpol'])
W('takareisi','Takareiden revähdys','Hamstring strain',
"Takareiden lihassyitä repeää, kun lihas jarruttaa venyessään. Tyypillinen hetki on täysvauhtinen juoksu, jossa jalka heilahtaa eteen juuri ennen maahan osumista. Kaksipäisen reisilihaksen pitkä pää vaurioituu useimmin.",
"Äkillinen vihlaisu takareidessä, arkuus painettaessa ja kipu juostessa tai kumartuessa.",
"Jalkapalloilijoilla poissaolon mediaani oli yhdessä tutkimuksessa 13 päivää. Vamma uusiutuu herkästi, joten nopeus ja jarruttava voima palautetaan vähitellen.",
[('jalkapallo','Keskimäärin 19 % vammoista miesten huippuseuroissa, viime kausina 24 %. Naisilla 12 %',19,'uefah'),('koripallo','3,3 % vammoista (NBA, 17 kautta)',3.3,'drakos'),('salibandy','Reiden alueen kaikki vammat yhteensä 14 % äkillisistä vammoista (nuorten liiga)',14,'flo',1),('tennis','Reiden alueen kaikki vammat yhteensä 12,3 % (Ranskan avoimet)',12.3,'rg',1)],
['FMA16587',F,T,FI,'FMA22359','FMA22449','FMA45892'],['FMA45889'],[('FMA45889',[90,-28,640],20,R,'repeama',4)],[0.25,1,0],['uefaw','mri','ham','tlih'],{'hFL':50,'kFL':25})
W('etureisi','Nelipäisen reisilihaksen revähdys','Quadriceps strain, m. rectus femoris',
"Etureiden lihassyitä repeää voimakkaassa potkussa tai kiihdytyksessä. Alttein on suora reisilihas, koska se kulkee sekä lonkan että polven yli. Vamma syntyy, kun lihas jarruttaa samalla kun se venyy.",
"Äkillinen terävä kipu etureidessä. Suuremmassa repeämässä tulee turvotusta ja mustelma.",
"Paluu tapahtuu asteittain voiman ja liikkuvuuden palautuessa. Australialaisessa jalkapallossa poissaolo kesti keskimäärin noin 25 päivää, ja suoran reisilihaksen vamma parani muita hitaammin.",
[('jalkapallo','11 % vammoista naisten huippuseuroissa. Miehillä osuus on 19 % lihasvammoista, ei kaikista vammoista',11,'uefaw')],
['FMA16587',F,T,PA,PT,'FMA38931','FMA38933','FMA38935'],['FMA38929'],[('FMA38929',[102,-145,660],20,R,'repeama',4)],[0.25,-1,0],['uefa','afl','tlih'],{'hFL':-10,'kFL':60})
W('lahentaja','Lähentäjälihaksen revähdys','Adductor strain, groin strain',
"Reiden lähentäjälihas revähtää potkussa, luisteluliikkeessä tai nopeassa suunnanmuutoksessa. Useimmin vaurioituu pitkä lähentäjälihas läheltä häpyluun kiinnityskohtaa.",
"Kipu nivusessa tai reiden sisäsivulla. Kipu tuntuu, kun jalkoja puristetaan yhteen.",
"Lihasrevähdys paranee laajuudestaan riippuen yleensä 2–6 viikossa. Aiempi nivusvamma lisää uusiutumisen riskiä, joten lähentäjien voima palautetaan ennen paluuta.",
[('jalkapallo','23 % miesten lihasvammoista. Luku ei ole osuus kaikista vammoista. Lonkan ja nivusen vammat olivat yhteensä 12–16 % kauden vammoista, ja lähentäjät olivat niistä yleisin ryhmä',None,'uefa'),('jaakiekko','Yksi alaraajan tavallisimmista vammoista sveitsiläisessä ammattijoukkueessa. Tarkkaa osuutta ei löytynyt',None,'swiss')],
['FMA16587',F,'Za4dca','FMA22454','FMA22460','FMA43884','FMA22451'],['FMA22457'],[('FMA22457',[28,-138,780],16,R,'repeama',4)],[-0.2,-1,0],['wern','add','tlih'])
W('akilles_kipu','Akillesjänteen kiputila','Achilles tendinopathy',
"Akillesjänteen rakenne muuttuu ja kipeytyy toistuvassa kuormituksessa, johon jänne ei ehdi sopeutua. Kipukohta on usein 2–6 cm kantaluun kiinnityskohdan yläpuolella. Vaiva voi olla myös aivan kiinnityskohdassa.",
"Aamujäykkyys sekä kipu ja arkuus jänteessä, etenkin juoksun alussa ja kuormituksen jälkeen. Jänne voi paksuuntua.",
"Asteittain kovenevat pohjelihasten voimaharjoitteet ovat keskeinen hoito. Viiden vuoden seurannassa 80 % toipui täysin harjoittelulla.",
[('juoksu','10,3 % uusista juoksuvammoista, yleisin yksittäinen diagnoosi',10.3,'kak')],
[T,FI]+foot+ca[:3],['FMA264844'],[('FMA264844',[72,-12,75],13,O,'tulehdus',4)],[0.5,1,0.1],['silb','at','taki'])
W('akilles_repeama','Akillesjänteen repeämä','Ruptura tendinis calcanei, Achilles tendon rupture',
"Jänne katkeaa yhtäkkisessä ponnistuksessa tai suunnanmuutoksessa. Repeämä on tavallisesti 2–6 cm kantaluun kiinnityskohdan yläpuolella. Jänteen aiemmat rappeumamuutokset lisäävät riskiä.",
"Äkillinen kova kipu nilkan takana, usein kuin potku pohkeeseen. Varpaille nousu ei onnistu.",
"Hoitona on yleensä ortoosi tai kipsisaapas ja kuntoutus, joskus leikkaus. Repeämäepäily vaatii pikaisen arvion. Katsauksessa 80 % palasi urheiluun, ja paluu kestää yleensä kuukausia.",
[('koripallo','42,6 % urheilussa sattuneista akillesjänteen repeämistä Yhdysvalloissa tuli koripallossa. Luku ei ole osuus koripallon vammoista',None,'lemme'),('tennis','6,9 % urheilussa sattuneista akillesjänteen repeämistä Yhdysvalloissa. Luku ei ole osuus tenniksen vammoista',None,'lemme')],
[T,FI]+foot+ca[:3],['FMA264844'],[('FMA264844',[72,-12,72],14,R,'repeama',2)],[0.5,1,0.1],['atr','zell','taki','tjan'],{'nFL':15})
W('penikkatauti','Säären sisäreunan rasituskipu (penikkatauti)','Medial tibial stress syndrome',
"Sääriluun sisäreuna ja sitä peittävä luukalvo ärtyvät toistuvasta iskukuormasta. Hoitamattomana tila voi edetä rasitusmurtumaksi. Penikkataudiksi kutsutaan Suomessa myös toista vaivaa, rasitusperäistä lihasaitio-oireyhtymää, jossa turpoava lihas aiheuttaa painetta ja kipua.",
"Laaja-alainen rasituskipu ja arkuus säären sisäreunassa, sen kahdella alimmalla kolmanneksella. Kipu helpottaa levossa.",
"Kuormitusta kevennetään ja iskuttava harjoittelu palautetaan vähitellen. Tutkimuksissa mikään hoito ei ole ollut selvästi lepoa parempi.",
[('juoksu','9,4 % uusista juoksuvammoista',9.4,'kak')],
[FI,'FMA24483','FMA24498','FMA22559','FMA65019','FMA65017'],[T],[(T,[58,-62,180],15,O,'tulehdus',2),(T,[60,-62,145],15,O,'tulehdus',2),(T,[58,-62,115],14,O,'tulehdus',2)],[-1,0.1,0],['mtss','tpen'])
W('kantakalvo','Kantakalvon kiputila','Plantar fasciitis, plantar heel pain',
"Jalkapohjan kantakalvo kipeytyy kohdassa, jossa se kiinnittyy kantaluuhun. Taustalla on toistuva veto ja kuormitus, esimerkiksi juoksumäärän nopea kasvu. Kuvassa merkitty kohta on kalvon kiinnitysalue kantaluussa.",
"Pistävä kipu kantapään alla, pahimmillaan aamun ensimmäisillä askelilla.",
"Hoitona ovat venyttely, voimaharjoittelu ja kuormituksen säätely. Vaiva on usein pitkäaikainen, mutta noin 80–90 % paranee oireettomaksi vuoden sisällä.",
[('juoksu','6,1 % uusista juoksuvammoista',6.1,'kak')],
[T,FI]+[x for x in foot if x!='FMA24498']+['FMA37462','FMA44250'],['FMA24498'],[('FMA24498',[76,-66,4],13,O,'tulehdus',2)],[-0.35,-0.35,-1],['pf','tkan'])
W('juoksijan_polvi','Juoksijan polvi','Iliotibial band syndrome',
"Reiden ulkosivun leveä jännekalvo painautuu reisiluun ulkonastaa vasten. Kun polvi koukistuu ja ojentuu tuhansia kertoja, kalvon alla oleva rasva- ja sidekudos ärtyy.",
"Kipu polven ulkosivulla, tyypillisesti tietyn juoksumatkan jälkeen.",
"Lonkan loitontajien voimaharjoittelu ja juoksukuorman säätely voivat helpottaa oireita. Tutkimuksissa kipu väheni 2–8 viikossa, mutta tulokset vaihtelivat paljon.",
[('juoksu','7,9 % juoksuvammoista esiintyvyystutkimuksissa',7.9,'kak')],
[F,T,FI,PA,LCL,'FMA38931','FMA22426','FMA22329'],['FMA58777'],[('FMA58777',[122,-80,425],13,O,'paine',3)],[1,-0.25,0],['itbr','rad'],{'hFL':20,'kFL':30})
W('rasitusmurtuma','Jalkaterän rasitusmurtuma','Fractura e fatigatione, stress fracture',
"Luuhun syntyy pieni murtuma, kun toistuva kuormitus ehtii vaurioittaa luuta nopeammin kuin se uusiutuu. Koripallossa tyypillinen paikka on viides jalkapöydänluu. Juoksijoilla yleisin paikka on sääriluu, ja jalkapöydänluista alttiimpia ovat toinen ja kolmas.",
"Paikallinen, rasituksessa paheneva luukipu ja selvä painoarkuus.",
"Varhain todettu rasitusmurtuma paranee, kun rasitusta vältetään 2–6 viikkoa. Sen jälkeen kuormitusta lisätään vähitellen. Viidennen jalkapöydänluun murtuma on hankalampi: NBA-aineistossa kaikki 14 leikattiin.",
[('koripallo','18,4 % NBA-pelaajien 76 alaraajan luun rasitusvammasta oli viidennessä jalkapöydänluussa. Luku ei ole osuus kaikista vammoista',None,'khan'),('juoksu','20 % kilpayleisurheilijoiden vammoista oli rasitusmurtumia vuoden seurannassa. Luku kattaa kaikki lajit ja luut, ei vain juoksua',None,'benn')],
[T,FI]+[x for x in foot if x not in('FMA24516','FMA24510')],['FMA24516','FMA24510'],[('FMA24516',[121,-108,13],9,R,'murtuma',1),('FMA24510',[92,-155,26],8,R,'murtuma',1)],[0.7,-0.6,0.8],['str','str3','tras'])
W('sormen_sijoiltaanmeno','Sormen sijoiltaanmeno','Luxatio interphalangealis, PIP dislocation',
"Pallo osuu sormenpäähän ja sormi taipuu voimalla taaksepäin. Sormen keskinivel menee sijoiltaan, yleensä kämmenselän suuntaan. Samalla nivelen kämmenpuolen levy ja sivusiteet voivat vaurioitua.",
"Virheasento, kova kipu, turvotus ja liikkeen rajoittuminen.",
"Nivel asetetaan paikalleen ja tilanne varmistetaan röntgenkuvalla. Kämmenselän suuntaan sijoiltaan mennyt sormi lastoitetaan yleensä noin kolmeksi viikoksi.",
[('lentopallo','Sormien ja peukalon kaikki vammat yhteensä 10,7 % (FIVB)',10.7,'fivb',1),('koripallo','Käden ja ranteen kaikki vammat yhteensä 10,1 % (NCAA, miehet)',10.1,'ncaab',1)],
['FMA24469','FMA24467','FMA24471','FMA71915','FMA71916','FMA23938','FMA23942','FMA23955','FMA23953','FMA23957','FMA38502'],['Z601a6','FMA23940','FMA71908'],[('FMA23940',[270,-154,697],8,R,'venytys',3)],[1,-0.5,0.2],['fing','merckf','tyla'])
W('vasarasormi','Vasarasormi','Mallet finger',
"Pallo osuu ojennettuun sormenpäähän ja taivuttaa kärkinivelen äkisti koukkuun. Ojentajajänne repeää kiinnityskohdastaan, joskus luunsirun kanssa. Sormenpää jää silloin roikkumaan.",
"Sormen kärkinivel ei ojennu omin voimin. Nivelen selkäpuolella on kipua ja turvotusta.",
"Kärkinivel pidetään lastassa suorana yhtäjaksoisesti 6–8 viikkoa. Jos sormi pääsee taipumaan kesken hoidon, lastoitusaika alkaa alusta.",
[('koripallo','Omaa osuutta ei löytynyt. Käden ja ranteen kaikki vammat ovat yhteensä 10,1 % (NCAA, miehet)',None,'ncaab'),('lentopallo','Omaa osuutta ei löytynyt. Sormien ja peukalon kaikki vammat ovat yhteensä 10,7 % (FIVB)',None,'fivb')],
['FMA24469','FMA24467','FMA24471','FMA71908','FMA71915','FMA71916','FMA23940','FMA23938','FMA23942','FMA23953','FMA23957'],['FMA38502','FMA23955'],[('FMA23955',[277,-174,677],6,R,'repeama',2)],[1,-0.5,0.2],['mal','tjan'])
W('olkapaan_sijoiltaanmeno','Olkapään sijoiltaanmeno','Luxatio glenohumeralis anterior, Bankart lesion',
"Olkaluun pää luiskahtaa pois lapaluun matalasta nivelkuopasta, yli 95 %:ssa tapauksista eteenpäin. Tyypillisesti käsi on sivulla koholla ja kiertyy voimalla taakse. Samalla nivelkuopan rustoreunus irtoaa usein etuosastaan.",
"Kova kipu, olkapään muuttunut muoto ja kyvyttömyys liikuttaa käsivartta.",
"Nivel asetetaan pian paikalleen terveydenhuollossa. Käsi tuetaan kantositeellä 1–3 viikoksi, ja lihaksia kuntoutetaan. Vamma uusiutuu usein nuorilla kontaktilajien urheilijoilla, joten leikkausta harkitaan heillä herkemmin.",
[('jaakiekko','Vakavien vammojen yleisin diagnoosi sveitsiläisessä ammattijoukkueessa. Olkapään kaikki vammat olivat yhteensä 12,8 %',None,'swiss')],
sh+['FMA32545','FMA32548','FMA32554','FMA13415','Z694f0'],['Z0e2c1','Z965b3'],[('Z0e2c1',[141,-76,1312],11,R,'repeama',2),('Z965b3',[158,-92,1318],15,R,'venytys',4)],[0.35,-1,0],['shoi','sho','nhlsh','tolk'],{'aEL':90,'aPL':0})
W('kiertajakalvosin','Kiertäjäkalvosimen vaiva','Rotator cuff tendinopathy',
"Kiertäjäkalvosimen jänteet pitävät olkaluun pään keskellä nivelkuoppaa. Toistuvat iskulyönnit, syötöt ja nostot kuormittavat etenkin ylemmän lapalihaksen jännettä. Jänne kulkee ahtaassa tilassa olkalisäkkeen alla ja voi kipeytyä.",
"Kipu olkavarren ulkosivulla kättä nostaessa ja yöllä kyljellä maatessa.",
"Lapaluun ja kiertäjäkalvosimen harjoittelu on ensisijainen hoito. Toipuminen vie usein kuukausia, ja kuormitusta palautetaan vähitellen.",
[('tennis','Olkapään alueen kaikki vammat yhteensä 11,9 % (Ranskan avoimet)',11.9,'rg',1),('lentopallo','Olkapää kuuluu kolmeen alueeseen, joiden rasitusvammojen ehkäisyä FIVB:n tutkimus painottaa. Tarkkaa osuutta ei löytynyt',None,'fivb'),('voimailu','Olkapää on tavallisimpia vamma-alueita sekä painonnostossa että voimanostossa. Katsaus ei anna yhteistä osuutta',None,'wl')],
sh+['FMA32548','FMA32554','FMA13415','Z2c246'],['FMA32545'],[('FMA32545',[176,-68,1345],12,O,'tulehdus',3)],[0.8,-0.7,0.7],['rc','tkie'],{'aEL':60,'aPL':30})
W('ac_nivel','Olkalisäke-solisluunivelen vamma','Acromioclavicular joint sprain',
"Kaatuminen tai taklaus suoraan olkapäähän painaa lapaluuta alaspäin. Solisluun ja olkalisäkkeen väliset siteet venyvät tai repeävät. Vaikeassa vammassa solisluun ulkopää nousee koholle.",
"Kipu ja arkuus olkapään päällä. Käden vieminen vartalon yli sattuu, ja joskus näkyy kohouma.",
"Lievät vammat hoidetaan lyhyellä levolla, kantositeellä ja asteittaisella kuntoutuksella. Vaikeimmissa vammoissa harkitaan leikkausta.",
[('jaakiekko','7,3 % vammoista (NCAA, miehet)',7.3,'nhl')],
['FMA23131','FMA13396','FMA13323','Z0e2c1','FMA7486','Z4ee80'],['Z2c246'],[('Z2c246',[148,-58,1361],10,R,'repeama',3)],[0.5,-0.9,0.5],['ac'])
W('tenniskyynarpaa','Tenniskyynärpää','Epicondylitis lateralis, lateral elbow tendinopathy',
"Ranteen ojentajien yhteinen jänne kuormittuu kiinnityskohdassaan kyynärpään ulkosivulla. Useimmin kyse on ranteen lyhyestä värttinäluunpuoleisesta ojentajasta. Muutos on pääosin rappeumaa eikä varsinaista tulehdusta.",
"Kipu kyynärpään ulkosivulla puristaessa, nostaessa ja rystylyönnissä.",
"Vaiva paranee itsestään noin puolella kolmessa kuukaudessa ja noin 90 %:lla vuodessa. Kortisonipistoksia ei suositella, koska ne lisäävät kivun uusiutumista.",
[('tennis','Jopa puolet pelaajista saa kyynärpään ulkosivun oireita pelivuosiensa aikana. Luku ei ole osuus vammoista',None,'tenup')],
arm+['FMA38496','FMA38502','BP44','FMA38514','Ze6111'],['FMA38499'],[('FMA38499',[240,-58,1058],12,O,'tulehdus',3)],[1,0.35,0.1],['ikon','lat','pot','ebm','tten'],{'eFL':30})
W('alaselka','Alaselän venähdys','Lumbar strain',
"Selän ojentajalihakset ja nivelsiteet venähtävät, kun kuormitettu selkä taipuu, ojentuu tai kiertyy liikaa. Vamma voi syntyä yhdestä liikkeestä tai toistuvasta rasituksesta.",
"Kipu ja jäykkyys alaselässä, usein myös lihaskouristusta. Liike pahentaa kipua.",
"Äkillinen alaselkäkipu väheni katsauksessa keskimäärin 58 % ensimmäisen kuukauden aikana. Vaiva uusiutui 73 %:lla vuoden sisällä. Jalkojen heikkous, virtsan tai ulosteen pidätyksen vaikeus ja välilihan tunnottomuus vaativat heti päivystysarvion.",
[('koripallo','7,9 % vammoista (NBA, 17 kautta)',7.9,'drakos'),('lentopallo','Alaselän kaikki vammat yhteensä 8,9 % (FIVB)',8.9,'fivb',1),('tennis','Alaselän kaikki vammat yhteensä 9,3 % (Ranskan avoimet)',9.3,'rg',1),('voimistelu','Vartalon alueen kaikki vammat yhteensä 13,4 % (NCAA, naiset). Alaselän omaa osuutta ei kerrota',None,'gym2'),('voimailu','Lanneranka ja lantio olivat voimanostajien tavallisin vamma-alue. Tarkkaa osuutta ei löytynyt',None,'pl')],
['FMA13072','FMA13073','FMA13074','FMA13075','FMA13076','FMA16202','FMA16587','FMA16035','FMA16036','FMA16037','FMA22349'],['FMA22753','FMA22879','FMA22741'],[('FMA22753',[30,-22,965],24,O,'venytys',3)],[0.3,1,0.1],['peng','back','aapmr','tsel'])
W('aivotarahdys','Aivotärähdys','Commotio cerebri, concussion',
"Isku päähän tai vartaloon heilauttaa aivoja kallon sisällä. Hermosolujen toiminta häiriintyy hetkellisesti, vaikka tavallisessa kuvantamisessa ei yleensä näy vauriota. Tajunnan menetystä ei tarvita. Merkitty alue on esimerkki, koska vaikutus ei rajoitu yhteen kohtaan.",
"Päänsärky, huimaus, pahoinvointi, valonarkuus, hidastunut ajattelu tai muistikatkos.",
"Peli keskeytetään heti. Ensimmäiset 24–48 tuntia otetaan rauhallisesti, mutta täyttä lepoa ei suositella. Katsauksessa oireet kestivät keskimäärin 14 päivää ja paluu urheiluun vei noin 20 päivää. Tajuttomuus tai vaikeus pysyä hereillä vaatii soiton hätänumeroon 112. Sekavuus, muistikatkos ja voimakas päänsärky tai oksentelu vaativat päivystysarvion.",
[('jaakiekko','9,6 % vammoista, yleisin yksittäinen diagnoosi (NCAA, miehet)',9.6,'nhl'),('lentopallo','7,3 % vammoista (NCAA, naiset)',7.3,'vbw'),('koripallo','7,5 % vammoista (NCAA, naiset, 2014–2019). NBA:ssa noin 17 tapausta kaudessa vuoden 2011 jälkeen',7.5,'lem'),('voimistelu','8,4 % vammoista, yleisin yksittäinen diagnoosi (NCAA, naiset, 2014–2019)',8.4,'gym3')],
['FMA52735','FMA52789','FMA52739','FMA67944','FMA67943','FMA62004','FMA61822','FMA72662','FMA72666','FMA72668','FMA72686','FMA72976','FMA86464'],['FMA72654','FMA72656','Z30c7f'],[('FMA72656',[36,-138,1595],20,Y,'venytys',1)],[0.7,-0.8,0.3],['conc','putu','ams','mcm','taiv'])
W('uimarin_olkapaa','Uimarin olkapää','Swimmer’s shoulder, supraspinatus tendinopathy',
"Uimarin olkapää tekee valtavan määrän samanlaisia vetoja pään yläpuolella. Suuri uintimäärä kuormittaa ylemmän lapalihaksen jännettä, joka voi paksuuntua ja kipeytyä. Myös lihasten väsyminen heikentää nivelen hallintaa.",
"Kipu olkapään etu- tai yläosassa vedon aikana ja harjoituksen jälkeen.",
"Uintimäärää kevennetään ja lapaluun sekä kiertäjäkalvosimen lihaksia vahvistetaan. Paluu täyteen harjoitteluun tehdään asteittain.",
[('uinti','Olkapään kaikki vammat yhteensä 27,0 % miehillä ja 33,0 % naisilla (NCAA)',27.0,'swm',1)],
sh+['FMA32548','FMA32554','FMA13415','FMA37687','Z2c246'],['FMA32545'],[('FMA32545',[172,-70,1343],13,O,'tulehdus',3)],[0.7,-0.8,0.6],['sww','sein','rc'],{'aEL':130,'aPL':60})
json.dump(dict(lajit=lajit,vammat=vam),open(D+'sis/vammat.json','w'),ensure_ascii=False,indent=1)
