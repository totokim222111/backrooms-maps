"""python tex.py [name ...]   tiling PBR sets of The Fifth Corner -> tex/<name>_{color,normal,orm}.  All computed, nothing scanned.  orm = (1, roughness, metallic)"""
import sys, json, pathlib, numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf
ROOT = pathlib.Path(__file__).resolve().parent; OUT = ROOT / 'tex'; [(ROOT / d).mkdir(exist_ok=True) for d in ('tex', 'data', 'edit')]
TILE = dict(wallpaper=1.5, carpet=1.5, ctile=1.2, drywall=1.2, pine=.6, ply=1.2, steel=.6)     # metres covered by one repeat
def rng(s): return np.random.default_rng(s)
def noise(n, beta, seed, lo=0, hi=1e9, ax=1., ay=1.):
    """tileable power-law noise, unit variance. lo/hi cut in cycles per tile; ax, ay stretch"""
    m = n if np.ndim(n) else (n, n); g = rng(seed); f = np.fft.fft2(g.standard_normal(m)); fy = np.fft.fftfreq(m[0])[:, None] * m[0] * ay; fx = np.fft.fftfreq(m[1])[None] * m[1] * ax; k = np.hypot(fx, fy); k[0, 0] = 1
    a = k ** -beta * (k >= lo) * (k <= hi); a[0, 0] = 0; r = np.fft.ifft2(f * a).real; return (r / r.std()).astype(np.float32)
