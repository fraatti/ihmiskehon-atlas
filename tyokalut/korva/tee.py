import trimesh,numpy as np,pickle,json,subprocess;from scipy.spatial import cKDTree
S='/tmp/claude-0/s/453578437598/scratchpad/korva/';side,best,B=pickle.load(open(S+'sovitus.pkl','rb'));Q,T=best[0][3],best[0][4];Y=pickle.load(open(S+'sisakorva.pkl','rb'));L=lambda n:(lambda m:(np.asarray(m.vertices),np.asarray(m.faces)))(trimesh.load(S+f'm/ETA/{n}.ply'))
src=open(S+'../kat/nainen/skriptit/nainen_koosta.py').read();i=src.index('def fn(v,f)');j=src.index('def clean(v,f)');rng=np.random.default_rng(3);SPH=rng.normal(size=(4000,3));SPH/=np.linalg.norm(SPH,axis=1)[:,None];ns={'np':np,'S':SPH};exec(src[i:j],ns);vn,ao=ns['vn'],ns['ao']
W='Muoto on mitattu toisen ihmisen ohimoluusta (OpenEar, kartiokeila-TT ja 0,1 mm:n leikekuvat) ja sovitettu tämän kehon ohimoluuhun. Paikka on arviolta 2–3 mm:n tarkkuudella oikea.';RW=W+' Oikea korva on vasemman peilikuva.'
K=[('kaytava','Ulkoinen korvakäytävä','Meatus acusticus externus','sense','Johtaa äänen korvalehdestä tärykalvolle. Osa näyttää käytävän ontelon.',L('External_Auditory_Canal'),1800,'external auditory canal'),
('tarykalvo','Tärykalvo','Membrana tympanica','sense','Ohut kalvo korvakäytävän pohjalla. Värähtelee äänen tahdissa ja liikuttaa vasaraa.',L('Tympanic_Drum'),2600,'tympanic membrane'),
('vasara','Vasara','Malleus','sense','Kuuloluista uloin. Sen varsi on kiinni tärykalvossa.',L('Malleus'),2600,'malleus'),
('alasin','Alasin','Incus','sense','Keskimmäinen kuuloluu. Siirtää värähtelyn vasarasta jalustimeen.',L('Incus'),2600,'incus'),
('jalustin','Jalustin','Stapes','sense','Kehon pienin luu. Sen levy painaa eteisikkunaa ja siirtää värähtelyn sisäkorvan nesteeseen.',L('Stapes'),2600,'stapes'),
('eteinen','Sisäkorvan eteinen','Vestibulum','sense','Sisäkorvan keskiosa. Sen soikea ja pyöreä rakkula aistivat painovoiman suunnan ja suoraviivaisen liikkeen.',Y['eteinen'],2600,'vestibule of inner ear'),
('kaari_etu','Etummainen kaarikäytävä','Canalis semicircularis anterior','sense','Aistii pään nyökkäävää ja sivulle kallistuvaa kiertoliikettä.',Y['etummainen'],2400,'anterior semicircular canal'),
('kaari_sivu','Sivuttainen kaarikäytävä','Canalis semicircularis lateralis','sense','Aistii pään kääntymistä sivulta toiselle.',Y['sivuttainen'],2000,'lateral semicircular canal'),
('kaari_taka','Takimmainen kaarikäytävä','Canalis semicircularis posterior','sense','Aistii pään nyökkäävää ja sivulle kallistuvaa kiertoliikettä. Hyvänlaatuisessa asentohuimauksessa irronneet kiteet ovat useimmiten tässä käytävässä.',Y['takimmainen'],2600,'posterior semicircular canal'),
('simpukka_etei','Simpukan eteiskäytävä','Scala vestibuli','sense','Simpukan ylempi nestekäytävä. Jalustimen liike etenee sitä pitkin simpukan kärkeen. Simpukkatiehyt ei erotu omana osanaan.',Y['eteiskaytava'],4200,'scala vestibuli of cochlea'),
('simpukka_tary','Simpukan täryontelokäytävä','Scala tympani','sense','Simpukan alempi nestekäytävä, joka palaa simpukan kärjestä simpukkaikkunaan.',L('Scala_Tympani'),3800,'scala tympani of cochlea'),
('kuulohermo','Kuulo-tasapainohermo','N. vestibulocochlearis','nervep','Vie kuulo- ja tasapainotiedon sisäkorvasta aivorunkoon. Mallissa on hermon ohimoluussa kulkeva osa.',L('Cochlear_Vestibular_Nerve'),3000,'vestibulocochlear nerve'),
('kasvohermo','Kasvohermo ohimoluussa','N. facialis','nervep','Kasvojen ilmelihasten hermo kulkee mutkitellen ohimoluun läpi aivan välikorvan vieressä. Mallissa on hermon ohimoluussa kulkeva osa.',L('Facial_Nerve'),3000,'facial nerve in temporal bone'),
('taryjanne','Täryjänne','Chorda tympani','nervep','Kasvohermon ohut haara, joka kulkee tärykalvon takana. Tuo makuaistimukset kielen etuosasta.',L('Chorda_Tympani'),1400,'chorda tympani')]
out=[]
for k,n,l,s,d,(v,f),nt,en in K:
    v=v@Q.T+T;v.astype('<f4').tofile(S+'t.v');f.astype('<u4').tofile(S+'t.i')
    subprocess.run(['node','-e',f"""const fs=require('fs');import('{S}../npm/node_modules/meshoptimizer/index.module.js').then(async({{MeshoptSimplifier:M}})=>{{await M.ready;const r=f=>new Uint8Array(fs.readFileSync('{S}'+f)).buffer;const v=new Float32Array(r('t.v'));let m=[0,0,0];for(let i=0;i<v.length;i++)m[i%3]+=v[i]*3/v.length;for(let i=0;i<v.length;i++)v[i]-=m[i%3];const a=M.simplify(new Uint32Array(r('t.i')),v,3,{nt*3},.12,['ErrorAbsolute']),b=M.simplify(a[0],v,3,{nt//3*3},.4,['ErrorAbsolute']);fs.writeFileSync('{S}t.a',a[0]);fs.writeFileSync('{S}t.b',b[0]);console.log('{k}',a[0].length/3,a[1].toFixed(3),b[0].length/3)}})"""],check=True)
    a=np.fromfile(S+'t.a','<u4').reshape(-1,3).astype(int);b=np.fromfile(S+'t.b','<u4').reshape(-1,3).astype(int);u=np.unique(np.r_[a.ravel(),b.ravel()]);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));out.append([k,n,l,s,d,en,v[u],mp[a],mp[b]])
