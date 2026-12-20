"""python game/check_collision.py    drops feet on the picture and on the collision shapes at the same places and compares the heights"""
import sys, numpy as np, trimesh
sys.path.insert(0, __file__.rsplit('game', 1)[0]); sys.path.insert(0, __file__.rsplit('check', 1)[0])
from export import *
S = trimesh.load(OUT / 'sixth_floor_collision.glb', force='scene'); T = S.to_geometry() if hasattr(S, 'to_geometry') else S.dump(concatenate=True); print('collision', len(T.faces)); g = np.random.default_rng(1)
import ground as gr
_, Ch = gr.build(); N = 6000; err = {}
def cast(P, D): loc, ray, _ = T.ray.intersects_location(P @ C3.T, D @ C3.T, multiple_hits=False); d = np.full(len(P), np.nan); d[ray] = np.linalg.norm(loc - (P @ C3.T)[ray], axis=1); return d
for cn, c in Ch.items():
    a, b = g.uniform(c.r[0], c.r[1], N), g.uniform(c.r[2], c.r[3], N); z = [c.zone(*q) for q in zip(a, b)]; k = np.array([n not in ('hole',) for n in z]); corner = np.zeros(N, bool)
    if cn == 'ring': r = (a + F) % SIDE; corner = (r > 2 * F) & (np.abs(b) > F); k &= ~corner
    a, b, z = a[k], b[k], np.array(z)[k]; P = np.array([c.at(x, y, 1.) for x, y in zip(a, b)]); Q = np.array([c.at(x, y, 0.) for x, y in zip(a, b)]); d = cast(P, Q - P); h = 1. - d; want = np.array([gr.ZONE[n][0] if n not in ('water', 'sea') else WATER - .95 for n in z]); e = h - want; hit = np.isfinite(e); print(cn, 'holes', int((~hit).sum()), 'of', len(e), ' within 3 cm', round(float((np.abs(e[hit]) < .03).mean()), 3), ' higher (things stand there)', round(float((e[hit] > .03).mean()), 3), ' lower', int((e[hit] < -.03).sum()))
    bad = np.flatnonzero(hit & (e < -.03) | ~hit)[:6]; [print('    ', np.round([a[i], b[i]], 1), z[i], round(float(h[i]), 2), 'wanted', want[i]) for i in bad]
