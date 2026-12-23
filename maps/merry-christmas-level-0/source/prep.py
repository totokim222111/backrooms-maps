"""prep.py: static.npz -> tree and packed arrays"""
import numpy as np, time, rt
t = time.time(); d = dict(np.load('data/static.npz')); T = d['v'][d['i']]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9; d['i'], d['m'], d['f'] = d['i'][a], d['m'][a], d['f'][a]
n, tr, ix, v = rt.pack(d, 3)
np.savez('data/scene.npz', nodes=n, tris=tr, ix=ix, v=v, pos=d['v'], nrm=d['n']); print('nodes', len(n), 'tris', len(tr), 'verts', len(v), round(time.time() - t, 1), 's')
