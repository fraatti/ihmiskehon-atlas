import json,sys
a,b=[json.load(open(f))['parts'] for f in sys.argv[1:3]]
s=lambda q,k:sum(p[k] for p in q)/3
print('fine %d -> %d (+%d), light %d -> %d (+%d), bytes +%d'%(s(a,'f'),s(b,'f'),s(b,'f')-s(a,'f'),s(a,'f1'),s(b,'f1'),s(b,'f1')-s(a,'f1'),sum(sum(p['b'])for p in b)-sum(sum(p['b'])for p in a)))
A={p['id']:p for p in a}
for t in('peukalo_','Z13d71','Zf62f8','nivelrusto_'):
  f=lambda q:[sum(p[k] for p in q if p['id'].startswith(t))/3 for k in('f','f1')]
  print(t,f(a),f(b))
