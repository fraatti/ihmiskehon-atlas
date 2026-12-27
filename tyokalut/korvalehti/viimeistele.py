import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *;from matplotlib.path import Path;from scipy.spatial import cKDTree
O='../ulkokorva/tulos/';os.makedirs(O,exist_ok=True)
A={'kierre':[1,'helix','kierukka (korvalehden kierukka)',[.95,.45,.35]],'kierteen_varsi':[2,'crus of helix','kierukan varsi *',[.98,.75,.35]],'vastakierre':[3,'antihelix','vastakierukka',[.45,.7,.95]],'venekuoppa':[4,'scaphoid fossa (scapha)','venekuoppa',[.4,.85,.6]],'kolmiokuoppa':[5,'triangular fossa','kolmiokuoppa *',[.3,.6,.35]],'simpukka_yla':[6,'cymba conchae','korvakopan yläosa *',[.7,.55,.95]],'simpukka_ala':[7,'cavum conchae','korvakopan alaosa *',[.5,.35,.8]],'tragus':[8,'tragus','korvan kolkka',[1,.9,.3]],'lovi':[9,'intertragal notch','kolkkien välinen lovi *',[.6,.6,.6]],'antitragus':[10,'antitragus','vastakolkka *',[.95,.55,.8]],'nipukka':[11,'lobule','nipukka (korvannipukka)',[.95,.75,.65]],'takapinta':[12,'posterior surface (constructed)','takapinta (rakennettu)',[.85,.85,.8]],'kaytava':[13,'cartilaginous ear canal (constructed)','korvakäytävän rustoinen osa (rakennettu)',[.3,.3,.3]],'tyvi':[14,'base / preauricular skin','tyvi ja korvan etupuolen iho',[.8,.75,.6]]}
PO=[('tragus',[(-20,-12.5),(-12.5,-12.5),(-13.2,-9),(-11,-4),(-9.5,1),(-12,4.5),(-20,4)]),
('lovi',[(-20,-12.5),(-12.5,-12.5),(-7.5,-13.6),(-8.5,-18),(-14,-18),(-20,-16)]),
('antitragus',[(-7.5,-13.6),(-3,-9.7),(1.5,-8.8),(2.5,-12.5),(-2,-15),(-6,-18),(-8.5,-18)]),
('nipukka',[(-22,-16),(-14,-18),(-6,-18),(-1,-17),(5,-16),(12,-12),(20,-20),(0,-40),(-22,-40)]),
('kierteen_varsi',[(-15,12),(-9,12),(-6,10.6),(-3.2,7),(-2,3),(-3,1),(-9.5,1.5),(-12,4.5),(-16,5)]),
('simpukka_ala',[(-14,-13),(-7.5,-13.6),(-3,-9.7),(1.5,-8.8),(5,-7),(5.5,-1),(1.5,1.5),(-3,1),(-9.5,1.5),(-11,-4),(-14,-9)]),
('simpukka_yla',[(-3.2,7),(-5,10.8),(-2,10.5),(2,8.5),(4.2,6.5),(6,1),(7.5,-3),(5,-7),(5.5,-1),(1.5,1.5),(-2,3)]),
('kolmiokuoppa',[(-10,22),(-10,12),(-5,11.7),(1,13),(4,17),(2,21),(-3,25)]),
('vastakierre',[(-5,11.7),(-5,10.8),(-2,10.5),(2,8.5),(4.2,6.5),(6,1),(7.5,-3),(5,-7),(1.5,-8.8),(2.5,-12.5),(8,-10),(12,-4),(12.8,4),(11,13),(8.5,24),(3,27),(-3,26),(-3,25),(2,21),(4,17),(1,13)]),
('venekuoppa',[(2.5,-12.5),(-2,-15),(-6,-18),(-1,-17),(4,-15.5),(9.5,-11.5),(14,-5),(15.8,4),(16.3,13),(15,19),(11.5,25),(7,28.5),(1,29),(-7,27),(-3,26),(3,27),(8.5,24),(11,13),(12.8,4),(12,-4),(8,-10)])]
def nimea(V,N,d):
    R=d['R'];Q=(V-d['T'])@R/float(d['s']);n=N@R;L=np.array(['kierre']*len(V),dtype=object);yz=Q[:,1:]
    L[(yz[:,0]<-15)&(yz[:,1]>3)|(yz[:,0]<-17.5)]='tyvi'
    for k,p in reversed(PO):L[Path(p).contains_points(yz)]=k
    # the rim hangs over the scapha and the triangular fossa: what lies high in lateral direction is helix
    ov=np.isin(L,['venekuoppa','kolmiokuoppa'])&(Q[:,0]>np.where(yz[:,1]>10,5.4,99));L[ov]='kierre'
    L[(yz[:,0]<-18.5)&(yz[:,1]>-30)]='tyvi';m=d['mit'];tyv=np.isin(L,['tyvi']);L[~m&~(tyv&(n[:,0]>.2))]='takapinta'
    k,_=cKDTree(d['kay']).query(V);L[(k<5.0)&(V[:,0]<d['meatus'][0]-.3)&~m]='kaytava'
    return L,Q
