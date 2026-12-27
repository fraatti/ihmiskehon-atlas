"""Collects the female parts of osat_*/ into data/nainen.{v,i,json}: normals, ambient occlusion, contacts. Usage: nainen_koosta.py [--testi]"""
import glob,numpy as np,json,os,sys,re,pickle,time
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/skriptit')
import trimesh;from trimesh.ray.ray_pyembree import RayMeshIntersector as RM
rng=np.random.default_rng(1)
S=rng.normal(size=(4000,3));S/=np.linalg.norm(S,axis=1,keepdims=True)
import scipy.sparse as sp
sys.path.insert(0,R+'/osat_viimeistely/skriptit');import sovitus
LUMPY={o['id'] for o in json.load(open(R+'/osat_ylalihakset/osat.json'))} if os.path.exists(R+'/osat_ylalihakset/osat.json') else set()
LUMPY|={i+'_rajattu' for i in LUMPY}
JUURI=lambda i:re.sub(r'_(tt|rajattu)$','',i) # a part made anew under a new id
REMADE={o['id'] for o in json.load(open(R+'/osat_mallinnetut/osat.json'))} if os.path.exists(R+'/osat_mallinnetut/osat.json') else set()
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
sys.path.insert(0,R+'/skriptit');import puutteet,tekstit
POIS={'N_lonkkaluu_L','N_lonkkaluu_R','N_ristiluu','N_hantaluu','N_lonkkavaltimo_L','N_lonkkavaltimo_R','N_lonkkalaskimo_L','N_lonkkalaskimo_R'} # bones come from the Denver set, the iliac vessels from the pelvic set
KUVAUS=[(r'N_C7$','Kaularangan alin nikama. Sen pitkä okahaarake tuntuu niskan tyvessä.'),(r'N_C\d$','Kaularangan nikama. Poikkihaarakkeiden aukoista kulkee nikamavaltimo kohti aivoja (C6–C1).'),
(r'N_T\d+$','Rintarangan nikama. Kylkiluut niveltyvät siihen.'),(r'N_L\d$','Lannerangan nikama. Kookas nikaman runko kantaa ylävartalon painoa.'),
(r'Kammenluu','Kämmenen putkiluu ranneluiden ja sormen tyvijäsenen välissä.'),(r'Tyvijasen','Sormen luista lähimpänä kämmentä. Niveltyy kämmenluuhun rystysessä.'),(r'Keskijasen','Sormen keskimmäinen luu. Peukalossa sitä ei ole.'),(r'Karkijasen','Sormen uloin luu, joka tukee sormenpäätä ja kynttä.'),
(r'_LCL_','Kulkee reisiluusta pohjeluun päähän ja estää säärtä kääntymästä sisäänpäin.'),(r'_MCL_','Kulkee reisiluusta sääriluuhun polven sisäsivulla ja estää säärtä kääntymästä ulospäin.')]
LA=lambda t:re.sub(r'\W+',' ',t.lower().replace('ligamentum','lig')).strip()
MIES={LA(p['l']):p['d'] for p in json.load(open(R+'/uusi0/data/osat.json'))['parts'] if p.get('d') and p.get('l')} # words only, never shapes
def kuvaus(i):return next((t for r,t in KUVAUS if re.search(r,i)),'')
ALT={} # id -> the shape as it was scanned, one point for each point of the corrected shape
VAROITUS=[]
def varo(*a):t=' '.join(map(str,a));VAROITUS.append(t);print('HUOM',t)
def lue(q): # a mesh that is just being written must not stop the build
    try:z=np.load(q,allow_pickle=False);v,f=z['v'].astype(float),z['f'].astype(np.int64);assert v.ndim==2 and len(v) and f.min()>=0 and f.max()<len(v) and np.isfinite(v).all();return v,f
    except Exception as e:varo('verkko ei aukea',os.path.relpath(q,R),type(e).__name__,e);return None
