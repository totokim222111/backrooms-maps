"""place.py: level 0 and the living room somebody made in it -> data/static.npz, data/lamps.npy, data/spots.json. metres, z up; the open side of the room is y = 0, its fire at y = 5.5"""
import numpy as np, json, os, sys; from kit import *; from tree import tree, RGBW
H = 2.7; CELL = .25; X0, Y0, NX, NY = -24., -40., 192, 224; rng = np.random.default_rng(11); m = Mesh(); LAMPS = []; SP = {}
RX, RY = 3.0, 5.5
W = np.zeros((NX, NY), bool); ij = lambda x, y: (int(round((x - X0) / CELL)), int(round((y - Y0) / CELL)))
def wall(x0, y0, x1, y1): a, b = ij(x0, y0), ij(x1, y1); W[max(a[0], 0):b[0], max(a[1], 0):b[1]] = 1
wall(-24, -40, 24, -39.75); wall(-24, 15.75, 24, 16); wall(-24, -40, -23.75, 16); wall(23.75, -40, 24, 16)
for x, y in ((-4.5, -29), (3.75, -27.5), (-4.75, -21.5), (4.25, -19), (-4.25, -13.25), (4.5, -11), (-6, -5.5), (6, -4.25)): wall(x - .375, y - .375, x + .375, y + .375)      # pillars beside the way
for r in ((-9, -34, -6.5, -33.75), (-6.75, -34, -6.5, -30), (6, -33, 6.25, -29), (6, -33, 11, -32.75), (-12, -26, -7, -25.75), (-7.25, -26, -7, -23), (7, -24.5, 7.25, -20), (7, -24.5, 13, -24.25), (-10, -18, -6.5, -17.75), (-6.75, -18, -6.5, -15.5), (6.75, -15.5, 11.5, -15.25), (6.75, -15.5, 7, -13), (-13, -10, -8, -9.75), (-8.25, -12.5, -8, -7.5), (8.5, -9, 8.75, -4), (8.5, -9, 14, -8.75), (-9, -3, -8.75, 4), (9, 0, 9.25, 6), (-9, 7, 4, 7.25), (4, 7, 4.25, 11), (-3, 10, -2.75, 14)): wall(*r)
for _ in range(60):
    x, y, l = rng.uniform(-23, 23), rng.uniform(-38, 14), rng.uniform(2, 7)
    if abs(x) < 9.5 and y < 8: continue
    x, y, l = (np.round(q / CELL) * CELL for q in (x, y, l)); wall(x, y, x + l, y + .25) if rng.random() < .5 else wall(x, y, x + .25, y + l)
wall(-RX - .25, 0, -RX, RY + .25); wall(RX, 0, RX + .25, RY + .25); wall(-RX - .25, RY, RX + .25, RY + .25); inside = lambda i, j: (abs(X0 + (i + .5) * CELL) < RX) & (0 < Y0 + (j + .5) * CELL) & (Y0 + (j + .5) * CELL < RY)
# ---- walls: runs of cell sides
def face(p, a, L):
    near = -7 < p[1] < 6 and abs(p[0]) < 9; st = .10 if near else .25; m.panel(p + Z * .10, a * L, Z * (H - .10), 'wall', step=st); n = np.cross(a, Z); q = p + n * .012; m.panel(q, a * L, Z * .10, 'trim', step=st); m.panel(p + n * .012 + Z * .10, a * L, -n * .012, 'trim')
def runs(mask):
    d = np.diff(np.r_[0, mask.astype(int), 0]); return zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))
for i in range(1, NX):
    for sg, mk in ((1, W[i - 1] & ~W[i]), (-1, W[i] & ~W[i - 1])):
        x = X0 + i * CELL
        for a, b in runs(mk):
            ya, yb = Y0 + a * CELL, Y0 + b * CELL
            if abs(abs(x) - RX) < .01 and ya > -.01 and yb < RY + .01 and sg * x < 0: continue                                            # the room's own walls are made below, finer
            face(v3(x, ya if sg > 0 else yb, 0), Y if sg > 0 else -Y, yb - ya)
