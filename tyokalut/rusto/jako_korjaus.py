# after the split: views, search words and lists of the injuries, diseases and pain map: python3 -I jako_korjaus.py <julkaisu>   (can be run again)
import sys,json,os
J=sys.argv[1].rstrip('/')+'/'; K=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'jako_osat.json')))
SIB={}
for k in K: SIB.setdefault(k['old'],[]).append(k['id'])
HOT={'Z600a9':['Z600a9','nilkka_kanta_pohje_L'],'Z2c246':['Z2c246','ac_side_L','ac_levy_L','korppi_kartio_L','korppi_trapetsi_L'],'Zeffd7':['Zeffd7','si_etu_L']}
def add(L,T):
    out=[]
    for x in L: out+=[y for y in T.get(x,[x]) if y not in out]
    return out
def dump(o): return json.dumps(o,ensure_ascii=False,separators=(',',':'))
for f,top,keys in(('vammat','vammat',('show','ghost','hot')),('sairaudet','sairaudet',('show','ghost','hot')),('kipu','syyt',('lahde',))):
    s=open(J+f'data/{f}.json').read(); o=json.loads(s);
    for x in o[top]:
        for q in keys:
            if x.get(q):
                n=add(x[q],{k:HOT.get(k,v) for k,v in SIB.items()} if q in('hot','lahde') else SIB)
                if n!=x[q]:
                    a,b=dump(x[q]),dump(n); key=dump(q)+':'; i=s.index(f'"id":"{x["id"]}"',s.index(f'"{top}":')); j=s.find(key+a,i); assert j>=0,(f,x['id'],q); s=s[:j]+key+b+s[j+len(key+a):]; print(f,x['id'],q,len(x[q]),'->',len(n))
    json.loads(s); open(J+f'data/{f}.json','w').write(s)
