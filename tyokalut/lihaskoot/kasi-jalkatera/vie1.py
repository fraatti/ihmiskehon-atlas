import sys;sys.argv=['x','hand'];from ker import *;import os
Y=X.copy();n=0
for m in M:
    f='osat/%s.json'%m['id']
    if m['s'] in('artery','vein','nervep','lymf') and os.path.exists(f):
        v=np.array(json.load(open(f))['V']).reshape(-1,3);assert len(v)==m['v'],m['n'];Y[m['v0']:m['v0']+m['v']]=v;n+=1
Y.tofile(W+'/x1');print(n)
