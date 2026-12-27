from lib import *;d=D('d0');X=d.X;xs=X[sl(SKIN)];fs=tri(SKIN)
# occupancy maps: rows y, columns x ; I inside skin, letters of parts
def mp(z,x0=-60,x1=60,y0=-215,y1=-100,h=4):
    gx=np.arange(x0,x1+1,h);gy=np.arange(y0,y1+1,h);G=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2);Q=np.c_[G,np.full(len(G),z)].astype(float);o=np.abs(wn(Q,xs,fs))>.5;c=np.where(o,'.',' ')
    for ch,ks in L.items():
        for k in ks:
            q=X[sl(k)];m=np.abs(q[:,2]-z)<2.5
            for x,y,_ in q[m]:
                i=int(round((x-x0)/h));j=int(round((y-y0)/h))
                if 0<=i<len(gx) and 0<=j<len(gy): c[j*len(gx)+i]=ch
    print('z',z)
    for j in range(len(gy)):print('%5d '%gy[j],''.join(c.reshape(len(gy),-1)[j]))
L=dict(m=[i for i,p in enumerate(P) if p['s']=='muscle'],b=[i for i,p in enumerate(P) if p['s']=='bone'],u=[i for i,p in enumerate(P) if p['s']=='uro' and 'deferent' not in (p['en'] or '')],V=[948,949],a=[829,830],v=[933,935],d=[1213,1214],n=[1105,1106])
print([(i,nm(i)) for i in L['u']])
for z in (800,785,770,760,750,740,730,720):mp(z)
