"""More fictional print: can labels, vending header, newspaper, line map, notice."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R = Path(__file__).resolve().parents[1] / 'maps'; F = 'C:/Windows/Fonts/'; g = np.random.default_rng(3); f = lambda n, s: ImageFont.truetype(F + n, s)
def rot(txt, font, fill, ang):
    w, h = [int(v) for v in ImageDraw.Draw(Image.new('L', (9, 9))).textbbox((0, 0), txt, font=font)[2:]]; im = Image.new('RGBA', (w + 20, h + 20)); ImageDraw.Draw(im).text((10, 5), txt, font=font, fill=fill); return im.rotate(ang, expand=True, resample=3)
def cans():                                                             # 5 labels side by side, each wraps a can
    W, H = 900, 620; sheet = Image.new('RGB', (W * 5, H))
    for i, (bg, a, b, t) in enumerate([((168, 24, 22), (240, 236, 224), (250, 210, 80), 'KOLA'), ((14, 92, 62), (236, 240, 220), (200, 220, 60), 'LIMA'), ((226, 120, 24), (252, 244, 224), (150, 40, 20), 'NARA'), ((24, 46, 120), (236, 238, 244), (90, 180, 230), 'TONIK'), ((214, 208, 190), (60, 40, 30), (150, 96, 50), 'KAFFE')]):
        im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
        for k in range(2):
            x = W * (.25 + .5 * k); d.ellipse((x - 190, 130, x + 190, 510), fill=b); d.ellipse((x - 172, 148, x + 172, 492), fill=bg); t2 = rot(t, f('ariblk.ttf', 104 if len(t) < 5 else 88), a, 12); im.paste(t2, (int(x - t2.width / 2), int(318 - t2.height / 2)), t2); d.text((x, 560), '33 cl', font=f('arialbd.ttf', 34), fill=a, anchor='mm')
        for y in (40, 70): d.rectangle((0, y, W, y + 12), fill=a if y == 40 else b)
        sheet.paste(im, (W * i, 0))
    sheet.save(R / 'cans.png')
def header():
    im = Image.new('RGB', (1600, 360), (18, 64, 104)); d = ImageDraw.Draw(im)
    for i in range(9): d.polygon([(i * 210 - 60, 360), (i * 210 + 40, 360), (i * 210 + 180, 0), (i * 210 + 80, 0)], fill=(24, 80, 126))
    d.text((800, 170), 'COLD DRINKS', font=f('ariblk.ttf', 178), fill=(244, 246, 240), anchor='mm'); d.text((800, 306), 'all night', font=f('georgiai.ttf', 62), fill=(250, 214, 110), anchor='mm'); im.save(R / 'header.png')
def panel():
    im = Image.new('RGB', (420, 1500), (34, 36, 38)); d = ImageDraw.Draw(im); d.rectangle((50, 90, 370, 210), fill=(10, 20, 14)); d.text((210, 150), '1.20', font=f('consolab.ttf', 92), fill=(70, 255, 120), anchor='mm')
    for r in range(4):
        for c in range(3): x, y = 95 + c * 115, 330 + r * 110; d.rounded_rectangle((x - 45, y - 42, x + 45, y + 42), 10, fill=(176, 176, 168)); d.text((x, y), '123456789*0#'[r * 3 + c], font=f('arialbd.ttf', 52), fill=(20, 20, 20), anchor='mm')
    d.rectangle((60, 840, 360, 1010), fill=(150, 150, 146)); d.rectangle((195, 860, 208, 940), fill=(8, 8, 8)); d.text((210, 980), 'COINS', font=f('arialbd.ttf', 36), fill=(20, 20, 20), anchor='mm'); d.text((210, 1110), 'EXACT CHANGE', font=f('arialbd.ttf', 38), fill=(230, 200, 80), anchor='mm'); d.text((210, 1160), 'ONLY', font=f('arialbd.ttf', 38), fill=(230, 200, 80), anchor='mm'); im.save(R / 'panel.png')
def news():
    im = Image.new('RGB', (1200, 1600), (188, 180, 158)); d = ImageDraw.Draw(im); d.text((600, 110), 'THE EVENING MIRROR', font=f('georgiab.ttf', 96), fill=(30, 28, 26), anchor='mm'); d.line((50, 190, 1150, 190), fill=(30, 28, 26), width=5); d.text((600, 280), 'BOTH PLATFORMS', font=f('georgiab.ttf', 120), fill=(30, 28, 26), anchor='mm'); d.text((600, 410), 'REMAIN OPEN', font=f('georgiab.ttf', 120), fill=(30, 28, 26), anchor='mm'); d.rectangle((60, 520, 760, 1010), fill=(92, 88, 80)); d.rectangle((60, 800, 760, 1010), fill=(58, 55, 50))
    for c in range(4):
        for k in range(62):
            y = 530 + k * 17
            if c < 2.6 and y < 1030 and c != 3: continue
            x = 60 + c * 278; d.line((x, y, x + g.uniform(200, 250), y), fill=(84, 78, 70), width=5)
    im.save(R / 'news.png')
def linemap():
    im = Image.new('RGB', (2000, 1300), (226, 222, 206)); d = ImageDraw.Draw(im); c = (40, 40, 44); d.rectangle((0, 0, 2000, 150), fill=(18, 38, 92)); d.text((70, 75), 'YOU ARE HERE', font=f('arialbd.ttf', 86), fill=(240, 238, 226), anchor='lm')
    for col, pts in [((178, 40, 34), [(120, 420), (560, 420), (820, 700), (1180, 700), (1440, 420), (1880, 420)]), ((30, 96, 70), [(120, 980), (560, 980), (820, 700), (1180, 700), (1440, 980), (1880, 980)]), ((206, 146, 34), [(1000, 240), (1000, 1200)])]: d.line(pts, fill=col, width=26, joint='curve')
    for x, y in [(240, 420), (420, 420), (620, 484), (1380, 484), (1580, 420), (1760, 420), (240, 980), (420, 980), (620, 916), (1380, 916), (1580, 980), (1760, 980), (1000, 380), (1000, 540), (1000, 860), (1000, 1020), (1000, 700)]: d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(250, 248, 240), outline=c, width=8); d.text((x, y + 52), 'MOTTOM', font=f('arialbd.ttf', 34), fill=c, anchor='mm')
    im.save(R / 'map.png')
def blind():
    im = Image.new('RGB', (1200, 200), (14, 14, 16)); d = ImageDraw.Draw(im); d.text((600, 102), 'M O T T O M', font=f('arialbd.ttf', 130), fill=(250, 226, 160), anchor='mm'); im.save(R / 'blind.png')
blind(); cans(); header(); panel(); news(); linemap()
