# pohja.py <dir with x.npy> <out>: brings the result onto the present site (../uusi): changed vertices take the new place + the shift of the nearest unchanged vertex of the same part
import sys,shutil,os;from lib import *
old=np.fromfile(H+'d0_vanha/a.v','u1').reshape(-1,16);b=json.load(open(H+'uusi/osat.json'))['parts'];new=np.fromfile(H+'uusi/a.v','u1').reshape(-1,16);i1=np.cumsum([0]+[p['v'] for p in b]);base=old.copy()
pos=lambda r:r[:,:6].copy().view('<u2').astype(float)/65535*SC+LO
X=np.load(H+sys.argv[1]+'/x.npy').copy();n=0
for k,p in enumerate(P):
    assert b[k]['id']==p['id']
    if b[k]['v']!=p['v']:continue
    s=sl(k);q=new[i1[k]:i1[k+1]];c=(q[:,:6]!=old[s][:,:6]).any(1);base[s]=q
    if not c.any():continue
    n+=1;x0,x1=pos(old[s]),pos(q)
    if p['id'] in('Z584e0','Zab983'):continue # kaula.py starts from the new course already
    u=X[s]-x0
    if (~c).any():j=cKDTree(x1[~c]).query(x1[c])[1];u[c]=u[~c][j]
    else:u[:]=0
    X[s]=x1+u
# nerve ends that touch the present nerve roots stay on them; the shift fades in over 18 mm
rt=np.vstack([pos(new[i1[k]:i1[k+1]]) for k,p in enumerate(b) if p['id'] in('spinal_n_L','spinal_n_R')]);tr=cKDTree(rt)
for k,p in enumerate(P):
    if p['n'] not in('Kylkivälihermot','Lanne-ristipunos','Hartiapunos'):continue
    s=sl(k);x0=pos(base[s]);a=tr.query(x0,distance_upper_bound=2.)[0]<2
    if a.any():
        t=np.clip(cKDTree(x0[a]).query(x0)[0]/18,0,1);t=t*t*(3-2*t);X[s]=x0+(X[s]-x0)*t[:,None]
os.makedirs(H+sys.argv[2],exist_ok=True);np.save(H+sys.argv[2]+'/x.npy',X);base.tofile(H+'d0/a.v');base.tofile(H+sys.argv[2]+'/a.v');shutil.copy(H+sys.argv[1]+'/a.w',H+sys.argv[2]);print('muuttuneita osia sivulla',n)
