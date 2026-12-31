"""The movement of one side to the other side at some heights: python3 peilaa.py <work folder> <file> <name> <from L|R> <z low> <z high>. It fades out over 15 mm."""
import json, sys, numpy as np
from scipy.spatial import cKDTree as KD
W, F, N, S, a, b = sys.argv[1:7]; a, b = float(a), float(b); M = json.load(open(W + '/osat.json')); X0, X = (np.fromfile(W + '/' + f).reshape(-1, 3) for f in ('x', F)); p, q = (next(m for m in M if m['n'].startswith(N) and (m['e'] == S) == t) for t in (True, False)); s, t = (slice(m['v0'], m['v0'] + m['v']) for m in (p, q)); flip = np.array([-1, 1, 1.])
d, k = KD(X0[s]*flip).query(X0[t], 4); g = np.exp(-(d/2)**2) + 1e-9; u = ((X - X0)[s][k]*flip*g[:, :, None]).sum(1)/g.sum(1)[:, None]; z = X0[t][:, 2]; w = np.clip(np.minimum(z - a, b - z)/15 + 1, 0, 1)*np.clip(2 - d[:, 0]/3, 0, 1); X[t] += (X0[t] + u - X[t])*w[:, None]; X.tofile(W + '/' + F); print(N, 'etäisyys peilikuvaan med %.1f max %.1f' % (np.median(d[:, 0]), d[:, 0].max()))
