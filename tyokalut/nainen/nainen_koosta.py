"""Collects the female parts of osat_*/ into data/nainen.{v,i,json}: normals, ambient occlusion, contacts. Usage: nainen_koosta.py [--testi]"""
import glob,numpy as np,json,os,sys,re,pickle,time
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/skriptit')
import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
rng=np.random.default_rng(1)
S=rng.normal(size=(4000,3));S/=np.linalg.norm(S,axis=1,keepdims=True)
def fn(v,f):return np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
def vn(v,f):
    n=fn(v,f);r=np.zeros_like(v)
    # angle weighted: independent of how the surface happens to be triangulated
    e=[v[f[:,(k+1)%3]]-v[f[:,k]] for k in range(3)];u=[x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-12) for x in e];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    for k in range(3):
        a=np.arccos(np.clip(-(u[k]*u[k-1]).sum(1),-1,1));np.add.at(r,f[:,k],n*a[:,None])
    return r/(np.linalg.norm(r,axis=1,keepdims=True)+1e-12)
def ao(mi,v,n,N,far):
    out=np.zeros(len(v));m=len(v)
    for k in range(N):
        d=S[(np.arange(m)*7+k*131)%4000]+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True)
        loc,ri,_=mi.intersects_location(v+n*.12+d*.05,d,multiple_hits=False);t=np.linalg.norm(loc-v[ri],axis=1);out[ri]+=np.clip(1-t/far,0,1)**.7
    return 1-out/N
def clean(v,f):
    u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True);f=inv.reshape(-1)[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    ix,inv=np.unique(f,return_inverse=True);return u[ix].astype(float),inv.reshape(-1,3).astype(np.int64)
sys.path.insert(0,R+'/skriptit');import puutteet
POIS={'N_lonkkaluu_L','N_lonkkaluu_R','N_ristiluu','N_hantaluu','N_lonkkavaltimo_L','N_lonkkavaltimo_R','N_lonkkalaskimo_L','N_lonkkalaskimo_R'} # bones come from the Denver set, the iliac vessels from the pelvic set
KUVAUS=[(r'N_C7$','Kaularangan alin nikama. Sen pitkä okahaarake tuntuu niskan tyvessä.'),(r'N_C\d$','Kaularangan nikama. Poikkihaarakkeiden aukoista kulkee nikamavaltimo kohti aivoja (C6–C1).'),
(r'N_T\d+$','Rintarangan nikama. Kylkiluut niveltyvät siihen.'),(r'N_L\d$','Lannerangan nikama. Kookas nikaman runko kantaa ylävartalon painoa.'),
(r'Kammenluu','Kämmenen putkiluu ranneluiden ja sormen tyvijäsenen välissä.'),(r'Tyvijasen','Sormen luista lähimpänä kämmentä. Niveltyy kämmenluuhun rystysessä.'),(r'Keskijasen','Sormen keskimmäinen luu. Peukalossa sitä ei ole.'),(r'Karkijasen','Sormen uloin luu, joka tukee sormenpäätä ja kynttä.'),
(r'_LCL_','Kulkee reisiluusta pohjeluun päähän ja estää säärtä kääntymästä sisäänpäin.'),(r'_MCL_','Kulkee reisiluusta sääriluuhun polven sisäsivulla ja estää säärtä kääntymästä ulospäin.')]
LA=lambda t:re.sub(r'\W+',' ',t.lower().replace('ligamentum','lig')).strip()
MIES={LA(p['l']):p['d'] for p in json.load(open(R+'/uusi0/data/osat.json'))['parts'] if p.get('d') and p.get('l')} # words only, never shapes
def kuvaus(i):return next((t for r,t in KUVAUS if re.search(r,i)),'')
ALT={} # id -> the shape as it was scanned, one point for each point of the corrected shape
def oikaise(P): # osat_korjaus/<id>_oikaistu.npz: a displacement for every point of the raw <id>.npz ("v" there means corrected positions instead)
    for q in sorted(glob.glob(R+'/'+os.environ.get('KORJAUS','osat_korjaus')+'/*_oikaistu.npz')):
        i=os.path.basename(q)[:-13];k=next((k for k,p in enumerate(P) if p[0]['id']==i),None);raw=sorted(glob.glob(f'{R}/osat_*/{i}.npz'),key=lambda p:'osat_korjaus' in p)
        if k is None or not raw:print('oikaisu ilman osaa',i);continue
        z=np.load(q,allow_pickle=False);r=np.load(raw[0],allow_pickle=False)['v'].astype(float);n=next((n for n in ('d','siirto','dv','disp','v',*z.files) if n in z.files and z[n].shape==r.shape),None)
        if n is None:print('oikaisu ei vastaa verkkoa',i,{n:z[n].shape for n in z.files},r.shape);continue
        d=z[n].astype(float)-(r if n=='v' else 0);o,_,_=P[k];v,f=clean(r,np.load(raw[0],allow_pickle=False)['f']);e,j=cKDTree(r).query(v);assert e.max()<.01
        ALT[i]=v.copy();P[k]=(o,v+d[j],f);print('oikaistu',i,'enintään',np.linalg.norm(d,axis=1).max().round(1),'mm')
def load():
    P=[];gone=[];D=sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(R+'/osat_*/osat.json')) # every folder of parts that has an index
    D.sort(key=lambda d:({'osat_luut_lihakset':0,'osat_lantio':1,'osat_iho_elimet':2,'osat_korjaus':9}.get(d,5),d)) # a later folder replaces parts of the same id; the corrections come last
    for d in D:
        p=f'{R}/{d}/osat.json'
        if not os.path.exists(p):print('puuttuu',d);continue
        for o in json.load(open(p)):
            if o['id'] in POIS:continue
            o['d']=o.get('d') or MIES.get(LA(o['l'])) or kuvaus(o['id'])
            q=f'{R}/{d}/{o["id"]}.npz'
            if not os.path.exists(q):print('ei verkkoa',o['id']);continue
            z=np.load(q,allow_pickle=False);v,f=clean(z['v'].astype(float),z['f']);P=[p for p in P if p[0]['id']!=o['id']];P.append((o,v,f)) # the same id again replaces the earlier one
        q=f'{R}/{d}/puuttuu.json'
        if os.path.exists(q):gone+=json.load(open(q))
    oikaise(P);return P,gone
