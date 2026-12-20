"""Printed matter drawn in code: posters, the station name, exit sign, clock dial. Everything fictional."""
import numpy as np, cv2, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = Path(__file__).resolve().parents[1] / 'maps'; g = np.random.default_rng(9); F = 'C:/Windows/Fonts/'
f = lambda n, s: ImageFont.truetype(F + n, s)
def noise(h, w, c):
    a = g.normal(0, 1, (max(3, int(h / c) + 3), max(3, int(w / c) + 3))).astype('f'); return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, c): return noise(h, w, c) * .55 + noise(h, w, c / 2.7) * .28 + noise(h, w, c / 7) * .17
def text(d, xy, s, font, fill, sp=0, anchor='mm'):
    if not sp: d.text(xy, s, font=font, fill=fill, anchor=anchor); return
    w = [d.textlength(c, font=font) + sp for c in s]; x = xy[0] - (sum(w) - sp) / 2
    for c, k in zip(s, w): d.text((x, xy[1]), c, font=font, fill=fill, anchor='lm'); x += k
def poster_sea(w=2400, h=1600):
    y = np.linspace(0, 1, h)[:, None, None]; a = (np.array([196, 120, 70]) * (1 - y * 1.5).clip(0, 1) + np.array([238, 196, 120]) * (1 - abs(y - .45) * 2.2).clip(0, 1) * np.ones((1, w, 1)) + np.array([30, 66, 84]) * (y > .6)).clip(0, 255)
    im = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((w * .62, h * .34, w * .62 + 330, h * .34 + 330), fill=(250, 232, 186, 255)); d.rectangle((0, h * .6, w, h), fill=(26, 60, 78, 255))
    for i in range(90): yy = h * .6 + (i / 90) ** 1.6 * h * .4; ww = 170 * (1 + i / 22); x = w * .62 + 165 + g.normal(0, 24); d.line((x - ww, yy, x + ww * g.uniform(.3, 1), yy), fill=(238, 190, 120, int(150 * (1 - i / 120))), width=2 + i // 22)
    text(d, (w * .30, h * .17), 'YOU ARE', f('georgiab.ttf', 190), (250, 240, 214, 255), 12); text(d, (w * .30, h * .30), 'ALREADY THERE', f('georgiab.ttf', 190), (250, 240, 214, 255), 8); text(d, (w * .5, h * .9), 'WINTER CROSSINGS  ·  EVERY EVENING', f('georgia.ttf', 74), (236, 214, 170, 255), 10); return im
def poster_soap(w=2400, h=1600):
    im = Image.new('RGB', (w, h), (206, 190, 148)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w * .46, h), fill=(122, 34, 28)); d.ellipse((w * .12, h * .2, w * .12 + 960, h * .2 + 960), fill=(206, 190, 148)); d.ellipse((w * .12 + 90, h * .2 + 90, w * .12 + 870, h * .2 + 870), fill=(122, 34, 28)); d.ellipse((w * .12 + 330, h * .2 + 330, w * .12 + 630, h * .2 + 630), fill=(206, 190, 148))
    text(d, (w * .73, h * .26), 'LOOK', f('impact.ttf', 420), (40, 34, 30)); text(d, (w * .73, h * .54), 'AGAIN', f('impact.ttf', 420), (122, 34, 28)); text(d, (w * .73, h * .80), 'HALDEN OPTICIANS', f('georgiab.ttf', 92), (40, 34, 30), 8); text(d, (w * .73, h * .88), 'one flight up', f('georgiai.ttf', 80), (40, 34, 30)); return im
def poster_line(w=2400, h=1600):
    im = Image.new('RGB', (w, h), (28, 62, 58)); d = ImageDraw.Draw(im); c = (224, 214, 182); d.rectangle((60, 60, w - 60, h - 60), outline=c, width=8); text(d, (w / 2, 240), 'KEEP TO YOUR OWN SIDE', f('GILB____.TTF' if Path(F + 'GILB____.TTF').exists() else 'arialbd.ttf', 170), c, 6)
    for s in (-1, 1):
        x = w / 2 + s * 520; d.ellipse((x - 70, 520, x + 70, 660), fill=c); d.polygon([(x - 150, 1120), (x - 110, 700), (x + 110, 700), (x + 150, 1120)], fill=c); d.rectangle((x - 80, 1120, x - 14, 1330), fill=c); d.rectangle((x + 14, 1120, x + 80, 1330), fill=c)
    for y in range(440, 1380, 70): d.rectangle((w / 2 - 6, y, w / 2 + 6, y + 40), fill=c)
    text(d, (w / 2, h - 130), 'FOR EVERYONE’S SAFETY', f('arialbd.ttf', 78), c, 10); return im
