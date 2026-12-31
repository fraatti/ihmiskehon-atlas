"""Takes a place of a muscle from another shape: python3 paikkaa.py <work folder> <file> <other shape> <to> id:x,y,z:radius ...   (x and y may be * : a band of heights). It fades out over the radius."""
import json, sys, numpy as np
W, A, B, C = sys.argv[1:5]; M = {m['id']: m for m in json.load(open(W + '/osat.json'))}; X, Y = (np.fromfile(W + '/' + f).reshape(-1, 3) for f in (A, B))
for a in sys.argv[5:]:
    i, p, r = a.split(':'); r = float(r); p = np.array([np.nan if v == '*' else float(v) for v in p.split(',')]); m = M[i]; s = slice(m['v0'], m['v0'] + m['v']); d = np.sqrt(np.nansum((X[s] - p)**2, 1)); w = np.clip(2 - d/r, 0, 1); w = (w*w*(3 - 2*w))[:, None]; X[s] += (Y[s] - X[s])*w
X.tofile(W + '/' + C)