f=J+'atlas.js'; s=open(f).read()
a="/^(Kainalo|Olkanivelen|Olkalisäkkeen|Hartiapunos$)/.test(p.n)"; b="/^(Kainalo|Olkanivelen|Olkalisäk|Korppilisäkkeen|Olkaluun poikittainen|Lapaluun (ylempi|alempi) poikittainen|Hartiapunos$)/.test(p.n)"
if b not in s: assert s.count(a)==1; s=s.replace(a,b)
a="/^(Eturisti|Takaristi|Polv|Sisempi nivelk|Ulompi nivelk)/"; b="/^(Eturisti|Takaristi|Polv|Sisempi nivelk|Ulompi nivelk|Ylemmän sääri-pohje)/"
if b not in s: assert s.count(a)==1; s=s.replace(a,b)
# the Latin name of the heel cord only: other ligaments of the heel bone also have "calcane" in their names
a='/calcane/i.test(p.l)'; b='/^Tendo calcaneus/i.test(p.l)'
if b not in s: assert s.count(a)==1; s=s.replace(a,b)
open(f,'w').write(s)
f=J+'haku.js'; s=open(f).read()
if 'NILKKASITEET' not in s:
    W="*(nivel|sivu|tuki)?(siteet|side|siteen|sidetta)$"
    s=s.replace('export const LAY = [',"""const NILKKASITEET = ['etummainen tela-pohje', 'kanta-pohje', 'takimmainen tela-pohje', 'nilkan kolmioside', 'etummainen saari-pohje', 'takimmainen saari-pohje', 'poikittainen saari-pohje', 'nilkan nivelkapseli'];
const JALKASITEET = ['jousiside', 'pitka jalkapohjaside', 'lyhyt jalkapohjaside', 'haarautuva side', 'telaluun ja', 'kantaluun ja', 'kuutioluun ja', 'vaajaluun ja', 'vaajaluiden', 'nilkka- ja jalkapoydan', 'vaaja- ja jalkapoydan', 'jalkapoydanluiden', 'jalkapohjan pinnallinen'];
const VARPAAT = ['isovarpaan', '2. varpaan', '3. varpaan', '4. varpaan', 'pikkuvarpaan'], VARVASSITEET = VARPAAT.flatMap(s => [s + ' tyvinivelen', s + ' keskinivelen', s + ' karkinivelen']);
const KYYNARSITEET = ['kyynarnivelen varttinaluun puoleinen', 'kyynarnivelen kyynarluun puoleinen', 'varttinaluun rengasside', 'kyynarnivelen nelikulmainen', 'kyynarvarren vino side'];
const OLKASITEET = ['olkanivelen ylempi kapseliside', 'olkanivelen keskimmainen kapseliside', 'olkanivelen alempi kapseliside', 'korppilisakkeen ja', 'olkaluun poikittainen side'], ACSITEET = ['olkalisakkeen ja solisluun', 'olkalisake-solisluunivelen', 'korppilisakkeen ja solisluun'];
const SCSITEET = ['rintalasta-solisluunivelen', 'rintalastan ja solisluun', 'kylkiluun ja solisluun', 'solisluiden valinen'], LONKKASITEET = ['suoliluu-reisiluuside', 'istuinluu-reisiluuside', 'hapyluu-reisiluuside'];
const LANTIOSITEET = ['risti-suoliluunivelen', 'lannenikaman ja suoliluun', 'risti-istuinkyhmyside', 'risti-istuinkarkiside', 'ristiluun ja hantaluun'], POLVISITEET = ['eturistiside', 'takaristiside', 'polven sisempi sivuside', 'polven ulompi sivuside', 'polven vino', 'polven kaareva', 'polven poikittainen', 'polvilumpion janne', 'polvilumpion sisempi', 'polvilumpion ulompi', 'ylemman saari-pohje'];
export const LAY = [""",1)
    s=s.replace('  [/^kives/,',f"""  [/^nilkan? {W}/, NILKKASITEET],
  [/^(nilkan (ulko|ulkosivun )(siteet|side)|ulkosivun siteet)$/, NILKKASITEET.slice(0, 3)],
  [/^(fta|atfl)$/, ['etummainen tela-pohje']], [/^(fc|cfl)$/, ['kanta-pohje']], [/^(ftp|ptfl)$/, ['takimmainen tela-pohje']],
  [/^(syndesmoosi|saari-pohjeluusi(de|teet))$/, ['etummainen saari-pohje', 'takimmainen saari-pohje', 'poikittainen saari-pohje']],
  [/^(deltaside|deltasiteet|deltoideus|kolmioside)$/, ['nilkan kolmioside']],
  [/^(jalkateran?|jalan|jalkapohjan) {W}/, JALKASITEET],
  [/^(lisfranc)/, ['vaaja- ja jalkapoydan', 'nilkka- ja jalkapoydan']], [/^(spring ligament|jousiligamentti)$/, ['jousiside']],
  [/^(varpaan|varpaiden) {W}/, VARVASSITEET],
  ...VARPAAT.map(s => [new RegExp('^' + s.replace('.', '\\\\.') + ' {W}'), [s + ' tyvinivelen', s + ' keskinivelen', s + ' karkinivelen']]),
  [/^kyynar(paan|nivelen)? {W}/, KYYNARSITEET], [/^(ucl)$/, ['kyynarnivelen kyynarluun puoleinen']], [/^(rengasside)$/, ['varttinaluun rengasside']],
  [/^(olkapaan|olkanivelen|olan) {W}/, [...OLKASITEET, ...ACSITEET]],
  [/^(ac|ac-nivelen|ac-nivel|olkalisakkeen|olkalisake-solisluunivelen) *(siteet|side)?$/, ACSITEET], [/^(sc|sc-nivelen|sc-nivel|rintalastan|solisluun) *(siteet|side)?$/, SCSITEET],
  [/^(korppi-solisluuside|korppi-solisluusiteet)$/, ['korppilisakkeen ja solisluun']], [/^(korppi-olkalisakeside)$/, ['korppilisakkeen ja olkalisakkeen']],
  [/^(lonkan|lonkkanivelen|lonkka) {W}/, LONKKASITEET],
  [/^(lantion|ristiluun|si-nivelen|si|risti-suoliluunivelen) {W}|^risti-suoliluusiteet$/, LANTIOSITEET],
  [/^polven? {W}/, POLVISITEET], [/^(patellan?|polvilumpion) (tukikalvot?|siteet|retinakulum)$/, ['polvilumpion sisempi', 'polvilumpion ulompi']],
  [/^kives/,""",1)
    assert s.count('NILKKASITEET')>=3
    open(f,'w').write(s)
print('valmis')
