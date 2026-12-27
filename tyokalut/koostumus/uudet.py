import json;from ratkaise import *
T=json.load(open('mh/taulu.json'));n=0
for k,q in T.items(): c=meas(shape(np.array(q['x']),q['m'],q['v']));q['c']={a:float(b) for a,b in c.items()}
json.dump(T,open('mh/taulu.json','w'));print({k:'max %.2f'%max(abs((q['c'][k]-q['t'][k])/SDm[k]) for q in T.values()) for k in SDm})
