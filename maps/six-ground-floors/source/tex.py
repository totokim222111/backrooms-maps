"""tex.py: 1024 px layers (sRGB colour + alpha as roughness factor) and a normal layer for the ones with relief"""
import numpy as np, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from mats import TEX
N = 1024; F = 'C:/Windows/Fonts/'; rng = np.random.default_rng(4)
import os; os.makedirs("log", exist_ok=True); os.makedirs("tex", exist_ok=True); os.makedirs("data", exist_ok=True); os.makedirs("assets", exist_ok=True)
def pic(n, size=(N, N)): return np.asarray(Image.open(glob.glob(f'img/{n}/*.*g')[0]).convert('RGB').resize(size, Image.LANCZOS)).astype(float) / 255
def tile(a, k=96):
    """make a photo repeat: cross-fade the borders and flatten slow brightness changes"""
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
def cell(d, x, y, w, h, t, bg, fg, f='COOPBL.TTF', k=.62, line=None):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg)
    if line: d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=line, width=5)
    s = int(h * k)
    while s > 8:
        ft = font(f, s); b = d.multiline_textbbox((0, 0), t, font=ft, align='center', spacing=2)
        if b[2] - b[0] < w * .86 and b[3] - b[1] < h * .8: break
        s -= 2
    d.multiline_text((x + w / 2 - (b[0] + b[2]) / 2, y + h / 2 - (b[1] + b[3]) / 2), t, font=ft, fill=fg, align='center', spacing=2)
