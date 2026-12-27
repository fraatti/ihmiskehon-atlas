from cl import *
oi=409;hb=22
for id_ in('oba_L','iga_L','ipa_L','sga_L'):
    k=ID[id_]
    for L in center(k):
        C=np.array([l[0] for l in L]);a=sd(C,X[sl(oi)],tri(oi))[0];b=sd(C,X[sl(hb)],tri(hb))[0];print(id_);[print('   ',c.round().astype(int).tolist(),'obt.int %.1f luu %.1f r %.1f'%(x,y,l[1])) for c,x,y,l in zip(C[::2],a[::2],b[::2],L[::2])]
for rx in ('Peittyneen aukon hermo','Peittyneen aukon lask|lantion lask|Sisempi lonkkalaskimo'):
    for k in find(rx,('nervep','vein')):
        if P[k]['e']!='L' and k!=950:continue
        for L in center(k):
            C=np.array([l[0] for l in L]);m=(C[:,2]>805)&(C[:,2]<930)
            if m.sum()>2:
                a=sd(C[m],X[sl(oi)],tri(oi))[0];print(nm(k),[(c.round().astype(int).tolist(),round(float(x),1)) for c,x in zip(C[m],a)][::3])
x=X[sl(hb)];
print('istukka');print([ (nm(k),X[sl(k)].min(0).round().tolist(),X[sl(k)].max(0).round().tolist()) for k in (409,306)])
