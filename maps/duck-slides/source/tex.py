"""python tex.py    small picture layers (1024): tex/color.bin (srgb, a = roughness) tex/normal.bin (xy, height, cavity)"""
import numpy as np, json; from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage as ni
S = 1024; SRC = '../liner/tex/'; J = json.load(open(SRC + 'tex.json')); OLD = J['layers']; L = ['wallpaper', 'pile', 'paint', 'board', 'fine', 'ceil', 'sign', 'decal']
def old(k, n): b = np.fromfile(SRC + k + '.bin', np.uint8, 2048 * 2048 * 4, offset=OLD.index(n) * 2048 * 2048 * 4).reshape(2048, 2048, 4).astype(np.float32); return b.reshape(1024, 2, 1024, 2, 4).mean((1, 3))
def nrm(h, s): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; n = np.stack([-gx, -gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def pack(a, ro, h, s, cav=None): N = nrm(h, s); C = np.dstack([a, ro]) * 255; M = np.dstack([N[..., :2] * .5 + .5, np.clip(h / 6 + .5, 0, 1), np.ones_like(h) if cav is None else cav]) * 255; return np.clip(C, 0, 255), np.clip(M, 0, 255)
def ceil():
    """an office ceiling board: soft white with worm holes and pin holes"""
    r = np.random.default_rng(2); h = np.zeros((S, S)); im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    for _ in range(5200): x, y = r.uniform(0, S, 2); q = r.uniform(.6, 1.9); d.ellipse([x - q, y - q, x + q, y + q], fill=255)
    for _ in range(900):
        x, y = r.uniform(0, S, 2); a = r.uniform(0, 6.28)
        for _ in range(r.integers(4, 12)): x2, y2 = x + 4 * np.cos(a), y + 4 * np.sin(a); d.line([x, y, x2, y2], fill=255, width=3); x, y = x2, y2; a += r.normal() * .7
    k = ni.gaussian_filter(np.asarray(im, np.float32) / 255, .8, mode='wrap'); g = ni.gaussian_filter(r.normal(size=(S, S)), 2, mode='wrap'); g /= g.std(); a = np.clip(.86 + .012 * g - .55 * k, 0, 1); return pack(np.dstack([a, a * .985, a * .95]), np.full((S, S), .9), -k * 2 + g * .1, .9, 1 - .8 * k)
def text(im, box, s, col, size, font='C:/Windows/Fonts/arialbd.ttf'): f = ImageFont.truetype(font, size); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), s, font=f); d.text(((box[0] + box[2] - b[2] - b[0]) / 2, (box[1] + box[3] - b[3] - b[1]) / 2), s, fill=col, font=f)
def sign():
    """four enamel plates, 512 each: depth, no diving, arrow to the slide, hours. baked ceramic, so the edges are a little soft"""
    im = Image.new('RGB', (S, S), (236, 235, 228)); d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 497, 497], outline=(20, 62, 140), width=16); text(im, (0, 30, 512, 330), '1.2 m', (20, 62, 140), 178); text(im, (0, 300, 512, 480), '4 ft', (20, 62, 140), 120)
    o = 512; d.rectangle([o + 14, 14, o + 497, 497], outline=(176, 26, 24), width=16); d.ellipse([o + 116, 60, o + 396, 340], outline=(176, 26, 24), width=26)
    d.ellipse([o + 280, 126, o + 322, 168], fill=(24, 24, 26)); d.line([o + 262, 196, o + 196, 130], fill=(24, 24, 26), width=22); d.line([o + 290, 176, o + 232, 240, o + 168, 226], fill=(24, 24, 26), width=24); d.line([o + 180, 104, o + 330, 296], fill=(176, 26, 24), width=24); text(im, (o, 350, o + 512, 490), 'NO DIVING', (24, 24, 26), 74)
    d.rectangle([14, o + 14, 497, o + 497], fill=(20, 86, 150)); d.polygon([(90, o + 200), (290, o + 200), (290, o + 120), (440, o + 256), (290, o + 392), (290, o + 312), (90, o + 312)], fill=(240, 240, 236))
    d.rectangle([o + 14, o + 14, o + 497, o + 497], outline=(60, 60, 62), width=10); text(im, (o, o + 40, o + 512, o + 300), 'SLIDE', (20, 62, 140), 130); text(im, (o, o + 250, o + 512, o + 470), 'one at a time', (40, 40, 44), 62)
    a = ni.gaussian_filter(np.asarray(im, np.float32) / 255, (.9, .9, 0)); r = np.random.default_rng(8); g = ni.gaussian_filter(r.normal(size=(S, S)), 60, mode='wrap'); g /= g.std(); a = a * (1 - .04 * np.clip(g, 0, 3))[..., None]; return pack(a, np.full((S, S), .14), .15 * g, .3)
def decal():
    """dirt that lies over things: r streaks running down, g speckle, b clouds"""
    r = np.random.default_rng(12); n = lambda s: (lambda x: x / x.std())(ni.gaussian_filter(r.normal(size=(S, S)), s, mode='wrap')); st = np.clip(.5 + .22 * n((90, 2.2)) + .16 * n((40, 6)), 0, 1); sp = np.clip(.5 + .25 * n(1.6), 0, 1); cl = np.clip(.5 + .16 * n(40) + .12 * n(16) + .08 * n(6), 0, 1); return pack(np.dstack([st, sp, cl]), np.clip(.5 + .2 * n(12), 0, 1), n(3) * .4, .5)
C, M = [], []
for n in L:
    c, m = dict(ceil=ceil, sign=sign, decal=decal).get(n, lambda: (old('color', n), old('normal', n)))(); 
    if n in ('ceil', 'sign', 'decal'): c, m = c[::-1], m[::-1]
    C.append(np.clip(c + .5, 0, 255).astype(np.uint8)); M.append(np.clip(m + .5, 0, 255).astype(np.uint8))
with open('tex/color.bin', 'wb') as f: [f.write(np.ascontiguousarray(c).tobytes()) for c in C]
with open('tex/normal.bin', 'wb') as f: [f.write(np.ascontiguousarray(c).tobytes()) for c in M]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); json.dump(dict(size=S, layers=L, mean={n: lin(c[..., :3] / 255.).mean((0, 1)).round(4).tolist() for n, c in zip(L, C)}), open('tex/tex.json', 'w'))
s = Image.new('RGB', (4 * 480, 960)); [s.paste(Image.fromarray(c[::-1, :, :3]).resize((480, 480), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 480)) for i, c in enumerate(C)]; s.save('shots/layers.jpg', quality=88); print(open('tex/tex.json').read())
