"""tex.py [S]: layers (colour sRGB, normal with green = up), pictures of 2048 px -> tex/color.npy tex/normal.npy tex/asset.npy (row 0 = bottom)"""
import numpy as np, os, sys, cv2; os.makedirs('tex', exist_ok=True)
from PIL import Image, ImageDraw, ImageFont
from mats import TEX, ASSET
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2048; F = 'C:/Windows/Fonts/'; T3 = '../../three-scale-hall/textures/'
fit = lambda a: a if a.shape[0] == N else cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA if a.shape[0] > N else cv2.INTER_CUBIC)
def j(n): return fit(cv2.imread(T3 + n)[..., ::-1].astype('u1'))
def npy(d, n):
    """pictures of other maps of this repository. The ones of the hollow earth are stored upside down, the reliefs of the Christmas map have green the other way"""
    c = cv2.imread(f'../../{d}/textures/{n}.jpg')[..., ::-1]; f = f'../../{d}/textures/{n}_normal.jpg'; b = cv2.imread(f)[..., ::-1].copy() if os.path.exists(f) else np.full_like(c, 128) + np.array([0, 0, 127], 'u1')
    if d == 'hollow-earth': c, b = c[::-1], b[::-1]
    else: b[..., 1] = 255 - b[..., 1]
    return tuple(fit(np.ascontiguousarray(q)) for q in (c, b))
three = dict(damask='wallpaper', wood='wood', marble='marble', plaster='plaster', leather='leather', parch='parchment', cloth='cloth', fine='fine', china='china', maps='maps', moss='moss', bark='bark'); merry = dict(carpet='carpet', ceil='ceil', brick='brick', plank='wood', curtain='curtain', wool='wool'); hol = dict(tilew='tilew', tilea='tilea', mosaic='mosaic', concrete='concrete', lens='lens', grass='grass')
C, B = [], []
for n in TEX:
    if n in three: c, b = j(three[n] + '_color.jpg')[::-1], j(three[n] + '_normal.jpg')[::-1]
    elif n == 'night': c, b = j('wallpaper_night_color.jpg')[::-1], j('wallpaper_normal.jpg')[::-1]
    else: c, b = npy('merry-christmas-level-0', merry[n]) if n in merry else npy('hollow-earth', hol[n])
    C.append(np.dstack([c, np.full((N, N, 1), 255, 'u1')])); B.append(np.dstack([b, np.full((N, N, 1), 255, 'u1')]))
np.save('tex/color.npy', np.stack(C)); np.save('tex/normal.npy', np.stack(B))
S = 2048; ft = lambda n, s: ImageFont.truetype(F + n, s); g = np.random.default_rng(4)
def paper(seed=0, w=S, h=S):
    p = cv2.resize(cv2.imread(T3 + 'parchment_color.jpg')[..., ::-1], (w, h), interpolation=cv2.INTER_CUBIC).astype('f4') / 255; return Image.fromarray((np.clip(p * (.97, .99, 1.02), 0, 1) * 255).astype('u1'))
