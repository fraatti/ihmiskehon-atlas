import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
import disp,pickle,json,numpy as np
H=disp.H;R=pickle.load(open(H+'res.pkl','rb'));V,F,DA=R['AV'],R['AF'],R['DA']
disp.PLACE.update(arm65=(disp.rg['humL'],(disp.rg['ulnaL']+disp.rg['radL'])/2,.65,60));disp.FB=F;a,b=disp.meas(V),disp.meas(V+DA);print('atlas girths',{k:(round(float(a[k])),round(float(b[k]/a[k]),3)) for k in a})
A=json.load(open(H+'nhanes_men.json'));B=json.load(open(H+'nhanes_men_2017_2023.json'))
ag={'20-29':25,'30-39':35,'40-49':45,'50-59':55,'60-69':65,'70-79':75,'80-85':83}
C={'ika':list(ag.values()),'huom':'NHANES, miehet, painotetut keskiarvot cm; poikkileikkaus, ei seuranta'}
for n,k in(('reisi','BMXTHICR'),('pohje','BMXCALF'),('vyotaro','BMXWAIST'),('paino_kg','BMXWT'),('pituus','BMXHT')): C[n]=[A[g][k][0] for g in ag]
C['olkavarsi_2015_2018']=[34.1,35.9,35.6,34.8,34.4,33.2,30.8]
C['vyotaro_2015_2018']=[94.2,102.6,104.1,105.1,107.3,107.4,104.3]
C['lantio_2017_2023']=[B[g if g!='80-85' else '80-99']['BMXHIP'][0] for g in ag]
# signed scale of ika.npz disp per age: (g(age)-g(30)) / (g(83)-g(30)), g(30) linear between 25 and 35
w={}
for k in('reisi','pohje','vyotaro','olkavarsi_2015_2018','lantio_2017_2023'):
    g30=(C[k][0]+C[k][1])/2;w[k]=[round((x-g30)/(C[k][-1]-g30),2) for x in C[k]]
C['paino_siirtymalle']=w;json.dump(C,open(H+'kayrat.json','w'),ensure_ascii=False,indent=1);print(w)
L=[('MakeHuman/MPFB2 base mesh ja kohteet (young/old male), Anny-paketista','https://github.com/naver/anny','Data CC0 1.0 Universal (src/anny/data/mpfb2/LICENSE.md); koodi Apache-2.0'),
('MakeHuman, assets','https://github.com/makehumancommunity/makehuman','CC0 1.0 Universal (LICENSE.ASSETS.md)'),
('NHANES 1999-2006, Patel ym. koottu aineisto: reisi, pohje, vyötärö','https://github.com/chiragjp/nhanes_scidata','NHANES on Yhdysvaltain liittovaltion julkinen aineisto; koosterepossa ei lisenssitiedostoa'),
('Fryar ym. 2021, Anthropometric Reference Data 2015-2018, Vital Health Stat 3(46): olkavarsi, vyötärö','https://pubmed.ncbi.nlm.nih.gov/33541517/','Public domain ("All material appearing in this report is in the public domain")'),
('NHANES 2013-2023 mittaustiedostot (peilattu): lantio, olkavarsi, vyötärö','https://github.com/dkettchen/trans_standard_sizing','NHANES on Yhdysvaltain liittovaltion julkinen aineisto'),
('Three-dimensional analysis of modeled facial aging and sexual dimorphism, Sci Rep 2022, taulukko 3','https://pmc.ncbi.nlm.nih.gov/articles/PMC9759541/','CC BY 4.0'),
('Niemitz ym. 2007, Human ears grow throughout the entire lifetime (tiivistelmä)','https://pubmed.ncbi.nlm.nih.gov/18196763/','Vain mittaluvut käytetty'),
('Norwood 1975, Male pattern baldness: classification and incidence','https://pubmed.ncbi.nlm.nih.gov/1188424/','Vain luokittelun järjestys käytetty')]
json.dump([dict(t=t,u=u,lisenssi=l) for t,u,l in L],open(H+'LAHTEET.json','w'),ensure_ascii=False,indent=1)
