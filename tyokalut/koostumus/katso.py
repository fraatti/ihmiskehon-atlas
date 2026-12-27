import numpy as np,sys;from PIL import Image
z=np.load(sys.argv[1]);L=z['L'];O=z['O'];h=z['h'];C=np.array([[255,255,255],[245,215,120],[230,230,210],[150,90,160],[170,210,240],[240,140,20]],np.uint8);A=np.full(L.shape+(3,),0,np.uint8);A[L<6]=C[L[L<6]];r=np.random.default_rng(1).integers(120,220,1000);A[L>=100]=np.stack([r[L[L>=100]%1000],r[L[L>=100]%1000]*0+60,r[L[L>=100]%1000]*0+50],1)
I=[A[:,:,int((q-O[2])/h)].transpose(1,0,2) for q in map(float,sys.argv[3].split(','))];S=A[int((5-O[0])/h)].transpose(1,0,2)[::-1]
k=int(sys.argv[4]);rows=[np.kron(x,np.ones((k,k,1),np.uint8)) for x in I+[S]];w=max(x.shape[1] for x in rows);Image.fromarray(np.vstack([np.pad(x,((4,0),(0,w-x.shape[1]),(0,0))) for x in rows])).save(sys.argv[2])
