from ratkaise import *
def FL(p,L):
    F=5.
    for _ in range(30): F=p/100*float(pred(F,L,AGE)['bmi'][0])
    return F
for p,L,v in((22,16.5,0),(10,16.5,0),(10,22.5,0),(13,22.5,0),(33,25,0)):
    x,m,vv,V,t,c,dT,dS=solve(FL(p,L),L,v);print(p,L,x.round(2),{k:'%.1f'%((c[k]-t[k])/SDm[k]) for k in SDm},'rinta %d'%c['rinta'])
