# Builds the cartilage layers. Thickness: knee from the open male knee, other joints from published means.
from pallo import sph,robust
from rk import *
from pyyhk import *
import pickle,sys
G=json.load(open(H+'site/data/luusto.json'))['groups'];GX={g['n']:g for g in G}
def jt(n,d): j=next(j for j in GX[n]['j'] if j['d']==d and j['t']=='r');return np.array(j['a']),np.array(j['p'])
def sm(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def patch(bone,pred,phi,h,comp=None,n=1,it=2):
    V,F=fine(bone,pred,h); N=normals(V,F,3); f=phi(V,N); A=Lap(F,len(V))
    for _ in range(it): f=A@f
    V,F,_=clip(V,F,f); V,F,_=biggest(V,F,comp,n); return V,F
LAY=[]
def add(name,bn,V,F,T,taper,opp=(),share=.5):
    """T: wanted full thickness per vertex; taper: distance over which it thins to nothing at the rim"""
    d,_=rim(V,F); LAY.append(dict(name=name,bone=bn,V=V,F=F,T=np.broadcast_to(T,len(V))*(1. if taper is None else np.sqrt(sm(d/taper)*.94+.06*sm(d/taper*4))),opp=list(opp),share=share))
def sides(): return (('left','L',1),('right','R',-1))
