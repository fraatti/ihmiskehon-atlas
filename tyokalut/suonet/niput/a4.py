import p1,cl;from lib import *;d1=D('d1');d2=D('d2')
for dd in(d1,d2):
    cl.X=dd.X;cl.d=dd
    for k in (838,912):print(k,[(l[0].round().astype(int).tolist(),round(l[1],1)) for l in cl.center(k,0)[0] if 790<l[0][2]<862])
    for i in(436,437):
        x=dd.X[sl(i)];m=x[:,2]<400;z=sd(x[m],dd.X[sl(82 if i==436 else 83)],tri(82 if i==436 else 83))[0];print(i,'luun sisällä %.1f %% syvin %.1f'%((z<0).mean()*100,-z.min()))
