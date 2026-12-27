import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
m=nyky('FMA52748');t=nyky('FMA52739');k=nyky('korva_kaytava_L');s=nyky('FMA7163');v=m.vertices;c=v[(v[:,0]>30)&(v[:,2]>v[v[:,0]>30][:,2].max()-12)];print('alaleuan ylin takaosa',c[c[:,1]>-125].min(0),c[c[:,1]>-125].max(0))
kv=k.vertices
for x in range(37,54,2):
    q=kv[np.abs(kv[:,0]-x)<1];print(x,q.mean(0).round(1),(q.max(0)-q.min(0)).round(1)) if len(q) else 0
o=json.load(open('sovitus.json'))['vapaa'];R=np.array(o['R']);T=np.array(o['T']);z=np.load('poisson24.npz');P=z['P']
for y0 in range(-16,8,3):
    print(y0,[ (P[(np.abs(P[:,1]-y0)<.6)&(np.abs(P[:,2]-zz)<.6)][:,0].min().round(1) if ((np.abs(P[:,1]-y0)<.6)&(np.abs(P[:,2]-zz)<.6)).any() else None) for zz in range(-14,14,2)])
print('meatus vapaa sovitus',(o['s']*R@np.array([-10,-12,-1.5])+T).round(1))
v=s.vertices;q=(v[:,0]>60)&(np.linalg.norm(v[:,1:]-[-88,1520],axis=1)<30)
# deepest bowl of the skin's own ear
O=np.array([[150.,y,zz] for y in np.arange(-106,-74,2) for zz in np.arange(1505,1532,2)]);l,r,_=RM(s).intersects_location(O,np.tile([-1.,0,0],(len(O),1)),multiple_hits=False);print('ihon kuopan pohja',l[np.argsort(l[:,0])[:8]].round(1))
fig,ax=plt.subplots(1,2,figsize=(20,10));piirra(ax[0],[t,m,k],[[.9,.88,.8],[.8,.8,.95],[.2,.8,.2]],(1,0,0),(60,-92,1515));L=nyky('FMA52780');piirra(ax[1],[t,m,k,L],[[.9,.88,.8],[.8,.8,.95],[.2,.8,.2],[.9,.5,.4]],(0,0,-1),(60,-92,1515),up=(0,-1,0));plt.savefig('luut.png',dpi=50)