def weather(im, seed, torn=.34):
    """paste-up: several sheets with seams, wrinkles, sun-fade and torn areas showing older paper and glue."""
    global g; g = np.random.default_rng(seed); a = np.asarray(im).astype('f') / 255; h, w = a.shape[:2]
    a = a * .80 + .12 * np.array([.86, .80, .66]); L = a.mean(2, keepdims=True); a = L + (a - L) * .72
    old = np.ones((h, w, 3), 'f') * np.array([.55, .49, .38]); blk = np.clip(fbm(h, w, 260)[..., None] * .5 + .5, 0, 1); old = old * (.65 + .5 * blk) + np.array([.18, .02, -.05]) * (noise(h, w, 420)[..., None] > .7) + np.array([-.1, .04, .10]) * (noise(h, w, 350)[..., None] > .9)
    for yy in range(0, h, 26): old[yy:yy + 5] *= .9 + .1 * (noise(1, w, 60)[0][None, :, None] > 0)
    # paper tears along the fibre: long strips started at edges and seams, a thin white core along one side only
    t = noise(h, w, 520) * .6 + noise(h, w, 190) * .22 + .60 * np.abs(np.linspace(-1, 1, w))[None] ** 4 + .55 * np.abs(np.linspace(-1, 1, h))[:, None] ** 5
    for _ in range(4):
        x0, y0 = g.uniform(0, w), g.choice([0, h * .5, h * g.uniform(.1, .9)]); ln, wd = g.uniform(.15, .55) * h, g.uniform(26, 110); ang = g.normal(np.pi / 2, .22); p0 = np.array([x0, y0]); dr = np.array([np.cos(ang), np.sin(ang)]); nr = np.array([-dr[1], dr[0]]); s = np.zeros((h, w), 'f'); cv2.fillPoly(s, [np.array([p0 - nr * wd, p0 + nr * wd, p0 + dr * ln * .7 + nr * wd * .6, p0 + dr * ln, p0 + dr * ln * .62 - nr * wd * .5]).astype(int)], 1.); t += 1.6 * cv2.GaussianBlur(s, (0, 0), 22)
    th = np.quantile(t, 1 - torn); jag = t - th + .030 * noise(h, w, 26) + .012 * noise(h, w, 7); m = (jag > 0).astype('uint8')
    for inv in (0, 1):                                                  # no crumbs: drop islands and pinholes
        q = 1 - m if inv else m; k, lb, st, _ = cv2.connectedComponentsWithStats(q, connectivity=4); small = st[:, 4] < 5200; small[0] = False; m[small[lb]] = inv
    m = m.astype(bool); core = cv2.warpAffine(m.astype('uint8'), np.float32([[1, 0, 7], [0, 1, -9]]), (w, h)).astype(bool) | (cv2.dilate(m.astype('uint8'), np.ones((5, 5))) > 0); rim = core & ~m & (noise(h, w, 60) > -.5)
    a[rim] = np.array([.78, .75, .68]) * (.92 + .06 * noise(h, w, 5)[rim][:, None]); a[m] = old[m]; sh = cv2.GaussianBlur(m.astype('f'), (0, 0), 7); a *= (1 - .55 * m * np.clip(1 - sh, 0, .6) * 1.4)[..., None]
    for k in range(1, 4): x = int(w * k / 4 + g.normal(0, 4)); a[:, x - 2:x + 1] *= .72; a[:, x + 1:x + 4] = a[:, x + 1:x + 4] * .8 + .16
    y = int(h / 2); a[y - 2:y + 1] *= .75; a *= (1 + .05 * fbm(h, w, 60))[..., None]; st = np.zeros((h, w), 'f')
    for _ in range(70): x = int(g.uniform(0, w)); y0 = int(g.uniform(0, h * .7)); cv2.line(st, (x, y0), (x + int(g.normal(0, 12)), min(h, y0 + int(g.uniform(150, 1100)))), float(g.uniform(.1, .5)), int(g.integers(3, 16)))
    a *= (1 - .45 * cv2.GaussianBlur(st, (0, 0), 5))[..., None]; return Image.fromarray((a.clip(0, 1) * 255).astype('uint8'))
