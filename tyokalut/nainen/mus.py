# muscle-tendon length as a polynomial of joint angles, sampled from the wrapped MyoSim paths
from reg import *
import itertools,json,sys
A=['elv_angle_r','shoulder_elv_r','shoulder_rot_r','elbow_flexion_r','pro_sup_r','deviation_r','flexion_r','FING']
L=['hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r','ankle_angle_r']
T=['flex_extension','lat_bending','axial_rotation']
rg=lambda k:m.jnt_range[jid[k]]
FG=[('mcp%d_flexion_r',1.4),('pm%d_flexion_r',1.55),('md%d_flexion_r',1.0)]
def expand(u):
    u=dict(u);x=u.pop('FING',None)
    if x is not None:
        for f,g in FG:
            for k in range(2,6):
                n=f%k
                if n not in jid: n=n[:-2]
                u[n]=x*g
        u['mp_flexion_r']=-x*.5;u['ip_flexion_r']=-x*.8
    return u
R={'elv_angle_r':(-.2,1.9),'shoulder_elv_r':(.05,2.6),'shoulder_rot_r':(-1.4,1.0),'FING':(0,1)}
rng=np.random.default_rng(3)
def run(ds,filt,n,deg):
    lo=np.array([R.get(k,rg(k) if k!='FING' else 0)[0] for k in ds]);hi=np.array([R.get(k,rg(k) if k!='FING' else 0)[1] for k in ds])
    act=[i for i in range(m.nu) if filt(nm(O.mjOBJ_ACTUATOR,i))]
    X=rng.uniform(lo,hi,(n,len(ds)));Y=np.zeros((n,len(act)))
    for r,x in enumerate(X):
        setq(expand(dict(zip(ds,x))));mujoco.mj_tendon(m,d);Y[r]=[d.ten_length[m.actuator_trnid[i][0]] for i in act]
    # which dofs matter for which muscle
    dep=np.zeros((len(act),len(ds)),bool)
    for _ in range(14):
        x=rng.uniform(lo,hi)
        for k in range(len(ds)):
            a=x.copy();a[k]=lo[k];b=x.copy();b[k]=hi[k];l=[]
            for z in(a,b): setq(expand(dict(zip(ds,z))));mujoco.mj_tendon(m,d);l.append([d.ten_length[m.actuator_trnid[i][0]] for i in act])
            dep[:,k]|=abs(np.array(l[0])-l[1])>.0012
    out=[]
    mid=(lo+hi)/2;half=(hi-lo)/2;Z=(X-mid)/half
    for q,i in enumerate(act):
        ks=np.flatnonzero(dep[q]);
        if not len(ks): continue
        dg=min(deg,{1:6,2:5,3:4,4:3}.get(len(ks),3 if len(ks)<=5 else 2));ex=[e for e in itertools.product(range(dg+1),repeat=len(ks)) if sum(e)<=dg]
        M=np.stack([np.prod(Z[:,ks]**np.array(e),axis=1) for e in ex],1);tr=slice(0,int(n*.8));te=slice(int(n*.8),n)
        c=np.linalg.lstsq(M[tr],Y[tr,q],rcond=None)[0];err=np.sqrt(np.mean((M[te]@c-Y[te,q])**2))*1000
        g=m.actuator_gainprm[i];lr=m.actuator_lengthrange[i];l0=(lr[1]-lr[0])/(g[1]-g[0])
        out.append(dict(n=nm(O.mjOBJ_ACTUATOR,i),d=ks.tolist(),e=[''.join(map(str,e)) for e in ex],c=[float('%.4g'%v) for v in c],F=round(float(g[2]),1),r0=round(float(g[0]),4),l0=round(float(l0),5),lt=round(float(lr[0]),5),lmin=float(g[4]),lmax=float(g[5]),fp=float(g[7]),err=err))
    return dict(dof=ds,mid=mid.round(4).tolist(),half=half.round(4).tolist(),m=out)
if __name__=='__main__':
    w=sys.argv[1]
    nt=lambda n:not n.endswith('_l')
    legset={'addbrev','addlong','addmagDist','addmagIsch','addmagMid','addmagProx','bflh','bfsh','edl','ehl','fdl','fhl','gaslat','gasmed','glmax1','glmax2','glmax3','glmed1','glmed2','glmed3','glmin1','glmin2','glmin3','grac','iliacus','perbrev','perlong','piri','psoas','recfem','sart','semimem','semiten','soleus','tfl','tibant','tibpost','vasint','vaslat','vasmed'}
    leg=lambda n:nt(n) and n[:-2] in legset;arm=lambda n:nt(n) and not n.endswith('_r')
    r={'leg':lambda:run(L,leg,900,5),'arm':lambda:run(A,arm,1400,4),'trunk':lambda:run(T,lambda n:not leg(n) and not(n.endswith('_l') and n[:-2] in legset) and (n.endswith('_r') or n.endswith('_l')) and n.split('_')[0] in('Ps','rect','IL','LTpT','LTpL','QL','MF','EO1','EO2','EO3','EO4','EO5','EO6','IO1','IO2','IO3','IO4','IO5','IO6'),250,3)}[w]()
    json.dump(r,open(f'mus_{w}.json','w'));e=sorted((x['err'],x['n'],len(x['d'])) for x in r['m']);print(w,len(e),'median err mm',round(e[len(e)//2][0],2),'worst',[(b,round(a,1),k) for a,b,k in e[-7:]])
