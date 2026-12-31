"""A muscle a little under its size grows where there is room: python3 tayta.py <work folder> <from> <to> <part=cm3> ...   Nowhere closer than 0.3 mm to a neighbour that was not touching already."""
import json, os, sys, numpy as np; from scipy.spatial import cKDTree as KD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mitta import weld, folds, sharp
_s = json.load(open(os.environ['SIVUSTO'] + '/data/osat.json')); _g, _lo = _s['sc']/65535, np.array(_s['lo']); grid = lambda x: np.round((x - _lo)/_g)*_g + _lo
W, A, B = sys.argv[1:4]; M = json.load(open(W + '/osat.json')); by = {m['id']: m for m in M}; rd = lambda f: np.fromfile(W + '/' + f).reshape(-1, 3); X0, X = rd('x'), rd(A); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); who = np.concatenate([np.full(m['v'], k) for k, m in enumerate(M)]); first = np.array([m['v0'] for m in M]); assert (np.diff(first) > 0).all()
vol = lambda x, t: np.einsum('ij,ij->i', x[t[:, 0]] - x[0], np.cross(x[t[:, 1]] - x[0], x[t[:, 2]] - x[0])).sum()/6000
def points(m): # corners, middles of the edges and of the triangles
    q = X[m['v0']:m['v0'] + m['v']][T[m['f0']:m['f0'] + m['f']]]; return np.concatenate([q.reshape(-1, 3), (q + q[:, [1, 2, 0]]).reshape(-1, 3)/2, q.mean(1)])
for a in sys.argv[4:]:
    i, want = a.split('='); m = by[i]; s = slice(m['v0'], m['v0'] + m['v']); t = T[m['f0']:m['f0'] + m['f']]; x = X[s].copy(); lo, hi = x.min(0) - 3, x.max(0) + 3
    N = [points(o) for o in M if o['id'] != i and ((X[o['v0']:o['v0'] + o['v']].min(0) < hi) & (X[o['v0']:o['v0'] + o['v']].max(0) > lo)).all()]; near = KD(np.concatenate(N)); _, inv = np.unique(np.round(X0[s], 3), axis=0, return_inverse=True); inv = inv.reshape(-1); v = vol(x, t); sg = np.sign(v); v0 = abs(v); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    for r in range(30):
        v = abs(vol(x, t))
        if v >= float(want): break
        c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])*sg; n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[t[:, k]], c) for k in range(3)]; n = n[inv]/np.maximum(np.linalg.norm(n[inv], axis=1), 1e-9)[:, None]
        d = near.query(x)[0]; h = np.clip((d - 1.5)/3, 0, 1); ei = inv[e]; g = np.zeros(inv.max() + 1); g[inv] = h
        for _ in range(4): z = np.zeros(len(g)); k = np.zeros(len(g)); np.add.at(z, ei[:, 0], g[ei[:, 1]]); np.add.at(z, ei[:, 1], g[ei[:, 0]]); np.add.at(k, ei[:, 0], 1); np.add.at(k, ei[:, 1], 1); g = np.minimum(g, .5*g + .5*z/np.maximum(k, 1))
        x = x + n*(g[inv]*.15)[:, None]
    x0 = X[s].copy(); i1, _, f = weld(X0[s], t); keep = np.ones(len(x)); a0, b0 = folds(grid(x0)[i1], f)[0], sharp(grid(x0)[i1], f)[0]; grown = x.copy() # what grew stays only where the surface does not fold
    for r in range(30):
        z = grid(x)[i1]; a, h = folds(z, f); b, e2 = sharp(z, f)
        if a <= a0 and b <= b0 + 3: break
        bad = np.concatenate([h, np.unique(e2)]) if b > b0 + 3 else h; keep = np.minimum(keep, 1 - .6*np.exp(-(KD(z[bad]).query(x)[0]/(5 + r))**2)*(1 if r < 6 else 1.5)); keep[keep < .05] = 0; x = x0 + (grown - x0)*np.maximum(keep, 0)[:, None]
    print('kohdat', np.unique(z[h].round(-1), axis=0).tolist() if a > a0 else ''); print('taitteita', a0, '->', a, 'särmä %.0f -> %.0f' % (b0, b)); X[s] = x; print(m['n'], m['e'], round(v0, 1), '->', round(abs(vol(x, t)), 1), 'eniten %.2f mm' % np.linalg.norm(x - rd(A)[s], axis=1).max())
X.tofile(W + '/' + B)
