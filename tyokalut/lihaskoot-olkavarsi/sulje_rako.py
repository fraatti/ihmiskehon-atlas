"""Two muscles that lie against each other in people: one grows over the gap that has opened between them. python3 sulje_rako.py <work folder> <from> <to> <z from> <z to> <muscle=other,other> ...   SIVUSTO=<site>: folds are measured with the accuracy of the file.
Only the face towards the other muscle moves, up to 0.9 mm from it and 2 mm from everything else (vessels and nerves run between them, and it must not close around them)."""
import json, os, sys, numpy as np; from scipy.spatial import cKDTree as KD
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mitta import weld, folds, sharp
_s = json.load(open(os.environ['SIVUSTO'] + '/data/osat.json')); _g, _lo = _s['sc']/65535, np.array(_s['lo']); grid = lambda x: np.round((x - _lo)/_g)*_g + _lo
W, A, B, Z0, Z1 = sys.argv[1:6]; Z0, Z1 = float(Z0), float(Z1); M = json.load(open(W + '/osat.json')); by = {m['id']: m for m in M}; rd = lambda f: np.fromfile(W + '/' + f).reshape(-1, 3); X0, X = rd('x'), rd(A); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
vol = lambda x, t: np.einsum('ij,ij->i', x[t[:, 0]] - x[0], np.cross(x[t[:, 1]] - x[0], x[t[:, 2]] - x[0])).sum()/6000
def points(m): # corners, middles of the edges and of the triangles
    q = X[m['v0']:m['v0'] + m['v']][T[m['f0']:m['f0'] + m['f']]]; return np.concatenate([q.reshape(-1, 3), (q + q[:, [1, 2, 0]]).reshape(-1, 3)/2, q.mean(1)])
def normals(m): # of the same points, outwards
    t = T[m['f0']:m['f0'] + m['f']]; x = X[m['v0']:m['v0'] + m['v']]; q = x[t]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])*np.sign(vol(x, t)); c = np.repeat(c/np.maximum(np.linalg.norm(c, axis=1), 1e-9)[:, None], 3, 0); return np.concatenate([c, c, c[::3]])
for a in sys.argv[6:]:
    i, o = a.split('='); o = o.split(','); m = by[i]; s = slice(m['v0'], m['v0'] + m['v']); t = T[m['f0']:m['f0'] + m['f']]; x = X[s].copy(); start = x.copy(); lo, hi = x.min(0) - 3, x.max(0) + 3
    rest = KD(np.concatenate([points(q) for q in M if q['id'] != i and q['id'] not in o and ((X[q['v0']:q['v0'] + q['v']].min(0) < hi) & (X[q['v0']:q['v0'] + q['v']].max(0) > lo)).all()])); mate = KD(np.concatenate([points(by[q]) for q in o])); mn = np.concatenate([normals(by[q]) for q in o])
    _, inv = np.unique(np.round(X0[s], 3), axis=0, return_inverse=True); inv = inv.reshape(-1); sg = np.sign(vol(x, t)); v0 = abs(vol(x, t)); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); ei = inv[e]
    for r in range(120):
        c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])*sg; n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[t[:, k]], c) for k in range(3)]; n = n[inv]/np.maximum(np.linalg.norm(n[inv], axis=1), 1e-9)[:, None]
        d, k = mate.query(x); u = (mate.data[k] - x)/np.maximum(d, 1e-6)[:, None]; face = np.clip(((u*n).sum(1) - .4)/.3, 0, 1); end = np.clip(np.minimum(x[:, 2] - Z0, Z1 - x[:, 2])/12, 0, 1)
        h = np.clip((d - .9)/.6, 0, 1)*np.clip((8 - d)/3, 0, 1)*face*end; g = np.zeros(inv.max() + 1); g[inv] = h
        for _ in range(3): z = np.zeros(len(g)); q = np.zeros(len(g)); np.add.at(z, ei[:, 0], g[ei[:, 1]]); np.add.at(z, ei[:, 1], g[ei[:, 0]]); np.add.at(q, ei[:, 0], 1); np.add.at(q, ei[:, 1], 1); g = .5*g + .5*z/np.maximum(q, 1)
        w = (((x - mate.data[k])*mn[k]).sum(1) > 0)*g[inv]*np.clip((d - .9)/.6, 0, 1)*np.clip((rest.query(x)[0] - 2.3)/2.5, 0, 1); q = np.zeros((inv.max() + 1, 3)); np.add.at(q, inv, u*face[:, None] + 1e-3*n) # one common direction for a neighbourhood, so that the points do not cross
        for _ in range(6): z = q.copy(); np.add.at(z, ei[:, 0], q[ei[:, 1]]); np.add.at(z, ei[:, 1], q[ei[:, 0]]); q = z/np.maximum(np.linalg.norm(z, axis=1), 1e-9)[:, None]
        x = x + q[inv]*(w*.15)[:, None]
    grown = x.copy(); i1, _, f = weld(X0[s], t); keep = np.ones(len(x)); a0, b0 = folds(grid(start)[i1], f)[0], sharp(grid(start)[i1], f)[0] # what grew stays only where the surface does not fold
    for r in range(30):
        z = grid(x)[i1]; a, h = folds(z, f); b, e2 = sharp(z, f)
        if a <= a0 and b <= b0 + 3: break
        bad = np.concatenate([h, np.unique(e2)]) if b > b0 + 3 else h; keep = keep*(1 - .4*np.exp(-(KD(z[bad]).query(x)[0]/6)**2)); keep[keep < .05] = 0; x = start + (grown - start)*keep[:, None]
    X[s] = x; print(m['n'], round(v0, 1), '->', round(abs(vol(x, t)), 1), 'taitteita', a0, '->', a, 'särmä %.0f -> %.0f' % (b0, b), 'eniten %.2f mm' % np.linalg.norm(x - start, axis=1).max())
X.tofile(W + '/' + B)
