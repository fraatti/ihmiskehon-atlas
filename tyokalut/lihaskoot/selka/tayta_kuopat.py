"""Dents in the outer (back) side of a flat muscle filled up to the level round them: python3 tayta_kuopat.py <work folder> <from> <to> <width mm> x0,x1,z0,z1 id ...   (x is taken on both sides of the body)"""
import json, sys, numpy as np, numba as nb
from scipy.ndimage import median_filter, gaussian_filter, map_coordinates
W, A, B, S, BOX = sys.argv[1:6]; S = int(S); BOX = [float(v) for v in BOX.split(',')]; X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int)
@nb.njit(cache=True)
def height(P, F, im, x0, z0):
    for a, b, c in F:
        p, q, r = P[a], P[b], P[c]; d = (q[0] - p[0])*(r[2] - p[2]) - (q[2] - p[2])*(r[0] - p[0])
        if abs(d) < 1e-9: continue
        for i in range(max(0, int(min(p[0], q[0], r[0]) - x0)), min(im.shape[0] - 1, int(max(p[0], q[0], r[0]) - x0) + 1) + 1):
            for k in range(max(0, int(min(p[2], q[2], r[2]) - z0)), min(im.shape[1] - 1, int(max(p[2], q[2], r[2]) - z0) + 1) + 1):
                x, z = x0 + i, z0 + k; u = ((x - p[0])*(r[2] - p[2]) - (z - p[2])*(r[0] - p[0]))/d; v = ((q[0] - p[0])*(z - p[2]) - (q[2] - p[2])*(x - p[0]))/d
                if u >= 0 and v >= 0 and u + v <= 1: im[i, k] = max(im[i, k], p[1] + u*(q[1] - p[1]) + v*(r[1] - p[1]))
for m in json.load(open(W + '/osat.json')):
    if m['id'] not in sys.argv[6:]: continue
    s = slice(m['v0'], m['v0'] + m['v']); P = X[s]; F = T[m['f0']:m['f0'] + m['f']]; F = F - m['v0'] if F.min() >= m['v0'] else F; x0, z0 = np.floor(P[:, 0].min()) - 2, np.floor(P[:, 2].min()) - 2; im = np.full((int(np.ptp(P[:, 0])) + 6, int(np.ptp(P[:, 2])) + 6), -999.); height(P, F, im, x0, z0)
    gx, gz = np.meshgrid(np.arange(im.shape[0]) + x0, np.arange(im.shape[1]) + z0, indexing='ij'); k = (im > -900).astype(float); w = gaussian_filter(k, 6); flat = gaussian_filter(np.where(k > 0, im, 0), 6)/np.maximum(w, 1e-6); f = np.where(k > 0, im, flat); dy = gaussian_filter(np.clip(median_filter(f, S) - f - .15, 0, 5), 1.5)
    ax = np.abs(gx); dy *= np.clip(np.minimum.reduce([ax - BOX[0], BOX[1] - ax, gz - BOX[2], BOX[3] - gz])/6, 0, 1); q = [P[:, 0] - x0, P[:, 2] - z0]; h, top = map_coordinates(dy, q, order=1), map_coordinates(f, q, order=1); deep = np.clip(1 - (top - P[:, 1])/4, 0, 1); P[:, 1] += h*deep; print(m['n'], m['e'], 'suurin täyttö', (h*deep).max().round(1), 'alaa', int((dy > .5).sum()), 'mm²')
X.tofile(W + '/' + B)
