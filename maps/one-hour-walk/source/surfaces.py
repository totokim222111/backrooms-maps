"""python surfaces.py      the tiling materials: colour, normal (green up), orm (occlusion, roughness, metal) -> out/textures"""
import cv2; from common import *; from concurrent.futures import ThreadPoolExecutor
T = OUT / 'textures'; T.mkdir(parents=True, exist_ok=True); LUM = np.array([.2126, .7152, .0722])
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
rd = lambda k: cv2.imread(str(SRC / f'tex/{k}.png'), cv2.IMREAD_UNCHANGED)[..., :3][..., ::-1].astype(np.float64) / 255                # rgb
size = lambda a, n: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA if n <= a.shape[0] else cv2.INTER_CUBIC); lum = lambda c: (c @ LUM)[..., None]
def save(k, im, q=91): im = np.clip(im * 255 + .5, 0, 255).astype(np.uint8); cv2.imwrite(str(T / f'{k}.jpg'), im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
def give(name, c, nrm=None, rough=.8, metal=0., occ=None, n=2048, nn=1024, bump=1.):
    save(name + '_color', srgb(np.clip(size(c, n), 0, 1)))
    if nrm is not None: v = size(nrm, nn) * 2 - 1; v[..., :2] *= bump; v /= np.linalg.norm(v, axis=2, keepdims=True); save(name + '_normal', v * .5 + .5, 93)
    m = np.zeros((min(nn, 1024),) * 2 + (3,)); f = lambda a: size(np.asarray(a, np.float64), len(m)) if np.ndim(a) else a; m[..., 0] = 1. if occ is None else f(occ); m[..., 1] = f(rough); m[..., 2] = f(metal); save(name + '_orm', m, 90); print(name, 'mean', size(c, 64).mean((0, 1)).round(3), flush=True)
g4 = cv2.imread(str(SRC / 'tex/grunge.png'), cv2.IMREAD_UNCHANGED).astype(np.float64)[..., [2, 1, 0, 3]] / 255
def noise(fu, fv, ch, n): y, x = np.mgrid[:n, :n]; k = len(g4); return cv2.remap(np.pad(g4[..., ch], ((0, 1), (0, 1)), mode='wrap').astype(np.float32), ((x + .5) / n * fu * k % k).astype(np.float32), ((y + .5) / n * fv * k % k).astype(np.float32), cv2.INTER_LINEAR).astype(np.float64)
def flecks(metres, per, seed, n=2048):
    """small blots, `per` grains to the metre, the same on all four sides"""
    k = int(round(metres * per)); q = np.random.default_rng(seed).standard_normal((k, k)); q = cv2.GaussianBlur(np.tile(q, (3, 3)), (0, 0), 1.0)[k:2 * k, k:2 * k]; q = np.pad(q / q.std() * .155 + .5, 4, mode='wrap'); u = ((np.arange(n) + .5) / n * k + 3.5).astype(np.float32); return cv2.remap(q.astype(np.float32), *np.meshgrid(u, u), cv2.INTER_CUBIC).astype(np.float64)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
cloud = lambda metres, seed: flecks(metres, 85, seed) * .65 + flecks(metres, 225, seed + 50) * .35
def paper(k, name, s, tint, rough):
    c = lin(rd(k + '_real')); y = lum(c); c = (y + (c - y) * s) * tint; b = (step(.50, .74, cloud(1.6, 7 + len(k))) * .75 * (.45 if k == 'white' else 1.))[..., None]; c = c * (1 - b * np.array([.34, .45, .60])); give(name, c, rd(k + '_nrm'), rough=rough + .1 * (1 - np.clip(y[..., 0] / y.mean(), 0, 1.2) / 1.2))
def carpet():
    c = lin(rd('carpet_real')); l = lum(c); soft = lambda a, r: cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), r)[len(a):2 * len(a), len(a):2 * len(a)]; l2 = l[..., 0] / soft(l[..., 0], 60) * l.mean(); c = (l2[..., None] ** .62) * .60 * (1 + (c / np.maximum(l, 1e-3) - 1) * .30) * np.array([2.30, 1.82, 1.02]) * (1.16 - .50 * step(.36, .72, cloud(1.6, 3)))[..., None]; give('carpet', c, rd('carpet_nrm'), rough=.97, bump=1.2)
