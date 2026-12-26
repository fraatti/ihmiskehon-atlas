from luku import *;from sisa import *
import pickle
a=lue('site','tyo')
def chk(id,pat,k=1):
    v,f,c,inf=pickle.load(open(f'osat/{id}.pkl','rb'));ids=[i for i,p in a.I.items() if re.search(pat,p['n']) and p['s'] in('artery','vein','muscle')];CT=comptri(a.D,ids);r,_=inside(v,CT);w=np.flatnonzero(r);E=Este(CT,v.min(0)-9,v.max(0)+9,3)
    print(id,pat,len(w),'of',len(v));
    if len(w): d=E.d(v[w])[0];print(' vert',w[:40].tolist(),'depth',d.round(1)[:40].tolist(),'z',v[w][:,2].min().round(),v[w][:,2].max().round())
import re
chk('sga_R','^Ulompi lonkkalaskimo');chk('sga_L','^Ulompi lonkkalaskimo');chk('ejv_L','^Päännyök');chk('ejv_R','^Päännyök');chk('ejv_L','kaulalihas');chk('sciatic_L','^Kaksipäinen r');chk('sciatic_R','^Kaksipäinen r')
