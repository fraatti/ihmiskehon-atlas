# Layers of a tooth and the carved lower jaw, packed for lisaa.mjs.
import trimesh,numpy as np,json,subprocess,glob;from scipy.spatial import cKDTree;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
S='/tmp/claude-0/s/453578437598/scratchpad/hammas/';H=S+'../tark/hampaat/valmis/';m=json.load(open(S+'../site/data/osat.json'));P=m['parts']
src=open(S+'../kat/nainen/skriptit/nainen_koosta.py').read();i=src.index('def fn(v,f)');j=src.index('def clean(v,f)');rng=np.random.default_rng(3);SPH=rng.normal(size=(4000,3));SPH/=np.linalg.norm(SPH,axis=1)[:,None];ns={'np':np,'S':SPH};exec(src[i:j],ns);vn,ao=ns['vn'],ns['ao']
def simp(v,f,n1,n2,err=.05): # full and light triangle lists on shared points
    v=np.ascontiguousarray(v,'<f4');v.tofile(S+'t.v');np.ascontiguousarray(f,'<u4').tofile(S+'t.i')
    subprocess.run(['node','-e',f"""const fs=require('fs');import('{S}../npm/node_modules/meshoptimizer/index.module.js').then(async({{MeshoptSimplifier:M}})=>{{await M.ready;const r=f=>new Uint8Array(fs.readFileSync('{S}'+f)).buffer;const v=new Float32Array(r('t.v')),i=new Uint32Array(r('t.i'));const a=M.simplify(i,v,3,{n1}*3,{err},[ 'ErrorAbsolute'])[0],b=M.simplify(a,v,3,{n2}*3,.4,['ErrorAbsolute'])[0];fs.writeFileSync('{S}t.a',a);fs.writeFileSync('{S}t.b',b)}})"""],check=True)
    a=np.fromfile(S+'t.a','<u4').reshape(-1,3).astype(int);b=np.fromfile(S+'t.b','<u4').reshape(-1,3).astype(int);u=np.unique(np.r_[a.ravel(),b.ravel()]);mp=np.zeros(len(v),int);mp[u]=np.arange(len(u));return v[u],mp[a],mp[b]
import manifold3d as mf
def kerros(z): # layers that share a border must not overlap: each is cut by the ones that win over it
    M_=lambda k:(lambda t:(t.invert() if t.volume<0 else 0,mf.Manifold(mf.Mesh64(np.asarray(t.vertices,float),np.asarray(t.faces,np.uint64))))[1])(trimesh.Trimesh(z['v_'+k],z['f_'+k]))
    o=dict(z);D={k:M_(k) for k in('kiille','hammasluu','ydin','juurisementti','juurikalvo')};print([str(x.status()) for x in D.values()] if any('No' not in str(x.status()) for x in D.values()) else 'ok',[round(x.volume(),1) for x in D.values()],end=' -> ')
    q=trimesh.Trimesh(z['v_hammasluu'],z['f_hammasluu']).split(only_watertight=False);q=max(q,key=lambda x:abs(x.volume));q.volume<0 and q.invert();D['hammasluu']=mf.Manifold(mf.Mesh64(np.asarray(q.vertices,float),np.asarray(q.faces,np.uint64))) # the solid body without its hollow
    D['hammasluu']=D['hammasluu']-D['ydin']-D['juurisementti']-D['kiille'];D['juurisementti']-=D['kiille'];D['juurikalvo']=D['juurikalvo']-D['juurisementti']-D['hammasluu']-D['kiille'];print([round(x.volume(),1) for x in D.values()])
    for k in('hammasluu','juurisementti','juurikalvo'):
        c=[x for x in D[k].decompose() if x.volume()>.2];r=[x.to_mesh64() for x in c];q=np.cumsum([0]+[len(x.vert_properties) for x in r]);o['v_'+k]=np.vstack([np.asarray(x.vert_properties)[:,:3] for x in r]);o['f_'+k]=np.vstack([np.asarray(x.tri_verts).astype('i8')+a for x,a in zip(r,q)]).astype('u4')
    return o
