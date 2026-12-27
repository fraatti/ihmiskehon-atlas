from lib import *;d=D('d3');g=syn()['kasi 145/90'];v=pose(d.X[sl(SKIN)],d.W[sl(SKIN)],g);f=tri(SKIN);r=[]
for k in range(len(P)):
    y=pose(d.X[sl(k)],d.W[sl(k)],g);m=(y[:,2]>1330)&(np.abs(y[:,0])<100)&(np.abs(y[:,0])>15)&(d.X[sl(k)][:,2]<1475)&(P[k]['s']!='sense')&(k!=SKIN)
    if m.sum():
        z=sd(y[m],v,f)[0]
        if z.max()>.2:r.append((round(float(z.max()),1),nm(k),d.X[sl(k)][m][z.argmax()].round().tolist(),round(float(np.linalg.norm(y[m][z.argmax()]-d.X[sl(k)][m][z.argmax()])),1)))
print(*sorted(r,key=lambda t:-t[0])[:20],sep='\n')
