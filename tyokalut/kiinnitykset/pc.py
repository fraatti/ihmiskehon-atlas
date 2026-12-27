from move import *
G2={k:np.array(m).reshape(-1,3,4) for k,m in json.load(open('../tark/kiinni/pc.json')).items()}
PR=[('ien/hampaat',1188,[207,208,213,214,215,216,221,222,223,224,227,228,229,230]),('rengasrusto-henkitorvi',272,[1181]),('kilpirusto-rengas',272,[256]),('kieliluu-kurkunkansi',274,[147]),('nivelkierukka R-saariluu',356,[82]),('nk L',357,[83]),('korppilis coracobr L',556,[19]),('R',555,[18]),('pect abd L-hum',652,[26]),('pect abd R',651,[25]),('v.basilica-axill R',955,[926]),('L',956,[927]),('ACL R',354,[82]),('ACL L',355,[83]),('pat.jänne-tibia R',346,[82]),('L',347,[83]),('vast lat-pat R',625,[88]),('L',626,[89]),('digastr ant R - hyoid',681,[147]),('bic short L-scap',560,[19]),('delt acr R-scap',525,[18]),('quad fem R-hip',422,[21]),('art.brach-?',853,[859])]
# fixed attachment patch: A verts within .5 of B at rest
D_=[]
for lab,a,bs in PR:
    X=v(a);best=np.full(len(X),1e9);w=np.zeros(len(X),int)
    for b in bs:
        d=pdist(X,b)[0];m=d<best;best[m]=d[m];w[m]=b
    id=np.where(best<max(.6,best.min()+.4))[0]
    if len(id)>80:id=id[np.linspace(0,len(id)-1,80).astype(int)]
    D_.append((lab,a,id,w[id]))
tab={}
need={a for _,a,_,_ in D_}|{int(z) for _,_,_,w in D_ for z in w}
for k,g in G2.items():
    c={z:posed(z,g) for z in need};cl=k.split('|')[0]
    for lab,a,id,w in D_:
        r=np.concatenate([pdist(c[a][id[w==b]],int(b),c[int(b)])[0] for b in np.unique(w)]);tab.setdefault((lab,a),{}).setdefault(cl,[]).append((np.median(r),r.min(),k.split('|')[1]))
for (lab,a),t in tab.items():
    s=sorted(((max(x),c) for c,x in t.items()),reverse=True)
    print(lab,nm(a),'median>2mm in',sum(x[0][0]>2 for x in s),'of',len(s),'clips; ',', '.join(f"{c}@{x[2]} {x[0]:.0f}" for x,c in s[:9]))
