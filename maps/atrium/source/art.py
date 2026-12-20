"""python art.py   lettering atlas (signs) and the lobby mural -> tex/, rectangles -> data/signs.json  (u0, v0, u1, v1 with v up)"""
import json, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import tex as X
ROOT = pathlib.Path(__file__).resolve().parent; S = 2048; A = Image.new('RGB', (S, S), (20, 18, 16)); D = ImageDraw.Draw(A); R = {}; M = np.zeros((S, S), np.float32); RO = np.full((S, S), .5, np.float32)
F = lambda n, s: ImageFont.truetype(f'C:/Windows/Fonts/{n}', s); GOTH, GOTHB, SER, SERB = 'GOTHIC.TTF', 'GOTHICB.TTF', 'georgia.ttf', 'georgiab.ttf'
for k in (GOTH, GOTHB, SER, SERB):
    if not pathlib.Path('C:/Windows/Fonts', k).exists(): print('missing font', k)
def rect(name, x, y, w, h, bg, metal=0., rough=.5):
    D.rectangle((x, y, x + w - 1, y + h - 1), fill=bg); M[y:y+h, x:x+w] = metal; RO[y:y+h, x:x+w] = rough; e = 1.5; R[name] = [(x + e) / S, 1 - (y + h - e) / S, (x + w - e) / S, 1 - (y + e) / S]
def text(x, y, w, s, font, fill, space=0, anchor='mm'):
    if space:
        L = sum(D.textlength(c, font=font) + space for c in s) - space; cx = x + (w - L) / 2
        for c in s: D.text((cx, y), c, font=font, fill=fill, anchor='lm'); cx += D.textlength(c, font=font) + space
    else: D.text((x + w / 2, y), s, font=font, fill=fill, anchor=anchor)
