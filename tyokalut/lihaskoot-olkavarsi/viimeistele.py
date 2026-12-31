"""The last small touches, place by place, from the list of a json file. python3 viimeistele.py <work folder> <from> <to> <list.json>
[part, place [x, y, z] or number of a point, what, mm, width]: 'sisaan' the surface moves in by mm, 'takaisin' the part goes back towards where it was by the share mm (0..1), 'jaykka' the same movement for the whole place, so that its shape is the old one, [dx, dy, dz] a direction, 'puolet' both sides get the mean movement."""
import json, sys, numpy as np
from scipy.spatial import cKDTree as KD
W, A, B, L = sys.argv[1:5]; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; rd = lambda f: np.fromfile(W + '/' + f).reshape(-1, 3); X0, X = rd('x'), rd(A); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
for part, at, what, mm, wide in json.load(open(L)):
    m = M[part]; s = slice(m['v0'], m['v0'] + m['v']); x = X[s].copy(); p = x[at] if isinstance(at, int) else None if isinstance(at, str) else np.array(at, float)
    if what == 'puolet':
        n = M[at]; r = slice(n['v0'], n['v0'] + n['v']); f = np.array([-1., 1, 1]); da, db = (X - X0)[s].copy(), (X - X0)[r].copy()
        P, d = np.concatenate([X0[s], X0[r]*f]), np.concatenate([da, db*f]) # both sides laid on each other: one field for both, the mean within about 4 mm
        def field(q): e, k = KD(P).query(q, 40); h = np.exp(-(e/4)**2) + 1e-6; h *= np.where(k < len(da), 1/len(da), 1/len(db)); return (d[k]*h[:, :, None]).sum(1)/h.sum(1)[:, None]
        X[s] = X0[s] + field(X0[s]); X[r] = X0[r] + field(X0[r]*f)*f; continue
    g = np.exp(-(np.linalg.norm(x - p, axis=1)/wide)**2)[:, None]
    if what == 'jaykka': h = np.exp(-(np.linalg.norm(X0[s] - X0[s][np.linalg.norm(x - p, axis=1).argmin()], axis=1)/wide)**2); d = (X0[s] + (h[:, None]*(x - X0[s])).sum(0)/h.sum() - x)*mm
    elif what == 'takaisin': d = (X0[s] - x)*mm
    elif what == 'sisaan':
        t = T[m['f0']:m['f0'] + m['f']]; c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); sg = np.sign(np.einsum('ij,ij', x[t[:, 0]] - p, c)); _, inv = np.unique(np.round(x, 3), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[t[:, i]], c*sg) for i in range(3)]; n = n[inv]; n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; d = -n*mm
    else: d = np.array(what, float); d = d/np.linalg.norm(d)*mm
    X[s] = x + d*g
X.tofile(W + '/' + B)
