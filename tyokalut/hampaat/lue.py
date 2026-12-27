import numpy as np,json,trimesh
S='/tmp/claude-0/s/453578437598/scratchpad/';H=S+'teht_hammas/'
M=json.load(open(S+'site/data/osat.json'));P=M['parts'];IX=json.load(open(H+'nyt/ix.json'));_V=np.fromfile(H+'nyt/v.bin','<f4').reshape(-1,3).astype(float);_F=np.fromfile(H+'nyt/f.bin','<u4').reshape(-1,3).astype(np.int64)
v=lambda i:_V[IX[i][0]:IX[i][0]+IX[i][1]];f=lambda i:_F[IX[i][2]:IX[i][2]+IX[i][3]]
EN={}
for i,p in enumerate(P):EN.setdefault(p['en'],i)
ID={p['id']:i for i,p in enumerate(P)}
def tm(i):
    t=trimesh.Trimesh(v(i),f(i),process=False);t.merge_vertices(merge_tex=True,merge_norm=True)
    if t.volume<0:t.invert()
    return t
T=['central_incisor','lateral_incisor','canine','first_premolar','second_premolar','first_molar','second_molar']
def ham(sd,ul,k):
    n={'central_incisor':'central secondary incisor','lateral_incisor':'lateral secondary incisor','canine':'secondary canine','first_premolar':'first secondary premolar','second_premolar':'second secondary premolar','first_molar':'first secondary molar','second_molar':'second secondary molar'}[k]
    return EN[f'{sd} {ul} {n} tooth']