def sign(w=3600, h=760):
    im = Image.new('RGB', (w, h), (18, 38, 92)); d = ImageDraw.Draw(im); c = (232, 230, 218); d.rectangle((34, 34, w - 34, h - 34), outline=c, width=22); text(d, (w / 2, h / 2 + 4), 'MOTTOM', f('arialbd.ttf', 470), c, 96)
    a = np.asarray(im).astype('f') / 255; n = fbm(h, w, 120); Y, X = np.mgrid[:h, :w]; edge = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)) / 60; ch = np.zeros((h, w), 'f')
    for x, y, r in [(70, 60, 60), (3530, 700, 80), (1820, 742, 34), (820, 20, 30), (3540, 40, 40), (64, 720, 52), (2650, 735, 46)] + [(g.uniform(0, w), g.uniform(0, h), g.uniform(4, 13)) for _ in range(26)]: ch = np.maximum(ch, 1 - np.hypot(X - x, Y - y) / r / (1 + .35 * n))
    rust = ch > 0; halo = (ch > -.35) & ~rust; a[halo] = a[halo] * .7 + np.array([.28, .16, .08]) * .3; a[rust] = np.array([.23, .10, .045]) * (1 + .4 * noise(h, w, 6)[rust][:, None]); st = np.zeros((h, w), 'f')
    for x, y, r in [(70, 60, 60), (820, 20, 30), (3540, 40, 40)]:
        for _ in range(12): x0 = int(x + g.normal(0, r * .4)); cv2.line(st, (x0, int(y)), (x0 + int(g.normal(0, 5)), int(y + g.uniform(80, 560))), float(g.uniform(.2, .8)), int(g.integers(2, 10)))
    s = cv2.GaussianBlur(st, (0, 0), 3)[..., None]; a = a * (1 - .6 * s) + np.array([.34, .17, .07]) * .6 * s; a *= (1 - .10 * np.clip(n, 0, 1))[..., None]; Image.fromarray((a.clip(0, 1) * 255).astype('uint8')).save(R / 'sign.png'); cv2.imwrite(str(R / 'sign_chip.png'), (rust * 255).astype('uint8'))
def exitsign(w=1600, h=440):
    im = Image.new('RGB', (w, h), (236, 232, 216)); d = ImageDraw.Draw(im); c = (20, 70, 46); d.rectangle((0, 0, w, h), fill=c); text(d, (w * .40, h / 2), 'WAY OUT', f('arialbd.ttf', 240), (240, 238, 224), 8); x = w * .88; y = h / 2; d.polygon([(x + 100, y), (x, y - 100), (x, y - 36), (x - 120, y - 36), (x - 120, y + 36), (x, y + 36), (x, y + 100)], fill=(240, 238, 224)); im.save(R / 'exit.png')
def dial(w=1400):
    im = Image.new('RGB', (w, w), (238, 234, 222)); d = ImageDraw.Draw(im); c = w / 2
    for i in range(60): a = np.radians(i * 6); r0 = .455 * w; r1 = (.385 if i % 5 == 0 else .43) * w; d.line((c + r0 * np.sin(a), c - r0 * np.cos(a), c + r1 * np.sin(a), c - r1 * np.cos(a)), fill=(22, 22, 22), width=34 if i % 5 == 0 else 10)
    for i in range(1, 13): a = np.radians(i * 30); d.text((c + .30 * w * np.sin(a), c - .30 * w * np.cos(a)), str(i), font=f('arialbd.ttf', 128), fill=(22, 22, 22), anchor='mm')
    a = np.asarray(im).astype('f'); n = fbm(w, w, 200); a *= (1 - .10 * np.clip(n, 0, 2))[..., None]; Image.fromarray(a.clip(0, 255).astype('uint8')).save(R / 'dial.png')
for i, (fn, t) in enumerate([(poster_sea, .20), (poster_soap, .34), (poster_line, .14)]): weather(fn(), 20 + i, t).save(R / f'poster{i}.jpg', quality=94)
sign(); exitsign(); dial()
S = [cv2.resize(cv2.imread(str(R / n)), (900, int(900 * r))) for n, r in [('poster0.jpg', .667), ('poster1.jpg', .667), ('poster2.jpg', .667), ('sign.png', .21)]]; S[3] = cv2.copyMakeBorder(S[3], 0, 600 - S[3].shape[0], 0, 0, cv2.BORDER_CONSTANT); cv2.imwrite(str(R / '_art.jpg'), np.vstack([np.hstack([x[:600] for x in S[:2]]), np.hstack([x[:600] for x in S[2:]])]))
