"""tex.py: layers of 1024 px -> tex/color.npy tex/normal.npy, pictures of 2048 px -> tex/asset.npy (row 0 = bottom)"""
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
import mats; from mats import TEX, ASSET
N = 1024; F = 'C:/Windows/Fonts/'; HT = ['asphalt', 'grass', 'concrete', 'bark', 'siding', 'shingle', 'wood', 'wallpaper', 'carpet', 'ceil', 'lens', 'tilew', 'tilea', 'mosaic', 'brick', 'cloth', 'litter', 'plain', 'paper', 'peg']; pic = lambda n: (lambda f: cv2.imread(f)[::-1, :, ::-1] if os.path.exists(f) else np.full((N, N, 3), 1, 'u1')*np.array([128, 128, 255] if 'normal' in n else [247] * 3, 'u1'))(f'../../hollow-earth/textures/{n}.jpg'); hc, hn = [pic(n) for n in HT], [pic(n + '_normal') for n in HT]; os.makedirs('tex', exist_ok=True); os.makedirs('log', exist_ok=True); os.makedirs('data', exist_ok=True)
G = lambda a, s: cv2.GaussianBlur(np.pad(a, ((int(3 * s) + 1,) * 2, (int(3 * s) + 1,) * 2) + ((0, 0),) * (a.ndim - 2), 'wrap'), (0, 0), s)[int(3 * s) + 1:-int(3 * s) - 1, int(3 * s) + 1:-int(3 * s) - 1]
def noise(s, seed=0, oct=4):
    g = np.random.default_rng(seed); o = np.zeros((N, N), np.float32)
    for i in range(oct): z = max(s / 2 ** i, .6); q = G(g.standard_normal((N, N)).astype(np.float32), min(z, 160)); o += q / q.std() / 1.6 ** i
    return (o - o.mean()) / o.std()
def nrm(h, k): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def tiles(n, col, var, grout, gw, seed, bevel=2.2, tilt=.018, mix=None, dirt=.45, bump=None):
    g = np.random.default_rng(seed); p = N / n; i = (np.arange(N) / p).astype(int); u = np.arange(N) % p / p; d = np.minimum(u, 1 - u) * p; m = np.clip((np.minimum(d[:, None], d[None]) - gw) / 1.2, 0, 1); v = g.normal(0, 1, (n, n)); base = np.array(col, float)[None, None] * (1 + var * v)[..., None]
    if mix is not None: pick = g.choice(len(mix), (n, n), p=[q[1] for q in mix]); base = np.array([q[0] for q in mix])[pick] * (1 + var * v)[..., None]
    a = base[i][:, i]; w = noise(60, seed + 1); dr = np.clip(.5 + .5 * noise(120, seed + 2), 0, 1); a = a * (1 + .012 * w)[..., None]; st = np.clip(noise(26, seed + 5) - 1.35, 0, 1) * .10; a = a * (1 - st)[..., None]; gr = np.array(grout) * (1 - dirt * dr)[..., None]; c = gr * (1 - m[..., None]) + a * m[..., None]; hh = G(m.astype(np.float32), bevel) * 6
    if bump is not None: hh = hh + bump * m
    b = nrm(hh, .5); tx, ty = g.normal(0, tilt, (n, n))[i][:, i] * m, g.normal(0, tilt, (n, n))[i][:, i] * m; b = b + np.dstack([tx, ty, 0 * tx]); return np.clip(c, 0, 1).astype(np.float32), (b / np.linalg.norm(b, axis=-1, keepdims=True)).astype(np.float32)
