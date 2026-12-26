from lm import *
O='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split()
L=[('atlas','C1'),('axis','C2')]+[(f'{O[i]} cervical vertebra',f'C{i+1}') for i in range(2,7)]+[(f'{O[i]} thoracic vertebra',f'T{i+1}') for i in range(12)]+[(f'{O[i]} lumbar vertebra',f'L{i+1}') for i in range(5)]+[('sacrum','S')]
def canal():
    r=[]
    for en,k in L:
        v=V(en);m=v[abs(v[:,0]+.5)<2.5]
        # widest empty y-interval on the midline = vertebral canal
        best=None
        for z in np.linspace(m[:,2].min(),m[:,2].max(),24):
            y=np.sort(m[abs(m[:,2]-z)<2.5][:,1])
            if len(y)<4: continue
            g=np.diff(y);j=g.argmax()
            y0,y1=y[j],y[j+1]
            if 9<g[j]<34 and (best is None or (g[j]<best[0])): best=(g[j],z,y0,y1)
        r.append((k,best and tuple(round(float(q),1) for q in best),v.min(0).round().tolist(),v.max(0).round().tolist()))
    return r
if __name__=='__main__':
    for x in canal(): print(x)
