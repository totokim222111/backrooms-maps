"""python textures.py : the flat pictures of film/tex -> tiling surfaces in textures/ (colour, normal with green up, occlusion-roughness-metal). What the shader of the film draws by rule
(paper sheets of the floor, boards, tiles, sheets of wall paper) is drawn into the pictures here. SURF tells export.py how many metres one repeat is."""
import json, pathlib, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parent; MAP = R.parent; SRC, OUT = MAP / 'film/tex', MAP / 'textures'
from pack import M, TEX, ART
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def pic(n): c = np.asarray(Image.open(SRC / f'{n}.webp').convert('RGB'), np.float32) / 255; r = np.asarray(Image.open(SRC / f'{n}_relief.webp').convert('RGB'), np.float32) / 255; return lin(c), np.stack([(.5 - r[..., 0]) * 2, (r[..., 1] - .5) * 2], -1), r[..., 2] - .5
def at(a, u, v): h, w = a.shape[:2]; x, y = np.mod(u, 1) * w - .5, np.mod(v, 1) * h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x - i), (y - j); f, g = (f[..., None], g[..., None]) if a.ndim == 3 else (f, g); return (a[j % h, i % w] * (1 - f) + a[j % h, (i + 1) % w] * f) * (1 - g) + (a[(j + 1) % h, i % w] * (1 - f) + a[(j + 1) % h, (i + 1) % w] * f) * g
def cell(i, j, s): return np.random.default_rng(s).random((64, 64))[np.mod(j, 64).astype(int), np.mod(i, 64).astype(int)]
def cloud(u, v, fx, fy, s):
    """soft noise that repeats: fx, fy cells across the picture"""
    o = 0; w = 0
    for k, a in enumerate((.5, .27, .15, .08)):
        g = np.random.default_rng(s + k * 7).random((fy << k, fx << k)); x, y = u * (fx << k), v * (fy << k); i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, h = x - i, y - j; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h); q = lambda a_, b_: g[np.mod(j + b_, g.shape[0]), np.mod(i + a_, g.shape[1])]; o = o + a * ((q(0, 0) * (1 - f) + q(1, 0) * f) * (1 - h) + (q(0, 1) * (1 - f) + q(1, 1) * f) * h); w += a
    return o / w
