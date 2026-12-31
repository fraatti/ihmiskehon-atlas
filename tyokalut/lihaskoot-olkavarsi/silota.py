"""After vaisto.py: takes away the bumps that the change of size made, not the fibres of the model. python3 silota.py <work folder> <from> <to> [mm]
The movement of each muscle, not its surface, is smoothed along the surface; then the muscle gets its size back with a smooth push along its normals."""
import json, sys, numpy as np
from scipy.sparse import coo_matrix, diags
W, A, B = sys.argv[1:4]; MM = float(sys.argv[4]) if len(sys.argv) > 4 else 7.
M = json.load(open(W + '/osat.json')); X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); OUT = X.copy()
vol = lambda x, t: np.einsum('ij,ij', x[t[:, 0]], np.cross(x[t[:, 1]], x[t[:, 2]]))/6
for m in M:
    s = slice(m['v0'], m['v0'] + m['v']); d = (X - X0)[s]
    if m['s'] != 'muscle' or np.abs(d).max() < .05: continue
    _, one, inv = np.unique(np.round(X0[s], 3), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); t = inv[T[m['f0']:m['f0'] + m['f']]]; x0 = X0[s][one]; u = d[one]; n = len(one)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); e = np.unique(e[e[:, 0] != e[:, 1]], axis=0); l = np.linalg.norm(x0[e[:, 0]] - x0[e[:, 1]], axis=1); w = 1/np.maximum(l, .3)
    L = coo_matrix((w, (e[:, 0], e[:, 1])), (n, n)).tocsr(); area = np.zeros(n); f = np.linalg.norm(np.cross(x0[t[:, 1]] - x0[t[:, 0]], x0[t[:, 2]] - x0[t[:, 0]]), axis=1)/6; [np.add.at(area, t[:, i], f) for i in range(3)]
    from scipy.sparse.linalg import factorized
    # implicit diffusion: (area + s²/2 K) v = area u, with edge weights ~ cotangent-like by length
    K = diags(np.asarray(L.sum(1)).ravel()) - L; h = np.median(l); solve = factorized((diags(np.maximum(area, 1e-3)) + MM**2/4*h*.6*K).tocsc()); v = u
    for _ in range(2): v = np.stack([solve(np.maximum(area, 1e-3)*v[:, i]) for i in range(3)], 1)
    still = np.clip(np.linalg.norm(u, axis=1)/.6, 0, 1)[:, None]; v = v*still # where nothing moved (attachments) nothing moves now
    x = x0 + v; goal = vol(x0 + u, t)
    for _ in range(3):
        nn = np.zeros((n, 3)); c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); [np.add.at(nn, t[:, i], c/6) for i in range(3)]; q = np.linalg.norm(nn, axis=1); g = still[:, 0]*np.sign(goal); x = x + (nn/np.maximum(q, 1e-9)[:, None])*(g*(goal - vol(x, t))/max((q*still[:, 0]).sum(), 1e-9)*np.sign(goal))[:, None]
    OUT[s] = x[inv]; print('%-36s%s %.1f -> %.1f cm3, suurin muutos %.1f mm' % (m['n'], m['e'], abs(goal)/1e3, abs(vol(x, t))/1e3, np.linalg.norm(x - x0 - u, axis=1).max()))
OUT.tofile(W + '/' + B)
