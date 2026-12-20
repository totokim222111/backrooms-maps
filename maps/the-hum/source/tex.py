"""python tex.py      the pictures become tiling materials -> tex/<name>_{real,paint,nrm}.png and tex/grunge.png
The photo and the painting of one surface are first laid over the same drawing, then made to tile with the same cuts, so that a ripple can pass from one to the other and nothing jumps."""
import pathlib, sys, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
from motif import sheet
ROOT = pathlib.Path(__file__).resolve().parent; A, T = ROOT / 'art', ROOT / 'tex'; N = 2048
rd = lambda k: cv2.resize(cv2.imread(str(A / f'{k}.png')).astype(np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA if 'ceil' not in k else cv2.INTER_CUBIC)
lum = lambda a: a @ np.array([.0722, .7152, .2126], np.float32)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(n, a, q=None): cv2.imwrite(str(T / f'{n}.png'), (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def onto(img, ink):
    """move the picture so that its motifs lie on the drawn sheet"""
    g = lum(img); d = gf(g, 24) - gf(g, 2.0); d = np.clip(d / np.percentile(d, 97), 0, 1); t = gf(ink, 2.0); f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = f.calc((np.clip(t, 0, 1) * 255).astype(np.uint8), (d * 255).astype(np.uint8), None); m = gf(t, 10)[..., None] + 1e-3; fl = np.dstack([gf(fl[..., c] * m[..., 0], 40) for c in (0, 1)]) / gf(m[..., 0], 40)[..., None]
    y, x = np.mgrid[:N, :N].astype(np.float32); out = cv2.remap(img, x + fl[..., 0].astype(np.float32), y + fl[..., 1].astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); print('  moved by', np.abs(fl).max((0, 1)).round(1), 'pixels at most'); return out
def flat(a, s=220, k=.8):
    """take the slow drift of brightness out, keep the stains"""
    b = np.dstack([gf(a[..., c], s, mode='reflect') for c in range(3)]); return np.clip(a * (1 - k + k * b.mean((0, 1)) / np.maximum(b, 1e-3)), 0, 1)
def tile(a, half=False, w=150, seed=0):
    """cross fade with a copy that is continuous over the border. half: the pattern repeats after half a sheet, so the copy is the sheet moved by one repeat"""
    y, x = np.mgrid[:N, :N].astype(np.float32); g = np.random.default_rng(seed); n = gf(g.standard_normal((N, N)), 14, mode='wrap'); n = n / n.std() * 22
    def axis(a, ax):
        c = x if ax else y; e = np.minimum(c, N - 1 - c) + n; k = sst(6, w, e)[..., None]; b = np.roll(a, N // 2, ax); return a * k + b * (1 - k)
    return axis(axis(a, 1), 0)
def normal(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * s; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * .5 * s; n = np.dstack([np.ones_like(h), -gy, -gx]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5                                  # stored b g r = z y x, v up
def wall():
    ink, _ = sheet(N); R, P = onto(flat(rd('wall_real')), ink), onto(flat(rd('wall_paint'), 160, .9), ink); R, P = tile(R), tile(P); g = lum(R); fine = g - gf(g, 6, mode='wrap'); h = gf(fine, .7, mode='wrap') * 26 + gf(ink, 1.2, mode='wrap') * .9; save('wall_real', R); save('wall_paint', P); n = normal(h, 1.); n = np.dstack([n, np.clip(.60 - .16 * ink + fine * 1.2, .3, .9)]); save('wall_nrm', n)
def carpet():
    R, P = flat(rd('carpet_real'), 300, .6), flat(rd('carpet_paint'), 300, .5); R, P = tile(R, seed=1), tile(P, seed=1); g = lum(R); h = gf(g - gf(g, 9, mode='wrap'), .7, mode='wrap') * 60; save('carpet_real', R); save('carpet_paint', P); save('carpet_nrm', np.dstack([normal(h, 1.), np.clip(.93 - .1 * sst(.16, .10, gf(g, 12, mode='wrap')), 0, 1)]))
def ceil():
    R, P = (cv2.resize(rd(k), (1024, 1024), interpolation=cv2.INTER_AREA) for k in ('ceil_real', 'ceil_paint')); g = lum(R); h = gf(g - gf(g, 12), .6) * 22; save('ceil_real', R); save('ceil_paint', P); save('ceil_nrm', np.dstack([normal(h, 1.), np.full_like(g, .92)]))
def noise(n, beta, seed, lo=0, hi=1e9, ax=1., ay=1.):
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None] * n * ay, np.fft.fftfreq(n)[None] * n * ax); k[0, 0] = 1; a = k ** -beta * (k >= lo) * (k <= hi); a[0, 0] = 0; r = np.fft.ifft2(f * a).real; return (r / r.std()).astype(np.float32)
def grunge():
    """four fields that many shaders share: clouds, dry brush (along u), paper tooth, speckle"""
    n = 1024; c = noise(n, 1.35, 1, 2, 200); b = noise(n, .75, 2, 3, 400, ax=.10, ay=1.); b = b + .6 * noise(n, .5, 3, 10, 500, ax=.05, ay=1.); t = noise(n, .55, 4, 90, 420) + .35 * noise(n, 1., 5, 20, 120); s = noise(n, .2, 6, 60); f = lambda a: np.clip(a / a.std() * .17 + .5, 0, 1); save('grunge', np.dstack([f(t), f(b), f(c), f(s)]))
if __name__ == '__main__': [(print(f.__name__), f()) for f in (wall, carpet, ceil, grunge) if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]]
