"""Evens out the surface of the muscles named in OSAT, by default all of the arm and the shoulder: OSAT="Olkalihas" python3 tasoita.py <work folder> [points of the model with the old muscles, default x] [how far in mm, default 20]
The difference to the old model is evened out along the surface, so that the new place, fullness and size stay, but the bumps and steps of the scans go and the fine relief is that of the old model."""
import json, os, sys
import numpy as np
from scipy.sparse import coo_matrix, diags
W = sys.argv[1] + '/'; OLDF, WIDE = (sys.argv[2:] + ['x', '20'][len(sys.argv[2:]):])[:2]
M = json.load(open(W + 'osat.json')); read = lambda f: np.fromfile(W + f).reshape(-1, 3); OLD, X = read(OLDF), read('x1'); T = np.fromfile(W + 't', '<u4').reshape(-1, 3).astype(np.int64); OWN = {n for g in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/tavoite-olkavarsi.json'))['ryhmat'].values() for n in g[0]}
if os.environ.get('OSAT'): OWN = set(os.environ['OSAT'].split('|'))
vol = lambda x, t: abs(np.einsum('ij,ij->', x[t[:, 0]], np.cross(x[t[:, 1]], x[t[:, 2]])))/6e3
def normals(x, t): c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); n = np.zeros_like(x); [np.add.at(n, t[:, i], c) for i in range(3)]; return n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], np.linalg.norm(c, axis=1).sum()/2
for m in M:
    s = slice(m['v0'], m['v0'] + m['v'])
    if m['s'] != 'muscle' or m['n'] not in OWN or np.abs(X[s] - OLD[s]).max() < .02: continue
    _, first, one = np.unique(np.round(OLD[s], 3), axis=0, return_index=True, return_inverse=True); one = one.reshape(-1); t = one[T[m['f0']:m['f0'] + m['f']]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]; o, x = OLD[s][first], X[s][first]; n = len(o)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); l = np.maximum(np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1), .5); A = coo_matrix((np.r_[1/l, 1/l], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); k = np.asarray(A.sum(1)).ravel(); L = diags(1/np.maximum(k, 1e-9)) @ A + diags((k == 0)*1.)
    d = x - o; size = vol(x, t); step = np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1)
    # the length of a step differs from muscle to muscle: as many rounds as it takes to even out WIDE mm
    rounds = int(np.clip((float(WIDE)/np.median(step))**2, 2, 400))
    for _ in range(rounds): d = .3*d + .7*(L @ d)
    y = o + d; sg = np.sign(np.einsum('ij,ij->', y[t[:, 0]] - y.mean(0), np.cross(y[t[:, 1]] - y.mean(0), y[t[:, 2]] - y.mean(0))))
    for _ in range(4): q, area = normals(y, t); y += sg*q*(size - vol(y, t))*1e3/area
    move = np.linalg.norm(y - x, axis=1); print(m['n'], m['e'], 'kierroksia', rounds, 'koko %.1f -> %.1f' % (size, vol(y, t)), 'siirtymä %.1f, 95 %% %.1f, enintään %.1f mm' % (move.mean(), np.quantile(move, .95), move.max())); X[s] = y[one]
X.tofile(W + 'x1')