J={}
fig,ax=plt.subplots(2,4,figsize=(28,15))
for r,nimi in enumerate(['anatominen','nykyinen']):
    d=np.load(f'raaka_{nimi}.npz');Y=trimesh.Trimesh(d['v'],d['f'],process=False);L,Q=nimea(np.asarray(Y.vertices),Y.vertex_normals,d);l=np.array([A[x][0] for x in L],np.uint8);v=np.asarray(Y.vertices,np.float32);f=np.asarray(Y.faces,np.uint32)
    for sd in 'LR':
        vv=v*(1 if sd=='L' else [-1,1,1]);ff=f if sd=='L' else f[:,::-1];vv=vv.astype(np.float32);W=trimesh.Trimesh(vv,ff,process=False);assert W.volume>0 and W.is_watertight
        b=f'{O}korvalehti_{nimi}_{sd}';np.savez_compressed(b+'.npz',v=vv,f=ff.astype(np.uint32),n=np.asarray(W.vertex_normals,np.float32),alue=l,mitattu=d['mit'].astype(np.uint8))
        with open(b+'.obj','w') as h:
            h.write('# AudioEar3D subject 024 left ear (Huang et al. 2023, CC BY 4.0, doi:10.5281/zenodo.7592895), modified\n');h.writelines('v %.4f %.4f %.4f\n'%tuple(x) for x in vv);h.writelines('f %d %d %d\n'%tuple(x+1) for x in ff)
    J[nimi]=dict(kolmioita=len(f),pisteita=len(v),bounds=np.round([v.min(0),v.max(0)],2).tolist(),mitattu_osuus_pisteista=round(float(d['mit'].mean()),3),skaala=round(float(d['s']),4),R=d['R'].tolist(),T=d['T'].tolist(),meatus=d['meatus'].round(2).tolist(),pinta_vs_mittauspisteet_mm=dict(zip(['ka','mediaani','p95','max'],np.round(d['virhe'],3).tolist())),pisteita_alueittain={k:int((L==k).sum()) for k in A})
    C=np.array([A[x][3] for x in L])[Y.faces[:,0]];c=d['meatus']+[8,8,3]
    piirra(ax[r,0],[Y],[[.87,.69,.59]],(1,0,0),c,h=76,n=600);piirra(ax[r,1],[Y],[C],(1,0,0),c,h=76,n=600);piirra(ax[r,2],[Y],[C],(.5,.85,0),c,h=76,n=600);e=nyky('FMA52780');piirra(ax[r,3],[Y,e,nyky('korva_kaytava_L')],[[.87,.69,.59],[.9,.3,.3],[.2,.8,.2]],(.6,-.8,.1),c,h=76,n=600)
plt.tight_layout();plt.savefig('loppu.png',dpi=50)
json.dump(J,open('tiedot_osa.json','w'));json.dump({k:v[:3] for k,v in A.items()},open('alueet.json','w'));print(json.dumps(J,ensure_ascii=False,indent=0)[:3500])
