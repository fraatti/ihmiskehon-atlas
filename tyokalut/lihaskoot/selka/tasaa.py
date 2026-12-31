"""The two sides alike: python3 tasaa.py <work folder> [file of the new places, x1]. Each muscle of the goals and its twin get the mean of their two moves, one of them mirrored,
so that the sides differ only as much as they did before."""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
W = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else 'x1'; M = json.load(open(W + '/osat.json')); X0 = np.fromfile(W + '/x').reshape(-1, 3); X = np.fromfile(W + '/' + F).reshape(-1, 3); T = np.fromfile(W + '/t', '<u4').reshape(-1, 3).astype(np.int64)
GOAL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tavoite-%s.json' % os.environ.get('ALUE', 'selka')))); MIR = np.array([-1., 1., 1.]); D = X - X0; out = D.copy()
def normals(m): x = X0[m['v0']:m['v0'] + m['v']]; t = T[m['f0']:m['f0'] + m['f']]; f = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); n = np.zeros_like(x); [np.add.at(n, t[:, i], f) for i in range(3)]; return n/(np.linalg.norm(n, axis=1)[:, None] + 1e-12)
pairs = {}; [pairs.setdefault(m['n'], []).append(m) for m in M if m['s'] == 'muscle' and m['liikkuu'] and not any(q in m['n'] for q in GOAL.get('paikallaan', []))]
ONLY = sys.argv[3:] # only these
for name, two in pairs.items():
    if len(two) != 2 or (ONLY and not any(q in name for q in ONLY)): continue
    N = [normals(m) for m in two]
    for i in (0, 1):
        a, b = two[i], two[1 - i]; A, B = (slice(m['v0'], m['v0'] + m['v']) for m in (a, b)); q = np.c_[X0[B]*MIR, N[1 - i]*MIR*4]; d, k = cKDTree(q).query(np.c_[X0[A], N[i]*4], k=4) # the same place on the same face
        w = 1/(d + .3)**2; other = (D[B][k]*MIR*w[..., None]).sum(1)/w.sum(1)[:, None]; near = np.clip((14 - d[:, 0])/6, 0, 1)[:, None]/2; out[A] = D[A]*(1 - near) + other*near
    print(name, 'enintään %.1f mm' % max(np.abs((out - D)[m['v0']:m['v0'] + m['v']]).max() for m in two))
(X0 + out).tofile(W + '/' + F)
