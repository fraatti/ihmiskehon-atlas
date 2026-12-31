"""A change is taken back around the places where it made a new fold, the rest of it stays: python3 peru_poimut.py <work folder> <before> <after> <to>"""
import json, os, subprocess, sys, numpy as np
from scipy.spatial import cKDTree as KD
W, A, B, C = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); M = json.load(open(W + '/osat.json')); X, Y = (np.fromfile(W + '/' + f).reshape(-1, 3) for f in (A, B))
def folds(x): x.tofile(W + '/' + C); subprocess.run(['node', HERE + '/poimut.mjs', W, C, W + '/poimut.json'], env={**os.environ, 'HILJAA': '1'}, stdout=subprocess.DEVNULL, check=True); return json.load(open(W + '/poimut.json'))
old = {k: set(o['pts']) for k, o in folds(X).items()}
for r in range(8):
    d = folds(Y); left = 0
    for m in M:
        o = d.get(m['id'] + m['e']); p = [i for i in (o or {}).get('pts', []) if i not in old.get(m['id'] + m['e'], ())]
        if not p: continue
        left += len(p); s = slice(m['v0'], m['v0'] + m['v']); w = np.clip(1.6 - KD(X[p]).query(X[s])[0]/(2.5 + 1.5*r), 0, 1)[:, None]; Y[s] += (X[s] - Y[s])*w
    if not left: break
print('uusia poimupisteitä', left, 'kierroksia', r); Y.tofile(W + '/' + C)
