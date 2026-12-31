"""Finds dents, empty pockets and misplaced bellies in resized muscles: python3 muoto.py <work folder> [file with the new places, x1] [work folder of a reference body]

For every muscle of the goal file (ALUE as in siirto.py) the cross-sections are taken along the muscle, before and after:
- smoothness: area / area of the convex hull (1 = no dents), the middle value and the lowest one
- flatness: width / thickness of the cross-section, the middle value
- the height of the thickest place, % of the length of the muscle
and for the whole region the empty pockets between the muscles (cm² of a cross-section). What got clearly worse is marked."""
import json, os, sys
import numpy as np
from scipy.ndimage import binary_closing
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); AREA = os.environ.get('ALUE', 'reisi'); GOAL = json.load(open(os.path.join(HERE, 'tavoite.json' if AREA == 'reisi' else 'tavoite-%s.json' % AREA)))
W = sys.argv[1].rstrip('/'); NEW = sys.argv[2] if len(sys.argv) > 2 else 'x1'; REF = sys.argv[3].rstrip('/') if len(sys.argv) > 3 else None
def load(w, f): return json.load(open(w + '/osat.json')), np.fromfile(w + '/t', '<u4').reshape(-1, 3).astype(np.int64), np.fromfile(w + '/' + f).reshape(-1, 3)
def segs(B, m, z): # the outline at the height z
    _, T, X = B; q = X[T[m['f0']:m['f0'] + m['f']] + (m['v0'] if T[m['f0']:m['f0'] + m['f']].max() < m['v'] else 0)]; d = q[:, :, 2] - z; k = (d.min(1) < 0) & (d.max(1) >= 0); q, d = q[k], d[k]; out = np.zeros((len(q), 2, 2)); n = np.zeros(len(q), int)
    for i in range(3):
        j = (i + 1) % 3; c = (d[:, i] < 0) != (d[:, j] < 0); r = np.where(c)[0]; w = (-d[r, i]/(d[r, j] - d[r, i]))[:, None]; out[r, n[r]] = (q[r, i] + (q[r, j] - q[r, i])*w)[:, :2]; n[r] += 1
    return out[n == 2]
def raster(s, lo, n, h=1.):
    o = np.zeros(n, bool); y = lo[1] + (np.arange(n[1]) + .5)*h
    for i in range(n[0]):
        x = lo[0] + (i + .5)*h + .013; c = (s[:, 0, 0] < x) != (s[:, 1, 0] < x)
        for v in s[c, 0, 1] + (s[c, 1, 1] - s[c, 0, 1])*(x - s[c, 0, 0])/(s[c, 1, 0] - s[c, 0, 0]): o[i] ^= y > v
    return o
def one(B, m):
    v = B[2][m['v0']:m['v0'] + m['v'], 2]; lo, hi = v.min(), v.max(); A, S, L = [], [], []
    for p in range(10, 95, 5):
        s = segs(B, m, lo + (hi - lo)*p/100); a = 0; q = np.nan
        if len(s) > 3: P = s.reshape(-1, 2); b = P.min(0) - 2; f = raster(s, b, tuple((np.ptp(P, axis=0) + 4).astype(int)*2), .5); a = f.sum()/400; hull = ConvexHull(P).volume/100; q = min(a/hull, 1) if hull > .5 else np.nan
        if len(s) > 3 and 25 <= p <= 75: w = np.linalg.eigvalsh(np.cov(P.T)); L.append(np.sqrt(w[1]/w[0]))
        A.append(a); S.append(q)
    return np.nanmedian(S), np.nanmin(S), 10 + 5*int(np.argmax(A)), max(A), 10 + 5*int(np.nanargmin(S)), np.median(L)
def pockets(B, side, z):
    s = [segs(B, m, z) for m in B[0] if m['e'] == side and m['s'] in ('muscle', 'bone')]; s = [q for q in s if len(q) > 3]; P = np.concatenate(s).reshape(-1, 2); lo = P.min(0) - 12; n = tuple((np.ptp(P, axis=0) + 24).astype(int)); f = np.zeros(n, bool)
    for q in s: f |= raster(q, lo, n)
    r = 8; d = np.hypot(*np.mgrid[-r:r+1, -r:r+1]) <= r; return (binary_closing(f, d) & ~f).sum()/100
if __name__ == '__main__':
    OLD, NOW = load(W, 'x'), load(W, NEW); R = load(REF, 'x') if REF else None; bad = 0
    print('%-38s %-26s %-26s %-26s %s' % ('sileys keski/pienin, litteys, paksuin', 'ennen', 'nyt', 'vertailukeho' if R else '', ''))
    for names, _ in GOAL['ryhmat'].values():
        for name in names:
            for side in 'LR':
                a, b = (one(B, next(m for m in B[0] if m['n'] == name and m['e'] == side)) for B in (OLD, NOW)); c = next((one(R, m) for m in R[0] if m['n'] == name and m['e'] == side), None) if R else None
                fault = [t for t, y in (('LOVIA', b[0] < a[0] - .04 or b[1] < a[1] - .12), ('LITISTYI', b[5] > a[5]*1.3), ('PAKSUIN KOHTA SIIRTYI', abs(b[2] - a[2]) > 10)) if y]; bad += len(fault); f = lambda q: '%.2f/%.2f(%d) %.1f %d %% %.1f' % (q[0], q[1], q[4], q[5], q[2], q[3]) if q else '-'
                print('%-38s %-26s %-26s %-26s %s' % (name + ' ' + side, f(a), f(b), f(c), ' '.join(fault)))
    print('tyhjät taskut lihasten välissä, cm²'); lo, hi = GOAL['z']
    for z in np.linspace(lo, hi, 12)[1:-1]:
        a, b = (sum(pockets(B, e, z) for e in 'LR')/2 for B in (OLD, NOW)); w = b > a + 2; bad += w; print('  z %4d  ennen %5.1f  nyt %5.1f %s' % (z, a, b, 'TASKU KASVOI' if w else ''))
    print('huomautuksia', bad)
