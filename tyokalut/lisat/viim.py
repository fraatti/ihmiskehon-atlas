# viim.py: last clearing of three places: sga_R branch root / external iliac vein, external jugular vein out of the neck muscle, sciatic trunk out of the biceps. osat0 -> osat
from luku import *;from sisa import *
import pickle,re
from scipy.ndimage import gaussian_filter1d as gf
a=lue('site','tyo');S=lambda f:comptri(a.D,[i for i,p in a.I.items() if f(p)])
bone=S(lambda p:p['s'] in('bone','cart'));skin=S(lambda p:p['id']=='FMA7163')
def go(id,first,rings,n,obs,it=80,smooth=1.2,ends=(0,0),fy=(1,1,1)):
    v,f,c,inf=pickle.load(open(f'osat0/{id}.pkl','rb'));v=v.copy();m=rings;ix=np.arange(first,first+m*n).reshape(m,n);R=v[ix];p0=R.mean(1);p=p0.copy();r=np.linalg.norm(R-p0[:,None],axis=2).mean(1)
    hold=np.ones(m);
    if ends[0]: hold=np.minimum(hold,np.arange(m)/ends[0])
    if ends[1]: hold=np.minimum(hold,np.arange(m)[::-1]/ends[1])
    lo,hi=v.min(0)-15,v.max(0)+15;L=[(Este(C,lo,hi,2.),sg,w,gap) for C,sg,w,gap in obs]
    for _ in range(it):
        mv=np.zeros_like(p);b=0
        for E,sg,w,gap in L: d,g=E.d(p);nd=np.clip(r+gap-d*sg,0,2);mv+=w*nd[:,None]*g*sg;b+=nd.sum()
        if b<.05: break
        p=p+gf(mv*fy,smooth,axis=0,mode='nearest')*.5*hold[:,None]
        p[1:-1]+=.05*(p[:-2]+p[2:]-2*p[1:-1])*hold[1:-1,None]
    v[ix]=R+(p-p0)[:,None];v[first+m*n]+=p[0]-p0[0];v[first+m*n+1]+=p[-1]-p0[-1]
    if first==0: c=p
    pickle.dump((v,f,c,inf),open(f'osat/{id}.pkl','wb'));print(id,'moved',np.linalg.norm(p-p0,axis=1).max().round(1),'rest',b.round(2))
    for nm,C in(('bone',bone),('vessel',S(lambda p:p['s'] in('artery','vein'))),('muscle',S(lambda p:p['s']=='muscle'))):
        C=near_(C,v.min(0),v.max(0));k,w=inside(v,C);E=Este(C,lo,hi,1.5);print('  ',nm,{a.I[i]['n']+a.I[i]['e']:x for i,x in w.items()},'max depth',(-E.d(v[k])[0].min()).round(1) if k.any() else 0)
    print('   outside skin',int((~inside(v,skin)[0]).sum()))
v=lambda pat:S(lambda p:p['s'] in('artery','vein') and re.search(pat,p['n']))
mu=lambda pat:S(lambda p:p['s']=='muscle' and re.search(pat,p['n']))
import sys
if 'sga' in sys.argv: go('sga_R',496,5,8,[(v('^Ulompi lonkkalaskimo'),1,1.2,.4),(bone,1,1,.5)],smooth=.8,ends=(2,0))
if 'ejv' in sys.argv:
    for s in 'LR': go('ejv_'+s,0,38,10,[(mu('^Päännyök'),1,1.3,.1),(skin,-1,1.3,.5),(bone,1,1,.5),(v('^(?!Solislas)'),1,1.3,.4)],ends=(1,3),it=150)
if 'sci' in sys.argv:
    for s in 'LR': go('sciatic_'+s,0,61,12,[(mu('^Kaksipäinen r'),1,1.,-3.),(mu('^Iso lähentäjä|^Puoli'),1,.6,-3.),(bone,1,4,2),(v('.'),1,1,.3)],ends=(3,3),it=100,fy=(.6,1,.3))
