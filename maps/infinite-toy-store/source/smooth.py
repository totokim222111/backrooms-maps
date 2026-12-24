"""smooth.py: takes the grain out of the baked light on floor, ceiling, snow and the wall of the window. light with a bad view of the room is replaced by its neighbours"""
import numpy as np, time; from scipy.spatial import cKDTree; from concurrent.futures import ThreadPoolExecutor
SIG = dict(floor=.15, ceil=.34, snow=.045, white=.22, sky=.5)
def dec(u): e = np.exp2((u >> 27).astype('f4') - 24.); return np.stack([(u & 511) * e, ((u >> 9) & 511) * e, ((u >> 18) & 511) * e], -1).astype('f4')
def enc(c):
    m = np.maximum(c.max(-1), 1e-12); x = np.clip(np.ceil(np.log2(m / 511.)) + 24, 0, 31); q = np.exp2(24 - x)[..., None]; v = np.clip(np.round(c * q), 0, 511).astype('u4'); return v[..., 0] | v[..., 1] << 9 | v[..., 2] << 18 | x.astype('u4') << 27
def go(bad=None):
    t = time.time(); from mats import NAMES; z = np.load('data/scene.npz'); l = np.load('data/light.npz'); lit = l['lit'].copy(); pos, nrm, cell, ix = z['pos'], z['nrm'], z['cell'], z['ix']; N = len(pos); L = lit[:N * 12].reshape(N, 12); mat = np.full(N, 255, 'u1'); m_ = (ix[:, 3] & 0xffff)
    for k in range(3): mat[ix[:, k]] = m_
    if bad is None: bad = np.zeros(N, 'f4')
    def one(job):
        c, n, s = job; w = np.nonzero((cell == c) & (mat == NAMES.index(n)))[0]
        if not len(w): return
        P = pos[w]; key = np.round(np.c_[P, nrm[w] * .2] * 2000).astype('i8'); _, u, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); Q, M = P[u], nrm[w][u]; V = dec(L[w[u]]); ok = bad[w[u]] < .3; g = np.nonzero(ok)[0]
        if len(g) < 40: return
        T = cKDTree(Q[g]); d, j = T.query(Q, 28, distance_upper_bound=2.6 * s if n != 'floor' else 3 * s); h = np.isfinite(d); j = np.where(h, j, 0); a = np.where(h, np.exp(-.5 * (np.where(h, d, 0) / s) ** 2), 0) * ((M[:, None] * M[g][j]).sum(-1) > .7); S = a.sum(1); R = V.copy(); good = S > 1e-6; R[good] = np.einsum('ij,ijkl->ikl', a[good] / S[good, None], V[g][j[good]]); L[w] = enc(R)[inv]; print(' ', c, n, len(u), 'points', round(float(ok.mean()), 2), 'good', flush=True)
    with ThreadPoolExecutor(5) as X: list(X.map(one, [(c, n, s) for c in (0, 1) for n, s in SIG.items()]))
    np.savez('data/light.npz', lit=lit, ok=l['ok']); print('smoothed', round(time.time() - t, 1), 's')
if __name__ == '__main__':
    x = np.random.default_rng(1).random((1000, 3)) * 9; print('round trip', np.abs(dec(enc(x)) - x).max(), np.abs(dec(enc(x)) / x - 1).mean()); go()