CC='Pereira ym. 2020, neljän hampaan mikrotomografia, CC BY 4.0 https://doi.org/10.5281/zenodo.3877625';ZE='Sender ja Strait, viisaudenhampaan mikrotomografia, CC0 https://doi.org/10.5281/zenodo.8111165'
KIIN=['Coolidge 1937, juurikalvon paksuuden mittaukset','Zander ja Hürzeler 1958, juurisementin paksuuden mittaukset']
KULMA=['Buti ym. 2017, kiilteen paksuus https://doi.org/10.1016/j.jhevol.2017.08.009','Arılı-Öztürk ym. 2024, juuren seinämän paksuus https://doi.org/10.7759/cureus.56974','Soumboundou ym. 2026, hammasytimen tilavuus https://doi.org/10.7759/cureus.109325']
T=[('second_molar','lower','2. poskihammas','second secondary molar',ZE,'viisaudenhampaasta'),('central_incisor','lower','keskimmäinen etuhammas','central secondary incisor',CC,'alaetuhampaasta'),('lateral_incisor','lower','sivuetuhammas','lateral secondary incisor',CC,'alaetuhampaasta'),('canine','upper','kulmahammas','secondary canine',None,'')]
L=[('kiille','Hammaskiille','Enamelum','tooth','Kehon kovin kudos. Peittää hampaan kruunun eikä uusiudu, koska sitä tuottaneet solut katoavat hampaan puhjetessa.','enamel',2600,700),
('hammasluu','Hammasluu','Dentinum','tooth','Muodostaa hampaan rungon kiilteen ja juurisementin alla. Siinä kulkee ohuita kanavia hammasytimeen, ja siksi paljastunut hammasluu vihloo.','dentine',5200,1300),
('ydin','Hammasydin','Pulpa dentis','tooth','Hampaan sisällä oleva pehmytkudos, jossa on verisuonia ja hermoja. Jatkuu juurikanavaa pitkin juuren kärkeen.','dental pulp',1600,500),
('juurisementti','Juurisementti','Cementum','tooth','Ohut luun kaltainen kerros juuren pinnalla. Juurikalvon säikeet kiinnittyvät siihen.','cementum',2400,700),
('juurikalvo','Juurikalvo','Desmodontium','lig','Noin 0,2 millimetrin paksuinen sidekudoskerros, joka ripustaa hampaan hammaskuoppaan ja vaimentaa puremisen iskuja.','periodontal ligament',2400,700)]
J=[];O=[];ix={p['en']:q for q,p in enumerate(P)}
for sd in('left','right'):
  for key,ul,tn,ten,src_,mist in T:
    z=dict(np.load(H+('rakennettu' if key=='canine' else 'muovattu')+f'_{sd}_{ul}_{key}.npz'));z.update(np.load(H+f'rakennettu_kiinnitys_{sd}_{ul}_{key}.npz'));z=kerros(z);tk=ix[f'{sd} {ul} {ten} tooth'];jaw=146 if ul=='lower' else 157 if sd=='left' else 156;b0=len(J);D=[]
    for k,n,l,s,d,en,n1,n2 in L:
        v,a,b=simp(z['v_'+k],z['f_'+k],n1,n2,.03);t=trimesh.Trimesh(v,a,process=False)
        if t.volume<0:a=a[:,::-1];b=b[:,::-1]
        D.append(trimesh.sample.sample_surface(t,3000,seed=1)[0]);nn=vn(v,a);A=np.full(len(v),235,np.uint8)
        if k in('kiille','hammasluu'):A=np.round(ao(RM(trimesh.Trimesh(v*6,a,process=False)),v*6,nn,28,45)*255).clip(150,255).astype(np.uint8)
        if k in('juurisementti','juurikalvo'):mi='Kerros on mallinnettu hampaan juuren pinnalle mitattujen keskipaksuuksien mukaan.';lah=KIIN
        elif key=='canine':mi='Kulmahampaan sisärakenteesta ei löytynyt avointa kuvausta. Kerrokset on mallinnettu julkaistujen mittojen mukaan.';lah=KULMA
        else:mi=f'Rakenne on mitattu toisen ihmisen {mist} mikrotomografialla ja muovattu tämän hampaan ulkomuotoon.'+(' Oikea hammas on vasemman peilikuva.' if sd=='right' else '');lah=[src_]
        J.append(dict(id=f'hammas_{key}_{ul}_{k}_{"L" if sd=="left" else "R"}',n=n+', '+('alaleuan ' if ul=='lower' else 'yläleuan ')+tn,l=l,s=s,d=d,e='L' if sd=='left' else 'R',en=en+f' of {sd} {ul} {ten}',mi=mi,lah=lah,ham=tk,v=len(v),f=len(a)*3,f1=len(b)*3,c=[]))
        O.append((v.astype('<f4').tobytes(),np.round(nn*127).astype(np.int8).tobytes(),A.tobytes(),a.astype('<u4').tobytes(),b.astype('<u4').tobytes()))
    for x,y in((0,1),(1,2),(1,3),(3,4)):
        dd,q=cKDTree(D[y]).query(D[x]);c=dd<.5;pt=D[x][c].mean(0).round(1).tolist() if c.any() else D[x].mean(0).round(1).tolist();J[b0+x]['c'].append([b0+y,*pt]);J[b0+y]['c'].append([b0+x,*pt])
    J[b0+4]['luu']=[jaw,*D[4].mean(0).round(1).tolist()]
