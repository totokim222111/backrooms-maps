"""python tex.py [name ...]   tiling PBR sets of the atrium -> tex/<name>_{color,normal,orm}.  Everything wraps. orm = (1, roughness, metallic)"""
import sys, pathlib, numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as gf1
ROOT = pathlib.Path(__file__).resolve().parent; OUT = ROOT / 'tex'; CC = ROOT / 'scans'; [(ROOT / d).mkdir(exist_ok=True) for d in ('tex', 'data', 'edit')]
TILE = dict(terrazzo=2.4, border=1.2, rib=1.2, concrete=2.4, walnut=1.2, carpet=1.8, shag=1.0, velour=.6, vinyl=1.2, brass=.6, steel=.6, basswood=.6, gravel=1.0, ceiling=1.2, leaf=1., paint=1.2)     # metres covered by one repeat
def rng(s): return np.random.default_rng(s)
def noise(n, beta, seed, lo=0, hi=1e9, ax=1., ay=1.):
    """tileable power-law noise, unit variance. lo/hi cut in cycles per tile; ax, ay stretch"""
    m = n if np.ndim(n) else (n, n); g = rng(seed); f = np.fft.fft2(g.standard_normal(m)); fy = np.fft.fftfreq(m[0])[:, None] * m[0] * ay; fx = np.fft.fftfreq(m[1])[None] * m[1] * ax; k = np.hypot(fx, fy); k[0, 0] = 1
    a = k ** -beta * (k >= lo) * (k <= hi); a[0, 0] = 0; r = np.fft.ifft2(f * a).real; return (r / r.std()).astype(np.float32)
def cells(n, pts):
    """wrapped voronoi: F1, F2 distance (pixels) and id"""
    P = np.concatenate([pts + np.array([dx, dy]) * n for dx in (-1, 0, 1) for dy in (-1, 0, 1)]); I = np.tile(np.arange(len(pts)), 9); t = cKDTree(P)
    y, x = np.mgrid[:n, :n]; d, i = t.query(np.c_[x.ravel(), y.ravel()].astype(np.float32), k=2, workers=-1); return d[:, 0].reshape(n, n).astype(np.float32), d[:, 1].reshape(n, n).astype(np.float32), I[i[:, 0]].reshape(n, n)
