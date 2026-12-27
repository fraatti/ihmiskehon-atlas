#!/usr/bin/env python3
"""korjaa.py <site folder>: larger male samples for the joint limits (liike.js, toiminnot.js, data/tietoa.json).
Exact replacements only; every one must match exactly once. Running it again changes nothing."""
import sys, json, os
root = sys.argv[1]; todo = {}
def rep(f, pairs):
    p = os.path.join(root, f); s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        if b in s: continue
        if s.count(a) != 1: sys.exit(f'{f}: expected 1 match, found {s.count(a)}: {a[:80]}')
        s = s.replace(a, b)
    todo[p] = s
U = 'https://pmc.ncbi.nlm.nih.gov/articles/'
# --- limits
rep('liike.js', [
 ("// Measured range of men, mean and SD (deg) at each end, in the signs of DOF. Mostly Moromizato 2016 (42 men, moved by the examiner); forearm Zwerus 2019, wrist to the side PMC6692155, neck PMC5808011, lower back Dreischarf 2014, big toe PMC4512018.",
  "// Measured range of young men (about 18-39 years), mean and SD (deg) at each end, in the signs of DOF; both sides averaged where given. Mostly Moromizato 2016 (42 men, moved by the examiner); forearm Zwerus 2019 (60 men 18-39, moved by the examiner, SD from the 95 % CI), hip rotation Han 2015 (117 men, sitting, moved by the examiner), wrist to the side PMC6692155 (15 men, forearm neutral), neck PMC5808011 (10 men, own movement), lower back Dreischarf 2014 (79 men 20-39), elbow bending stays with the 42 men: Zwerus gives 151 instead of 141, but then the forearm sinks 10 mm into the biceps of this body; big toe PMC4512018 (32 people, 15 of them men). Trunk rotation (sAR) has no entry: the chest is one rigid piece here, so the limit is the model's own."),
 ("pS:[[-94,5.9], [86,4.4]]", "pS:[[-93.1,6.6], [84.7,6.1]]"),
 ("wD:[[-37.2,10.2], [23.2,11.6]]", "wD:[[-35.1,11.5], [23.4,10]]"),
 ("hR:[[-46.7,7.6], [37.1,6.5]]", "hR:[[-43.2,8.6], [41.4,7.5]]"),
 ("sFE:[[-25.7,8.8], [54.1,9]]", "sFE:[[-24.9,9.4], [54.8,9.1]]"),
 ("// hyperextension measured in hypermobile people: elbow PMC11795088 (median), knee PMC13661152 (Beighton 6 or more)",
  "// hyperextension measured in hypermobile people, men and women together: elbow PMC11795088 (median of 11, 6 men), knee PMC13661152 (Beighton 6 or more, 13 people, under anaesthesia)"),
])
# --- source names, same in both files
N = {'PMC6555111': 'Zwerus 2019, kyynärvarren kierto, 60 miestä (18–39 v)',
     'PMC6692155': 'Fan 2019, ranteen taivutus sivuille, 15 miestä',
     'PMC5808011': 'Kaulan liikkuvuus, 10 miehen vertailuryhmä',
     'PMC4280226': 'Dreischarf 2014, alaselän liikkuvuus, 79 miestä (20–39 v)',
     'PMC4512018': 'Otter 2015, isovarpaan ojennus, 32 ihmistä, joista 15 miehiä'}
OLD = {'PMC6555111': 'Zwerus 2019, kyynärvarren kierto', 'PMC6692155': 'Ranteen taivutus sivuille, 15 miestä',
       'PMC4280226': 'Dreischarf 2014, alaselän liikkuvuus', 'PMC4512018': 'Isovarpaan ojennus'}
NEW = [('Han 2015, lonkan kierto, 117 miestä', U + 'PMC4339156/'),
       ('Reynolds 2009, kaulan liikkuvuus, 100 ihmistä, joista 51 miehiä (vertailu)', U + 'PMC2899663/'),
       ('Shin 2013, lannerangan kierto röntgenkuvauksessa, 8 ihmistä, joista 7 miehiä', U + 'PMC3843802/')]