json.dump(J,open(S+'uudet.json','w'),ensure_ascii=False);open(S+'uudet.bin','wb').write(b''.join(b''.join(x) for x in O));print(len(J),sum(j['v'] for j in J),sum(j['f'] for j in J)//3)
# lower jaw with sockets
raw=np.fromfile(S+'raw.bin','u1');at=json.load(open(S+'kohdat.json'))['146'];p=P[146] if 0 else None
nv=(at['f']-at['v'])//16;R=raw[at['v']:at['f']].reshape(-1,16);V0=R[:,:6].copy().view('<u2').reshape(-1,3)/65535*m['sc']+np.array(m['lo'])
z=np.load(S+'leuka_146.npz');v,a,b=simp(z['v'],z['f'],15000,3000,.06);t=trimesh.Trimesh(v,a,process=False)
if t.volume<0:a=a[:,::-1];b=b[:,::-1]
# hard edges: split points where faces meet at more than 50 degrees
fnn=np.cross(v[a[:,1]]-v[a[:,0]],v[a[:,2]]-v[a[:,0]]);nn=vn(v,a);d,q=cKDTree(V0).query(v);N=R[q].copy()
N[:,:6]=np.round((v-np.array(m['lo']))/m['sc']*65535).astype('<u2').view('u1').reshape(-1,6);N[:,8:11]=np.round(nn*127).astype('i1').view('u1')
F0=raw[at['f']:at['f']+0+(json.load(open(S+'kohdat.json'))['156']['v']-at['f'])].copy().view('<u4').reshape(-1,3).astype(int);inn=cKDTree(trimesh.sample.sample_surface(trimesh.Trimesh(V0,F0,process=False),400000,seed=1)[0]).query(v)[0]>.35;A=ao(RM(t),v,nn,28,45);N[inn,6]=np.minimum(N[inn,6],np.round(A[inn]*255).clip(60,255));print('leuka',len(v),len(a),len(b),'sisäpintaa',inn.mean(),'tavut 6,7,11,15',[np.unique(R[:,k])[:6].tolist() for k in(6,7,11,15)])
N.tofile(S+'leuka.v');a.astype('<u4').tofile(S+'leuka.f');b.astype('<u4').tofile(S+'leuka.f1')
