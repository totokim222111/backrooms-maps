"""tex.py: 2048 px layers (sRGB + alpha) and normals"""
import numpy as np, glob, os; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from scipy import ndimage as nd; from mats import TEX
N = 2048; F = 'C:/Windows/Fonts/'; rng = np.random.default_rng(4); OLD = 'tex_in/'
HOLD = dict(brick=(.42,.20,.14), rug=(.42,.07,.07), night=(.10,.16,.34), plaid=(.45,.08,.08), bark=(.20,.15,.11))
def pic(n, size=(N, N)):
    if not glob.glob(f'img/{n}/*.*g'): print('no picture yet:', n); return np.ones((N, N, 3), 'f4') * np.array(HOLD[n], 'f4') * (1 + .1 * noise(20, 3, 3)[..., None])
    return np.asarray(Image.open(glob.glob(f'img/{n}/*.*g')[0]).convert('RGB').resize(size, Image.LANCZOS)).astype('f4') / 255
def old(n): return np.asarray(Image.open(OLD + n + '.jpg').convert('RGB')).astype('f4') / 255
def tile(a, k=200, flat=300):
    g = np.stack([nd.zoom(nd.gaussian_filter(a[::8, ::8, i], flat / 8, mode='nearest'), 8, order=1) for i in range(3)], -1); a = a * (a.mean((0, 1)) / np.maximum(g, .02)); w = np.ones(N, 'f4'); r = np.linspace(0, 1, k); w[:k] = r; w[-k:] = r[::-1]
    for ax in (0, 1): b = np.roll(a, N // 2, ax); W = w[:, None, None] if ax == 0 else w[None, :, None]; a = a * W + b * (1 - W)
    return np.clip(a, 0, 1)
def noise(s, seed=0, oct=4):
    g = np.random.default_rng(seed); o = np.zeros((N // 2, N // 2), 'f4')
    for i in range(oct): t = s / 2 / 2 ** i; q = nd.gaussian_filter(g.standard_normal((N // 2, N // 2)).astype('f4'), t, mode='wrap'); o += q / q.std() / 1.8 ** i
    o = nd.zoom(o, 2, order=1, mode='grid-wrap', grid_mode=True); return (o - o.mean()) / o.std()
def nrm(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def hp(a, s): h = a.mean(-1) if a.ndim == 3 else a; return h - nd.gaussian_filter(h, s, mode='wrap')
def font(n, s): return ImageFont.truetype(F + n, s)
C, Nm, Al = {}, {}, {}; y, x = (np.mgrid[0:N, 0:N] / N).astype('f4')
C['wall'] = old('wallb_real'); Nm['wall'] = old('wallb_nrm') * 2 - 1; C['carpet'] = old('carpet_real'); Nm['carpet'] = old('carpet_nrm') * 2 - 1
c = old('ceil_real'); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * .6; j = np.clip((e - .008) / .003, 0, 1)[..., None]; C['ceil'] = c * j + np.array([.62, .58, .48], 'f4') * (1 - j) * np.clip(.55 + e[..., None] * 60, 0, 1); q = old('ceil_nrm') * 2 - 1; Nm['ceil'] = q * j + np.array([0, 0, 1.], 'f4') * (1 - j)
C['brick'] = tile(pic('brick'), 60); Nm['brick'] = nrm(nd.gaussian_filter(C['brick'].mean(-1), 2.), 7.); C['bark'] = tile(pic('bark')); Nm['bark'] = nrm(hp(C['bark'], 30), 9.)
C['rug'] = pic('rug'); C['night'] = pic('night'); C['plaid'] = tile(pic('plaid'), 120)
o = np.zeros((N, N, 3), 'f4'); h = np.zeros((N, N), 'f4'); R = 7; s = N / R                                                              # planks of oak
for i in range(R):
    off = rng.integers(0, N); xs = np.r_[0, np.sort(rng.choice(np.arange(500, N - 500, 90), 1)), N]; ya, yb = int(i * s), int((i + 1) * s)
    for p in range(2): L = np.arange(xs[p], xs[p + 1]); g = nd.gaussian_filter(rng.standard_normal((yb - ya, len(L))), (1.3, 130)); g /= g.std(); w = nd.gaussian_filter(rng.standard_normal((yb - ya, len(L))), (26, 260)); w /= w.std(); r = np.sin((np.arange(yb - ya)[:, None] / 26 + w * 2.2)); c = np.array([.40, .225, .115]) * rng.uniform(.80, 1.18); z = c * (1 + .07 * g + .11 * r)[..., None]; z[:3] *= .4; z[:, :3] *= .4; o[ya:yb, (L + off) % N] = z; h[ya:yb, (L + off) % N] = g * .06 + r * .05
C['wood'] = np.clip(o, 0, 1); Nm['wood'] = nrm(h, 1.2)
hb = np.abs(((x * 48) % 2) - 1); wv = np.sin(2 * np.pi * (y * 144 + hb * 1.5)); fz = noise(2.4, 31, 3); C['wool'] = np.clip(.80 + .13 * wv + .07 * fz + .03 * noise(10, 32, 3), 0, 1)[..., None] * np.ones(3, 'f4'); Nm['wool'] = nrm(.5 * wv + .35 * fz, .8)
tw = np.sin(2 * np.pi * (x * 120 + y * 120)); C['twill'] = np.clip(.86 + .09 * tw + .04 * noise(4, 33, 3), 0, 1)[..., None] * np.ones(3, 'f4'); Nm['twill'] = nrm(tw, .45)
u, v = (x * 16) % 1, (y * 22) % 1; a = np.abs(u - .5) * 2; k = np.exp(-((v - .5 - .38 * (a - .5)) ** 2) / .06) * np.clip(1.15 - np.abs(a - .5) * 2.2, 0, 1); k = nd.gaussian_filter(k, 3, mode='wrap'); k /= k.max(); C['knit'] = np.clip(.34 + .62 * k + .04 * fz, 0, 1)[..., None] * np.ones(3, 'f4'); Nm['knit'] = nrm(k * 16 + fz * .4, .5)
fo = .5 + .5 * np.sin(2 * np.pi * x * 5 + .6 * np.sin(2 * np.pi * x * 2)); C['curtain'] = np.clip(np.array([.46, .035, .045]) * (.92 + .10 * wv + .05 * fz)[..., None], 0, 1); Nm['curtain'] = nrm(.4 * wv, .5)
st = noise(160, 51, 5); C['stone'] = np.clip(np.array([.30, .285, .27]) * (1 + .14 * st + .05 * noise(3, 52, 2))[..., None], 0, 1); Nm['stone'] = nrm(st + .3 * noise(6, 53, 3), 1.2); C['soot'] = C['stone'] * .3
pr = ((x * 40) % 1 - .5) ** 2 + ((y * 20) % 1 - .5) ** 2; C['panel'] = np.clip(.72 + .20 * np.sqrt(pr) - .10 * np.exp(-((x - .5) / .20) ** 2) - .25 * np.exp(-np.minimum(y, 1 - y) / .03), 0, 1)[..., None] * np.array([1, .96, .84], 'f4')
# paper snowflakes, four of them; alpha cuts them out
im = Image.new('L', (N, N), 0)
for q in range(4):
    g = np.random.default_rng(90 + q); w = Image.new('L', (N // 2, N // 2), 0); d = ImageDraw.Draw(w); c = N // 4; Rr = N // 4 - 40; pts = []; d.regular_polygon((c, c, Rr), 12 if q % 2 else 6, fill=255, rotation=15)
    for t in range(26):
        r0, a0, sz = g.uniform(.12, 1.0) * Rr, g.uniform(-.24, .24), g.uniform(.05, .13) * Rr; shp = g.integers(0, 3)
        for z in range(6):
            for sg in (-1, 1):
                a_ = z * np.pi / 3 + sg * a0; px, py = c + r0 * np.cos(a_), c + r0 * np.sin(a_); ca, sa = np.cos(z * np.pi / 3), np.sin(z * np.pi / 3); P = [(1, 0), (0, .55), (-1, 0), (0, -.55)] if shp == 0 else [(.8, .8), (-.8, 0), (.8, -.8)] if shp == 1 else [(np.cos(b_), np.sin(b_) * .8) for b_ in np.linspace(0, 6.28, 14)]; d.polygon([(px + sz * (ca * p0 - sa * p1 * sg), py + sz * (sa * p0 + ca * p1 * sg)) for p0, p1 in P], fill=0)
    im.paste(w, ((q % 2) * N // 2, (q // 2) * N // 2))
C['flake'] = np.full((N, N, 3), .93, 'f4'); Al['flake'] = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))) / 255.
# prints of a big boot: snow pressed into the sole's pattern, melting into the carpet; left half: a fresh one, right half: a wet one
X_, Y_ = (x * 2) % 1, y; cx = .5 + .035 * np.sin((Y_ - .2) * 5); wd = np.interp(Y_, [0, .06, .16, .30, .44, .52, .62, .78, .90, .97, 1], [0, .13, .205, .225, .19, .165, .16, .185, .175, .11, 0]); foot = np.clip((wd - np.abs(X_ - cx)) / .012, 0, 1) * ((Y_ > .04) & (Y_ < .985)); bars = (np.sin(2 * np.pi * (Y_ * 13 + .7 * np.abs(X_ - .5))) > -.25); heel = (Y_ > .585) & (Y_ < .615); n1, n2 = noise(26, 61, 4), noise(120, 62, 4); clump = np.clip((n1 * .5 + .62 + n2 * .35) * 2.2, 0, 1) * bars * (~heel) * foot; wet = np.clip(nd.gaussian_filter(foot, 26) * 1.6 + .20 * n2 * foot, 0, 1)
left = x < .5; al = np.where(left, np.maximum(clump, wet * .55), wet * .62); col = np.where((left & (clump > .02))[..., None], np.array([.74, .80, .88]) * (clump[..., None] * .75 + .25), np.array([.045, .035, .022])); C['prints'] = np.clip(col, 0, 1).astype('f4'); Al['prints'] = np.clip(al, 0, .97)
# paper things: gift tag, tape label, digits of the video recorder, cartridge
im = Image.new('RGB', (N, N), (228, 214, 182)); d = ImageDraw.Draw(im); ink = (52, 34, 30)
def box(x0, y0, w, h, bg): d.rectangle((x0, y0, x0 + w - 1, y0 + h - 1), fill=bg)
box(0, 0, 1024, 640, (232, 218, 186)); d.rectangle((26, 26, 997, 613), outline=(150, 30, 34), width=6); t = font('georgiab.ttf', 68); d.text((90, 84), 'TO:', font=t, fill=(120, 22, 28)); d.text((90, 254), 'ADDRESS:', font=t, fill=(120, 22, 28)); hw = font('segoepr.ttf', 104) if os.path.exists(F + 'segoepr.ttf') else font('comic.ttf', 100); d.text((270, 34), 'you', font=hw, fill=ink); d.text((520, 228), 'unknown', font=font('segoepr.ttf', 78), fill=ink); [d.line((90, 200 + i * 172, 930, 200 + i * 172), fill=(176, 150, 118), width=3) for i in (0, 1)]; d.text((110, 410), 'looked everywhere.', font=font('segoepr.ttf', 78), fill=ink)
box(1024, 0, 1024, 320, (236, 230, 214)); d.rectangle((1040, 16, 2031, 70), fill=(176, 34, 38)); d.text((1080, 104), 'LEVEL 0', font=font('segoeprb.ttf', 84), fill=(30, 34, 80)); d.text((1620, 122), 'Dec. 24', font=font('segoepr.ttf', 70), fill=(30, 34, 80)); [d.line((1070, 270 + i * 24, 1990, 270 + i * 24), fill=(170, 176, 196), width=3) for i in range(2)]
def seg(x0, y0, w, h, s):
    D = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ':': ''}; k = w * .17; cwx = x0
    for ch in s:
        if ch == ':': d.rectangle((cwx + 6, y0 + h * .28, cwx + 6 + k, y0 + h * .28 + k), fill=on); d.rectangle((cwx + 6, y0 + h * .66, cwx + 6 + k, y0 + h * .66 + k), fill=on); cwx += w * .5; continue
        X0, X1, Y0, Y1 = cwx, cwx + w * .8, y0, y0 + h; ym = (Y0 + Y1) / 2; S = dict(a=(X0 + k, Y0, X1 - k, Y0 + k), g=(X0 + k, ym - k / 2, X1 - k, ym + k / 2), d=(X0 + k, Y1 - k, X1 - k, Y1), f=(X0, Y0 + k, X0 + k, ym - k / 2), b=(X1 - k, Y0 + k, X1, ym - k / 2), e=(X0, ym + k / 2, X0 + k, Y1 - k), c=(X1 - k, ym + k / 2, X1, Y1 - k))
        for g_ in 'abcdefg': d.rectangle(S[g_], fill=on if g_ in D[ch] else (3, 9, 9))
        cwx += w
on = (60, 255, 210)
for i, s_ in enumerate(('12:00', '--:--', '00:00', '12:25')): box(1024 + (i % 2) * 512, 320 + (i // 2) * 160, 512, 160, (2, 7, 7)); seg(1024 + (i % 2) * 512 + 60, 320 + (i // 2) * 160 + 24, 92, 112, s_)
box(0, 640, 512, 512, (214, 60, 40)); d.polygon([(256, 690), (400, 1060), (112, 1060)], fill=(250, 220, 120)); d.ellipse((190, 860, 330, 1000), fill=(40, 60, 120)); box(512, 640, 512, 512, (30, 32, 40)); [d.rectangle((540 + i * 60, 680, 570 + i * 60, 1110), fill=(60, 62, 72)) for i in range(8)]
cx, cy, r = 512, 1650, 360; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 230, 206), outline=(120, 90, 50), width=8)       # face of the mantel clock
for i in range(12): a_ = np.radians(i * 30 - 90); tx = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][i]; f_ = font('georgiab.ttf', 62); b = d.textbbox((0, 0), tx, font=f_); d.text((cx + 280 * np.cos(a_) - (b[2] + b[0]) / 2, cy + 280 * np.sin(a_) - (b[3] + b[1]) / 2), tx, font=f_, fill=(34, 24, 18))
for i in range(60): a_ = np.radians(i * 6); d.line((cx + 338 * np.cos(a_), cy + 338 * np.sin(a_), cx + (350 if i % 5 else 326) * np.cos(a_), cy + 350 * np.sin(a_)) if i % 5 else (cx + 326 * np.cos(a_), cy + 326 * np.sin(a_), cx + 350 * np.cos(a_), cy + 350 * np.sin(a_)), fill=(34, 24, 18), width=3 if i % 5 else 7)
w_ = np.zeros((N, N), 'f4'); g_ = np.random.default_rng(77)                                         # snow in the air: soft flakes of 5 to 11 mm on 1.9 m
for _ in range(620):
    x_, y_, r_ = g_.uniform(0, N), g_.uniform(0, N), g_.uniform(2.6, 6.); q_ = int(r_ + 4); yy, xx = np.mgrid[-q_:q_ + 1, -q_:q_ + 1]; k_ = np.clip((r_ - np.hypot(xx - x_ % 1, (yy - y_ % 1) * g_.uniform(.8, 1.2))) / 1.8 + .5, 0, 1) * g_.uniform(.55, 1.); ii = (int(y_) + yy) % N, (int(x_) + xx) % N; w_[ii] = np.maximum(w_[ii], k_)
C['snow'] = w_[..., None] * np.ones(3, 'f4')
C['signs'] = np.asarray(im).astype('f4') / 255
def crayon():                                                                                                                             # a child's drawings, framed: a house, a tree, two people holding hands, a big red one waving
    w = Image.new('RGB', (N, N), (238, 232, 216)); d = ImageDraw.Draw(w); g = np.random.default_rng(7)
    def ln(P, c, wd=14):
        for r_ in range(3): d.line([(a + g.normal(0, 4), b + g.normal(0, 4)) for a, b in P], fill=c, width=wd, joint='curve')
    ln([(120, 860), (900, 860)], (90, 140, 70)); ln([(180, 850), (180, 520), (520, 520), (520, 850)], (200, 150, 40)); ln([(150, 530), (350, 330), (550, 530)], (170, 50, 40)); ln([(300, 850), (300, 680), (400, 680), (400, 850)], (110, 70, 40)); [ln([(700, 200 + i * 130), (600 - i * 20, 340 + i * 130), (820 + i * 20, 340 + i * 130), (700, 200 + i * 130)], (40, 120, 60)) for i in range(4)]
    d.ellipse((1500, 1180, 1660, 1340), outline=(60, 60, 60), width=12); ox = 1024
    for px, sc, cc in ((260, 1., (60, 80, 160)), (430, 1., (90, 60, 130)), (760, 2.1, (200, 30, 34))): yb = 900; hh = 260 * sc; d.ellipse((ox + px - 34 * sc, yb - hh - 60 * sc, ox + px + 34 * sc, yb - hh + 8 * sc), outline=cc, width=12); ln([(ox + px, yb - hh), (ox + px, yb - 90 * sc)], cc, 18); ln([(ox + px, yb - 90 * sc), (ox + px - 40 * sc, yb)], cc); ln([(ox + px, yb - 90 * sc), (ox + px + 40 * sc, yb)], cc); ln([(ox + px - 80 * sc, yb - 170 * sc), (ox + px, yb - 200 * sc), (ox + px + 80 * sc, yb - (170 if sc < 2 else 300) * sc)], cc)
    ln([(1080, 905), (1980, 905)], (150, 150, 160)); [d.ellipse((g.uniform(0, N), g.uniform(1024, N)) * 1 + (0, 0), fill=None) if False else None for _ in range(1)]
    for i in range(5): ln([(120 + i * 180, 1980), (120 + i * 180, 1180 + i * 60)], (214, 178, 40), 40)
    for i in range(7): ln([(1150 + i * 120, 1500), (1180 + i * 120, 1700), (1120 + i * 120, 1900)], (70, 90, 170))
    return np.asarray(w.filter(ImageFilter.GaussianBlur(1.5))).astype('f4') / 255
C['photo'] = np.clip(crayon() * (1 + .03 * fz)[..., None], 0, 1)
rb = np.abs(np.sin(np.pi * x * 40)) ** .55; pl = noise(2.4, 71, 3); wr = noise(120, 72, 4); C['cord'] = np.clip(.34 + .58 * rb * (1 + .10 * pl) + .06 * wr, 0, 1)[..., None] * np.ones(3, 'f4'); Nm['cord'] = nrm(rb * 5. + .5 * pl, 1.)          # corduroy, ribs of 4 mm
A = np.zeros((len(TEX), N, N, 4), 'u1'); B = np.zeros((len(TEX), N, N, 4), 'u1'); B[..., :2] = 128; B[..., 2] = 255
for i, n in enumerate(TEX):
    A[i, ..., :3] = (np.clip(C[n][::-1], 0, 1) * 255 + .5).astype('u1'); A[i, ..., 3] = 255 if n not in Al else (np.clip(Al[n][::-1], 0, 1) * 255).astype('u1')
    if n in Nm: B[i, ..., :3] = np.clip(Nm[n][::-1] * 127.5 + 128, 0, 255).astype('u1')
np.save('tex/color.npy', A); np.save('tex/normal.npy', B); s = Image.new('RGB', (7 * 250, 3 * 250))
for i in range(len(TEX)): s.paste(Image.fromarray(A[i, ::-1, :, :3]).resize((245, 245)), ((i % 7) * 250, (i // 7) * 250))
s.save('log/tex.jpg', quality=88); print(len(TEX), 'layers')
