import zipfile,numpy as np,json
from scipy.spatial import cKDTree
z=zipfile.ZipFile('lataukset/du_vhf/Final 3D STL Models-stl.zip');dt=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
stl=lambda n:np.frombuffer(z.read('Final 3D STL Models-stl/'+n),dt,offset=84)['v'].reshape(-1,3).astype(float)[::7]
m=json.load(open('osat_luut_lihakset/muunnos.json'))['du_lps_to_atlas'];R1=np.array(m['R'])@np.diag([-1,-1,1]);t1=np.array(m['t']);q=np.load('data/du_hra.npz');R2,t2=q['R'],q['s']
H=np.concatenate([np.load(f'osat_lantio/N_{n}.npz')['v'] for n in('lonkkaluu_L','lonkkaluu_R','ristiluu')]);t=cKDTree(H)
P=np.concatenate([stl(f'{s}/VHF_{s}_Bone_Pelvis_smooth.stl') for s in('Left','Right')]);S=stl('Left/VHF_Left_Bone_Sacrum_smooth.stl');F=stl('Left/VHF_Left_Bone_Phalanges_smooth.stl')
for n,R,s in(('muunnos.json',R1,t1),('du_hra',R2,t2)):
    print(n,'lonkat',np.percentile(t.query(P@R.T+s)[0],[50,90]).round(1),'risti',np.percentile(t.query(S@R.T+s)[0],[50,90]).round(1),'keskiero',((P@R.T+s).mean(0)-H.mean(0)).round(1),'varpaat',(F@R.T+s).mean(0).round(1))
