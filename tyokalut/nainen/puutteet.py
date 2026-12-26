"""The gap list of the female body: every osat_*/puuttuu.json minus what some folder has delivered, in readable groups.
A gap disappears when a part matches it: either by the table KATTAA (gap text -> English or Finnish name of a part) or when every longer word of the gap starts like a word of one part name."""
import re
KATTAA=[(r'^munasarja \(',r'ovary$|^munasarja$'),(r'^munanjohdin',r'(right|left) (uterine|fallopian) tube$'),(r'^virtsanjohdin',r'ureter|virtsanjohdin'),(r'^sigmasuoli',r'sigmoid colon'),(r'^peräaukon ulkoinen',r'external anal sphincter|ulkoinen sulkijalihas'),
 (r'nivelkierukat',r'menisc|kierukka'),(r'^nikamavälilevyt',r'intervertebral dis|välilevy'),(r'^häpyliitoksen rusto',r'pubic symph|häpyliitok'),(r'^kieliluu',r'hyoid|kieliluu'),(r'^maksa$',r'\bliver|^maksa'),(r'^sappirakko',r'gall ?bladder|sappirakko'),(r'^perna$',r'spleen|^perna'),
 (r'^oikean kyynärpään',r'n_olkaluu_r_koko'),(r'^vasen kyynärpää',r'n_olkaluu_l_koko'),(r'^vasemman telaluun',r'left talar cartilage|telaluun nivelrusto'),(r'^polvilumpiojänne',r'patellar (lig|tend)|polvilumpiojänne'),(r'^akillesjänne',r'calcaneal tend|achilles|akillesjänne'),
 (r'^pallea',r'diaphragm|^pallea'),(r'^vatsalihakset',r'rectus abdominis|abdominal oblique|transversus abdominis'),(r'^rintalihakset',r'pectoralis'),(r'^kylkivälilihakset',r'intercostal'),(r'^selän lihakset',r'erector|latissimus|trapezius|longissimus|iliocostal|multifid'),
 (r'^kaulan lihakset',r'sternocleido|scalen'),(r'^hartian ja kiertäjä',r'deltoid|spinatus|subscap'),(r'^olkavarren lihakset',r'biceps brachii|triceps brachii|brachialis'),(r'^kyynärvarren lihakset',r'(flexor|extensor) carpi|brachioradialis|digitorum superficialis'),(r'^käden lihakset',r'pollicis brevis|interosse.*hand|lumbrical.*hand'),
 (r'^puremalihakset',r'masseter|temporalis'),(r'^häntäluulihas(\W|$)',r'coccygeus'),(r'^kilpirauhanen',r'thyroid gland|^kilpirauhanen'),(r'^ruokatorvi',r'o?esophagus'),(r'^ohutsuoli',r'small intestine|jejunum|ileum$|^ohutsuoli'),(r'^haima',r'pancreas'),(r'^imusolmukkeet',r'lymph node'),
 (r'^rintarauhasen',r'mammary|rintarauha'),(r'^ristipunos',r'sacral plexus'),(r'^munasarjan side$',r'ovarian lig'),(r'^munasarjan ripustin',r'suspensory lig'),(r'^ihonalainen rasva erillis',r'subcutaneous fat'),(r'^vatsapaita',r'omentum'),(r'^kohdun leveä',r'broad lig'),(r'^kohdun pyöreä (side|kannatin)',r'round lig')]
# a gap that is partly filled: gap text, a part that fills some of it, what is still missing
OSIN=[(r'^nenän, korvan ja kurkunpään',r'thyroid cartilage','nenän ja korvan rustot'),(r'^silmän sisäosat',r'cornea','silmän värikalvo, verkkokalvo ja silmälihakset'),(r'^ihonalainen rasva kyynär',r'subcutaneous fat','ihonalainen rasva kyynärpäissä, päälaella, käsissä ja jalkaterissä'),(r'^munanjohdin',r'uterine tube and mesosalpinx','munanjohtimet erillisinä (vasemmalla näkyy vyöhyke, jossa johdin kulkee)'),(r'^aortan haarat',r'common carotid artery','munuaisvaltimot ja muut aortan pienet haarat'),(r'^raajojen valtimot',r'femoral.* artery|brachial artery','useimmat raajojen valtimot ja laskimot'),(r'^ääreishermot',r'sciatic nerve','muut ääreishermot kuin iskiashermo sekä hermopunokset'),
 (r'^keuhkoverisuonet',r'pulmonary trunk','sepelvaltimot ja osa keuhkolaskimoista'),(r'^porttilaskimo',r'portal vein','maksan sisäiset suonet'),(r'^aivojen sisäosat',r'thalamus','aivojen muut tumakkeet')]
