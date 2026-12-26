from kin import *
import json
from bake import load as _l
from multiprocessing import Pool
O12='first second third fourth fifth'.split()
if __name__=='__main__':
    setq(q0);mujoco.mj_comPos(m,d)
    for k in (2,3,4):
        r=icp(mv(f'lumbar{k}'),V(O12[k-1]+' lumbar vertebra'));b=f'lumbar{k}';reg[b]=(r[0]@d.xmat[bid[b]].reshape(3,3),r[1]*r[0]@(d.xpos[bid[b]]*1000)+r[2],r[2-1],r[3],0,0)
    Rb=lambda b:reg[b][0]@d.xmat[bid[b]].reshape(3,3).T
    def Tm(b,p): return reg[b][1]+reg[b][2]*reg[b][0]@(d.xmat[bid[b]].reshape(3,3).T@(p-d.xpos[bid[b]]))*1000
    G=[]  # name,parent,joints,mass,com
    ff=m.body_mass.sum();MS=70/84.265
    def J(j,dof,anch,R=None,t='r',off=0,sc=1,poly=None):
        k=jid[j];p=np.mean([Tm(b,d.xanchor[k]) for b in anch],0);a=(Rb(R) if R else np.eye(3))@d.xaxis[k]
        c=poly if poly is not None else (EQ[j][1].tolist() if j in EQ and EQ[j][0] else [0,1])
        if t=='t': c=[x*1000*sc for x in c]
        c=[round(float(x),6) for x in c]
        while len(c)>1 and c[-1]==0: c.pop()
        return dict(d=dof,t=t,a=a.round(5).tolist(),p=p.round(2).tolist(),c=c)
    def g(n,par,js,bodies=(),com=None):
        M=0;c=np.zeros(3)
        for b,al in bodies:
            w=m.body_mass[bid[b]];M+=w;c+=w*(Tm(al,d.xipos[bid[b]]))
        G.append(dict(n=n,p=par,j=js,m=round(float(M*MS),3),c=(c/M).round(1).tolist() if M else com or [0,0,0]))
    g('pelvis',None,[],[('sacrum','pelvis'),('pelvis','pelvis')])
    fr=dict(FE=[.125,.185,.204,.231,.255],LB=[.1355,.1811,.2453,.2501,.188],AR=[.2,.2,.2,.2,.2])
    jn={5:('flex_extension','lat_bending','axial_rotation'),4:('L4_L5_FE','L4_L5_LB','L4_L5_AR'),3:('L3_L4_FE','L3_L4_LB','L3_L4_AR'),2:('L2_L3_FE','L2_L3_LB','L2_L3_AR'),1:('L1_L2_FE','L1_L2_LB','L1_L2_AR')}
    par='pelvis'
    for i,k in enumerate((5,4,3,2,1)):
        b=f'lumbar{k}';g(f'L{k}',par,[J(jn[k][q],D_,[b],poly=[0,fr[w][i]]) for q,(D_,w) in enumerate((('sFE','FE'),('sLB','LB'),('sAR','AR')))],[(b,b)]);par=f'L{k}'
    g('chest','L1',[],[('torso','lumbar1')])
    hd=[dict(d='hN',t='r',a=[1,0,0]),dict(d='hT',t='r',a=[0,1,0]),dict(d='hY',t='r',a=[0,0,1])]
    g('neck','chest',[dict(h,p=[-.5,-62,1392],c=[0,.5 if h['d']!='hY' else .35]) for h in hd]);G[-1].update(m=round(.25*MS,2),c=[0,-75,1430])
    g('head','neck',[dict(h,p=[-.5,-76,1474],c=[0,.5 if h['d']!='hY' else .65]) for h in hd]);G[-1].update(m=4.6,c=[0,-90,1545])
    sh=['humerus_r','humerus_r']
    arm=lambda n:m.body_mass[bid[n]]
    g('clav','chest',[J('sternoclavicular_r2_r','aE',['clavicle_r']),J('sternoclavicular_r3_r','aE',['clavicle_r'])],[('clavicle_r','clavicle_r')])
    g('scap','clav',[J('unrotscap_r3_r','aE',['clavicle_r','scapula_r']),J('unrotscap_r2_r','aE',['clavicle_r','scapula_r']),J('acromioclavicular_r2_r','aE',['clavicle_r','scapula_r']),J('acromioclavicular_r3_r','aE',['clavicle_r','scapula_r']),J('acromioclavicular_r1_r','aE',['clavicle_r','scapula_r'])],[('scapula_r','scapula_r')])
    H=['humerus_r'];g('hum','scap',[J('unrothum_r1_r','aE',H),J('unrothum_r3_r','aE',H),J('unrothum_r2_r','aE',H),J('elv_angle_r','aP',H),J('shoulder_elv_r','aE',H),J('shoulder1_r2_r','aP',H),J('shoulder_rot_r','aR',H,'humerus_r')],[('humerus_r','humerus_r')])
    g('ulna','hum',[J('elbow_flexion_r','eF',['humerus_r','ulna_r'],'ulna_r')],[('ulna_r','ulna_r')])
    g('rad','ulna',[J('pro_sup_r','pS',['radius_r'],'radius_r')],[('radius_r','radius_r')])
    hand=[b for b in bid if b.endswith('_r') and bid['lunate_r']<=bid[b]<bid['myoarm_l_root']]
    g('hand','rad',[J('deviation_r','wD',['lunate_r'],'radius_r'),J('flexion_r','wF',['lunate_r'],'radius_r')],[(b,'thirdmc_r') for b in hand])
    # fingers: centres from the atlas bones themselves, axes from MyoSim
    fn={2:'index finger',3:'middle finger',4:'ring finger',5:'little finger'}
    def cen(a,b):
        A,B_=V(a),V(b);dd,j=cKDTree(B_).query(A);q=np.argsort(dd)[:max(12,len(dd)//60)];return (A[q].mean(0)+B_[j[q]].mean(0))/2
    axd=lambda n:next(v for v in (V(n),))
    def long(n):
        v=V(n);u,s,vt=np.linalg.svd(v-v.mean(0),full_matrices=False);return vt[0]
    hr=Rb('thirdmc_r')
    def fj(dof,jn_,c,p,bone):
        j=jid.get(jn_) or jid[jn_[:-2]];a=hr@d.xaxis[j];l=long(bone);a=a-l*(a@l);a/=np.linalg.norm(a);return dict(d=dof,t='r',a=a.round(5).tolist(),p=p.round(2).tolist(),c=[0,c])
    mc='right first metacarpal bone';P1='proximal phalanx of right thumb';P2='distal phalanx of right thumb'
    g('d1a','hand',[fj('fF','cmc_flexion',-.35,cen(mc,'right trapezium'),mc)]);g('d1b','d1a',[fj('fF','mp_flexion_r',-.5,cen(P1,mc),P1)]);g('d1c','d1b',[fj('fF','ip_flexion_r',-.8,cen(P2,P1),P2)])
    for k in range(2,6):
        mc=f'right {O12[k-1]} metacarpal bone';a,b,c=[f'{x} phalanx of right {fn[k]}' for x in('proximal','middle','distal')]
        g(f'd{k}a','hand',[fj('fF',f'mcp{k}_flexion_r',1.4,cen(a,mc),a)]);g(f'd{k}b',f'd{k}a',[fj('fF',f'pm{k}_flexion_r',1.55,cen(b,a),b)]);g(f'd{k}c',f'd{k}b',[fj('fF',f'md{k}_flexion_r',1.0,cen(c,b),c)])
    F=['femur_r'];g('thigh','pelvis',[J('hip_flexion_r','hF',['pelvis','femur_r']),J('hip_adduction_r','hA',['pelvis','femur_r']),J('hip_rotation_r','hR',['pelvis','femur_r'],'femur_r')],[('femur_r','femur_r')])
    K=['femur_r','tibia_r'];g('shin','thigh',[J('knee_angle_translation2_r','kF',K,'femur_r','t',sc=.95),J('knee_angle_translation1_r','kF',K,'femur_r','t',sc=.95),J('knee_angle_r','kF',K,'femur_r'),J('knee_angle_rotation2_r','kF',K,'femur_r'),J('knee_angle_rotation3_r','kF',K,'femur_r')],[('tibia_r','tibia_r')])
    g('pat','thigh',[J('knee_angle_beta_translation2_r','kF',['femur_r'],'femur_r','t',sc=.97),J('knee_angle_beta_translation1_r','kF',['femur_r'],'femur_r','t',sc=.97),J('knee_angle_beta_rotation1_r','kF',['patella_r'],'femur_r')])
    g('foot','shin',[J('ankle_angle_r','nF',['tibia_r','calcn_r'],'tibia_r')],[('talus_r','calcn_r'),('calcn_r','calcn_r'),('toes_r','calcn_r')])
    g('toes','foot',[J('mtp_angle_r','tF',['calcn_r'],'calcn_r')])
    # mirror to the left
    side=[x for x in G if x['n'] not in('pelvis','L5','L4','L3','L2','L1','chest','neck','head')];sn={x['n'] for x in side};mid=[x for x in G if x['n'] not in sn]
    out=list(mid)
    for s in 'RL':
        for x in side:
            y=json.loads(json.dumps(x));y['n']+=s;y['p']=x['p']+(s if x['p'] in sn else '')
            for j in y['j']:
                j['d']+=s
                if s=='L':
                    j['p'][0]*=-1
                    j['a']=[j['a'][0],-j['a'][1],-j['a'][2]] if j['t']=='r' else [-j['a'][0],j['a'][1],j['a'][2]]
            if s=='L': y['c'][0]*=-1
            out.append(y)
    ix={x['n']:i for i,x in enumerate(out)}
    for x in out: x['p']=ix[x['p']] if x['p'] else -1
    nq=lambda k:round(float(q0[k]),4)
    R0=dict(aP=nq('elv_angle_r'),aE=nq('shoulder_elv_r'),aR=nq('shoulder_rot_r'),eF=nq('elbow_flexion_r'),pS=nq('pro_sup_r'),wD=nq('deviation_r'),wF=nq('flexion_r'),fF=.0,hF=nq('hip_flexion_r'),hA=nq('hip_adduction_r'),hR=nq('hip_rotation_r'),kF=nq('knee_angle_r'),nF=nq('ankle_angle_r'),tF=0.)
    print(len(out),'groups, mass',round(sum(x['m'] for x in out),1),[(x['n'],x['m'],x['c']) for x in out if x['m']>.5][:14])
    json.dump(dict(groups=out,rest=R0),open('rig.json','w'))
