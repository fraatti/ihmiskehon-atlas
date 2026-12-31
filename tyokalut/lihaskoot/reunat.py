"""The outer shape of the buttock (issue #186): python3 reunat.py <work folder> [points of the model with the old muscles, default x]. The scans were taken lying down, and they gave the shape in steps.
1. the lower edge of the gluteus maximus goes down to where it was, so that it covers the sitting bone. The fat, vessels and nerves beside it follow.
2. its back, which the weight of the body had flattened, goes back to the round shape it had, and its outer edge and that of the tensor fasciae latae go in to where they were.
3. the difference to the old model is evened out along the outer surface: no facets, folds or sharp tip, and the fine relief is the old one. The lower end of the tensor lies on the thigh again."""
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree
W, OLDF = sys.argv[1] + '/', (sys.argv[2:] + ['x'])[0]
M = json.load(open(W + 'osat.json')); read = lambda f: np.fromfile(W + f).reshape(-1, 3); OLD, X = read(OLDF), read('x1'); T = np.fromfile(W + 't', '<u4').reshape(-1, 3).astype(np.int64); before = X.copy()
cut = lambda m: slice(m['v0'], m['v0'] + m['v']); tri = lambda m: T[m['f0']:m['f0'] + m['f']]; vol = lambda x, t: abs(np.einsum('ij,ij->', x[t[:, 0]], np.cross(x[t[:, 1]], x[t[:, 2]])))/6e3
TUBE = ('artery', 'vein', 'nervep', 'lymf')
# 1. the lower edge, column by column across the body
TOP, BELOW, G = 830., 34., np.arange(0, 160, 2.)
def edge(x): a = np.abs(x[:, 0]); return np.array([x[np.abs(a - g) < 3, 2].min() if (np.abs(a - g) < 3).any() else np.nan for g in G])
both = [m for m in M if m['n'] == 'Iso pakaralihas']; e0, e1 = (np.mean([edge(P[cut(m)]) for m in both], 0) for P in (OLD, X))
ok = ~np.isnan(e0) & ~np.isnan(e1); down = np.interp(G, G[ok], np.clip(e1 - e0, 0, 28)[ok]); low = np.interp(G, G[ok], e1[ok]); down = gaussian_filter1d(down, 3)*np.clip((118 - G)/20, 0, 1); low = gaussian_filter1d(low, 2)
print('alareuna alas (mm):', {int(g): round(float(d)) for g, d in zip(G, down) if g % 10 == 0 and d > .5})
def sink(x):
    a = np.abs(x[:, 0]); d, l = np.interp(a, G, down), np.interp(a, G, low); u = np.clip((TOP - x[:, 2])/np.maximum(TOP - l, 1), 0, 1); v = np.clip((l - x[:, 2])/BELOW, 0, 1); return d*u*u*(1.5 - .5*u)*np.clip((np.maximum(a, 805 - x[:, 2]) - 10)/15, 0, 1)*(1 - v*v*(3 - 2*v))
skin = next(m for m in M if m['id'] == 'FMA7163'); SKIN = cKDTree(X[cut(skin)]); SN = np.zeros((skin['v'], 3)); c = X[cut(skin)][tri(skin)]; c = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); [np.add.at(SN, tri(skin)[:, i], c) for i in range(3)]; SN /= np.maximum(np.linalg.norm(SN, axis=1), 1e-9)[:, None]
depth = lambda x: (lambda i: ((SKIN.data[i] - x)*SN[i]).sum(1))(SKIN.query(x, workers=-1)[1])
def surface(m): # points of the surface, with the direction out
    p = X[cut(m)][tri(m)]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; k = 4; u = [(i/k, j/k) for i in range(k + 1) for j in range(k + 1 - i)]
    return np.concatenate([p[:, 0] + (p[:, 1] - p[:, 0])*a + (p[:, 2] - p[:, 0])*b for a, b in u]), np.tile(n, (len(u), 1))
