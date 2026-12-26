# tiedot.py: names, short descriptions, "how made" texts and comparisons of the new parts -> tiedot.json; geometry -> muodot.npz
import json,pickle,re,glob,os,numpy as np
R={x['id']:x for x in json.load(open('../ulos/osat.json'))};G={os.path.basename(f)[:-4]:pickle.load(open(f,'rb')) for f in glob.glob('osat/*.pkl')};assert set(G)==set(R),set(R)^set(G)
D={'sga':'Vie verta keskimmäiseen ja pieneen pakaralihakseen. Tulee lantiosta pakaraan päärynälihaksen yläpuolelta.','iga':'Vie verta isoon pakaralihakseen ja reiden takaosan yläosaan. Tulee lantiosta päärynälihaksen alapuolelta.','oba':'Vie verta reiden lähentäjälihaksiin ja lonkkanivelen seutuun. Kulkee lantion seinämää pitkin peittyneen aukon läpi.','ipa':'Vie verta välilihaan ja ulkoisiin sukuelimiin. Kiertää istuinkärjen takaa välilihaan.',
'ejv':'Tuo verta päänahasta ja kasvojen sivulta solislaskimoon. Näkyy usein kaulan sivulla ihon alla.','sciatic':'Kehon paksuin hermo. Hermottaa reiden takaosan sekä säären ja jalkaterän.','tibial':'Hermottaa pohkeen ja jalkapohjan.','cfibular':'Kiertää pohjeluun kaulan; puristuu siinä helposti.','radial':'Ojentaa kyynärpäätä, rannetta ja sormia; vaurio aiheuttaa roikkuvan ranteen.','axillary':'Hermottaa hartialihaksen.','mcn':'Hermottaa hauislihaksen.','saphenous':'Säären sisäsivun tuntohermo.',
'ductus':'Kehon suurin imutie. Kuljettaa imunesteen alaraajoista, vatsasta ja vasemmasta ylävartalosta vasempaan laskimokulmaan kaulan tyvessä.',
'imu_aortta':'Suodattavat imunestettä, joka tulee alaraajoista, lantiosta, munuaisista ja kiveksistä.','imu_kainalo':'Suodattavat käsivarresta, rinnasta ja yläselästä tulevaa imunestettä.','imu_kaula':'Suodattavat päästä ja kaulasta tulevaa imunestettä. Turpoavat usein nielutulehduksessa.','imu_kyynar':'Suodattavat kädestä ja kyynärvarresta tulevaa imunestettä.','imu_lantio_sisa':'Suodattavat lantion elimistä ja pakarasta tulevaa imunestettä.','imu_lantio_ulko':'Suodattavat nivusista ja alaraajasta tulevaa imunestettä.','imu_leuanalus':'Suodattavat suusta, hampaista ja kasvojen etuosasta tulevaa imunestettä.','imu_nivus':'Suodattavat alaraajasta, ulkoisista sukuelimistä ja alavatsan ihosta tulevaa imunestettä. Voivat tuntua terveelläkin.','imu_paa':'Suodattavat päänahasta, korvista ja kasvojen sivulta tulevaa imunestettä.','imu_polvitaive':'Suodattavat jalkaterästä ja säärestä tulevaa imunestettä.','imu_suolilieve':'Suodattavat ohutsuolesta tulevaa imunestettä, jossa kulkevat myös ruoan rasvat.','imu_valikarsina':'Suodattavat keuhkoista, henkitorvesta ja ruokatorvesta tulevaa imunestettä.',
'tarsus_yla':'Tukeva sidekudoslevy, joka pitää yläluomen muodossa. Sen sisällä ovat luomirauhaset.','tarsus_ala':'Tukeva sidekudoslevy, joka pitää alaluomen muodossa. Sen sisällä ovat luomirauhaset.'}
N={'imu_kyynar':('Kyynärtaipeen ja olkavarren imusolmukkeet','Nodi lymphoidei cubitales et brachiales'),'imu_leuanalus':('Leuanalusimusolmukkeet','Nodi submandibulares et submentales'),'imu_lantio_ulko':('Ulommat lonkkaimusolmukkeet ja peittyneen aukon solmukkeet','Nodi iliaci externi et obturatorii'),'imu_aortta':('Aortan viereiset imusolmukkeet','Nodi lumbales')}
from leikkaus import NERVE
OT=' (luettu vain hakukoneen otteena)'
LAH=lambda y:{'sea':'https://search.bvsalud.org/gim/resource/en/sea-220072'+OT,'ult':'https://pmc.ncbi.nlm.nih.gov/articles/PMC4239776'+OT}.get(y[:3],y.replace(' (luettu vain hakukoneen otteesta, sivua ei saatu auki)',OT))
clean=lambda t:t.replace(' (oma oletus)','').replace(' (oma oletus kaulan solmukkeiden mukaan)','');fi=lambda x:f'{x:.1f}'.replace('.',',')
T={};VI=json.load(open('../../viitteet/puute_malli.json'))
for id,(v,f,c,inf) in G.items():
    r=R[id];k=re.sub(r'_[LR]$','',id);b=k if k in D else k.split('_')[0];n,l=N.get(k,(r['n'],r['l']));mi=None;V=[dict(x) for x in VI[id]]
    if k in NERVE: mi=f"Hermon runko on mallinnettu, koska aineistosta puuttui osa siitä. Kulku on Z-Anatomy-atlaksesta sovitettuna tämän kehon luihin ja hermohaaroihin, paksuus julkaistuista mitoista: {r['mitat']}. Ohuet haarat ovat aiemmasta aineistosta."
    elif k in('sga','iga','oba','ipa'): mi=f"Kulku on Z-Anatomy-atlaksesta sovitettuna tämän kehon luihin. Paksuus on julkaistuista mitoista: {r['mitat']}."
    elif k=='ejv': mi='Kulku ja paksuus ovat Z-Anatomy-atlaksesta, jossa suoni on piirretty käsin. Läpimitta kasvaa 2,6 millimetristä 5,0 millimetriin.'
    elif k=='ductus_thoracicus': mi=f"Mallinnettu julkaistuista mitoista: {r['mitat']}. Avointa kolmiulotteista mallia ei löytynyt. Alaosa kulkee tässä noin 2 cm keskilinjan oikealla puolella, tavallisesti lähempänä keskilinjaa."
    elif k.startswith('imu_'):
        ly,pi=inf['lyh']/1.1,inf['pit'];m=r['mitat'].split('; toteutunut')[0];own='oma oletus' in m
        mi=f"Mallissa on {inf['n']} solmuketta. Paikat ovat Z-Anatomy-atlaksesta, ja solmukkeet on siirretty vapaaseen tilaan luiden, lihasten ja suonten väliin. "+(f"Koko on arvio, johon ei löytynyt mittausta: noin {fi(ly)} × {fi(pi)} mm." if own else f"Koko on julkaistuista mitoista: {clean(m)}. Mallissa keskimäärin {fi(ly)} × {fi(pi)} mm.")+' Yksittäinen solmuke ei ole kenenkään oikea solmuke.'
        for x in V:
            if x['suure'].startswith('solmukkeita') and not isinstance(x['malli_arvo'],str): x['malli_arvo']=inf['n']+(4 if k=='imu_kaula' else 0)
            if x['suure'].startswith('lyhyt'): x['malli_arvo']=round(ly,1)
        if k.startswith('imu_lantio'): # the number of nodes was brought to this study, so it no longer tests the model
            V[0]['viite_arvo']={'imu_lantio_ulko_L':12.7,'imu_lantio_ulko_R':13.2}.get(id,V[0]['viite_arvo']);V[0]['tulos']='vastaa';V[0]['viite_vaihtelu']={'imu_lantio_ulko_L':'ulommat 6,0, peittyneen aukon 6,7','imu_lantio_ulko_R':'ulommat 5,8, peittyneen aukon 7,4'}.get(id,V[0]['viite_vaihtelu']);V[0]['suure']='solmukkeita puolella';V[0]['huom']=('Ulommat lonkkaimusolmukkeet ja peittyneen aukon solmukkeet yhteensä. ' if 'ulko' in k else 'Yhteiset ja sisemmät lonkkaimusolmukkeet sekä ristiluun edessä olevat yhteensä. ')+'Solmukkeiden määrä on sovitettu tähän tutkimukseen, joten vertailu ei ole riippumaton.'
        if k=='imu_kaula': V[0]['malli_arvo']=inf['n']+4
    else: mi='Muoto on Z-Anatomy-atlaksesta.'
    if k=='ductus_thoracicus':
        for x in V:
            if x['suure'].startswith('pituus'): x['malli_arvo']=round(float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())/10,1)
    if k=='sciatic': V[1].update(viite_arvo=11.6 if r['e']=='R' else 11.5,ryhma='64 alaraajaa, malesialaiset vainajat',src={'t':'A Cadaveric Based Morphometric Analysis of the Sciatic Nerve, 2022'+OT,'u':'https://search.bvsalud.org/gim/resource/en/sea-220072'},tulos='poikkeaa',huom='Mallin hermo on tässä kohdassa leveämpi. Samasta tutkimuksesta on otettu mallin leveys ylempänä, päärynälihaksen kohdalla.')
    out=[]
    for x in V:
        h=x.pop('huom',None);t=x.get('tulos')
        if x.get('viite_arvo') is None and x.get('viite_vaihtelu') is None: x={'suure':x['suure'],'malli_arvo':x['malli_arvo']}
        elif t=='ei viitettä': x['tulos']='Ei suoraan vertailukelpoinen. '+(h or '')
        elif t=='poikkeaa': x['tulos']='Poikkeaa viitteestä. '+(h or '')
        else: x['tulos']='Vastaa viitettä.'+(' '+h if h else '')
        x={a:(b_.strip() if isinstance(b_,str) else b_) for a,b_ in x.items() if b_ is not None};s=x.get('suure','');x['suure']=s[:1].upper()+s[1:]
        if 'src' in x: x['src']=[x['src']]
        for q in('viite_arvo','viite_vaihtelu','malli_arvo'):
            if isinstance(x.get(q),str): x[q]=re.sub(r'(\d)\.(\d)',r'\1,\2',x[q])
        out.append(x)
    T[id]=dict(n=n,l=l,s={'organ':'lig'}.get(r['s'],r['s']),e=r['e'],d=D[b],mo='mitoista' if r['malli']=='mitoista' else 'atlas',mi=mi,lah=[LAH(y) for y in r['src']],vertailu=out)
    if k in NERVE: T[id]['into']=NERVE[k][r['e']=='R']
json.dump(T,open('tiedot.json','w'),ensure_ascii=False,indent=1)
np.savez_compressed('muodot.npz',**{id+'.v':g[0].astype(np.float32) for id,g in G.items()},**{id+'.f':g[1].astype(np.uint16) for id,g in G.items()},**{id+'.c':np.asarray(g[2],np.float32) for id,g in G.items()})
print(len(T),os.path.getsize('tiedot.json'),os.path.getsize('muodot.npz'));print(json.dumps(T['imu_nivus_L'],ensure_ascii=False,indent=1),T['ductus_thoracicus']['vertailu'][1:])