BR, EN = (156, 118, 62), (34, 24, 16)
# plaque of the model, 0.34 x 0.11 m
rect('plaque', 0, 0, 1400, 450, BR, 1., .30); D.rectangle((24, 24, 1375, 425), outline=EN, width=5); D.rectangle((38, 38, 1361, 411), outline=EN, width=2); text(0, 140, 1400, 'THE GRAND ATRIUM', F(SERB, 92), EN, 7); text(0, 252, 1400, 'ARCHITECTURAL MODEL', F(GOTH, 50), EN, 14); text(0, 338, 1400, 'SCALE 1 : 24', F(GOTHB, 56), EN, 12)
for x, y in ((62, 62), (1338, 62), (62, 388), (1338, 388)): D.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(98, 72, 36)); D.line((x - 8, y - 5, x + 8, y + 5), fill=EN, width=3)
# tent card, 0.21 x 0.15 m
rect('card', 1420, 0, 628, 450, (232, 224, 204), 0., .72); text(1420, 108, 628, 'PLEASE', F(GOTH, 52), (62, 44, 30), 12); text(1420, 206, 628, 'DO NOT LIFT', F(SERB, 76), (120, 38, 18)); text(1420, 296, 628, 'THE LID', F(SERB, 76), (120, 38, 18)); D.line((1620, 366, 1848, 366), fill=(120, 96, 70), width=3); text(1420, 398, 628, 'The Management', F(SER, 28), (92, 74, 56))
# events board, 0.9 x 1.3 m
rect('board', 0, 470, 640, 924, (16, 15, 14), 0., .9); W = (222, 214, 196)
for i in range(58): y = 478 + i * 16; D.line((0, y, 640, y), fill=(9, 9, 8), width=2)
text(0, 540, 640, 'EVENTS TODAY', F(GOTHB, 50), W, 8)
for i, (a, b) in enumerate((('GRAND BALLROOM', '—'), ('TERRACE ROOM', '—'), ('MODEL ROOM', '—'), ('GALLERY 1', '—'), ('GALLERY 2', '—'))): y = 680 + i * 104; D.text((56, y), a, font=F(GOTHB, 34), fill=W, anchor='lm'); D.text((584, y), b, font=F(GOTHB, 34), fill=W, anchor='rm')
text(0, 1300, 640, 'WELCOME BACK', F(GOTHB, 40), (212, 150, 70), 8)
# elevator indicator, keypad of a call button, clock, reception sign, ballroom signs
rect('floors', 660, 470, 512, 128, (26, 20, 14), 0., .35)
for i, c in enumerate(('L', '1', '2')): text(660 + i * 170, 534, 172, c, F(GOTHB, 84), (255, 172, 70) if c == 'L' else (74, 52, 32))
rect('desk', 660, 620, 900, 130, BR, 1., .32); text(660, 685, 900, 'RECEPTION', F(GOTHB, 78), EN, 26)
rect('ball_a', 660, 770, 900, 130, BR, 1., .32); text(660, 835, 900, 'BALLROOM  A', F(GOTHB, 70), EN, 18)
rect('ball_b', 660, 920, 900, 130, BR, 1., .32); text(660, 985, 900, 'BALLROOM  B', F(GOTHB, 70), EN, 18)
rect('phone', 1580, 620, 460, 130, (222, 214, 196), 0., .5); text(1580, 685, 460, 'TELEPHONE', F(GOTHB, 48), (70, 40, 22), 8)
rect('exit', 1580, 770, 460, 200, (240, 232, 214), 0., .5); text(1580, 872, 460, 'EXIT', F(GOTHB, 150), (176, 34, 18), 12)
rect('clock', 660, 1070, 620, 620, (226, 216, 192), 0., .5); cx, cy = 970, 1380; D.ellipse((cx - 306, cy - 306, cx + 306, cy + 306), outline=(60, 44, 30), width=6)
for i in range(60): a = i * np.pi / 30; r0 = 250 if i % 5 == 0 else 276; D.line((cx + r0 * np.sin(a), cy - r0 * np.cos(a), cx + 292 * np.sin(a), cy - 292 * np.cos(a)), fill=(46, 32, 22), width=16 if i % 5 == 0 else 5)
text(660, 1275, 620, 'GRAND', F(GOTH, 34), (90, 70, 50), 10)
rect('dial', 1300, 1070, 400, 400, (24, 22, 20), 0., .4)
for i in range(12): a = (i + .5) / 12 * 5.2 + .6; x, y = 1500 + 138 * np.sin(a), 1270 - 138 * np.cos(a); D.ellipse((x - 25, y - 25, x + 25, y + 25), fill=(206, 198, 180)); D.text((x, y), '1234567890*#'[i], font=F(GOTHB, 32), fill=(30, 24, 20), anchor='mm')
rect('mag', 1720, 1070, 320, 420, (150, 62, 26), 0., .4); text(1720, 1130, 320, 'ATRIUM', F(SERB, 66), (240, 226, 196)); D.rectangle((1750, 1180, 2010, 1440), fill=(64, 42, 28)); [D.rectangle((1770 + i * 8, 1200 + i * 24, 1990 - i * 8, 1212 + i * 24), fill=(214, 160, 90)) for i in range(9)]
# room numbers 101.. 201..
k = 0; nums = [f'{f}{n:02d}' for f in (1, 2) for n in range(1, 25)]
for n in nums: x, y = (k % 16) * 128, 1710 + (k // 16) * 66; rect('n' + n, x, y, 126, 64, BR, 1., .32); text(x, y + 32, 126, n, F(GOTHB, 46), EN, 3); k += 1
rect('white', 1300, 1500, 60, 60, (255, 255, 255), 0., .5); rect('black', 1370, 1500, 60, 60, (14, 13, 12), 0., .45); rect('red', 1440, 1500, 60, 60, (150, 30, 16), 0., .4); rect('cream', 1510, 1500, 60, 60, (214, 200, 170), 0., .5); rect('orange', 1580, 1500, 60, 60, (186, 82, 26), 0., .36)
im = np.asarray(A).astype(np.float32) / 255; no = X.noise(S, 1.1, 5); im = im * (1 + .03 * no[..., None]); lum = im.mean(2); X.save('signs', np.clip(im, 0, 1), X.normal(cv2.GaussianBlur(np.where(M > 0, np.minimum(lum / .42, 1) * 1.6, 0).astype(np.float32), (0, 0), 1.2), 1.), np.clip(RO + .05 * no, .1, 1), M, q=95); json.dump(R, open(ROOT / 'data/signs.json', 'w'), indent=0)
# mural 13.2 x 2.8 m: supergraphic bands that run, turn and come back
w, h = 4096, 896; y, x = np.mgrid[:h, :w].astype(np.float32); px = w / 13.2; pal = [X.hexc(c) for c in ('d9c7a0', '7a2e14', 'b5561f', 'd39a3c', '3a2013', 'd9c7a0')]; col = np.ones((h, w, 3), np.float32) * X.hexc('d9c7a0'); bw = .17 * px
def band(d, inner):
    global col
    for i, c in enumerate(('7a2e14', 'b5561f', 'd39a3c', '3a2013')): a = np.clip((d - inner - i * bw) * 1. + .5, 0, 1) * np.clip((inner + (i + 1) * bw - d - .05 * bw) + .5, 0, 1); col = col * (1 - a[..., None]) + X.hexc(c) * a[..., None]
for cx, up in ((2.2, 1), (5.4, 0), (8.6, 1), (11.0, 0)):
    cx *= px; cy = h * (.98 if up else .02); d = np.hypot(x - cx, y - cy); d[(y > cy) if up else (y < cy)] = 1e5; band(d, .62 * px)
a = np.clip(((y / h - .46) * h) + .5, 0, 1) * np.clip((.54 - y / h) * h + .5, 0, 1); col = np.where((abs(col - X.hexc('d9c7a0')).sum(2) < .01)[..., None], col * (1 - a[..., None]) + X.hexc('b5561f') * a[..., None], col)
no = X.noise((h, w), 1.2, 9); we = X.noise((h, w), .4, 10, lo=200, ax=1.); col = col * (1 + .05 * no[..., None] + .05 * we[..., None]); X.save('mural', np.clip(col, 0, 1), X.normal(we * .5, 1.), .88)
cv2.imwrite(str(ROOT / 'edit/art.jpg'), np.vstack([cv2.resize(cv2.imread(str(X.OUT / 'signs_color.jpg')), (1400, 1400), interpolation=cv2.INTER_AREA), cv2.resize(cv2.imread(str(X.OUT / 'mural_color.jpg')), (1400, 306), interpolation=cv2.INTER_AREA)]))
