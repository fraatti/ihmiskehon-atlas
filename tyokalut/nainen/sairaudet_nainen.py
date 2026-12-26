"""Puts the `nainen` fields of data/nainen_sairaudet.json into a sairaudet.json, everything else unchanged. Usage: sairaudet_nainen.py path/to/sairaudet.json"""
import json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));p=sys.argv[1];d=json.load(open(p));N={o['id']:o['nainen'] for o in json.load(open(R+'/data/nainen_sairaudet.json'))}
raw=open(p).read();n=0
for c in d['sairaudet']:
    if c['id'] in N:c['nainen']=N.pop(c['id']);n+=1
P=json.load(open(R+'/uusi/data/nainen.json'))['parts'];E={x['en'] for x in P}|{x['en'].split(' ',1)[-1] for x in P if x['en'].startswith(('left ','right '))}|{'uterus','left uterine tube','rectum','cervix','fundus of uterus','anus','urethra','uterine cervix'}
for c in d['sairaudet']:
    o=c.get('nainen') or {}
    if o.get('show') and n:
        for t in {*o['show'],*o.get('ghost',[]),*o.get('hot',[]),*(o.get('sav') or {})}-E:print('nimeä ei ole naisen osissa:',c['id'],t)
ind=1 if raw.startswith('{\n ') else None;json.dump(d,open(p,'w'),ensure_ascii=False,indent=ind,separators=None if ind else (',',':'));print(n,'sairautta päivitetty; tuntematon:',list(N))
