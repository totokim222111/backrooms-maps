"""tex.py: 2048 px layers (sRGB + alpha) and normals of the folded town. Pictures in img/, the rest is computed"""
import numpy as np, os; from PIL import Image; from scipy import ndimage as nd; from mats import TEX
N = 2048; rng = np.random.default_rng(4); y, x = (np.mgrid[0:N, 0:N] / N).astype('f4'); C, Nm, Al = {}, {}, {}
def pic(n, size=(N, N), box=None): im = Image.open(f'img/{n}.png').convert('RGB'); im = im.crop(box) if box else im; return np.asarray(im.resize(size, Image.LANCZOS)).astype('f4') / 255
def flat(a, k): g = np.stack([nd.zoom(nd.gaussian_filter(a[::8, ::8, i], k / 8, mode='nearest'), 8, order=1) for i in range(3)], -1); return np.clip(a * (a.mean((0, 1)) / np.maximum(g, .02)), 0, 1)
def tile(a, k=160, fl=300, ax=(0, 1)):
    if fl: a = flat(a, fl)
    w = np.ones(N, 'f4'); r = np.linspace(0, 1, k); w[:k] = r; w[-k:] = r[::-1]
    for q in ax: b = np.roll(a, N // 2, q); W = w[:, None, None] if q == 0 else w[None, :, None]; a = a * W + b * (1 - W)
    return np.clip(a, 0, 1)
def noise(s, seed=0, oct=4):
    g = np.random.default_rng(seed); o = np.zeros((N // 2, N // 2), 'f4')
    for i in range(oct): t = s / 2 / 2 ** i; q = nd.gaussian_filter(g.standard_normal((N // 2, N // 2)).astype('f4'), t, mode='wrap'); o += q / q.std() / 1.8 ** i
    o = nd.zoom(o, 2, order=1, mode='grid-wrap', grid_mode=True); return (o - o.mean()) / o.std()
def nrm(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
hp = lambda a, s: (lambda h: h - nd.gaussian_filter(h, s, mode='wrap'))(a.mean(-1) if a.ndim == 3 else a)
def rows(n, want, seam=True):
    """picture of courses -> exactly `want` courses in the layer, a dark joint at the lower edge (v = 0)"""
    a = pic(n); p = hp(a, 60).mean(1); p = p - p.mean(); L = np.arange(60, 420); ac = np.array([np.dot(p[:-l], p[l:]) / (N - l) for l in L]); l0 = L[np.argmax(ac)]; f = np.abs(np.fft.rfft(p * np.hanning(N), 8 * N)); k = np.arange(len(f)) / 8; m = (k > N / l0 * .85) & (k < N / l0 * 1.15); per = N / k[m][np.argmax(f[m])]; ph = np.array([p[(np.arange(int((N - o) / per)) * per + o).astype(int)].mean() for o in range(int(per))]); o = int(np.argmin(nd.gaussian_filter(ph, 2, mode='wrap'))); n_ = int((N - o) / per); n_ = min(n_, want); im = Image.fromarray((a * 255).astype('u1')).crop((0, o, N, int(round(o + n_ * per)))); b = np.asarray(im.resize((N, int(round(N * n_ / want))), Image.LANCZOS)).astype('f4') / 255; b = np.concatenate([b] * 3)[:N] if len(b) < N else b[:N]; print(n, 'courses', round(N / per, 2), '->', want, 'joint at', o); return tile(b, 160, 260, (1,))
c = rows('t_clap', 10); C['clap'] = np.clip(c / c.mean((0, 1)) * .70, 0, 1); C['brick'] = rows('t_brick', 12); Nm['brick'] = nrm(nd.gaussian_filter(C['brick'].mean(-1), 2.), 6.); C['shingle'] = rows('t_shingle', 10); Nm['shingle'] = nrm(nd.gaussian_filter(C['shingle'].mean(-1), 2.), 8.)
C['asphalt'] = tile(pic('t_asphalt')); Nm['asphalt'] = nrm(nd.gaussian_filter(hp(C['asphalt'], 14), 1.2), 5.); C['slab'] = flat(pic('t_slab'), 400); Nm['slab'] = nrm(nd.gaussian_filter(C['slab'].mean(-1), 2.5), 6.); q = pic('t_lawn'); l = q.mean(-1); w = np.clip((nd.gaussian_filter(l, 3) - .47) / .10, 0, 1) * np.clip((.24 - nd.gaussian_filter(q.max(-1) - q.min(-1), 6)) / .06, 0, 1); w = np.clip(nd.gaussian_filter(nd.grey_dilation(w, 41), 9) * 1.4, 0, 1)          # the snow of the picture would come back every two metres: grass from other places goes over it, snow is laid as a thing of its own
for sy, sx in ((311, 97), (-420, 530), (760, -240), (150, 890), (-810, -610), (980, 340), (-230, -930), (560, 700)): b, v = np.roll(q, (sy, sx), (0, 1)), np.roll(w, (sy, sx), (0, 1)); f = np.clip((w - .25) / .2, 0, 1) * np.clip((.35 - v) / .2, 0, 1); q = q * (1 - f[..., None]) + b * f[..., None]; w = np.maximum(w * (1 - f), 0)
print('snow left in the lawn', float((w > .3).mean())); q = tile(q, 90, 160); q = np.clip(q + (q - np.stack([nd.gaussian_filter(q[..., i], 24, mode='wrap') for i in range(3)], -1)) * .35, 0, 1); l = q.mean(-1, keepdims=True); q = np.clip(l + (q - l) * .58, 0, 1); C['lawn'] = np.clip((.5 * q + 1.1 * q * q / q.mean()) / 1.55 * np.array([.92, .86, .92]), 0, 1); print('lawn', C['lawn'].mean((0, 1))); Nm['lawn'] = nrm(nd.gaussian_filter(hp(C['lawn'], 30), 1.5), 8.)
C['plaster'] = tile(pic('t_plaster'), 160, 0); C['floral'] = tile(pic('wall_floral'), 60, 0); C['town'] = pic('wall_town'); C['carpet'] = tile(pic('t_carpet')); Nm['carpet'] = nrm(nd.gaussian_filter(hp(C['carpet'], 20), 1.2), 7.)
R1 = [(24, 16, 238, 212), (282, 22, 494, 210), (534, 20, 748, 212), (28, 272, 240, 466), (276, 270, 496, 470), (532, 272, 752, 476)]; R2 = [(28, 20, 234, 226), (280, 20, 488, 228), (538, 20, 744, 226), (28, 276, 234, 484), (280, 276, 488, 486), (540, 276, 744, 484)]; CU = [(k % 3 * 256 + 5, k // 3 * 256 + 6, k % 3 * 256 + 251, k // 3 * 256 + 250) for k in range(6)]
for n, src, B in (('rooms1', 'rooms1', R1), ('rooms2', 'rooms2', R2), ('curtains', 'curtains', CU)):
    o = np.zeros((N, N, 3), 'f4'); w = [0, 683, 1365, 2048]
    for k, b in enumerate(B): i, j = k % 3, k // 3; o[j * 1024:(j + 1) * 1024, w[i]:w[i + 1]] = pic(src, (w[i + 1] - w[i], 1024), tuple(2 * q for q in b))
    C[n] = o
C['doors'] = pic('doors'); Nm['doors'] = nrm(nd.gaussian_filter(C['doors'].mean(-1), 2.), 2.5)
v = 1 - y; bk = noise(5, 41, 4); fur = np.abs(np.sin(np.pi * (x * 14 + .35 * noise(60, 42, 3)))) ** .6; C['bark'] = np.clip(np.array([.235, .195, .165]) * (.55 + .75 * fur * (1 + .15 * bk))[..., None], 0, 1); Nm['bark'] = nrm(fur * 8 + bk * .8, 1.)
o = np.zeros((N, N, 3), 'f4'); h = np.zeros((N, N), 'f4'); R = 8; s = N // R                                      # planks
for i in range(R): g = nd.gaussian_filter(rng.standard_normal((s, N)), (1.3, 130), mode=('nearest', 'wrap')); g /= g.std(); w = nd.gaussian_filter(rng.standard_normal((s, N)), (24, 260), mode=('nearest', 'wrap')); w /= w.std(); r = np.sin(np.arange(s)[:, None] / 24 + w * 2.2); z = np.array([.42, .33, .25]) * rng.uniform(.84, 1.14) * (1 + .08 * g + .10 * r)[..., None]; z[:6] *= .25; o[i * s:(i + 1) * s] = z; q = .25 * g + .3 * r; q[:8] -= 14; h[i * s:(i + 1) * s] = q
C['wood'] = np.clip(o, 0, 1); Nm['wood'] = nrm(nd.gaussian_filter(h, 1.), 1.2)
hb = np.abs(((x * 48) % 2) - 1); wv = np.sin(2 * np.pi * (y * 144 + hb * 1.5)); fz = noise(2.4, 31, 3); C['wool'] = np.clip(.80 + .13 * wv + .07 * fz, 0, 1)[..., None] * np.ones(3, 'f4'); Nm['wool'] = nrm(.5 * wv + .35 * fz, .8)
fo = noise(30, 61, 5); fi = noise(3, 62, 3); d = np.clip(noise(90, 63, 4) - .9, 0, 1); C['snow'] = np.clip(np.array([.80, .83, .88]) * (1 + .05 * fo + .05 * fi)[..., None] - d[..., None] * np.array([.38, .42, .48]), .08, .95); Nm['snow'] = nrm(fo * 3 + fi * .9, .8)
w1 = noise(16, 71, 5); w2 = noise(120, 72, 4); C['paint'] = np.clip(np.array([.80, .79, .74]) * (1 + .05 * fi)[..., None], 0, 1); Al['paint'] = np.clip((w1 * .55 + w2 * .45 + 1.35) * 1.6, 0, 1)          # road paint, worn through in patches
fd = .5 + .5 * np.sin(2 * np.pi * x * 5 + .6 * np.sin(2 * np.pi * x * 2)); C['curtain'] = np.clip(np.array([.80, .76, .68]) * (.86 + .10 * fd + .03 * wv + .03 * fz)[..., None], 0, 1); Nm['curtain'] = nrm(.4 * wv, .5)
from PIL import ImageDraw, ImageFont; im = Image.new('RGB', (N, N), (6, 78, 50)); d = ImageDraw.Draw(im)                                # street signs, seven of them: two columns, four rows, each 1024 x 332
for k in range(7):
    X_, Y_ = k % 2 * 1024, k // 2 * 512; d.rounded_rectangle((X_ + 12, Y_ + 12, X_ + 1011, Y_ + 319), 34, outline=(222, 226, 220), width=10); F = lambda z: (lambda f: (f.set_variation_by_name('Bold'), f)[1])(ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', z)); a, b = str(k + 1), ('st', 'nd', 'rd', 'th', 'th', 'th', 'th')[k]; f1, f2 = F(236), F(120); w1, w2, w3 = d.textlength(a, f1), d.textlength(b, f2), d.textlength('ST', f1); q = X_ + (1024 - w1 - w2 - w3 - 78) / 2
    d.text((q, Y_ + 166), a, (232, 236, 230), f1, anchor='lm'); d.text((q + w1 + 8, Y_ + 112), b, (232, 236, 230), f2, anchor='lm'); d.text((q + w1 + w2 + 78, Y_ + 166), 'ST', (232, 236, 230), f1, anchor='lm')
C['signs'] = np.asarray(im).astype('f4') / 255 * np.clip(1 + .035 * noise(40, 91, 4) - .05 * np.clip(noise(5, 92, 3) - 1.2, 0, 1), .6, 1.05)[..., None]
def board():                                                                  # mineral fibre board, 1.2 m: pin holes, worm holes, a rolled coat of off-white paint
    g = np.random.default_rng(77); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for _ in range(3600):                                                     # short worn grooves, mostly along the board, 4 to 18 mm
        l = g.gamma(2.6, 5.) + 5; t = g.normal(np.pi / 2, .55); p = g.random(2) * N; n = 4; q = [p]; w = int(g.integers(1, 4))
        for _ in range(n): t += g.normal(0, .45); q.append(q[-1] + l / n * np.array([np.cos(t), np.sin(t)]))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -60 < p[0] + ox < N + 60 and -60 < p[1] + oy < N + 60: d.line([(float(e[0] + ox), float(e[1] + oy)) for e in q], fill=int(g.integers(150, 256)), width=w, joint='curve')
    fis = np.asarray(im).astype('f4') / 255; h = np.zeros((N, N), 'f4'); k = 21000; p = g.integers(0, N, (k, 2)); r = g.gamma(2.2, .42, k)
    for q in range(3): s = (r > (0, .9, 1.7)[q]); d = np.zeros((N, N), 'f4'); d[p[s, 0], p[s, 1]] = 1; h = np.maximum(h, np.clip(nd.gaussian_filter(d, (.7, 1.0, 1.6)[q], mode='wrap') * (3.0, 5.6, 14.)[q], 0, 1))
    hole = np.clip(np.maximum(h, nd.gaussian_filter(fis, .75, mode='wrap') * 1.1), 0, 1); f = noise(3.2, 106, 2); c = .80 * (1 + .016 * f + .02 * noise(500, 107, 2)) * (1 - .62 * hole); return np.clip(c[..., None] * np.array([1., .992, .965]), 0, 1), nrm(nd.gaussian_filter(-hole, .8, mode='wrap') + .012 * f, 2.2)
C['ceil'], Nm['ceil'] = board()
A = np.zeros((len(TEX), N, N, 4), 'u1'); B = np.zeros((len(TEX), N, N, 4), 'u1'); B[..., :2] = 128; B[..., 2] = 255
for i, n in enumerate(TEX):
    A[i, ..., :3] = (np.clip(C[n][::-1], 0, 1) * 255 + .5).astype('u1'); A[i, ..., 3] = 255 if n not in Al else (Al[n][::-1] * 255).astype('u1')
    if n in Nm: B[i, ..., :3] = np.clip(Nm[n][::-1] * 127.5 + 128, 0, 255).astype('u1')
np.save('tex/color.npy', A); np.save('tex/normal.npy', B); s = Image.new('RGB', (7 * 250, 3 * 250))
for i in range(len(TEX)): s.paste(Image.fromarray(A[i, ::-1, :, :3]).resize((245, 245)), ((i % 7) * 250, (i // 7) * 250))
s.save('log/tex.jpg', quality=88); print(len(TEX), 'layers')
