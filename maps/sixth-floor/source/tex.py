"""python tex.py   every surface as one layer of three stacks: web/pack/tex_{color,normal,orm}.bin (1024 x 1024 RGBA, v up) + data/tex.json {name: (layer, metres per repeat)}; the same as jpg/png in tex/ for Blender and the game"""
import json, pathlib, cv2, numpy as np
from scipy.ndimage import gaussian_filter as gf
R = pathlib.Path(__file__).resolve().parent; M = R.parent; N = 1024; [(R / d).mkdir(parents=True, exist_ok=True) for d in ('tex', 'data', 'edit', 'web/pack')]
def noise(beta, seed, lo=0, hi=1e9, ax=1., ay=1., n=N):
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); q = np.fft.fftfreq(n) * n; k = np.hypot(q[None] * ax, q[:, None] * ay); k[0, 0] = 1; a = k ** -beta * (k >= lo) * (k <= hi); a[0, 0] = 0; r = np.fft.ifft2(f * a).real; return (r / r.std()).astype(np.float32)
def normal(h, s): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * s; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2 * s; n = np.dstack([-gx, -gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
W = lambda a, s: gf(a, (s, s, 0)[:a.ndim], mode='wrap')
read = lambda p, sz=N: cv2.resize(cv2.imread(str(p), cv2.IMREAD_UNCHANGED), (sz, sz), interpolation=cv2.INTER_AREA)
def rgb(p, sz=N): return read(p, sz)[..., 2::-1].astype(np.float32) / 255
def tile(a, w=.12):
    """hide the seam: near the border take the picture shifted by half"""
    n = a.shape[0]; b = np.roll(a, (n // 2, n // 2), (0, 1)); t = np.minimum(np.arange(n), n - 1 - np.arange(n)) / n; m = np.minimum(t[:, None], t[None]); j = np.random.default_rng(1).standard_normal((n, n)); j = gf(j, 12, mode='wrap'); j /= j.std(); k = np.clip((m + j * .02) / w, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; return a * k + b * (1 - k)
def even(a, s=170, k=.85): L = a.mean(2, keepdims=True); return a / (1 + k * (W(L, s) / L.mean() - 1))
SET = {}
def put(name, col, nrm, rough, tile_m, metal=0., alpha=None):
    u = lambda a: np.clip(np.broadcast_to(a, (N, N)) * 255 + .5, 0, 255).astype(np.uint8); c = np.dstack([u(col[..., i]) for i in range(3)] + [u(np.float32(1) if alpha is None else alpha)]); n = np.dstack([u(nrm[..., i] * .5 + .5) for i in range(3)] + [u(np.float32(1))]); o = np.dstack([u(np.float32(1)), u(rough), u(np.float32(metal)), u(np.float32(1))]); SET[name] = (c, n, o, tile_m)
def photo(name, tile_m, seam=True, gain=1., rough=(.9, .0), bump=1.5, sat=1., fine=1.2, neutral=None, warm=(1, 1, 1)):
    a = even(rgb(R / f'texsrc/{name}.png')); a = tile(a) if seam else a; L = a.mean(2); a = L[..., None] + (a - L[..., None]) * sat; a = a * gain * np.array(warm, np.float32)
    if neutral: a = a / a.reshape(-1, 3).mean(0) * neutral
    h = W(L, fine) - W(L, 14); h = h / h.std(); put(name, np.clip(a, 0, 1), normal(h, bump), np.clip(rough[0] - rough[1] * h, .1, 1), tile_m); return h
photo('render', 4., neutral=.80, bump=.6, rough=(.88, .02)); photo('concrete', 3., bump=1.1, rough=(.84, .03), gain=1.12); photo('asphalt', 4., bump=1.1, rough=(.86, .02), gain=.92); photo('paving', 2.4, seam=False, bump=1.6, rough=(.82, .03), gain=1.05); photo('grass', 3., bump=2.2, rough=(.95, 0.), sat=.72, gain=.86, warm=(1.16, 1., .9)); photo('bark', 1., bump=2.6, rough=(.93, 0.)); photo('rooftile', 3., seam=False, bump=2.2, rough=(.80, .03), gain=1.02)
# leaves: nine twigs on a transparent sheet; colour bled outwards so that no light rim appears at a distance
a = read(R / 'texsrc/leaves.png').astype(np.float32) / 255; al = a[..., 3]; c = a[..., 2::-1]; q = al > .6; s, w = c * q[..., None], q.astype(np.float32); fill = np.zeros_like(c); f = np.zeros((N, N, 1), np.float32)
for r in (2, 5, 12, 30, 80): g_, h_ = gf(s, (r, r, 0)), gf(w, r)[..., None]; fill = np.where(f > .02, fill, g_ / np.maximum(h_, 1e-6)); f = np.maximum(f, h_)
c = np.where(q[..., None], c, fill); L = c.mean(2, keepdims=True); c = (L + (c - L) * .78) * np.array([1.02, .92, .9]); put('leaf', np.clip(c, 0, 1), normal(gf(c.mean(2), 1.) * 12, .8), np.float32(.62), 1., alpha=al)
def own(name, src, tile_m, crop=1., gain=1.):
    if not (M / src[0] / 'tex').exists():                                             # outside the workshop: take the finished picture from the map's textures folder, where v runs down and green points up
        q = M / 'textures'; f = name if (q / f'{name}_color.jpg').exists() else 'wood'; a, b, o = (rgb(q / f'{f}_{k}.jpg')[::-1] for k in ('color', 'normal', 'orm')); b = b.copy(); b[..., 1] = 1 - b[..., 1]; return put(name, a, b * 2 - 1, o[..., 1], tile_m, metal=o[..., 2])
    p = M / src[0] / 'tex'; n = src[1]; sz = int(N / crop); get = lambda k, e: rgb(p / f'{n}_{k}.{e}', sz)[:N, :N]; a, b, o = get('color', 'jpg'), get('normal', 'png'), get('orm', 'jpg')
    if crop < 1: a, b, o = tile(a, .06), tile(b, .06), tile(o, .06)
    put(name, np.clip(a * gain, 0, 1), b * 2 - 1, o[..., 1], tile_m, metal=o[..., 2])
own('wallpaper', ('fifth', 'wallpaper'), .75, .5); own('carpet', ('fifth', 'carpet'), .75, .5); own('ctile', ('fifth', 'ctile'), 1.2); own('drywall', ('fifth', 'drywall'), 1.2); own('wood', ('fifth', 'pine'), .6); own('ply', ('fifth', 'ply'), 1.2); own('steel', ('fifth', 'steel'), .6); own('terrazzo', ('atrium', 'terrazzo'), 1.5); own('walnut', ('atrium', 'walnut'), 1.2); own('velour', ('atrium', 'velour'), .6)
n1 = noise(.6, 5, lo=30); n2 = noise(1.4, 6, hi=40); put('plain', np.clip(.97 + .014 * n1[..., None] + .020 * n2[..., None], 0, 1).repeat(3, 2), normal(W(n1, 1.2), .05), np.clip(.5 + .04 * n2, 0, 1), 1.)
x = np.arange(N) / N * 1.2; r = .5 + .5 * np.sin(x / .10 * 2 * np.pi); h = np.tile(np.clip(r * 1.6 - .3, 0, 1), (N, 1)).astype(np.float32); put('ribbed', np.clip(.90 + .08 * h + .02 * n2, 0, 1)[..., None].repeat(3, 2), normal(h * 14, 1.), np.float32(.48), 1.2)
g = np.random.default_rng(9); e = noise(.2, 11, lo=90); d = noise(1.2, 12, hi=24); t = np.clip(.40 + .07 * e + .018 * d, 0, 1); c = t[..., None] * np.array([1.04, 1., .93]); put('roof', np.clip(c, 0, 1), normal(W(e, .9), .55), np.float32(.95), 2.)
t = np.abs(noise(.3, 21, lo=120, ax=.2)) * .5 + np.abs(noise(.3, 22, lo=120, ay=.2)) * .5; put('cloth', np.clip(.86 + .08 * t, 0, 1)[..., None].repeat(3, 2), normal(W(t, .8), .6), np.float32(.95), .5)
names = list(SET); J = {k: [i, SET[k][3]] for i, k in enumerate(names)}; json.dump(J, open(R / 'data/tex.json', 'w'))
for j, k in enumerate(('color', 'normal', 'orm')): np.stack([SET[n][j][::-1] for n in names]).tofile(R / f'web/pack/tex_{k}.bin')
for n in names:
    c, b, o, _ = SET[n]; cv2.imwrite(str(R / f'tex/{n}_color.{"png" if n == "leaf" else "jpg"}'), c[..., [2, 1, 0, 3]] if n == 'leaf' else c[..., 2::-1], [] if n == 'leaf' else [1, 93]); cv2.imwrite(str(R / f'tex/{n}_normal.jpg'), b[..., 2::-1], [1, 94]); cv2.imwrite(str(R / f'tex/{n}_orm.jpg'), o[..., 2::-1], [1, 90])
k = [cv2.resize(np.tile(SET[n][0][..., 2::-1], (2, 2, 1)), (300, 300), interpolation=cv2.INTER_AREA) for n in names]; k += [k[0] * 0] * (-len(k) % 8); cv2.imwrite(str(R / 'edit/tex.jpg'), np.vstack([np.hstack(k[i:i + 8]) for i in range(0, len(k), 8)])); print(J)
