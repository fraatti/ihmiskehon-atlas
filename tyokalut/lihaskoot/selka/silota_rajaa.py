"""After silota.py: takes the smoothing back, gently, where it pushed parts deeper into each other than they were. python3 silota_rajaa.py <work folder> <before> <smoothed> <to>
Each muscle keeps a share 0..1 of its smoothing at every point; the share drops around the places that got worse."""
import json, sys, numpy as np
from scipy.spatial import cKDTree as KD
W, A, B, C = sys.argv[1:5]; TOL, R = .12, 7.
M = json.load(open(W + '/osat.json')); rd = lambda f: np.fromfile(W + '/' + f).reshape(-1, 3); XA, XB = rd(A), rd(B); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); D = XB - XA
part = np.zeros(len(XA), int); F = []; vol = lambda x, t: abs(np.einsum('ij,ij', x[t[:, 0]], np.cross(x[t[:, 1]], x[t[:, 2]]))/6)
for i, m in enumerate(M): part[m['v0']:m['v0'] + m['v']] = i; F.append(T[m['f0']:m['f0'] + m['f']] + m['v0'])
TT = np.concatenate(F); moved = np.array([np.abs(D[m['v0']:m['v0'] + m['v']]).max() > .02 for m in M]); sign = np.array([np.sign(np.einsum('ij,ij', XA[f[:, 0]] - XA[f[0, 0]], np.cross(XA[f[:, 1]] - XA[f[0, 0]], XA[f[:, 2]] - XA[f[0, 0]]))) for f in F])
def normals(x):
    n = np.zeros_like(x); c = np.cross(x[TT[:, 1]] - x[TT[:, 0]], x[TT[:, 2]] - x[TT[:, 0]]); [np.add.at(n, TT[:, i], c) for i in range(3)]; return n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]*sign[part][:, None]
# pairs that lie near each other: every point near a moved muscle, against that muscle, and the points of the muscle against its neighbours
pts = {i: np.arange(M[i]['v0'], M[i]['v0'] + M[i]['v']) for i in range(len(M))}; PAIRS = []
for i in np.flatnonzero(moved):
    lo, hi = XA[pts[i]].min(0) - 4, XA[pts[i]].max(0) + 4
    for j in range(len(M)):
        if i == j or M[j]['v'] < 4 or (moved[j] and j < i) or (M[i]['n'].startswith('Hauislihas') and M[j]['n'].startswith('Hauislihas')): continue # the two heads of the biceps are one belly
        q = pts[j][((XA[pts[j]] > lo) & (XA[pts[j]] < hi)).all(1)]
        if len(q) and KD(XA[pts[i]]).query(XA[q], distance_upper_bound=6)[0].min() < 6: PAIRS.append((i, j))
def deep(x, n):
    "how deep each pair's points are inside the other part, from its nearest point's plane"; out = []; tree = {}
    for i, j in PAIRS:
        for a, b in ((i, j), (j, i)):
            if b not in tree: tree[b] = KD(x[pts[b]])
            lo, hi = x[pts[b]].min(0) - 1, x[pts[b]].max(0) + 1; q = pts[a][((x[pts[a]] > lo) & (x[pts[a]] < hi)).all(1)]
            d, k = tree[b].query(x[q], 3, distance_upper_bound=9); ok = np.isfinite(d).all(1); q, k = q[ok], pts[b][k[ok]]; s = -np.einsum('ijk,ijk->ij', x[q][:, None] - x[k], n[k]).mean(1); out.append((a, b, q, k[:, 0], s))
    return out
base = {(a, b): dict(zip(q.tolist(), s)) for a, b, q, k, s in deep(XA, normals(XA))}; w = np.ones(len(XA)); mv = moved[part]
for r in range(14):
    x = XA + D*w[:, None]; bad = []; big = 0
    for a, b, q, k, s in deep(x, normals(x)):
        g = base[a, b]; was = np.array([g.get(v, 0.) for v in q.tolist()]); e = s - np.maximum(was, 0); hit = (e > TOL) & (s > .25)
        if hit.any(): big = max(big, e[hit].max()); bad += [np.stack([q[hit], np.clip(e[hit], 0, 2)], 1), np.stack([k[hit], np.clip(e[hit], 0, 2)], 1)]
    print('kierros %d: huonontuneita pisteitä %d, suurin %.2f mm, silotusta jäljellä %.0f %%' % (r, sum(map(len, bad))//2, big, 100*np.average(w[mv], weights=np.linalg.norm(D[mv], axis=1))), flush=True)
    if not bad: break
    bad = np.concatenate(bad); v = np.unique(bad[:, 0].astype(int)); v = v[mv[v]]
    for i in np.flatnonzero(moved):
        z = v[part[v] == i]
        if len(z): d = KD(XA[z]).query(XA[pts[i]], distance_upper_bound=R)[0]; w[pts[i]] *= 1 - .4*np.where(np.isfinite(d), np.cos(np.minimum(d/R, 1)*np.pi/2)**2, 0)
# both sides alike: the smaller share of the two sides
for i in np.flatnonzero(moved):
    j = next((j for j in np.flatnonzero(moved) if M[j]['n'] == M[i]['n'] and M[j]['e'] != M[i]['e']), None)
    if j is not None and i < j: wi, wj = w[pts[i]].copy(), w[pts[j]].copy(); f = np.array([-1., 1, 1]); w[pts[i]] = np.minimum(wi, wj[KD(XA[pts[j]]*f).query(XA[pts[i]])[1]]); w[pts[j]] = np.minimum(wj, wi[KD(XA[pts[i]]*f).query(XA[pts[j]])[1]])
x = XA + D*w[:, None]; n = normals(x)
# the size that was lost comes back as an even push, most where the muscle has room
for i in np.flatnonzero(moved):
    p = pts[i]; g = w[p]**2*np.clip(np.linalg.norm(D[p], axis=1)/.3, 0, 1); ar = np.zeros(len(XA)); c = np.linalg.norm(np.cross(x[F[i][:, 1]] - x[F[i][:, 0]], x[F[i][:, 2]] - x[F[i][:, 0]]), axis=1)/6; [np.add.at(ar, F[i][:, q], c) for q in range(3)]
    for _ in range(2): x[p] += n[p]*(g*np.clip((vol(XA, F[i]) - vol(x, F[i]))/max((ar[p]*g).sum(), 1e-9), 0, .6))[:, None]
for i in np.flatnonzero(moved): print('%-36s%s %.1f -> %.1f cm3, silotusta jäljellä %.0f %%' % (M[i]['n'], M[i]['e'], vol(XA, F[i])/1e3, vol(x, F[i])/1e3, 100*np.average(w[pts[i]], weights=np.linalg.norm(D[pts[i]], axis=1) + 1e-9)))
x.tofile(W + '/' + C)