def jlue(q):
    try:return json.load(open(q))
    except Exception as e:varo('luettelo ei aukea',os.path.relpath(q,R),type(e).__name__,e);return None
RAW={} # id -> the mesh exactly as in the file (the displacements are given for its points)
def pura(z,r): # the displacement array of a file, in whatever name, for a mesh of len(r) points
    return next((z[n].astype(float)-(r if n=='v' else 0) for n in ('d','siirto','dv','disp','v') if n in z.files and z[n].shape==r.shape),None)
def oikaise(P): # <folder of corrections>/<id>_oikaistu.npz: "d" for every point of that folder's own <id>.npz. syvat_siirrot.npz: id -> displacement, valid only with the corrected skin
    K=R+'/'+os.environ.get('KORJAUS','osat_korjaus');D={}
    for q in sorted(glob.glob(K+'/*_oikaistu.npz')):
        i=os.path.basename(q)[:-13]
        if i not in RAW:varo('oikaisu ilman osaa',i);continue
        D[i]=pura(np.load(q,allow_pickle=False),RAW[i][0])
    if D.get('N_iho') is not None: # muscles and fat under the corrected skin: the same smooth field, worked out here for the present meshes
        for i,d in sovitus.syva(P,RAW['N_iho'][0],D['N_iho']).items():
            k=next(k for k,p in enumerate(P) if p[0]['id']==i);o,v,f=P[k];ALT[i]=v.copy();P[k]=(o,v+d,f);D.pop(i,None)
    for i,d in D.items():
        if d is None:varo('siirto ei vastaa verkkoa, osa jää kuvattuun muotoon:',i,len(RAW[i][0]),'pistettä; aja osat_korjaus/skriptit/syvat.py uudelleen');continue
        k=next(k for k,p in enumerate(P) if p[0]['id']==i);o,v,f=P[k];e,j=cKDTree(RAW[i][0]).query(v);assert e.max()<.01,i
        ALT[i]=v.copy();P[k]=(o,v+d[j],f)
    print('oikaistu',len(ALT),'osaa, enintään',max([np.linalg.norm(p[1]-ALT[p[0]['id']],axis=1).max() for p in P if p[0]['id'] in ALT],default=0).round(1),'mm')
def kaulan_taite(P): # the scan is rough where the skin of the neck folds against itself: only the rough points there are evened out, alike in both shapes
    import scipy.sparse as sp
    k=next(k for k,p in enumerate(P) if p[0]['id']=='N_iho');o,v,f=P[k];n=len(v);e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();W.data[:]=1;W=sp.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W
    N=vn(v,f);h=v[:,2].max()-v[:,2];x=v[:,0]-np.median(v[h<120,0]);a=np.degrees(np.arccos(np.clip((N[e[:,0]]*N[e[:,1]]).sum(1),-1,1)));b=np.zeros(n);np.maximum.at(b,e[:,0],a);np.maximum.at(b,e[:,1],a)
    m=((b>10)&(h>198)&(h<268)&(np.abs(x)>45)).astype(float)
    for _ in range(3):m=np.maximum(m,W@m*(W@m>.05))
    for _ in range(4):m=W@m
    m=np.clip(m*1.3,0,1)[:,None]
    for nimi_,u in(('oikaistu',v),('kuvattu',ALT['N_iho'])):
        w=u.copy()
        for _ in range(25):w=w+m*.6*(W@w-w)
        d=np.linalg.norm(w-u,axis=1);print('kaulan taite',nimi_,int((d>.1).sum()),'pistettä, 95 %% %.2f mm, enintään %.2f mm'%(np.percentile(d[d>.1],95),d.max()))
        if nimi_=='oikaistu':P[k]=(o,w,f)
        else:ALT['N_iho']=w
