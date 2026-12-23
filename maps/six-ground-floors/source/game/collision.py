"""collision.py (after hit.sh): the simple shapes as glTF -> game/out/six_ground_floors_collision.glb"""
import numpy as np, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from glb import Glb
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); d = np.load(HERE / 'hit/data/static.npz'); g = Glb('Six Ground Floors'); g.J.pop('samplers', None); g.J.pop('materials', None); T = d['v'][d['i']]; ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-4; n = 0
for k in range(7):
    t = T[ok & (d['f'] // 4 == k)]; v, i = np.unique(np.round(t.reshape(-1, 3) @ C3.T, 3).astype('f4'), axis=0, return_inverse=True); i = i.ravel().reshape(-1, 3); i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]; name = (f'floor_{k}' if k else 'shell') + '-colonly'; n += len(i)
    g.node(True, name=name, mesh=g.mesh(name, [dict(attributes=dict(POSITION=g.acc(v, 'VEC3', mm=True)), indices=g.index(i, len(v)))]))
f = HERE / 'out/six_ground_floors_collision.glb'; g.save(f); print(n, 'triangles', f.stat().st_size >> 10, 'KB')
