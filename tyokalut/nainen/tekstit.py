"""Public texts of the parts: first what the part does, then what the model lacks, last the accuracy. No working notes."""
import re
from scipy.spatial import cKDTree
# sentences that tell how the work was done. The origin of every part is in its source line anyway.
POIS=re.compile(r'^(Rajattu (uudelleen|hänen|naisen)|Irrotettu yhtenäisestä|Aiemmin |Alaosa luettiin|Yläpää (on jatkettu|ulottuu nyt)|Muoto on (rajattu|naisen om|hänen om)|Aivojen suurin osa: ajattelu, tuntoaistimukset|Tekijän rajaama|Pinta on tasoitettu|Kiinnityspää on siirretty|Etupää on rajattu|Mallinnettu täyttämällä|Mallinnettu telaluun|Mallinnettu naisen omasta|Naisten yhteisen lonkkavaltimon|Pituus tässä mallissa|Ristiluu on siirretty|Koko (oikea|vasen) (olka|värttinä|kyynär)luu|Kyynärpää jäi|Isoaivot\.|Vasemman lohkon yläreuna|Ohut lapa on täydennetty|Päälaki on rakennettu|Ihon pinta|Kasvot on puhdistettu)|luettu uudelleen',re.I)
KORJ=[('Pituus noin','Pituus keskiviivaa pitkin on noin'),('Aivokammioita ei ole erikseen, vaan ne on täytetty.','Sivukammiot ovat mallissa oma osansa.')]
ALKU=[(r'Olkaluu_\w_koko','Olkavarren ainoa luu.'),(r'Varttinaluu_\w_koko','Kiertyy kyynärluun ympäri, kun kämmen kääntyy.'),(r'Kyynarluu_\w_koko','Muodostaa kyynärpään kärjen.'),(r'^N_isoaivot','Aivojen suurin osa: ajattelu, muisti, aistit, puhe ja tahdonalaiset liikkeet.'),
 (r'^N_iho$','Kehon suurin elin: suojaa, aistii ja säätelee lämpöä. Pinta on kuvattu makuulla. Oikaistussa muodossa selkäpuoli on laskettu pyöreämmäksi. Kasvoista on poistettu kuvauksessa pään ympärillä olleen narun jäljet, nenä on täydennetty leikekuvista ja piirteitä on hieman pehmennetty. Kaulan sivujen ihopoimu on tasoitettu. Päälaki on täydennetty kallon ja päänahan paksuuden mukaan. Oikeassa reidessä on ihon lovi, joka näkyy hänen kuvissaan.')]
LOPPU=[(r'sarveiskalvo','Mallissa se on himmeä, koska värikalvo ei erottunut kuvista eikä sitä ole keksitty.'),(r'^N_vatsaontelon_rasva','Aukkojen kohdalla ovat suolet ja muut elimet.'),(r'^N_rintarauhanen','Vain osa rauhaskudoksesta erottui kuvista.'),(r'^N_Valilevy_','Levyn reuna on arvio, koska se ei erotu TT-kuvassa terävästi.'),(r'(Olkaluu|Varttinaluu|Kyynarluu)_\w_koko','Kyynärpään kohta on leikekuvista, muu luu TT-kuvasta.'),(r'^N_iskiashermo','Hermon yläosa pakarassa ja lantiossa puuttuu mallista.'),
 (r'^N_(aortta|alaonttolaskimo)$','Pinnan poikittaiset renkaat ovat jälki kuvien leikkeistä.'),(r'Akillesjanne','Mallissa on jänteen vapaa osa. Oikeasti jänne alkaa ylempää lihaksen pinnalta.'),(r'Lapaluu','Luun ohuin kohta on osin arvio.')]