def ceiling():
    c = lin(rd('ceil_real')); n = 512; k = int(2048 * .74); a = c[2048 - int(2048 * .76):2048 - int(2048 * .02), :k]; b = rd('ceil_nrm')[2048 - int(2048 * .76):2048 - int(2048 * .02), :k]; m = c.mean((0, 1)); a = (m * .55 + size(a, n) * .45) * np.array([1.12, 1.08, .96]); b = size(b, n) * 2 - 1; q = np.random.default_rng(3); R, S = [], []
    for j in range(4):
        r, s = [], []
        for i in range(4): t = int(q.integers(4)); v = np.rot90(b, t).copy(); x, y = v[..., 0].copy(), v[..., 1].copy(); ang = t * np.pi / 2; v[..., 0], v[..., 1] = x * np.cos(ang) - y * np.sin(ang), x * np.sin(ang) + y * np.cos(ang); f = (np.arange(n) + .5) / n - .5; tl = q.uniform(-.012, .012, 2); v[..., 0] += tl[0]; v[..., 1] += tl[1]; r.append(np.rot90(a, t) * q.uniform(.90, 1.10)); s.append(v)
        R.append(np.hstack(r)); S.append(np.hstack(s))
    c, v = np.vstack(R), np.vstack(S); b = (step(.56, .68, flecks(2.4, 48, 5)) * .80)[..., None]; c = c * (1 - b * np.array([.45, .60, .78])); u = (np.arange(4 * n) + .5) % n / n * .6; u = np.minimum(u, .6 - u); d = np.minimum(u[None], u[:, None]); bar = 1 - np.clip((d - .0112) / .0016, 0, 1)[..., None]; c = c * (1 - .75 * np.exp(-np.maximum(d - .012, 0) / .006))[..., None]; c = c * (1 - bar) + np.array([.60, .54, .40]) * bar
    e = np.zeros_like(v); e[..., 2] = 1; sx = np.sign(((np.arange(4 * n) + .5) % n / n) - .5); near = np.clip(1 - np.abs(d - .012) / .0022, 0, 1); xs = u[None] < u[:, None]; e[..., 0] = np.where(xs, -sx[None], 0) * near * .5; e[..., 1] = np.where(~xs, sx[:, None], 0) * near * .5; v = v * (1 - np.maximum(bar, near[..., None])) + e * np.maximum(bar, near[..., None]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    give('ceiling', c, v * .5 + .5, rough=.95 - .45 * bar[..., 0], occ=1 - .5 * np.exp(-np.maximum(d - .012, 0) / .006) * (1 - bar[..., 0]), nn=2048)
def vinyl(): c = lin(rd('tile_real')); y = lum(c); q = noise(2, 2, 2, 1024); give('vinyl', (y + (c - y) * .8) * (.82 + .26 * step(.3, .6, cloud(1.6, 11)))[..., None], rd('tile_nrm'), rough=.62 - .34 * np.clip((.65 - q) / .3, 0, 1), bump=.35)
def cloth(): give('cloth', lin(rd('fabric_real')), rd('fabric_nrm'), rough=.95, n=1024)
def wood():
    n = 2048; g, f = noise(4, 1, 1, n), noise(15, 1, 1, n); g = .5 + (g - .5) * 1.25                                                      # the grain runs up the picture
    for name, c0, k in (('wood', (.215, .124, .058), 1.3 * (.40 + .75 * g + .45 * f)), ('trim', (.19, .094, .036), .55 + .9 * noise(6, 1, 1, n))):
        c = np.array(c0) * k[..., None]; s = np.clip((noise(2, 2, 3, n) - .78) / .10, 0, 1)[..., None] * .3; c = c * (1 - s) + np.array([.34, .26, .16]) * s; v = np.zeros((n, n, 3)); v[..., 0] = (f - .5) * .10; v[..., 2] = 1; v /= np.linalg.norm(v, axis=2, keepdims=True); give(name, c, v * .5 + .5, rough=.42 + .2 * f, n=1024 if name == 'trim' else 2048)
    give('trim_white', np.array([.52, .49, .41]) * (.9 + .2 * g)[..., None], None, rough=.5, n=512, nn=512)
def cardboard():
    n = 512; y, x = (np.mgrid[:n, :n] + .5) / n; c = np.array([.40, .265, .14]) * ((.85 + .3 * noise(1, 1, 1, n)) * (.9 + .2 * noise(2, 2, 2, n)))[..., None]; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * .4; c *= (1 - .55 * np.exp(-e / .004))[..., None]; t = ((np.abs(x - .5) * .4 < .025) & (np.abs(y - .5) > .27))[..., None] * .6; c = c * (1 - t) + np.array([.50, .38, .20]) * t; v = np.dstack([(noise(1, 8, 1, n).T - .5) * .06, (noise(8, 1, 1, n) - .5) * .06, np.ones((n, n))]); v /= np.linalg.norm(v, axis=2, keepdims=True); give('cardboard', c, v * .5 + .5, rough=.9, n=n, nn=n)
def steel(): n = 1024; s = np.clip((noise(2, 2, 3, n) - .72) / .12, 0, 1)[..., None] * .5; c = np.array([.34, .31, .23]) * (.88 + .24 * noise(1, 1, 2, n))[..., None]; give('steel', c * (1 - s) + np.array([.13, .085, .045]) * s, None, rough=.45 + .3 * s[..., 0], n=n)
def armchair():
    k, f, n = lin(rd('wall_real')), lin(rd('fabric_real')), rd('fabric_nrm'); y = lum(k); k = (y + (k - y) * .72) * np.array([.80, .84, .95]); give('armchair', k * np.clip(lum(f) / .075, .35, 1.7), n, rough=.92, bump=.6, n=2048)
if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1: [globals()[k]() for k in sys.argv[1:]]; sys.exit()
    jobs = [lambda: paper('wall', 'paper_lily', .72, np.array([.94, 1.07, 1.20]), .75), lambda: paper('wallb', 'paper_plain', .66, np.array([.98, .86, .80]), .75), lambda: paper('white', 'white_paint', .28, np.array([.96, .95, .88]), .62), carpet, ceiling, vinyl, cloth, wood, cardboard, steel, armchair]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: f(), jobs))
    print(sum(f.stat().st_size for f in T.iterdir()) >> 20, 'MB')
