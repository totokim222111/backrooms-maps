"""Floor height / tone maps and the wall weathering map, computed from where the water really comes from."""
import numpy as np, cv2, sys
from pathlib import Path
from st.dim import *
R = Path(__file__).resolve().parents[1] / 'maps'; g = np.random.default_rng(71)
def noise(h, w, cell, aspect=1.):
    a = g.normal(0, 1, (max(4, int(h / cell) + 3), max(4, int(w / (cell * aspect)) + 3))).astype('f')
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
def save16(n, a): cv2.imwrite(str(R / n), (np.clip(a, 0, 1) * 65535).astype('uint16'))
def floor():
    px = 200; W = int(L * px); H = int(4.2 * px)                       # 5 mm, rows = x from EDGE, cols = y
    h = 3.4 * noise(H, W, 2.2 * px, 1.6) + 2.2 * noise(H, W, .8 * px, 1.5) + .9 * noise(H, W, .3 * px) + .35 * noise(H, W, .1 * px)      # mm
    X = np.linspace(0, 4.2, H)[:, None]; Y = np.linspace(0, L, W)[None]
    h += 3.2 * np.exp(-((X - 3.9) / .5) ** 2) - 1.8 * np.exp(-((X - 1.55) / .7) ** 2)            # foot traffic hollow, fillet at the wall
    tone = np.ones((H, W), 'f')
    for y, x, w, d, t, dz in [(15.1, 1.7, 1.9, 1.1, .74, 1.6), (22.6, 2.5, 1.2, 1.5, 1.22, -1.0), (31.5, 1.3, 3.4, .7, .80, 1.2), (37.0, 2.2, 1.4, 1.4, .70, 1.9), (45.2, 1.6, 2.6, 1.0, 1.18, -1.4), (6.4, 2.0, 1.6, 1.2, .78, 1.3)]:
        m = np.zeros((H, W), 'f'); c = np.array([[y - w / 2, x - d / 2], [y + w / 2, x - d / 2 + .03], [y + w / 2 - .02, x + d / 2], [y - w / 2 + .03, x + d / 2 - .02]]) * px
        cv2.fillPoly(m, [c.astype(int)], 1.); e = np.abs(cv2.GaussianBlur(m, (0, 0), 1.6) - .5) < .33; tone = tone * (1 - m) + tone * t * m; h += dz * m; h[e] -= 1.6; tone[e] *= .62
    cr = np.zeros((H, W), 'f')                                                 # shrinkage cracks across the slab and one long seam
    for y0 in np.arange(3.2, L, 4.65):
        y = y0 + g.uniform(-.4, .4); pts = [];
        for k in range(60): pts.append((y * px, k / 59 * H)); y += g.normal(0, .016)
        cv2.polylines(cr, [np.array(pts, int)], False, 1., int(g.integers(1, 3)))
    y = 2.35; pts = []
    for k in range(700): pts.append((k / 699 * W, (y - .0) * px)); y += g.normal(0, .004) + .02 * (2.35 - y)
    cv2.polylines(cr, [np.array(pts, int)], False, .8, 2); cr = cv2.GaussianBlur(cr, (0, 0), .8); h -= 2.4 * cr; tone *= 1 - .55 * cr
    stain = np.clip(.5 + .28 * noise(H, W, .5 * px) + .2 * noise(H, W, .12 * px) + .12 * noise(H, W, .03 * px), 0, 1)
    for _ in range(900):                                                         # trodden gum, dark and flat
        cv2.circle(tone, (int(g.uniform(0, W)), int((.7 + 2.8 * g.beta(2, 2.4)) * px)), int(g.integers(2, 5)), float(g.choice([.62, .7, 1.28], p=[.5, .3, .2])), -1)
    for yy, a in [(13.6, 1.1), (19.0, .7), (23.4, 1.2), (29.9, 1.5), (34.0, .8), (40.8, 1.2), (47.4, 1.), (52.4, 1.2)]:     # hollows under the leaks
        h -= 4.5 * a * np.exp(-(((Y - yy) / (.9 + .5 * a)) ** 2 + ((X - 1.9 - .35 * np.sin(yy)) / .62) ** 2))
    print('floor mm', h.min(), h.max(), 'wet share at -3.2 mm', float((h < -3.2).mean()))
    save16('floor_h.png', (h + 20) / 40); cv2.imwrite(str(R / 'floor_t.png'), np.dstack([stain * 255, cr * 255, np.clip(tone * .5, 0, 1) * 255]).astype('uint8'))      # RGB in Blender: tone/2, crack, stain
