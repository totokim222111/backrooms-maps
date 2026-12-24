"""seam.py: the ground light of neighbouring streets meets at the edge of the cells (three kinds of cells stand side by side, each was baked with its own houses)"""
import numpy as np; from dim import RA
H = np.pi * RA / 12
def un(c): return np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1) * np.exp2((c >> 27).astype('f8') - 24.)[..., None]
def pk(c):
    c = np.clip(c, 0, 6.5e4); m = np.maximum(c.max(-1), 1e-6); e = np.clip(np.ceil(np.log2(m)), -15, 16); s = np.exp2(9 - e); o = np.floor(m * s + .5) > 511; e = e + o; s = np.where(o, s * .5, s); q = np.floor(c * s[..., None] + .5).astype('u4'); return q[..., 0] | (q[..., 1] << 9) | (q[..., 2] << 18) | ((e + 15).astype('u4') << 27)
def go(names=('valley0', 'valley1', 'valley2'), W=9.):
    G = {}; zs = np.linspace(-46, 46, 185)
    for n in names:
        p = np.load(f'data/parts/{n}.npz', allow_pickle=True)['p']; L = np.load(f'data/lit_{n}.npy').reshape(-1, 4); assert len(p) == len(L); x = np.arctan2(p[:, 1], p[:, 0]) * RA; g = RA - np.hypot(p[:, 0], p[:, 1]) < .2; E = un(L); pr = []
        for s in (-1, 1): k = np.flatnonzero(g & (np.abs(x - s * H) < .02)); k = k[np.argsort(p[k, 2])]; z = np.round(p[k, 2], 2); u, i = np.unique(z, return_inverse=True); v = np.stack([np.bincount(i, E[k].reshape(len(k), -1)[:, j]) for j in range(12)], 1) / np.bincount(i)[:, None]; pr.append(np.stack([np.interp(zs, u, v[:, j]) for j in range(12)], 1))
        G[n] = p, L, x, g, E, pr
    T = np.mean([q for v in G.values() for q in v[5]], 0)
    for n, (p, L, x, g, E, pr) in G.items():
        O = E.reshape(len(E), -1).copy(); mx = []
        for s, q in zip((-1, 1), pr):
            d = np.abs(x - s * H); k = np.flatnonzero(g & (d < W)); w = 1 - d[k] / W; w = (w * w * (3 - 2 * w))[:, None]; R = np.clip((T + 1e-4) / (q + 1e-4), .2, 5.); O[k] *= np.exp(w * np.stack([np.interp(p[k, 2], zs, np.log(R[:, j])) for j in range(12)], 1)); mx.append(round(float(np.abs(np.log(R[:, 3])).mean()), 2))
        k = np.flatnonzero(g & (np.abs(x) > H - W)); L = L.copy(); L[k] = pk(O[k].reshape(-1, 4, 3)); np.save(f'data/lit_{n}.npy', L.reshape(-1).astype('u4')); print(n, 'seam moved', mx)
if __name__ == '__main__': go()
