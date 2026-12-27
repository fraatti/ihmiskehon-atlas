import p1,cl;from lib import *;d=D('d2');cl.X=d.X;cl.d=d
print([(l[0].round().astype(int).tolist(),round(l[1],1)) for l in cl.center(839,0)[0] if 790<l[0][2]<862]);print([(l[0].round().astype(int).tolist(),round(l[1],1)) for l in cl.center(913,0)[0] if 790<l[0][2]<862])
