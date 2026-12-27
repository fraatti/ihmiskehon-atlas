from ratkaise import *;import json,igl,sys
from scipy.interpolate import RegularGridInterpolator as RI
T=json.load(open('mh/taulu.json'));PP=[10,13,17.4,22,27,33,40];LL=[16.5,18.2,20.5,22.5,25,28];VV=[-1.5,0,2];tab=RI((VV,PP,LL),np.array([[[T[f'{p}|{l}|{v}']['x']+[T[f'{p}|{l}|{v}']['m'],T[f'{p}|{l}|{v}']['v']] for l in LL] for p in PP] for v in VV]))
s=[float(a) for a in sys.argv[1:4]];o=tab([[s[2],s[0],s[1]]])[0];X=shape(o[:8],o[8],o[9]);K=[k for k,p in enumerate(P) if p['s']=='muscle'];v=[part(P[k])[0][::4] for k in K];w=np.repeat(K,[len(a) for a in v]);v=np.concatenate(v);k=(v[:,2]>100)&(v[:,2]<1400);v,w=v[k],w[k]
q=v+o[8]*g.at(z['M'],v)+o[9]*g.at(z['V'],v);f=SF.astype(np.int64);m=(igl.fast_winding_number(SK,f,v)>.5)&~(igl.fast_winding_number(X,f,q)>.5)
d,_=cKDTree(X).query(q[m]);print('out %.3f%%'%(100*m.mean()))
for a in np.unique(w[m]): j=w[m]==a;print(P[a]['en'],j.sum(),v[m][j].mean(0).round(),d[j].max().round(1))
