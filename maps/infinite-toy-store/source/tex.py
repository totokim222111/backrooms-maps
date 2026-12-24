"""tex.py: 1024 px layers (sRGB) and a normal layer for the ones with relief -> tex/color.npy tex/normal.npy; the 2048 px pictures -> tex/asset.npy tex/asset_mr.npy"""
import numpy as np, glob, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from mats import TEX, ASSET
N = 1024; F = 'C:/Windows/Fonts/'; rng = np.random.default_rng(4); SX = 'assets/'
def pic(n, size=(N, N)): return np.asarray(Image.open(glob.glob(f'img/{n}/*.*g')[0]).convert('RGB').resize(size, Image.LANCZOS)).astype(float) / 255
def tile(a, k=96):
    g = np.stack([nd.gaussian_filter(a[..., i], 160, mode='nearest') for i in range(3)], -1); a = a * (a.mean((0, 1)) / np.maximum(g, .02)); w = np.ones(N); r = np.linspace(0, 1, k); w[:k] = r; w[-k:] = r[::-1]
    for ax in (0, 1): b = np.roll(a, N // 2, ax); W = w[:, None, None] if ax == 0 else w[None, :, None]; a = a * W + b * (1 - W)
    return np.clip(a, 0, 1)
def noise(s, seed=0, oct=4):
    g = np.random.default_rng(seed); o = np.zeros((N, N))
    for i in range(oct): o += nd.gaussian_filter(g.standard_normal((N, N)), s / 2 ** i, mode='wrap') * (s / 2 ** i) / 2 ** i
    return (o - o.mean()) / o.std()
def nrm(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def font(n, s):
    for f in (n, 'ariblk.ttf', 'arialbd.ttf'):
        if os.path.exists(F + f): return ImageFont.truetype(F + f, s)
def cell(d, x, y, w, h, t, bg, fg, f='COOPBL.TTF', k=.62, line=None, st=0, sf=None):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg)
    if line: d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=line, width=6)
    s = int(h * k)
    while s > 8:
        ft = font(f, s); b = d.multiline_textbbox((0, 0), t, font=ft, align='center', spacing=2)
        if b[2] - b[0] < w * .86 and b[3] - b[1] < h * .8: break
        s -= 2
    d.multiline_text((x + w / 2 - (b[0] + b[2]) / 2, y + h / 2 - (b[1] + b[3]) / 2), t, font=ft, fill=fg, align='center', spacing=2, stroke_width=st, stroke_fill=sf)
C, Nm = {}, {}; yy, xx = np.mgrid[0:N, 0:N]; Y, X = yy / N, xx / N; RED, YEL, BLU, TEA, PNK = (.80, .10, .09), (.95, .72, .10), (.10, .28, .66), (.10, .58, .55), (.90, .42, .52)
# floor 4.8 m = 16 tiles of 30 cm: cream with rows of primary colours
k = 16; s = N // k; o = np.zeros((N, N, 3)); T = np.zeros((k, k), int)
for i in range(k):
    for j in range(k): T[i, j] = 1 if (i + j) % 2 else 0
