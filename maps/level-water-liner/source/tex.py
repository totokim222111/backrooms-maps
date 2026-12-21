"""python tex.py    pictures -> seamless layers: tex/color.bin (srgb, a = roughness) tex/normal.bin (xy, height, cavity)"""
import numpy as np, json, sys; from PIL import Image, ImageDraw; from scipy import ndimage as ni
S = 2048; L = 'wallpaper paint teak walnut carpet pile tile deck fine cloth board'.split()
import os; load = lambda n: np.asarray(Image.open(f'tex/src/{n}.png' if os.path.exists(f'tex/src/{n}.png') else '../coldshelf/tex/src/cabinet.png').convert('RGB'), np.float32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def big(a, n=S): return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32), 'F').resize((n, n), Image.LANCZOS)) for k in range(a.shape[2])], -1)
def flat(a, s=220, k=.85):
    """take out slow shading, keep the stains by half"""
    m = ni.gaussian_filter(a, (s, s, 0), mode='reflect'); return a * ((1 - k) + k * a.mean((0, 1)) / np.maximum(m, .02))
def seamless(a, w=.16):
    """fold the edges over each other along a wandering cut"""
    n = a.shape[0]; b = int(n * w); m = n - b; rng = np.random.default_rng(n); out = a
    for ax in (0, 1):
        out = np.swapaxes(out, 0, ax); h = out.shape[1]; q = np.arange(h); cut = .5 + .28 * sum(np.sin(2 * np.pi * (f * q / h) + rng.uniform(0, 6.28)) / f ** .7 for f in (1, 2, 3, 5, 8, 13)) / 2.2; t = np.clip((np.linspace(0, 1, b)[:, None] - cut[None]) / .10 + .5, 0, 1)[..., None]; t = t * t * (3 - 2 * t); r = out[:m].copy(); r[:b] = out[:b] * t + out[m:m + b] * (1 - t); out = np.swapaxes(r, 0, ax)
    return out
def period(a):
    g = a.mean(2); g = g - ni.gaussian_filter(g, 60); F = np.abs(np.fft.fft2(g)) ** 2; c = np.fft.ifft2(F).real; c /= c[0, 0]; o = []
    for p in (c[0, :], c[:, 0]): q = ni.gaussian_filter1d(p, 2); k = [i for i in range(120, 1000) if q[i] == q[max(i - 40, 0):i + 41].max()]; o.append(max(k, key=lambda i: q[i] - .00005 * i))
    return o
