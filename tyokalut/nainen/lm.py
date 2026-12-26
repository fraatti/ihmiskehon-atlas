import numpy as np
from base import rows
B='bp/assets/BodyParts3D_data/stl/'
dt=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
ID={en.replace(', nsn',''):i for i,en in rows()}
def V(en): return np.fromfile(B+ID[en]+'.stl',dt,offset=84)['v'].reshape(-1,3)
def sec(v,z,w=4):
    m=v[abs(v[:,2]-z)<w]; return None if len(m)<3 else np.r_[m.min(0)[:2],m.max(0)[:2]].round(0)
if __name__=='__main__':
    for en in ['left femur','left tibia','left fibula','left humerus','left ulna','left radius','central canal of spinal cord','left subclavian artery','left external iliac artery','left external iliac vein','left subclavian vein','medulla oblongata','left piriformis','left talus','left calcaneus','left third metacarpal bone','left first metacarpal bone','left fifth metacarpal bone','left hip bone','left first metatarsal bone','left patella','left common carotid artery']:
        v=V(en);a,b=v.min(0),v.max(0);print(en,a.round(),b.round())
        for t in np.linspace(.03,.97,6 if 'art' in en or 'vein' in en or 'canal' in en else 5): 
            z=a[2]+t*(b[2]-a[2]);print('   z',round(float(z)),sec(v,z))
    for n in ['atlas','seventh cervical vertebra','sixth thoracic vertebra','twelfth thoracic vertebra','second lumbar vertebra','fifth lumbar vertebra','sacrum']:
        v=V(n);print(n,v.min(0).round(),v.max(0).round())
