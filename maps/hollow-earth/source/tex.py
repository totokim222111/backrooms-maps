"""tex.py: layers of 1024 px (colour sRGB, normal with green = up), pictures of 2048 px -> tex/color.npy tex/normal.npy tex/asset.npy (row 0 = bottom)"""
import numpy as np, glob, os, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from mats import TEX, ASSET
N = 1024; F = 'C:/Windows/Fonts/'; SX = '../../sixth-floor/textures/'
rd = lambda p, n=N: cv2.resize(cv2.imread(p)[..., ::-1], (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def pic(n, size=(N, N)): return np.asarray(Image.open(glob.glob(f'img/{n}/*.jpg')[0]).convert('RGB').resize(size, Image.LANCZOS)).astype(np.float32) / 255
G = lambda a, s: cv2.GaussianBlur(np.pad(a, ((int(3 * s) + 1,) * 2, (int(3 * s) + 1,) * 2) + ((0, 0),) * (a.ndim - 2), 'wrap'), (0, 0), s)[int(3 * s) + 1:-int(3 * s) - 1, int(3 * s) + 1:-int(3 * s) - 1]
def tile(a, k=110, rows=False):
    g = G(a, 150); a = a * (a.mean((0, 1)) / np.maximum(g, .02)) ** .85; w = np.ones(N, np.float32); r = np.linspace(0, 1, k); w[:k] = r; w[-k:] = r[::-1]
    for ax in ((1,) if rows else (0, 1)): b = np.roll(a, N // 2, ax); W = w[:, None, None] if ax == 0 else w[None, :, None]; a = a * W + b * (1 - W)
    return np.clip(a, 0, 1)
def noise(s, seed=0, oct=4):
    g = np.random.default_rng(seed); o = np.zeros((N, N), np.float32)
    for i in range(oct): z = max(s / 2 ** i, .6); q = G(g.standard_normal((N, N)).astype(np.float32), min(z, 160)); o += q / q.std() / 1.6 ** i
    return (o - o.mean()) / o.std()
def nrm(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
flat = np.dstack([np.zeros((N, N)), np.zeros((N, N)), np.ones((N, N))]).astype(np.float32); C, B = {}, {}
for n in ('asphalt', 'grass', 'concrete', 'bark', 'wood', 'cloth'): C[n] = rd(f'{SX}{n}_color.jpg')[::-1]; B[n] = (rd(f'{SX}{n}_normal.jpg') * 2 - 1)[::-1] * (1, -1, 1)
C['plain'], B['plain'] = np.full((N, N, 3), .969, np.float32), flat
for n in ('wallpaper', 'carpet'): C[n] = rd(f'../../fifth-corner/textures/{n}_color.jpg'); B[n] = rd(f'../../fifth-corner/textures/{n}_normal.jpg') * 2 - 1
def photo(n, bump, sat=1., rows=False, gain=1.):
    if not glob.glob(f'img/{n}/*.jpg'): print('missing', n); C[n] = np.full((N, N, 3), .5, np.float32); B[n] = flat; return
    a = tile(pic(n), rows=rows); L = a.mean(2, keepdims=True); a = np.clip((L + (a - L) * sat) * gain, 0, 1); h = G(a.mean(2), 1.) - G(a.mean(2), 12); C[n] = a; B[n] = nrm(h / h.std(), bump)
photo('siding', .30, rows=True); photo('shingle', .55, .8); photo('litter', .8, .85) if glob.glob('img/litter/*.jpg') else None
if 'litter' not in C: C['litter'], B['litter'] = (lambda a: (a, nrm((lambda h: h / h.std())(G(a.mean(2), 1.) - G(a.mean(2), 12)), .8)))(tile(pic('hedge'))) if glob.glob('img/hedge/*.jpg') else (C['grass'], B['grass'])
# siding: a clean step at every board so that the light catches it
y = (np.arange(N) / N * 8) % 1; h = np.tile((y ** 1.0)[:, None], (1, N)).astype(np.float32); sb = nrm(G(h, .8) * 10, .55); B['siding'] = B['siding'] * .6 + sb * .8; B['siding'] /= np.linalg.norm(B['siding'], axis=-1, keepdims=True); C['siding'] = np.clip(C['siding'] * (1 - .35 * np.exp(-((y) / .05) ** 2))[:, None, None] / C['siding'].mean() * .80, 0, 1)
def tiles(n, col, var, grout, gw, seed, bevel=2.2, tilt=.018, mix=None):
    g = np.random.default_rng(seed); p = N / n; i = (np.arange(N) / p).astype(int); u = np.arange(N) % p / p; d = np.minimum(u, 1 - u) * p; m = np.clip((np.minimum(d[:, None], d[None]) - gw) / 1.2, 0, 1); v = g.normal(0, 1, (n, n)); base = np.array(col, float)[None, None] * (1 + var * v)[..., None]
    if mix is not None: pick = g.choice(len(mix), (n, n), p=[q[1] for q in mix]); base = np.array([q[0] for q in mix])[pick] * (1 + var * v)[..., None]
    a = base[i][:, i]; w = noise(60, seed + 1); dirt = np.clip(.5 + .5 * noise(120, seed + 2), 0, 1); a = a * (1 + .012 * w)[..., None]; gr = np.array(grout) * (1 - .45 * dirt)[..., None]; c = gr * (1 - m[..., None]) + a * m[..., None]; hh = G(m.astype(np.float32), bevel) * 6; b = nrm(hh, .5); tx, ty = g.normal(0, tilt, (n, n))[i][:, i] * m, g.normal(0, tilt, (n, n))[i][:, i] * m; b = b + np.dstack([tx, ty, 0 * tx]); return np.clip(c, 0, 1).astype(np.float32), (b / np.linalg.norm(b, axis=-1, keepdims=True)).astype(np.float32)
C['tilew'], B['tilew'] = tiles(8, (.90, .915, .90), .012, (.60, .60, .55), 1.9, 1); C['tilea'], B['tilea'] = tiles(8, (.40, .74, .74), .05, (.62, .66, .62), 1.9, 2); C['mosaic'], B['mosaic'] = tiles(32, (1, 1, 1), .04, (.62, .66, .64), 1.2, 3, 1., .03, [((.86, .93, .92), .30), ((.55, .82, .83), .40), ((.33, .68, .72), .22), ((.16, .48, .56), .08)])
def bricks():
    n, r = 5, 16; g = np.random.default_rng(5); Yp, Xp = np.mgrid[0:N, 0:N] / N; row = (Yp * r).astype(int); x = Xp * n + .5 * (row % 2); c = x.astype(int) % n; dx = np.minimum(x % 1, 1 - x % 1) * N / n; dy = np.minimum(Yp * r % 1, 1 - Yp * r % 1) * N / r; m = np.clip((np.minimum(dx, dy) - 3) / 2, 0, 1); v = g.normal(0, .16, (r, n))[row, c]; a = np.array((.45, .20, .14)) * (1 + v + .05 * noise(3, 8))[..., None]; k = np.array((.56, .53, .48)) * (1 + .05 * noise(4, 9))[..., None]; return np.clip(k * (1 - m[..., None]) + a * m[..., None], 0, 1).astype(np.float32), nrm(G((m + .05 * noise(3, 8)).astype(np.float32), 1.) * 5, .5)
C['brick'], B['brick'] = bricks(); TS = '../../infinite-toy-store/textures/'
for n in ('ceil', 'lens', 'paper', 'peg'): C[n] = rd(f'{TS}{n}.jpg')[::-1]; B[n] = (rd(f'{TS}{n}_normal.jpg') * 2 - 1)[::-1] * (1, -1, 1) if os.path.exists(f'{TS}{n}_normal.jpg') else flat
C['paper'] = np.full((N, N, 3), .93, np.float32); g = np.random.default_rng(3)
for i in range(26): y0 = 90 + i * 34; C['paper'][y0:y0 + 7, 90:int(g.uniform(560, 930))] = .42 if i % 9 else .15
u8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype('u1'); al = np.full((N, N, 1), 255, 'u1')
np.save('tex/color.npy', np.stack([np.concatenate([u8(C[n]), al], 2)[::-1] for n in TEX])); np.save('tex/normal.npy', np.stack([np.concatenate([u8(B[n] * .5 + .5), al], 2)[::-1] for n in TEX]))
# ---- pictures: rooms behind the windows, the school globe, signs
S = 2048; at = Image.new('RGB', (S, S), (250, 248, 240)); dr = ImageDraw.Draw(at)
def font(n, s): return ImageFont.truetype(F + n, s)
def cell(i, lines, bg, fg, f='arialbd.ttf', border=None, shape='rect'):
    x, y = (i % 4) * 512, (i // 4) * 512; dr.rectangle((x, y, x + 511, y + 511), fill=bg)
    if border: dr.rounded_rectangle((x + 14, y + 14, x + 497, y + 497), 34, outline=border, width=12)
    hs = [z for _, z in lines]; yy = y + 256 - sum(h * 1.16 for h in hs) / 2
    for t, z in lines: ft = font(f, z); w = dr.textlength(t, font=ft); dr.text((x + 256 - w / 2, yy), t, font=ft, fill=fg); yy += z * 1.16
cell(0, [('STOP', 190)], (176, 22, 28), (250, 250, 250)); cell(1, [('ROAD', 96), ('CONTINUES', 78), ('OVERHEAD', 82)], (238, 178, 24), (20, 18, 16), border=(20, 18, 16)); cell(2, [('GROUND STOPS', 60), ('3:00', 190), ('BE INDOORS', 66)], (245, 243, 236), (150, 20, 22), border=(150, 20, 22)); cell(3, [('SPEED', 80), ('LIMIT', 80), ('25', 220)], (245, 245, 242), (18, 18, 18), border=(18, 18, 18))
cell(4, [('NO', 120), ('DIVING', 120), ('UP', 150)], (24, 92, 140), (250, 250, 250), border=(250, 250, 250)); cell(5, [('DEEP END', 92), ('ALL SIDES', 88)], (250, 250, 248), (24, 92, 140), border=(24, 92, 140)); cell(6, [('SHELL', 90), ('2', 230), ('OF 3', 90)], (250, 250, 248), (30, 60, 70)); cell(7, [('IF THE GROUND', 56), ('STOPS', 130), ('HOLD ON TO', 62), ('A DESK', 100)], (250, 248, 236), (40, 34, 20), border=(170, 120, 20))
cell(8, [('EXIT', 200)], (18, 96, 50), (235, 255, 240)); cell(9, [('NORTH', 110), ('OPENING', 90)], (30, 90, 60), (245, 245, 240), border=(245, 245, 240)); cell(10, [('LEVEL', 100), ('0', 250)], (226, 208, 130), (60, 46, 10)); cell(11, [('MAPLE ST', 110)], (26, 96, 62), (245, 245, 240)); cell(12, [('MAPLE ST', 84), ('(ALSO UP THERE)', 52)], (26, 96, 62), (245, 245, 240))
cell(14, [('FLAT EARTH', 80), ('CLUB', 140), ('MEETS AT THE TOP', 50), ('OF THE STREET', 58)], (250, 247, 236), (22, 60, 120), border=(196, 40, 36))
x, y = 512, 1536; dr.rectangle((x, y, x + 511, y + 511), fill=(246, 244, 234)); dr.ellipse((x + 10, y + 10, x + 501, y + 501), fill=(250, 249, 242), outline=(20, 20, 20), width=16)                       # clock face, cell 13
for i in range(60): a = i * np.pi / 30; r0 = 226 if i % 5 else 206; dr.line([(x + 256 + np.sin(a) * r0, y + 256 - np.cos(a) * r0), (x + 256 + np.sin(a) * 236, y + 256 - np.cos(a) * 236)], fill=(20, 20, 20), width=4 if i % 5 else 11)
ft = font('arialbd.ttf', 62)
for i in range(1, 13): a = i * np.pi / 6; t = str(i); w = dr.textlength(t, font=ft); dr.text((x + 256 + np.sin(a) * 168 - w / 2, y + 256 - np.cos(a) * 168 - 36), t, font=ft, fill=(20, 20, 20))
gp = lambda n: np.asarray(Image.open(glob.glob(f'img/{n}/*.jpg')[0]).convert('RGB').resize((S, S), Image.LANCZOS)) if glob.glob(f'img/{n}/*.jpg') else np.full((S, S, 3), 120, 'u1')
gl = gp('globe').astype(np.float32); k = 60; w = np.linspace(.5, 0, k)[None, :, None]; m1, m2 = gl[:, :k].copy(), gl[:, -k:].copy(); gl[:, :k] = m1 * (1 - w) + m2[:, ::-1] * w; gl[:, -k:] = m2 * (1 - w[:, ::-1]) + m1[:, ::-1] * w[:, ::-1]
A = dict(rooms=gp('rooms'), globe=gl.astype('u1'), signs=np.asarray(at)); np.save('tex/asset.npy', np.stack([np.concatenate([A[n], np.full((S, S, 1), 255, 'u1')], 2)[::-1] for n in ASSET]))
sh = [cv2.resize(np.tile(u8(C[n]), (1, 1, 1)), (256, 256), interpolation=cv2.INTER_AREA) for n in TEX] + [cv2.resize(A[n], (256, 256), interpolation=cv2.INTER_AREA) for n in ASSET]; sh += [sh[0] * 0] * (-len(sh) % 8); cv2.imwrite('log/tex.jpg', np.vstack([np.hstack(sh[i:i + 8]) for i in range(0, len(sh), 8)])[..., ::-1]); print(len(TEX), 'layers')
