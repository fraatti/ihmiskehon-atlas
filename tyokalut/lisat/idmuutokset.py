import json,numpy as np
S=json.load(open('site/data/sairaudet.json'));Z=np.load('muodot.npz');B={x['id']:x for x in S['sairaudet']};O=[]
KA=['imu_kaula_L','imu_kaula_R'];KY=['imu_kainalo_L','imu_kainalo_R'];NI=['imu_nivus_L','imu_nivus_R'];LE=['imu_leuanalus_L','imu_leuanalus_R']
def add(i,f,new): o=B[i].get(f,[]);O.append(dict(file='data/sairaudet.json',id=i,field=f,old=o,new=new))
def app(i,f,ids): add(i,f,B[i].get(f,[])+[x for x in ids if x not in B[i].get(f,[])])
ALL=KA+LE+KY+['imu_valikarsina','imu_aortta']+NI
app('lymfooma','show',ALL);app('lymfooma','hot',KA+KY+NI);app('lymfooma','nimet',['imu_kaula_L','imu_kainalo_L','imu_nivus_L'])
app('kilpirauhassyopa','show',KA);app('suun_ja_nielun_syopa','show',KA+LE);app('kivessyopa','show',['imu_aortta'])
for i in('kuppa','sukupuolielinten_herpes'):
    V={'Z22f6f':'imu_nivus_R','Zd120c':'imu_nivus_L'}
    for f in('show','hot'): add(i,f,[V.get(x,x) for x in B[i][f]])
    if B[i].get('ghost') is not None: app(i,'ghost',['Z22f6f','Zd120c'])
    for k,m in enumerate(B[i]['marks']):
        if m['osa'] in V:
            C=Z[V[m['osa']]+'.v'].reshape(-1,62,3).mean(1);c=C[np.linalg.norm(C-m['p'],axis=1).argmin()];O.append(dict(file='data/sairaudet.json',id=i,field=f'marks[{k}].osa',old=m['osa'],new=V[m['osa']]));O.append(dict(file='data/sairaudet.json',id=i,field=f'marks[{k}].p',old=m['p'],new=[round(float(q),1) for q in c]))
app('hiv','show',KA+KY+NI)
t=B['lymfooma']['t'];
O.append(dict(file='data/sairaudet.json',id='lymfooma',field='t',old='Mallissa ei ole imusolmukkeita, joten muutos näytetään pernassa, jossa on myös imukudosta.',new='Mallissa muutos näytetään pernassa, jossa on myös imukudosta. Tavallisimmat turpoavien imusolmukkeiden paikat näkyvät korostettuina.',tapa='osa tekstistä'));assert O[-1]['old'] in t
json.dump(O,open('idmuutokset.json','w'),ensure_ascii=False,indent=1);print(len(O))
