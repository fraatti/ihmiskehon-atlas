# Separates the teeth of one CBCT (STS-3D-Tooth ROI_L_019, 0.156x0.156x0.15 mm) and finds enamel, dentine and pulp in each right-side tooth.
import numpy as np,json,sys
from scipy import ndimage as nd
from skimage.segmentation import watershed
a=np.load('lataus/sts/a19.npy').astype('f4');m=np.load('lataus/sts/m19.npy')
g=nd.gaussian_filter(a,.6)
T=nd.binary_erosion(m,iterations=1)&(g>650)
T=nd.binary_opening(T,iterations=1)
f=np.stack([nd.binary_fill_holes(s) for s in T])
d=nd.distance_transform_edt(f,sampling=(.15,.156,.156)).astype('f4')
mk=np.zeros(f.shape,'i4');n=0;S={}
for z,na in((96,'lower'),(238,'upper')):
    l,k=nd.label(nd.binary_erosion(f[z],iterations=2))
    for i in range(1,k+1):
        c=nd.center_of_mass(l==i);ar=(l==i).sum()
        if ar<40:continue
        n+=1;mk[z][l==i]=n;S[n]=(na,round(c[1]),round(c[0]),int(ar))
for k,v in S.items():print(k,v)
np.savez('seg/pohja.npz',f=f,d=d,mk=mk);json.dump(S,open('seg/merkit.json','w'))
