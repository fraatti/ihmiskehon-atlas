import gzip,numpy as np,os
D='/tmp/claude-0/s/453578437598/scratchpad/ikamuoto/dl_anny/src/anny/data/mpfb2/'
def base():
    V=[];F=[];g='';G=[]
    for l in open(D+'3dobjs/base.obj'):
        s=l.split()
        if not s: continue
        if s[0]=='v': V.append([float(x) for x in s[1:4]])
        elif s[0]=='g': g=s[1]
        elif s[0]=='f':
            q=[int(x.split('/')[0])-1 for x in s[1:]];F.append(q);G.append(g)
    return np.array(V),F,G
def tgt(n,N=[0]):
    d=np.zeros((19158,3))
    for l in gzip.open(D+'targets/'+n+'.target.gz','rt'):
        if l[0]=='#' or not l.strip(): continue
        s=l.split();d[int(s[0])]=[float(x) for x in s[1:4]]
    return d
def zup(v): return np.stack([v[:,0],-v[:,2],v[:,1]],1)*100
def model(age,race={'asian':1.},mw={('averagemuscle','averageweight'):1.},extra={}):
    v=V0.copy()
    for r,w in race.items(): v+=w*tgt(f'macrodetails/{r}-male-{age}')
    for (m,w),k in mw.items(): v+=k*tgt(f'macrodetails/universal-male-{age}-{m}-{w}')
    for e,k in extra.items(): v+=k*tgt(e)
    return zup(v)
V0,F0,G0=base()
FB=np.array([t for q,g in zip(F0,G0) if g=='body' for t in ([q[0],q[1],q[2]],[q[0],q[2],q[3]])])