def wall():
    px = 100; W = int(L * px); H = int(S * px); Y = np.arange(W)[None] / px; A = np.arange(H)[:, None] / px                # row 0 = floor, 1 cm
    soot, rust, lime, wet = [np.zeros((H, W), 'f') for _ in range(4)]
    pick = lambda *c: c[int(g.integers(len(c)))]
    def stream(y, s, wd, q, ch, end=0.):
        yy = y; p = []; drift = g.normal(0, .0016)
        while s > end and q > .02:
            p.append((yy * px, s * px, wd, q)); s -= .05; yy += g.normal(0, .0045) + drift; q *= .988; wd *= g.uniform(.97, 1.025)
        for (a, b, w1, q1), (c, d, _, _) in zip(p, p[1:]):
            t = np.zeros((1, 1)); cv2.line(ch, (int(a), int(b)), (int(c), int(d)), float(q1), max(1, int(w1 * px)), cv2.LINE_AA)
    for y, s, a in LEAKS:
        for _ in range(int(46 * a)): stream(y + g.normal(0, .42 * a), s - abs(g.normal(0, .6)), g.uniform(.008, .05), g.uniform(.2, .85), pick(soot, soot, rust, lime), g.uniform(0, 3.5))
        for _ in range(int(9 * a)): stream(y + g.normal(0, .22 * a), s, g.uniform(.03, .12), g.uniform(.5, 1.), wet)
        d = np.exp(-(((Y - y) / (.7 * a)) ** 2 + ((A - s) / (.55 * a)) ** 2)); wet += .9 * d; lime += .55 * d * (1 + .5 * noise(H, W, 9)); soot += .35 * d
    for _ in range(420): stream(g.uniform(0, L), g.uniform(2.2, 9.), g.uniform(.006, .022), g.uniform(.1, .42), pick(soot, soot, soot, rust), g.uniform(0, 5))
    for c, w in POSTERS:
        for _ in range(16): stream(c + g.choice([-1, 1]) * (w / 2 + g.uniform(-.03, .06)), g.uniform(.5, 2.4), g.uniform(.006, .03), g.uniform(.3, .9), pick(soot, rust))
    for c in SIGNS:
        for _ in range(16): stream(c + g.uniform(-1.5, 1.5), s_at_z(2.02), g.uniform(.006, .022), g.uniform(.2, .8), pick(soot, rust, rust))
    for yl in np.arange(LAMP_P / 2, L, LAMP_P): soot += .22 * np.exp(-((Y - yl) / .5) ** 2) * np.exp(-((A - 7.4) / .8) ** 2)
    bl = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    soot = .75 * bl(soot, .8) + .5 * bl(soot, 5); rust = .8 * bl(rust, .8) + .45 * bl(rust, 4); lime = .9 * bl(lime, 1.1); wet = bl(wet, 2.)
    n1, n2, n3 = noise(H, W, 160, 1.6), .6 * noise(H, W, 42) + .6 * noise(H, W, 120, .07), noise(H, W, 9)
    end = np.exp(-Y / 4.) + np.exp(-(L - Y) / 4.)
    soot += np.clip(.10 + .07 * n1 + .05 * n2 + .03 * n3, 0, 1) + .34 * end * (1 + .3 * n2) + .30 * np.exp(-A / .22) * (1 + .4 * n3) + .16 * np.clip((A - 8.2) / 2.2, 0, 1) * (1 + .4 * n1)
    soot -= .07 * np.exp(-((A - .95) / .35) ** 2)                                     # backs and shoulders keep this band cleaner
    out = np.dstack([np.clip(wet, 0, 1), np.clip(lime, 0, 1), np.clip(rust, 0, 1), np.clip(soot, 0, 1)])
    cv2.imwrite(str(R / 'wall_a.png'), (out[::-1, :, :3] * 255).astype('uint8')); cv2.imwrite(str(R / 'wall_s.png'), (out[::-1, :, 3] * 255).astype('uint8'))      # a: rust, lime, wet
    prev = np.clip(1 - out[..., 3:] * .9, 0, 1) * np.array([.9, .95, .95]); cv2.imwrite(str(R / '_wall_preview.jpg'), (prev[::-1][::2, ::2] * 255).astype('uint8'))
if __name__ == '__main__': R.mkdir(exist_ok=True); floor(); wall(); print('S', S)
