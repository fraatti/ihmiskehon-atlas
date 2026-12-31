"""Fits the edges of the muscles to each other where the new shapes left holes and raised edges (issue #186), after reunat.py: python3 kolot.py <work folder> [points of the model with the old muscles, default x] [rounds]
1. a hollow between the muscles that the old model did not have (the places in kolot.json, from testit/kolot.mjs) is divided among the muscles around it, each cell to the nearest one, so that they meet and do not overlap. Vessels and nerves keep their room.
2. a sharp edge of the gluteus maximus that stands out from its neighbours is rounded off.
3. the last groove between the rectus femoris and the vastus lateralis is closed, and the move is evened out where it folded the surface."""
import json, os, sys
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt as edt, gaussian_filter, gaussian_filter1d, label, map_coordinates
from scipy.sparse import coo_matrix, diags
from scipy.spatial import cKDTree
OLDF, ROUNDS = (sys.argv[2:] + ['x', '3'][len(sys.argv[2:]):]); W = sys.argv[1]; sys.argv = [sys.argv[0], W]
from siirto import GOAL, fill # noqa: the same way to fill a closed surface
W += '/'; M = json.load(open(W + 'osat.json')); read = lambda f: np.fromfile(W + f).reshape(-1, 3); OLD, X = read(OLDF), read('x1'); T = np.fromfile(W + 't', '<u4').reshape(-1, 3).astype(np.int64); before = X.copy()
cut = lambda m: slice(m['v0'], m['v0'] + m['v']); tri = lambda m: T[m['f0']:m['f0'] + m['f']]; vol = lambda x, t: abs(np.einsum('ij,ij->', x[t[:, 0]], np.cross(x[t[:, 1]], x[t[:, 2]])))/6e3
TUBE = ('artery', 'vein', 'nervep', 'lymf'); OWN = {n for g in GOAL['ryhmat'].values() for n in g[0]}
skin = next(m for m in M if m['id'] == 'FMA7163'); SKIN = cKDTree(X[cut(skin)]); SN = np.zeros((skin['v'], 3)); c = X[cut(skin)][tri(skin)]; c = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); [np.add.at(SN, tri(skin)[:, i], c) for i in range(3)]; SN /= np.maximum(np.linalg.norm(SN, axis=1), 1e-9)[:, None]
depth = lambda x: (lambda i: ((SKIN.data[i] - x)*SN[i]).sum(1))(SKIN.query(x, workers=-1)[1])
def surface(m): # points of the surface, with the direction out
    p = X[cut(m)][tri(m)]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; k = 4; u = [(i/k, j/k) for i in range(k + 1) for j in range(k + 1 - i)]
    return np.concatenate([p[:, 0] + (p[:, 1] - p[:, 0])*a + (p[:, 2] - p[:, 0])*b for a, b in u]), np.tile(n, (len(u), 1))
