"""python tiles.py [stains]    generated pictures art/<name>.png become tiling surfaces tex/<name>_real.png and tex/<name>_nrm.png; "stains" makes tex/grunge.png, which light.py and surfaces.py need. It needs no picture.
wall, carpet and ceil are made by maps/the-hum/source/tex.py, the prompts of all seven are in pictures.json"""
import sys, pathlib, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
R = pathlib.Path(__file__).resolve().parent; A, T = R / 'art', R / 'tex'; N = 2048; T.mkdir(exist_ok=True)
rd = lambda k: cv2.resize(cv2.imread(str(A / f'{k}.png')).astype(np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA)
lum = lambda a: a @ np.array([.0722, .7152, .2126], np.float32)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(n, a, q=None): cv2.imwrite(str(T / f'{n}.png'), (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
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
def noise(n, beta, seed, lo=0, hi=1e9, ax=1., ay=1.):
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None] * n * ay, np.fft.fftfreq(n)[None] * n * ax); k[0, 0] = 1; a = k ** -beta * (k >= lo) * (k <= hi); a[0, 0] = 0; r = np.fft.ifft2(f * a).real; return (r / r.std()).astype(np.float32)
def grunge():
    """four fields that many shaders share: clouds, dry brush (along u), paper tooth, speckle"""
    n = 1024; c = noise(n, 1.35, 1, 2, 200); b = noise(n, .75, 2, 3, 400, ax=.10, ay=1.); b = b + .6 * noise(n, .5, 3, 10, 500, ax=.05, ay=1.); t = noise(n, .55, 4, 90, 420) + .35 * noise(n, 1., 5, 20, 120); s = noise(n, .2, 6, 60); f = lambda a: np.clip(a / a.std() * .17 + .5, 0, 1); save('grunge', np.dstack([f(t), f(b), f(c), f(s)]))
def go(k, out, s, k1, amp, r, seed): a = tile(flat(rd(k), s, k1), seed=seed); g = lum(a); h = gf(g - gf(g, r, mode='wrap'), .8, mode='wrap') * amp; save(out + '_real', a); save(out + '_nrm', np.dstack([normal(h, 1.), np.full_like(g, .6)]))
if __name__ == '__main__':
    grunge()
    if 'stains' not in sys.argv: [go(*q) for q in (('wallb_real', 'wallb', 200, .85, 24, 8, 2), ('white_real', 'white', 200, .8, 40, 10, 3), ('tile_real', 'tile', 400, .3, 16, 8, 4), ('fabric_real', 'fabric', 200, .8, 40, 6, 5))]