def siirrot(P): # osat_*/siirrot.json: rigid moves {ids, m} (4x4 or 3x4, rows first)
    for q in sorted(glob.glob(R+'/osat_*/siirrot.json')):
        J=jlue(q)
        for s in (J if isinstance(J,list) else [J] if isinstance(J,dict) and 'ids' in J else list(J.values()) if isinstance(J,dict) else []):
            try:
                m=np.array(s['m'],float).reshape(-1,4);A,t=m[:3,:3],m[:3,3];assert np.abs(A@A.T-np.eye(3)).max()<1e-3 and np.linalg.det(A)>0
            except Exception as e:varo('siirto ei ole jäykkä, ohitettu',s.get('ids') if isinstance(s,dict) else s,e);continue
            for i in s['ids']:
                k=next((k for k,p in enumerate(P) if p[0]['id']==i),None)
                if k is None:varo('siirto ilman osaa',i);continue
                P[k]=(P[k][0],P[k][1]@A.T+t,P[k][2]);RAW[i]=(RAW[i][0]@A.T+t,RAW[i][1])
            print('siirretty jäykästi',s['ids'],np.linalg.norm(t).round(1))
HUONO=re.compile(r'\bha(ku|ulla|un|kukone|kutulo)\w*|tiivistelm|\botte?(en|esta|eet|e)?\b|ei saatu auki|varmistettava|osat_\w+|\bN_\w+|\w+\.(npz|json|py|glb|obj)\b|https?:\S*-haku',re.I)
def siisti(t): # public text: no sentence about how the work was done, no file names
    t=re.sub(r'\s+',' ',str(t or '')).strip()
    return t if not HUONO.search(re.sub(r'https?://\S+','',t)) else ' '.join(q for q in re.split(r'(?<=[.!?])\s+',t) if not HUONO.search(q))
VHF='Visible Human Female (NLM), 59-vuotias nainen: '
def lahde(t): # one plain Finnish form for every source
    t=lahde0(t);d=' Aineisto: IDC VHP-WholeBody-Volumes, doi:10.5281/zenodo.24544425' if 'zenodo' in t else ''
    m=re.match(r'HuBMAP/HRA CCF 3D Reference Object Library,? \(?([^;)]*v\d\.\d)',t)
    if m:return f'Human Reference Atlas (HuBMAP), 3D Reference Object Library, {m[1]}. Malli samasta naisesta (Visible Human Female, NLM)'
    if 'rasva rajattu' in t:return VHF+'rasva rajattu tätä atlasta varten TT-kuvasta.'+d
    if 'isopinta' in t:return VHF+'ihon pinta TT-kuvasta'
    if 'Denverin' in t:return VHF+('luut jäädytetyn kehon leikekuvista, University of Denver; '+('osat erotettu nivelrakojen kohdalta' if 'jaettu' in t else 'muotoa täydennetty tätä atlasta varten'))
    if re.search(r'oma (mallinnus|rajaus|segment)|rajattu itse|segmentointi tätä',t):
        a='TT-' in t.split('Volumes')[0].replace('IDC','');b='leikekuv' in t
        return VHF+'rajattu tätä atlasta varten '+('TT-kuvasta ja leikekuvista' if a and b else 'TT-kuvasta' if a else '1 mm:n värileikekuvista')+('.' if d else '')+d
    return t
LAT={'Musculus ':'M. ','Arteria ':'A. ','Vena ':'V. ','Nervus ':'N. '}
def latina(l):
    for a,b in LAT.items():
        if l.startswith(a):l=b+l[len(a):]
    return l.replace('thyreoid','thyroid')
def lahde0(t): # whose anatomy the shape is and how it was made, without the working notes
    q=[x.strip() for x in str(t or '').split(';')];return siisti('; '.join([re.sub(r'\s*\((toisen|vasen kyy).*?\)','',q[0])]+[x for x in q[1:] if re.search(r'^(rajattu itse|oma |rasva rajattu|Visible Human|jaettu)',x)])).strip(' ;,')