# the hollows
H, R, SHARP, REACH, GROOVE, SLIM = 1.5, 10., 7., 13., 4., 1.6; # a thin muscle takes less of a hollow than a thick one
LO, HI = np.array([-6., -185, 440]), np.array([200., 45, 985]); N = np.ceil((HI - LO)/H).astype(int)
PLACES = [([abs(h['at'][0]), *h['at'][1:]], h.get('ura', GROOVE)) for h in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kolot.json')))]; SOLID = ('muscle', 'bone', 'lig', 'cart'); shut = lambda U, r: edt(edt(~U) <= r/H) > r/H; opened = lambda U, r: edt(~(edt(U) > r/H)) <= r/H
def cells(parts, P, side):
    mark = np.zeros(N, np.float32)
    for m in parts:
        x = P[cut(m)]*[side, 1, 1]
        if (x.max(0) < LO).any() or (x.min(0) > HI).any(): continue
        fill(np.ascontiguousarray(x), tri(m)[:, ::side].copy(), LO, H, *N, mark, 1.)
    return mark > 0
def links(m, x0): # the mesh without its double points
    _, first, one = np.unique(np.round(x0, 3), axis=0, return_index=True, return_inverse=True); one = one.reshape(-1); t = one[tri(m)]; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; n = len(first)
    A = coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return first, one, diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def fit(side):
    solid = [m for m in M if m['s'] in SOLID and m['id'] != 'FMA7163' and not (m['e'] in ('L', 'R') and (m['e'] == 'L') != (side > 0))]; mine = [m for m in solid if m['s'] == 'muscle' and m['n'] in OWN]; tubes = [m for m in M if m['s'] in TUBE]
    old = cells(solid, OLD, side); wasopen = shut(old, R) & ~old; wassharp = binary_dilation(old & ~opened(old, SHARP), iterations=2); inside = edt(cells([skin], X, side))*H; mesh = {m['id']: links(m, before[cut(m)]) for m in mine}
    rigid = cells([m for m in solid if m['s'] != 'muscle' or m['n'] not in OWN], X, side); bone = edt(~cells([m for m in solid if m['s'] == 'bone'], X, side))*H
    near = np.full(N, 1e9, np.float32); at_ = np.stack(np.meshgrid(*[LO[c] + (np.arange(N[c]) + .5)*H for c in range(3)], indexing='ij'), -1) # only around the holes that testit/kolot.mjs found, on both sides
    for p, g in PLACES: k = ((at_ - p)**2).sum(-1) < 38**2; near[k] = np.minimum(near[k], g)
    for r in range(int(ROUNDS)):
        each = {m['id']: cells([m], X, side) for m in mine}; new = rigid | np.any(list(each.values()), 0); room = edt(~cells(tubes, X, side))*H > 1.2; full = shut(new, R); hole = full & ~new & ~wasopen & room & (inside > 4) & (edt(full)*H > near)
        far = np.full(N, 1e9, np.float32); who = np.full(N, -1, np.int16)
        for i, m in enumerate(mine): d = edt(~each[m['id']])*H; k = d*(SLIM if vol(X[cut(m)], tri(m)) < 150 else 1) < far; far[k] = d[k]*(SLIM if vol(X[cut(m)], tri(m)) < 150 else 1); who[k] = i
        hole &= far < REACH; whole = new | hole; sharp = whole & ~opened(whole, SHARP) & ~wassharp & (bone > 6); print('puoli', side, 'kierros', r, 'koloa %.1f cm³' % (hole.sum()*H**3/1e3), 'terävää %.1f' % ((sharp & each[next(m['id'] for m in mine if m['n'] == 'Iso pakaralihas')]).sum()*H**3/1e3), flush=True)
        for i, m in enumerate(mine):
            own = each[m['id']]; goal = own | (hole & (who == i)); goal = goal & ~sharp if m['n'] == 'Iso pakaralihas' else goal
            if (goal != own).sum() < 8: continue
            f0, f1 = (gaussian_filter((edt(g) - edt(~g))*H, .8) for g in (own, goal)); grad = np.stack(np.gradient(f1, H)); first, one, L = mesh[m['id']]; x0 = X[cut(m)][first]*[side, 1, 1]; x = x0.copy(); calm = np.clip((x0[:, 2] - 452)/15, 0, 1); at = lambda f, p: map_coordinates(f, ((p - LO)/H - .5).T, order=1, mode='nearest'); s0 = np.clip(at(f0, x0), -1.5, 1.5)
            for _ in range(8):
                s = at(f1, x) - s0; s[np.abs(s) < .25] = 0; s *= calm; g = np.stack([at(c, x) for c in grad], 1); g /= np.maximum(np.linalg.norm(g, axis=1), .3)[:, None]; d = x - g*np.clip(s, -2.5, 2.5)[:, None]*.7 - x0
                w = np.clip(np.linalg.norm(d, axis=1), 0, 1)[:, None]*.5; d = d*(1 - w) + (L @ d)*w; l = np.linalg.norm(d, axis=1); x = x0 + d*np.minimum(1, 9/np.maximum(l, 1e-6))[:, None]
            X[cut(m)] = x[one]*[side, 1, 1]
def meet(side, one='Suora reisilihas', two='Ulompi reisilihas', z=(640, 800), wide=14.): # the last narrow groove between two muscles: both sides give half
    pair = [m for m in M if m['n'] in (one, two) and (m['e'] == 'L') == (side > 0)]; mesh = [links(m, before[cut(m)]) for m in pair]; tubes = cKDTree(np.concatenate([X[cut(m)] for m in M if m['s'] in TUBE]))
    for _ in range(6):
        S = [surface(m) for m in pair]; step = []
        for i, m in enumerate(pair):
            first, one_, L = mesh[i]; x = X[cut(m)][first]; q, qn = S[1 - i]; own = cKDTree(S[i][0]); d, k = cKDTree(q).query(x, workers=-1); v = (q[k] - x)/np.maximum(d, 1e-6)[:, None]; n = S[i][1][own.query(x, workers=-1)[1]]
            face = np.minimum((v*n).sum(1), -(v*qn[k]).sum(1)); push = np.where(d < wide, np.maximum(d - .3, 0)*.5, 0)*np.clip((face - .1)/.4, 0, 1)*np.clip((x[:, 2] - z[0])/20, 0, 1)*np.clip((z[1] - x[:, 2])/20, 0, 1)*np.clip((depth(x) - 6)/4, 0, 1)
            push = np.minimum(push, np.maximum(tubes.query(x, workers=-1)[0] - 1, 0)*.7); p = v*push[:, None]
            for _ in range(2): p = .5*p + .5*(L @ p)
            step.append((m, x + p*.8, one_))
        for m, x, one_ in step: X[cut(m)] = x[one_]
def one_side(side): fit(side); meet(side); return [(cut(m), X[cut(m)]) for m in M if m['s'] == 'muscle' and m['n'] in OWN and (m['e'] == 'L') == (side > 0)]
with __import__('multiprocessing').get_context('fork').Pool(2) as pool:
    for got in pool.imap(one_side, (1, -1)):
        for s_, x in got: X[s_] = x
def untangle(m): # the move evened out along the surface, more where it folded
    first, one, L = links(m, before[cut(m)]); x0 = before[cut(m)][first]; d = X[cut(m)][first] - x0; t = one[tri(m)]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]; face = lambda x: np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); n0 = face(x0); a0 = np.linalg.norm(n0, axis=1); n0 /= np.maximum(a0, 1e-9)[:, None]
    for _ in range(4): d = .4*d + .6*(L @ d)
    w = np.zeros(len(d))
    for r in range(60):
        n = face(x0 + d); bad = ((n*n0).sum(1) < .45*np.linalg.norm(n, axis=1)) | (np.linalg.norm(n, axis=1) < .25*a0)
        if not bad.any(): break
        w[t[bad]] = 1; u = np.maximum(w, .9*(L @ w)); u = np.maximum(u, .8*(L @ u))[:, None]; d = d*(1 - .7*u) + .7*u*(L @ d)
    X[cut(m)] = (x0 + d)[one]; return int(bad.sum())
for m in M:
    if m['s'] == 'muscle' and m['n'] in OWN and np.abs(X[cut(m)] - before[cut(m)]).max() > .02: left = untangle(m); print(m['n'], m['e'], 'taitteita jäi', left) if left else 0
for m in M:
    if m['s'] == 'muscle' and m['n'] in OWN: print(m['n'], m['e'], 'koko %.1f -> %.1f' % (vol(before[cut(m)], tri(m)), vol(X[cut(m)], tri(m))), 'siirtymä enintään %.1f mm' % np.linalg.norm(X[cut(m)] - before[cut(m)], axis=1).max())
X.tofile(W + 'x1')
