import json,numpy as np,re,subprocess
from scipy.optimize import least_squares
c=np.cos;r=np.radians;H=1201.4 # 70 kg * 9.81 * 1.75 m
A=lambda C1,C2,C3,th:C1*H*c(C2*(r(th)-C3))
k=1.6;T=[ # k: men with four years of strength training against untrained men, knee straightening (Maden-Wilkinson 2020: +60 %). Hip straightening bent to 90-110 degrees: lifters took 3.59 Nm/kg with each hip in a deadlift at 70-85 % of their greatest load (Choe 2021), so the greatest is 3.59/.775*70 = 324 Nm; no k, they were trained. The hip is that bent when the bar leaves the floor
 ('polvi ojennus 65',dict(hF=85,kF=65),('kF',-1),k*A(.163,1.258,1.133,65),1),('polvi ojennus 30',dict(hF=85,kF=30),('kF',-1),k*A(.163,1.258,1.133,30),.5),
 ('polvi koukistus 30',dict(hF=85,kF=30),('kF',1),k*A(.087,.869,.522,30),3),('polvi koukistus 60',dict(hF=85,kF=60),('kF',1),k*A(.087,.869,.522,60),2),
 ('lonkka ojennus 0',dict(hF=0,kF=20),('hF',-1),k*A(.161,.958,.932,0),.2),('lonkka ojennus 50',dict(hF=50,kF=45),('hF',-1),k*A(.161,.958,.932,50),1),('lonkka ojennus 90',dict(hF=90,kF=60),('hF',-1),324,3),('lonkka ojennus 110',dict(hF=110,kF=95),('hF',-1),324,3),
 ('lonkka koukistus 0',dict(hF=0,kF=20),('hF',1),k*A(.113,.738,-.214,0),1),('lonkka koukistus 45',dict(hF=45,kF=45),('hF',1),k*A(.113,.738,-.214,45),.5),
 ('lonkka loitonnus',dict(hF=0),('hA',-1),k*115,1),('lonkka lähennys',dict(hF=0),('hA',1),k*93,1),
 ('nilkka ojennus 0',dict(kF=0,nF=0),('nF',-1),k*155,1),('nilkka ojennus polvi 90',dict(hF=60,kF=90,nF=0),('nF',-1),k*155/1.17,.5),('nilkka koukistus -10',dict(nF=-10),('nF',1),k*A(.033,1.51,-.187,-10),1),
 ('olka loitonnus 60',dict(aE=60,aP=0),('aE',1),k*67,1),('olka lähennys 60',dict(aE=60,aP=0),('aE',-1),k*87,1),('olka koukistus 90',dict(aE=90,aP=90),('aE',1),k*77.2,1),('olka koukistus 160',dict(aE=160,aP=90),('aE',1),k*43.2,.7),('olka ojennus 60',dict(aE=60,aP=90),('aE',-1),k*154,.4),('olka vaaka eteen',dict(aE=90,aP=45),('aP',1),k*128,.4),('olka vaaka taakse',dict(aE=90,aP=45),('aP',-1),k*54,.4),
 ('kyynärpää koukistus 100',dict(eF=100,pS=-80),('eF',1),k*69,1),('kyynärpää ojennus 85',dict(eF=85,aE=45,aP=80),('eF',-1),k*64,1),
 ('selkä ojennus',dict(sFE=-20),('sFE',1),440,1),('selkä koukistus',dict(sFE=0),('sFE',-1),297,1)]
G=['^vas','^recfem','^(bflh|semi)','^bfsh','^glmax','^(iliacus|psoas)','^(sart|tfl)','^addmag','^(addl|addb|grac)','^(glmed|glmin|piri)','^(gas|soleus)','^(tibpost|fhl|fdl|per)','^(tibant|edl|ehl)','^DELT1','^DELT2','^DELT3','^PEC','^(LAT|TMAJ)','^CORB','^TRI','^ANC','^(BIC|BRA$|BRD)','^(IL_|LTp|MF_|QL)','^(rect_abd|EO|IO)','^Ps','^SUPSP']
json.dump([dict(n=n,q=q,dir=d,t=t,w=w) for n,q,d,t,w in T],open('voimatavoitteet.json','w'))
subprocess.run(['node','voimat_vie.mjs'],check=True)
M=json.load(open('voimat_m.json'));g=lambda b:next((i for i,x in enumerate(G) if re.search(x,b)),None)
B=np.zeros((len(M),len(G)));f=np.zeros(len(M))
for i,m in enumerate(M):
    for b,v in m['m'].items():
        j=g(b)
        if j is None:f[i]+=k*v
        else:B[i,j]+=v
w=np.array([m['w'] for m in M])**.5;t=np.array([m['t'] for m in M])
pri=np.log(np.array([.6*k/1.4]*13+[2.,2.]+[k]*7+[2]*3+[k]));pri[15]=np.log(k*3.5)
# weak pull towards the source model's own proportions inside the limb
sg=np.array([.5]*len(G));sg[13:15]=.12;sg[15]=.4
def res(x): return np.r_[w*np.log((B@np.exp(x)+f)/t)*8,(x-pri)/sg]
s=least_squares(res,pri).x
# strengths of the same muscle row as in the source, only one number per group
K={G[i]:round(float(np.exp(s[i])),2) for i in range(len(G))}
P=B@np.exp(s)+f;old=B@np.ones(len(G))*1.4+f
for i,m in enumerate(M):print(m['n'].ljust(28),'mitattu*k %4.0f'%t[i],'malli %4.0f'%P[i],'lähde*1.4 %4.0f'%old[i])
print(K);json.dump(K,open('kertoimet.json','w'))
