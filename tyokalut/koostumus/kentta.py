import numpy as np
from scipy.ndimage import map_coordinates,distance_transform_edt
class Grid:
    def __init__(s,O,h,n): s.O=np.asarray(O,float);s.h=float(h);s.n=tuple(n)
    def at(s,F,x):
        c=((np.asarray(x)-s.O)/s.h).T;return np.stack([map_coordinates(F[...,k],c,order=1,mode='nearest') for k in range(F.shape[-1])],1)
def spread(F,known,it=80): # smooth continuation of the field outside the known nodes: nearest value, then diffusion
    i=distance_transform_edt(~known,return_distances=False,return_indices=True);G=F[tuple(i)].copy()
    for _ in range(it):
        A=np.zeros_like(G)
        for ax in range(3): A+=np.take(G,np.clip(np.arange(G.shape[ax])+1,0,G.shape[ax]-1),ax)+np.take(G,np.clip(np.arange(G.shape[ax])-1,0,None),ax)
        G=np.where(known[...,None],F,A/6)
    return G
