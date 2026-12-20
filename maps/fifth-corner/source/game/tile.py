"""python game/tile.py      the ceiling tile comes loose, falls flat, breaks in eleven and slides apart -> data/tile.npz (one transform per piece, 24 a second)"""
import sys, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); from dim import *
FPS = 24; TILE_W = 1.8 / FPS; W = np.arange(61) / FPS; N = len(W)
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)
def rotax(a, t): a = unit(a); c, s = np.cos(t), np.sin(t); C_ = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + s * C_ + (1 - c) * C_ @ C_
def tile():
    from scipy.spatial import Voronoi
    g = np.random.default_rng(11); P0 = g.uniform(-.28, .28, (11, 2)); M = np.concatenate([P0] + [P0 * np.array(s) + np.array(o) for s, o in (((-1, 1), (.6, 0)), ((-1, 1), (-.6, 0)), ((1, -1), (0, .6)), ((1, -1), (0, -.6)))]); V = Voronoi(M); polys = [np.clip(V.vertices[V.regions[V.point_region[k]]], -.297, .297) for k in range(11)]; cen = np.array([p.mean(0) for p in polys]); wt = lambda w: max(w - TILE_W, 0); tl = .02; h0 = H + .008; tf = np.sqrt(2 * (h0 - .03) / 9.81); X = np.zeros((N, 11, 3, 4), np.float32); tilt = np.array([.34, -.22]); out = []
    vel = [np.array([*(c * g.uniform(1.6, 3.4) + g.normal(0, .22, 2)), g.uniform(.5, 1.7)]) for c in cen]; om = [g.normal(0, 5.5, 3) for _ in cen]; yawf = g.normal(0, .5, 11)
    for i, w in enumerate(W):
        t = wt(w)
        for k in range(11):
            if t <= tf: a = tilt * (t / tf) ** 2; R = rotax(np.array([1., 0, 0]), a[0]) @ rotax(np.array([0, 1., 0]), a[1]); c = np.array([0, 0, h0 - 4.905 * t * t]); p = c + R @ np.array([*cen[k], 0])
            else:
                u = t - tf; z0 = .03; v = vel[k]; t1 = 2 * v[2] / 9.81; a = tilt; R0 = rotax(np.array([1., 0, 0]), a[0]) @ rotax(np.array([0, 1., 0]), a[1]); p0 = R0 @ np.array([*cen[k], 0]); t2 = t1 * .34; slide = (1 - np.exp(-np.maximum(u - t1, 0) / .16)) * .16 * .55; xy = p0[:2] + v[:2] * (min(u, t1) + slide); z = z0 + (v[2] * u - 4.905 * u * u if u < t1 else max(v[2] * .34 * (u - t1) - 4.905 * (u - t1) ** 2, 0) if u < t1 + t2 else 0) + .004 * (k % 3); e = 1 - np.exp(-u / .10) if u < t1 else 1.; spin = om[k] * min(u, t1) * np.interp(u, [0, t1, t1 + t2], [1., .55, 0.]); R = rotax(om[k], np.linalg.norm(spin)) @ rotax(np.array([0, 0, 1.]), yawf[k] * e); R = R if u < t1 + t2 else rotax(np.array([0, 0, 1.]), yawf[k]); r_tilt = (1 - min(u / max(t1 * .6, .05), 1)); R = R @ (rotax(np.array([1., 0, 0]), a[0] * r_tilt) @ rotax(np.array([0, 1., 0]), a[1] * r_tilt)); p = np.array([*xy, z])
            X[i, k, :, :3] = R; X[i, k, :, 3] = np.array([TILE['x'], TILE['y'], 0]) + p
    return X, [(p - c).tolist() for p, c in zip(polys, cen)], cen.tolist(), tf
if __name__ == '__main__':
    X, polys, cen, tf = tile(); np.savez(ROOT / 'data/tile.npz', fps=FPS, track=X, count=[len(p) for p in polys], polys=np.concatenate(polys), cen=cen); print('TILE', X.shape, 'hits the floor after', round(float(tf), 2), 's')
