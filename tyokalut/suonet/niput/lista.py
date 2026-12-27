import pickle,sys;from lib import *;from saannot import *
r=[t for t in pickle.load(open('bur_%s.pkl'%sys.argv[1],'rb')) if liikkuu(t[3])];b=[t for t in r if P[t[4]]['s']!='muscle'];m=[t for t in r if P[t[4]]['s']=='muscle' and not saa_lapi(t[3],t[4])]
for q in(b,m):
    print('---')
    for t in sorted(q,key=lambda t:-t[0]*min(t[2],4))[:int(sys.argv[2])]:print('%4d mm %3d p syv %.1f'%t[:3],nm(t[3]),'<',nm(t[4]),t[5])
