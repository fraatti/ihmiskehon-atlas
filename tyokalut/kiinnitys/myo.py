# attachment points of the MyoSim models (Apache-2.0) carried to our right-side bones -> myo.pkl {muscle point: (part index, xyz, name)}
exec(open('/tmp/claude-0/s/453578437598/scratchpad/teht_kiinnitys/skr/pohja.py').read())
import xml.etree.ElementTree as ET,itertools
from scipy.spatial.transform import Rotation as R
M='/tmp/claude-0/s/453578437598/scratchpad/ext_src/myo/myo_sim/models/'
fl=lambda s:np.array([float(x) for x in s.split()])
mf={}
for f in ['torso/assets/myotorso_assets.xml','leg/assets/myolegs_assets.xml','arm/assets/myoarm_r_assets.xml']:
    for m in ET.fromstring('<r>'+re.sub(r'<\?xml.*?\?>','',open(M+f).read())+'</r>').iter('mesh'):
        if m.get('file'): mf[m.get('name')]=(M+'meshes/'+os.path.basename(m.get('file')),fl(m.get('scale','1 1 1')))
G={};S={}
for f in ['torso/assets/myotorso_chain.xml','leg/assets/myolegs_chain.xml','arm/assets/myoarm_r_chain.xml']:
    for b in ET.fromstring('<r>'+re.sub(r'<\?xml.*?\?>','',open(M+f).read())+'</r>').iter('body'):
        for g in b.findall('geom'):
            if g.get('mesh') in mf and g.get('type')=='mesh':
                r=R.identity()
                if g.get('quat'): q=fl(g.get('quat')); r=R.from_quat(q[[1,2,3,0]])
                if g.get('euler'): r=R.from_euler('XYZ',fl(g.get('euler')))
                G.setdefault(b.get('name'),[]).append((g.get('mesh'),r,fl(g.get('pos','0 0 0'))))
        for s in b.findall('site'): S[s.get('name')]=(b.get('name'),fl(s.get('pos','0 0 0'))*1000)
def lb(n,e='R'): return [i for i in NAMES[n] if P[i]['e'] in(e,'')]
bones={'sacrum':['Ristiluu'],'pelvis':['Lonkkaluu'],'femur_r':['Reisiluu'],'tibia_r':['Sääriluu','Pohjeluu'],'humerus_r':['Olkaluu'],'scapula_r':['Lapaluu'],'ulna_r':['Kyynärluu'],'radius_r':['Värttinäluu'],'calcn_r':['Kantaluu','Veneluu (jalka)','Kuutioluu','Sisempi vaajaluu','Keskimmäinen vaajaluu','Ulompi vaajaluu']+[f'{i}. jalkapöydänluu' for i in range(1,6)],
 **{f'lumbar{i}':[f'{i}. lannenikama (L{i})'] for i in range(1,6)},'firstmc_r':['1. kämmenluu'],'proximal_thumb_r':['Peukalon tyvijäsen'],'trapezium_r':['Iso monikulmaluu'],'secondmc_r':['2. kämmenluu'],'thirdmc_r':['3. kämmenluu'],'fourthmc_r':['4. kämmenluu'],'fifthmc_r':['5. kämmenluu'],'toes_r':['Isovarpaan tyvijäsen','Isovarpaan kärkijäsen']}
NW=60
def myo(b):
    vs=[];fs=[];o=0
    for n,r,t in G.get(b,[]):
        if b=='pelvis' and n!='r_pelvis': continue
        m=trimesh.load(mf[n][0]); v=r.apply(m.vertices*mf[n][1])+t; vs.append(v*1000); fs.append(m.faces+o); o+=len(v)
    return trimesh.Trimesh(np.concatenate(vs),np.concatenate(fs),process=False)
