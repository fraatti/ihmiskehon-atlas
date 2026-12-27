# views, search words and texts for the new parts: python3 -I uudet_korjaus.py <site> <julkaisu>   (can be run again)
import sys,json
S,J=[a.rstrip('/')+'/' for a in sys.argv[1:3]]
def one(s,a,b,name):
    if b in s: return s
    assert s.count(a)==1,(name,a[:70],s.count(a)); return s.replace(a,b)
f=J+'atlas.js'; s=open(f).read()
if 'selkasiteet:[' not in s:
    s=one(s,"  rintakeha:['Rintakehä', ","  selkasiteet:['Selkärangan siteet', p => /vertebra|atlas|axis|sacrum/.test(p.en) || p.id.startsWith('Välilevy') || /^(selka_|keltaside_|okahaarakeside_)/.test(p.id)],\n  rintakeha:['Rintakehä', ",'view').replace(" || p.id.startsWith('Välilevy')"," || p.n.startsWith('Välilevy ')")
    s=one(s,"selkaranka:[-1,.05,.35], ","selkaranka:[-1,.05,.35], selkasiteet:[-1,.1,-.55], ",'dir')
s=one(s,"(p.r === 'kasi' && ['bone','lig','cart'].includes(p.s) || p.s","(p.r === 'kasi' && ['bone','lig','cart'].includes(p.s) && !/^kasi_/.test(p.id) || p.s",'hand') # the broad sheets of the palm and the back of the wrist would hide the joints
s=one(s,'if (limb) for (const p of P) if (p.m && f(p) && p.rbox',"if (limb) for (const p of P) if (p.id.startsWith('kasi_jannekalvo')) faint.add(p.k); if (limb) for (const p of P) if (p.m && f(p) && p.rbox",'faint') # the sheet of the palm is see-through, so that the muscles under it show
open(f,'w').write(s)
f=J+'haku.js'; s=open(f).read()
if 'SELKASITEET' not in s:
    s=one(s,'export const LAY = [',"""const SORMET = ['etusormen', 'keskisormen', 'nimettoman', 'pikkusormen'], PULLEYT = [...SORMET, 'peukalon'].map(s => s + ' jannetupen');
const SELKASITEET = ['selkarangan etummainen pitkittaisside', 'selkarangan takimmainen pitkittaisside', 'keltaside', 'okahaarakkeiden valinen side', 'okahaarakkeiden karkiside', 'niskaside'];
export const LAY = [
  [/^(pulley(t|n)?|rengassiteet|(sormen|sormien) rengassi(de|teet)|jannetup(pi|en|et)( siteet| side)?|koukistajajanteiden siteet|kiipeilijan sormi)$/, PULLEYT],
  ...['a1', 'a2', 'a3', 'a4', 'a5', 'c1', 'c2', 'c3'].map(k => [new RegExp('^' + k + '[ -]*(pulley|rengasside|ristiside)$'), PULLEYT.flatMap(s => [s + ' rengasside ' + k, s + ' ristiside ' + k])]),
  ...[...SORMET, 'peukalon'].map(s => [new RegExp('^' + s + ' (pulleyt?|rengassi(de|teet)|jannetup(pi|en siteet))$'), [s + ' jannetupen']]),
  [/^(selan|selka|selkarangan|rangan|nikamien) *(nivel)?(siteet|side|siteen|sidetta)$/, SELKASITEET], [/^pitkittaissi(de|teet)$/, SELKASITEET.slice(0, 2)],
  [/^(ligamentum flavum|keltainen side|keltasiteet)$/, ['keltaside']], [/^(okahaarakesi(de|teet)|interspinaali\\w*)( ?side| ?siteet)?$/, ['okahaarakkeiden valinen side', 'okahaarakkeiden karkiside']], [/^(niskajanne|ligamentum nuchae)$/, ['niskaside']],
  [/^(ojentajajanteiden pidakeside|ojentajien retinakulum|ranteen pidakesiteet)$/, ['ojentajien pidakeside', 'koukistajien pidakeside']], [/^(kammenkalvo|palmaariaponeuroosi|dupuytren\\w*)$/, ['kammenen jannekalvo']],
  [/^(sesamluut?|sesamoidiluut?|jänneluut?|janneluut?)$/, ['peukalon kyynarluun puoleinen janneluu', 'peukalon varttinaluun puoleinen janneluu', 'jalan janneluut']],""".replace('jänneluut?|',''),'lay')
open(f,'w').write(s)
P=json.load(open(S+'data/osat.json'))['parts']; f=J+'data/tietoa.json'; raw=open(f).read(); o=json.loads(raw); sec={x['id']:x for x in o['osiot']}; sp=lambda n:f'{n:,}'.replace(',','\u00a0')
for q in sec['mika']['luvut']:
    if q[0]=='Osia mallissa': q[1]=sp(len(P))
    if q[0]=='Luita ja luiden osia': q[1]=str(sum(p['s']=='bone' for p in P))
t=sec['mallinnettu']['t']; new='Sormien koukistajajänteiden rengassiteet ja ristisiteet, peukalon jänneluut sekä värttinäluun ja puolikuuluun väliset siteet on mallinnettu julkaistuista mitoista. Selkärangan siteiden, ojentajien pidäkesiteen ja kämmenen jännekalvon muoto on Z-Anatomy-atlaksesta, ja niiden leveys ja paksuus on sovitettu julkaistuihin mittauksiin. Kaikilla ihmisillä ei ole kaikkia sormien pieniä siteitä. Osan tiedoissa lukee, kuinka usein side löytyi.'
if new not in t: t.append(new)
t=sec['puutteet']['t']
for i,x in enumerate(t):
    x=x.replace('Käden nivelsiteet ovat erillisiä osia, mutta kyynärpään, olkapään, lonkan ja jalkaterän siteistä osa on yhdistetty. ','Useimmat nivelsiteet ovat erillisiä osia. ')
    t[i]=x.replace('Sormien koukistajajänteiden rengassiteet puuttuvat.','Sormien ojentajajänteiden sivunauhat puuttuvat, koska niiden leveydestä ei löytynyt mittausta. Keltaside puuttuu viimeisen lannenikaman ja ristiluun välistä.')
ind=raw.startswith('{\n') or raw.startswith('{ \n'); out=json.dumps(o,ensure_ascii=False,indent=1 if ind else None,separators=None if ', ' in raw[:300] else (',',':')); open(f,'w').write(out+('\n' if raw.endswith('\n') else '')); print('osia',len(P))
