"""After suorista.py the points have slid along the surface, but each still bends with the bones of its old place. python3 omat_painot.py <work folder> <the surface before suorista.py> <now>
Each slid point takes its shares of the bones from the nearest points of the same muscle on the surface before."""
import json, sys, numpy as np; from scipy.spatial import cKDTree as KD
W, A, B = sys.argv[1:4]; w = np.fromfile(W + '/w', np.uint8).reshape(-1, 8); new = w.copy(); n = int(w[:, :4].max()) + 1; a, b = (np.fromfile(W + '/' + f).reshape(-1, 3) for f in (A, B)); G = set(json.load(open(W + '/omat.json'))['lihakset']); c = 0
for m in json.load(open(W + '/osat.json')):
    if m['s'] != 'muscle' or m['n'] not in G: continue
    s = slice(m['v0'], m['v0'] + m['v']); far = np.linalg.norm(a[s] - b[s], axis=1); k = np.where(far > .5)[0]; k = k[k >= 0]
    if not len(k): continue
    D = np.zeros((m['v'], n)); [np.add.at(D, (np.arange(m['v']), w[s][:, i]), w[s][:, 4 + i]/255.) for i in range(4)]
    d, j = KD(a[s]).query(b[s][k], 10); q = 1/(d + .5)**2; q /= q.sum(1)[:, None]; F = np.einsum('ij,ijk->ik', q, D[j]); t = np.clip((far[k] - .5)/1.5, 0, 1)[:, None]; F = F*t + D[k]*(1 - t)
    i = np.argsort(-F, axis=1, kind='stable')[:, :4]; v = np.take_along_axis(F, i, 1); v[v < .01] = 0; v = v/v.sum(1)[:, None]*255; q = np.floor(v).astype(int); rest = 255 - q.sum(1); o = np.argsort(-(v - q), axis=1, kind='stable')
    for z in range(4): q[np.arange(len(q)), o[:, z]] += rest > z
    new[m['v0'] + k, :4] = np.where(q > 0, i, 0); new[m['v0'] + k, 4:] = q; c += len(k)
new.tofile(W + '/w1'); print('painot', c, 'pistettä')