AX=np.array([[0,0,-1],[-1,0,0],[0,1,0]],float) # x fwd, y up, z right -> our axes
def icp(src,dst,axes=None):
    q=np.asarray(trimesh.sample.sample_surface(src,1500,seed=1)[0]); d=np.asarray(trimesh.sample.sample_surface(dst,8000,seed=1)[0]); t=cKDTree(d); best=None
    st=axes if axes is not None else [r for r in R.create_group('O').as_matrix()]; pq=np.linalg.svd(q-q.mean(0),full_matrices=False)[2]; pd=np.linalg.svd(d-d.mean(0),full_matrices=False)[2]
    if np.linalg.det(pq)<0: pq[2]*=-1
    if np.linalg.det(pd)<0: pd[2]*=-1
    if axes is None: st=[pd.T@R.from_euler('x',w,degrees=True).as_matrix()@np.diag(s)@pq for s in ([1,1,1],[-1,1,-1]) for w in range(0,360,NW)]
    s0=np.sqrt(((d-d.mean(0))**2).sum(1).mean()/((q-q.mean(0))**2).sum(1).mean())
    for A0 in st:
        A=A0*s0; b=d.mean(0)-A@q.mean(0)
        for it in range(60):
            x=q@A.T+b; e,i=t.query(x); y=d[i]; X=q-q.mean(0); Y=y-y.mean(0); U,s,Vt=np.linalg.svd(Y.T@X); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); A=U@D@Vt*(s*np.diag(D)).sum()/(X**2).sum(); 
            if it<4: A=A/np.cbrt(np.linalg.det(A))*s0
            b=y.mean(0)-A@q.mean(0)
        e2=cKDTree(q@A.T+b).query(d[::4])[0]; r=np.sqrt((e**2).mean())+np.sqrt((e2**2).mean())
        if best is None or r<best[0]: best=(r,A,b)
    _,A,b=best
    for it in range(40): # affine refinement
        x=q@A.T+b; e,i=t.query(x); w=e<np.quantile(e,.9); H=np.c_[q[w],np.ones(w.sum())]; B=np.linalg.lstsq(H,d[i[w]],rcond=None)[0]; A=B[:3].T; b=B[3]
    x=q@A.T+b; return A,b,np.median(t.query(x)[0]),np.quantile(t.query(x)[0],.95),cKDTree(x).query(d[::4])[0]
if __name__=='__main__':
    FIT={}
    for b,L in bones.items():
        ks=[lb(n)[0] for n in L]; vs=[];fs=[];o=0
        for k in ks: v,f=mesh(k); vs.append(v);fs.append(f+o);o+=len(v)
        dst=trimesh.Trimesh(np.concatenate(vs),np.concatenate(fs),process=False)
        if b not in G: print('ei mallia',b); continue
        big=b in('sacrum','pelvis','femur_r','tibia_r','calcn_r','humerus_r','scapula_r') or b.startswith('lumbar')
        A,c,md,p95,back=icp(myo(b),dst,[AX] if big else None); FIT[b]=(A,c,ks); print(b,'mediaani',md.round(2),'p95',p95.round(1),'takaisin',np.quantile(back,.95).round(1),'mittakaava',np.linalg.svd(A)[1].round(2))
    out={}
    for n,(b,x) in S.items():
        if b in FIT:
            A,c,ks=FIT[b]; y=A@x+c; e=[(dist(y[None],k)[0][0],k) for k in ks]; e0,k=min(e); out[n]=(k,y,e0)
    pickle.dump(out,open(T+'myo.pkl','wb')); print(len(out))
    for n in ['glmin1-P2_r','glmin2-P2_r','glmin3-P2_r','addbrev-P1_r','addbrev-P2_r','perlong-P7_r','tibpost-P4_r','ehl-P8_r','psoas-P4_r','TMAJ_TMAJ-P4_r','LAT1_LAT1-P6_r','LAT2_LAT2-P6_r','CORB_CORB-P3_r','FCR-P3_r','ECU-P6_r','FDP2-P1_r','FDP5-P1_r','OP-P1_r','OP-P2_r','DELT1_DELT1-P4_r','glmed1-P2_r','tibant-P4_r']:
        if n in out: k,y,e=out[n]; print(n,P[k]['n'],y.round(0),round(e,1))
        else: print('-',n,S.get(n))