NELI='Yhteinen jänne polvilumpioon puuttuu mallista, joten lihas päättyy ennen polvilumpiota.'
def puhdas(o):
    i=o['id'];q=re.split(r'(?<=[.!?])\s+(?=[A-ZÅÄÖ])',re.sub(r'\s+',' ',o.get('d') or '').strip());tark=''
    t=' '.join(q);m=re.search(r'[Aa]rvioitu tarkkuus (?:noin )?(\d+)[–-](\d+) mm',t)
    if m:tark=f'Arvioitu tarkkuus {m[1]}–{m[2]} mm.'
    m=re.search(r'keskimääräinen läpimitta noin (\d+) mm',t);ontelo=f'Mallissa on suonen ontelo, läpimitta noin {m[1]} mm.' if m else ''
    s=[x for x in q if x and not POIS.search(x) and not re.match(r'Arvioitu tarkkuus|Malli kuvaa suonen onteloa',x)]
    a=next((b for r,b in ALKU if re.search(r,i)),None)
    if a:s=[a]+[x for x in s if x not in a]
    s=[re.sub(r'\bvainaja\w*','naisen',re.sub(r'^Mukana jänneluut\.','Mukana ovat jänneluut.',x)) for x in s]
    s+=[b for r,b in LOPPU if re.search(r,i) and b not in s];s+=[x for x in (ontelo,tark) if x]
    s=' '.join(s)
    for a,b in KORJ:s=s.replace(a,b)
    return s
VALI=[('N_aortta',('N_yhteinen_lonkkavaltimo_R','N_yhteinen_lonkkavaltimo_L'),'Alapäästä puuttuu mallista noin {} mm ennen haarautumista.'),
 ('N_ulompi_lonkkavaltimo_L',('N_reisivaltimo_L',),'Jatko reisivaltimoon puuttuu mallista noin {} mm:n matkalta.'),('N_reisivaltimo_L',('N_ulompi_lonkkavaltimo_L',),'Yläpään ja lonkkavaltimon väliltä puuttuu mallista noin {} mm.'),
 ('N_ulompi_lonkkalaskimo_L',('N_reisilaskimo_L',),'Jatko reisilaskimoon puuttuu mallista noin {} mm:n matkalta.'),('N_reisilaskimo_L',('N_ulompi_lonkkalaskimo_L',),'Yläpään ja lonkkalaskimon väliltä puuttuu mallista noin {} mm.'),
 ('N_M_TricepsBrachii_L',('N_Kyynarluu_L_koko',),'Jänteestä kyynärluuhun puuttuu mallista noin {} mm.')]
def valit(P): # gaps between parts that belong together, measured from the present meshes
    D={p[0]['id']:p for p in P}
    for a,L,t in VALI:
        if a not in D or not all(b in D for b in L):continue
        g=min(cKDTree(D[b][1]).query(D[a][1])[0].min() for b in L)
        if g>3:D[a][0]['d']+=' '+t.format(round(g/5)*5 if g>20 else round(g));print('väli',a,round(g,1))
    if not any('quadriceps' in p[0].get('en','') and 'tend' in p[0].get('en','') for p in P):
        for i,(o,*_) in D.items():
            if any(k in i for k in('RectusFemoris','VastusInter','VastusLat','VastusMed')):o['d']+=' '+NELI
SUURE=[(r', \d+ kohtaa',''),(r'\(mediaani\) \(mm\)','(mediaani, mm)')]
def suure(t):
    for a,b in SUURE:t=re.sub(a,b,t)
    return t
SISAINEN=re.compile(r'omassa leikekuvassa, luuytimestä') # a measure for checking the work, not of the part
HPOIS=re.compile(r'^(Rajaus |TT-kuvaa ei käytetty|Leikekuvia ei käytetty|Koko täsmää|Paikka eroaa|Sijainti eroaa|Ero \d|Sarvet näkyvät|Isoaivojen ylin|Sama mittaustapa|Arvo on mitattu naisen|Mallin arvo on \d+\. prosentti)')
def huom(t):return ' '.join(x for x in re.split(r'(?<=[.!?])\s+(?=[A-ZÅÄÖ0-9])',t) if not HPOIS.search(x))