def testi():
    D=pickle.load(open(R+'/data/hra.pkl','rb'));T=lambda v:np.stack([1000*v[:,0],-1000*v[:,2]-60,1000*v[:,1]+795],1);P=[]
    for k,s in(('3d-vh-f-skin','skin'),('VH_F_Pelvis','bone'),('VH_F_Uterus','uro'),('3d-vh-f-mammary-gland-l','uro'),('3d-vh-f-mammary-gland-r','uro'),('VH_F_Knee_L','bone'),('VH_F_Knee_R','bone'),('VH_F_Liver','digest')):
        for i,(n,_,v,f) in enumerate(D[k]):v,f=clean(T(v),f);P.append((dict(id=f'N_{k}_{i}',n=n,l=n,s=s,d='',e='',en='skin' if s=='skin' else n),v,f))
    return P,[]
ORD=['bone','tooth','cart','lig','muscle','heart','artery','vein','nerve','nervep','sense','resp','digest','uro','endo','skin']
FAM={'bone':'b','cart':'b','tooth':'b','lig':'m','muscle':'m','nerve':'n','nervep':'x','skin':'s','sense':'e'}
def nimi(o):
    n=re.sub(r'\s*\((oikea|vasen)\)$','',o['n'])
    if o.get('e'):n=re.sub(r'^(oikean?|vasen|vasemman) ','',n)
    return n[:1].upper()+n[1:]
def region(o,c,b): # body region by the landmarks of this woman (mm)
    if o.get('r'):return o['r']
    x,z=abs(c[0]),c[2];en=o.get('en','').lower()
    if o['s'] in('muscle','bone','cart','lig'):
        if re.search(r'toe|metatars|calcane|talus|navicular|cuboid|cuneiform|foot',en):return 'jalkatera'
        if re.search(r'metacarp|scaphoid|lunate|triquetr|pisiform|trapez(ium|oid)|capitate|hamate|finger|thumb|hand|carpal',en):return 'kasi'
        if re.search(r'humerus|radius|ulna',en):return 'kasivarsi'
        if re.search(r'femur|thigh|knee|menisc|patell|tibia|fibula|vastus|gastroc|soleus',en) or o['s']!='bone' and z<830:return 'jalka' if z>150 else 'jalkatera'
    if z<150:return 'jalkatera'
    for h,r in((820,'jalka'),(1045,'lantio'),(1215,'vatsa'),(1420,'rinta'),(1500,'kaula')): # her feet point down, so she is 7 cm longer than she stood
        if z<h:return r
    return 'paa'