for j in range(1, NY):
    for sg, mk in ((1, W[:, j - 1] & ~W[:, j]), (-1, W[:, j] & ~W[:, j - 1])):
        y = Y0 + j * CELL
        for a, b in runs(mk):
            xa, xb = X0 + a * CELL, X0 + b * CELL
            if abs(y - RY) < .01 and sg < 0 and abs(xa + xb) < .1 and xb - xa < 6.2: continue
            face(v3(xb if sg > 0 else xa, y, 0), -X if sg > 0 else X, xb - xa)
# ---- floor and ceiling, finer in front of the room; troffers in the tile grid
TR = [(x, y) for y in np.arange(-38.4, 15, 3.0) for x in np.arange(-21.6, 22, 3.6)]; TR = [(round(x / .6) * .6, round(y / .6) * .6) for x, y in TR]; blocked = lambda x, y: W[ij(x, y)[0]:ij(x + 1.2, y)[0], ij(x, y)[1]:ij(x, y + .6)[1]].any(); TR = [(x, y) for x, y in TR if not blocked(x, y) and not (abs(x + .6) < RX and -.6 < y < RY)]
hole = np.zeros((NX * 5, NY * 5), bool)                                                                                                  # 5 cm raster of the lamps in the ceiling
def grp(x, y): return 3 if abs(x + .6) > 6 or y > 0 else 0 if y < -22 else 1 if y < -12 else 2
TUBES = []; from mats import M as MT
for x, y in TR:
    a = abs(x + .6); p = .62 if y < -30 else .45 if y < -20 else .28 if y < -10 else .0 if (y > -7 and a < 7) else .22; lit = rng.random() < p; g_ = grp(x, y)
    if a < 6 and -37 < y < -8: lit = {-35: 1, -32: 0, -29: 1, -26: 1, -23: 0, -20: 1, -17: 0, -14: 1, -11: 0}.get(int(round((y + 35.4) / 3)) * 3 - 35, 0) == 1 and (a < 2 or rng.random() < .5)
    if lit: TUBES += [[x + .03 + 1.14 * q, y + .30, H - .014, g_, *(np.array(MT['tube']['emis']) * MT['tube']['gain'] * 1.14 * .54 / 4), 1] for q in (.125, .375, .625, .875)] if a < 8 else [[x + .03 + 1.14 * q, y + .30, H - .014, g_, *(np.array(MT['tube']['emis']) * MT['tube']['gain'] * 1.14 * .54 / 2), 1] for q in (.25, .75)]
    m.face = g_; m.panel((x + .03, y + .57, H - .012), X * 1.14, -Y * .54, 'tube' if lit else 'dead', step=.3 if lit else None, uv=(0, 0, 1, 1)); m.face = 0
    for lo, hi in (((x, y), (x + 1.2, y + .03)), ((x, y + .57), (x + 1.2, y + .60)), ((x, y), (x + .03, y + .6)), ((x + 1.17, y), (x + 1.2, y + .6))): m.box((*lo, H - .018), (*hi, H + .01), 'grid', drop='z+')
rows = lambda j: runs(~W[:, j] & ~np.array([inside(i, j) for i in range(NX)]))
for j in range(NY):
    y = Y0 + j * CELL
    for a, b in rows(j):
        xa, xb = X0 + a * CELL, X0 + b * CELL; seg_ = [(xa, xb, .25)]
        if -6.5 <= y < 0:
            seg_ = [s for s in ((xa, min(xb, -6), .25), (max(xa, -6), min(xb, 6), .0625), (max(xa, 6), xb, .25)) if s[1] - s[0] > .01]
        for u, v, st in seg_: m.panel((u, y, 0), X * (v - u), Y * CELL, 'carpet', step=st, uv=(u, y, v, y + CELL)); m.panel((u, y + CELL, H), X * (v - u), -Y * CELL, 'ceil', step=max(st, .125), uv=(u, y + CELL, v, y))