g = np.random.default_rng(12); pal = [RED, YEL, BLU, TEA, PNK]; cream = np.array([.86, .82, .72]); sec = np.array([.80, .75, .63])
for i in range(k):
    for j in range(k):
        c = cream if T[i, j] else sec
        if (i % 4 == 0 and j % 4 == 0): c = np.array(pal[(i // 4 + 2 * (j // 4)) % 5])
        elif g.random() < .04: c = np.array(pal[g.integers(5)])
        q = np.zeros((s, s, 3)) + c * g.uniform(.96, 1.03); q += (nd.gaussian_filter(g.standard_normal((s, s)), 1.2) * .10 + nd.gaussian_filter(g.standard_normal((s, s)), 5) * .22)[..., None] * .55; e = np.minimum(np.minimum(np.arange(s)[:, None], s - 1 - np.arange(s)[:, None]), np.minimum(np.arange(s)[None], s - 1 - np.arange(s)[None])); q *= (.72 + .28 * np.clip(e / 1.3, 0, 1))[..., None]; o[i * s:(i + 1) * s, j * s:(j + 1) * s] = q
sc = np.zeros((N, N))                                                         # scuffs
for _ in range(90):
    x0, y0, a, L = g.uniform(0, N), g.uniform(0, N), g.uniform(0, np.pi), g.uniform(20, 120); t = np.linspace(0, 1, 240); px = ((x0 + np.cos(a) * L * t + 6 * np.sin(3 * t)) % N).astype(int); py = ((y0 + np.sin(a) * L * t) % N).astype(int); sc[py, px] = g.uniform(.3, 1)
sc = nd.gaussian_filter(sc, .9, mode='wrap') * 1.6; C['floor'] = np.clip(o * (1 - .22 * np.clip(sc, 0, 1))[..., None] * (1 + .03 * noise(80, 3))[..., None], 0, 1)
# ceiling 2.4 m = 4 tiles of 60 cm, mineral fibre with holes
s = N // 4; g = np.random.default_rng(3); h = np.zeros((N, N)); a = np.zeros((N, N, 3)) + (.80, .755, .64)
hol = np.zeros((N, N)); hol[g.integers(0, N, 9000), g.integers(0, N, 9000)] = 1; hol = np.clip(nd.gaussian_filter(hol, 1.0, mode='wrap') * 5, 0, 1); w = np.zeros((N, N))
for _ in range(420): x0, y0, an = g.uniform(0, N), g.uniform(0, N), g.normal(0, .5); t = np.arange(g.integers(6, 26)); w[((y0 + np.sin(an) * t) % N).astype(int), ((x0 + np.cos(an) * t) % N).astype(int)] = 1
w = np.clip(nd.gaussian_filter(w, 1.0, mode='wrap') * 3.4, 0, 1); hol = np.maximum(hol, w); h -= hol; a *= (1 - .42 * hol)[..., None]
for i in range(4):
    for j in range(4): a[i * s:(i + 1) * s, j * s:(j + 1) * s] *= g.uniform(.94, 1.03); 
a[:s, 2 * s:3 * s] *= (1 - .30 * np.clip(noise(40, 8)[:s, :s] - .35, 0, 1)[..., None] * np.array([.5, .8, 1.3]))
e = np.minimum(np.minimum(xx % s, s - 1 - xx % s), np.minimum(yy % s, s - 1 - yy % s)); bar = e < 5; a[bar] = (.80, .78, .72); a[(e >= 5) & (e < 7)] *= .55; h[bar] = .6; C['ceil'] = np.clip(a, 0, 1); Nm['ceil'] = nrm(nd.gaussian_filter(h, .7, mode='wrap'), 1.1)
q = np.abs((X * 40) % 1 - .5) + np.abs((Y * 40) % 1 - .5); C['lens'] = np.clip((.90 + .10 * np.cos(q * 6.28))[..., None] * np.array([1, 1, 1]), 0, 1)
d = np.hypot((X * 24) % 1 - .5, (Y * 24) % 1 - .5); hole = np.clip((.17 - d) * 14, 0, 1); C['peg'] = np.clip(np.array([.86, .80, .66]) * (1 - .82 * hole)[..., None] * (1 + .02 * noise(30, 4))[..., None], 0, 1); Nm['peg'] = nrm(-hole, 1.6)
b = np.array([.80, .66, .33]); st = .5 + .5 * np.cos(X * 2 * np.pi * 8); dm = np.abs(((X * 8) % 1) - .5) + np.abs(((Y * 6 + (np.floor(X * 8) % 2) * .5) % 1) - .5); C['paper'] = np.clip(b * (1 + .06 * (st - .5) + .10 * (dm < .17) - .07 * (np.abs(dm - .22) < .015))[..., None] * (1 + .035 * noise(90, 1) + .012 * noise(3, 2))[..., None], 0, 1)
h = noise(3, 21, 3) + .8 * noise(9, 22, 2); C['wool'] = np.clip(.80 + .10 * h, 0, 1)[..., None] * np.ones(3); Nm['wool'] = nrm(h, .55)
# knitting: columns of V stitches
u, v = X * 12, Y * 16; fu = (u % 1) - .5; vv = (v + np.abs(fu) * 1.1) % 1; sh = np.cos(np.clip(np.abs(fu) * 2, 0, 1) * np.pi / 2) ** .5; h = (np.sin(vv * np.pi) ** .7) * (.35 + .65 * np.clip(np.abs(np.abs(fu) - .25) * -4 + 1, 0, 1)); fib = noise(1.2, 31, 2); C['knit'] = np.clip((.42 + .58 * h) * (1 + .10 * fib), 0, 1)[..., None] * np.ones(3); Nm['knit'] = nrm(nd.gaussian_filter(h, 1.2, mode='wrap') + .02 * fib, 5.)
t = (X * 60 + Y * 60) % 1; h = np.sin(t * np.pi) + .25 * noise(2, 9, 2); C['twill'] = np.clip(.74 + .16 * h, 0, 1)[..., None] * np.ones(3); Nm['twill'] = nrm(h, .6)
r = Y * 8 + .35 * noise(140, 5, 2) * .3; gr = .5 + .5 * np.sin(2 * np.pi * (r * 5 + .8 * noise(60, 6, 2) * .2)); C['wood'] = np.clip(np.array([.72, .50, .28]) * (.86 + .14 * gr + .05 * nd.gaussian_filter1d(rng.standard_normal((N, N)), 40, 1, mode='wrap') * 5)[..., None], 0, 1)
h = noise(14, 7, 4); C['bark'] = np.clip(np.array([.23, .16, .10]) * (1 + .35 * h)[..., None], 0, 1); Nm['bark'] = nrm(h, 1.2); h = noise(10, 17, 5); C['snow'] = np.clip(.95 + .025 * h, 0, 1)[..., None] * np.array([.97, .98, 1.]); Nm['snow'] = nrm(h, .9)
q = np.maximum(np.abs((X * 16) % 1 - .5), np.abs((Y * 16) % 1 - .5)); C['mesh'] = np.where((q > .42)[..., None], .85, .06) * np.ones(3)
if glob.glob('img/skin/*.*g'): C['skin'] = tile(pic('skin')); h = C['skin'].mean(-1); Nm['skin'] = nrm(nd.gaussian_filter(h, .8) - nd.gaussian_filter(h, 14), 16.)
# signs: 4 columns x 8 rows
im = Image.new('RGB', (N, N), (250, 245, 230)); d = ImageDraw.Draw(im); W = [('TOYS', (200, 24, 30), (255, 222, 60)), ('GAMES', (20, 70, 170), (255, 255, 255)), ('BEARS', (245, 185, 30), (150, 30, 20)), ('BALLS', (20, 150, 140), (255, 250, 210)), ('TRAINS', (30, 110, 60), (255, 230, 90)), ('BLOCKS', (210, 60, 120), (255, 255, 255)), ('DOLLS', (150, 80, 180), (255, 240, 180)), ('GIFTS', (190, 20, 30), (255, 255, 255))]
for i, (t, bg, fg) in enumerate(W): cell(d, 0, i * 128, 512, 128, t, bg, fg, line=fg, k=.70)
for i in range(16): cell(d, 512 + (i % 2) * 128, (i // 2) * 128, 128, 128, 'AISLE\n%d' % ((25, 25, 24, 25, 25, 26, 25, 25)[i % 8]), (255, 255, 255), (200, 24, 30), k=.36, line=(200, 24, 30))
cell(d, 768, 0, 256, 128, 'EXIT', (6, 60, 26), (120, 255, 160), k=.7, f='ariblk.ttf'); cell(d, 768, 128, 256, 256, 'SALE', (255, 214, 40), (200, 20, 20), k=.42); cell(d, 768, 384, 256, 256, 'MERRY\nCHRISTMAS', (170, 14, 24), (255, 255, 255), k=.2, line=(255, 220, 90)); cell(d, 768, 640, 256, 256, 'LOOK\nINSIDE!', (20, 70, 170), (255, 236, 90), k=.27, line=(255, 236, 90)); cell(d, 768, 896, 256, 128, 'DO NOT\nTOUCH', (255, 255, 255), (30, 30, 30), k=.34, f='arialbd.ttf'); C['signs'] = np.asarray(im).astype(float) / 255
# price tags along the shelf edge: 1.2 m per width, 8 rows of colours
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); g = np.random.default_rng(5); PC = [(200, 24, 30), (245, 185, 30), (20, 90, 180), (20, 150, 140), (225, 90, 140), (60, 150, 60), (240, 120, 30), (240, 236, 220)]
for i, c in enumerate(PC):
    y0 = i * 128; d.rectangle((0, y0, N, y0 + 127), fill=c); x = 20
    while x < N - 90: w = 74; d.rectangle((x, y0 + 14, x + w, y0 + 113), fill=(252, 250, 240)); p = g.integers(1, 40); d.text((x + 8, y0 + 34), '%d' % p, font=font('ariblk.ttf', 40), fill=(200, 20, 20)); d.text((x + 8 + 25 * len(str(p)), y0 + 34), '25', font=font('arialbd.ttf', 18), fill=(200, 20, 20)); [d.line((x + 8 + 3 * q, y0 + 92, x + 8 + 3 * q, y0 + 106), fill=(20, 20, 20), width=int(g.integers(1, 3))) for q in range(18)]; x += int(g.integers(95, 240))
C['tags'] = np.asarray(im).astype(float) / 255
# wrapping paper 4 x 4, the first one is the red box with the golden star
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); g = np.random.default_rng(8)
def star(cx, cy, r, c, a0=-90): d.polygon([(cx + (r if i % 2 == 0 else r * .40) * np.cos(np.radians(a0 + 36 * i)), cy + (r if i % 2 == 0 else r * .40) * np.sin(np.radians(a0 + 36 * i))) for i in range(10)], fill=c)
WP = [('one', (176, 14, 22), (240, 190, 70)), ('plain', (176, 14, 22), None), ('stripe', (30, 110, 60), (240, 236, 220)), ('dots', (20, 80, 170), (250, 250, 250)), ('stripe', (200, 24, 34), (250, 246, 236)), ('stars', (24, 40, 110), (250, 214, 90)), ('dots', (245, 185, 40), (200, 30, 30)), ('trees', (236, 232, 216), (30, 110, 60)), ('check', (225, 90, 140), (250, 236, 240)), ('plain', (30, 120, 70), None), ('stars', (190, 24, 34), (250, 246, 236)), ('check', (60, 150, 170), (240, 250, 250)), ('dots', (110, 60, 160), (250, 220, 90)), ('stripe', (240, 120, 40), (255, 240, 210)), ('trees', (170, 20, 30), (246, 240, 226)), ('plain', (240, 200, 70), None)]
for i, (kd, a, b) in enumerate(WP):
    x0, y0 = (i % 4) * 256, (i // 4) * 256; t = Image.new('RGB', (256, 256), a); dd = d; d = ImageDraw.Draw(t)
    if kd == 'one': star(128, 134, 78, b)
    if kd == 'stripe': [d.rectangle((q * 32, 0, q * 32 + 15, 256), fill=b) for q in range(8)]
    if kd == 'dots': [d.ellipse((x * 42 + (y % 2) * 21 - 9, y * 32 - 9, x * 42 + (y % 2) * 21 + 9, y * 32 + 9), fill=b) for x in range(8) for y in range(9)]
    if kd == 'stars': [star(x * 52 + (y % 2) * 26, y * 44, 15, b, g.uniform(0, 72)) for x in range(6) for y in range(7)]
    if kd == 'trees': [d.polygon([(x * 52 + (y % 2) * 26, y * 52 - 18), (x * 52 + (y % 2) * 26 - 13, y * 52 + 14), (x * 52 + (y % 2) * 26 + 13, y * 52 + 14)], fill=b) for x in range(6) for y in range(6)]
    if kd == 'check': [d.rectangle((x * 32, y * 32, x * 32 + 31, y * 32 + 31), fill=b) for x in range(8) for y in range(8) if (x + y) % 2]
    im.paste(t, (x0, y0)); d = dd
C['wrap'] = np.asarray(im).astype(float) / 255
# letter blocks 4 x 4
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); BC = [(200, 30, 34), (20, 90, 180), (30, 130, 70), (240, 170, 30)]
for i in range(16): x0, y0 = (i % 4) * 256, (i // 4) * 256; c = BC[(i + i // 4) % 4]; cell(d, x0, y0, 256, 256, 'ABCDEFGHTOYSMERX'[i], (238, 214, 164), c, k=.8); d.rectangle((x0 + 12, y0 + 12, x0 + 243, y0 + 243), outline=c, width=16)
C['blocks'] = np.asarray(im).astype(float) / 255
# posters on the shelf ends 4 x 2 (each .9 x 1.4 m)
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); E = [('BIG\nTOY\nSALE', (200, 24, 30), (255, 222, 60)), ('ALL\nABOARD', (30, 110, 60), (255, 236, 200)), ('LOOK\nUP!', (20, 70, 170), (255, 236, 90)), ('MERRY\nXMAS', (170, 14, 24), (255, 255, 255)), ('HUG\nME', (245, 185, 30), (150, 30, 20)), ('PLAY\nFOREVER', (20, 150, 140), (255, 250, 210)), ('NO\nEXIT\nNEEDED', (210, 60, 120), (255, 255, 255)), ('WISH\nLIST', (90, 60, 160), (255, 226, 120))]
for i, (t, bg, fg) in enumerate(E):
    x0, y0 = (i % 4) * 256, (i // 4) * 512; cell(d, x0, y0, 256, 512, t, bg, fg, k=.26, line=fg); [star(x0 + g.uniform(30, 226), y0 + (g.uniform(40, 110) if q % 2 else g.uniform(400, 470)), g.uniform(8, 20), fg, g.uniform(0, 72)) for q in range(7)]
C['ends'] = np.asarray(im).astype(float) / 255
if __name__ == '__main__':
    A = np.zeros((len(TEX), N, N, 4), 'u1'); A[..., 3] = 255; B = np.zeros((len(TEX), N, N, 4), 'u1'); B[..., :3] = (128, 128, 255); B[..., 3] = 255
    for i, n in enumerate(TEX):
        if n in C: A[i, ..., :3] = np.clip(C[n] * 255 + .5, 0, 255)[::-1]
        else: print('missing', n)
        if n in Nm: B[i, ..., :3] = np.clip(Nm[n] * 127.5 + 128, 0, 255)[::-1]
    np.save('tex/color.npy', A); np.save('tex/normal.npy', B); Q = np.full((len(ASSET), 2048, 2048, 4), 255, 'u1'); R = np.zeros((len(ASSET), 1024, 1024, 4), 'u1'); R[..., 1] = 90; R[..., 3] = 255
    for i, n in enumerate(ASSET):
        if os.path.exists(SX + n + '.npz'): z = np.load(SX + n + '.npz'); Q[i] = z['col']; R[i] = z['mr']; R[i, ..., 2] = 0
        elif os.path.exists(f'img/{n}_mr.png'): Q[i, ..., :3] = np.asarray(Image.open(f'img/{n}.jpg')); R[i, ..., :3] = np.asarray(Image.open(f'img/{n}_mr.png')); R[i, ..., 2] = 0
        elif glob.glob(f'img/{n}/*.*g'): Q[i, ..., :3] = np.asarray(Image.open(glob.glob(f'img/{n}/*.*g')[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS))[::-1]
        else: print('missing', n)
    np.save('tex/asset.npy', Q); np.save('tex/asset_mr.npy', R); o = Image.new('RGB', (6 * 300, 3 * 300)); [o.paste(Image.fromarray(A[i, ::-1, :, :3]).resize((296, 296)), ((i % 6) * 300, i // 6 * 300)) for i in range(len(TEX))]; o.save('log/tex.jpg', quality=88); print('ok')
