"""The agreed size back without new folds: each muscle grows (or thins) a little at a time along its surface, and stays where it is when it would meet another part or itself.
ALUE=selka python3 kasvata.py <work folder> <from> <to> [rounds]"""
import json, os, subprocess, sys, time, numpy as np
from scipy.spatial import cKDTree as KD
W, A, B = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 30; HERE = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(HERE + '/tavoite-%s.json' % os.environ['ALUE'])); STEP, GAP, MORE = .3, .6, 1.005; t0 = time.time(); PUSH = os.environ.get('PUSKE') # this muscle may push its neighbours that also move: korjaa.py shares the overlap between the two afterwards
M = json.load(open(W + '/osat.json')); X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + A).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(int); rng = np.random.default_rng(1)
F = [T[m['f0']:m['f0'] + m['f']] + m['v0'] for m in M]; vol = lambda x, f: np.einsum('ij,ij', x[f[:, 0]] - x[f[0, 0]], np.cross(x[f[:, 1]] - x[f[0, 0]], x[f[:, 2]] - x[f[0, 0]]))/6e3
goal = {}
for k, (names, _) in G['ryhmat'].items():
    if k not in G['sovittu']: continue
    for e in 'LR': goal[k, e] = ([i for i, m in enumerate(M) if m['n'] in names and m['e'] == e], G['sovittu'][k]*MORE)
own = sorted({i for v in goal.values() for i in v[0]}); lo = np.min([X[F[i]].min((0, 1)) for i in own], 0) - 6; hi = np.max([X[F[i]].max((0, 1)) for i in own], 0) + 6
def sample(x, f): # points on the surface about a millimetre apart, with the way out
    c = x[f]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); a = np.linalg.norm(n, axis=1)/2; s = np.sign(vol(x, f)) or 1; k = np.minimum(np.ceil(a/1.2).astype(int), 60); i = np.repeat(np.arange(len(f)), k); r = rng.random((len(i), 2)); o = r.sum(1) > 1; r[o] = 1 - r[o]
    return (np.concatenate([c.mean(1), c[i, 0] + r[:, :1]*(c[i, 1] - c[i, 0]) + r[:, 1:]*(c[i, 2] - c[i, 0])]), np.concatenate([n, n[i]])/np.maximum(np.concatenate([a, a[i]])*2, 1e-9)[:, None]*s, np.concatenate([np.arange(len(f)), i]))
def near(f): c = X[f].mean(1); return f[((c > lo) & (c < hi)).all(1)]
rest = [sample(X, near(F[i])) for i, m in enumerate(M) if i not in own and m['s'] not in ('skin', 'fat') and len(near(F[i])) and not m.get('ohita')]
RP, RN = (np.concatenate([r[k] for r in rest]) for k in (0, 1)); RT = KD(RP)
bones = KD(np.concatenate([sample(X0, near(F[i]))[0] for i, m in enumerate(M) if m['s'] == 'bone' and len(near(F[i]))])); weld = {}
for i in own:
    m = M[i]; x = X0[m['v0']:m['v0'] + m['v']]; inv = np.unique(np.round(x, 3), axis=0, return_inverse=True)[1].ravel(); weld[i] = (inv, np.clip(bones.query(x)[0]/2 - .35, 0, 1), KD(x)) # what lies on a bone stays