def tulos(m,r,span): # the rule of kat/viitteet/yhteenveto.md: inside 2 standard deviations or the published range; only a mean: 20 %; a one-sided 90th percentile: only a larger value differs
    L=lambda t:float(t.replace(' ','').replace('\u00a0','').replace(',','.'));N=r'(\d[\d \u00a0]*(?:,\d+)?)';t=str(span or '');ok=[]
    q=re.search(r'prosenttipiste '+N+'–'+N,t)
    if q:return 'vastaa' if L(q[1])<=m<=L(q[2]) else 'poikkeaa'
    q=re.search(r'prosenttipiste '+N,t)
    if q:return 'poikkeaa' if m>L(q[1]) else 'vastaa'
    q=None if 'ilmoitettu keskihajonta' in t else re.search(r'keskihajonta '+N,t) # a deviation the checker doubted is not used
    if q and r is not None:ok.append(abs(m-r)<=2*L(q[1])+1e-9)
    q=re.search(r'vaihteluväli '+N+'–'+N,t)
    if q:ok.append(L(q[1])<=m<=L(q[2]))
    if not ok:
        if r is None:return None
        ok=[abs(m-r)<=.2*abs(r)+1e-9]
    return 'vastaa' if any(ok) else 'poikkeaa'
LUKU=lambda x:isinstance(x,(int,float)) and not isinstance(x,bool)
def rivit(i,L,oma,vanha=False): # checked rows of one part; if the part has been made anew since the check, its own number is the current one and the result is worked out again
    out=[];M={};NIMI=lambda t:re.sub(r'\W+',' ',re.sub(r'\(.*?\)|levytilan',' ',re.sub(r'(_|, *)(ml|mm²?|cm³)$','',re.sub('^vaakasuora poikkipinta ','poikkipinta-ala ',str(t or '').lower().strip())))).split()
    own=[o for o in ([oma] if isinstance(oma,dict) else list(oma or [])) if not (isinstance(o,dict) and str(o.get('suure')).startswith('valokuvaraja'))];same=len(own)==len(L) # the checked rows are in the order of the part's own rows, with better wording
    for o in own:
        if isinstance(o,dict) and LUKU(o.get('malli_arvo')):M[' '.join(NIMI(o.get('suure')))]=o['malli_arvo']
    for k,o in enumerate(L):
        if not o.get('src'):continue # no source, not shown
        if o.get('viite_arvo') is None and not o.get('viite_vaihtelu') or 'kesken' in str(o.get('viite_tila')):continue
        if tekstit.SISAINEN.search(str(o.get('suure'))):continue
        if i in LUMPY and 'osuus TT-kuvassa' in str(o.get('suure')):continue # her own CT also set the edge of these muscles: not an independent comparison
        o=dict(o);n=own[k].get('malli_arvo') if same and isinstance(own[k],dict) and LUKU(own[k].get('malli_arvo')) else M.get(' '.join(NIMI(o.get('suure'))))
        if vanha and n is None:print('rivi jätetty pois, uudella osalla ei ole omaa mittaa:',i,o['suure']);continue
        if n is None and M and not same and i in LUMPY|REMADE and o.get('malli_arvo') not in M.values():print('rivi jätetty pois, osa on tehty uudelleen eikä mittaa ole:',i,o['suure']);continue
        if n is not None and LUKU(o.get('malli_arvo')) and abs(n-o['malli_arvo'])>1e-6:
            t=tulos(n,o['viite_arvo'] if LUKU(o.get('viite_arvo')) else None,o.get('viite_vaihtelu'));print('mitta muuttunut tarkistuksen jälkeen',i,o['suure'],o['malli_arvo'],'→',n,o.get('tulos'),'→',t);o['malli_arvo']=n;o['tulos']=t;o.pop('huom',None) if re.search(r'[Mm]allin|todelli',str(o.get('huom'))) else 0
        out.append({k:(siisti(v) if isinstance(v,str) and k!='src' else v) for k,v in o.items() if k in('suure','malli_arvo','viite_arvo','viite_vaihtelu','ryhma','src','tulos','huom') and v not in(None,'','—','-','–')})
    for o in out:
        o['suure']=tekstit.suure(str(o.get('suure') or 'Mitta'))
        if o.get('huom'):
            o['huom']=tekstit.huom(o['huom'])
            if not o['huom']:o.pop('huom')
    for o in out: # only the measure and its reference are told, never a guess at why they differ
        if o.get('huom'):
            h=' '.join(t for t in re.split(r'(?<=\.) ',re.sub(r': verenpaine puuttuu[^.]*','',o['huom'])) if not SYY.search(t))
            if h:o['huom']=h
            else:o.pop('huom')
    return out
