from tee import *
K=pickle.load(open(H+'t/polvi_kuvaus.pkl','rb'))
for s,e,x in sides():
    b={k:en(s+' '+n) for k,n in(('fem','femur'),('tib','tibia'),('pat','patella'))}
    for k in b:
        V,F,th,sc=K[s,k]; A=Lap(F,len(V)); f=th-.45
        V2,F2,src=clip(V,F,f); T=th[src[:,0].astype(int)]*(1-src[:,2])+th[src[:,1].astype(int)]*src[:,2]
        V2,F2,u=biggest(V2,F2,n=2 if k=='tib' else 1);T=T[u]
        if k=='tib':
            for nm,sg in(('tibM',1),('tibL',-1)):
                cx=V2[:,0].mean(); m=((V2[F2].mean(1)[:,0]-osa(b['fem']).vertices[lambda_ if False else (osa(b['fem']).vertices[:,2]<440)][:,0].mean())*x*sg<0) ; f3=F2[m];u2,inv=np.unique(f3,return_inverse=True);v3,f3,u3=biggest(V2[u2],inv.reshape(-1,3));add(nm+e,b[k],v3,f3,T[u2][u3],2.2,[b['fem']],.5)
        else: add({'fem':'femD','pat':'pat'}[k]+e,b[k],V2,F2,T,2.2 if k=='fem' else 2.5,[b['tib'],b['pat']] if k=='fem' else [b['fem']],.42 if k=='fem' else .55)
pickle.dump(LAY,open(H+'t/L_polvi.pkl','wb'))
for l in LAY: print(l['name'],len(l['F']),'%.1f cm2'%area(l['V'],l['F']),'mean %.2f max %.2f'%(l['T'].mean(),l['T'].max()))
