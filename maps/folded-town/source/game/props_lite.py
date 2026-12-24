"""props_lite.py: cars with few triangles by quadric simplification (keeps thin panels, does not mind pinched edges) -> game/work/props/<name>_lite.npz, read by props_blend.py"""
import numpy as np, pathlib, sys, fast_simplification as fs
R = pathlib.Path(__file__).resolve().parent.parent
for n in sys.argv[1:] or ('car_sedan', 'car_wagon', 'car_red'):
    z = np.load(R / f'assets/{n}.npz'); q, w = np.unique(np.round(z['v'].astype(float), 5), axis=0, return_inverse=True); f = w.ravel()[z['i']]; ok = lambda f: f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f = ok(f)
    v, i = fs.simplify(q.astype('f4'), f.astype('i4'), target_reduction=1 - 12000 / len(f), agg=3); i = ok(i); u = np.unique(np.sort(i, 1), axis=0, return_index=True)[1]; i = i[np.sort(u)]; np.savez(R / f'game/work/props/{n}_lite.npz', v=v, i=i); print(n, len(f), '->', len(i))