# ---- the living room
m.panel((-RX, 0, 0), X * 2 * RX, Y * RY, 'carpet', step=.05, uv=(-RX, 0, RX, RY)); m.panel((-RX, RY, H), X * 2 * RX, -Y * RY, 'ceil', step=.08, uv=(-RX, RY, RX, 0))
for s in (-1, 1): p = v3(s * RX, RY if s > 0 else 0, 0) if s > 0 else v3(-RX, RY, 0); p = v3(-RX, 0, 0) if s < 0 else v3(RX, RY, 0); a = Y if s < 0 else -Y; m.panel(p + Z * .1, a * RY, Z * (H - .1), 'wall', step=.05); n = np.cross(a, Z); m.panel(p + n * .012, a * RY, Z * .1, 'trim', step=.05); m.panel(p + n * .012 + Z * .1, a * RY, -n * .012, 'trim')
WX, WZ, WW, WH = 1.86, 1.70, 1.02, .98                                                                                                  # window: centre, size
def back(x0, x1, z0, z1): m.panel((x0, RY, z0), X * (x1 - x0), Z * (z1 - z0), 'wall', step=.05, uv=(x0, z0, x1, z1))
back(-RX, WX - WW / 2, 0, H); back(WX + WW / 2, RX, 0, H); back(WX - WW / 2, WX + WW / 2, 0, WZ - WH / 2); back(WX - WW / 2, WX + WW / 2, WZ + WH / 2, H); m.panel((-RX, RY - .012, 0), X * 2 * RX, Z * .1, 'trim', step=.05)
xa, xb, za, zb = WX - WW / 2, WX + WW / 2, WZ - WH / 2, WZ + WH / 2; d = .20
m.panel((xa, RY, za), X * WW, Y * d, 'white', step=.05); m.panel((xa, RY + d, zb), X * WW, -Y * d, 'white', step=.05); m.panel((xa, RY + d, za), -Y * d, Z * WH, 'white', step=.05); m.panel((xb, RY, za), Y * d, Z * WH, 'white', step=.05)
m.face = 9; m.panel((xa - .0, RY + d, za), X * WW, Z * WH, 'night', step=.1, uv=(.30, .30, .70, .75)); m.face = 0
fy = RY + .13
for lo, hi in (((xa, za), (xa + .045, zb)), ((xb - .045, za), (xb, zb)), ((xa, za), (xb, za + .05)), ((xa, zb - .045), (xb, zb)), ((WX - .016, za), (WX + .016, zb)), ((xa, WZ + .02), (xb, WZ + .048))): m.box((lo[0], fy - .02, lo[1]), (hi[0], fy + .02, hi[1]), 'white')
m.panel((xa, fy, za), X * WW, Z * WH, 'glass'); m.bev((xa - .09, RY - .10, za - .035), (xb + .09, RY + .06, za), 'white', .010)
for lo, hi in (((xa - .07, za), (xa, zb + .07)), ((xb, za), (xb + .07, zb + .07)), ((xa, zb), (xb, zb + .07))): m.box((lo[0], RY - .022, lo[1]), (hi[0], RY + .001, hi[1]), 'white')
for x in np.linspace(xa + .05, xb - .05, 26): h_ = .018 + .020 * abs(np.sin(x * 9)) + .03 * np.exp(-min(x - xa, xb - x) / .06); m.lathe([(.030, 0), (.024, h_ * .7), (1e-3, h_)], 'marsh', 9, (x, fy + .035, za + .05 + .001), c=(1, 1, 1.05))   # snow on the outer ledge
m.tube([(xa - .22, RY - .085, zb + .15), (xb + .22, RY - .085, zb + .15)], .011, 'brass', 10)
for s, x0 in ((-1, xa - .20), (1, xb + .20)):                                                                                             # curtains, drawn aside
    zt, zl = zb + .14, .40 if s > 0 else 1.06; t = np.linspace(0, 1, 60); z_ = np.linspace(0, 1, 34); T_, Z_ = np.meshgrid(t, z_); pin = np.exp(-((Z_ - .60) / .16) ** 2); w_ = (.34 - .15 * pin); xx = x0 - s * T_ * w_ * 1. - s * 0; yy = RY - .085 + .030 * np.sin(T_ * 2 * np.pi * 6.5 + .8 * np.sin(Z_ * 5)) * (1 - .4 * pin); P = np.stack([xx, yy, zt - Z_ * (zt - zl)], -1); gu = np.gradient(P, axis=1); gv = np.gradient(P, axis=0); n = unit(np.cross(gu, gv)); n = np.where(n[..., 1:2] > 0, -n, n); k = (np.arange(33)[:, None] * 60 + np.arange(59)).ravel(); m.raw(P, n.reshape(-1, 3), np.stack([T_ * .9, Z_ * 1.9], -1).reshape(-1, 2), np.concatenate([np.stack([k, k + 1, k + 61], 1), np.stack([k, k + 61, k + 60], 1)]), 'curtain')