C, B = {}, {}
C['tilew'], B['tilew'] = tiles(8, (.93, .94, .925), .010, (.66, .66, .61), 1.9, 1, dirt=.35); C['tilea'], B['tilea'] = tiles(8, (.36, .72, .73), .05, (.62, .66, .62), 1.9, 2); C['mosaic'], B['mosaic'] = tiles(32, (1, 1, 1), .04, (.62, .66, .64), 1.2, 3, 1., .03, [((.86, .93, .92), .30), ((.55, .82, .83), .40), ((.33, .68, .72), .22), ((.16, .48, .56), .08)])
C['smallw'], B['smallw'] = tiles(16, (.93, .94, .92), .018, (.60, .62, .58), 1.5, 5, 1.5, .02)
y, x = np.mgrid[0:N, 0:N] / N; stud = (np.sin(x * 2 * np.pi * 96) * np.sin(y * 2 * np.pi * 96) > .55).astype(np.float32); C['slip'], B['slip'] = tiles(12, (.90, .91, .89), .014, (.58, .58, .53), 1.7, 6, 1.8, .012, dirt=.5, bump=G(stud, 1.) * .55)
for n in ('ceil', 'lens', 'plain', 'concrete', 'cloth', 'wood'): i = HT.index(n); C[n] = hc[i][::-1, :, :3].astype(np.float32) / 255; B[n] = hn[i][::-1, :, :3].astype(np.float32) / 127.5 - 1
u8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype('u1'); al = np.full((N, N, 1), 255, 'u1')
np.save('tex/color.npy', np.stack([np.concatenate([u8(C[n]), al], 2)[::-1] for n in TEX])); np.save('tex/normal.npy', np.stack([np.concatenate([u8(B[n] * .5 + .5), al], 2)[::-1] for n in TEX]))
S = 2048; font = lambda n, s: ImageFont.truetype(F + n, s)
# ---- face of the balance: 0 to 10 over 300 degrees, 5 at the top
di = Image.new('RGB', (S, S), (244, 241, 230)); d = ImageDraw.Draw(di); mid_ = S / 2; R = S / 2 - 14
P = lambda a, r: (mid_ + r * np.sin(np.radians(a)), mid_ - r * np.cos(np.radians(a)))
for i in range(101): a = -150 + 3 * i; big, half = i % 10 == 0, i % 5 == 0; d.line([P(a, R * .93), P(a, R * (.77 if big else .83 if half else .87))], fill=(16, 18, 22), width=26 if big else 13 if half else 7)
for i in range(11): x, y = P(-150 + 30 * i, R * .62); ft = font('arialbd.ttf', 190); b = d.textbbox((0, 0), str(i), font=ft); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), str(i), font=ft, fill=(16, 18, 22))
ft = font('arialbd.ttf', 130); b = d.textbbox((0, 0), 'kg', font=ft); d.text((mid_ - (b[0] + b[2]) / 2, mid_ + R * .36), 'kg', font=ft, fill=(16, 18, 22)); d.ellipse((14, 14, S - 14, S - 14), outline=(20, 60, 110), width=26)
old = np.asarray(di, np.float32) / 255; gr = cv2.resize(np.clip(.5 + .5 * noise(150, 77), 0, 1), (S, S)); yy, xx = np.mgrid[0:S, 0:S] / S - .5; rr = np.hypot(xx, yy) * 2; old = old * (1 - .10 * gr - .16 * np.clip(rr - .72, 0, 1) * 3 * gr)[..., None] * np.array((1., .985, .95))
# ---- signs
at = Image.new('RGB', (S, S), (250, 250, 246)); d = ImageDraw.Draw(at)
def cen(t, x, y, s, f=(20, 18, 12), n='arialbd.ttf'): ft = font(n, s); d.text((x - d.textlength(t, font=ft) / 2, y), t, font=ft, fill=f)
Y_ = (238, 178, 6); d.rectangle((0, 0, 1023, 2047), fill=Y_)                       # wet floor sign, 1024 x 2048, both sides the same
cen('CAUTION', 512, 250, 200); d.rectangle((90, 480, 934, 500), fill=(20, 18, 12)); K = (20, 18, 12); d.polygon([(512, 560), (170, 1200), (854, 1200)], outline=K, width=26)
d.ellipse((452, 740, 532, 820), fill=K); L = lambda p, w: (d.line(p, fill=K, width=w, joint='curve'), [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=K) for x, y in p])
L([(500, 850), (560, 980)], 58); L([(560, 980), (640, 930), (720, 990)], 38); L([(560, 990), (480, 1060), (380, 1040)], 38); L([(515, 860), (610, 850), (660, 790)], 28); L([(500, 860), (420, 900), (360, 870)], 28); [d.arc((250 + i * 130, 1096, 350 + i * 130, 1150), 20, 160, fill=K, width=14) for i in range(4)]
cen('WET', 512, 1260, 260); cen('FLOOR', 512, 1520, 230)
def plate(i, lines, bg, fg):
    x, y = 1024 + (i % 2) * 512, (i // 2) * 256; d.rectangle((x, y, x + 511, y + 255), fill=bg); d.rounded_rectangle((x + 8, y + 8, x + 503, y + 247), 22, outline=fg, width=7); h = sum(s * 1.12 for _, s in lines); yy = y + 128 - h / 2 - 4
    for t, s in lines: cen(t, x + 256, yy, s, fg); yy += s * 1.12
B_ = (20, 74, 130); Wt = (250, 250, 246); R_ = (176, 24, 28)
for i, q in enumerate([([('NO RUNNING', 74)], Wt, R_), ([('NO DIVING', 82)], Wt, R_), ([('DEEP END', 88)], Wt, B_), ([('SHALLOW END', 66)], Wt, B_), ([('1.4 m', 120)], Wt, B_), ([('5 m', 120)], Wt, B_), ([('10 m', 120)], Wt, B_), ([('15 m', 120)], Wt, B_), ([('20 m', 120)], Wt, B_), ([('25 m', 120)], Wt, B_), ([('HOLD THE', 66), ('HANDRAIL', 78)], Wt, B_), ([('PLEASE WALK', 68)], Wt, B_), ([('SHOWERS', 84)], Wt, B_), ([('POOL RULES', 60), ('1. DO NOT SLIP', 48)], Wt, B_), ([('THIS WAY DOWN', 58)], Wt, B_), ([('NO LIFEGUARD', 62), ('ON DUTY', 62)], Wt, R_)]): plate(i, *q)
import suitcase; A = dict(dial=u8(old), signs=np.asarray(at), suitcase=suitcase.picture()[::-1]); np.save('tex/asset.npy', np.stack([np.concatenate([A[n], np.full((S, S, 1), 255, 'u1')], 2)[::-1] for n in ASSET]))
sh = [cv2.resize(u8(C[n]), (512, 512), interpolation=cv2.INTER_AREA) for n in TEX[:4] + ['slip']] + [cv2.resize(A[n], (512, 512), interpolation=cv2.INTER_AREA) for n in ASSET]; cv2.imwrite('log/tex.jpg', np.hstack(sh)[..., ::-1])
