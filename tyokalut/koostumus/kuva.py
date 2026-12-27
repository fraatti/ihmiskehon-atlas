import sys;sys.path.insert(0,'/tmp/claude-0/s/453578437598/scratchpad/ikamuoto')
from ratkaise import *;from r import render,save
ST=dict(normaali=(4.5,19.17),ylipaino=(7.9,20.3),lihava=(11.2,22),vahva=(3.2,25.9));V=[]
for n,(F,L) in ST.items(): x,m,v,*_=solve(F,L);V.append(shape(x,m,v))
P=lambda v,a:render(v,SF,a,[0,-80,815],1720,290,600)
save([[P(v,a) for v in V] for a in(0,90,150)],'mh/s.png')