# ---- the page
pg = paper(); d = ImageDraw.Draw(pg); ink = (34, 27, 20); mid = lambda y, t, f, w=S: d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=ink)
d.rectangle((70, 70, S - 70, S - 70), outline=ink, width=8); d.rectangle((92, 92, S - 92, S - 92), outline=ink, width=3); mid(150, 'JABBERWOCKY', ft('BOD_B.TTF', 196)); d.line((720, 410, 1328, 410), fill=ink, width=6); d.ellipse((1010, 396, 1038, 424), fill=ink)
V = ["’Twas brillig, and the slithy toves", "   Did gyre and gimble in the wabe;", "All mimsy were the borogoves,", "   And the mome raths outgrabe."]; f = ft('BASKVILL.TTF', 116); x0 = (S - max(d.textlength(t, font=f) for t in V)) / 2
for i in range(3): [d.text((x0, 480 + i * 0 + k * 142), t, font=f, fill=ink) for k, t in enumerate(V)] if i == 0 else None
W = ["“Beware the Jabberwock, my son!", "   The jaws that bite, the claws that catch!", "Beware the Jubjub bird, and shun", "   The frumious Bandersnatch!”"]; f = ft('BASKVILL.TTF', 98); x1 = (S - max(d.textlength(t, font=f) for t in W)) / 2; [d.text((x1, 1200 + k * 122), t, font=f, fill=ink) for k, t in enumerate(W)]; mid(1800, '1 8 7 1', ft('BOD_R.TTF', 90))
# ---- plates and signs: cells of 1024 x 128, two columns
sg = Image.new('RGB', (S, S), (200, 160, 90)); d = ImageDraw.Draw(sg)
def cell(i, t, bg, fg, fn='GOUDOSB.TTF', z=92, border=None):
    x, y = (i % 2) * 1024, i // 2 * 128; d.rectangle((x, y, x + 1023, y + 127), fill=bg); f = ft(fn, z)
    while d.textlength(t, font=f) > 960: z -= 2; f = ft(fn, z)
    if border: d.rectangle((x + 7, y + 7, x + 1016, y + 120), outline=border, width=4)
    b = d.textbbox((0, 0), t, font=f); d.text((x + 512 - (b[0] + b[2]) / 2, y + 64 - (b[1] + b[3]) / 2), t, font=f, fill=fg)
BR, IK = (206, 160, 78), (40, 24, 10); SIGNS = ['EVERY MIRROR REVERSES ONE MORE THING', 'LETTERS', 'CLOCKS', 'WATER', 'SHADOWS', 'DOWN', 'SOUND', 'COLOURS', 'DISTANCE', 'EXIT', 'SILENCE', 'A — F', 'G — M', 'N — S', 'T — Z', 'NO DIVING', 'DEEP END', 'THIS WAY UP', 'RING ONCE', 'KEEP OFF THE CEILING', 'LOOKING-GLASS HOUSE', 'WET FLOOR', 'LEVEL 0', 'PLEASE STAY ON THE PATH', 'THE GARDEN', 'HALL OF CLOCKS', 'READING ROOM', 'HOME']
for i, t in enumerate(SIGNS):
    if t == 'EXIT': cell(i, t, (150, 8, 8), (255, 236, 220), 'arialbd.ttf', 112)
    elif t in ('NO DIVING', 'DEEP END', 'WET FLOOR'): cell(i, t, (238, 240, 236), (20, 70, 110), 'arialbd.ttf', 96, (20, 70, 110))
    elif t in ('THIS WAY UP', 'KEEP OFF THE CEILING', 'LEVEL 0', 'PLEASE STAY ON THE PATH'): cell(i, t, (244, 226, 150), (40, 30, 12), 'arialbd.ttf', 92, (40, 30, 12))
    elif t in ('SILENCE', 'A — F', 'G — M', 'N — S', 'T — Z', 'READING ROOM', 'HALL OF CLOCKS', 'THE GARDEN'): cell(i, t, (22, 44, 34), (232, 206, 140), 'GOUDOSB.TTF', 100, (190, 150, 80))
    else: cell(i, t, BR, IK, border=(120, 84, 34))
# ---- backs of books: 32 x 4 cells of 64 x 512, alpha = gold
sp = Image.new('RGB', (S, S), (255, 255, 255)); go = Image.new('L', (S, S), 0); TI = 'LOOKING-GLASS|JABBERWOCKY|THE WALRUS|MIRRORS|CHESS|SILENCE|THE RED KING|WOOL & WATER|A GRAMMAR|SHADOWS|HISTORY OF GLASS|THE CLOCKMAKER|ATLAS|BACKWARDS|TIDES|ECHOES|LATIN VERSE|THE GARDEN|OPTICS|MOTHS|RAILWAYS|SERMONS|GEOMETRY|DREAMS|POEMS|RIDDLES|THE BEE|LEFT & RIGHT|ALGEBRA|NATURAL HISTORY|VOYAGES|LOGIC'.split('|')
for k in range(128):
    x, y = k % 32 * 64, k // 32 * 512; c = Image.new('L', (512, 64), 0); q = ImageDraw.Draw(c); fn = ('GOUDOSB.TTF', 'BASKVILL.TTF', 'BOD_B.TTF', 'georgiab.ttf')[k // 32]; t = TI[(k * 7 + k // 32) % 32]; z = 40; f = ft(fn, z)
    while q.textlength(t, font=f) > 300: z -= 2; f = ft(fn, z)
    b = q.textbbox((0, 0), t, font=f); q.text((256 - (b[0] + b[2]) / 2, 32 - (b[1] + b[3]) / 2), t, font=f, fill=235)
    for u in ((24, 34, 62, 68) if k % 3 else (18, 46, 54, 74)): [q.rectangle((u_, 0, u_ + 3, 64), fill=220) for u_ in (u, 508 - u)]
    if k % 4 == 1: [q.ellipse((u_ - 9, 23, u_ + 9, 41), outline=220, width=3) for u_ in (92, 420)]
    go.paste(c.rotate(90, expand=True), (x, y))
