"""Diameters of the aorta measured from the current mesh (level cuts, scan position, diameter of a circle with the same area, mean of 1 mm steps); writes data/omat_rivit.json. Reference rows are taken from the earlier checked version (Rogers 2013)."""
import json,numpy as np,trimesh
R='/tmp/claude-0/s/453578437598/scratchpad/kat/nainen/'
z=np.load(R+'osat_mallinnetut/N_aortta.npz');m=trimesh.Trimesh(z['v'],z['f'],process=True)
def mitta(a,b,sel):
    q=[]
    for h in np.arange(a,b+.5):
        for d in m.section(plane_normal=[0,0,1],plane_origin=[0,0,h]).discrete:
            x,y=d[:-1,0],d[:-1,1];A=abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())/2
            if A>30 and sel(y.mean()):q.append(2*(A/np.pi)**.5)
    print(a,b,len(q),round(np.mean(q),1),round(min(q),1),round(max(q),1));return round(float(np.mean(q)),1)
V=[mitta(1280,1298,lambda y:y<40),mitta(1280,1298,lambda y:y>40),mitta(1012,1035,lambda y:1)] # level of the pulmonary arteries; below the renal veins
old=next(p for p in json.load(open(R+'vanhat/uusi_v_012731/data/nainen.json'))['parts'] if p['id']=='N_aortta')['vertailu'];out=[]
for o,v in zip(old,V):
    o=dict(o,malli_arvo=v,huom='Laskettu poikkileikkauksen pinta-alasta. Mitattu vainajasta.');o['tulos']='vastaa' if abs(v-o['viite_arvo'])<=.2*o['viite_arvo'] else 'poikkeaa';out.append(o);print(o['suure'],v,o['viite_arvo'],o['tulos'])
json.dump({'N_aortta':out},open(R+'data/omat_rivit.json','w'),ensure_ascii=False,indent=1)
