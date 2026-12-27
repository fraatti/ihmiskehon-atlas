# where gum margin and bone crest lie on each tooth, mm from the tip of the crown (labial, lingual, mean)
from lue import *;import igl
from scipy.spatial import cKDTree
def sdist(Q,t):return igl.signed_distance(np.asfortranarray(Q),np.asfortranarray(np.asarray(t.vertices,float)),np.asfortranarray(np.asarray(t.faces,np.int64)),sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
if __name__=='__main__':
    print([(i,p['id'],p['n'],p['en']) for i,p in enumerate(P) if 'ien' == p['n'].split()[-1] or 'gingiv' in p['en']])
    B={'upper':[156,157],'lower':[146]};GU={'upper':[i for i,p in enumerate(P) if p['n']=='Yläleuan ien'],'lower':[i for i,p in enumerate(P) if p['n']=='Alaleuan ien']};print(GU)
    BT={u:[tm(i) for i in B[u]] for u in B};GT={u:[tm(i) for i in GU[u]] for u in B};print([(t.is_watertight,round(t.volume)) for q in list(BT.values())+list(GT.values()) for t in q])
    for ul in('upper','lower'):
        for k in T:
            for sd in('right','left'):
                N=max(tm(ham(sd,ul,k)).split(only_watertight=False),key=lambda x:len(x.faces));N.volume<0 and N.invert();s=trimesh.sample.sample_surface(N,8000,seed=1)[0];z=s[:,2]*(1 if ul=='upper' else -1);h=z-z.min();c=s.mean(0);o=c[:2]-np.array([0,-150.]);o/=np.linalg.norm(o)
                a=(s[:,:2]-c[:2])@o;inb=np.min([sdist(s,t) for t in BT[ul]],0)<0;ing=np.min([sdist(s,t) for t in GT[ul]],0)<0;r=[]
                for m in(a>1.2,a<-1.2,(abs(a)<=1.2)):
                    for q in(ing,inb):
                        hh=np.arange(1,28);fr=[q[m&(abs(h-x)<.5)].mean() if (m&(abs(h-x)<.5)).any() else 0 for x in hh];g=[x for x,f in zip(hh,fr) if f>.5];r.append(g[0] if g else None)
                print(sd,ul,k,'pituus',round(np.ptp(z),1),'ien/luu huuli',r[:2],'kieli',r[2:4],'sivut',r[4:],'pinnasta luussa %',round(100*inb[h>12].mean()))
