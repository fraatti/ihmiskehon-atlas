"""Pulls the edge of a muscle evenly nearer to its place on a bone (or off it: a minus): python3 veda.py <work folder> <from> <to> id:x,y,z:mm:width ..."""
import json, sys, numpy as np
W, A, B = sys.argv[1:4]; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X = np.fromfile(W + '/' + A).reshape(-1, 3)
for a in sys.argv[4:]:
    i, p, h, r = a.split(':'); p = np.array([float(v) for v in p.split(',')]); h, r = float(h), float(r); m = M[i]; s = slice(m['v0'], m['v0'] + m['v']); d = np.linalg.norm(X[s] - p, axis=1); k = d.argsort()[:6]; u = (p - X[s][k]).mean(0); print(m['n'], 'rako', d[k].round(1)); u /= max(np.linalg.norm(u), 1e-9); X[s] += u*h*np.exp(-((d - d.min())/r)**2)[:, None]
X.tofile(W + '/' + B)
