"""After uusi_pinta.py: near bones, ligaments and named neighbours the new surface goes back to where the old one was, so that the attachments stay.
python3 tartu.py <old work folder> <its shape> <new work folder> <from> <to> [mm of reach] name ..."""
import json, sys, numpy as np
from scipy.spatial import cKDTree as KD
A, a, B, b, c, R = sys.argv[1:7]; R = float(R); L = lambda W, f: np.fromfile(W + '/' + f).reshape(-1, 3); O, N = json.load(open(A + '/osat.json')), json.load(open(B + '/osat.json')); X, Y = L(A, a), L(B, b); T = np.fromfile(B + '/t', '<u4').reshape(-1, 3).astype(int); old = {m['id']: m for m in O}
def dense(P, F, h=.7): # points all over a surface
    k = np.ceil(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)/2/h**2).astype(int).clip(1, 200); r = np.random.default_rng(1); u = r.random((k.sum(), 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]; q = np.repeat(F, k, 0); return np.vstack([P, P[q[:, 0]] + u[:, :1]*(P[q[:, 1]] - P[q[:, 0]]) + u[:, 1:]*(P[q[:, 2]] - P[q[:, 0]])])
def side(m): F = T[m['f0']:m['f0'] + m['f']]; return dense(Y[m['v0']:m['v0'] + m['v']], F - m['v0'] if F.min() >= m['v0'] else F, 1.2).astype(np.float32)
hard = np.vstack([side(m) for m in N if not m['liikkuu'] and m['s'] != 'skin']); H = KD(hard)
for m in N:
    if m['s'] != 'muscle' or not any(n in m['n'] for n in sys.argv[7:]): continue
    o = old[m['id']]; P = X[o['v0']:o['v0'] + o['v']]; s = slice(m['v0'], m['v0'] + m['v']); F = T[m['f0']:m['f0'] + m['f']]; F = F - m['v0'] if F.min() >= m['v0'] else F; d = H.query(P)[0]; K = P[d < R]
    for r in range(3):
        S = dense(Y[s], F); q, j = KD(S).query(K); e = K - S[j]; ok = (q < 3.5) & (H.query(K)[0] < H.query(S[j])[0]); D, i = KD(S[j][ok]).query(Y[s], 24, distance_upper_bound=6); E = np.vstack([e[ok], [[0, 0, 0]]]); w = np.exp(-(D/2.2)**2); Y[s] += .8*(w[:, :, None]*E[np.minimum(i, ok.sum())]).sum(1)/np.maximum(w.sum(1), .6)[:, None]
    print(m['n'], m['e'], 'pisteitä', len(K), 'jäljellä', np.percentile(q, (50, 95)).round(2))
Y.tofile(B + '/' + c)
