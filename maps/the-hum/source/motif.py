"""python motif.py     the wallpaper motif as a clean sheet: 4 columns, 4 half-drop rows on 1.6 m -> art/sheet.png, tex/motif.png (R print, G the ogee that can open, B distance to its edge)"""
import pathlib, numpy as np, cv2
from scipy.ndimage import distance_transform_edt as edt
ROOT = pathlib.Path(__file__).resolve().parent
TILE, COLS, ROWS = 1.6, 4, 4                                             # metres per sheet, motifs across, rows (every other row is shifted by half)
def bez(*P, n=24):
    """a chain of cubic curves through [p0, c1, c2, p1, c1, c2, p2 ...]"""
    P = np.array(P, float); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(0, len(P) - 1, 3): a, b, c, d = P[i:i + 4]; out.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d)
    return np.concatenate(out + [P[-1:]])
mir = lambda q: q * np.array([-1., 1.])
# one motif in a cell of 1 x 1, y up, centred
HEART = bez((0, .36), (.06, .24), (.175, .16), (.165, .0), (.16, -.12), (.07, -.17), (0, -.25)); HEART = np.concatenate([HEART, mir(HEART)[::-1]])                                                   # the ogee in the middle
LEAF1 = bez((.05, -.21), (.17, -.20), (.23, -.10), (.215, .02), (.21, .10), (.25, .17), (.33, .18), (.29, .22), (.20, .21), (.185, .12), (.18, .05), (.22, -.04), (.16, -.12), (.13, -.16), (.09, -.18), (.05, -.21))
LEAF2 = bez((.05, -.24), (.14, -.27), (.25, -.23), (.29, -.12), (.30, -.06), (.36, -.03), (.40, -.06), (.385, -.015), (.31, .015), (.27, -.04), (.24, -.12), (.17, -.19), (.05, -.24))
FOOT = bez((0, -.27), (.05, -.30), (.13, -.31), (.17, -.37), (.12, -.355), (.07, -.35), (.035, -.40), (.02, -.43), (.01, -.45), (0, -.47))
TIP = bez((0, .47), (.018, .43), (.03, .41), (.028, .385), (.02, .37), (.01, .375), (0, .38)); SIDE = bez((.06, .33), (.10, .36), (.15, .34), (.16, .29), (.13, .31), (.10, .30), (.075, .265), (.07, .28), (.06, .30), (.06, .33)); VEIN = [bez((0, .26), (.015, .1), (.015, -.05), (0, -.19)), bez((.0, .02), (.05, .06), (.08, .09), (.10, .085)), bez((.0, -.07), (.05, -.04), (.09, -.02), (.12, -.02))]
def sheet(n):
    """(print, ogee) at n pixels, supersampled"""
    s = 3 if n <= 2048 else 2; m = n * s; cw, ch = m / COLS, m / ROWS; A, B = np.zeros((m, m), np.uint8), np.zeros((m, m), np.uint8)
    def put(img, poly, cx, cy, v, line=0): q = np.c_[cx + poly[:, 0] * cw * .92, cy - poly[:, 1] * ch * .92]; q = np.int32(np.round(q * 16)); (cv2.polylines(img, [q], False, v, line, cv2.LINE_AA, 4) if line else cv2.fillPoly(img, [q], v, cv2.LINE_AA, 4))
    for c in range(-1, COLS + 1):
        for r in range(-1, ROWS + 2):
            cx, cy = (c + .5) * cw, (r + (.5 if c % 2 else 0.)) * ch
            for q in (LEAF1, LEAF2, SIDE): put(A, q, cx, cy, 255); put(A, mir(q), cx, cy, 255)
            put(A, HEART, cx, cy, 0, int(m * .0026)); put(A, HEART, cx, cy, 255); put(B, HEART * .86, cx, cy, 255); [put(A, np.concatenate([q, mir(q)[::-1]]), cx, cy, 255) for q in (FOOT, TIP)]
            for q in VEIN: put(A, q, cx, cy, 70, max(int(m * .0011), 1)); put(A, mir(q), cx, cy, 70, max(int(m * .0011), 1))
    f = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return f(A), f(B)
if __name__ == '__main__':
    n = 1024; a, b = sheet(n); bg, ink = np.array([38, 140, 196.]), np.array([28, 98, 150.]); im = bg * (1 - a[..., None]) + ink * a[..., None]; cv2.imwrite(str(ROOT / 'art/sheet.png'), im.astype(np.uint8))
    a, b = sheet(2048); P = np.pad(b, 256, mode='wrap'); d = edt(P > .5) - edt(P <= .5); d = d[256:-256, 256:-256] * TILE / 2048; cv2.imwrite(str(ROOT / 'tex/motif.png'), np.dstack([np.clip(d / .12 * .5 + .5, 0, 1), b, a])[..., ::1] * 255); print('depth of ogee', d.max())
