# lyhyet selitykset osille, joilta ne puuttuivat. Ajo: python3 selita.py <kansio, jossa data/osat.json>
import json,re,sys
T='''
Aivokaaren liitos|Yhdistää aivopuoliskojen ohimo- ja päälaenosia aivokaaren kautta.
Aivosaaren lyhyt lisäpoimu|Pieni poimu aivosaaren etuosassa, syvällä sivu-uurteen pohjalla.
Aivovarsien välikuoppa|Painauma aivovarsien välissä aivojen pohjassa. Silmän liikehermo tulee esiin täältä.
Alaleuan ien|Limakalvo, joka ympäröi alahampaiden kauloja ja peittää hammaskuoppien reunat.
Yläleuan ien|Limakalvo, joka ympäröi ylähampaiden kauloja ja peittää hammaskuoppien reunat.
Alempi suolilievelaskimo haaroineen|Kerää veren laskevasta paksusuolesta, sigmasuolesta ja peräsuolen yläosasta porttilaskimoon.
Ylempi suolilievelaskimo haaroineen|Kerää veren ohutsuolesta ja paksusuolen alkuosasta porttilaskimoon.
Etummainen säärivaltimo|Kulkee luuvälikalvon yli säären etupuolelle ja vie verta nilkkaa ja varpaita nostaville lihaksille.
Etummaiset sydänlaskimot|Tuovat verta oikean kammion etuseinämästä suoraan oikeaan eteiseen.
Iso sydänlaskimo|Kulkee sydämen etupinnalla kammioiden välissä ja laskee sepelpoukamaan.
Keskimmäinen sydänlaskimo|Kulkee sydämen takapinnalla kammioiden välissä ja laskee sepelpoukamaan.
Vasemman kammion takimmaiset laskimot|Tuovat verta vasemman kammion takaseinämästä sepelpoukamaan.
Etummaiset säärilaskimot|Kulkevat etummaisen säärivaltimon rinnalla ja tuovat verta jalkaterän ja säären etuosasta.
Pohjelaskimot|Kulkevat pohjevaltimon rinnalla ja tuovat verta säären ulko- ja takaosasta.
Haiman ja pohjukaissuolen valtimot|Muodostavat haiman pään ympärille verkoston, joka vie verta haimaan ja pohjukaissuoleen.
Harmaakyhmy|Hypotalamuksen osa, josta aivolisäkkeen varsi lähtee.
Hartiapunoksen vartalohaarat|Lähtevät hartiapunoksesta hartian ja rintakehän lihaksiin.
Hiukset|Suojaavat päänahkaa auringolta ja kylmältä.
Kulmakarvat|Ohjaavat hien ja veden silmien sivuille ja ovat osa kasvojen ilmeitä.
Huulet|Sulkevat suun ja osallistuvat syömiseen, puhumiseen ja ilmeisiin.
Häpyliitos|Yhdistää häpyluut edessä rustolevyllä. Liike on hyvin pieni.
Jalkapohjan hermot|Säärihermon päätehaarat, jotka hermottavat jalkapohjan ihoa ja jalkaterän pieniä lihaksia.
Jalkaterän laskimot|Keräävät veren jalkaterästä säären pinnallisiin ja syviin laskimoihin.
Kainalolaskimo|Yläraajan päälaskimo kainalossa. Jatkuu solislaskimona.
Kainalovaltimon rinta- ja lapahaarat|Vievät verta rintakehän seinämään sekä rinta- ja lapaseudun lihaksiin.
Kammioiden välinen aukko|Aukko, jota pitkin aivo-selkäydinneste kulkee sivuaivokammiosta kolmanteen aivokammioon.
Keuhkoputkien valtimot|Vievät happipitoista verta keuhkoputkien seinämiin ja keuhkokudokseen.
Kielenalussylkirauhanen|Pienin kolmesta suuresta sylkirauhasparista. Erittää sylkeä suun pohjaan.
Kilpi-kaulavaltimorunko haaroineen|Lähtee solisvaltimosta ja vie verta kilpirauhaseen, kaulaan ja lapaseudulle.
Kylki-kaulavaltimorunko|Lähtee solisvaltimosta ja vie verta niskan syviin lihaksiin ja ylimpiin kylkiväleihin.
Kiveslaskimo|Tuo verta kiveksestä. Oikea laskee alaonttolaskimoon ja vasen vasempaan munuaislaskimoon.
Kivesvaltimo|Lähtee aortasta munuaisvaltimoiden alapuolelta ja vie verta kivekseen.
Kurkunpään siteet|Yhdistävät kurkunpään rustoja toisiinsa ja kieliluuhun.
Kylkivälilaskimot|Tuovat verta kylkiväleistä. Kulkevat kylkiluiden alareunassa valtimon ja hermon kanssa.
Kylkivälivaltimot|Vievät verta kylkiväleihin ja rintakehän seinämään. Kulkevat kylkiluiden alareunassa.
Kyynelrauhanen|Erittää kyynelnestettä, joka pitää silmän pinnan kosteana.
Kyyneltiet|Johtavat kyynelnesteen silmän sisänurkasta nenäonteloon.
Kyynärlaskimot|Kulkevat kyynärvaltimon rinnalla ja tuovat verta kyynärvarren sisäosasta.
Värttinälaskimot|Kulkevat värttinävaltimon rinnalla ja tuovat verta kyynärvarren peukalon puolelta.
Kyynärnivelen kapseli|Sulkee sisäänsä olkaluun, kyynärluun ja värttinäluun yhteisen nivelontelon.
Kyynärnivelen siteet|Tukevat kyynärniveltä sivusuunnassa ja pitävät värttinäluun pään paikallaan.
Kyynärnivelen valtimoverkko|Kyynärpään ympärillä yhdistyvät valtimohaarat, joiden kautta veri pääsee eteenpäin myös kyynärpään ollessa koukussa.
Kyynärvaltimo|Vie verta kyynärvarren sisäosaan ja käteen. Pinnallinen kämmenvaltimokaari on pääosin sen jatke.
Kyynärvarren luuvälivaltimot|Kulkevat luuvälikalvon molemmin puolin ja vievät verta kyynärvarren syviin lihaksiin.
Käden laskimot|Keräävät veren sormista ja kämmenestä kyynärvarren laskimoihin.
Käsivarren sisemmät ihohermot|Välittävät tuntoa olkavarren ja kyynärvarren sisäpuolen ihosta.
Lannelaskimot|Tuovat verta selän ja vatsan seinämästä alaonttolaskimoon.
Lannevaltimot|Lähtevät aortasta ja vievät verta selän ja vatsan seinämään sekä selkäytimen seudulle.
Lapaseudun laskimot|Tuovat verta lapaluun ympärillä olevista lihaksista.
Lisämunuaisen ja pallean laskimot|Tuovat verta lisämunuaisista ja pallean alapinnalta.
Lisämunuaisvaltimot|Vievät verta lisämunuaisiin.
Lonkan nivelkapseli|Vahva kapseli, joka ympäröi lonkkaniveltä ja pitää reisiluun pään lonkkamaljassa.
Lonkkamaljan rustoreunus|Syventää lonkkamaljaa ja tiivistää nivelen.
Olkanivelen rustoreunus|Syventää lapaluun matalaa nivelkuoppaa ja vakauttaa olkaniveltä.
Mahalaukun laskimot|Keräävät veren mahalaukusta porttilaskimon alueelle.
Mahalaukun valtimot|Kulkevat mahalaukun kaarteita pitkin ja vievät verta sen seinämään.
Maksalaskimot|Tuovat veren maksasta alaonttolaskimoon.
Maksavaltimo haaroineen|Tuo maksaan happipitoista verta. Suurin osa maksan verestä tulee porttilaskimosta.
Munuaislaskimo|Tuo puhdistetun veren munuaisesta alaonttolaskimoon.
Nenän väliseinän rusto|Jakaa nenäontelon etuosan kahtia ja tukee nenän selkää.
Nielun kohottajalihakset|Nostavat nielua ja kurkunpäätä nielemisen aikana.
Nilkan kolmioside|Nilkan sisäsivun vahva side. Estää nilkkaa kääntymästä ulospäin.
Nilkan nivelkapseli|Ympäröi säären luiden ja telaluun välistä niveltä.
Nivusseudun hermot|Hermottavat nivusten, sukuelinten ja reiden yläosan ihoa sekä vatsan seinämän alaosaa.
Ohjaslisäke|Väliaivojen takaosan alue, johon kuuluvat käpyrauhanen ja sen varren tumakkeet.
Oikean sepelvaltimon reunahaara|Kulkee sydämen oikeaa reunaa pitkin ja vie verta oikeaan kammioon.
Oikean sepelvaltimon takasivuhaara|Vie verta vasemman kammion taka-alaseinämään.
Oikean sepelvaltimon takimmainen laskeva haara|Kulkee takana kammioiden välissä ja vie verta kammioiden seinämiin ja väliseinän takaosaan.
Oikean sepelvaltimon väliseinähaarat|Vievät verta kammioväliseinän takaosaan.
Vasemman sepelvaltimon väliseinähaarat|Vievät verta kammioväliseinän etuosaan.
Olkalisäkkeen ja solisluun siteet korppilisäkkeeseen|Pitävät solisluun kiinni lapaluussa ja muodostavat katoksen olkanivelen ylle.
Olkaluuta kiertävät valtimot|Kiertävät olkaluun yläosan ja vievät verta olkaniveleen ja hartialihakseen.
Olkanivelen kapseli|Väljä kapseli, joka sallii olkanivelen laajat liikkeet.
Olkanivelen siteet|Vahvistavat olkanivelen kapselia edestä ja ylhäältä.
Olkavarren ja pään laskimo|Kuljettaa yläraajan sekä pään ja kaulan veren yläonttolaskimoon.
Olkavarsilaskimot|Kulkevat olkavarsivaltimon rinnalla ja jatkuvat kainalolaskimona.
Pakarahermot|Hermottavat pakaralihaksia. Ylempi hermo tukee lantion vakautta kävelyssä.
Palleavaltimo|Vie verta palleaan.
Pariton ja puolipariton laskimo|Keräävät rintakehän takaseinämän veren yläonttolaskimoon.
Pehmeän suulaen lihakset|Nostavat ja jännittävät pehmeää suulakea, jotta ruoka ei nouse nieltäessä nenään.
Peittyneen aukon kalvo|Sulkee suurimman osan lonkkaluun peittyneestä aukosta ja toimii lihasten kiinnityspintana.
Pernalaskimo|Kuljettaa pernan veren porttilaskimoon.
Pernavaltimo|Kulkee mutkitellen haiman yläreunaa pitkin pernaan.
Peräaukon kohottajalihaksen jännekaari|Lantion sivuseinän jännevahvike, josta osa peräaukon kohottajalihaksesta lähtee.
Peräsuoli|Paksusuolen loppuosa. Varastoi ulostetta ennen ulostamista.
Peukalon kärkinivelen sivusiteet ja kämmenlevy|Estävät peukalon kärkiniveltä vääntymästä sivulle ja ojentumasta liikaa.
Peukalon ranne-kämmenluunivelen siteet|Vakauttavat peukalon tyven satulaniveltä, joka sallii peukalon viemisen muita sormia vasten.
Peukalon tyvinivelen sivusiteet ja kämmenlevy|Estävät peukalon tyviniveltä vääntymästä sivulle ja ojentumasta liikaa.
Pieni ihonalainen alaraajan laskimo|Nousee ulkokehräksen takaa pohkeen takapintaa polvitaipeeseen.
Pikkuaivovaltimot|Vievät verta pikkuaivoihin ja aivorungon osiin.
Pikkuvarpaan vasta-asettaja|Vetää pikkuvarpaan jalkapöydänluuta sisään- ja alaspäin. Puuttuu osalta ihmisistä.
Pinnallinen pohjehermo|Hermottaa jalkaterän ulkoreunaa nostavia pohjeluulihaksia ja jalkaterän yläpinnan ihoa.
Polven nivelkapseli|Ympäröi polviniveltä ja sen nestettä.
Polven sisempi sivuside|Estää polvea taipumasta sisäänpäin. Kiinnittyy myös sisempään nivelkierukkaan.
Polven ulompi sivuside|Kulkee reisiluusta pohjeluun päähän ja estää polvea taipumasta ulospäin.
Polven tukisiteet|Vahvistavat polven kapselia ja ohjaavat nivelen liikettä.
Polvilumpion tukikalvot|Jännekalvot polvilumpion molemmin puolin. Pitävät lumpion urassaan.
Polvinivelen valtimoverkko|Polven ympärillä yhdistyvät valtimohaarat, jotka vievät verta polvinivelen rakenteisiin.
Polvitaivelaskimo|Kuljettaa säären veren polven takaa reisilaskimoon.
Polvitaivevaltimo|Reisivaltimon jatke polven takana. Haarautuu säären valtimoiksi.
Päätelevy|Ohut levy, joka muodostaa kolmannen aivokammion etuseinämän.
Ranteen siteet|Sitovat ranneluut toisiinsa sekä kyynärvarren ja kämmenen luihin.
Reiden ulompi ihohermo|Välittää tuntoa reiden ulkosivun ihosta. Kulkee nivussiteen ali tai läpi.
Reisiluun pään side|Kulkee lonkkamaljan pohjasta reisiluun päähän. Sen mukana kulkee pieni valtimo.
Risti-suoliluusiteet|Kehon vahvimpia siteitä. Siirtävät ylävartalon painon selkärangasta lantioon.
Ristiluun ja istuinluun siteet|Estävät ristiluuta kallistumasta kuormituksessa.
Ruokatorven valtimot|Vievät verta ruokatorven seinämään.
Selkäydinvaltimo|Kulkee selkäytimen pintaa pitkin ja vie siihen verta.
Selkäytimen keskuskanava|Kapea nesteen täyttämä kanava selkäytimen keskellä.
Siittimen paisuvainen|Täyttyy verellä erektiossa ja jäykistää siittimen.
Virtsaputken paisuvainen|Ympäröi virtsaputkea ja pitää sen auki erektion aikana.
Terska|Siittimen kärki, joka on virtsaputken paisuvaisen laajentuma.
Silmälaskimot|Tuovat verta silmäkuopasta kallon sisäiseen laskimopoukamaan.
Silmävaltimo|Vie verta silmään ja silmäkuoppaan. Lähtee sisemmästä kaulavaltimosta.
Sisempi lonkkalaskimo haaroineen|Kerää veren lantion elimistä, pakarasta ja välilihasta.
Ulompi lonkkalaskimo|Reisilaskimon jatke, joka tuo alaraajan veren lantion läpi.
Yhteinen lonkkalaskimo|Kokoaa alaraajan ja lantion veren. Oikea ja vasen yhtyvät alaonttolaskimoksi.
Yhteinen lonkkavaltimo|Aortan päätehaara, joka jakautuu lantion ja alaraajan valtimoiksi.
Solislaskimo|Tuo yläraajan veren solisluun alta kohti sydäntä.
Solisluun ja rintalastan siteet|Kiinnittävät solisluun rintalastaan ja ensimmäiseen kylkiluuhun.
Sormien ja kämmenen siteet|Tukevat sormien niveliä sivuilta ja kämmenen puolelta.
Suonipunosvaltimo|Vie verta sivuaivokammion suonipunokseen ja aivojen syviin osiin.
Syvä reisilaskimo|Tuo verta reiden syvistä lihaksista reisilaskimoon.
Sääri-pohjeluusiteet|Pitävät sääri- ja pohjeluun yhdessä nilkan yläpuolella.
Talamuksen ydinjuoste|Hermosäiekimppu, joka yhdistää väliseinän tumakkeita ohjaslisäkkeen tumakkeisiin.
Vartalon seinämän laskimot|Tuovat verta rintakehän ja vatsan seinämästä.
Vatsanpeitteiden valtimot|Kulkevat suorien vatsalihasten takana ja vievät verta vatsan seinämään.
Välijänne|Jänteinen kohta välilihan keskellä. Siihen kiinnittyy lantionpohjan lihaksia.
1. jalkapöydänluu|Jalkapöydänluista paksuin. Kantaa merkittävän osan painosta ponnistuksessa.
5. jalkapöydänluu|Jalkaterän ulkoreunan luu. Sen tyvikyhmyyn kiinnittyy lyhyt pohjeluulihas.
1. kämmenluu|Peukalon kämmenluu. Sen satulanivel sallii peukalon viemisen muita sormia vasten.
1. rintanikama (T1)|Rintarangan ylin nikama. Ensimmäinen kylkiluupari niveltyy siihen.
11. rintanikama (T11)|Kantaa 11. kylkiluuparia, joka ei yllä rintalastaan.
12. rintanikama (T12)|Rintarangan alin nikama. Muoto muuttuu tästä alaspäin lannerankaa muistuttavaksi.
5. lannenikama (L5)|Selkärangan suurin irrallinen nikama. Siirtää painon ristiluuhun.
7. kaulanikama (C7)|Pitkä okahaarake tuntuu niskan juuressa ihon alla.
'''
D=dict(x.split('|') for x in T.strip().split('\n'))
SORMI={'Etusormen':'etusormen','Keskisormen':'keskisormen','Nimettömän':'nimettömän','Pikkusormen':'pikkusormen'}
HAMMAS=[('etuhammas','Leikkaa ruokaa.'),('välihammas','Repii ja murskaa ruokaa.'),('kulmahammas','Repii ruokaa. Hampaista pisin juuri.'),('poskihammas','Jauhaa ruokaa.')]
def d(n):
    if n in D:return D[n]
    if re.match(r'\d\. jalkapöydänluu',n):return 'Yhdistää nilkan luut varpaaseen ja on osa jalan holvikaarta.'
    if re.match(r'\d\. kämmenluu',n):return 'Yhdistää ranteen sormen tyvijäseneen ja muodostaa kämmenen rungon.'
    if 'kaulanikama' in n:return 'Kannattaa päätä ja sallii kaulan liikkeet. Nikamavaltimo kulkee poikkihaarakkeiden aukkojen läpi.'
    if 'rintanikama' in n:return 'Kylkiluut niveltyvät tähän nikamaan. Kylkiluut rajoittavat rintarangan liikettä.'
    if 'lannenikama' in n:return 'Kantaa ylävartalon painoa. Sallii ennen kaikkea eteen- ja taaksetaivutuksen.'
    if re.search('kärkijäsen$',n):return 'Uloin luu, jonka päällä on kynsi.'
    if re.search('keskijäsen$',n):return 'Keskimmäinen luu tyvi- ja kärkijäsenen välissä.'
    if re.search('tyvijäsen$',n):return 'Tyven luu, joka niveltyy '+('jalkapöydänluuhun.' if 'varpaan' in n else 'kämmenluuhun.')
    for k,t in HAMMAS:
        if n.endswith(k):return t
if __name__=='__main__':
    f=sys.argv[1]+'/data/osat.json';m=json.load(open(f));puu=set();c=0
    for p in m['parts']:
        if not p.get('d'):
            t=d(p['n'])
            if t:p['d']=t;c+=1
            else:puu.add(p['n'])
    json.dump(m,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(c,'lisätty, puuttuu',puu)
