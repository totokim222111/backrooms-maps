"""python light.py    the three baked grids -> web/pack/vol{0,1,2}.bin (half floats, seven slabs: +x -x +y -y +z -z mean) and vol.json
points that stand inside something are thrown away and filled from their neighbours"""
import json, pathlib, numpy as np
from scipy.ndimage import convolve, gaussian_filter
from dim import *
RT = pathlib.Path(__file__).resolve().parent
Mh = np.eye(4); Mh[:3, :3] = np.stack([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], 1); Mh[:3, 3] = (H + HALL['street'], HALL['y0'], -F + HALL['s0'] - S2); Mo = np.eye(4); Mo[2, 3] = -H
GRID = dict(world=(np.eye(4), (-126., -126., -126.), 4., (64, 64, 64)), hall=(Mh, (.3, .3, .3), .6, (50, 50, 50)), house=(Mo, (70.5, -41.2, .02), .30, (64, 61, 46)))
GAIN = dict(world=(np.array([3.4, 4.2, 5.4]), 2.6), hall=(np.array([1.3, 1.35, 1.5]), 1.2), house=(np.array([1.1, 1.1, 1.15]), 1.))      # a camera sees a hall like this with more light in the shade than a path tracer with seven bounces gives
K = np.zeros((3, 3, 3)); K[1, 1, :] = K[1, :, 1] = K[:, 1, 1] = 1; K[1, 1, 1] = 0; K += .35 * (np.indices((3, 3, 3)).sum(0) % 2 == 1) * 0
def fill(a, ok):
    a = a * ok[..., None]; w = ok.astype(float)
    for _ in range(60):
        if w.min() > 0: break
        n = convolve(w, K, mode='nearest'); s = np.stack([convolve(a[..., c] * (w > 0), K, mode='nearest') for c in range(a.shape[-1])], -1); m = (w == 0) & (n > 0); a[m] = s[m] / n[m][:, None]; w[m] = 1
    return a
out = {}
for k, n in enumerate(GRID):
    M, o, s, c = GRID[n]
    try: sky, sun, back = (np.load(RT / f'data/bake_{n}_{t}.npy').astype(np.float64) for t in ('sky', 'sun', 'back'))
    except FileNotFoundError: print(n, 'not baked yet'); continue
    v = sky * GAIN[n][0] + sun * GAIN[n][1]; b = back.mean(-1); ok = b.mean(-1) < .22                                # mostly backs in sight: inside a wall, under the ground
    lim = np.percentile(v[ok].sum(-1), 99.9); t = v.sum(-1, keepdims=True); v = v * np.minimum(1, lim / np.maximum(t, 1e-9)); g = v.reshape(*c, 18); g = fill(g, ok)
    soft = gaussian_filter(g, (.45, .45, .45, 0)); g = soft.reshape(*c, 6, 3); m = g.mean(3); slabs = [g[:, :, :, i] for i in range(6)] + [m]; A = np.concatenate([x.transpose(2, 1, 0, 3) for x in slabs], 0); P = np.ones((*A.shape[:3], 4), np.float16); P[..., :3] = A; P.astype('<f2').tofile(RT / f'web/pack/vol{k}.bin'); out[str(k)] = dict(n=list(c), o=list(o), s=s, m=np.linalg.inv(M).T.ravel().tolist()); print(n, 'usable points', round(float(ok.mean()), 3), 'mean', m.mean((0, 1, 2)).round(3), 'brightest', g.max().round(2))
json.dump(out, open(RT / 'web/pack/vol.json', 'w'))