stop = np.zeros(len(X)); free = [i for i in own]
for r in range(N):
    P = {i: sample(X, F[i]) for i in own}; Y = X.copy(); short = {}
    trees = {i: KD(P[i][0]) for i in own}; box = {i: (P[i][0].min(0) - 2, P[i][0].max(0) + 2) for i in own}
    for key, (ids, size) in goal.items():
        lack = size - sum(abs(vol(X, F[i])) for i in ids); short[key] = lack
        if lack < size*.004 and not (lack < -size*.04): continue
        way = np.sign(lack); area = 0; todo = []
        for i in ids:
            m = M[i]; s = slice(m['v0'], m['v0'] + m['v']); x = X[s]; f = F[i] - m['v0']; inv, w, tr = weld[i]; c = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]])*(np.sign(vol(X, F[i])) or 1); n = np.zeros((inv.max() + 1, 3)); [np.add.at(n, inv[f[:, k]], c) for k in range(3)]; n = n[inv]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; w = w*(1 - np.clip(stop[s], 0, 1))
            if way > 0: # the corners and the places between them must stay clear of every other part
                q0, qn, qf = P[i]; free = np.ones(len(x)); p = np.concatenate([x + n*STEP, q0 + qn*STEP]); hits = np.zeros(len(p), bool)
                def meet(q, tr, S): d, k = tr.query(p[q], workers=4, distance_upper_bound=6); ok = np.isfinite(d); k = np.where(ok, k, 0); side = np.einsum('ij,ij->i', p[q] - S[0][k], S[1][k]); hits[q] |= ok & ((d < GAP) | (side < 0) & (np.abs(side) > .45*d))
                meet(np.arange(len(p)), RT, (RP, RN))
                for j in own:
                    if j == i or PUSH and PUSH in M[i]['n']: continue
                    q = np.where(((p > box[j][0]) & (p < box[j][1])).all(1))[0]
                    if len(q): meet(q, trees[j], P[j])
                free[hits[:len(x)]] = 0; free[f[qf[hits[len(x):]]].ravel()] = 0; fw = np.ones(inv.max() + 1); np.minimum.at(fw, inv, free); w = w*fw[inv]
            hit = w < .02; dist, k = tr.query(X0[s], min(16, len(x)), distance_upper_bound=5, workers=4); ok = np.isfinite(dist); k = np.where(ok, k, 0); same = np.einsum('ik,ijk->ij', n, n[k]) > .3; g = ok*same*np.exp(-(np.where(ok, dist, 0)/2.5)**2); tot = np.maximum(g.sum(1), 1e-9); sm = (w[k]*g).sum(1)/tot; w = np.where(hit, 0, np.minimum(sm, w + .3)); ns = (n[k]*g[:, :, None]).sum(1); ns /= np.maximum(np.linalg.norm(ns, axis=1), 1e-9)[:, None]
            area += (np.linalg.norm(c, axis=1)/2*w[f].mean(1)).sum(); todo.append((s, ns*w[:, None]))
        h = min(abs(lack)*1e3/max(area, 1), STEP)
        for s, u in todo: Y[s] += way*h*u
    if all(abs(v) < .004*goal[k][1] or -.04*goal[k][1] < v < 0 for k, v in short.items()): break
    for back in range(6): # where the step made a fold, it is taken back around it
        Y.tofile(W + '/' + B); subprocess.run(['node', HERE + '/poimut.mjs', W, B, W + '/poimut.json'], env={**os.environ, 'HILJAA': '1'}, stdout=subprocess.DEVNULL, check=True); d = json.load(open(W + '/poimut.json')); left = 0
        for i in own:
            m = M[i]; o = d.get(m['id'] + m['e'])
            if not o or not o['pts']: continue
            left += len(o['pts']); s = slice(m['v0'], m['v0'] + m['v']); q = KD(X[o['pts']]).query(X[s])[0]; w = np.clip(1.6 - q/(3 + 1.5*back), 0, 1)[:, None]; Y[s] += (X[s] - Y[s])*w; stop[s] = np.maximum(stop[s], w[:, 0]*1.2)
        if not left or back and left == was: break
        was = left
    X = Y; stop *= .93
    if r % 4 == 0 or r == N - 1: print(r, 'poimupisteitä', left, 'puuttuu', {f'{k[0][:14]} {k[1]}': round(v, 1) for k, v in short.items() if abs(v) > .02*goal[k][1]}, '%.0f s' % (time.time() - t0), flush=True)
X.tofile(W + '/' + B)
