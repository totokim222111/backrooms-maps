"""python tex.py    pictures -> seamless layers: tex/color.bin (srgb, a = roughness) tex/normal.bin (xy, height, cavity), prints and feathers"""
import numpy as np, json, sys; from PIL import Image, ImageDraw; from scipy import ndimage as ni
S = 2048; L = 'wallpaper lino enamel cabinet frost snowice board pulp skin parka grain fine cloth'.split()
load = lambda n: np.asarray(Image.open(f'tex/src/{n}.png').convert('RGB'), np.float32) / 255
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
P = dict(wallpaper=(1.1, .62, .10), lino=(1.0, .34, .16), enamel=(.5, .30, .10), cabinet=(1.8, .42, .12), frost=(3.6, .78, .08), snowice=(1.6, .30, .25), board=(.8, .48, .08), pulp=(3.2, .92, .05), skin=(1.5, .48, .08), parka=(2.6, .86, .05), grain=(1.6, .55, .10), fine=(.35, .5, .20), cloth=(2.6, .9, .05))      # bump, roughness, how much it follows the picture
def layer(n):
    if n == 'grain': a = load('cabinet'); g = a.mean(2, keepdims=True); g = (g - g.mean()) / g.std(); a = np.clip(.62 + .11 * g, .05, 1) * np.array([1, .96, .90], np.float32)
    elif n == 'cloth': a = load('parka'); g = a.mean(2, keepdims=True); a = np.clip(g / g.mean() * .80, 0, 1) * np.ones(3, np.float32)
    elif n == 'fine':
        r = np.random.default_rng(1); g = ni.gaussian_filter(r.normal(size=(S, S)), 1.2, mode='wrap'); g = g / g.std() * .5 + ni.gaussian_filter(r.normal(size=(S, S)), 60, mode='wrap') * 60; im = Image.new('F', (S, S), 0); d = ImageDraw.Draw(im)
        for _ in range(900): x, y = r.uniform(0, S, 2); t = r.uniform(0, 3.14); l = r.uniform(30, 420); d.line([x, y, x + l * np.cos(t), y + l * np.sin(t)], fill=float(r.uniform(.4, 2.)), width=1)
        g = g * .35 + ni.gaussian_filter(np.asarray(im), .6); a = np.repeat(np.clip(.86 - .05 * g, 0, 1)[..., None], 3, 2).astype(np.float32)
    else: a = load(n)
    a = lin(a)
    if n == 'wallpaper': py, px = period(a)[::-1]; ny, nx = int(a.shape[0] * .97 // py), int(a.shape[1] * .97 // px); ny -= ny % 2; nx -= nx % 2; print('wallpaper repeats every', px, py, 'px;', nx, ny, 'kept'); a = flat(a, 160, .9); e = 40; b = a[:ny * py + e, :nx * px + e]; t = np.linspace(0, 1, e)[:, None, None]; b[:e] = b[:e] * t + b[ny * py:] * (1 - t); t = t.swapaxes(0, 1); b[:, :e] = b[:, :e] * t + b[:, nx * px:] * (1 - t); a = big(b[:ny * py, :nx * px])
    elif n == 'lino': a = flat(a, 400, .6)
    elif n != 'fine': a = big(seamless(flat(a, 200, .9 if n in ('board', 'frost', 'pulp', 'skin', 'cloth', 'parka') else .7)))
    if a.shape[0] != S: a = big(a)
    if n == 'board': a = a / a.mean() * .82
    if n == 'skin': a = a ** .9
    a = np.clip(a, .002, 1); b, r, k = P[n]; h = relief(srgb(a), inv=n == 'fine'); N = normal(ni.gaussian_filter(h, .5, mode='wrap'), b * .16); ro = np.clip(r - k * np.clip(h, -2, 2) * .5, .05, 1)
    if n == 'lino': w = ni.gaussian_filter(np.random.default_rng(5).normal(size=(S, S)), 70, mode='wrap'); ro = np.clip(ro + .14 * w / w.std(), .16, .9)
    cav = np.clip(.5 + .5 * (h - ni.gaussian_filter(h, 8, mode='wrap')) / 1.6, 0, 1); C = np.dstack([srgb(a), ro]); M = np.dstack([N[..., :2] * .5 + .5, np.clip(h / 6 + .5, 0, 1), cav]); return (C * 255 + .5).astype(np.uint8), (M * 255 + .5).astype(np.uint8), a.mean((0, 1)).tolist()
def prints():
    """front in the left half, side in the right half, exactly"""
    cut = dict(carton_a=.535, carton_b=.550, carton_c=.528, carton_d=.497, carton_e=.492, carton_f=.500); o = {}
    for k, c in cut.items(): im = Image.open(f'tex/art/{k}.png').convert('RGB'); w, h = im.size; e = 6; A = im.crop((e, e, int(w * c) - 4, h - e)).resize((512, 1448), Image.LANCZOS); B = im.crop((int(w * c) + 4, e, w - e, h - e)).resize((512, 1448), Image.LANCZOS); q = Image.new('RGB', (1024, 1448)); q.paste(A, (0, 0)); q.paste(B, (512, 0)); q.save(f'tex/{k}.jpg', quality=93); o[k] = 1
    for k in ('label_pickle', 'label_jam', 'label_butter', 'label_can'): im = Image.open(f'tex/art/{k}.png').convert('RGB'); w, h = im.size; im.crop((8, 8, w - 8, h - 8)).resize((1536, 864), Image.LANCZOS).save(f'tex/{k}.jpg', quality=93); o[k] = 1
    return list(o)
def feathers():
    """four ferns of frost, 60 degrees between branch and stem, drawn at four times the size"""
    n = 1024; ss = 3; sheet = Image.new('LA', (2 * n, 2 * n)); r = np.random.default_rng(12)
    for q in range(4):
        im = Image.new('L', (n * ss, n * ss), 0); hi = Image.new('L', (n * ss, n * ss), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(hi)
        def stem(x, y, a, l, w, dep):
            st = max(l / (15 if dep == 0 else 11), 9 * ss); k = int(l / st); px, py = x, y
            for i in range(k):
                t = i / max(k, 1); a += r.normal(0, .018); nx, ny = px + st * np.cos(a), py - st * np.sin(a); ww = max(w * (1 - t) ** .7, 1.2 * ss); d.line([px, py, nx, ny], fill=255, width=int(ww)); d.ellipse([nx - ww / 2, ny - ww / 2, nx + ww / 2, ny + ww / 2], fill=255); e.line([px, py, nx, ny], fill=int(150 + 100 * (1 - t)), width=max(int(ww * .4), ss))
                if dep < 3:
                    for s in (-1, 1):
                        if r.random() < .93: env = (np.sin(np.pi * min(t * 1.15 + .12, 1)) ** .8) if dep == 0 else (1 - t) ** .9; stem(nx, ny, a + s * (np.pi / 3 + r.normal(0, .05)), l * env * (.44 if dep == 0 else .36) * r.uniform(.75, 1.1), w * .52, dep + 1)
                px, py = nx, ny
        stem(n * ss / 2, n * ss * .995, np.pi / 2 + r.normal(0, .06), n * ss * r.uniform(.86, .95), 15 * ss, 0); a = np.asarray(im.resize((n, n), Image.LANCZOS), float); b = np.asarray(hi.resize((n, n), Image.LANCZOS), float); g = np.clip(140 + .45 * b + 60 * ni.gaussian_filter(r.normal(size=(n, n)), 5) * 5, 90, 255); sheet.paste(Image.fromarray(np.dstack([g, a]).astype(np.uint8), 'LA'), ((q % 2) * n, (1 - q // 2) * n))
    sheet.save('tex/feather.png')
if __name__ == '__main__':
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(5) as ex: R = list(ex.map(layer, L))
    with open('tex/color.bin', 'wb') as f: [f.write(c[::-1].tobytes()) for c, _, _ in R]
    with open('tex/normal.bin', 'wb') as f: [f.write(n[::-1].tobytes()) for _, n, _ in R]
    feathers(); json.dump(dict(size=S, layers=L, mean={n: m for n, (_, _, m) in zip(L, R)}, prints=prints()), open('tex/tex.json', 'w')); s = Image.new('RGB', (len(L) * 256 // 2 + 128, 512 * 2))
    for i, (c, n, _) in enumerate(R): x, y = (i % 7) * 256, (i // 7) * 512; s.paste(Image.fromarray(c[:512, :512, :3]).resize((256, 256)), (x, y)); s.paste(Image.fromarray(np.dstack([n[:512, :512, :2], np.full((512, 512), 255, np.uint8)])).resize((256, 256)), (x, y + 256))
    s.save('edit/layers.jpg', quality=88); print({n: np.round(m, 2).tolist() for n, (_, _, m) in zip(L, R)})
