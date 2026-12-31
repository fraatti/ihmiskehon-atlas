"""A muscle whose surface goes through itself or is torn gets a new, closed surface round the same volume: python3 uusi_pinta.py <work folder> <from> <out folder> <voxel mm> id ...   The number of triangles stays about the same."""
import json, os, sys, numpy as np, numba as nb, fast_simplification as fs
from scipy.ndimage import gaussian_filter, label, maximum_filter, binary_fill_holes
from scipy.spatial import cKDTree as KD
from skimage.measure import marching_cubes
W, A, OUT, H = sys.argv[1:5]; H = float(H); os.makedirs(OUT, exist_ok=True); M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
@nb.njit(cache=True)
def cross(Q, F, n, out): # winding number along x: every crossing adds its sign to all cells behind it, the cell it hits by its share
    for a, b, c in F:
        p, q, r = Q[a], Q[b], Q[c]; d = (q[1] - p[1])*(r[2] - p[2]) - (q[2] - p[2])*(r[1] - p[1])
        if abs(d) < 1e-12: continue
        s = 1. if d < 0 else -1.
        for j in range(max(0, int(np.ceil(min(p[1], q[1], r[1])))), min(n[1] - 1, int(np.floor(max(p[1], q[1], r[1])))) + 1):
            for k in range(max(0, int(np.ceil(min(p[2], q[2], r[2])))), min(n[2] - 1, int(np.floor(max(p[2], q[2], r[2])))) + 1):
                u = ((j - p[1])*(r[2] - p[2]) - (k - p[2])*(r[1] - p[1]))/d; v = ((q[1] - p[1])*(k - p[2]) - (q[2] - p[2])*(j - p[1]))/d
                if u < 0 or v < 0 or u + v > 1: continue
                x = p[0] + u*(q[0] - p[0]) + v*(r[0] - p[0]); i = int(np.floor(x)); out[i, j, k] += s*(1 - (x - i)); out[i+1, j, k] += s*(x - i)
def vol(P, F): return np.einsum('ij,ij->', P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]]))/6000
for i in sys.argv[5:]:
    m = M[i]; P = X[m['v0']:m['v0'] + m['v']]; F = T[m['f0']:m['f0'] + m['f']]; F = F - m['v0'] if F.min() >= m['v0'] else F; P = P + np.array([0, 1.7e-4, 2.3e-4]); lo = P.min(0) - 4*H; n = np.ceil((P.max(0) - lo)/H).astype(int) + 5
    g = np.zeros(n); cross((P - lo)/H, F, n, g); g = np.cumsum(g, 0); V0 = vol(P, F); g = np.clip(g if g.sum() > 0 else -g, 0, 1); S = float(os.environ.get('SUMU', 1))/H; f, thin = gaussian_filter(g, S), gaussian_filter(g, .45/H); w = gaussian_filter(np.clip((.92 - maximum_filter(f, int(5/H)))/.25, 0, 1), 1/H); f = f*(1 - w) + thin*w # a thin end is not smoothed away
    a, b = .2, .8 # the level where the volume is what it was
    for _ in range(12):
        c = (a + b)/2; full = (f > c).sum()*H**3/1000; a, b = (c, b) if full > g.sum()*H**3/1000 else (a, c)
    f = np.where(binary_fill_holes(f > c), np.maximum(f, c + .05), f) # no hollows inside
    for q in filter(None, os.environ.get('TAYTA', '').split(';')): # x,y,z,radius,half thickness: a plug where a thin muscle has a hole
        qx, qy, qz, qr, qh = map(float, q.split(',')); G = np.ogrid[tuple(slice(0, k) for k in n)]; f = np.maximum(f, np.clip(1.5 - np.sqrt(((G[0]*H + lo[0] - qx)**2 + (G[2]*H + lo[2] - qz)**2)/qr**2 + ((G[1]*H + lo[1] - qy)/qh)**2), 0, 1))
    L, k = label(f > c); q = np.bincount(L.ravel())[1:]; big = q.argmax() + 1; print(m['n'], m['e'], 'paloja', k, 'pois', (q.sum() - q.max())*H**3/1000, 'taso', round(c, 2)); f[(L > 0) & (L != big)] = 0
    v, t = marching_cubes(f, c)[:2]; v = v*H + lo; t = t.astype(int); t = t if vol(v, t) > 0 else t[:, ::-1]; v, t = fs.simplify(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(t, np.int32), target_reduction=1 - len(F)*float(os.environ.get('OSUUS', 1))/len(t), agg=7); v, t = v.astype(float), t.astype(int)
    d = KD(v).query(P)[0]; print('  kolmioita', len(F), '->', len(t), 'koko', round(abs(V0), 1), '->', round(vol(v, t), 1), 'vanhan pinnan pisteistä uuteen', np.percentile(d, (50, 95, 100)).round(1)); json.dump(dict(P=np.asarray(v).ravel().tolist(), F=np.asarray(t).ravel().tolist(), near=np.asarray(KD(P).query(v)[1]).tolist()), open(OUT + '/' + i + '.json', 'w'))