from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
g=1.;J=[];O=[];at=0
def ao20(v,f,n): # shading in the scale of the ear: everything is enlarged 12 times
    return ao(RM(trimesh.Trimesh(v*12,f,process=False)),v*12,n,28,45)
for sd in('L','R'):
    D=[]
    for k,n,l,s,d,en,v,a,b in out:
        v=v.copy()
        if sd=='R':v[:,0]*=-1;a=a[:,::-1];b=b[:,::-1]
        m=trimesh.Trimesh(v,a,process=False)
        if m.is_watertight and m.volume<0:a=a[:,::-1];b=b[:,::-1]
        D.append((k,n,l,s,d,en,v,a,b))
    smp=[trimesh.sample.sample_surface(trimesh.Trimesh(x[6],x[7],process=False),2500,seed=1)[0] for x in D];t=[cKDTree(x) for x in smp]
    for q,(k,n,l,s,d,en,v,a,b) in enumerate(D):
        nn=vn(v,a);A=np.round(ao20(v,a,nn)*255).clip(40,255).astype(np.uint8);C=[]
        for r in range(len(D)):
            if r!=q:
                dd=t[r].query(smp[q])[0];c=dd<.45
                if c.sum()>=6:C.append((int(c.sum()),r,smp[q][c].mean(0).round(1).tolist()))
        J.append(dict(id=f'korva_{k}_{sd}',n=n,l=l,s=s,d=d,e=sd,en=en,mi=RW if sd=='R' else W,v=len(v),f=len(a)*3,f1=len(b)*3,c=[[r,*p] for _,r,p in sorted(C,reverse=True)]));O.append((v.astype('<f4').tobytes(),np.round(nn*127).astype(np.int8).tobytes(),A.tobytes(),a.astype('<u4').tobytes(),b.astype('<u4').tobytes()))
json.dump(J,open(S+'uudet.json','w'),ensure_ascii=False);open(S+'uudet.bin','wb').write(b''.join(b''.join(x) for x in O));print(sum(j['v'] for j in J),sum(j['f'] for j in J)//3)
for j in J[:14]:print(j['n'],[J[c[0]]['n'] for c in j['c']])