# the chimney breast and the fire place
BX, BY = .80, RY - .42; OX, OZ0, OZ1 = .43, .10, .80
bk = lambda o, a, b, u0, v0: m.panel(o, a, b, 'brick', step=.03, uv=(u0, v0, u0 + np.linalg.norm(a), v0 + np.linalg.norm(b)))
bk((-BX, BY, 0), X * (BX - OX), Z * H, 0, 0); bk((OX, BY, 0), X * (BX - OX), Z * H, BX + OX, 0); bk((-OX, BY, OZ1), X * 2 * OX, Z * (H - OZ1), BX - OX, OZ1); bk((-OX, BY, 0), X * 2 * OX, Z * OZ0, BX - OX, 0); bk((-BX, RY, 0), -Y * .42, Z * H, .3, 0); bk((BX, BY, 0), Y * .42, Z * H, .1, 0)
s_ = lambda o, a, b: m.panel(o, a, b, 'soot', step=.03); FB = RY - .02; IX = .30
s_((-OX, BY, OZ0), X * 2 * OX, Y * (FB - BY)); s_((-IX, FB, OZ0), X * 2 * IX, Z * (OZ1 + .25 - OZ0)); m.quad([(-OX, BY, OZ0), (-IX, FB, OZ0), (-IX, FB, OZ1 + .25), (-OX, BY, OZ1 + .25)], 'soot'); m.quad([(IX, FB, OZ0), (OX, BY, OZ0), (OX, BY, OZ1 + .25), (IX, FB, OZ1 + .25)], 'soot'); m.panel((-OX, FB, OZ1 + .25), X * 2 * OX, -Y * (FB - BY), 'black'); s_((OX, BY + .06, OZ1), -X * 2 * OX, Z * .25)
m.box((-OX - .02, BY - .012, OZ1 - .005), (OX + .02, BY + .06, OZ1 + .035), 'steel', c=(.25, .24, .23)); m.bev((-1.02, BY - .46, 0), (1.02, BY, .055), 'stone', .008); m.box((-1.02, BY - .46, .0), (1.02, BY, .056), 'stone', step=.04, drop='z-')
m.bev((-.98, BY - .235, 1.205), (.98, BY + .02, 1.275), 'wood', .010); m.box((-.975, BY - .232, 1.21), (.975, BY + .01, 1.2756), 'wood', step=.03, drop='z-'); [m.bev((s * .74 - .055, BY - .16, 1.03), (s * .74 + .055, BY + .01, 1.206), 'wood', .012) for s in (-1, 1)]
SP['mantel'] = 1.2756
# grate, logs, embers
for x in np.linspace(-.27, .27, 7): m.tube([(x, BY + .06, OZ0 + .10), (x, BY + .07, OZ0 + .055), (x, FB - .09, OZ0 + .055)], .009, 'dark', 6)
for y in (BY + .09, FB - .11): m.tube([(-.31, y, OZ0 + .05), (.31, y, OZ0 + .05)], .009, 'dark', 6)
def log(a, b, r, seed):
    g = np.random.default_rng(seed); a, b = v3(*a), v3(*b); n = 26; t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None] + g.normal(0, .0015, (n, 3)); m.tube(P, r * (1 + .07 * np.sin(t * 9 + seed) + g.normal(0, .02, n)), 'bark', 18, c=(.55, .42, .36), caps=False); d = unit(b - a)
    for e, q in ((a, -d), (b, d)): u = unit(np.cross(q, Z)); w = np.cross(q, u); an = np.linspace(0, 2 * np.pi, 19); m.raw(np.r_[e[None], e + (np.cos(an)[:, None] * u + np.sin(an)[:, None] * w) * r], q, np.r_[[(0, 0)], np.c_[np.cos(an), np.sin(an)] * r], [[0, i + 1, i + 2] for i in range(18)], 'cut', (.5, .35, .25))