SYY=re.compile(r'voinut|iän myötä|[Kk]uollessa|painoi|tyhjenee syödessä|erittäin suuri|lähes tyhjä')
def viitteet(): # kat/viitteet/*.json: checked comparisons by part id
    V={}
    def add(i,L):V.setdefault(i,[]).extend([L] if isinstance(L,dict) else L)
    for q in sorted(glob.glob(R+'/../viitteet/*.json')):
        J=jlue(q);J=J.get('osat',J) if isinstance(J,dict) else J
        if isinstance(J,dict):
            for i,L in J.items():
                L=L.get('vertailu',L) if isinstance(L,dict) else L
                if str(i).startswith('N_') and isinstance(L,(list,dict)):add(i,L)
        for o in J if isinstance(J,list) else []:
            if isinstance(o,dict) and o.get('id'):
                for i in [o['id']] if isinstance(o['id'],str) else o['id']:add(i,o.get('vertailu') or [])
    return V
ENR={'FemurDistal':'distal femur','FemurHead':'femoral head','Patella':'patella','PelvisAcetabulum':'acetabulum','TibiaDistal':'distal tibia','TibiaLateral':'lateral tibial plateau','TibiaMedial':'medial tibial plateau','Talus':'talus','ACL':'anterior cruciate ligament','PCL':'posterior cruciate ligament','LCL':'fibular collateral ligament','MCL':'tibial collateral ligament'}
def englanti(i,en): # one manner of naming: the side first
    m=re.match(r'(.*?) \((right|left)\)$',en or '')
    if m:return f'{m[2]} {m[1]}'
    m=re.match(r'N_(Rusto_)?(\w+?)_([LR])$',i)
    return ('left ' if m[3]=='L' else 'right ')+('articular cartilage of ' if m[1] else '')+ENR[m[2]] if m and m[2] in ENR else en or ''
def ydin(v,f,n): # a point well inside a soft organ and the room around it in mm (where an example tumour or stone is drawn)
    j=rng.choice(len(v),min(1500,len(v)),False);loc,ri,_=RM(trimesh.Trimesh(v,f,process=False)).intersects_location(v[j]-n[j]*.05,-n[j],multiple_hits=False)
    if not len(ri):return None
    m=(loc+v[j[ri]])/2;m=m[np.argsort(-np.linalg.norm(loc-v[j[ri]],axis=1))[:400]];r=cKDTree(v).query(m)[0];k=r.argmax();return [*m[k].round(1).tolist(),round(float(r[k]),1)]
