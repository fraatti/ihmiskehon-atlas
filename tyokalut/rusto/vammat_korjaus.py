# stage 3, thumb ligament injuries: vammat_korjaus.py <julkaisu>/   changes vammat.json (hiihtajan_peukalo view + one sentence, new peukalo_ulkosivuside), haku.js (search words) and toiminnot.js (picture planes). Can be run again.
import json,sys
D=sys.argv[1].rstrip('/')+'/'
t=open(D+'data/vammat.json').read(); j=json.loads(t); L=j['vammat']; i=next(i for i,x in enumerate(L) if x['id']=='hiihtajan_peukalo'); x=L[i]
s=' Jos kipu on peukalon ulkosyrjällä, syynä voi olla ulomman sivusiteen repeämä, josta on oma kohtansa.'
if 'ulomman sivusiteen' not in x['t']: x['t']+=s
BONES=['FMA24465','FMA65470','FMA23951','FMA24444']; EN=x['ensiapu']
x.update(show=BONES+['peukalo_rysty_L'],ghost=['peukalo_rysty_lisa_L','peukalo_rysty_levy_L','peukalo_rysty_sade_L'],hot=['peukalo_rysty_L'],nimet=['peukalo_rysty_L'],cam=[-.56,.63,-.4],lahi=.19) 
x['marks'][0].update(p=[298.3,-139.7,766.8],suunta=[.26,.7,.7],r=5)
src=[('Mitchell 2022, peukalon ulomman sivusiteen vammat','https://pmc.ncbi.nlm.nih.gov/articles/PMC9789250/'),('Avery 2017, peukalon sivusidevammat urheilijoilla','https://pmc.ncbi.nlm.nih.gov/articles/PMC5344852/'),('Mergoum 2025, peukalon ulomman sivusiteen vammat urheilussa','https://pmc.ncbi.nlm.nih.gov/articles/PMC12164644/'),('Holderread 2023, peukalon sivusiteiden leikkaukset NBA-pelaajilla','https://pmc.ncbi.nlm.nih.gov/articles/PMC10456974/'),('Terveyskirjasto, tuki- ja liikuntaelinten vammojen ensiapu','https://www.terveyskirjasto.fi/spr00008')]
N=dict(id='peukalo_ulkosivuside',n='Peukalon ulomman sivusiteen repeämä',la='engl. radial collateral ligament injury of the thumb',
 t='Peukalo vääntyy voimalla etusormea ja kämmentä kohti. Näin käy esimerkiksi, kun pallo osuu peukaloon tai kaadutaan peukalon ulkosyrjän päälle. Peukalon tyvinivelen värttinäluun puoleinen sivuside venyy tai repeää. Side on nivelen ulkosyrjällä. Yhdessä potilasaineistossa 55 prosenttia repeämistä oli siteen yläpäässä, 29 prosenttia alapäässä ja 16 prosenttia keskellä.',
 oire='Kipu, turvotus ja mustelma peukalon tyvinivelen ulkosyrjällä. Purkin avaaminen, avaimen kääntäminen ja kirjoittaminen voivat sattua. Täysin revennyt side jättää nivelen löysäksi sivusuunnassa.',
 ensiapu=EN,
 hoito='Osittaista repeämää hoidetaan lastalla tai kipsillä yleensä 4–6 viikkoa. Sen jälkeen käytetään irrotettavaa lastaa vielä muutama viikko. Täydellinen repeämä leikataan usein. Leikkauksen jälkeen nivel on tuettuna noin 6 viikkoa.',
 hoitoon='Hakeudu arvioon viikon sisällä, jos epäilet tätä vammaa. Hakeudu heti, jos peukalo jää virheasentoon. Hoitamaton täydellinen repeämä voi jättää nivelen löysäksi ja johtaa nivelrikkoon.',
 fakta='Ulompi sivuside vaurioituu harvemmin kuin sisempi. Sen osuus peukalon sivusidevammoista on eri tutkimuksissa 10–42 prosenttia. Siteen irronnut pää jää jännekalvon väärälle puolelle hyvin harvoin, toisin kuin hiihtäjän peukalossa.',
 ehkaisy='Käytetyistä lähteistä ei löytynyt tutkittua keinoa ehkäistä tätä vammaa.',
 laj=[dict(id='koripallo',t='Omaa osuutta ei löytynyt. Vamma tunnetaan koripallosta. NBA-pelaajien leikkauksissa vamma oli ulommassa siteessä 10 pelaajalla ja sisemmässä 7 pelaajalla, ja 16 pelaajalta tieto puuttui',share=None,src=3),dict(id='lentopallo',t='Omaa osuutta ei löytynyt. Vamma tunnetaan lentopallosta',share=None,src=2)],
 src=[dict(t=a,u=b) for a,b in src],show=BONES+['peukalo_rysty_sade_L'],ghost=['peukalo_rysty_sade_lisa_L','peukalo_rysty_levy_L','peukalo_rysty_L'],hot=['peukalo_rysty_sade_L'],nimet=['peukalo_rysty_sade_L'],cam=[.62,-.63,.4],lahi=.19,
 marks=[dict(p=[308.2,-146,780.3],r=5,c='#d6282b',k='poikki',b=3,n='Ulompi sivuside poikki',osa='peukalo_rysty_sade_L',suunta=[.23,.69,.69],rr=9)])
k=next((k for k,y in enumerate(L) if y['id']==N['id']),None)
if k is None: L.insert(i+1,N)
else: L[k]=N
open(D+'data/vammat.json','w').write(json.dumps(j,ensure_ascii=False,separators=(',',':'))+('\n' if t.endswith('\n') else ''))
def r(f,a,b):
    s=open(D+f).read()
    if 'peukalo_ulkosivuside' in s: return
    assert s.count(a)==1,(f,a,s.count(a)); open(D+f,'w').write(s.replace(a,b+a))
r('haku.js',"hiihtajan_peukalo:'","peukalo_ulkosivuside:'peukalo peukalon ulkosyrja ulkosivu nivelside sivuside koripallo pallo kasi', ")
r('toiminnot.js','hiihtajan_peukalo:E_','peukalo_ulkosivuside:E_, ')
print('vammat ok')