def out_of(g, x): r, i = g[0].query(x, workers=-1); v = x - g[0].data[i]; return r*np.sign((v*g[1][i]).sum(1)) # distance to a surface, negative inside
surface_of = lambda P, m: P[cut(m)][tri(m)].mean(1)
trees = [cKDTree(X[cut(m)]) for m in both]; shell = [(cKDTree(q), n) for q, n in map(surface, both)]
for m in M:
    x = X[cut(m)]
    if m in both: d = sink(x)
    elif m['s'] in TUBE + ('fat',) and x[:, 2].min() < TOP and x[:, 2].max() > 690:
        n = np.minimum(*[t.query(x)[0] for t in trees]); d = sink(x)*(np.clip((28 - n)/12, 0, 1)*np.clip((SKIN.query(x)[0] - 1.5)/2, 0, 1) if m['s'] == 'fat' else np.clip((3 - np.minimum(*[out_of(g, x) for g in shell]))/3, 0, 1))
    else: continue
    if d.max() < .05: continue
    if m['s'] == 'fat':
        k = np.where(d > .05)[0]; was = depth(x[k]); x[:, 2] -= d
        for _ in range(4): # the skin turns forward under the buttock: the fat stays under it, as deep as it was or 3 mm
            q, i = SKIN.query(x[k]); miss = np.maximum(np.minimum(was, 3) - depth(x[k]), 0); x[k] -= SN[i]*miss[:, None]
    else: x[:, 2] -= d
# the back of the buttock: the scans of people lying flattened it; it goes back to the round shape it had, the front of the muscle follows less
GX, GZ = np.arange(0, 160, 3.), np.arange(690, 945, 3.)
def back(x, most): # the hindmost (or foremost) y in each cell of a grid seen from behind
    g = np.full((len(GX), len(GZ)), np.nan); i = np.round((np.abs(x[:, 0]) - GX[0])/3).astype(int); j = np.round((x[:, 2] - GZ[0])/3).astype(int); k = (i >= 0) & (i < len(GX)) & (j >= 0) & (j < len(GZ)); y = np.full(g.shape, -1e9); np.maximum.at(y, (i[k], j[k]), x[k, 1]*most); g[y > -1e8] = y[y > -1e8]*most; return g
def even(g, sigma): f = np.isfinite(g); return gaussian_filter(np.where(f, g, 0), sigma)/np.maximum(gaussian_filter(f.astype(float), sigma), 1e-3), gaussian_filter(f.astype(float), 1.5)
b0, b1 = (np.nanmean([even(back(np.concatenate([surface_of(P, m)]), 1), 1)[0] for m in both], 0) for P in (OLD, X)); seen = np.minimum(*[even(back(surface_of(P, both[0]), 1), 1)[1] for P in (OLD, X)])
fill_ = gaussian_filter(np.clip(b0 - b1, 0, 9)*np.clip((seen - .5)*2.5, 0, 1), 2)*np.clip((GZ - 715)/30, 0, 1); print('takapinta taakse enintään %.1f mm, keskimäärin %.1f' % (fill_.max(), fill_[seen > .9].mean()))
at2 = lambda g, x: map_coordinates(g, np.stack([np.abs(x[:, 0])/3, (x[:, 2] - GZ[0])/3]), order=1, mode='nearest'); f1 = np.nanmean([even(back(surface_of(X, m), -1), 1)[0] for m in both], 0)
for m in M:
    x = X[cut(m)]
    if m['s'] not in TUBE + ('fat',) and m not in both or x[:, 2].max() < 690 or x[:, 2].min() > 945 or x[:, 1].max() < -60: continue
    d = at2(fill_, x); y0, y1 = at2(f1, x), at2(b1, x); u = np.clip((x[:, 1] - y0)/np.maximum(y1 - y0, 5), 0, 1); d = d*u*((x[:, 1] > y0 - 1) if m not in both else 1)*(np.clip((SKIN.query(x)[0] - 1.5)/2, 0, 1) if m['s'] == 'fat' else np.clip((22 - x[:, 1] + y1)/10, 0, 1) if m not in both else 1)
    if d.max() < .05: continue
    if m['s'] == 'fat': k = np.where(d > .05)[0]; was = depth(x[k]); d[k] = np.minimum(d[k], np.maximum(was - 2.5, 0))
    x[:, 1] += d
