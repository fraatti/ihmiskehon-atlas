import sys;from lib import *;Z=np.load(H+sys.argv[1]);h,c,n=Z['hit'],Z['cnt'],Z['names'];m=h.max(0)
for k in np.argsort(-m)[:int(sys.argv[2])]:
    q=Z['q'];s=OW[q]==k;j=np.flatnonzero(s)[Z['mx'][s].argmax()];w=np.argsort(-h[:,k])[:3];print(f"{m[k]:.1f} mm {nm(k)} kohdassa {D0[q[j]].round().astype(int).tolist()} ; {(c[:,k]>0).sum()} asentoa; {', '.join(str(n[i]) for i in w)}") if 0 else print(f"{m[k]:.1f} mm {nm(k)}; >1mm {(c[:,k]>0).sum()} asentoa; {', '.join(f'{n[i]} {h[i,k]:.0f}' for i in w)}")
