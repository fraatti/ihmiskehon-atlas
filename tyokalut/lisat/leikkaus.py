# leikkaus.py: which pieces of the atlas nerves are the old trunks, and where the thin branches were joined to them
from sisa import *
NERVE={'sciatic':('Z88161','Z7bc02'),'tibial':('Z897ab','Z7aac8'),'cfibular':('Zddff7','Z2e294'),'radial':('Z3f89a','Zcc5f9'),'axillary':('Z9deb4','Z6e3d7'),'mcn':('Zb3888','Z405eb'),'saphenous':('Zef1d7','Z1ccb4')}
# height ranges (mm) of the pieces that the new trunk replaces; left, right
CUT={'sciatic':([(660,859)],[(659,860)]),'tibial':([(43,675),(145,313)],[(44,674),(138,295)]),'cfibular':([(564,672),(364,663)],[(562,670),(365,661)]),'radial':([(1252,1308),(1080,1084)],[(1248,1305),(1080,1084)]),'axillary':([(1288,1308)],[(1289,1306)]),'mcn':([(1063,1313)],[(1062,1313)]),'saphenous':([(59,455),(684,808),(511,658)],[(59,456),(657,808),(522,633)])}
def jaa(v,f,cuts):
    """-> list of kept pieces, list of dropped ones (triangle masks)"""
    l=kompo(v,f);K=[];X=[]
    for c in np.unique(l):
        m=l==c;q=v[np.unique(f[m])];lo,hi=q[:,2].min(),q[:,2].max();big=[z for z in cuts if abs(lo-z[0])<5 and abs(hi-z[1])<5]
        (X if big else K).append((m,q))
    return K,X
def stumps(v,f,cuts,lim=3.5):
    """points of the kept pieces that were joined to a dropped trunk"""
    K,X=jaa(v,f,cuts);assert len(X)>=len(cuts),(len(X),cuts);t=cKDTree(np.concatenate([q for _,q in X]));o=[]
    for m,q in K:
        d=t.query(q)[0]
        if d.min()<lim: e=q[d<d.min()+1.];o.append((q,q[d.argmin()]*.5+e.mean(0)*.5,float(d.min())))
    return o
