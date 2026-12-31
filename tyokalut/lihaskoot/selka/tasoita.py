"""Local smoothing: python3 tasoita.py <work folder> <from> <to> <rounds> id:x,y,z:radius ..."""
import json, sys, numpy as np, scipy.sparse as sp
W, A, B, N = sys.argv[1:5]; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
for a in sys.argv[5:]:
    i, p, r = a.split(':'); m = M[i]; P = X[m['v0']:m['v0'] + m['v']]; F = T[m['f0']:m['f0'] + m['f']]; F = F - m['v0'] if F.min() >= m['v0'] else F; _, inv = np.unique(P.round(3), axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1; V = np.zeros((n, 3)); V[inv] = P; F = inv[F]
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); G = sp.coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); G.data[:] = 1; k = 1/np.asarray(G.sum(1)).clip(1); w = np.exp(-(np.linalg.norm(V - np.array([float(v) for v in p.split(',')]), axis=1)/float(r))**4)[:, None]; V0 = V.copy()
    for _ in range(int(N)):
        for s in (.5, -.52): V = V + s*w*(k*(G@V) - V)
    P[:] = V[inv]; print(m['n'], m['e'], 'suurin siirto', np.linalg.norm(V - V0, axis=1).max().round(2))
X.tofile(W + '/' + B)
