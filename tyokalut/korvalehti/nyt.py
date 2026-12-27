import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kuva import *
e=nyky('FMA52780');s=nyky('FMA7163')
for c in e.split(only_watertight=False):print('ear osa',len(c.faces),c.bounds.round(1).tolist(),c.is_watertight,c.euler_number)
L=e.submesh([np.where(e.triangles_center[:,0]>0)[0]],append=True);print('vasen',len(L.faces),L.bounds,L.extents)
k=np.linalg.norm(s.triangles_center-[80,-92,1515],axis=1)<48;s2=s.submesh([np.where(k)[0]],append=True);print('iho korvan luona',k.sum(),s2.bounds.round(1).tolist())
kk=nyky('korva_kaytava_L');co=[.85,.65,.55]
c=[80,-92,1515];fig,ax=plt.subplots(3,4,figsize=(20,15))
for j,d in enumerate([(1,0,0),(.6,-.8,0),(.5,.85,0),(.7,0,.7)]):
    piirra(ax[0,j],[L],[co],d,c);piirra(ax[1,j],[s],[co],d,c,smooth=(j!=9));piirra(ax[2,j],[L,s,kk],[[.9,.4,.3],[.6,.7,.9],[.2,.8,.2]],d,c)
ax[0,0].set_title('ear');ax[1,0].set_title('skin');plt.tight_layout();plt.savefig('nyt.png',dpi=50)
v=kk.vertices;print('kanava ulkopaa',v[v[:,0]>52.5].mean(0),v[v[:,0]<37].mean(0))
