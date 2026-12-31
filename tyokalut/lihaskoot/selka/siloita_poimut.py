"""New sharp folds and places where a muscle goes through itself (poimut.mjs) away: around them the movement of the muscle is made an even function of the place in the start shape, so that it cannot fold.
python3 siloita_poimut.py <work folder> <from> <to> [rounds]   Wider and stronger for a place that comes back round after round."""
import json, os, subprocess, sys, numpy as np
from scipy.spatial import cKDTree as KD
W, A, B = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 14; HERE = os.path.dirname(os.path.abspath(__file__))
T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); M = json.load(open(W + '/osat.json')); X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + A).reshape(-1, 3); hot = np.zeros(len(X)); tree = {}
for r in range(N + 1):
    X.tofile(W + '/' + B); s = subprocess.run(['node', HERE + '/poimut.mjs', W, B, W + '/poimut.json'], capture_output=True, text=True, env={**os.environ, 'HILJAA': '1' if r < N else ''}).stdout; d = json.load(open(W + '/poimut.json')); print(r, 'taitteita', sum(o['folds'] for o in d.values()), 'pisteitä', sum(len(o['pts']) for o in d.values()), s.strip().splitlines()[-1], 'koko %.1f' % sum(o['vol'] for o in d.values()), flush=True)
    if r == N or not any(o['pts'] for o in d.values()): break
    hot *= .8
    for m in M:
        o = d.get(m['id'] + m['e'])
        if not o or not o['pts']: continue
        s = slice(m['v0'], m['v0'] + m['v']); x = X0[s]; i = m['id'] + m['e']
        if i not in tree:
            f = T[m['f0']:m['f0'] + m['f']]; inv = np.unique(np.round(x, 3), axis=0, return_inverse=True)[1].ravel(); c = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[f[:, k]], c) for k in range(3)]; n = n[inv]; tree[i] = (KD(x), n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])
        p = np.array(o['pts']) - m['v0']; hot[o['pts']] += 1; h = hot[s]; near, k = KD(x[p]).query(x); level = h[p][k]; R = 5 + 2.5*np.minimum(level, 5); w = np.clip(1.5 - near/R, 0, 1); q = np.where(w > 0)[0]
        dist, j = tree[i][0].query(x[q], min(90, len(x)), distance_upper_bound=22); ok = np.isfinite(dist); j = np.where(ok, j, 0); sg = (2.5 + 1.3*np.minimum(level[q], 5))[:, None]; g = np.where(ok, np.exp(-(np.where(ok, dist, 0)/sg)**2/2), 0); n = tree[i][1]; g = g*np.where((np.einsum('ik,ijk->ij', n[q], n[j]) > .2) | (dist == 0), 1, np.clip(level[q] - 1.5, 0, 1)[:, None]) # first with the points that face the same way: the belly keeps its thickness
        u = X[s] - x; u[q] += ((u[j]*g[:, :, None]).sum(1)/g.sum(1)[:, None] - u[q])*(w[q]*.8)[:, None]; X[s] = x + u
