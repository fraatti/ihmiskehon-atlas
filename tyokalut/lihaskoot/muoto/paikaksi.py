"""Takes the folds out of a muscle only where they are, for one that suorista.py does not get close enough to: python3 paikaksi.py <work folder> <points> <taso/muoto.json> [points to compare with, default x]
The move from the original surface is evened out round each fold and sharp edge, wider each time, until testit/muoto.mjs would let it through. The rest of the surface stays. The limits are those of the model compared with."""
import json, os, sys
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mitta import * # noqa
W = sys.argv[1] + '/'; M = json.load(open(W + 'osat.json')); T = np.fromfile(W + 't', '<u4').reshape(-1, 3).astype(int); X0, X = (np.fromfile(W + f).reshape(-1, 3) for f in ((sys.argv[4:] + ['x'])[0], sys.argv[2])); LIM = json.load(open(sys.argv[3])); OWN = {n for g in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../tavoite.json'))['ryhmat'].values() for n in g[0]}
for m in M:
    if m['s'] != 'muscle' or m['n'] not in OWN or np.abs(X[m['v0']:m['v0'] + m['v']] - X0[m['v0']:m['v0'] + m['v']]).max() < .02: continue
    s = slice(m['v0'], m['v0'] + m['v']); i, back, f = weld(X0[s], T[m['f0']:m['f0'] + m['f']]); v0, was = X0[s][i], X[s][i]; x = was.copy(); a = LIM.get(m['id'], {}); E = edges(f); lt, lr = a.get('taite', 0) + 3, a['repeama'] + 7 if 'repeama' in a else 55; n = len(v0)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; k = np.asarray(A.sum(1)).ravel(); L = diags(1/np.maximum(k, 1)) @ A + diags((k == 0)*1.); best = None
    for turn in range(80):
        if np.linalg.norm(x - was, axis=1).max() > 9: break # further than this it would change the shape
        nf, bf = folds(x, f); rr, es = sharp(x, f, E); q = max(nf - lt, 0) + 2*max(rr - lr, 0)
        if best is None or q < best[0]: best = (q, x.copy(), nf, rr)
        if q == 0: break
        bad = np.concatenate([np.unique(k).astype(int) for k, on in ((bf, nf > lt), (es, rr > lr)) if on and len(k)]); h = cKDTree(x[bad]).query(x)[0]; w = np.exp(-(h/(5 + turn*.05))**2)[:, None]*.8; base = v0 if turn < 40 else 0*v0; d = x - base # late: the surface itself, not the move
        for _ in range(6): d = d*(1 - w) + (L @ d)*w
        x = base + d
    X[s] = best[1][back]
    if turn: print(m['n'], m['e'], 'läpi', best[2], 'särmä %.0f/%.0f' % (best[3], lr), 'kierroksia', turn, 'siirtymä enintään %.1f mm' % np.linalg.norm(best[1] - was, axis=1).max())
X.tofile(W + sys.argv[2])
