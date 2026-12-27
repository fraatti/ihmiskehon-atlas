import numpy as np
def lue(p):
    b=open(p,'rb').read();h=b.index(b'end_header\n')+11;H=b[:h].decode();n=int(H.split('element vertex ')[1].split()[0])
    T={'float':'<f4','uchar':'u1','double':'<f8','int':'<i4'};d=[]
    for l in H.split('element vertex')[1].split('element face')[0].splitlines():
        if l.startswith('property'):_,t,k=l.split();d.append((k,T[t]))
    return np.frombuffer(b,np.dtype(d),n,h)
