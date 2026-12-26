import os,sys,numpy as np
D=sys.argv[1];dt=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
nm=dict(l.rstrip().split('|',1) for l in open('names.txt'))
for f in sorted(os.listdir(D)):
    m=np.fromfile(D+'/'+f,dt,offset=84);v=m['v'].reshape(-1,3)
    a,b=v.min(0),v.max(0);k=f[:-4]
    print(k,nm.get(k[3:] if k.startswith('FMA') else k[2:],nm.get(k[3:],'?')),len(m),*a.round(1),*b.round(1),sep='|')
