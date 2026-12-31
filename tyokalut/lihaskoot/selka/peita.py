"""A flat muscle hides what lies under it: python3 peita.py <work folder> [file of the new places, x1]

Where a muscle has grown through the back surface of the broad thin muscle or its aponeurosis that covered it before
(the thoracolumbar fascia, which stays in place, latissimus dorsi, trapezius), the tissue under it is pushed forwards until UNDER mm are left, or as much as there was. Less is not enough: the lighter mesh of the far view is off by a millimetre. The push is one smooth
field on the plane of the back and fades out with depth, so that the parts under the sheet do not pass through each other."""
import json, os, sys
import numba as nb, numpy as np
from scipy.ndimage import binary_closing, binary_erosion, gaussian_filter, maximum_filter
W = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else 'x1'; UNDER, SHEET, DEEP, H = 1.6, 1.2, 16., 1.
M = json.load(open(W + '/osat.json')); X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + F).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(np.int64)
REST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tavoite-%s.json' % os.environ.get('ALUE', 'selka')))).get('paikallaan', [])
for m in M: m['liikkuu'] = m['liikkuu'] and not (m['s'] != 'skin' and any(q in m['n'] for q in REST)) # as in vaisto.py
LO = np.array([-190., 840.]); N = (380, 560); COVER = ['Lanneselkäkalvo', 'Leveä selkälihas', 'Epäkäslihas, alaosa', 'Epäkäslihas, keskiosa', 'Epäkäslihas, yläosa', 'Alempi takimmainen sahalihas']

@nb.njit(cache=True)
def height(P, o): # the hindmost y of a surface over the plane of the back
    for t in range(len(P)):
        a, b, c = P[t, 0], P[t, 1], P[t, 2]; d = (b[0]-a[0])*(c[2]-a[2]) - (b[2]-a[2])*(c[0]-a[0])
        if abs(d) < 1e-9: continue
        for i in range(max(0, int(np.ceil(min(a[0], b[0], c[0])))), min(o.shape[0] - 1, int(max(a[0], b[0], c[0]))) + 1):
            for j in range(max(0, int(np.ceil(min(a[2], b[2], c[2])))), min(o.shape[1] - 1, int(max(a[2], b[2], c[2]))) + 1):
                u = ((i-a[0])*(c[2]-a[2]) - (j-a[2])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(j-a[2]) - (b[2]-a[2])*(i-a[0]))/d
                if u >= 0 and v >= 0 and u + v <= 1: o[i, j] = max(o[i, j], a[1] + u*(b[1]-a[1]) + v*(c[1]-a[1]))
def top(X, m): P = X[m['v0']:m['v0'] + m['v']][T[m['f0']:m['f0'] + m['f']]].copy(); P[:, :, 0] = (P[:, :, 0] - LO[0])/H; P[:, :, 2] = (P[:, :, 2] - LO[1])/H; o = np.full(N, -1e9); height(P, o); return o
def faces(X, m, side): P = X[m['v0']:m['v0'] + m['v']][T[m['f0']:m['f0'] + m['f']]].copy(); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; k = n[:, 1]*side > .2; P = P[k]; P[:, :, 0] -= LO[0]; P[:, :, 2] -= LO[1]; o = np.full(N, -1e9); height(P, o); return o, np.unique(T[m['f0']:m['f0'] + m['f']][k])
def at(X): i = np.round((X[:, [0, 2]] - LO)/H).astype(int); ok = ((i >= 0) & (i < N)).all(1); return np.clip(i[:, 0], 0, N[0] - 1), np.clip(i[:, 1], 0, N[1] - 1), ok
soft = [m for m in M if m['liikkuu'] and m['s'] == 'muscle']
for name in COVER:
    sheet = [m for m in M if m['n'] == name]
    if not sheet: continue
    for m in [m for m in sheet if m['liikkuu']]: # the sheet itself: its front moves forwards where the two faces have come nearer than SHEET
        (B0, _), (F0, _), (B1, _) = faces(X0, m, 1), faces(X0, m, -1), faces(X, m, 1)
        for turn in range(6):
            F1, ids = faces(X, m, -1); ok = (B0 > -1e8) & (F0 > -1e8) & (B1 > -1e8) & (F1 > -1e8); want = np.clip(B0 - F0, 0, SHEET); need = np.where(ok & (B1 - F1 > -3), np.clip(want - (B1 - F1), 0, 3), 0); n = int((need > .1).sum())
            if turn in (0, 5) or n == 0: print(name, m['e'], 'liian ohut', n, 'mm²')
            if n == 0: break
            push = gaussian_filter(maximum_filter(need, 5), 1.5); v = m['v0'] + ids; i, j, inside = at(X[v]); X[v, 1] -= push[i, j]*inside
    A0 = np.maximum.reduce([top(X0, m) for m in sheet]); A1 = np.maximum.reduce([top(X, m) for m in sheet]); below = [m for m in soft if m['n'] != name and not (name == 'Leveä selkälihas' and m['n'].startswith('Epäkäs')) and not (name.startswith('Epäkäs') and m['n'].startswith('Epäkäs'))]
    hid = binary_erosion(binary_closing((A0 > -1e8) & (A1 > -1e8), iterations=3), iterations=4) & (A0 > -1e8) & (A1 > -1e8) # not at the edges of the sheet
    done = np.zeros(N)
    for turn in range(6):
        need = np.zeros(N); n = 0
        for m in below:
            B0, B1 = top(X0, m), top(X, m); gap = np.minimum(UNDER, A0 - B0); k = hid & (B0 > -1e8) & (B1 > -1e8) & (gap > .05) & (B1 > A1 - gap + .05) & (B1 < A1 + 12); need[k] = np.maximum(need[k], (B1 - A1 + gap)[k]); n += k.sum()
        if turn == 0 or n == 0 or turn == 5: print(name, 'kierros', turn, 'liian lähellä pintaa', int(n), 'mm², eniten %.1f mm' % need.max())
        if n == 0: break
        push = np.minimum(gaussian_filter(maximum_filter(need, 5), 2.), 4.5 - done); done += push # as deep as needed at the place itself
        ids = {m['id'] for m in sheet}
        for m in M:
            if not m['liikkuu'] or m['s'] == 'skin' or m['id'] in ids or (name == 'Leveä selkälihas' and m['n'].startswith('Epäkäs')): continue
            c = slice(m['v0'], m['v0'] + m['v']); x = X[c]; i, j, ok = at(x); a = A1[i, j]; ok &= a > -1e8; d = a - x[:, 1]; w = np.where(ok & (d > -12), np.exp(-(np.maximum(d, 0)/DEEP)**2), 0); x[:, 1] -= push[i, j]*w
X.tofile(W + '/' + F)