SH = np.asarray(sp).astype('f4'); u = (np.arange(S) % 64 + .5) / 64; SH *= (.62 + .38 * np.sin(np.pi * u) ** .5)[None, :, None]; 
for v in (90, 170, 342, 422): r = np.exp(-((np.arange(S) % 512 - v) / 5.) ** 2); SH *= (1 + .35 * r - .25 * np.exp(-((np.arange(S) % 512 - v - 9) / 4.) ** 2))[:, None, None]
# ---- a clock face without a single figure: twelve bars, sixty dots
dl = Image.new('RGB', (S, S), (250, 240, 214)); d = ImageDraw.Draw(dl); c = S / 2
d.ellipse((6, 6, S - 6, S - 6), fill=(250, 240, 214), outline=(46, 32, 18), width=26); d.ellipse((90, 90, S - 90, S - 90), outline=(46, 32, 18), width=8); d.ellipse((330, 330, S - 330, S - 330), outline=(120, 92, 50), width=6)
for i in range(60):
    a = i * np.pi / 30; s_, c_ = np.sin(a), np.cos(a)
    if i % 5: d.ellipse((c + s_ * 890 - 9, c - c_ * 890 - 9, c + s_ * 890 + 9, c - c_ * 890 + 9), fill=(46, 32, 18))
    else: w = 40 if i % 15 == 0 else 24; p = np.array((c_, s_)); r = np.array((s_, -c_)); P = [tuple(c + r * q + p * e) for q, e in ((910, w), (910, -w), (720, -w * .55), (720, w * .55))]; d.polygon(P, fill=(46, 32, 18))
for i in range(12): a = (i + .5) * np.pi / 6; q = 560; x, y = c + np.sin(a) * q, c - np.cos(a) * q; d.ellipse((x - 26, y - 26, x + 26, y + 26), outline=(150, 118, 66), width=6)
A = dict(page=np.asarray(pg), signs=np.asarray(sg), dial=np.asarray(dl)); O = []
for n in ASSET: a = np.dstack([np.clip(SH, 0, 255).astype('u1'), np.asarray(go)]) if n == 'spines' else np.dstack([A[n], np.full((S, S, 1), 255, 'u1')]); O.append(a[::-1])
np.save('tex/asset.npy', np.stack(O)); sh = [cv2.resize(x[::-1, :, :3], (256, 256), interpolation=cv2.INTER_AREA) for x in C] + [cv2.resize(x[::-1, :, :3], (512, 512), interpolation=cv2.INTER_AREA)[:256 * 2:1, :512] for x in []]
sh += [sh[0] * 0] * (-len(sh) % 8); a = np.vstack([np.hstack(sh[i:i + 8]) for i in range(0, len(sh), 8)]); b = np.hstack([cv2.resize(np.ascontiguousarray(x[::-1, :, :3] if i != 2 else np.dstack([x[::-1, :, 3]] * 3)), (512, 512), interpolation=cv2.INTER_AREA) for i, x in enumerate(O)]); cv2.imwrite('log/tex.jpg', np.vstack([a, b])[..., ::-1]); print(len(TEX), 'layers', N)