def save(name, col, nrm, rough, metal=0., occ=None, q=86, small=2):
    n = np.dstack([nrm, np.ones(nrm.shape[:2])]); n /= np.linalg.norm(n, axis=2, keepdims=True); b = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8); Image.fromarray(b(srgb(col))).save(OUT / f'{name}_color.jpg', quality=q, subsampling=0); Image.fromarray(b(n * .5 + .5)).save(OUT / f'{name}_normal.jpg', quality=78, subsampling=0)
    o = Image.fromarray(b(np.dstack([np.ones_like(rough) if occ is None else occ, np.clip(rough, 0, 1), np.full_like(rough, metal)]))); o.resize((o.width // small, o.height // small), Image.BOX).save(OUT / f'{name}_orm.jpg', quality=88)
S = {}                                                                                   # name -> metres across, metres down, roughness factor, strength of the relief
def main():
    OUT.mkdir(exist_ok=True); grid = lambda w, h, W, H: np.meshgrid((np.arange(W) + .5) / W * w, (np.arange(H) + .5) / H * h)
    # sheets of oiled paper, each laid over the edge of the next
    c, n, k = pic('jangpan'); w, h = 3.68, 3.96; X, Y = grid(w, h, 2048, 2048); row = np.floor(Y / .66); cx = X / .92 + .5 * np.mod(row, 2); i = np.floor(cx); ex, ey = (cx - i) * .92, (Y / .66 - row) * .66; i = np.mod(i, 4); r, r2 = cell(i, row, 1), cell(i, row, 2); col = at(c, X / w * 2, Y / h * 2) * (.86 + .24 * r)[..., None]; col = col * (1 + (np.array([1.05, .93, .78]) - 1) * (r2 * .6)[..., None]); s1 = ss(.030, .026, ex) * .5 + ss(.030, .026, ey) * .5; l1, l2 = np.exp(-((ex - .028) / .0022) ** 2), np.exp(-((ey - .028) / .0022) ** 2); col *= ((1 - .13 * np.minimum(1, s1 * 2)) * (1 - .28 * np.maximum(l1, l2)) * (.84 + .32 * cloud(X / w, Y / h, 5, 5, 3)))[..., None]
    wv = lambda s, fx, fy: (lambda q: (q - np.roll(q, 40, 1)))(cloud(X / w, Y / h, fx, fy, s)); t = at(n, X / w * 2, Y / h * 2) * .55; t[..., 0] += l1 * .45 + wv(11, 18, 7) * .3; t[..., 1] += l2 * .45 + wv(21, 7, 18) * .3; save('floor_paper', col, t, .22 + .22 * cloud(X / w, Y / h, 10, 10, 5)); S['jangpan'] = ('floor_paper', w, h, 1., 1.)
    # long joists and short boards let in between them
    c, n, k = pic('maru'); w, h = 5.4, 2.7; X, Y = grid(w, h, 2048, 1024); a, b = X / 1.35, Y / .27; e = np.abs(a - np.floor(a) - .5) * 1.35; joist = e > 1.35 * .5 - .075; i = np.where(joist, np.mod(np.floor(a + .5), 4), np.floor(a)); j = np.where(joist, 40, np.floor(b)); r = cell(i, j, 7); u, v = np.where(joist, X, Y), np.where(joist, Y, X); u, v = (u + r * 7) / 1.08, (v + r * 13) / 1.08; col = at(c, u, v) * ((.62 + .42 * r)[..., None] * np.array([.74, .86, .92])); tq = at(n, u, v) * .7; t = np.where(joist[..., None], tq, tq[..., ::-1] * -1)
    f = b - np.floor(b); ge = np.minimum(np.abs(e - (1.35 * .5 - .075)), np.where(joist, 9., np.minimum(f, 1 - f) * .27)); seam = ss(.0055, .0015, ge); col *= (1 - .86 * seam)[..., None]; save('floor_boards', col, t, .26 + .2 * cloud(X / w, Y / h, 16, 8, 9) + .3 * seam); S['maru'] = ('floor_boards', w, h, 1., 1.)
    # fired tiles
    c, n, k = pic('jeondol'); w = 4.96; X, Y = grid(w, w, 2048, 2048); i, j = np.floor(X / .62), np.floor(Y / .62); fx, fy = X - (i + .5) * .62, Y - (j + .5) * .62; r = cell(i, j, 13); g = .31 - np.maximum(np.abs(fx), np.abs(fy)); seam = ss(.006, .002, g); col = at(c, X / w * 4, Y / w * 4) * ((.72 + .4 * r) * (1 - .75 * seam))[..., None]; t = at(n, X / w * 4, Y / w * 4) * .5; b = ss(.016, .004, g) * .5; hx = np.abs(fx) > np.abs(fy); t[..., 0] += (cell(i, j, 14) - .5) * .035 + np.where(hx, np.sign(fx), 0) * b; t[..., 1] += (cell(i, j, 15) - .5) * .035 - np.where(hx, 0, np.sign(fy)) * b; save('floor_tiles', col, t, .24 + .28 * cloud(X / w, Y / w, 6, 6, 17) + .3 * seam); S['jeondol'] = ('floor_tiles', w, w, 1., 1.)
    # wall paper in sheets
    c, n, k = pic('hanji'); w, h = 2.48, 3.8; X, Y = grid(w, h, 1024, 1536); i, j = np.floor(X / .62), np.floor(Y / .95); e = X - i * .62; r = cell(i, j, 19); col = at(c, X / w * 2, Y / h * 3) * ((.93 + .09 * r) * (1 - .07 * ss(.022, .018, e)) * (.90 + .18 * cloud(X / w, Y / h, 3, 4, 23)))[..., None]; t = at(n, X / w * 2, Y / h * 3) * .6; t[..., 0] += .25 * np.exp(-((e - .020) / .002) ** 2); save('wall_paper', col, t, np.full(X.shape, .95)); S['hanji'] = ('wall_paper', w, h, 1., 1.)
    # paper of the windows with the light behind it
    c, n, k = pic('window'); d = np.clip(((c @ np.full(3, .33)) * 1.12 - .80) * 1.7 + .80, .25, 1.25); save('window_paper', np.stack([d ** .75, d ** 1.15, d ** 1.7], -1) / 1.2, n, np.full(d.shape, .9)); S['paper'] = ('window_paper', 1.15, 1.15, 1., .5); S['lamp'] = ('window_paper', .9, .9, 1., .4)
    X, Y = grid(1, 1, 1024, 1024); s = cloud(X, Y, 14, 14, 31); g = cloud(X, Y, 60, 60, 41); d = lambda a: np.roll(a, 1, 1) - np.roll(a, -1, 1); save('snow', np.dstack([.86 + .05 * (g - .5)] * 3) * np.array([1, 1.02, 1.045]), np.stack([d(s) * 5 + d(g) * 1.5, -(np.roll(s, 1, 0) - np.roll(s, -1, 0)) * 5 - (np.roll(g, 1, 0) - np.roll(g, -1, 0)) * 1.5], -1), .45 + .4 * g, small=4); S['snow'] = ('snow', 1.6, 1.6, 1., 1.)
    for m, name, pc in (('wood', 'pine', 'pine'), ('redwood', 'red_lacquer', 'lacquer'), ('granite', 'granite', 'granite'), ('plaster', 'plaster', 'plaster'), ('roof', 'roof_tile', 'roof'), ('soot', 'soot', 'soot'), ('blockwall', 'block_wall', 'blockwall'), ('rubble', 'rubble', 'rubble'), ('patjuk', 'porridge', 'patjuk'), ('rice', 'rice', 'rice'), ('bark', 'bark', 'bark'), ('dirt', 'dirt', 'dirt'), ('plain', 'plain', 'grain')): c, n, k = pic(pc); save(name, c, n, np.clip(.88 - k * .5, .4, 1), small=4 if name not in ('porridge', 'rice') else 8); S[m] = (name, M[m][2], M[m][2], min(1., M[m][3] * 1.12), M[m][4])
    for m, o in (('board', 'wood'), ('greenwood', 'wood'), ('brick', 'granite'), *((x, 'plain') for x in ('black', 'silk', 'fruit', 'onggi', 'brass', 'iron', 'ember', 'flame'))): S[m] = (S[o][0], M[m][2], M[m][2], min(1., M[m][3] * 1.12), M[m][4])
    for a in ART:
        im = Image.open(SRC / f'{a}.webp')
        if a in ('throne', 'smear', 'smear2'): im.resize((900, 600) if a == 'throne' else (640, 427), Image.LANCZOS).save(OUT / f'{a}.png', optimize=True)
        else: im.convert('RGB').resize((1152, 768) if a != 'plaque' else (768, 512), Image.LANCZOS).save(OUT / f'{a}.jpg', quality=85)
        S[a] = (a, 0, 0, M[a][3], 0.)
    (OUT / 'surfaces.json').write_text(json.dumps(dict(note='surface: file name, metres across, metres down, roughness factor, strength of the relief', surfaces=S), indent=0)); print(sum(f.stat().st_size for f in OUT.iterdir()) / 1e6, 'MB'); [print(f.name, f.stat().st_size // 1000, end='  ') for f in sorted(OUT.iterdir())]
if __name__ == '__main__': main()