def normal(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; n = np.stack([-gx, gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def relief(a, fine=2., wide=26, inv=False):
    g = a @ np.array([.3, .59, .11], np.float32); h = .6 * (ni.gaussian_filter(g, .7, mode='wrap') - ni.gaussian_filter(g, wide, mode='wrap')) + .4 * (ni.gaussian_filter(g, 3, mode='wrap') - ni.gaussian_filter(g, wide * 3, mode='wrap')); h = h / (h.std() + 1e-6); return -h if inv else h

P = dict(wallpaper=(1.1, .62, .10), paint=(.9, .30, .14), teak=(2.0, .42, .16), walnut=(.5, .20, .05), carpet=(2.4, .90, .05), pile=(3.2, .94, .05), fine=(.35, .5, .20), cloth=(2.6, .9, .05), board=(.8, .48, .08), tile=(1.6, .16, .1), deck=(1.4, .2, .1))      # bump, roughness, how much it follows the picture
def tiles(n):
    """small pool tiles 5 cm (24 across 1.2 m), or deck tiles 10 cm (16 across 1.6 m) with a dark one now and then"""
    r = np.random.default_rng(4 if n == 'tile' else 6); k = 24 if n == 'tile' else 16; y, x = np.mgrid[0:S, 0:S] / S * k; w = ni.gaussian_filter(r.normal(size=(S, S)), 14, mode='wrap'); w /= w.std(); x, y = x + .004 * w, y + .004 * np.roll(w, 700, 0); ix, iy = np.floor(x).astype(int) % k, np.floor(y).astype(int) % k; fx, fy = x % 1, y % 1; e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); g = .045 if n == 'tile' else .030; t = np.clip((e - g) / .035, 0, 1); t = t * t * (3 - 2 * t); v = r.normal(size=(k, k))[iy, ix]; v2 = r.random((k, k))[iy, ix]
    c = np.array([.46, .74, .70]) if n == 'tile' else np.array([.80, .72, .58]); a = c * (1 + .10 * v[..., None]) * (1 + .03 * w[..., None]); d = ni.gaussian_filter(r.normal(size=(S, S)), 40, mode='wrap'); d /= d.std(); a = a * (1 - .10 * np.clip(d, 0, 3)[..., None] * np.array([.6, .8, 1.]))
    if n == 'deck': m = ((ix + iy) % 8 == 0) & ((ix - iy) % 8 == 0) | ((ix % 8 == 4) & (iy % 8 == 4)); a = np.where(m[..., None], np.array([.13, .16, .24]) * (1 + .1 * v[..., None]), a)
    else: a = np.where((v2 > .93)[..., None], a * [.62, .82, .9], a)
    gr = np.array([.30, .29, .25]) * (1 + .12 * ni.gaussian_filter(r.normal(size=(S, S)), 3, mode='wrap')[..., None] * 6); a = a * t[..., None] + gr * (1 - t[..., None]); hh = t * 1.0 + .06 * v * t + .05 * w; ro = .10 + .62 * (1 - t) + .05 * np.clip(d, -1, 2); return np.clip(a, .01, 1).astype(np.float32), hh.astype(np.float32), ro
def layer(n):
    b, r, k = P[n]
    if n in ('tile', 'deck'): a, h, ro = tiles(n); a = lin(a); N = normal(ni.gaussian_filter(h, 1.2, mode='wrap'), b * 1.6)
    else:
        if n == 'cloth': a = load('pile'); g = a.mean(2, keepdims=True); a = np.clip(g / g.mean() * .80, 0, 1) * np.ones(3, np.float32)
        elif n == 'board': r_ = np.random.default_rng(9); g = sum(ni.gaussian_filter(r_.normal(size=(S, S)), q, mode='wrap') * q * z for q, z in ((1.2, 1.), (5, .6), (30, .6), (90, .8))); g /= g.std(); a = np.clip(.80 + .035 * g, 0, 1)[..., None] * np.ones(3, np.float32)
        elif n == 'fine':
            r_ = np.random.default_rng(1); g = ni.gaussian_filter(r_.normal(size=(S, S)), 1.2, mode='wrap'); g = g / g.std() * .5 + ni.gaussian_filter(r_.normal(size=(S, S)), 60, mode='wrap') * 60; im = Image.new('F', (S, S), 0); d = ImageDraw.Draw(im)
            for _ in range(900): x, y = r_.uniform(0, S, 2); t = r_.uniform(0, 3.14); l = r_.uniform(30, 420); d.line([x, y, x + l * np.cos(t), y + l * np.sin(t)], fill=float(r_.uniform(.4, 2.)), width=1)
            g = g * .35 + ni.gaussian_filter(np.asarray(im), .6); a = np.repeat(np.clip(.86 - .05 * g, 0, 1)[..., None], 3, 2).astype(np.float32)
        else: a = load(n)
        a = lin(a.astype(np.float32))
        if n in ('wallpaper', 'carpet'):
            py, px = period(a)[::-1]; ny, nx = int(a.shape[0] * .97 // py), int(a.shape[1] * .97 // px)
            if n == 'wallpaper': ny -= ny % 2; nx -= nx % 2
            ny, nx = max(ny, 1), max(nx, 1); print(n, 'repeats every', px, py, 'px;', nx, ny, 'kept'); a = flat(a, 160, .9); e = 40; b_ = a[:ny * py + e, :nx * px + e]; t = np.linspace(0, 1, e)[:, None, None]; b_[:e] = b_[:e] * t + b_[ny * py:ny * py + e] * (1 - t); t = t.swapaxes(0, 1); b_[:, :e] = b_[:, :e] * t + b_[:, nx * px:nx * px + e] * (1 - t); a = big(b_[:ny * py, :nx * px])
        elif n == 'teak': a = big(seamless(flat(a, 260, .5), .06))
        elif n not in ('fine', 'board'): a = big(seamless(flat(a, 200, .9 if n in ('pile', 'cloth') else .7)))
        if a.shape[0] != S: a = big(a)
        a = np.clip(a, .002, 1); h = relief(srgb(a), inv=n == 'fine'); N = normal(ni.gaussian_filter(h, .5, mode='wrap'), b * .16); ro = np.clip(r - k * np.clip(h, -2, 2) * .5, .05, 1)
        if n in ('paint', 'teak', 'walnut'): w = ni.gaussian_filter(np.random.default_rng(5).normal(size=(S, S)), 70, mode='wrap'); ro = np.clip(ro + .10 * w / w.std(), .08, .9)
    cav = np.clip(.5 + .5 * (h - ni.gaussian_filter(h, 8, mode='wrap')) / 1.6, 0, 1); C = np.dstack([srgb(a), np.clip(ro, .04, 1)]); M = np.dstack([N[..., :2] * .5 + .5, np.clip(h / 6 + .5, 0, 1), cav]); return (np.clip(C, 0, 1) * 255 + .5).astype(np.uint8), (M * 255 + .5).astype(np.uint8), a.mean((0, 1)).tolist()
if __name__ == '__main__':
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(6) as ex: R = list(ex.map(layer, L))
    with open('tex/color.bin', 'wb') as f: [f.write(c[::-1].tobytes()) for c, _, _ in R]
    with open('tex/normal.bin', 'wb') as f: [f.write(n[::-1].tobytes()) for _, n, _ in R]
    json.dump(dict(size=S, layers=L, mean={n: m for n, (_, _, m) in zip(L, R)}), open('tex/tex.json', 'w')); s = Image.new('RGB', (6 * 300, 600))
    for i, (c, n, _) in enumerate(R): s.paste(Image.fromarray(c[..., :3]).resize((300, 300), Image.LANCZOS), ((i % 6) * 300, (i // 6) * 300))
    s.save('edit/layers.jpg', quality=88); print({n: np.round(m, 2).tolist() for n, (_, _, m) in zip(L, R)})