def normal(h, strength):
    """h in pixels of height -> OpenGL tangent normal (v up)"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * strength; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2 * strength; n = np.dstack([-gx, -gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def hexc(s): return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255
def save(name, col, nrm, rough, metal=0., q=94):
    """col sRGB 0..1"""
    h, w = col.shape[:2]; full = lambda a: np.broadcast_to(np.asarray(a, np.float32), (h, w)); u = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f'{name}_color.jpg'), u(col[..., ::-1]), [1, q]); cv2.imwrite(str(OUT / f'{name}_normal.png'), u((nrm * .5 + .5)[..., ::-1])); cv2.imwrite(str(OUT / f'{name}_orm.jpg'), u(np.dstack([full(metal), full(rough), np.ones((h, w), np.float32)])), [1, q]); print(name, col.shape, 'mean', col.mean((0, 1)).round(3), 'rough', round(float(np.mean(rough)), 3), flush=True)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def wallpaper():
    """aged yellow paper: paired hairlines every 15 cm, a small pointed leaf between them, seams every 75 cm"""
    n = 2048; y, x = np.mgrid[:n, :n].astype(np.float32) / n * 1.5; P = .15; u = (x % P) / P - .5                                     # metres
    line = np.maximum(1 - sst(.0007, .0016, abs(abs(u) * P - .0675)), .7 * (1 - sst(.0004, .0011, abs(abs(u) * P - .0625)))); row = np.floor(y / P + .5 * (np.floor(x / P) % 2)); v = ((y / P + .5 * (np.floor(x / P) % 2)) % 1) - .5
    def leaf(u, v, w, h): t = np.clip(v / h, -1, 1); r = w * (1 - t * t) ** 1.0 * (1 - .35 * t); return np.where(abs(v) < h * .985, (abs(u) - r) * P, 1.)
    d = np.minimum.reduce([leaf(u, v, .105, .27), leaf((u * .80 + (v + .10) * .60), (v + .10) * .80 - u * .60, .055, .17), leaf((u * .80 - (v + .10) * .60), (v + .10) * .80 + u * .60, .055, .17)]); vein = 1 - sst(.0004, .0012, abs(u) * P); mot = (1 - sst(-.0006, .0008, d)) * (1 - .75 * vein * (v > -.22) * (v < .22)); dot = 1 - sst(.0021, .0030, np.hypot(u * P, (abs(v) - .5) * P)); ink = np.clip(np.maximum.reduce([line, mot * .9, dot]), 0, 1)
    wear = np.clip(.78 + .16 * noise(n, 1.0, 3, lo=3, hi=200) + .10 * noise(n, .3, 4, lo=80), .25, 1); ink = ink * wear; base, prt = hexc('cdb672'), hexc('b39a52'); col = base * (1 - ink[..., None]) + prt * ink[..., None]; fib = noise(n, .55, 5, lo=60, ax=1., ay=.35); mott = noise(n, 1.5, 6, hi=10); col = col * (1 + .016 * fib + .010 * mott)[..., None]
    sx = np.minimum(x % .75, .75 - x % .75); seam = 1 - sst(.0003, .0012, sx); col *= (1 - .22 * seam * np.clip(.7 + .5 * noise((n, n), .8, 7, lo=2, hi=40, ax=8, ay=1), .15, 1))[..., None]; lift = np.exp(-(sx / .006) ** 2) * np.clip(noise(n, 1.2, 8, lo=2, hi=20), 0, 2) * .5
    h = .30 * fib + .55 * ink + noise(n, 1.25, 9, lo=8, hi=160) * .55 + lift * 1.6 - seam * .9; save('wallpaper', np.clip(col, 0, 1), normal(gf(h, .8, mode='wrap'), .55), np.clip(.60 - .10 * ink + .03 * fib + .03 * noise(n, 1.3, 10, hi=30), .35, .9))
def carpet():
    """low loop pile, damp beige, trodden flat in places"""
    n = 2048; T = 330; g = rng(21); p = (np.stack(np.meshgrid(np.arange(T), np.arange(T)), -1).reshape(-1, 2) + .5 + g.uniform(-.34, .34, (T * T, 2))) * n / T; Q = np.concatenate([p + np.array([a, b]) * n for a in (-1, 0, 1) for b in (-1, 0, 1)]); I = np.tile(np.arange(len(p)), 9); k = np.all((Q > -30) & (Q < n + 30), 1); t = cKDTree(Q[k]); yy, xx = np.mgrid[:n, :n]; d, i = t.query(np.c_[xx.ravel(), yy.ravel()], k=1, workers=-1); r = n / T * .62; dome = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)).reshape(n, n).astype(np.float32); i = I[k][i].reshape(n, n)
    tone = g.choice([0, 1, 2, 3], len(p), p=[.46, .30, .16, .08]); pal = np.array([hexc(c) for c in ('9c8656', '8c7548', 'ab9563', '6f5c38')]); c = pal[tone] * g.normal(1, .07, (len(p), 1)); col = c[i].astype(np.float32); flat_ = sst(-.6, 1.8, noise(n, .9, 22, lo=3, hi=40)); twist = noise(n, .2, 23, lo=200); h = dome * (1 - .35 * flat_) + .10 * twist; col *= (.50 + .58 * np.clip(h, 0, 1.1))[..., None]; col *= (1 + .030 * noise(n, .9, 24, lo=3, hi=60) - .02 * flat_)[..., None]; lint = np.clip(noise(n, .1, 25, lo=250) - 3.1, 0, 1); col += lint[..., None] * .25
    save('carpet', np.clip(col, 0, 1), normal(gf(h, .8, mode='wrap') * 2.0, 1.), np.clip(.94 - .05 * flat_, .6, 1))
def ctile():
    """mineral fibre: pinholes and short worm marks"""
    n = 1024; g = rng(31); m = np.zeros((n * 3, n * 3), np.uint8); s = 2
    for _ in range(3000): a = g.uniform(0, np.pi); l = g.exponential(7) + 1.5; x, y = g.uniform(0, n, 2); b = a + g.normal(0, .5); q = [(x, y), (x + l * np.cos(a), y + l * np.sin(a)), (x + l * np.cos(a) + l * .7 * np.cos(b), y + l * np.sin(a) + l * .7 * np.sin(b))]; [cv2.polylines(m, [np.int32((np.array(q) + np.array([dx, dy]) * n) * 8)], False, 255, int(g.integers(1, 4)), cv2.LINE_AA, 3) for dx in range(3) for dy in range(3)]
    for _ in range(7000): x, y = g.uniform(0, n, 2); r = g.uniform(.6, 1.5); [cv2.circle(m, (int((x + dx * n) * 8), int((y + dy * n) * 8)), int(r * 8), 255, -1, cv2.LINE_AA, 3) for dx in range(3) for dy in range(3)]
    k = m[n:2*n, n:2*n].astype(np.float32) / 255; f = noise(n, .5, 32, lo=40); col = hexc('d9cfb2') * (1 + .014 * f + .020 * noise(n, 1.5, 33, hi=8))[..., None] * (1 - .30 * gf(k, .6, mode='wrap'))[..., None]; save('ctile', np.clip(col, 0, 1), normal(gf(-k * 2.2 + .25 * f, .7, mode='wrap'), 1.), .92)
def drywall():
    """the brown back of plasterboard"""
    n = 1024; f = noise(n, .5, 41, lo=30, ax=1, ay=.3); col = hexc('a08f74') * (1 + .035 * f + .04 * noise(n, 1.5, 42, hi=14))[..., None]; y = np.arange(n) / n * 1.2; ln = np.exp(-((y[:, None] - .60) / .0012) ** 2) * .0; save('drywall', np.clip(col, 0, 1), normal(gf(f, .8, mode='wrap') * .4, 1.), .88)
def pine():
    """sawn softwood, grain along v"""
    n = 1024; x = np.arange(n) / n; w = noise(n, 1.6, 51, hi=8, ax=1, ay=5); r = np.sin((x[None] * 13 + w * .55) * 2 * np.pi) * .5 + .5; r = r ** 2.2; fine = noise(n, .5, 52, lo=20, ax=.35, ay=18.); t = np.clip(.30 + .42 * r + .10 * fine, 0, 1)[..., None]; col = hexc('d3b27c') * (1 - t) + hexc('a97f47') * t; saw = noise(n, .3, 53, lo=60, ax=6., ay=1.); col *= (1 + .03 * saw)[..., None]; save('pine', np.clip(col, 0, 1), normal(gf(-r * .6 + fine * .25 + saw * .3, .7, mode='wrap'), .8), .70)
def ply():
    """flake board, for the undersides nobody was meant to see"""
    n = 1024; g = rng(61); col = np.tile(hexc('a98a5a'), (n, n, 1)).astype(np.float32); h = np.zeros((n, n), np.float32)
    for k in range(2600):
        x, y = g.uniform(0, n, 2); a = g.normal(0, .7); L, W = g.uniform(40, 105), g.uniform(10, 26); c = cv2.boxPoints(((0, 0), (L, W), np.degrees(a))); tone = hexc(('c2a470', 'a98852', '8f6f40', 'cdb384')[g.integers(4)]) * g.uniform(.86, 1.1); e = float(g.uniform(0, 1.6))
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                q = (c + [x + dx, y + dy]); lo, hi = np.floor(q.min(0)).astype(int) - 1, np.ceil(q.max(0)).astype(int) + 2
                if (hi < 0).any() or (lo >= n).any(): continue
                cv2.fillConvexPoly(col, np.int32(q * 8), tuple(float(v) for v in tone), cv2.LINE_AA, 3); cv2.fillConvexPoly(h, np.int32(q * 8), e, cv2.LINE_AA, 3)
    col *= (1 + .05 * noise(n, .6, 62, lo=20))[..., None]; save('ply', np.clip(col, 0, 1), normal(gf(h, .9, mode='wrap'), .8), .80)
def steel():
    """galvanised sheet: spangle"""
    n = 512; g = rng(71); p = g.uniform(0, n, (700, 2)); Q = np.concatenate([p + np.array([a, b]) * n for a in (-1, 0, 1) for b in (-1, 0, 1)]); yy, xx = np.mgrid[:n, :n]; d, i = cKDTree(Q).query(np.c_[xx.ravel(), yy.ravel()]); t = g.uniform(0, 1, 700)[i % 700].reshape(n, n).astype(np.float32); col = np.ones(3, np.float32) * (.56 + .13 * t + .02 * noise(n, 1., 72))[..., None]; save('steel', np.clip(col, 0, 1), normal(gf(t, 1.2, mode='wrap') * .5, 1.), np.clip(.34 + .12 * t + .05 * noise(n, 1.4, 73), .2, .7), .9)
def lens():
    """prismatic diffuser of a 0.56 x 1.16 m troffer, two tubes behind it. linear light, 1 = mean"""
    w, h = 512, 1024; y, x = np.mgrid[:h, :w]; u, v = (x + .5) / w * .56, (y + .5) / h * 1.16; b = sum(np.exp(-((u - c) / .060) ** 2) for c in (.15, .41)); end = sst(.0, .10, v) * sst(.0, .10, 1.16 - v); pr = (abs(((u + v) / .0095) % 1 - .5) + abs(((u - v) / .0095) % 1 - .5)); L = (.50 + .62 * b * (.35 + .65 * end)) * (.90 + .20 * pr); ed = np.minimum(np.minimum(u, .56 - u), np.minimum(v, 1.16 - v)); L *= .72 + .28 * sst(0, .03, ed); L /= L.mean(); cv2.imwrite(str(OUT / 'lens_color.png'), np.clip(L / 2. * 255, 0, 255).astype(np.uint8)); print('lens max', L.max())
def signs():
    """enamel plates 1..5 and a clock face -> tex/signs_*, data/signs.json (u0, v0, u1, v1)"""
    from PIL import Image, ImageDraw, ImageFont
    S = 2048; A = Image.new('RGB', (S, S), (212, 203, 176)); D_ = ImageDraw.Draw(A); R = {}; q = 682; cr, bk = (221, 212, 184), (30, 26, 22); F = ImageFont.truetype('C:/Windows/Fonts/ARIALNB.TTF', 560)
    for k in range(5):
        x, y = (k % 3) * q, (k // 3) * q; D_.rectangle((x, y, x + q - 1, y + q - 1), fill=cr); D_.rectangle((x + 34, y + 34, x + q - 35, y + q - 35), outline=bk, width=9); D_.text((x + q / 2, y + q / 2), str(k + 1), font=F, fill=bk, anchor='mm')
        for a in (62, q - 62):
            for b in (62, q - 62): D_.ellipse((x + a - 13, y + b - 13, x + a + 13, y + b + 13), fill=(126, 118, 100)); D_.line((x + a - 9, y + b - 6, x + a + 9, y + b + 6), fill=(60, 54, 46), width=4)
        e = 2; R[str(k + 1)] = [(x + e) / S, 1 - (y + q - e) / S, (x + q - e) / S, 1 - (y + e) / S]
    x, y, c = 2 * q, q, q / 2; D_.rectangle((x, y, x + q - 1, y + q - 1), fill=(236, 232, 218))
    for m in range(60):
        a = m * np.pi / 30; r0, r1 = (c * .80, c * .93) if m % 5 == 0 else (c * .88, c * .93); D_.line((x + c + r0 * np.sin(a), y + c - r0 * np.cos(a), x + c + r1 * np.sin(a), y + c - r1 * np.cos(a)), fill=bk, width=13 if m % 5 == 0 else 5)
    G = ImageFont.truetype('C:/Windows/Fonts/ARIALN.TTF', 92); [D_.text((x + c + c * .64 * np.sin(k * np.pi / 6), y + c - c * .64 * np.cos(k * np.pi / 6)), str(k), font=G, fill=bk, anchor='mm') for k in range(1, 13)]; R['clock'] = [(x + 2) / S, 1 - (y + q - 2) / S, (x + q - 2) / S, 1 - (y + 2) / S]
    col = np.asarray(A).astype(np.float32) / 255; gr = noise(S, 1.2, 81, lo=3); chip = np.clip(noise(S, .9, 82, lo=10, hi=300) - 2.5, 0, 1); col = col * (1 + .012 * gr)[..., None] * (1 - .45 * chip[..., None] * np.array([.55, .8, 1.])); save('signs', np.clip(col, 0, 1), normal(gf(-chip * 1.5, 1.2), 1.), np.clip(.30 + .04 * gr + .4 * chip, .1, 1)); json.dump(R, open(ROOT / 'data/signs.json', 'w'))
if __name__ == '__main__':
    for n in (sys.argv[1:] or ('wallpaper', 'carpet', 'ctile', 'drywall', 'pine', 'ply', 'steel', 'lens', 'signs')): globals()[n]()
    L = [cv2.resize(cv2.imread(str(OUT / f'{n}_color.{"png" if n == "lens" else "jpg"}')), (620, 620), interpolation=cv2.INTER_AREA) for n in ('wallpaper', 'carpet', 'ctile', 'pine', 'ply', 'signs')]; z = cv2.imread(str(OUT / 'wallpaper_color.jpg'))[:620, :620]; k = cv2.imread(str(OUT / 'carpet_color.jpg'))[:620, :620]; cv2.imwrite(str(ROOT / 'edit/tex.jpg'), np.vstack([np.hstack(L[:4]), np.hstack(L[4:] + [z, k])]), [1, 90])