cz = OZ0 + .064; log((-.30, BY + .16, cz + .055), (.30, BY + .145, cz + .058), .054, 1); log((-.27, BY + .285, cz + .058), (.29, BY + .275, cz + .055), .056, 2); log((-.25, BY + .225, cz + .150), (.22, BY + .20, cz + .160), .048, 3); log((-.06, BY + .12, cz + .19), (.25, BY + .30, cz + .245), .036, 4)
g = np.random.default_rng(5); m.face = 11
for _ in range(420): x, y = g.uniform(-.28, .28), g.uniform(BY + .09, FB - .09); r = g.uniform(.006, .018); q = g.random(); m.bev((x - r, y - r, OZ0 + .004), (x + r, y + r, OZ0 + .004 + r * 1.6), 'ember' if q < .55 else 'dark', r * .3, c=(1, 1, 1) if q >= .55 else tuple(np.array([1., .8, .7]) * g.uniform(.25, 1.1)), seg=1)
for _ in range(90): t = g.uniform(-.24, .24); w = g.uniform(0, 6.28); r = .0555; m.bev((t - .012, BY + .15 + r * np.cos(w) - .006, cz + .057 + r * np.sin(w) - .006), (t + .012, BY + .15 + r * np.cos(w) + .006, cz + .057 + r * np.sin(w) + .006), 'ember', .004, c=tuple(np.array([1., .8, .7]) * g.uniform(.2, .9)), seg=1) if np.sin(w) < .3 else None
m.face = 0; SP['fire'] = [0., BY + .215, OZ0 + .30]; SP['fbox'] = [[-.36, BY + .05, OZ0 + .10], [.36, FB - .02, OZ0 + .86]]
for k in range(5): m.tube([(-1.16 + k * .012, BY - .10 - k * .02, .0), (-1.12, RY - .02 - .05 * k, .02)], .035, 'bark', 9) if False else None
for i, (x, z) in enumerate([(x, z) for z, n in ((.045, 5), (.13, 4), (.215, 3), (.30, 2)) for x in np.arange(n) * .092 - (n - 1) * .046]): log((1.02 + .0 + x * .9 + .16, BY - .06 + .02 * (i % 3), z + .012), (1.02 + x * .9 + .16, RY - .05, z + .012), .043, 20 + i)                        # stacked wood beside it
# tools
m.lathe([(.075, 0), (.075, .012), (.012, .02)], 'dark', 18, (-1.13, BY - .06, .0)); m.tube([(-1.13, BY - .06, 0), (-1.13, BY - .06, .62)], .007, 'dark', 8); m.tube([(-1.17, BY - .06, .55), (-1.09, BY - .06, .55)], .005, 'dark', 6); [m.tube([(-1.17 + .08 * i, BY - .085, .57), (-1.17 + .08 * i, BY - .085, .10)], .0055, 'brass' if i else 'dark', 8) for i in (0, 1)]
# clock on the mantel
cx, cy, cz = 0., BY - .10, 1.2756; m.bev((cx - .17, cy - .055, cz), (cx + .17, cy + .055, cz + .035), 'woodgloss', .008); a = np.linspace(0, np.pi, 30); out = [(cx + .135 * np.cos(q), cz + .15 + .135 * np.sin(q)) for q in a]; pr = [(cx + .135, cz + .035)] + out + [(cx - .135, cz + .035)]
for i in range(len(pr) - 1): (x0, z0), (x1, z1) = pr[i], pr[i + 1]; m.quad([(x0, cy - .045, z0), (x0, cy + .045, z0), (x1, cy + .045, z1), (x1, cy - .045, z1)], 'woodgloss')
c0 = np.array([(x, cy - .045, z) for x, z in pr]); m.raw(np.r_[[(cx, cy - .045, cz + .12)], c0], -Y, np.r_[[(0, .12)], c0[:, [0, 2]] - (0, cz)], [[0, i + 2, i + 1] for i in range(len(pr) - 1)], 'woodgloss'); zc = cz + .150; ax = (X, Z, -Y)
an = np.linspace(0, 2 * np.pi, 49); u0, v0, ur = 512 / 2048, 1 - 1650 / 2048, 360 / 2048; m.raw(np.r_[[(cx, cy - .050, zc)], np.c_[cx + .100 * np.cos(an), np.full(49, cy - .050), zc + .100 * np.sin(an)]], -Y, np.r_[[(u0, v0)], np.c_[u0 + ur * np.cos(an), v0 + ur * np.sin(an)]], [[0, i + 1, i + 2] for i in range(48)], 'sign'); m.lathe([(.100, .004), (.103, .014), (.110, .016), (.114, .006), (.114, 0)], 'brass', 48, (cx, cy - .045, zc), ax=ax); SP['clock'] = [cx, cy - .053, zc]
# candles, garland with small lamps on the mantel
for x, h_ in ((-.72, .16), (-.60, .11), (.62, .13), (.74, .18)): p = v3(x, BY - .12, 1.2756); m.lathe([(.040, 0), (.042, .006), (.018, .012), (.016, .02)], 'brass', 20, p); m.lathe([(.0145, .012), (.0145, h_), (.011, h_ - .004), (1e-4, h_ - .005)], 'wax', 14, p); m.tube([p + Z * (h_ - .005), p + Z * (h_ + .008)], .0009, 'dark', 4); LAMPS.append((p + Z * (h_ + .03), 10, v3(1., .50, .16) * .085)); SP.setdefault('candles', []).append([*(p + Z * (h_ + .006))]); m.face = 10; m.lathe([(1e-4, h_ + .003), (.0030, h_ + .006), (.0048, h_ + .013), (.0044, h_ + .020), (.0026, h_ + .029), (1e-4, h_ + .040)], 'flamelet', 12, p); m.face = 0
g = np.random.default_rng(8); t = np.linspace(-.95, .95, 200); P = np.c_[t, BY - .245 + .010 * np.sin(t * 21), 1.262 - .060 * np.abs(np.sin((t + .95) / 1.9 * np.pi * 4)) + .004 * np.sin(t * 50)]; V, N_, C, I = [], [], [], []
for i in range(9000): j = g.integers(0, 199); p = P[j] + (P[j + 1] - P[j]) * g.random(); q = unit(g.normal(size=3) * (.6, 1, 1) + (g.choice((-1, 1)) * .5, -.2, 0)); w = unit(np.cross(q, g.normal(size=3))) * .0012; V += [p - w, p + w, p + q * g.uniform(.022, .046)]; nn = unit(np.cross(q, w)); nn = nn if nn[1] < 0 else -nn; N_ += [nn] * 3; c = np.array([.030, .080, .026]) * g.uniform(.6, 1.3); C += [c * .6, c * .6, c * 1.2]
m.raw(V, N_, 0, np.arange(27000).reshape(-1, 3), 'needle', np.array(C))
for i in range(26): p = P[int(3 + i * 7.6)] + (0, -.022, g.uniform(-.018, .018)); m.face = 10; m.lathe([(.0035, 0), (.0045, .008), (1e-4, .016)], 'bulb', 7, p, c=(1., .60, .26)); m.face = 0; LAMPS.append((p - Y * .02, 10, v3(1., .55, .22) * .010))
for i in range(9): p = P[12 + i * 22] + (0, -.02, -.012); a_ = np.linspace(-np.pi / 2, np.pi / 2, 9); [m.lathe(np.c_[np.maximum(.009 * np.cos(a_), 1e-4), .009 * np.sin(a_)], 'gloss', 10, p + g.normal(0, .010, 3), c=(.55, .02, .02)) for _ in range(3)]
# the tree
TP = (-1.86, 4.62, 0.); L_, nd = tree(m, TP); LAMPS += L_; SP['tree'] = TP; m.lathe([(.16, 0), (.17, .02), (.13, .15), (.135, .17), (.12, .17), (.11, .02)], 'steel', 28, TP, c=(.5, .12, .10)); a = np.linspace(0, 2 * np.pi, 97)
for r0, r1, z0, z1 in ((.10, .42, .030, .012),): m.raw(np.r_[np.c_[TP[0] + r0 * np.cos(a), TP[1] + r0 * np.sin(a), np.full(97, z0)], np.c_[TP[0] + r1 * (1 + .03 * np.sin(a * 9)) * np.cos(a), TP[1] + r1 * (1 + .03 * np.sin(a * 9)) * np.sin(a), z1 + .006 * np.sin(a * 17)]], Z, np.r_[np.c_[np.cos(a), np.sin(a)] * r0, np.c_[np.cos(a), np.sin(a)] * r1], np.concatenate([np.stack([np.arange(96), np.arange(96) + 97, np.arange(96) + 98], 1), np.stack([np.arange(96), np.arange(96) + 98, np.arange(96) + 1], 1)]), 'knit', c=(.62, .05, .05))
# lamps on a cord along the carpet, from the start of the way into the room
s = np.linspace(0, 1, 900); yy = -34 + s * 36.2; xx = .62 * np.sin(yy * .33 + 1) * np.clip((-yy) / 6, .3, 1) + .22 * np.sin(yy * 1.13) + np.interp(yy, [-3, 0, 2.2], [0, -1.6, -2.35]); P = np.c_[xx, yy, np.full(900, .006)]; m.tube(P, .0032, 'green', 5, c=(.02, .05, .02), caps=False); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.random.default_rng(14); SP['cord'] = P[::6].round(3).tolist()
for i, r in enumerate(np.arange(.1, run[-1], .30)): p = np.array([np.interp(r, run, P[:, j]) for j in range(3)]); a_ = g.uniform(0, 6.28); d = v3(np.cos(a_), np.sin(a_), .22); d = unit(d); ax = (unit(np.cross(d, Z)), np.cross(d, unit(np.cross(d, Z))), d); c = RGBW[i % 5]; m.lathe([(.005, .0), (.005, .016)], 'green', 6, p + Z * .004, c=(.02, .06, .02), ax=ax); m.face = 4; m.lathe([(.0055, .016), (.0085, .026), (.0075, .040), (.003, .050), (1e-4, .052)], 'bulb', 9, p + Z * .004, c=c, ax=ax); m.face = 0; LAMPS.append((p + d * .035 + Z * .055, 4, c * .055))
exec(open('room.py', encoding='utf-8').read())
if __name__ == '__main__':
    d = m.done(); np.savez('data/static.npz', **d); np.save('data/tubes.npy', np.array(TUBES, 'f4')); print('tube points', len(TUBES)); np.save('data/lamps.npy', np.array([[*p, g_, *c, 0] for p, g_, c in LAMPS], 'f4')); json.dump(SP, open('data/spots.json', 'w'), default=float); print('triangles', len(d['i']), 'corners', len(d['v']), 'needles', nd, 'lamps', len(LAMPS), 'troffers', len(TR))
