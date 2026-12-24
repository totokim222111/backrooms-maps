"""lawnmap.py: where blades of grass may stand: looks straight down on the part of the town I walk through and keeps the square metres that are nothing but lawn"""
import numpy as np, numba as nb
from dim import RA
@nb.njit(cache=True)
def paint(P, T, m, X0, Z0, st, H, M):
    for k in range(len(T)):
        a, b, c = P[T[k, 0]], P[T[k, 1]], P[T[k, 2]]; x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]); z0, z1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        i0, i1, j0, j1 = max(int((x0 - X0) / st) - 1, 0), min(int((x1 - X0) / st) + 1, H.shape[0] - 1), max(int((z0 - Z0) / st) - 1, 0), min(int((z1 - Z0) / st) + 1, H.shape[1] - 1)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                x, z = X0 + (i + .5) * st, Z0 + (j + .5) * st
                if abs(d) < 1e-9:
                    if x < x0 - st or x > x1 + st or z < z0 - st or z > z1 + st: continue
                    h = max(a[2], b[2], c[2])
                else:
                    u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (z - a[1])) / d; v = ((b[0] - a[0]) * (z - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
                    if u < -.02 or v < -.02 or u + v > 1.02: continue
                    h = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
                if h > H[i, j]: H[i, j] = h; M[i, j] = m[k]
def patches(D, lawn_ids, x0=-60., x1=46., z0=-46., z1=46., st=.1):
    """-> places (x, z, height) of free square metres; x along the spin in metres at the ground"""
    p, ix = D['p'], D['ix']; r = np.hypot(p[:, 0], p[:, 1]); P = np.c_[np.arctan2(p[:, 1], p[:, 0]) * RA, p[:, 2], RA - r].astype('f8'); n = int((x1 - x0) / st), int((z1 - z0) / st); H = np.full(n, -9.); M = np.full(n, -1); paint(P, ix[:, :3].astype('i8'), ix[:, 3].astype('i8'), x0, z0, st, H, M); ok = np.isin(M, lawn_ids); o = []; q = int(round(1. / st)); used = np.zeros(n, bool)
    for i in range(0, n[0] - q, 2):                                            # greedy: a free metre next to the last one
        for j in range(0, n[1] - q, 2):
            if used[i, j] or not ok[i, j] or used[i + q - 1, j + q - 1]: continue
            w = ok[i:i + q, j:j + q]
            if w.all() and not used[i:i + q, j:j + q].any() and np.ptp(H[i:i + q, j:j + q]) < .06: used[i:i + q, j:j + q] = True; o.append((x0 + (i + q / 2) * st, z0 + (j + q / 2) * st, H[i:i + q, j:j + q].mean()))
    return np.array(o), ok
if __name__ == '__main__':
    import time; from mats import NAMES; t = time.time(); D = np.load('data/parts/valley0.npz', allow_pickle=True); A, ok = patches(D, [NAMES.index('lawn')]); print(len(A), 'patches', round(time.time() - t, 1), 's', A.min(0), A.max(0), 'lawn', round(ok.mean(), 2)); from PIL import Image; I = (ok * 120).astype('u1')
    for x, z, h in A: i, j = int((x + 60) / .1), int((z + 46) / .1); I[i - 4:i + 4, j - 4:j + 4] = 255
    Image.fromarray(I).save('log/lawn.png')
