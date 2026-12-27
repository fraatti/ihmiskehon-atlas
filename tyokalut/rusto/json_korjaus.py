# patches the condition and injury data of a julkaisu folder: json_korjaus.py <julkaisu>/   (only the entries named here)
import json,sys
D=sys.argv[1].rstrip('/')+'/data/'
def load(f): t=open(D+f).read(); return json.loads(t),t
def save(f,j,t): open(D+f,'w').write(json.dumps(j,ensure_ascii=False,separators=(',',':'))+('\n' if t.endswith('\n') else ''))
R=lambda n:'nivelrusto_'+n+'_L'
j,t=load('sairaudet.json'); by={x['id']:x for x in j['sairaudet']}
x=by['polven_nivelrikko']; F,M,U=R('reisiluu_ala'),R('saariluu_sisempi'),R('saariluu_ulompi')
x['show']=['FMA24475','FMA24478','Z13d71','Zf62f8',F,M,U]; x['hot']=[F,M]
x['marks']=[{'osa':F,'p':[51,-76,403.5],'r':15,'k':'kuluma','b':-1.6,'n':'Kulunut nivelrusto','np':[60,-78,405]},{'osa':M,'p':[51.4,-79,402],'r':12,'k':'kuluma','b':-1.4,'n':''}]+[dict(m,osa=M,p=[37.5,-70,392]) for m in x['marks'] if m['k']=='kivi']
x=by['lonkan_nivelrikko']; F=R('reisiluu_paa'); x['show']=['FMA24475',F]; x['hot']=[F]
if R('lonkkamalja') not in x['ghost']: x['ghost'].append(R('lonkkamalja'))
x['marks']=[{'osa':F,'p':[78,-103.5,842],'r':17,'k':'kuluma','b':-1.2,'n':'Kulunut nivelrusto','puoli':'vas'}]+[dict(m,p=[102.5,-103,833.5]) if m['k']=='kivi' else m for m in x['marks'] if m['k']!='kuluma']
x=by['nivelreuma']; import os; K=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/kasi_osat.json')); x['ghost']=[g for g in x['ghost'] if g not in('Z601a6','Z93cc5') and not g.startswith('sormi')]+[k['id'] for k in K if k['old'] in('Z601a6','Z93cc5')]
save('sairaudet.json',j,t)
j,t=load('vammat.json'); by={x['id']:x for x in j['vammat']}
x=by['hiihtajan_peukalo']; x['ghost']=[g for g in x['ghost'] if not g.startswith('peukalo_')]+['peukalo_rysty_'+k+'_L' for k in('lisa','levy','sade')]
x['marks'][0].update(p=[298.3,-139.7,766.8],suunta=[.26,.7,.7],r=6)
x=by['kierukka']
x['marks'][0]['p']=[42,-56,398]
save('vammat.json',j,t)