# the lower ends that stood out sideways: the outer edge goes back to where it was, within 1.5 mm
for m in M:
    if m['n'] not in ('Iso pakaralihas', 'Leveän peitinkalvon jännittäjä'): continue
    x, o = X[cut(m)], OLD[cut(m)]; side = 1 if m['e'] == 'L' else -1; tfl = m['n'][0] == 'L'; Z = np.arange(o[:, 2].min() - 6, 830, 3.); out = lambda p: np.array([(p[k, 0]*side).max() if (k := np.abs(p[:, 2] - z) < 4).any() else np.nan for z in Z]); a, b = out(o), out(x)
    more = np.nan_to_num(b - a - 1.5); more = gaussian_filter1d(np.clip(np.where(np.isnan(b - a), more[~np.isnan(b - a)][0] if tfl else 0, more), 0, 9), 1.5)*np.clip((825 - Z)/20, 0, 1); d = np.interp(x[:, 2], Z, more); rim = np.interp(x[:, 2], Z, np.nan_to_num(b, nan=np.nanmax(b))) - x[:, 0]*side
    x[:, 0] -= side*d*(1 if tfl else np.clip((30 - rim)/24, 0, 1)); print(m['n'], m['e'], 'reuna sisään enintään %.1f mm' % more.max())
# the outer surface
centres = lambda P, m: P[cut(m)][tri(m)].mean(1)
def links(m):
    _, first, one = np.unique(np.round(OLD[cut(m)], 3), axis=0, return_index=True, return_inverse=True); one = one.reshape(-1); t = one[tri(m)]; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; n = len(first)
    A = coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return first, one, t, e, diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def normals(x, t): c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); n = np.zeros_like(x); [np.add.at(n, t[:, i], c) for i in range(3)]; return n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
SOLID = [m for m in M if m['s'] in ('muscle', 'bone', 'lig', 'cart') and m['id'] != 'FMA7163' and m['n'] != 'Suoliluu-säärisiteen jänne']
for m in M:
    tfl = m['n'] == 'Leveän peitinkalvon jännittäjä'
    if not tfl and m['n'] != 'Iso pakaralihas': continue
    first, one, t, e, L = links(m); o, x = OLD[cut(m)][first], X[cut(m)][first]; size = vol(x, t); lo, hi = o.min(0) - 15, o.max(0) + 15
    near = np.concatenate([c[((c > lo) & (c < hi)).all(1)] for q in SOLID if q is not m for c in [centres(X, q)]]); r, i = cKDTree(near).query(x, workers=-1); n = normals(x, t)
    free = np.clip((r - 2)/4, 0, 1) if not tfl else np.ones(len(x)); free = np.maximum(free, np.clip(((x - near[i])*n).sum(1)/-1e9, 0, 1)); rounds = int((20/np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1).mean())**2*2)
    d = x - o
    if tfl: k = np.clip((o[:, 2] - o[:, 2].min() - 8)/45, 0, 1); d *= (k*k*(3 - 2*k))[:, None]
    w = free.copy()
    for _ in range(6): w = np.minimum(w, .5*w + .5*(L @ w))
    for _ in range(rounds): d += (L @ d - d)*w[:, None]*.6
    y = o + d
    for _ in range(4): y += normals(y, t)*(w*(size - vol(y, t))*1e3/max((np.linalg.norm(np.cross(y[t[:, 1]] - y[t[:, 0]], y[t[:, 2]] - y[t[:, 0]]), axis=1)/2*w[t].mean(1)).sum(), 1))[:, None]*(0 if tfl else 1)
    print(m['n'], m['e'], 'kierroksia', rounds, 'koko %.1f -> %.1f' % (size, vol(y, t)), 'siirtymä enintään %.1f mm' % np.linalg.norm(y - x, axis=1).max()); X[cut(m)] = y[one]
X.tofile(W + 'x1')