if __name__=='__main__':
    t0=time.time();P,gone=testi() if '--testi' in sys.argv else load()
    ids=[o['id'] for o,_,_ in P];assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1];P.sort(key=lambda a:ORD.index(a[0]['s']))
    if '--testi' not in sys.argv: # the whole body at once: soles on the floor, trunk on the axis of the viewer
        al=np.concatenate([v for _,v,_ in P]);dz=-np.percentile(al[:,2],0);print('siirto z',dz.round(1))
        for _,v,_ in P:v[:,2]+=dz
        for v in ALT.values():v[:,2]+=dz
    P=[(o,v,f,vn(v,f)) for o,v,f in P]
    # which way do the triangles face? closed parts must have positive volume
    for o,v,f,n in P:
        c=v.mean(0);V=np.einsum('ij,ij->',v[f[:,0]]-c,np.cross(v[f[:,1]]-c,v[f[:,2]]-c))/6
        if V<0:print('sisäänpäin?',o['id'],round(V))
    h=str(hash(0));cache=R+'/data/ao.pkl';C=pickle.load(open(cache,'rb')) if os.path.exists(cache) else {}
    def key(tag,L):
        import hashlib;m=hashlib.md5(tag.encode())
        for o,v,f,n in L:m.update(v.tobytes());m.update(f.tobytes())
        return m.hexdigest()
    s1={};s2={};new={}
    for p in P:
        o,v,f,n=p;k=key('s',[p])
        if k not in C:C[k]=ao(RM(trimesh.Trimesh(v,f,process=False)),v,n,28,min(60,max(6,np.ptp(v,axis=0).max()*.5))).astype(np.float32)
        s1[o['id']]=new[k]=C[k]
    G={}
    for p in P:G.setdefault(p[0].get('g') or FAM.get(p[0]['s'],'o'),[]).append(p)
    for g,L in G.items():
        k=key('g'+g,L)
        if k not in C:
            o=0;F=[]
            for p in L:F.append(p[2]+o);o+=len(p[1])
            mi=RM(trimesh.Trimesh(np.concatenate([p[1] for p in L]),np.concatenate(F),process=False));C[k]=[ao(mi,p[1],p[3],28,45).astype(np.float32) for p in L]
        new[k]=C[k]
        for p,a in zip(L,C[k]):s2[p[0]['id']]=a
    pickle.dump(new,open(cache,'wb'));print('ao',round(time.time()-t0),'s')
    # contacts: samples of two surfaces within 2.6 mm
    X=[];I=[]
    for k,(o,v,f,n) in enumerate(P):
        if o['s']=='skin':continue
        a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;m=int(min(40000,max(60,ar.sum()*.35)));j=rng.choice(len(f),m,p=ar/ar.sum());u=rng.random((m,2));q=u.sum(1)>1;u[q]=1-u[q]
        X.append(a[j]+u[:,:1]*(b-a)[j]+u[:,1:]*(c-a)[j]);I.append(np.full(m,k))
    X=np.concatenate(X);I=np.concatenate(I);t=cKDTree(X);A={};Y={}
    for s in range(0,len(X),200000):
        e=min(s+200000,len(X));_,j=t.query(X[s:e],k=14,distance_upper_bound=2.6);a=np.repeat(I[s:e],14);j=j.ravel();ok=j<len(X);pt=np.repeat(np.arange(s,e),14)[ok];a=a[ok];b=I[j[ok]];m=a!=b
        if not m.any():continue
        u,iv,c=np.unique(a[m].astype(np.int64)*4000+b[m],return_inverse=True,return_counts=True);w=np.stack([np.bincount(iv,X[pt[m]][:,d]) for d in range(3)],1)
        for x,y,z in zip(u.tolist(),c.tolist(),w):A[x]=A.get(x,0)+y;Y[x]=Y.get(x,0)+z
    N={}
    for x,c in A.items():
        a,b=divmod(x,4000);c+=A.get(b*4000+a,0)
        if c>=8:N.setdefault(a,[]).append((c,b,((Y[x]+Y.get(b*4000+a,0))/c).round().astype(int).tolist()))
    al=np.concatenate([p[1] for p in P]+list(ALT.values()));lo=al.min(0);sc=float(np.ptp(al,axis=0).max());man=[];vb=open(R+'/data/nainen.v','wb');fb=open(R+'/data/nainen.i','wb');ab=open(R+'/data/nainen.alt','wb')
    for k,(o,v,f,n) in enumerate(P):
        q=np.zeros((len(v),16),np.uint8);q[:,:6]=np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);q[:,6]=np.round(np.clip(s1[o['id']],0,1)*255);q[:,7]=np.round(np.clip(s2[o['id']],0,1)*255);q[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8)
        if o['id'] in ALT:
            w=ALT[o['id']];a=q.copy();a[:,:6]=np.round((w-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);a[:,8:11]=np.round(vn(w,f)*127).astype(np.int8).view(np.uint8);ab.write(a.tobytes())
        vb.write(q.tobytes());fb.write(f.astype('<u4').tobytes());c=(v.min(0)+v.max(0))/2
        man.append(dict(id=o['id'],n=nimi(o),l=o.get('l',''),s=o['s'],d=o.get('d',''),e=o.get('e',''),v=len(v),f=len(f)*3,c=[[b,*p] for c_,b,p in sorted(N.get(k,[]),key=lambda q:-q[0])[:18]],x=int(o.get('x',0)),k=0,r=region(o,c,v),en=o.get('en',''),src=o.get('src',''),**({'alt':1} if o['id'] in ALT else {}),**({'mo':o['malli']} if o.get('malli') else {}),**({'vertailu':o['vertailu']} if o.get('vertailu') else {})))
    G2,H2=puutteet.gaps(gone,[o for o,*_ in P]);json.dump(dict(lo=lo.tolist(),sc=sc,parts=man,puuttuu=G2,paa=H2,osalic=sorted({o.get('lic','') for o,*_ in P})),open(R+'/data/nainen.json','w'),ensure_ascii=False);print(len(man),'osaa',sum(len(p[2]) for p in P),'kolmiota',lo.round(),round(sc),round(time.time()-t0),'s')
