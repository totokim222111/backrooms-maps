"""assets.py names... : TRELLIS files -> npz in metres, standing on z = 0, front to -y"""
import sys, os, numpy as np, rt; from PIL import Image
SIZE = dict(car_sedan=('l', 5.2), car_wagon=('l', 5.3), car_red=('l', 3.85), hydrant=('h', .80), mailbox=('h', 1.27), armchair=('h', .98), sofa=('l', 2.15), umbrella=('h', 2.28))
GLASS = dict(car_red=lambda r, g, b, L, S: (S < .22) & (L > .42), car_sedan=lambda r, g, b, L, S: (b > r + .02) & (L > .25), car_wagon=lambda r, g, b, L, S: (L < .60) & (g > r + .015) & (S < .5))
SILL = dict(car_red=.54, car_sedan=.60, car_wagon=.56); RISE = dict(car_red=.93, car_sedan=.96, car_wagon=.95)      # part of the height where the windows begin, how much the height is pressed
def spread(P, uv, F, n):
    """where every point of the picture sits on the body"""
    import numba as nb
    @nb.njit(cache=False)
    def go(P, uv, F, n):
        o = np.full((n, n, 3), -9., np.float32)
        for f in range(len(F)):
            a, b, c = F[f]; x0, y0 = uv[a] * n; x1, y1 = uv[b] * n; x2, y2 = uv[c] * n; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(d) < 1e-9: continue
            for y in range(max(int(min(y0, y1, y2)) - 1, 0), min(int(max(y0, y1, y2)) + 2, n)):
                for x in range(max(int(min(x0, x1, x2)) - 1, 0), min(int(max(x0, x1, x2)) + 2, n)):
                    px, py = x + .5, y + .5; u = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / d; v = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / d
                    if u > -.05 and v > -.05 and u + v < 1.05:
                        for k in range(3): o[y, x, k] = P[a, k] * (1 - u - v) + P[b, k] * u + P[c, k] * v
        return o
    return go(P.astype(np.float64), uv.astype(np.float64), F, n)
def glass(n, v, nr, uv, F, a, b):
    """window panes come out of the generator as light paint: make them dark and smooth, so that they mirror the street"""
    from scipy.ndimage import gaussian_filter, binary_opening, binary_closing
    for im, k in ((a, 2048), (b, 1024)):
        P = spread(v, uv, F, k); c = a[::2048 // k, ::2048 // k, :3] / 255. if k == 1024 else a[..., :3] / 255.; c = c if k == 2048 else KEEP[::2, ::2]
        if k == 2048: KEEP = c.copy()
        L = c.max(-1); S = (L - c.min(-1)) / np.maximum(L, 1e-3); H = v[:, 2].max(); W = np.abs(v[:, 0]).max(); m = GLASS[n](c[..., 0], c[..., 1], c[..., 2], L, S) & (P[..., 2] > SILL[n] * H) & (P[..., 2] < .985 * H) & (np.abs(P[..., 0]) < W * .93); m = binary_closing(binary_opening(m, iterations=1), iterations=2)
        if n == 'car_wagon':                                               # its roof has the colour of its panes, and its upper sides came out white
            Z = spread(nr, uv, F, k)[..., 2]; m &= ~((Z > .80) & (P[..., 2] > .8 * H))
            if k == 2048: q = gaussian_filter(((S < .16) & (L > .50) & (Z > .25) & (P[..., 2] > .42 * H) & ~m).astype('f4'), 2.)[..., None]; a[..., :3] = (a[..., :3] * (1 - q) + np.clip(L, 0, .9)[..., None] * np.array([128, 150, 172.]) * q).astype('u1')
        w = gaussian_filter(m.astype('f4'), .7)[..., None]
        if n == 'car_red': q = (S < .3) & (L > .30) & (P[..., 1] < -1.55) & (np.abs(P[..., 0]) < .44) & (P[..., 2] > .34 * H) & (P[..., 2] < .47 * H); w = np.maximum(w, gaussian_filter(q.astype('f4'), .7)[..., None])      # white crumbs under the grille
        if k == 2048: a[..., :3] = (a[..., :3] * (1 - w) + np.array([9, 11, 12.]) * w).astype('u1'); print(n, 'glass', round(float(m.mean() / max((P[..., 0] > -8).mean(), 1e-6)), 3))
        else: b[..., 1:3] = (b[..., 1:3] * (1 - w) + np.array([8, 0.]) * w).astype('u1')
def fill(c, uv, F):
    """colours of the pieces spread over the unused parts of the picture, so that small versions of it stay clean"""
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt, binary_erosion
    h, w = c.shape[:2]; m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); T = (uv[F] * (w, h)).reshape(-1, 6)
    for t in T.tolist(): d.polygon(t, fill=255)
    m = np.asarray(m) > 0; e = binary_erosion(m); e = np.where(e.any(), e, m); i = distance_transform_edt(~e, return_distances=False, return_indices=True); return c[i[0], i[1]]
for n in sys.argv[1:] or SIZE:
    f = f'assets/{n}.glb'
    if not os.path.exists(f): continue
    v, nr, uv, F, m = rt.glb(f); lo, hi = v.min(0), v.max(0); ex = hi - lo; how, s = SIZE[n]; TURN = n == 'car_wagon'; k = s / (ex[2] if how == 'h' else max(ex[0], ex[1])); v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    if TURN: v = np.c_[-v[:, 1], v[:, 0], v[:, 2]]; nr = np.c_[-nr[:, 1], nr[:, 0], nr[:, 2]]; ex = ex[[1, 0, 2]]      # came out facing -x
    im = m.baseColorTexture.convert('RGB').resize((2048, 2048), Image.LANCZOS); mr = m.metallicRoughnessTexture; mr = mr.convert('RGB').resize((1024, 1024)) if mr is not None else Image.new('RGB', (1024, 1024), (255, 140, 0)); a = np.dstack([np.asarray(im)[::-1], np.full((2048, 2048), 255, 'u1')]); b = np.dstack([np.asarray(mr)[::-1], np.full((1024, 1024), 255, 'u1')])
    a[..., :3] = fill(a[..., :3], uv, F); b[..., :3] = fill(b[..., :3], uv, F)
    b[..., 2] = np.where(b[..., 1] > 128, 0, b[..., 2])
    if n in GLASS: v[:, 2] *= RISE[n]; ex = ex * (1, 1, RISE[n]); nr = np.array(nr, float); nr[:, 2] /= RISE[n]; nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9; glass(n, v, nr, uv, F, a, b)
    np.savez(f'assets/{n}.npz', v=v.astype('f4'), n=nr.astype('f4'), u=uv.astype('f4'), i=F.astype('i4'), col=np.ascontiguousarray(a), mr=np.ascontiguousarray(b)); print(n, len(F), 'faces', (ex * k).round(2))
