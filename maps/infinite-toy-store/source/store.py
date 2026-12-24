"""store.py: the two cells of the store -> data/scene.npz. cell 0 repeats for ever, cell 1 is the one with the round window in the ceiling. local coordinates, 24 x 24 m, z up"""
import sys, time, numpy as np
from kit import *; from toys import *; import toys
CELL, HC = 24., 3.6; WY = -4.2; RS, ZT = 3.0, 4.8; HOLE = np.array([0., -2.6, .52]); K = 1 / 300; RH = RS * K; BASE = np.array([0., -1.9]); RB = 1.12; BH = .52
GX = [-10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.5, 10.5]; ROWS = [-9, -3, 3, 9]; LV = (.14, .52, .88, 1.20); TOP = 1.50
def lattice_string(m, P, sp, r, ab, seed, wire=True, k=2.6, w=.03, off=0.):
    """bulbs along a line, and flat glowing strips in their place for the bake"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(L[-1] / sp); s = (np.arange(n) + .5) * L[-1] / n; Q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); g = np.random.default_rng(seed); o = g.integers(5)
    for i, q in enumerate(Q): c = BC[(i + o) % 5]; A = 'A' if (i // 1) % 2 == ab else 'B'; sph(m, q, r, 'bulb' + A, c, 6 if r < .012 else 8, (1, 1, 1.35)); m.lathe([(r * .7, -r * .3), (r * .7, r * .9)], 'dark', 5, q + Z * r * 1.0)
    if wire: m.tube(P + Z * r * 1.9, .0025, 'dark', 4, caps=False)
    st = 1.2; nn = max(1, int(round(L[-1] / st)))
    for j in range(nn):
        a, b = L[-1] * j / nn, L[-1] * (j + 1) / nn; pa, pb = (np.array([np.interp(x, L, P[:, i]) for i in range(3)]) for x in (a, b)); d = pb - pa; sd = unit(np.cross(d, Z)); c = np.array(BC[(j + o) % 5]) * .55 + np.array(BC[(j + o + 1) % 5]) * .25 + np.mean(BC, 0) * .2; e = c * k * (r / .008) ** 2 * (.16 / sp) * (.03 / w)
        for v in (sd, unit(np.cross(sd, d))): m.panel(pa - v * w / 2 + Z * off, d, v * w, 'stripA' if j % 2 else 'stripB', tuple(e), two=True)
def garland(m, P, seed, r=.045, dens=300):
    """tinsel: flat needles around a line"""
    g = np.random.default_rng(seed); P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(L[-1] * dens); s = np.sort(g.uniform(0, L[-1], n)); Q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); T_ = unit(P[-1] - P[0] if len(P) == 2 else np.stack([np.interp(s + .01, L, P[:, i]) for i in range(3)], 1) - np.stack([np.interp(s - .01, L, P[:, i]) for i in range(3)], 1)); V = unit(np.cross(g.normal(size=(n, 3)), T_)) + T_ * g.normal(0, .35, (n, 1)); V = unit(V) * (r * g.uniform(.75, 1.25, (n, 1))); E = unit(np.cross(V, np.broadcast_to(T_, V.shape))) * .004; A = np.stack([Q - E, Q + E, Q + V + E * .3], 1).reshape(-1, 3); N = unit(V); I = np.arange(n * 3).reshape(-1, 3); m.raw(A, np.repeat(N, 3, 0), A[:, :2], np.concatenate([I, I[:, ::-1]]), 'needle', np.repeat(g.uniform(.6, 1.6, (n, 1)), 3, 0) * np.ones(3)); m.tube(P, .006, 'needle', 4, caps=False)
UPX = -26; _T, _B = {}, {}
def toy(kind, g, i):
    """one of 14 ready made copies of each kind"""
    k = (kind, int(g.integers(14)))
    if k not in _T: m, w, t = make(kind, np.random.default_rng(k[1] * 31 + len(kind) * 7 + ord(kind[0])), k[1]); _T[k] = m.one(), w, t
    return _T[k]
def unitbox(i):
    if i not in _B: _B[i] = box(1, 1, 1, i).one()
    return _B[i]
def make(kind, g, i):
    """one product: mesh and its width. everything that has a face looks up"""
    c = PAL[g.integers(8)]
    if kind == 'bear': return bear(3600, tuple(np.array([1, 1, 1.]) * g.uniform(1.05, 1.45) * [(1, 1, 1), (1.15, 1.0, .85), (.72, .66, .62), (1.2, 1.12, 1.05)][i % 4])), .47, UPX
    if kind == 'duck': return duck(YEL if g.random() < .8 else c, .085), .24, -20
    if kind == 'robot': return robot(c, .30, PAL[g.integers(8)]), .22, -9
    if kind == 'soldier': return soldier(.33, [RED, BLU, GRN, RED][i % 4]), .155, -8
    if kind == 'drum': return drum(.12, c), .30, 0
    if kind == 'rings': return rings(1.1), .20, 0
    if kind == 'car': o = Mesh(); return o.add(car(c, 1.1), rot(g.uniform(-14, 14))), .17, 0
    if kind == 'top': return top_(c, CRE, PAL[g.integers(8)]), .27, 0
    if kind == 'jack': return jack(c), .22, -8
    if kind == 'xylo': return xylo(), .40, 0
    if kind == 'rocket': return rocket(c), .20, 0
    if kind == 'ball': o = Mesh(); r = .13; return ball(o, (0, 0, r), r, [c, CRE] * 3 if i % 2 else [c, YEL, CRE, BLU, CRE, RED], 18, 10, (g.uniform(0, 180), 'x'), 'gloss'), .28, 0
    if kind == 'gift': w, d, h = g.uniform(.16, .30), g.uniform(.14, .26), g.uniform(.10, .26); k = int(g.integers(1, 16)); return gift(w, d, h, k, [CRE, YEL, RED, GRN][k % 4]), w + .03, 0
    if kind == 'blocks':
        o = Mesh(); s = .075; [o.add(cube(s * .97, int(g.integers(16))), mat(rot(g.uniform(-7, 7))[:3, :3], ((x - (3 - l) / 2 + .5) * s, 0, l * s))) for l in range(4) for x in range(4 - l - (l > 2)) if 4 - l > x]; return o, .33, 0
SIZES = {}
def dims(i): g = np.random.default_rng(100 + i); a = g.uniform(.85, 1.25); h = g.uniform(.20, .31); return h * 1.125 * a if a < 1.2 else h * 1.3, g.uniform(.07, .13), h
def side(m, xc, y0, y1, s, cat, g, seed):
    """fill one long side: s = +1 faces +x"""
    R0 = rot(90 * s)[:3, :3]
    for l, z in enumerate(LV):
        hmax = (LV[l + 1] if l + 1 < len(LV) else TOP + .12) - z - .05; y = y0 + .06; i = int(g.integers(36)); kd = cat[l % len(cat)]; n = 0
        while y < y1 - .10:
            if kd == 'box' or (kd in ('car', 'rings') and g.random() < .25):
                i = int(g.integers(36)); w, d, h = dims(i); q = min(1., hmax / h); w, h = w * q, h * q; rep = int(g.integers(2, 5))
                for r in range(rep):
                    if y + w > y1 - .03: break
                    k = 2 if h * 2 < hmax and g.random() < .7 else 1
                    if g.random() > .05: [m.add(unitbox(i), mat(R0 @ rot(g.normal(0, 1.6))[:3, :3] @ np.diag((w * .985, d, h * .995)), (xc + s * (.40 - d / 2 + g.normal(0, .006)), y + w / 2, z + .013 + h * e))) for e in range(k)]
                    y += w + .006
                y += g.uniform(.0, .05); continue
            o, w, tilt = toy(kd, g, n); n += 1
            if y + w > y1 - .03: break
            big = kd == 'bear'; sc = 1. if not big else min(1., hmax / .60) * g.uniform(.90, 1.0); dx = .23 if not big else .26
            if g.random() > .04: m.add(o, mat(R0 @ rot(g.normal(0, 5))[:3, :3] @ rot(tilt + g.normal(0, 3) * (tilt != 0) + 7 * big, 'x')[:3, :3], (xc + s * dx, y + w * sc / 2, z + .013 + (.035 if big else 0)), sc))
            y += w * sc + g.uniform(.0, .03)
def gondola(m, xc, y0, y1, cats, g, seed, poster):
    L = y1 - y0; w = .42; m.box((xc - w, y0, 0), (xc + w, y1, .11), 'white', c=(.75, .75, .78)); m.box((xc - .015, y0, .11), (xc + .015, y1, TOP), 'peg', step=.5)
    for z in LV: m.box((xc - w, y0, z - .012), (xc + w, y1, z + .012), 'white', step=.5)
    m.box((xc - .20, y0, TOP - .02), (xc + .20, y1, TOP), 'white', step=.5)
    for s in (-1, 1):
        for l, z in enumerate(LV): r = (seed * 3 + l * 2 + s) % 8; o = (xc + s * (w + .003), y0 if s > 0 else y1, z - .030); n = max(1, int(round(L / 1.2))); [m.panel(np.add(o, (0, s * k * L / n, 0)), Y * s * L / n, Z * .045, 'tags', uv=(0, 1 - (r + 1) / 8 + .004, 1, 1 - r / 8 - .004)) for k in range(n)]
        side(m, xc, y0, y1, s, cats[(s + 1) // 2], g, seed)
        P = [(xc + s * .20, y0 + .02, TOP + .035), (xc + s * .20, y1 - .02, TOP + .035)]; garland(m, P, seed * 7 + s); lattice_string(m, [(p[0] + s * .035, p[1], p[2] - .01) for p in P], .16, .0085, s > 0, seed * 11 + s, k=2.6, w=.16, off=.05)
    for y, e, q in ((y0, -1, poster), (y1, 1, poster + 3)):
        m.box((xc - .45, min(y, y + e * .03), 0), (xc + .45, max(y, y + e * .03), TOP), 'white', step=.5); q %= 8; uv = (q % 4 / 4 + .002, 1 - (q // 4 + 1) / 2 + .002, (q % 4 + 1) / 4 - .002, 1 - (q // 4) / 2 - .002); m.panel((xc - .36 * -e, y + e * .032, .10), X * .72 * -e, Z * 1.34, 'ends', uv=uv)
def sign(m, p, i, yaw=0, small=False):
    o = Mesh(); w, h = (1.2, .30); uv = (.002, 1 - (i + 1) / 8 + .002, .498, 1 - i / 8 - .002)
    if small: w = h = .42; uv = (.5 + (i % 2) / 8 + .001, 1 - (i // 2 + 1) / 8 + .001, .5 + (i % 2 + 1) / 8 - .001, 1 - (i // 2) / 8 - .001)
    o.panel((-w / 2, -.012, -h / 2), X * w, Z * h, 'sign', uv=uv); o.panel((w / 2, .012, -h / 2), -X * w, Z * h, 'sign', uv=uv); o.box((-w / 2, -.0115, -h / 2), (w / 2, .0115, h / 2), 'gloss', RED, drop='y-y+'); [o.tube([(s * w * .42, 0, h / 2), (s * w * .42, 0, HC - p[2])], .004, 'metal', 5, caps=False) for s in (-1, 1)]; m.add(o, rot(yaw, 'z', p))
def column(m, x, y): a = .25; m.box((x - a, y - a, 0), (x + a, y + a, HC), 'paper', step=.4, drop='z+z-'); m.box((x - a - .012, y - a - .012, 0), (x + a + .012, y + a + .012, .12), 'white')
CATS = {'mix1': ['box', 'box', 'box', 'gift'], 'bears': ['bear', 'bear', 'box', 'box'], 'bears2': ['box', 'bear', 'bear', 'duck'], 'robots': ['box', 'robot', 'robot', 'soldier'], 'army': ['box', 'soldier', 'soldier', 'soldier'], 'ducks': ['ball', 'duck', 'duck', 'box'], 'tops': ['ball', 'top', 'jack', 'rings'], 'blocks': ['blocks', 'blocks', 'rings', 'box'], 'cars': ['box', 'box', 'car', 'car'], 'music': ['drum', 'drum', 'xylo', 'box'], 'rock': ['box', 'rocket', 'rocket', 'box'], 'gifts': ['gift', 'gift', 'gift', 'gift'], 'jacks': ['box', 'jack', 'jack', 'rocket'], 'balls': ['ball', 'ball', 'box', 'box']}
PLANO = {(0, -1): ('mix1', 'cars'), (1, -1): ('tops', 'robots'), (2, -1): ('ducks', 'mix1'), (3, -1): ('music', 'box2'), (4, -1): ('army', 'blocks'), (5, -1): ('mix1', 'robots'), (6, -1): ('army', 'gifts'), (7, -1): ('rock', 'mix1'), (0, 1): ('balls', 'mix1'), (1, 1): ('mix1', 'gifts'), (2, 1): ('jacks', 'tops'), (3, 1): ('mix1', 'cars'), (4, 1): ('blocks', 'mix1'), (5, 1): ('army', 'bears'), (6, 1): ('bears2', 'music'), (7, 1): ('mix1', 'rock')}
CATS['box2'] = ['box', 'box', 'box', 'box']
def cell(cen, seed):
    m = Mesh(); g = np.random.default_rng(seed); H = CELL / 2
    if not cen: m.panel((-H, -H, 0), X * CELL, Y * CELL, 'floor', step=.16, uv=(-H, -H, H, H))
    else: m.panel((-H, -H, 0), X * CELL, Y * CELL, 'floor', step=.12, uv=(-H, -H, H, H))
    # ceiling with lamps let into it, .6 x 1.2 m
    LP = [(x, y) for y in ROWS for x in GX if not (cen and np.hypot(max(abs(x) - .3, 0), max(abs(y - WY) - .6, 0)) < RS + .35)]
    q = np.arange(-H, H + .01, .6); ncell = len(q) - 1; used = np.zeros((ncell, ncell), bool)
    for x, y in LP: i = int(round((x - .3 + H) / .6)); j = int(round((y - .6 + H) / .6)); used[i, j:j + 2] = True; x0, y0 = q[i], q[j]; m.box((x0 + .02, y0 + .02, HC - .045), (x0 + .58, y0 + 1.18, HC + .01), 'lens', drop='z+')
    ring = 6                                                                        # a square of 7.2 m is replaced by the round opening
    for i in range(ncell):
        for j in range(ncell):
            if used[i, j]: continue
            if cen and abs(q[i] + .3) < 3.6 and abs(q[j] + .3 - WY) < 3.6: continue
            m.panel((q[i], q[j] + .6, HC), X * .6, -Y * .6, 'ceil', step=.3, uv=(q[i], q[j] + .6, q[i] + .6, q[j]))
    if cen:
        n = 96; a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / 4; sq = 3.6 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))); P = []
        for t in np.linspace(0, 1, 4): r = RS * (1 - t) + sq * t; P.append(np.c_[r * np.cos(a), WY + r * np.sin(a), np.full(n + 1, HC)])
        P = np.concatenate(P); k = (np.arange(3)[:, None] * (n + 1) + np.arange(n)).ravel(); m.raw(P, -Z, P[:, :2], np.concatenate([np.stack([k, k + n + 2, k + n + 1], 1), np.stack([k, k + 1, k + n + 2], 1)]), 'ceil')
        z = np.linspace(HC - .06, ZT, 9); m.lathe([(RS, z[i]) for i in range(8, -1, -1)], 'white', 96, (0, WY, 0), c=(1.05, 1.04, 1.0)); m.lathe([(RS, HC - .06), (RS + .10, HC - .06), (RS + .10, HC)][::1], 'gloss', 96, (0, WY, 0), c=RED)
        an = np.linspace(0, 2 * np.pi, 97); R = lambda r, z: np.c_[r * np.cos(an), WY + r * np.sin(an), np.full(97, z)]; garland(m, R(RS + .06, HC - .10), 5, .06, 260); lattice_string(m, R(RS + .04, HC - .13), .19, .017, 0, 3, wire=False, k=2.2, w=.16, off=-.10); m.disc((0, WY, ZT - .02), RS, 'sky', 64, up=-1)
    for i, x in enumerate(GX):
        for j, s in enumerate((-1, 1)):
            y0, y1 = (1.5, 10.5) if s > 0 else (-10.5, -1.5)
            if cen and abs(x) < 5: y0, y1 = (3.3, 10.5) if s > 0 else (-10.5, -8.1)
            if cen and abs(x) < 2 and s > 0: y0 = 3.9
            c = PLANO[i, s]; gondola(m, x, y0, y1, [CATS[c[0]], CATS[c[1]]], g, i * 2 + j + 1, i * 3 + j)
    for x, y in [(-10.5, 0), (10.5, 0)] + ([] if cen else [(1.5, 0)]) + [(-7.5, 11.4), (4.5, 11.4)]: column(m, x, y) if abs(y) < 1 else None
    for x, y, s, big in ((-9, .0, 7, 0), (9, 0, 0, 0), (-3, 11.2, 2, 0), (3, 11.2, 4, 0), (9, 11.2, 3, 0), (-9, 11.2, 5, 0), (-6, -11.2, 1, 0), (6, 11.3, 6, 0)): sign(m, (x, y, 2.72), s, 0)
    for i, x in enumerate((-9, -6, -3, 0, 3, 6, 9)):
        for y in (1.15, -1.15): (None if cen and abs(x) < 5 else sign(m, (x, y, 2.35), (i + (y > 0)) % 16, 0, True))
    # stands in the cross aisles
    S = [('cage', -7.5, .0), ('horse', 7.6, .15), ('tree', 9.6, -.75), ('tree', -9.4, .8), ('gifts', 9.4, .55)] + ([] if cen else [('cage', 4.5, 0), ('tree', -1.5, 0), ('gifts', -3.6, .2)]) + [('tree', -10.3, 11.3), ('gifts', 7.5, 11.25), ('cage', -4.5, 11.35)]
    for k, x, y in S:
        if k == 'cage': m.add(cage(g), rot(0, 'z', (x, y, 0)))
        if k == 'tree': m.add(tree(2.0, int(abs(x * 10))), rot(g.uniform(0, 360), 'z', (x, y, 0)))
        if k == 'horse': [m.add(horse(), rot(a, 'z', (x + dx, y, 0))) for dx, a in ((-.55, -100), (.35, -84))]
        if k == 'gifts':
            for l in range(3):
                for e in range(5 - 2 * l): w = .34; i_ = int(g.integers(1, 16)); m.add(gift(w * g.uniform(.8, 1), w * g.uniform(.8, 1), .24, i_, [CRE, YEL, RED, GRN][i_ % 4]), rot(g.uniform(-15, 15), 'z', (x + (e - 2 + l) * .37, y + g.uniform(-.05, .05), l * .24)))
    # lights hung in arcs under the ceiling
    for y in (-10.8, -6 if not cen else -99, -1.2 if not cen else 1.2, 4.8, 10.4):
        if abs(y) > 50: continue
        for k in range(4): a = -12 + 6 * k; t = np.linspace(0, 1, 13); P = np.c_[a + 6 * t, np.full(13, y), HC - .06 - .42 * 4 * t * (1 - t)]; lattice_string(m, P, .30, .017, k % 2, int(k + y * 10 + 200), k=2.2, w=.24, off=-.10)
    if cen: base(m, g)
    return m
def base(m, g):
    """round stand with the snow village, a tunnel through it, and the small round hole"""
    cx, cy = BASE; n = 72; a = np.linspace(0, 2 * np.pi, n + 1); wt, ht, ty = .20, .36, cy + .12                          # tunnel: half width, height, line
    seg = np.abs(np.sin(a[:-1] + np.pi / n) * RB + cy - ty) < wt                                                          # wall pieces that the mouths take
    for i in range(n):
        p0, p1 = (np.array([cx + RB * np.cos(a[j]), cy + RB * np.sin(a[j]), 0]) for j in (i, i + 1)); c = RED if (i // 3) % 2 else CRE; z0 = ht + .03 if seg[i] else 0.; [m.panel(p0 + Z * (z0 + (BH - z0) * h / 3), p1 - p0, Z * (BH - z0) / 3, 'gloss', c) for h in range(3)]
    for s in (-1, 1):                                                                                                     # mouths and the dark behind them
        x = cx + s * (RB - .03); t = np.linspace(0, np.pi, 17); ar = np.c_[np.full(17, x), ty + (wt - .02) * np.cos(t), .18 + (ht - .20) * np.sin(t)]; ar = np.r_[[(x, ty + wt - .02, 0)], ar, [(x, ty - wt + .02, 0)]]; m.tube(ar + [s * .03, 0, 0], .028, 'snow', 8); lattice_string(m, ar[2:-2] + [s * .065, 0, 0], .055, .0075, 0, 4 + s, wire=False, k=.12)
        for b, c in zip(ar[:-1], ar[1:]): q = [b, c, c - [s * 1.02, 0, 0], b - [s * 1.02, 0, 0]]; m.quad(q if s < 0 else q[::-1], 'soot'); m.quad(q[::-1] if s < 0 else q, 'soot')
        o = [(x, ty + wt + .06, 0), (x, ty + wt + .06, ht + .05), (x, ty - wt - .06, ht + .05), (x, ty - wt - .06, 0)]
        for b, c in zip(ar[:-1], ar[1:]):                                                                                 # flat face around the arch
            e = lambda p: np.array([x + s * .012, ty + np.clip((p[1] - ty) * 3, -wt - .06, wt + .06), min(ht + .06, p[2] * 1.9)]); q = [b, c, e(c), e(b)]; m.quad(q if s > 0 else q[::-1], 'gloss', GRN); m.quad(q[::-1] if s > 0 else q, 'gloss', GRN)
    m.tube(np.c_[cx + (RB + .005) * np.cos(a), cy + (RB + .005) * np.sin(a), np.full(n + 1, BH - .012)][:-1], .022, 'gloss', 8, c=YEL, closed=True)
    # snow: flat round the hole, hills behind
    N = 150; u = np.linspace(-1, 1, N); GX_, GY_ = np.meshgrid(u, u); r = np.hypot(GX_, GY_); d1 = np.maximum(np.abs(GX_), np.abs(GY_)); f = np.where(r > 0, d1 / np.maximum(r, 1e-9), 1); x, y = cx + GX_ * f * RB, cy + GY_ * f * RB
    def hill(x, y):
        h = .30 * np.exp(-(((x - .10) / .34) ** 2 + ((y + 1.22) / .24) ** 2)) + .20 * np.exp(-(((x + .55) / .26) ** 2 + ((y + 1.40) / .26) ** 2)) + .15 * np.exp(-(((x - .68) / .24) ** 2 + ((y + 1.62) / .30) ** 2)); h += .012 * np.sin(9 * x + 1) * np.cos(8 * y); w = np.clip((np.hypot(x, y - HOLE[1]) - .16) / .35, 0, 1); w = w * w * (3 - 2 * w); e = np.clip((RB - np.hypot(x - cx, y - cy)) / .10, 0, 1); return (.004 + np.maximum(h, 0)) * w * (e * (2 - e))
    z = BH + hill(x, y); dx = 1e-3; nn = unit(np.stack([-(hill(x + dx, y) - hill(x - dx, y)) / (2 * dx), -(hill(x, y + dx) - hill(x, y - dx)) / (2 * dx), np.ones_like(x)], -1)); P = np.stack([x, y, z], -1).reshape(-1, 3); k = (np.arange(N - 1)[:, None] * N + np.arange(N - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + N + 1], 1), np.stack([k, k + N + 1, k + N], 1)])
    keep = np.hypot(P[I].mean(1)[:, 0], P[I].mean(1)[:, 1] - HOLE[1]) > .045; m.raw(P, nn.reshape(-1, 3), P[:, :2], I[keep], 'snow')
    t = np.linspace(0, 2 * np.pi, 65); c_, s_ = np.cos(t), np.sin(t); R = [RH * 1.0, .0125, .020, .032, .070]; Zr = [BH, BH, BH, BH, BH - .0005]; q = np.arange(64)
    for i in range(4): A = np.c_[R[i] * c_, HOLE[1] + R[i] * s_, np.full(65, Zr[i])]; B = np.c_[R[i + 1] * c_, HOLE[1] + R[i + 1] * s_, np.full(65, Zr[i + 1])]; m.raw(np.r_[A, B], Z, np.r_[A, B][:, :2], np.concatenate([np.stack([q, q + 65, q + 66], 1), np.stack([q, q + 66, q + 1], 1)]), 'brass' if i < 2 else 'snow')
    m.tube(np.c_[.0205 * c_, HOLE[1] + .0205 * s_, np.full(65, BH + .0005)][:-1], .0022, 'brass', 8, closed=True)
    zf = lambda x, y: BH + float(hill(np.array(x), np.array(y)))
    def house(x, y, k, yaw, c, rc):
        o = Mesh(); w, d, h = .055 * k, .045 * k, .055 * k; o.box((-w, -d, -.03), (w, d, h), 'paint', c, drop='z-'); e = .014 * k; rf = [(-w - e, -d - e, h - .004), (w + e, -d - e, h - .004), (w + e, 0, h + .055 * k), (-w - e, 0, h + .055 * k)]; o.quad(rf, 'snow'); o.quad([(p[0], -p[1], p[2]) for p in rf][::-1], 'snow'); [o.raw([(s * w, -d, h), (s * w, d, h), (s * w, 0, h + .046 * k)], X * s, 0, [(0, 1, 2) if s > 0 else (0, 2, 1)], 'paint', c) for s in (-1, 1)]
        [o.panel((x_, -d - .0008, z_), X * .017 * k, Z * .020 * k, 'window') for x_ in (-.040 * k, -.0085 * k, .023 * k) for z_ in (.014 * k,)]; [o.panel((s * (w + .0008), -s * .012 * k, .016 * k), Y * s * .022 * k, Z * .022 * k, 'window') for s in (-1, 1)]; o.box((.02 * k, .008 * k, h + .02 * k), (.034 * k, .022 * k, h + .07 * k), 'paint', rc); m.add(o, rot(yaw, 'z', (x, y, zf(x, y))))
    for x, y, k, yaw, c, rc in ((-.36, -2.18, 1.25, 28, (.55, .20, .14), RED), (.34, -2.12, 1.15, -30, (.62, .46, .24), RED), (-.62, -1.86, 1.1, 50, (.30, .36, .42), RED), (.64, -1.95, 1.2, -52, (.50, .18, .20), RED), (.06, -1.72, 1.3, 4, (.70, .62, .46), RED), (-.24, -1.52, 1.0, 15, (.46, .24, .30), RED), (.40, -1.55, 1.0, -20, (.28, .40, .34), RED), (-.72, -2.30, 1.0, 62, (.60, .40, .20), RED), (.78, -2.36, 1.0, -66, (.36, .30, .44), RED)): house(x, y, k, yaw, c, rc)
    gg = np.random.default_rng(6)
    for i in range(46):
        a_, r_ = gg.uniform(0, 6.28), RB * .93 * np.sqrt(gg.uniform(.05, 1)); x, y = cx + r_ * np.cos(a_), cy + r_ * np.sin(a_)
        if np.hypot(x, y - HOLE[1]) < .17 or any(np.hypot(x - h[0], y - h[1]) < .10 for h in ((-.36, -2.18), (.34, -2.12), (-.62, -1.86), (.64, -1.95), (.06, -1.72), (-.24, -1.52), (.40, -1.55), (-.72, -2.30), (.78, -2.36))): continue
        h = gg.uniform(.07, .15); z0 = zf(x, y) - .005; m.tube([(x, y, z0), (x, y, z0 + h * .3)], .006, 'bark', 5); [m.lathe([(.36 * h * (1 - .26 * l), h * (.16 + .24 * l)), (1e-4, h * (.52 + .24 * l))], 'needle' if l < 1 else 'snow', 9, (x, y, z0), c=(1.6, 1.6, 1.6) if l < 1 else (.9, 1., .95)) for l in range(3)]
    for i in range(9): a_ = np.radians(200 + i * 17.5); x, y = .15 * np.cos(a_ - np.pi / 2 + .9), HOLE[1] + .15 * np.sin(a_ - np.pi / 2 + .9)
    o = Mesh(); uv = (.752, 1 - .873, .998, 1 - .627); o.panel((-.045, 0, .03), X * .09, Z * .06, 'sign', uv=uv); o.panel((.045, .003, .03), -X * .09, Z * .06, 'gloss', RED); [o.tube([(s * .03, .0015, -.01), (s * .03, .0015, .03)], .003, 'wood', 6) for s in (-1, 1)]; m.add(o, rot(14, 'z', (-.115, HOLE[1] + .085, BH)))
    m.add(gift(.046, .046, .040, 0), rot(-24, 'z', (.150, HOLE[1] + .045, zf(.15, HOLE[1] + .045) - .001)))              # the red box with one golden star
    p = np.c_[cx + (RB - .05) * np.cos(a), cy + (RB - .05) * np.sin(a), np.full(n + 1, BH + .02)]; lattice_string(m, p[(n * 3) // 4 + 7:], .07, .0065, 0, 9, wire=False, k=.10, w=.05, off=.06); lattice_string(m, p[:(n * 3) // 4 - 6], .07, .0065, 1, 10, wire=False, k=.10, w=.05, off=.06)
def one(c):
    from rt import pack; t = time.time(); d = cell(c, 3 + c).done(); t1 = time.time(); r = pack(d); return d['v'].astype('f4'), d['n'].astype('f4'), r, t1 - t, time.time() - t1
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor; import toys; toys.bear(3600); toys.horse(); t = time.time()
    with ProcessPoolExecutor(2) as X_: R = list(X_.map(one, (0, 1)))
    nodes, tris, ix, v = [], [], [], []; no = to = vo = 0; roots = []; pos, nrm, cid = [], [], []
    for k, (P, N, (n, tr, q, vv), t1, t2) in enumerate(R):
        print('cell', k, len(tr), 'tris', len(P), 'corners', P.min(0).round(2), P.max(0).round(2), 'made in', round(t1, 1), 'tree', round(t2, 1), flush=True); n, tr, q = n.copy(), tr.copy(), q.copy(); oi = n.view('i4')
        for a in (0, 8): lf = oi[:, a + 7] > 0; oi[:, a + 3] += np.where(lf, to, no).astype('i4')
        q[:, :3] += vo; roots.append(no); nodes.append(n); tris.append(tr); ix.append(q); v.append(vv); pos.append(P); nrm.append(N); cid.append(np.full(len(P), k, 'u1')); no += len(n); to += len(tr); vo += len(vv)
    np.savez('data/scene.npz', nodes=np.concatenate(nodes), tris=np.concatenate(tris), ix=np.concatenate(ix), v=np.concatenate(v), roots=np.array(roots), pos=np.concatenate(pos), nrm=np.concatenate(nrm), cell=np.concatenate(cid)); print('roots', roots, 'tris', to, 'corners', vo, round(time.time() - t, 1), 's')