SKIP=r'^värikalvo ja mustuainen|^kilpiruston vasen|^kannurustot omasta|^ristiluun levyn|\((on|ovat|ovat koukistajien.*) ryhmäs|\((iso ja pieni ovat yhtenä)|ryhmissä\)|osat erillisinä$|^silmän lihakset|^kasvojen ilmelihakset|^munuaisvaltimot$|^oikea reisivaltimo|^vasen reisilaskimo|^olkavarren valtimot|^munasarjan side ja|^ihonalainen rasva päälaella|^munanjohtimen vyöhyke|nivuskanavan osa|^häntäluulihaksen jänteiset|^nivelkierukoiden ohut|varpaan jänneluut|^nänni ja nännipiha|^kallon yksittäiset|^hampaat erikseen|^jalkapöydän luut|^jänneluut|^muut jänteet' # visible in the skin or in a joined part: told as a detail, not as a gap
BASE=['maksa','perna','sappirakko','hiukset ja kynnet'] # checked even if no folder lists them
RYHMAT=[('Suonet',r'valtim|laskim|verisuon|aortan|suonet'),('Hermosto ja aistit',r'hermo|punos|aivo|silmän|hippok|värikalvo'),('Sukuelimet ja rinnat',r'munasarja|munanjoh|kohdu|kohtu|häpyhuul|klitoris|emättimen|eteis|rintarau|nänni'),('Lihakset',r'lihas|lihakset|lihaksen|pallea'),
 ('Nivelsiteet ja jänteet',r'nivelsiteet|jänne|jänteet|luuvälikalvo|side\b|siteet'),('Luut ja rustot',r'luu\b|luut|rusto|kierukat|välilevyt|kyynärpää|kallon|hampaat'),('Muut',r'')]
HEAD=[(r'^(selän|vatsalihakset|rintalihakset|olkavarren)','osa ylävartalon lihaksista'),(r'^munasarja \(','munasarjat'),(r'^munanjohtimet|^munanjohdin','munanjohtimet'),(r'häpyhuulet','ulkosynnyttimet'),(r'^rintarauhasen','rintarauhanen'),(r'^nikamavälilevyt','välilevyt'),(r'nivelkierukat','nivelkierukat'),(r'^ohutsuoli','ohutsuoli'),(r'ääreishermot','useimmat ääreishermot'),(r'raajojen valtimot','useimmat raajojen suonet')]
def gaps(gone,P):
    names=[(o.get('en','')+' | '+o['n']+' | '+o['id']).lower() for o in P];words=[re.findall(r'\w+',o['n'].lower()) for o in P];left=[];seen=set()
    for g in dict.fromkeys([*gone,*BASE]):
        t=g.lower().strip();key=re.sub(r'\(.*?\)','',t).strip()
        if key in seen or re.search(SKIP,t):continue
        rule=next((b for a,b in KATTAA if re.search(a,t)),None);have=any(re.search(b,x) for b in [rule] for n in names for x in n.split(' | ')) if rule else False
        if not rule:w=[x[:max(5,len(x)-3)] for x in re.findall(r'\w+',key) if len(x)>4];have=bool(w) and any(len(n)<=len(w)+1 and all(any(x.startswith(y) for x in n) for y in w) for n in words)
        if have:continue
        g=next((c for a,b,c in OSIN if re.search(a,t) and any(re.search(b,n) for n in names)),g)
        seen.add(key);left+=[g][:g not in left]
    out={}
    for g in left:
        r=next(n for n,q in RYHMAT if re.search(q,g.lower()));out.setdefault(r,[]).append(g[0].lower()+g[1:])
    head=list(dict.fromkeys(h for q,h in HEAD for g in left if re.search(q,g.lower())))
    if 'osa ylävartalon lihaksista' in head and not any(re.search('deltoid|pectoralis|latissimus|rectus abdominis',n) for n in names):head[head.index('osa ylävartalon lihaksista')]='ylävartalon lihakset'
    return [f'{n}: {", ".join(out[n])}' for n,_ in RYHMAT if n in out],head
