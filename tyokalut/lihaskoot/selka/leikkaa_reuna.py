"""A spiky upper edge cut even: the muscle ends at a smooth surface near the mean height of its spikes; points and triangles are new only at the edge.
python3 leikkaa_reuna.py <work folder> <from> <out folder> <mean width mm> <down mm> id:x0,x1 ...   Writes <out>/<id>.json (P, F and for every point the three old points and weights it comes from)."""
import json, os, sys, numpy as np, manifold3d as m3
from scipy.spatial import cKDTree as KD
W, A, OUT, S, DOWN = sys.argv[1:6]; S, DOWN = float(S), float(DOWN); os.makedirs(OUT, exist_ok=True); M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
for a in sys.argv[6:]:
    i, b = a.split(':'); lo, hi = map(float, b.split(',')); m = M[i]; P = X[m['v0']:m['v0'] + m['v']]; t = T[m['f0']:m['f0'] + m['f']]; t = t - m['v0'] if t.min() >= m['v0'] else t
    _, u, inv = np.unique(P.round(4), axis=0, return_index=True, return_inverse=True); V = P[u]; F = inv.ravel()[t]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = np.unique(np.sort(e, 1), axis=0, return_counts=True)[1]; print(m['n'], m.get('e'), 'pisteitä', len(V), 'reunoja joissa ei 2 kolmiota', (k != 2).sum(), (k == 1).sum())
    man = m3.Manifold(m3.Mesh(V.astype(np.float32), F.astype(np.uint32))); print(man.status(), man.num_tri(), man.volume()/1000)
    top = np.array([V[np.r_[F[(F == k).any(1)].ravel()]][:, 2].max() <= V[k, 2] + .6 for k in range(len(V))]) & (V[:, 2] > V[:, 2].max() - 16); Q = V[top]
    gx, gy = np.arange(V[:, 0].min() - 3, V[:, 0].max() + 3, .5), np.arange(Q[:, 1].min() - 6, Q[:, 1].max() + 6, .5); G = np.stack(np.meshgrid(gx, gy, indexing='ij'), -1); d2 = ((G[:, :, None] - Q[None, None, :, :2])**2).sum(-1); w = np.exp(-d2/S**2) + 1e-6*np.exp(-np.sqrt(d2)/6); s = (w*Q[:, 2]).sum(-1)/w.sum(-1) - DOWN
    s += .6*np.maximum(np.maximum(lo - G[:, :, 0], G[:, :, 0] - hi), 0); nx, ny = s.shape; n = nx*ny; k = np.arange(n).reshape(nx, ny); q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); low = np.vstack([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]); up = low[:, ::-1] + n
    r = np.r_[k[:, 0], k[-1, 1:], k[-2::-1, -1], k[0, -2:0:-1]]; r1 = np.roll(r, -1); side = np.vstack([np.c_[r, r1, r1 + n], np.c_[r, r1 + n, r + n]]); H = np.vstack([np.c_[G.reshape(-1, 2), s.ravel()], np.c_[G.reshape(-1, 2), np.full(n, V[:, 2].max() + 20)]])
    cut = m3.Manifold(m3.Mesh(H.astype(np.float32), np.vstack([low, up, side]).astype(np.uint32))); assert cut.volume() > 0, cut.status()
    o = (man - cut); parts = sorted(o.decompose(), key=lambda c: -c.volume()); print('  irtopaloja', len(parts) - 1, [round(c.volume(), 2) for c in parts[1:6]]); o = parts[0].simplify(float(os.environ.get('YKS', .08))); g = o.to_mesh(); N, K = np.asarray(g.vert_properties)[:, :3].astype(float), np.asarray(g.tri_verts).astype(int); print('  kolmioita', len(K), 'pisteitä', len(N), 'koko', o.volume()/1000, 'korkein', N[:, 2].max())
    json.dump(dict(P=np.asarray(N).ravel().tolist(), F=np.asarray(K).ravel().tolist(), near=np.asarray(u[KD(V).query(N)[1]]).tolist()), open(OUT + '/' + i + '.json', 'w'))
