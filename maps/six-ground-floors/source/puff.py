"""puff.py [names] : a cut-out picture -> a rounded body with that picture on both sides. height = square root of a soap film over the outline"""
import sys, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl; from PIL import Image; from scipy.ndimage import gaussian_filter, map_coordinates, binary_opening, label, distance_transform_edt
SPEC = dict(koi=dict(g=230, sm=1.7, l=1.0, thick=.088, thin=.0045), horse=dict(g=230, l=1.25, thick=.15, thin=.02), bear=dict(g=170, h=.62, thick=.19, thin=.02))
def puff(n):
    s = SPEC[n]; im = Image.open(f'assets/in/{n}.png').convert('RGBA'); A = np.asarray(im).astype('f4'); al = A[..., 3] / 255; ys, xs = np.nonzero(al > .5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); L = max(x1 - x0, y1 - y0); h = L / s['g']; gx, gy = np.arange(x0 - 2 * h, x1 + 2 * h, h), np.arange(y0 - 2 * h, y1 + 2 * h, h); X, Y = np.meshgrid(gx, gy); a = map_coordinates(gaussian_filter(al, h * s.get('sm', .45)), [Y, X], order=1); M = a > .5; lb, k = label(M); M = lb == 1 + np.argmax(np.bincount(lb.ravel())[1:])
    id_ = np.full(M.shape, -1); id_[M] = np.arange(M.sum()); I, J = np.nonzero(M); m = len(I); r, c = [], []
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): q = id_[I + dy, J + dx]; ok = q >= 0; r.append(np.flatnonzero(ok)); c.append(q[ok])
    K = sp.csr_matrix((-np.ones(sum(map(len, r))), (np.concatenate(r), np.concatenate(c))), (m, m)) + sp.diags(np.full(m, 4.)); f = sl.spsolve(K.tocsc(), np.ones(m)); t = np.sqrt(f / f.max()); H = np.zeros(M.shape); H[M] = t
    # corners just outside the outline are drawn onto it
    G0, G1 = np.gradient(gaussian_filter(a, .6)); ed = ~M & ((np.roll(M, 1, 0) | np.roll(M, -1, 0) | np.roll(M, 1, 1) | np.roll(M, -1, 1) | np.roll(np.roll(M, 1, 0), 1, 1) | np.roll(np.roll(M, -1, 0), 1, 1) | np.roll(np.roll(M, 1, 0), -1, 1) | np.roll(np.roll(M, -1, 0), -1, 1))); gg = G0 ** 2 + G1 ** 2 + 1e-4; mv = np.clip((.5 - a) / gg, -1.2, 1.2); PX, PY = X + np.where(ed, np.clip(G1 * mv, -.9, .9), 0) * h, Y + np.where(ed, np.clip(G0 * mv, -.9, .9), 0) * h; use = M | ed
    s_ = (s['l'] if 'l' in s else s['h']) / ((x1 - x0) if 'l' in s else (y1 - y0)); wx, wz = (PX - (x0 + x1) / 2) * s_, (y1 - PY) * s_; full = s['l'] if 'l' in s else s['h']; T = np.where(M, s['thin'] + s['thick'] * full * H * (1. if n != 'koi' else np.clip(H * 1.35, 0, 1)), 0.)
    if n == 'koi':                                                          # fins stay thin: only what is near the body axis swells
        d = distance_transform_edt(M) * h * s_; T = np.where(M, s['thin'] + s['thick'] * np.clip((H - .30) / .70, 0, 1) ** .62, 0.)
        T = np.maximum(gaussian_filter(T, 1.2), s['thin']) * M
    ia = np.full(M.shape, -1); ia[use] = np.arange(use.sum()); ib = np.where(M, use.sum() + id_, ia); P = np.concatenate([np.stack([wx, -T, wz], -1)[use], np.stack([wx, T, wz], -1)[M]]); uv = np.stack([(PX + .5) / im.width, 1 - (PY + .5) / im.height], -1); U = np.concatenate([uv[use], uv[M]]); F = []
    q = [(slice(0, -1), slice(0, -1)), (slice(1, None), slice(0, -1)), (slice(1, None), slice(1, None)), (slice(0, -1), slice(1, None))]
    for ii, flip in ((ia, False), (ib, True)):
        v = [ii[k] for k in q]; me = [M[k] for k in q]
        for tri in ((0, 1, 2), (0, 2, 3)): ok = np.all([v[k] >= 0 for k in tri], 0) & np.any([me[k] for k in tri], 0); t3 = np.stack([v[k][ok] for k in tri], 1); F.append(t3[:, ::-1] if flip else t3)
    F = np.concatenate(F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    front = P[:len(ia[use])]; k = use.sum(); assert (N[:k][T[use] > .4 * T.max()][:, 1] < 0).mean() > .9, 'faces point inwards'
    if n == 'bear': b = U[k:]; U[k:] = np.stack([.395 + .035 * np.abs((b[:, 0] * 9) % 2 - 1), .28 + .05 * np.abs((b[:, 1] * 9) % 2 - 1)], 1)            # fur only on its back
    # colour spread past the outline so that no background shows
    c = A[..., :3]; w = (al > .9).astype('f4'); i = distance_transform_edt(w == 0, return_distances=False, return_indices=True); c = c[i[0], i[1]]; col = np.asarray(Image.fromarray(c.astype('u1')).resize((2048, 2048), Image.LANCZOS)); a4 = np.full((2048, 2048, 1), 255, 'u1'); mr = np.zeros((1024, 1024, 4), 'u1'); mr[...] = (255, dict(koi=70, horse=80, bear=235)[n], 0, 255)
    np.savez(f'assets/{n}.npz', v=P.astype('f4'), n=N.astype('f4'), u=U.astype('f4'), i=F.astype('i4'), col=np.ascontiguousarray(np.concatenate([col[::-1], a4], 2)), mr=mr); print(n, len(F), 'faces', np.ptp(P, axis=0).round(3))
if __name__ == '__main__': [puff(n) for n in (sys.argv[1:] or SPEC)]