js = lambda t, u: "{t:'%s', u:'%s'}" % (t, u)
anchor = js(N['PMC5808011'], U + 'PMC5808011/')
rep('toiminnot.js',
 [(js(OLD[k], U + k + '/'), js(N[k], U + k + '/')) for k in OLD] +
 [(anchor + ", {t:'Dreischarf", ', '.join([anchor] + [js(*x) for x in NEW]) + ", {t:'Dreischarf"),
  ("kuten yliliikkuvilta on mitattu. Muut nivelet", "kuten yliliikkuvilta on mitattu. Mitatut ryhmät olivat pieniä (11 ja 13 ihmistä), ja niissä oli miehiä ja naisia. Muut nivelet"),
  ("hauras iho, syy kannattaa selvittää lääkärissä.'), srcs(MSRC)",
   "hauras iho, syy kannattaa selvittää lääkärissä.'), el('p', '', 'Selän kierron raja, 20° kummallekin puolelle, on mallin oma eikä mitattu. Koko vartalon kierto oli 42 miehellä keskimäärin 52°. Mallissa rintakehä ei kierry, joten kaikki kierto tapahtuu alaselässä. Oikeasti alaselkä kiertyi mittauksessa noin 12° suuntaansa.'), srcs(MSRC)")])
# --- about page
p = 'data/tietoa.json'; q = os.path.join(root, p)
if os.path.exists(q):
    raw = open(q, encoding='utf-8').read(); d = json.loads(raw); S = {o['id']: o for o in d['osiot']}
    def para(o, a, b):
        for i, t in enumerate(o['t']):
            if b in t: return
            if a in t: o['t'][i] = t.replace(a, b); return
        sys.exit('tietoa.json: text not found: ' + a[:60])
    L, P = S['liike'], S['puutteet']
    para(L, 'nivel pysähtyy rajaan, joka on mitattu miehiltä. Suurin osa rajoista tulee 42 miehen mittauksista.',
            'nivel pysähtyy yleensä rajaan, joka on mitattu nuorilta miehiltä. Suurin osa rajoista tulee 42 miehen mittauksista. Lonkan kierto on mitattu 117 mieheltä, alaselän taivutus 79 mieheltä ja kyynärvarren kierto 60 mieheltä.')
    para(L, 'Yliliikkuvien miesten omia mittauksia muista nivelistä ei löytynyt.',
            'Luvut tulevat 11 ja 13 ihmisen ryhmistä, joissa oli miehiä ja naisia. Pelkkien yliliikkuvien miesten mittauksia ei löytynyt.')
    para(P, 'Osa liikerajoista perustuu pieniin ryhmiin. Ranteen taivutus sivuille on mitattu 15 mieheltä ja kaulan liike 10 mieheltä.',
            'Osa liikerajoista perustuu pieniin ryhmiin. Ranteen taivutus sivuille on mitattu 15 mieheltä ja kaulan liike 10 mieheltä. Kaulan kierto oli 100 ihmisen mittauksessa yhtä suuri, 66° suuntaansa. Kaulan sivutaivutus oli 40°, kun mallissa se on 45°. Selän kierrolle ei ole mitattua rajaa, koska rintakehä ei mallissa kierry.')
    for o in (L, P):
        for s in o['src']:
            for k in N:
                if k in s['u']: s['t'] = N[k]
        have = {s['u'] for s in o['src']}; add = [{'t': t, 'u': u} for t, u in (NEW if o is L else NEW[1:2]) if u not in have]
        i = next(i for i, s in enumerate(o['src']) if 'PMC5808011' in s['u']) + 1; o['src'][i:i] = add
    todo[q] = json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else '')
    if json.dumps(json.loads(raw), ensure_ascii=False, separators=(',', ':')) != raw.rstrip('\n'): print('note: tietoa.json was reformatted')
for f, s in todo.items(): open(f, 'w', encoding='utf-8').write(s)
print('ok', *[os.path.relpath(f, root) for f in todo])