RASVA={'N_ihonalainen_rasva':'fat','N_vatsaontelon_rasva':'fatv'}
def load():
    P=[];gone=[];pois=set();D=sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(R+'/osat_*/osat.json')) # every folder of parts that has an index
    D.sort(key=lambda d:({'osat_luut_lihakset':0,'osat_lantio':1,'osat_iho_elimet':2,'osat_korjaus':9}.get(d,5),d)) # a later folder replaces parts of the same id; the corrections come last
    V=viitteet();print('kansiot',D,'viitteitä',len(V),'osalle')
    for d in D:
        n=0
        for o in jlue(f'{R}/{d}/osat.json') or []:
            if o['id'] in POIS or o['id'].endswith('_oikaistu'):continue
            q=f'{R}/{d}/{o["id"]}.npz'
            if not os.path.exists(q):varo('ei verkkoa',d,o['id']);continue
            z=lue(q)
            if z is None:continue
            o['n']=o['n'].replace('Telaluun rusto','Telaluun nivelrusto').replace('telaluun rusto','telaluun nivelrusto');o['s']=RASVA.get(o['id'],o['s']);o['en']=englanti(o['id'],o.get('en'))
            o['d']=tekstit.puhdas(dict(o,d=siisti(o.get('d'))));o['d']=(o['d'] if re.search(r'\w',o['d']) and not o['d'].startswith(('Arvioitu','Levyn reuna')) else ' '.join(x for x in (MIES.get(LA(o.get('l') or '')) or kuvaus(re.sub('_tt$','',o['id'])),o['d']) if x));o['d']=re.sub(r'(?<=\d)-(?=\d+ mm)','–',o['d'] or '');o['src']=lahde(o.get('src'))
            o['vertailu']=rivit(o['id'],V.get(o['id']) or V.get(JUURI(o['id'])) or V.get({'N_Ruokatorvi_tt':'N_ruokatorvi'}.get(o['id']),[]),o.get('vertailu'),o['id'] not in V)+jlue(R+'/data/omat_rivit.json').get(o['id'],[])
            v,f=clean(*z);RAW[o['id']]=z;P=[p for p in P if p[0]['id']!=o['id']];P.append((o,v,f));n+=1 # the same id again replaces the earlier one
            pois|={os.path.basename(i) for i in ([o['korvaa']] if isinstance(o.get('korvaa'),str) else o.get('korvaa') or [])}-{o['id']}
        print(' ',d,n,'osaa');q=f'{R}/{d}/puuttuu.json'
        if os.path.exists(q):
            for g in jlue(q) or []:
                g=g if isinstance(g,str) else g.get('n','')
                if g:gone.append(siisti(g))
    for i in [i for i in V if not any(p[0]['id']==i for p in P)]:print('viite osalle, jota ei ole:',i)
    if pois:print('korvattu toisilla osilla',sorted(pois));P=[p for p in P if p[0]['id'] not in pois]
    siirrot(P);sovitus.jalat(P,LUMPY);sovitus.ihon_alle(P);oikaise(P);kaulan_taite(P);tekstit.valit(P);return P,gone
def testi():
    D=pickle.load(open(R+'/data/hra.pkl','rb'));T=lambda v:np.stack([1000*v[:,0],-1000*v[:,2]-60,1000*v[:,1]+795],1);P=[]
    for k,s in(('3d-vh-f-skin','skin'),('VH_F_Pelvis','bone'),('VH_F_Uterus','uro'),('3d-vh-f-mammary-gland-l','uro'),('3d-vh-f-mammary-gland-r','uro'),('VH_F_Knee_L','bone'),('VH_F_Knee_R','bone'),('VH_F_Liver','digest')):
        for i,(n,_,v,f) in enumerate(D[k]):v,f=clean(T(v),f);P.append((dict(id=f'N_{k}_{i}',n=n,l=n,s=s,d='',e='',en='skin' if s=='skin' else n),v,f))
    return P,[]
ORD=['bone','tooth','cart','lig','muscle','heart','artery','vein','nerve','nervep','sense','resp','digest','uro','endo','fatv','fat','skin']
FAM={'bone':'b','cart':'b','tooth':'b','lig':'m','muscle':'m','nerve':'n','nervep':'x','skin':'s','sense':'e','fat':'f','fatv':'o'}
def nimi(o):
    n=re.sub(r'\s*\((oikea|vasen)\)$','',o['n'])
    if o.get('e'):n=re.sub(r'^(oikean?|vasen|vasemman) ','',n)
    return n[:1].upper()+n[1:]