C, Nm = {}, {}
for n in ('f_terrazzo', 'f_cosmic', 'f_carpet'): C[n] = tile(pic(n))
def straight(n, k=16):
    """photographs of tiles are not exactly periodic: average colour per tile, redraw with clean joints and the photo's own grain"""
    a = pic(n); s = N // k; o = np.zeros_like(a); h = np.zeros((N, N)); y, x = np.mgrid[0:s, 0:s]; e = np.minimum(np.minimum(x, s - 1 - x), np.minimum(y, s - 1 - y)); J = np.clip((e - 1.5) / 2., 0, 1)
    for i in range(k):
        for j in range(k):
            p = a[i * s:(i + 1) * s, j * s:(j + 1) * s]; c = np.median(p[s // 4:-s // 4, s // 4:-s // 4].reshape(-1, 3), 0); g = rng.normal(0, .012); q = c * (1 + g) + (p - nd.gaussian_filter(p, (6, 6, 0))) * .5; o[i * s:(i + 1) * s, j * s:(j + 1) * s] = q * J[..., None] + np.array([.52, .49, .45]) * (1 - J[..., None]); tx, ty = rng.normal(0, .010, 2); h[i * s:(i + 1) * s, j * s:(j + 1) * s] = np.clip(e / 5., 0, 1) ** .5 + (x * tx + y * ty) * .12
    return np.clip(o, 0, 1), h
for n in ('f_foodtile', 'f_pool'): C[n], h = straight(n); Nm[n] = nrm(h, .9)
h = C['f_carpet'].mean(-1); Nm['f_carpet'] = nrm(h - nd.gaussian_filter(h, 4), 5.)
for n in TEX:
    if n.startswith('w_') or n == 'arcade': C[n] = pic(n)
y, x = np.mgrid[0:N, 0:N] / N
b = np.array([.80, .66, .33]); st = .5 + .5 * np.cos(x * 2 * np.pi * 8); dm = np.abs(((x * 8) % 1) - .5) + np.abs(((y * 6 + (np.floor(x * 8) % 2) * .5) % 1) - .5); C['paper'] = np.clip(b * (1 + .06 * (st - .5) + .10 * (dm < .17) - .07 * (np.abs(dm - .22) < .015))[..., None] * (1 + .035 * noise(90, 1) + .012 * noise(3, 2))[..., None], 0, 1)
k = 16; s = N // k; o = np.zeros((N, N, 3)); h = np.zeros((N, N)); yy, xx = np.mgrid[0:s, 0:s]; e = np.minimum(np.minimum(xx, s - 1 - xx), np.minimum(yy, s - 1 - yy)); J = np.clip((e - 2.) / 2., 0, 1)
for i in range(k):
    for j in range(k): c = np.array([.24, .47, .44]) * rng.uniform(.62, 1.25) + rng.normal(0, .012, 3); o[i * s:(i + 1) * s, j * s:(j + 1) * s] = c * J[..., None] + np.array([.60, .57, .52]) * (1 - J[..., None]); t = rng.normal(0, .02, 2); h[i * s:(i + 1) * s, j * s:(j + 1) * s] = np.clip(e / 5., 0, 1) ** .5 + (xx * t[0] + yy * t[1]) * .15
C['mosaic'] = np.clip(o * (1 + .03 * noise(5, 8))[..., None], 0, 1); Nm['mosaic'] = nrm(h, 1.)
u, w = (x * 3) % 1 - .5, (y * 3) % 1 - .5; hh = (np.cos(u * np.pi) * np.cos(w * np.pi)) ** .35; fine = noise(2.2, 5, 2); C['leather'] = np.clip(np.array([.46, .24, .12]) * (.62 + .42 * hh)[..., None] * (1 + .05 * fine)[..., None], 0, 1); Nm['leather'] = nrm(hh * 14 + fine * .25, .9)
o = np.zeros((N, N, 3)); h = np.zeros((N, N)); R = 12; s = N / R
for i in range(R):
    off = rng.integers(0, N); xs = np.r_[0, np.sort(rng.choice(np.arange(200, N - 200, 40), 2, replace=False)), N]; ya, yb = int(i * s), int((i + 1) * s)
    for p in range(3):
        L = np.arange(xs[p], xs[p + 1]); g = nd.gaussian_filter(rng.standard_normal((yb - ya, len(L))), (1.2, 60)); g /= g.std(); c = np.array([.50, .29, .15]) * rng.uniform(.75, 1.2); z = c * (1 + .10 * g)[..., None]; z[:2] *= .45; z[:, :2] *= .45; o[ya:yb, (L + off) % N] = z
C['wood'] = np.clip(o, 0, 1)
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); cr = (250, 240, 214)
S1 = [('SHOES', (150, 28, 34), cr), ('RECORDS', (24, 26, 60), (255, 190, 60)), ('TOYS', (250, 205, 50), (190, 30, 40)), ('FASHION', cr, (120, 40, 60)), ('TV & HI-FI', (30, 60, 120), (240, 245, 255)), ('BOOKS', (40, 66, 48), (245, 220, 160)), ('SWEETS', (246, 170, 190), (130, 30, 60)), ('LAMPS', (70, 40, 24), (255, 206, 120)), ('PIZZA', (196, 40, 30), (255, 240, 200)), ('PERFUME', (248, 206, 180), (120, 50, 40)), ('PHOTO', (240, 120, 30), (60, 20, 10)), ('PRETZELS', (110, 60, 24), (255, 226, 160)), ('TRAVEL', (20, 110, 130), (240, 250, 240)), ('ICE CREAM', (170, 226, 214), (150, 40, 80)), ('GIFTS', (110, 24, 80), (255, 215, 130)), ('NOODLES', (30, 30, 30), (255, 70, 50))]
for i, (t, bg, fg) in enumerate(S1): cell(d, (i % 2) * 512, (i // 2) * 128, 512, 128, t, bg, fg, ('COOPBL.TTF', 'BAUHS93.TTF', 'BROADW.TTF')[i % 3], .66, fg)
C['signs'] = np.asarray(im) / 255.
im = Image.new('RGB', (N, N)); d = ImageDraw.Draw(im); gb = (28, 84, 78)
cell(d, 0, 0, 1024, 192, 'GROUND FLOOR', gb, cr, 'BAUHS93.TTF', .62, cr); cell(d, 0, 192, 1024, 128, 'INFORMATION', (168, 44, 40), cr, 'BAUHS93.TTF', .66, cr)
for i, (t, bg, fg) in enumerate([('FOOD COURT', (214, 76, 50), cr), ('ARCADE', (20, 16, 40), (255, 90, 200)), ('CAROUSEL', (250, 206, 70), (170, 40, 60)), ('CINEMA', (90, 14, 24), (255, 210, 110)), ('CLOSING IN', (14, 12, 12), (255, 150, 60)), ('TRAIN STOPS HERE', (190, 34, 34), cr)]): cell(d, (i % 2) * 512, 320 + (i // 2) * 128, 512, 128, t, bg, fg, 'BAUHS93.TTF', .6, fg)
d.rectangle((0, 704, 511, 1023), fill=(236, 226, 200)); q = 74                 # the plan of the mall: an unfolded cube, every square is the ground floor
for (cx, cy), cc in zip([(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)], [(222, 90, 70), (240, 190, 70), (70, 140, 130), (90, 120, 180), (190, 120, 170), (110, 160, 90)]): X0, Y0 = 60 + cx * (q + 6), 752 + cy * (q + 6); d.rectangle((X0, Y0, X0 + q, Y0 + q), fill=cc, outline=(60, 50, 40), width=3); ft = font('BAUHS93.TTF', 46); d.text((X0 + 22, Y0 + 12), 'G', font=ft, fill=(255, 250, 235)); d.ellipse((X0 + q - 20, Y0 + q - 20, X0 + q - 8, Y0 + q - 8), fill=(220, 20, 20))
d.text((60, 712), 'YOU ARE HERE', font=font('BAUHS93.TTF', 38), fill=(60, 40, 30)); d.ellipse((330, 722, 350, 742), fill=(220, 20, 20))
d.rectangle((512, 704, 767, 1023), fill=(150, 112, 60))
for i in range(6): cy = 740 + i * 48; d.ellipse((620, cy - 20, 660, cy + 20), fill=(250, 238, 205), outline=(70, 50, 20), width=3); d.text((630, cy - 15), 'G', font=font('BAUHS93.TTF', 28), fill=(60, 30, 20))
cell(d, 768, 704, 256, 160, 'PLEASE\nHOLD ON', (250, 206, 70), (40, 30, 20), 'BAUHS93.TTF', .3, (40, 30, 20)); cell(d, 768, 864, 256, 160, 'CLOSED', (150, 24, 30), cr, 'BAUHS93.TTF', .5, cr)
C['signs2'] = np.asarray(im) / 255.
C['step'] = np.repeat((.30 + .16 * ((np.arange(N) / N * 14) % 1 > .42))[None, :, None], N, 0) * np.array([1, .97, .92]); C['step'][:, :12] = C['step'][:, -12:] = [.85, .62, .12]
C['rubber'] = np.clip(.035 + .01 * noise(20, 3), 0, 1)[..., None] * np.ones(3); sx = np.floor(x * 8) % 2; C['awning'] = np.where(sx[..., None] > 0, np.array([.86, .82, .74]), np.array([.62, .10, .10]))
def poster(i, s=512):
    g = np.random.default_rng(40 + i); yy, xx = np.mgrid[0:s, 0:s] / s; a, b_, c = g.uniform(.1, 1, (3, 3)); z = a * (1 - yy)[..., None] + b_ * yy[..., None]; r = np.hypot(xx - .5, yy - .42); z = np.where((r < .22)[..., None], c, z)
    for k_ in range(5): z = np.where((yy > .6 + k_ * .07 + .03 * np.sin(xx * 9 + k_ * 2 + i))[..., None], b_ * (.9 - k_ * .15), z)
    return z
C['poster'] = np.concatenate([np.concatenate([poster(0), poster(1)], 1), np.concatenate([poster(2), poster(3)], 1)], 0)
bk = noise(60, 11, 5); C['bark'] = np.clip(np.array([.30, .20, .12]) * (1 + .25 * np.sin(y * 2 * np.pi * 14 + bk * .6) + .10 * bk)[..., None], 0, 1)
ch = (np.floor(x * 4) + np.floor(y * 4)) % 2; ed = np.minimum(np.minimum((x * 4) % 1, 1 - (x * 4) % 1), np.minimum((y * 4) % 1, 1 - (y * 4) % 1)) < .006; tz = tile(pic('f_terrazzo')).mean(-1); tz = tz / tz.mean(); C['check'] = np.clip(np.where(ch[..., None] > 0, np.array([.90, .80, .60]), np.array([.50, .20, .22])) * (tz ** 1.0)[..., None] * np.where(ed, .5, 1)[..., None], 0, 1)
gx = np.abs(((x * 6) % 1) - .5); gy = np.abs(((y * 24) % 1) - .5); C['grille'] = np.clip(.25 + .55 * np.maximum(gx < .08, gy > .40), 0, 1)[..., None] * np.ones(3); C['clock'] = np.zeros((N, N, 3))
hx = x * 24; hb = np.abs((hx % 2) - 1); wv = np.sin(2 * np.pi * (y * 72 + hb * 1.5)); fz = noise(1.2, 31, 3); fl = noise(5, 32, 3); C['wool'] = np.clip(.80 + .13 * wv + .07 * fz + .03 * fl, 0, 1)[..., None] * np.ones(3); Nm['wool'] = nrm(.5 * wv + .35 * fz, .55)
tw = np.sin(2 * np.pi * (x * 60 + y * 60)); C['twill'] = np.clip(.86 + .09 * tw + .04 * noise(2, 33, 3), 0, 1)[..., None] * np.ones(3); Nm['twill'] = nrm(tw + .2 * noise(1.5, 34, 2), .30)
A = np.zeros((len(TEX), N, N, 4), 'u1'); B = np.zeros((len(TEX), N, N, 4), 'u1'); B[..., :2] = 128; B[..., 2] = 255
for i, n in enumerate(TEX):
    A[i, ..., :3] = (np.clip(C[n][::-1], 0, 1) * 255 + .5).astype('u1'); A[i, ..., 3] = 255
    if n in Nm: q = Nm[n][::-1]; B[i, ..., :3] = np.clip(q * 127.5 + 128, 0, 255).astype('u1')
np.save('tex/color.npy', A); np.save('tex/normal.npy', B)
s = Image.new('RGB', (10 * 200, 3 * 200))
for i in range(len(TEX)): s.paste(Image.fromarray(A[i, ::-1, :, :3]).resize((200, 200)), ((i % 10) * 200, (i // 10) * 200))
s.save('log/tex.jpg', quality=88); print(len(TEX), 'layers')
