from cl import *
for rx,b in (('sartorius|gracilis|semitendinosus','tibia'),('part of (left|right) deltoid','humerus')):
    for k in find(rx,('muscle',)):
        s=P[k]['en'].split()[-2 if 0 else 0];sd_=P[k]['e'];bk=[j for j,p in enumerate(P) if p['s']=='bone' and re.search(('left' if sd_=='L' else 'right')+' '+b,p['en'])][0];x=X[sl(k)];z,i,c=near(x,X[sl(bk)],tri(bk));zt=x[:,2].min()
        print(nm(k),bk,'kärki 8 mm: %.1f..%.1f'%(z[x[:,2]<zt+8].min(),z[x[:,2]<zt+8].max()),' tasoittain',[(int(h),round(float(z[(x[:,2]>=h)&(x[:,2]<h+10)].min()),1)) for h in np.arange(zt,zt+90,10) if ((x[:,2]>=h)&(x[:,2]<h+10)).any()])
for a in find('Etummaiset säärilask',('vein',)):print(nm(a),[(nm(b),round(float(dist(a,b)[0]),1)) for b in range(len(P)) if P[b]['s']=='vein' and b!=a and dist(a,b)[0]<30 and np.linalg.norm(0)>=0], 'alapään lähin', [(nm(b),round(float(near(np.array([[ -80 if P[a]['e']=='R' else 81,-82,102.]]),X[sl(b)],tri(b))[0][0]),1)) for b in (977,978)])
for k in find('lonkkalaskimo|reisilaskimo',('vein',)):
    if P[k]['e']=='L' and 'Sis' not in P[k]['n']:
        for L in center(k):print(nm(k),[(l[0].round().astype(int).tolist(),round(l[1],1)) for l in L if 780<l[0][2]<860])
