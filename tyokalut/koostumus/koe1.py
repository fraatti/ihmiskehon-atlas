from mitta import *;from kentta import *;import igl
z=np.load('mh/kasvu.npz');g=Grid(z['O'],z['h'],z['M'].shape[:3]);M=spread(z['M'],z['used']);V=spread(z['V'],z['used']);np.savez('mh/levitetty.npz',M=M,V=V,O=z['O'],h=z['h'])
b=meas(SK)
for m in(-.6,.5,1.): q=meas(SK+m*g.at(M,SK));print('m',m,{k:'%d→%d'%(b[k],q[k]) for k in b})
for v in(1,3): q=meas(SK+v*g.at(V,SK));print('v',v,{k:'%d→%d'%(b[k],q[k]) for k in b if k in('vyotaro','vyo_kapein','rinta','lantio')})
vol=lambda v,f:(v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum()/6e3
import re
for r in('^left (vastus|rectus femoris)','left.*(semitend|semimemb|biceps fem)','left.*adductor (long|brev|mag)','left.*pectoralis major|of left pect','left.*latiss','left.*delt','left.*biceps br','left.*triceps br','left.*trap','left soleus|left.*gastroc','left.*rectus abd','left.*gluteus max'):
    a=c=0
    for p in P:
        if p['s']=='muscle' and re.search(r,p['en'] or ''): v,f=part(p);a+=vol(v,f);c+=vol(v+g.at(M,v),f)
    print(r,round(a),round(c/a,2) if a else None)
sv=lambda d:vol(SK+d,SF)/1e3
print('skin litres',sv(0),'M',sv(g.at(M,SK)),'V',sv(g.at(V,SK)))