def normal(h, strength):
    """h in pixels of height -> OpenGL tangent normal (v up)"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * strength; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2 * strength; n = np.dstack([-gx, -gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def s2l(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def hexc(s): return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
def save(name, col, nrm, rough, metal=0., q=93):
    """col sRGB 0..1"""
    h, w = col.shape[:2]; full = lambda a: np.broadcast_to(np.asarray(a, np.float32), (h, w)); u = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f'{name}_color.jpg'), u(col[..., ::-1]), [1, q]); cv2.imwrite(str(OUT / f'{name}_normal.png'), u((nrm * .5 + .5)[..., ::-1])); cv2.imwrite(str(OUT / f'{name}_orm.jpg'), u(np.dstack([full(metal), full(rough), np.ones((h, w), np.float32)])), [1, q]); print(name, col.shape, 'mean', col.mean((0, 1)).round(3), 'rough', round(float(np.mean(rough)), 3), flush=True)
def scan(n, size):
    a = cv2.resize(cv2.imread(str(CC / n / 'Diffuse.jpg')), (size, size), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; r = cv2.resize(cv2.imread(str(CC / n / 'Rough.jpg'), 0), (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m = cv2.resize(cv2.imread(str(CC / n / 'nor_gl.jpg')), (size, size), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 127.5 - 1; return a, r, m / np.linalg.norm(m, axis=2, keepdims=True)
def add_n(a, b): r = np.dstack([a[..., :2] / a[..., 2:] + b[..., :2] / b[..., 2:], np.ones(a.shape[:2])]); return r / np.linalg.norm(r, axis=2, keepdims=True)
def flat(a, sig): return a / np.clip(gf(a, (sig, sig, 0), mode='wrap'), .02, 9) * a.mean((0, 1))

def _terrazzo(name, n, base, chips, seed, strips=0, dens=1.):
    """marble chips of three sizes in tinted cement, polished flat; brass strips on the 1.2 m grid"""
    g = rng(seed); col = np.ones((n, n, 3), np.float32) * hexc(base) * (1 + .035 * noise(n, 1.1, seed + 1, hi=60)[..., None]) * (1 + .03 * noise(n, .2, seed + 2)[..., None]); mask = np.zeros((n, n), np.float32); px = n / (2.4 if n > 1500 else 1.2) / 1000
    for k, (size, cover) in enumerate([(13., .42), (6.5, .5), (2.8, .55)]):
        cnt = int((n / (size * px)) ** 2 * .8 * dens); p = g.uniform(0, n, (cnt, 2)); d1, d2, i = cells(n, p); on = g.random(cnt) < cover; edge = (d2 - d1) / (size * px); w = np.clip((edge - .16 - .10 * noise(n, .9, seed + 5 + k, lo=20)) / .06, 0, 1) * on[i] * (1 - mask); c = np.array([hexc(x) for x in chips])[g.integers(0, len(chips), cnt)] * g.uniform(.82, 1.12, (cnt, 1))
        vein = 1 + .07 * noise(n, 1.4, seed + 9 + k, lo=12)[..., None]; col = col * (1 - w[..., None]) + c[i] * vein * w[..., None]; mask = np.maximum(mask, w)
    h = -.10 * (1 - mask) + .05 * noise(n, 1.6, seed + 20, lo=3, hi=80); metal = np.zeros((n, n), np.float32); ro = .20 + .05 * (1 - mask) + .035 * noise(n, 1.5, seed + 21, hi=40) + .02 * noise(n, .4, seed + 22)
    scr = np.zeros((n, n), np.uint8)                                                                                            # hairline wear
    for _ in range(260): a = g.uniform(0, np.pi * 2); l = g.uniform(20, 170); x, y = g.uniform(0, n, 2); cv2.line(scr, (int(x), int(y)), (int(x + l * np.cos(a)), int(y + l * np.sin(a))), int(g.uniform(40, 160)), 1, cv2.LINE_AA)
    ro = ro + scr / 255. * .16
    if strips:
        d = np.minimum(np.mgrid[:n] % (n // strips), (n // strips) - np.mgrid[:n] % (n // strips)).astype(np.float32); D = np.minimum(d[None], d[:, None]); w = np.clip(3.4 * px * 1. + .5 - D, 0, 1); br = hexc('b08a4e') * (1 + .10 * noise(n, .8, seed + 30)[..., None]); col = col * (1 - w[..., None]) + br * w[..., None]; metal = w; ro = ro * (1 - w) + (.30 + .05 * noise(n, .6, seed + 31)) * w; gap = np.clip(1.2 - abs(D - 3.4 * px - 1), 0, 1); col *= 1 - .35 * gap[..., None]; h = h - .5 * gap
    save(name, np.clip(col, 0, 1), normal(gf(h, .7, mode='wrap'), .8), np.clip(ro, .09, .8), metal)
def terrazzo(): _terrazzo('terrazzo', 2048, 'cbbfa6', ['efe8da', 'd9cbb0', '9c7f5c', '6f5c48', 'b7a78c', 'e6dcc6', '8a3f2a', '4a443c'], 11, strips=2)
def border(): _terrazzo('border', 1024, '3a2c24', ['6d4a34', '8f6a4a', '2a211c', 'a58a6c', '50352a', '1d1917', 'c9b596'], 31, dens=.9)
def rib():
    """corduroy concrete: 20 vertical ribs on 1.2 m, broken edges, cast texture from a scan"""
    n = 1024; a, r, m = scan('concrete_wall_006', n); a = flat(a, 90); lum = a.mean(2, keepdims=True); x = (np.arange(n) / n * 20) % 1; prof = np.clip((.5 - abs(x - .5)) * 2 / .32, 0, 1); prof = prof * prof * (3 - 2 * prof); h = np.tile(prof, (n, 1)); br = np.clip(noise(n, 1.0, 41, lo=6, hi=220) - 1.25, 0, 1.5); h = h * (1 - .55 * np.clip(br, 0, 1)); h = gf(h, (1.6, .8), mode='wrap')
    tint = hexc('d6c6a6'); col = lum / lum.mean() * tint * (1 + .05 * noise(n, 1.3, 42)[..., None]); col = col * (.62 + .38 * gf(h, 1.2, mode='wrap')[..., None] ** .8) * (1 + .05 * noise((n, n), 1.2, 44, ax=8, ay=.6)[..., None])
    save('rib', np.clip(col, 0, 1), add_n(normal(h * 15., 1.), m * np.array([.8, .8, 1])), np.clip(.80 + .06 * noise(n, 1., 43), .5, 1))
def concrete():
    n = 2048; a, r, m = scan('brushed_concrete', n); a = flat(a, 220); lum = a.mean(2, keepdims=True); col = lum / lum.mean() * hexc('a89c88'); col *= 1 + .04 * noise(n, 1.4, 51, hi=30)[..., None]; save('concrete', np.clip(col, 0, 1), m, np.clip(r * .9 + .12, .4, 1))
def ceiling():
    """sprayed acoustic plaster"""
    n = 1024; h = noise(n, .7, 61, lo=30, hi=260); h = np.tanh(h * .9); col = hexc('c9bda6') * (1 + .035 * h[..., None] + .03 * noise(n, 1.4, 62, hi=12)[..., None]); save('ceiling', np.clip(col, 0, 1), normal(gf(h, .9, mode='wrap') * 1.5, 1.), .93)
def paint():
    """semi-gloss wall paint with roller stipple"""
    n = 1024; h = noise(n, .5, 65, lo=60, hi=330); col = hexc('8d7a5c') * (1 + .02 * noise(n, 1.5, 66, hi=14)[..., None]); save('paint', np.clip(np.repeat(col, 1, 2), 0, 1), normal(gf(h, 1., mode='wrap') * .5, 1.), np.clip(.46 + .05 * noise(n, 1.4, 67, hi=20), .2, 1))
def walnut():
    """flat-cut veneer in 0.3 m leaves, grain along v"""
    n = 2048; g = rng(71); col = np.zeros((n, n, 3), np.float32); ht = np.zeros((n, n), np.float32); k = 4; w = n // k; dark, mid, lite = hexc('2f1c11'), hexc('5d3a22'), hexc('86593a')
    big = noise(n, 1.6, 72, hi=24, ax=1., ay=5.); fine = noise(n, .55, 73, lo=24, ax=.32, ay=22.); pores = noise(n, .1, 74, lo=60, ax=.5, ay=26.)
    for i in range(k):
        x = np.arange(w) / w - .5; s = -1 if i % 2 else 1; y = np.arange(n) / n; warp = np.roll(big, int(g.integers(n)), 0)[:, i*w:(i+1)*w]; arch = (x[None] * s * 3.4) ** 2 * 1.2 + .22 * np.sin(2 * np.pi * y)[:, None] * (1 - abs(x[None] * 2)) + .16 * warp; ring = np.sin(arch * 34) * .5 + .5; ring = ring ** 1.7
        t = np.clip(.34 + .30 * ring + .10 * fine[:, i*w:(i+1)*w], 0, 1)[..., None]; c = np.where(t < .5, dark + (mid - dark) * t * 2, mid + (lite - mid) * (t * 2 - 1)) * g.uniform(.90, 1.08); col[:, i*w:(i+1)*w] = c; d = np.minimum(np.arange(w), w - 1 - np.arange(w)); ht[:, i*w:(i+1)*w] -= np.clip(1.4 - d, 0, 1)[None] * 1.1; col[:, i*w:(i+1)*w] *= (1 - .45 * np.clip(1.6 - d, 0, 1))[None, :, None]
    po = np.clip(pores - 1.3, 0, 1); col *= (1 - .35 * po)[..., None]; ht -= po * .5; save('walnut', np.clip(col, 0, 1), normal(gf(ht, .6, mode='wrap'), .8), np.clip(.34 + .10 * po + .04 * noise(n, 1.5, 75, hi=30), .15, .9))
def basswood():
    n = 1024; fine = noise(n, .6, 81, lo=14, ax=.4, ay=20.); big = noise(n, 1.6, 82, hi=20, ax=1, ay=6); col = hexc('c9a877') * (1 + .045 * fine[..., None] + .05 * big[..., None]); save('basswood', np.clip(col, 0, 1), normal(gf(fine, .7, mode='wrap') * .25, 1.), .62)
def carpet():
    """Axminster: interlocking rounded lozenges, rust / ochre / chocolate. loops give it height"""
    n = 2048; y, x = np.mgrid[:n, :n] / n; P = 4; u, v = x * P, y * P; g = rng(91)
    def loz(u, v): a = abs((u % 1) - .5) * 2; b = abs((v % 1) - .5) * 2; return (a ** 1.55 + b ** 1.55) ** (1 / 1.55)
    r1 = loz(u, v); r2 = loz(u + .5, v + .5); pal = [hexc(c) for c in ('2c1a12', '7a3216', 'a9742c', 'c9b48a', '43291a')]; idx = np.zeros((n, n), int)
    idx[r1 < .90] = 1; idx[r1 < .72] = 4; idx[r1 < .56] = 2; idx[r1 < .36] = 1; idx[r1 < .17] = 3; m = r2 < .60; idx[m] = 4; idx[r2 < .46] = 1; idx[r2 < .26] = 2; idx[r2 < .12] = 0
    T = 256; ty, tx = (np.arange(n) * T // n), (np.arange(n) * T // n); q = idx[(np.arange(T) * n // T) + n // T // 2][:, (np.arange(T) * n // T) + n // T // 2]; flip = g.random((T, T)) < .035; q = np.where(flip, np.roll(q, 1, 1), q); col = np.array(pal)[q] * g.normal(1, .085, (T, T, 1)); col = col[ty][:, tx].astype(np.float32)          # knot by knot
    c = n / T; cy, cx = (np.arange(n) % c) / c - .5, (np.arange(n) % c) / c - .5; dome = np.clip(1 - (cy[:, None] ** 2 + cx[None] ** 2) * 3.1, 0, 1); fuzz = noise(n, .35, 92, lo=90); h = dome + .22 * fuzz
    col *= (.52 + .56 * np.clip(h, 0, 1.2))[..., None]; col *= (1 + .05 * noise(n, 1.5, 93, hi=14))[..., None]; save('carpet', np.clip(col, 0, 1), normal(gf(h, .9, mode='wrap') * 2.2, 1.), .95)
def shag():
    """burnt orange rug of the sunken lounge"""
    n = 1024; a = noise(n, .4, 101, lo=22, hi=160); b = noise(n, .6, 102, lo=12, hi=90, ax=1.7, ay=.7); h = np.tanh(a * .7 + b * .6); col = hexc('8e3d17') * (.80 + .34 * (h * .5 + .5))[..., None] * (1 + .05 * noise(n, 1.4, 103, hi=10)[..., None]); col[..., 1] *= 1 + .06 * noise(n, .9, 104, lo=8, hi=120); save('shag', np.clip(col, 0, 1), normal(gf(h, 1.1, mode='wrap') * 3.4, 1.), .97)
def velour():
    n = 1024; h = noise(n, .5, 111, lo=40, hi=400); nap = noise(n, 1.5, 112, hi=26); col = hexc('5b3220') * (1 + .10 * np.tanh(nap)[..., None] + .05 * h[..., None]); save('velour', np.clip(col, 0, 1), normal(gf(h, 1., mode='wrap') * .7, 1.), np.clip(.80 - .06 * np.tanh(nap), 0, 1))
def vinyl():
    """grasscloth wall covering: horizontal threads, 0.6 m drops"""
    n = 1024; g = rng(121); th = noise(n, .35, 122, lo=20, ax=14., ay=.35); fi = noise(n, .3, 123, lo=60, ax=2.5, ay=.8); h = th * .8 + .3 * fi; col = hexc('a88f63') * (1 + .085 * th[..., None] + .04 * fi[..., None]) * (1 + .035 * noise(n, 1.5, 124, hi=10)[..., None]); x = np.arange(n) % (n // 2); d = np.minimum(x, n // 2 - x); col *= (1 - .30 * np.clip(1.5 - d, 0, 1))[None, :, None]; h = h - 1.6 * np.clip(1.5 - d, 0, 1)[None]; save('vinyl', np.clip(col, 0, 1), normal(gf(h, .7, mode='wrap') * .9, 1.), .84)
def brass():
    n = 512; br = noise(n, .4, 131, lo=20, ax=.2, ay=18.); sm = noise(n, 1.5, 132, hi=18); col = hexc('a67f43') * (1 + .04 * br[..., None]) * (1 - .10 * np.clip(sm, 0, 2)[..., None]); save('brass', np.clip(col, 0, 1), normal(br * .12, 1.), np.clip(.31 + .05 * br + .08 * np.clip(sm, -1, 2), .12, .8), 1.)
def steel():
    """painted steel of the roof frame"""
    n = 512; h = noise(n, .9, 141, lo=8, hi=120); ch = np.clip(noise(n, 1.1, 142, lo=5) - 1.7, 0, .6) / .6; col = hexc('2d2b28') * (1 + .06 * h[..., None]); col = col * (1 - ch[..., None]) + hexc('6a4a34') * ch[..., None]; save('steel', np.clip(col, 0, 1), normal(h * .35 - ch * 1.5, 1.), np.clip(.46 + .05 * h + .3 * ch, 0, 1))
def gravel():
    n = 1024; a, r, m = scan('gravel_stones', n); save('gravel', np.clip(a * np.array([.62, .50, .40]), 0, 1), m, np.clip(r, .5, 1))
def leaf():
    """atlas, not tiling: left half a rubber-plant leaf, right half a pothos leaf. v runs stem -> tip"""
    n = 512; y, x = np.mgrid[:n, :n] / n; u = (x * 2) % 1; s = u - .5; v = 1 - y; kind = x >= .5; vein = np.zeros((n, n), np.float32)
    for side in (-1, 1): t = (v - abs(s) * .62) * 13; vein = np.maximum(vein, np.where(np.sign(s) == side, np.exp(-(((t + (.5 if side > 0 else 0)) % 1 - .5) / .07) ** 2), 0) * (abs(s) > .02))
    mid = np.exp(-(s / .014) ** 2); no = noise(n, 1.3, 151); a, b = hexc('24401c'), hexc('4d6a26'); t = np.clip(.45 + .22 * no, 0, 1)[..., None]; c1 = a * (1 - t) + hexc('35551f') * t; c2 = b * (1 - t) + hexc('7a8a3a') * t; col = np.where(kind[..., None], c2, c1); col = col * (1 - .22 * vein[..., None]) + hexc('9aa35a') * (.10 * vein + .55 * mid)[..., None]; dust = np.clip(.10 + .05 * no, 0, 1)[..., None]; col = col * (1 - dust) + hexc('8f8468') * dust
    save('leaf', np.clip(col, 0, 1), normal(gf(-vein * 1.2 - mid * 3 + .15 * no, 1.2), 1.), np.where(kind, .48, .33).astype(np.float32))
ALL = [terrazzo, border, rib, concrete, ceiling, paint, walnut, basswood, carpet, shag, velour, vinyl, brass, steel, gravel, leaf]
if __name__ == '__main__':
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
    names = [f.__name__ for f in ALL]; T = [cv2.resize(cv2.imread(str(OUT / f'{n}_color.jpg')), (460, 460), interpolation=cv2.INTER_AREA) for n in names]
    for t, n in zip(T, names): cv2.putText(t, n, (8, 24), 0, .7, (255, 255, 255), 2)
    cv2.imwrite(str(ROOT / 'edit/tex.jpg'), np.vstack([np.hstack(T[i:i+6] + [T[0] * 0] * (6 - len(T[i:i+6]))) for i in range(0, len(T), 6)]))
