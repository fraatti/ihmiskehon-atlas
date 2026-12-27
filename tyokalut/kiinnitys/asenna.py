#!/usr/bin/env python3
# asenna.py <site folder>: adds the attachment areas, nerve and artery routes and bone points to a copy of the site. Safe to run twice.
import sys,os,shutil,json
D=sys.argv[1].rstrip('/'); S=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'uusi')
def sub(f,pairs):
    p=os.path.join(D,f); s=open(p,encoding='utf8').read()
    for a,b in pairs:
        if b in s: continue
        n=s.count(a)
        if n!=1: sys.exit(f'{f}: kohta löytyi {n} kertaa: {a[:80]}')
        s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
sub('atlas.js',[
 ("F = await features({T, core,","const ctx = {T, core,"),
 ("nainen:nainen.on && nainen.conditions});","nainen:nainen.on && nainen.conditions}; F = await features(ctx); Object.defineProperties(ctx, {exploded:{value:() => ex}, pick:{value:pick}}); if (!nainen.on) (window.requestIdleCallback || (f => setTimeout(f, 1500)))(() => import('./kiinnitys.js').then(k => k.start(ctx, F)).catch(() => {}), {timeout:4000});"),
])
sub('toiminnot.js',[
 ("  function ask2() {const L =","  QS.kohta = ['Luiden kohdat', () => false]; // kiinnitys.js\n  function ask2() {if (qset === 'kohta') {q = null; return panelQuiz();} F.kohtaPois?.(); const L ="),
 ("  function quizView() {stop();","  function quizView() {stop(); if (qset === 'kohta') return;"),
 ("function panelQuiz(msg, ok) {const b = T_.visa,","function panelQuiz(msg, ok) {if (qset === 'kohta' && F.kohta) return F.kohta(T_.visa, () => chips(Object.entries(QS).map(([k, v]) => [k, v[0]]), qset, k => {qset = k; quizView(); ask2();})); const b = T_.visa,"),
])
c=open(os.path.join(S,'kiinnitys.css'),encoding='utf8').read(); p=os.path.join(D,'atlas.css'); s=open(p,encoding='utf8').read(); m='/* attachment areas, nerve'
if m in s:
    i=s.index(m); j=s.index('#labels em.vaara{color:#ff9d8f}',i)+len('#labels em.vaara{color:#ff9d8f}'); s=s[:i]+c.rstrip()+s[j:]
else: s=s.rstrip()+'\n'+c
open(p,'w',encoding='utf8').write(s)
shutil.copy(os.path.join(S,'kiinnitys.js'),D)
for f in os.listdir(os.path.join(S,'data')): shutil.copy(os.path.join(S,'data',f),os.path.join(D,'data'))
t=os.path.join(S,'tietoa_lisays.json')
if os.path.exists(t):
    p=os.path.join(D,'data/tietoa.json'); d=json.load(open(p,encoding='utf8')); L=json.load(open(t,encoding='utf8'))
    for o in d['osiot']: o['t']=[a for a in o['t'] if a not in L.get('_pois',[])] # sentences that are no longer true
    for o in d['osiot']:
        x=L.get(o['id'])
        if not x: continue
        for a in x.get('t',[]):
            if a not in o['t']: o['t'].append(a)
        for a in x.get('src',[]):
            if not any(b['u']==a['u'] and b['t']==a['t'] for b in o.setdefault('src',[])): o['src'].append(a)
    json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('valmis',D)