def region(o,c,b): # body region by the landmarks of this woman (mm)
    if o.get('r'):return o['r']
    x,z=abs(c[0]),c[2];en=o.get('en','').lower()
    if re.search(r'biceps brachii|brachialis|triceps|forearm|deltoid',en):return 'kasivarsi'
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
    def even(o,f,n,k): # the muscles read from slices are lumpy by the slice: the light on them is evened out over about 5 mm, the surface itself is not moved
        if not o['id'].startswith('N_M_') or o['id'] not in LUMPY:return n
        e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0);m=len(n);W=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(m,m)).tocsr();W=sp.diags(1/np.maximum(1,np.asarray(W.sum(1)).ravel()))@W;q=n.astype(float)
        for _ in range(k):
            q=.5*q+.5*(W@q)
            if q.ndim==2:q/=np.maximum(1e-9,np.linalg.norm(q,axis=1,keepdims=True))
        return q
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
    P=[(o,v,f,even(o,f,n,14)) for o,v,f,n in P]
    for o,_,f,_ in P:s1[o['id']]=even(o,f,s1[o['id']],8);s2[o['id']]=even(o,f,s2[o['id']],8)
    N={}
    for x,c in A.items():
        a,b=divmod(x,4000);c+=A.get(b*4000+a,0)
        if c>=8:N.setdefault(a,[]).append((c,b,((Y[x]+Y.get(b*4000+a,0))/c).round().astype(int).tolist()))
    al=np.concatenate([p[1] for p in P]+list(ALT.values()));lo=al.min(0);sc=float(np.ptp(al,axis=0).max());man=[];vb=open(R+'/data/nainen.v','wb');fb=open(R+'/data/nainen.i','wb');ab=open(R+'/data/nainen.alt','wb')
    for k,(o,v,f,n) in enumerate(P):
        q=np.zeros((len(v),16),np.uint8);q[:,:6]=np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);q[:,6]=np.round(np.clip(s1[o['id']],0,1)*255);q[:,7]=np.round(np.clip(s2[o['id']],0,1)*255);q[:,8:11]=np.round(n*127).astype(np.int8).view(np.uint8)
        if o['id'] in ALT:
            w=ALT[o['id']];a=q.copy();a[:,:6]=np.round((w-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(-1,6);a[:,8:11]=np.round(even(o,f,vn(w,f),14)*127).astype(np.int8).view(np.uint8);ab.write(a.tobytes())
        vb.write(q.tobytes());fb.write(f.astype('<u4').tobytes());c=(v.min(0)+v.max(0))/2
        man.append(dict(id=o['id'],n=nimi(o),l=latina(o.get('l') or ''),s=o['s'],d=o.get('d',''),e=o.get('e',''),v=len(v),f=len(f)*3,c=[[b,*p] for c_,b,p in sorted(N.get(k,[]),key=lambda q:-q[0])[:18]],x=int(o.get('x',0)),k=0,r=region(o,c,v),en=o.get('en',''),src=o.get('src',''),**({'alt':1} if o['id'] in ALT else {}),**({'ke':ke} if o['s'] in('digest','uro','endo','resp','nerve') and (ke:=ydin(v,f,n)) else {}),**({'mo':o['malli']} if o.get('malli') else {}),**({'vertailu':o['vertailu']} if o.get('vertailu') else {})))
    G2,H2=puutteet.gaps(gone,[o for o,*_ in P]);kieli=lambda x:[kieli(y) for y in x] if isinstance(x,list) else re.sub(r'kateenkorva \([^)]*\)','kateenkorva (surkastuu iän myötä rasvaksi)',x).replace('linssipallo','linssitumakkeen pallo') if isinstance(x,str) else x;G2=kieli(G2);H2=kieli(H2);json.dump(dict(lo=lo.tolist(),sc=sc,parts=man,puuttuu=G2,paa=H2,osalic=sorted({o.get('lic','') for o,*_ in P})),open(R+'/data/nainen.json','w'),ensure_ascii=False);print(len(man),'osaa',sum(len(p[2]) for p in P),'kolmiota',lo.round(),round(sc),round(time.time()-t0),'s')
    print('varoituksia',len(VAROITUS),*VAROITUS,sep='\n  ')
