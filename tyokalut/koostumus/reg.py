# regressions of girths (% of stature) on FMI and LMI (kg/m2): NHANES men 20-59
import numpy as np,json,csv
def wls(y,X,w,ok):
    ok=ok&np.isfinite(y)&np.isfinite(X).all(1)&(w>0);A=X[ok];b=y[ok];v=w[ok];s=np.sqrt(v);q=np.linalg.lstsq(A*s[:,None],b*s,rcond=None)[0];r=b-A@q;m=(v*b).sum()/v.sum()
    return q,1-(v*r*r).sum()/(v*(b-m)**2).sum(),np.sqrt((v*r*r).sum()/v.sum()),int(ok.sum())
f0,l0,a0=7.5,19.,40.
def D(F,L,a): f=F-f0;l=L-l0;return np.stack([np.ones_like(f),f,l,f*f,l*l,f*l,(a-a0)/10],1)
R=np.load('../data/nh.npy');K=['age','wtm','W','H','bmi','waist','thigh','calf','tri','sub','fat','lean','tfat','tlean','bmd'];c={k:R[:,i] for i,k in enumerate(K)}
h=c['H']/100;F=c['fat']/1000/h**2;L=c['lean']/1000/h**2;w=c['wtm'];O={}
dxa=(c['fat']+c['lean'])/1000;ok=np.abs(c['W']-dxa-2.6)<6
for k in('waist','thigh','calf'): O[k]=wls(c[k]/h,D(F,L,c['age']),w,ok)
for k in('tri','sub'): O[k]=wls(c[k],D(F,L,c['age']),w,ok)
O['bmi']=wls(c['bmi'],D(F,L,c['age']),w,ok)
t=np.genfromtxt('../data/zen/raw.xls',names=True,delimiter='\t');t=t[t['GENDER']==1];b=t['BMI'];F2=t['TOFM']/100*b;L2=t['TOLM']/100*b;H2=t['Height']/100
O['arm']=wls(t['ARMC']/H2,D(F2,L2,t['Age']),t['WTMEC2YR'],np.ones(len(t),bool));O['waist2']=wls(t['WAISTC']/H2,D(F2,L2,t['Age']),t['WTMEC2YR'],np.ones(len(t),bool))
# hip: men 2017-2023, on BMI, waist, arm
N='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_nh/';q=[]
for y,s in(('2017-2020','2017'),('2021-2023','2021')):
    d={int(float(r['SEQN'])):r for r in csv.DictReader(open(N+f'NHANES_{s}_DEMO.csv'))}
    for r in csv.DictReader(open(N+f'NHANES_{y}_body_measures.csv')):
        p=d.get(int(float(r['SEQN'])))
        if not p or float(p['RIAGENDR'])!=1: continue
        z=[float(r.get(k) or 0) for k in('BMXBMI','BMXHT','BMXWAIST','BMXHIP','BMXARMC')]+[float(p['RIDAGEYR'] or 0),float(p.get('WTMEC2YR') or p.get('WTMECPRP') or 0)]
        if min(z[:5])>0 and 20<=z[5]<60: q.append(z)
q=np.array(q);hh=q[:,1]/100;X=np.stack([np.ones(len(q)),q[:,0],q[:,2]/hh,q[:,4]/hh,q[:,5]/10],1);O['hip']=wls(q[:,3]/hh,X,q[:,6],np.ones(len(q),bool))
if __name__=='__main__':
    for k,v in O.items(): print(k,v[0].round(3),'R2 %.2f SD %.2f n %d'%v[1:])
def pred(F,L,a=40.):
    F=np.atleast_1d(F).astype(float);L=np.atleast_1d(L).astype(float);d=D(F,L,np.full(len(F),a));o={k:d@O[k][0] for k in('waist','thigh','calf','tri','sub','bmi','arm','waist2')}
    o['hip']=np.stack([np.ones(len(F)),o['bmi'],o['waist'],o['arm'],np.full(len(F),a/10)],1)@O['hip'][0];return o
if __name__=='__main__':
    ff=F/ (F+L); print('corr F,L',np.corrcoef(F[np.isfinite(F)],L[np.isfinite(F)])[0,1])
    for n,(a,b) in dict(ref=(6,18),typ=(7.5,19),ob=(12,21),lean=(3,18.5),big=(3.5,25)).items(): print(n,{k:round(float(v[0]),1) for k,v in pred(a,b).items()})
