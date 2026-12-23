"""parts.py: everything the six floors are furnished with, in floor coordinates (u, v, h)"""
import numpy as np
from kit import *
S1 = 'shoes records toys clothes tv books candy lamps food perfume photo pretzel travel ice gifts noodles'.split()
def suv(i): x, y = (i % 2) / 2, 1 - (i // 2 + 1) / 8; return (x + .003, y + .003, x + .497, y + .122)                       # cells of the first sign sheet
SIGN2 = dict(ground=(0, .8125, 1, 1), info=(0, .6875, 1, .8125), court=(0, .5625, .5, .6875), arcade=(.5, .5625, 1, .6875), carousel=(0, .4375, .5, .5625), cinema=(.5, .4375, 1, .5625), closing=(0, .3125, .5, .4375), train=(.5, .3125, 1, .4375), plan=(0, 0, .5, .3125), lift=(.5, 0, .75, .3125), hold=(.75, .15625, 1, .3125), closed=(.75, 0, 1, .15625))
def sign2(m, k, o, a, b): u = SIGN2[k]; e = .002; m.panel(o, a, b, 'sign2', uv=(u[0] + e, u[1] + e, u[2] - e, u[3] - e))
def palm(m, x, y, h=3.0, seed=0, s=1., n=15):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 9); a = g.uniform(0, 6.28); L = .25 * h; P = np.stack([x + L * t ** 2 * np.cos(a), y + L * t ** 2 * np.sin(a), .5 + h * t], 1); m.tube(P, s * (.10 - .035 * t + .012 * np.cos(t * 60)), 'bark', 8, caps=False); top = P[-1]
    for i in range(n):
        az = i * 2.39996 + g.uniform(-.2, .2); el = np.radians(g.uniform(15, 75) if i > n // 2 else g.uniform(-10, 35)); l = s * g.uniform(1.35, 1.9); k = 13; q = np.linspace(0, 1, k); hx = np.array([np.cos(az), np.sin(az), 0]); sd = np.array([-np.sin(az), np.cos(az), 0]); C = top + hx * (l * q * np.cos(el) + .0)[:, None] + Z * (l * (q * np.sin(el) - (.75 + .3 * np.cos(el)) * q ** 2.2))[:, None]; m.tube(C[::2], s * np.linspace(.014, .004, len(C[::2])), 'leaf', 4, c=(1.6, 1.5, 1.2), caps=False); T = unit(np.gradient(C, axis=0)); V, N, U, I = [], [], [], []
        for j in range(1, k):
            for sg in (-1, 1):
                for e in (0., .5):
                    c0 = C[j - 1] * (1 - e) + C[j] * e; w = s * .50 * np.sin(np.pi * (.12 + .85 * (j - 1 + e) / k)) ** .8; dr = unit(sd * sg + T[j] * .75 - Z * .35 + g.normal(0, .06, 3)); tip = c0 + dr * w; wd = T[j] * .021 * s; b = len(V); mdl = c0 + dr * w * .45 + Z * .012; nn = unit(np.cross(wd, dr)); nn = nn if nn[2] > 0 else -nn; V += [c0 - wd * .4, c0 + wd * .4, mdl - wd, mdl + wd, tip - Z * .05 * w]; N += [nn] * 5; I += [[b, b + 1, b + 3], [b, b + 3, b + 2], [b + 2, b + 3, b + 4]]
        m.raw(V, N, 0, I, 'leaf', c=np.array([1, 1, 1]) * g.uniform(.7, 1.35))
def planter(m, x, y, r=.55, h=.75, seed=0, tree=3., n=15):
    m.lathe([(r * .92, 0), (r * .92, .05)], 'dark', 28, (x, y, 0)); m.lathe([(r, .05), (r, .13)], 'brass', 28, (x, y, 0)); m.lathe([(r * .985, .13), (r * .985, h - .12)], 'white', 28, (x, y, 0)); m.lathe([(r, h - .12), (r + .012, h - .10), (r + .012, h - .01), (r, h), (r - .05, h), (r - .05, h - .08)], 'brass', 28, (x, y, 0)); m.disc((x, y, h - .08), r - .05, 'soil', 20)
    if tree: palm(m, x, y, tree, seed, n=n)
    g = np.random.default_rng(seed + 99)
    for i in range(16): a = g.uniform(0, 6.28); q = r * .75 * g.uniform(.3, 1) ** .5; bush(m, (x + q * np.cos(a), y + q * np.sin(a), h - .08), g, .34)
def bush(m, o, g, s=.35, n=7):
    V, N, I = [], [], []
    for i in range(n):
        a = g.uniform(0, 6.28); e = g.uniform(.5, 1.35); d = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]); w = unit(np.cross(d, Z)) * s * .13; p = np.asarray(o, float); L = s * g.uniform(.7, 1.3); q = p + d * L * .55 + w * 0; t = p + d * L - Z * L * .22; b = len(V); nn = unit(np.cross(w, d)); nn = nn if nn[2] > 0 else -nn; V += [p, q - w, q + w, t]; N += [nn] * 4; I += [[b, b + 1, b + 2], [b + 1, b + 3, b + 2]]
    m.raw(V, N, 0, I, 'leaf', c=np.array([1, 1.05, 1]) * g.uniform(.8, 1.5))
def bench(m, x, y, a=0., l=2.0):
    o = Mesh()
    for sx in (-l * .32, l * .32): o.bev((sx - .09, -.27, 0), (sx + .09, .27, .36), 'white', .015)
    o.box((-l / 2, -.30, .36), (l / 2, .34, .40), 'brass')
    k = max(2, int(l / .5))
    for i in range(k): w = l / k; o.bev((-l / 2 + i * w + .006, -.30, .40), (-l / 2 + (i + 1) * w - .006, .24, .53), 'leather', .045, seg=3); o.bev((-l / 2 + i * w + .006, .20, .50), (-l / 2 + (i + 1) * w - .006, .34, .92), 'leather', .045, seg=3)
    m.add(o, rot(a, p=(x, y, 0)))
def lamppost(m, x, y, h=3.1, k=4):
    m.lathe([(.17, 0), (.17, .06), (.11, .10), (.05, .22), (.035, .4), (.03, h)], 'brass', 16, (x, y, 0))
    for i in range(k):
        a = i * 2 * np.pi / k; d = v3(np.cos(a), np.sin(a), 0); t = np.linspace(0, 1, 7); m.tube([v3(x, y, h - .25) + d * (.34 * q) + Z * (.20 * np.sin(q * np.pi) * .6 - .02) for q in t], .012, 'brass', 6); globe(m, v3(x, y, h - .12) + d * .34, .115)
    globe(m, (x, y, h + .15), .15)
def globe(m, p, r=.12, mt='globe'): t = np.linspace(-np.pi / 2, np.pi / 2, 9); m.lathe([(r * np.cos(q) + 1e-5, r * np.sin(q)) for q in t], mt, 14, p, hard=180); m.lathe([(r * .45, -r * 1.12), (r * .5, -r * .86)], 'brass', 10, p)
def rail(m, P, h=1.0, glass=True, gap=1.6):
    """glass balustrade with a brass hand rail along a polyline"""
    P = [np.asarray(p, float) for p in P]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a); d = (b - a) / L; n = max(1, round(L / gap)); m.tube([a + Z * h, b + Z * h], .026, 'brass', 10)
        if glass: m.panel(a + Z * .10 + d * .05, d * (L - .10), Z * (h - .2), 'glass')
        for i in range(n + 1): q = a + d * L * i / n; m.tube([q, q + Z * h], .017, 'brass', 8, caps=False); m.lathe([(.045, 0), (.045, .015), (.02, .03)], 'brass', 10, q)
def table(m, x, y, r=.42, h=.74, c=(.85, .8, .72), chairs=4, a=0., cc=(.75, .16, .10), seed=0, seg=36):
    m.lathe([(r - .02, h - .035), (r, h - .03), (r, h - .008), (r - .012, h)], 'gloss', seg, (x, y, 0), c=c); m.lathe([(r + .0005, h - .026), (r + .003, h - .022), (r + .003, h - .012), (r + .0005, h - .009)], 'chrome', seg, (x, y, 0)); m.disc((x, y, h), r - .012, 'gloss', seg, c); m.tube([(x, y, .02), (x, y, h - .03)], .032, 'chrome', 10, caps=False); m.lathe([(.25, 0), (.25, .015), (.05, .04)], 'chrome', 18, (x, y, 0)); g = np.random.default_rng(seed)
    for i in range(chairs): b = a + i * 360 / chairs + g.uniform(-14, 14); q = np.radians(b); D = r + g.uniform(.18, .34); chair(m, x + D * np.cos(q), y + D * np.sin(q), b - 90, cc)
def chair(m, x, y, a, c):
    o = Mesh(); o.bev((-.20, -.20, .43), (.20, .20, .465), 'plastic', .016, c)
    k = 8; V = []
    for i in range(k): t = (i / (k - 1) - .5) * 1.5; V.append((.21 * np.sin(t) / np.sin(.75), .20 + .05 * np.cos(t) - .02))
    for (x0, y0), (x1, y1) in zip(V[:-1], V[1:]): o.panel((x0, y0, .58), (x1 - x0, y1 - y0, 0), (0, .03, .26), 'plastic', c, two=True)
    for sx in (-.18, .18): o.tube([(sx, -.18, 0), (sx, -.17, .43)], .011, 'chrome', 6, caps=False); o.tube([(sx * 1.05, .22, 0), (sx, .19, .43), (sx, .215, .84)], .011, 'chrome', 6, caps=False)
    m.add(o, rot(a, p=(x, y, 0)))
def tray(m, x, y, z, a, g):
    o = Mesh(); o.bev((-.20, -.14, 0), (.20, .14, .014), 'plastic', .006, (.35, .16, .09)); o.lathe([(.05, .015), (.078, .024), (.075, .026), (.048, .018), (1e-5, .018)], 'gloss', 28, (-.095, .02, 0), c=(.9, .88, .82)); c = [(.75, .38, .08), (.55, .12, .05), (.78, .62, .25)][g.integers(3)]; t = np.linspace(0, np.pi / 2, 6); bx = (-.095, .02, .018)
    o.lathe([(.040, 0), (.046, .006), (.046, .014), (1e-5, .016)], 'paint', 20, bx, c=(.72, .40, .14), hard=60); o.lathe([(.049, .016), (.051, .022), (.049, .030), (1e-5, .031)], 'paint', 20, bx, c=(.16, .07, .035), hard=60); o.bev((bx[0] - .044, bx[1] - .044, bx[2] + .031), (bx[0] + .044, bx[1] + .044, bx[2] + .034), 'gloss', .001, (.95, .55, .06)); o.lathe([((.050 + .005 * (i % 2)), .034 + .004 * (i % 2)) for i in range(3)] + [(1e-5, .040)], 'paint', 24, bx, c=(.16, .42, .07)); o.lathe([(.047 * np.cos(q) + 1e-5, .041 + .030 * np.sin(q)) for q in t], 'gloss', 24, bx, c=(.80, .43, .13), hard=180)
    for i in range(12): q, r = g.uniform(0, 6.28), g.uniform(0, .034); o.lathe([(.0022, 0), (1e-5, .0014)], 'paint', 5, (bx[0] + r * np.cos(q), bx[1] + r * np.sin(q), bx[2] + .041 + .030 * np.sqrt(max(1 - (r / .047) ** 2, 0)) - .0002), c=(.95, .88, .66))
    o.bev((.005, -.075, .015), (.065, -.015, .070), 'gloss', .004, (.80, .05, .04))
    for i in range(16): x_, y_ = g.uniform(.012, .056), g.uniform(-.068, -.022); o.box((x_, y_, .04), (x_ + .007, y_ + .007, g.uniform(.085, .115)), 'paint', c=(.93, .66, .20))
    o.lathe([(.028, .015), (.036, .12)], 'gloss', 14, (.12, .05, 0), c=[(.8, .12, .1), (.1, .3, .6), (.9, .85, .75)][g.integers(3)]); o.lathe([(.037, .12), (.037, .127), (.02, .13), (1e-5, .13)], 'plastic', 14, (.12, .05, 0)); o.tube([(.12, .05, .12), (.125, .055, .20)], .003, 'plastic', 5, c=(.9, .2, .2)); m.add(o, rot(a, p=(x, y, z)))
WALLCOL = {1: (.80, .52, .44), 2: (.84, .60, .36), 3: (.66, .30, .32), 4: (.55, .72, .70), 5: (.80, .72, .62), 6: (.20, .15, .30)}
NEON = {1: 'neonpink', 2: 'neonamber', 3: 'neonteal', 4: 'neonblue', 5: 'globe', 6: 'neonviolet'}
def shop(kind, face, seed, spots, doorside=0):
    """7 x 7 m corner shop: glazed on a = 0 and b = 0, walls on a = 7 and b = 7; spots collects places for mannequins and other single models"""
    m = Mesh(); g = np.random.default_rng(seed); wc = np.array(WALLCOL[face]); W = 'w_' + (kind if kind in S1[:10] else {'photo': 'tv', 'pretzel': 'food', 'travel': 'books', 'ice': 'candy', 'gifts': 'toys', 'noodles': 'food'}[kind]); si = S1.index(kind); H1, H2, TOP = 2.95, 3.3, 5.0; food = W == 'w_food'
    m.panel((.12, .12, .012), X * 6.8, Y * 6.8, 'parquet' if kind in ('books', 'lamps', 'records', 'shoes', 'perfume') else 'floor2' if food else 'shopfloor', step=.34); m.panel((.12, 6.9, H2), X * 6.8, -Y * 6.8, 'ceil', step=.5)
    for i in range(3):
        for j in range(3): x, y = 1.35 + i * 2.1, 1.35 + j * 2.1; m.box((x - .55, y - .3, H2 - .03), (x + .55, y + .3, H2 - .001), 'lit' if not kind in ('tv', 'photo') else 'litcool', drop='z+')
    dw = 3.4 if food else 0; m.panel((6.9, 6.9 - dw * 0, .012), -X * 6.8, Z * (H2 - .012), W, step=.5, uv=(0, 0, 1.38, 1)); m.panel((6.9, .12, .012), Y * 6.8, Z * (H2 - .012), W, step=.5, uv=(0, 0, 1.38, 1))
    for ax in range(2):                                                      # the two fronts. local x runs along the front, y points into the shop
        f = Mesh(); door = ax == doorside; L = 7.; dx0, dx1 = (3.9, 5.7) if door else (99, 99); xs = np.linspace(.32, 6.94, 4) if not door else np.array([.32, 2.1, 3.9, 5.7, 6.94])
        for a, b in zip(xs[:-1], xs[1:]):
            if a == dx0: f.box((a, -.02, -.004), (b, .14, .013), 'brass', drop='z-'); continue
            f.box((a, -.10, 0), (b, .10, .32), 'marble', c=wc / .8, step=.6, drop='z-x-x+'); f.box((a, -.12, .32), (b, .12, .35), 'brass', drop='x-x+'); f.panel((a, 0, .35), X * (b - a), Z * (H1 - .35), 'glass')
        for x in xs: f.box((x - .03, -.05, .0), (x + .03, .05, H1), 'brass', drop='z-z+')
        f.box((0, -.02, H1), (L, .10, H2 + .02), 'paint', wc * .8, step=.6, drop='x-x+'); f.box((0, -.16, H1), (L, -.02, H1 + .05), 'brass', drop='x-x+y+'); f.panel((0, -.12, H1 + .05), X * L, Z * (TOP - .25 - H1 - .05), 'marble', c=wc / .8, step=.6); f.box((0, -.20, TOP - .25), (L, .10, TOP), 'brass', drop='x-x+z-'); f.panel((0, .10, TOP - .25), X * L, -Y * .30, 'brass')
        f.tube([(.1, -.17, 4.55), (6.9, -.17, 4.55)], .022, NEON[face], 8); f.tube([(.1, -.17, 3.10), (6.9, -.17, 3.10)], .014, NEON[face], 6)
        c = 4.8 if door else 3.6; w = 3.3; f.box((c - w / 2 - .05, -.24, 3.32), (c + w / 2 + .05, -.12, 3.32 + w / 4 + .10), 'brass', drop='y+'); f.panel((c - w / 2, -.245, 3.37), X * w, Z * (w / 4), 'sign', uv=suv(si))
        for x in np.arange(.9, 7, 1.3): f.lathe([(.05, -.05), (.07, 0)], 'brass', 10, (x, -.40, H1 + .02)); f.disc((x, -.40, H1 - .025), .045, 'bulb', 10, up=-1); f.tube([(x, -.40, H1 + .02), (x, -.13, H1 + .16)], .008, 'brass', 5, caps=False)
        if food or kind in ('candy', 'ice'):
            k = 9; t = np.linspace(0, 1, k)
            for i in range(k - 1): q = lambda s: np.array([0, -.13 - 1.0 * np.sin(s * np.pi / 2), 3.20 - .62 * (1 - np.cos(s * np.pi / 2))]); f.panel(q(t[i]) + X * .2, q(t[i + 1]) - q(t[i]), X * 6.6, 'awning', two=True)
        # window display
        if not food:
            f.box((.34, .16, 0), (3.7 if door else 6.8, 1.35, .30), 'white', c=(.95, .9, .85), step=.45, drop='z-y-')
            w1 = 3.62 if door else 6.7; f.box((.42, .34, H1 - .10), (w1, .50, H1 - .02), 'lit', drop='z+'); f.box((.40, .30, H1 - .13), (w1 + .02, .335, H1), 'brass'); f.tube([(.42, .20, .335), (w1, .20, .335)], .014, 'bulb', 6); f.box((.40, .155, .30), (w1 + .02, .17, .365), 'brass', drop='z-')
            for x in ((1.2, 2.7) if door else (1.1, 2.5, 4.0, 5.5)):
                r = g.random()
                if kind in ('clothes', 'shoes', 'perfume') or (face == 5) or r < .35: spots.append((ax, x + g.uniform(-.2, .2), .75, .30, ('dress', 'suit', 'dress', 'suit')[g.integers(4)], g.uniform(-25, 25)))
                elif kind in ('toys', 'gifts', 'candy'): f.lathe([(.32, .30), (.32, .72)], 'white', 20, (x, .75, 0)); f.disc((x, .75, .72), .32, 'white', 20); spots.append((ax, x, .75, .72, 'bear', g.uniform(-30, 30)))
                else:
                    h = g.uniform(.5, 1.1); f.bev((x - .28, .5, .30), (x + .28, 1.05, .3 + h), 'gloss', .02, wc * .9)
                    if kind == 'lamps': f.lathe([(.09, .3 + h), (.09, .32 + h), (.02, .34 + h), (.05, .5 + h), (.015, .62 + h)], 'brass', 14, (x, .78, 0)); f.lathe([(.19, .60 + h), (.11, .84 + h)], 'globe', 18, (x, .78, 0))
                    else: f.bev((x - .2, .62, .3 + h), (x + .2, .98, .62 + h), 'plastic', .03, g.uniform(.1, .8, 3))
        m.add(f, None if ax == 0 else mat(np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]), (0, 7, 0)))
    m.lathe([(.30, 0), (.30, .12), (.24, .15), (.24, 4.6), (.30, 4.66), (.30, 4.75)], 'marble', 24, (.12, .12, 0), c=wc / .8, us=.24); m.lathe([(.25, 1.0), (.25, 1.04)], 'brass', 24, (.12, .12, 0)); m.lathe([(.25, 2.4), (.25, 2.44)], 'brass', 24, (.12, .12, 0))
    if food:                                                                 # counters behind the glass line
        m.bev((1.6, 4.1, 0), (6.8, 4.75, 1.02), 'gloss', .03, wc); m.bev((1.55, 4.05, 1.02), (6.85, 4.8, 1.07), 'marble', .015, c=wc / .8)
        for i in range(4): m.box((2.0 + i * 1.2, 4.2, 1.07), (2.9 + i * 1.2, 4.6, 1.30), 'glass')
    else:
        for x, y, a in ((3.4, 3.2, 0), (3.4, 5.1, 0)):
            o = Mesh(); o.box((-1.1, -.32, 0), (1.1, .32, .12), 'dark', drop='z-'); o.panel((-1.1, -.32, .12), X * 2.2, Z * 1.25, W, step=.4, uv=(0, .25, .66, .66)); o.panel((1.1, .32, .12), -X * 2.2, Z * 1.25, W, step=.4, uv=(.3, .25, .96, .66)); o.box((-1.12, -.33, 1.37), (1.12, .33, 1.41), 'white', step=.4); o.box((-1.14, -.33, .12), (-1.1, .33, 1.37), 'white'); o.box((1.1, -.33, .12), (1.14, .33, 1.37), 'white'); m.add(o, rot(a, p=(x + g.uniform(-.2, .2), y, 0)))
    return m
def block(face, seed, kinds, spots, fix={}):
    """four corner shops back to back, 14 x 14 m, with a planted terrace on the roof; centre at the origin"""
    m = Mesh(); g = np.random.default_rng(seed); FL = 'walk5' if face == 5 else 'floor%d' % face if face not in (4, 6) else 'marble'
    for q in range(4):
        sp = []; s = shop(kinds[q], face, seed * 10 + q, sp, doorside=fix.get(q, int(g.integers(2)))); R = rot(90 * q) @ mat(p=(-7, -7, 0)); m.add(s, R)
        for ax, x, y, z, what, a in sp: p = np.array([x, y, z, 1.]) if ax == 0 else np.array([y, 7 - x, z, 1.]); b = a if ax == 0 else a - 90; spots.append(((R @ p)[:3], b + 90 * q, what))
    m.panel((-6.9, -6.9, 5.0), X * 13.8, Y * 13.8, FL, step=.5); e = 6.75; c = [(-e, -e, 5), (e, -e, 5), (e, e, 5), (-e, e, 5), (-e, -e, 5)]; rail(m, c, 1.0)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = Mesh(); planter(o, 0, 0, .55, .6, int(g.integers(1e6)), 2.4); m.add(o, mat(p=(sx * 5.6, sy * 5.6, 5.0)))
    for i in range(4):
        o = Mesh(); table(o, 0, 0, .45, .74, (.86, .82, .74), 4, g.uniform(0, 90), wcol(face), seed + i); um = NEON[face]
        o.tube([(0, 0, .7), (0, 0, 2.45)], .02, 'brass', 8); P = [(1.35 * np.cos(a), 1.35 * np.sin(a), 2.05) for a in np.linspace(0, 2 * np.pi, 9)]
        for j in range(8): cc = (.86, .80, .70) if j % 2 else wcol(face); o.raw([P[j], P[j + 1], (0, 0, 2.5)], unit(np.cross(np.subtract(P[j + 1], P[j]), np.subtract((0, 0, 2.5), P[j]))), 0, [[0, 1, 2]], 'paint', cc)
        a = np.radians(45 + 90 * i + 45); m.add(o, mat(p=(3.6 * np.cos(a), 3.6 * np.sin(a), 5.0)))
    for x in (-1.5, 1.5):                                                    # skylights, lit from below
        for y in (-1.5, 1.5): m.box((x - 1.0, y - 1.0, 5.0), (x + 1.0, y + 1.0, 5.22), 'brass', drop='z-z+'); m.panel((x - .94, y - .94, 5.20), X * 1.88, Y * 1.88, 'litcool', c=(.13, .125, .11)); [m.box((x - 1.0, y + q - .02, 5.20), (x + 1.0, y + q + .02, 5.235), 'brass', drop='z-') for q in (-.33, .33)]; m.box((x - .02, y - 1.0, 5.20), (x + .02, y + 1.0, 5.235), 'brass', drop='z-')
    return m
def wcol(f): return {1: (.72, .14, .13), 2: (.86, .40, .06), 3: (.08, .42, .42), 4: (.08, .36, .62), 5: (.62, .42, .16), 6: (.45, .10, .55)}[f]
def ring(m, r0, r1, z, mt, n=64, c=(1, 1, 1), a0=0, a1=2 * np.pi, k=1):
    a = np.linspace(a0, a1, n + 1); R = np.linspace(r0, r1, k + 1); P = np.stack([np.cos(a)[None] * R[:, None], np.sin(a)[None] * R[:, None], np.full((k + 1, n + 1), float(z))], -1); q = (np.arange(k)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([q, q + n + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + 1], 1)]); m.raw(P, Z, P.reshape(-1, 3)[:, :2], I, mt, c)
def fountain(m, r=3.6):
    a = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8; o = [(r * np.cos(q), r * np.sin(q)) for q in a]; i = [((r - .55) * np.cos(q), (r - .55) * np.sin(q)) for q in a]; n = 8
    for k in range(n):
        A, B, C, D = (v3(*o[k], 0), v3(*o[(k + 1) % n], 0), v3(*i[(k + 1) % n], 0), v3(*i[k], 0)); m.panel(A, B - A, Z * .52, 'mosaic', step=.3); m.quad([A + Z * .52, B + Z * .52, C + Z * .52, D + Z * .52], 'marble', c=(1.2, 1.2, 1.15)); m.panel(C + Z * .06, D - C, Z * .46, 'mosaic', step=.3); m.tube([A + Z * .52, B + Z * .52], .02, 'brass', 6)
    m.raw([(0, 0, .06)] + [(*p, .06) for p in i], Z, np.array([(0, 0)] + i), [[0, k + 1, (k + 1) % 8 + 1] for k in range(8)], 'mosaic', c=(.8, 1, 1)); m.raw([(0, 0, .40)] + [(*p, .40) for p in i], Z, np.array([(0, 0)] + i), [[0, k + 1, (k + 1) % 8 + 1] for k in range(8)], 'water')
    m.lathe([(.55, .06), (.50, .50), (.30, .56), (.16, .80), (.20, .86), (.70, 1.02), (.74, 1.05), (.66, 1.04), (.1, .92), (.07, 1.35), (.10, 1.40), (1e-5, 1.40)], 'brass', 32)
    for k in range(8): q = a[k] + np.pi / 8; globe(m, ((r - .95) * np.cos(q), (r - .95) * np.sin(q), .20), .07, 'bulb')
def track(P, up, mt='steel'):
    """two rails and sleepers along world points with up vectors"""
    m = Mesh(); T = unit(np.gradient(P, axis=0)); S = np.cross(T, up); m.tube(P + S * .30 + up * .035, .022, mt, 6, caps=False); m.tube(P - S * .30 + up * .035, .022, mt, 6, caps=False)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for s in np.arange(.3, d[-1], .6): i = np.searchsorted(d, s); i = min(i, len(P) - 1); m.add(sleeper(), aff(S[i], T[i], up[i], P[i]))
    return m
def sleeper(): o = Mesh(); o.box((-.42, -.07, .002), (.42, .07, .022), 'dark', c=(.10, .06, .04), drop='z-'); return o

# ---------------------------------------------------------------- edges: local x away from floor a, y along the edge, z up; the floor of b is the plane x = 12
def flip(p): p = np.asarray(p, float); return np.stack([12 - p[..., 1], 12 - p[..., 0]], -1)                       # the same place seen from the other floor, in (x, z)
def stairs(m, y0, y1, fa, fb):
    """45 degree stairs: treads of floor a are the risers of floor b"""
    n = 40; s = .3; TR = {1: 'marble', 2: 'floor2', 3: 'check_', 4: 'floor4', 5: 'walk5', 6: 'marble'}; ca = {1: (1.05, 1.25, 1.35), 6: (.42, .36, .62)}; g = lambda f: (TR[f].replace('check_', 'floor3'), ca.get(f, (1, 1, 1)))
    for i in range(n):
        x, z = i * s, i * s; (ma, c1), (mb, c2) = g(fa), g(fb); m.panel((x, y1, z), -Y * (y1 - y0), Z * s, mb, c2, step=1.); m.panel((x, y0, z + s), X * s, Y * (y1 - y0), ma, c1, step=1.)
        k = max(1, int((y1 - y0) / 2)); m.box((x - .012, y0, z + s - .012), (x + .025, y1, z + s + .004), 'brass', drop='y-y+')
    for y, sg in ((y0, -1), (y1, 1)):
        P = np.array([[(i * s, y, i * s), (i * s, y, i * s + s), (i * s + s, y, i * s + s)] for i in range(n)]).reshape(-1, 3); I = np.arange(3 * n).reshape(-1, 3); m.raw(P, Y * sg, P[:, [0, 2]], I if sg > 0 else I[:, ::-1], 'marble')
def edge_xz(off, lead=1.35, flat=1.0, n=10):
    """line that runs flat over the landing of a, bends into the slope `off` above it, and mirrors at b"""
    a = [(-lead, flat), (-.55, flat)]; c0 = np.array([-.55, flat]); xk = 1.3; c2 = np.array([xk, xk + off]); c1 = np.array([flat - off, flat]); t = np.linspace(0, 1, n)[1:, None]; b = (1 - t) ** 2 * c0 + 2 * t * (1 - t) * c1 + t ** 2 * c2; h = np.concatenate([np.array(a), b]); return np.concatenate([h, flip(h)[::-1]])
def strip(m, A, B, y, mt, c=(1, 1, 1), two=False):
    """sheet between two (x, z) lines at height y, normal +y (or both)"""
    n = len(A); P = np.concatenate([np.c_[A[:, 0], np.full(n, y), A[:, 1]], np.c_[B[:, 0], np.full(n, y), B[:, 1]]]); q = np.arange(n - 1); I = np.concatenate([np.stack([q, q + n, q + n + 1], 1), np.stack([q, q + n + 1, q + 1], 1)]); m.raw(P, Y, P[:, [0, 2]], I, mt, c)
    if two: m.raw(P, -Y, P[:, [0, 2]], I[:, ::-1], mt, c)
def dens(L, k=.5):
    o = [L[:1]]
    for a, b in zip(L[:-1], L[1:]): n = max(1, int(np.linalg.norm(b - a) / k)); o.append(a + (b - a) * np.linspace(0, 1, n + 1)[1:, None])
    return np.concatenate(o)
LANES = (-3.0, -1.2, 1.2, 3.0)
def escalators(m, face=1):
    hr = edge_xz(1.02); lo = edge_xz(.30, flat=.24); R = np.linspace(-np.pi / 2, np.pi / 2, 9)
    newel = lambda: np.array([(-1.35 - .38 * np.cos(q), .62 + .38 * np.sin(q)) for q in R])
    H = np.concatenate([newel(), hr[1:-1], flip(newel())[::-1]]); top = dens(np.concatenate([newel()[3:], hr[1:-1], flip(newel())[::-1][:-3]])); k = len(top)
    base = dens(lo); t = np.linspace(0, 1, k); cum = lambda L: np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; cb, ct = cum(base), cum(top); B = np.stack([np.interp(ct / ct[-1], cb / cb[-1], base[:, i]) for i in (0, 1)], 1); low = edge_xz(-.9, flat=-.05); low = dens(low); cl = cum(low); L_ = np.stack([np.interp(ct / ct[-1], cl / cl[-1], low[:, i]) for i in (0, 1)], 1)
    for y0 in LANES:
        for sg in (-1, 1):
            y = y0 + sg * .56; m.tube(np.c_[H[:, 0], np.full(len(H), y), H[:, 1]], .034, 'rubber', 10, c=(1, 1, 1)); strip(m, B, top - (top - B) * .06, y, 'glass'); strip(m, L_, B, y0 + sg * .535, 'steel', two=True); strip(m, L_, B, y0 + sg * .585, 'steel', two=True); m.tube(np.c_[B[:, 0], np.full(k, y), B[:, 1]], .03, 'brass', 6)
        m.panel((-2.0, y0 - .52, .012), X * 1.35, Y * 1.04, 'steel'); m.panel((12 - .012, y0 - .52, 14.0), -Z * 1.35, Y * 1.04, 'steel')
    b2 = [(-4., -3.585), (-2.415, -1.785), (-.615, .615), (1.785, 2.415), (3.585, 4.)]
    for a, b in b2:                                                          # decks between the lanes
        q = 24
        for i in range(q): x = 12 * i / q; m.panel((x, a, x + .18), (12 / q, 0, 12 / q), Y * (b - a), 'marble', c=WALL2.get(face, (1, 1, 1)), step=.5)
        for y in ((a + .12, b - .12) if b - a > 1 else ((a + b) / 2,)): m.tube([(.3, y, .52), (11.7, y, 11.92)], .02, NEON[face], 6)
        for x in np.arange(1.2, 11, 1.6): globe(m, (x - .12, (a + b) / 2, x + .52), .07) if b - a > 1 else None
    m.panel((0, -4, -.75), (12, 0, 12), Y * 8, 'dark')
    for y in (-4., 4.): P = np.array([(0, y, -1), (12, y, 11), (12, y, 12.18), (0, y, .18)]); m.raw(P, Y * np.sign(y), 0, [[0, 2, 1], [0, 3, 2]] if y > 0 else [[0, 1, 2], [0, 2, 3]], 'marble', WALL2.get(face, (1, 1, 1)))
WALL2 = {1: (1.0, 1.0, 1.0), 2: (1.05, 1.2, .9), 3: (.8, .6, .65), 4: (.65, 1.1, 1.25), 5: (1.1, 1.3, 1.3), 6: (.35, .3, .6)}
def step_edge(q):
    """convex edge (x, z) of step number q on its way, 0..35.5"""
    u = np.linspace(0, 35.5, 711); w = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); dz = .4 * w((u - 2) / 2); dx = .4 * w((33.5 - u) / 2); h = u[1]; iz = np.r_[0, np.cumsum((dz[1:] + dz[:-1]) / 2 * h)]; ix = np.r_[0, np.cumsum((dx[1:] + dx[:-1]) / 2 * h)]; return np.interp(q, u, ix) - 1.0, np.interp(q, u, iz)
def lane_steps(ph):
    m = Mesh()
    for k in range(36):
        q = k + ph
        if q > 35.4: continue
        x, z = step_edge(q); m.panel((x, -.5, z), X * .4, Y * 1., 'step', uv=(0, 0, 0, 0)); m.u[-1] = np.array([(0., 0.), (0., 1.), (1., 0.), (1., 1.)])
        m.panel((x, .5, z - .4), -Y * 1., Z * .4, 'step', uv=(0, 0, 1, 1))
    return m
def corner():
    """triangular plate where three stairs meet; origin at its middle, x right, y up, z towards the room; one tip points down"""
    m = Mesh(); s = 12 * 2 ** .5; h = s * 3 ** .5 / 2; V = np.array([(0, -2 * h / 3), (s / 2, h / 3), (-s / 2, h / 3)]); n = 22
    P, I = [], []; idx = {}
    for i in range(n + 1):
        for j in range(n + 1 - i): idx[i, j] = len(P); P.append(V[0] + (V[1] - V[0]) * i / n + (V[2] - V[0]) * j / n)
    for i in range(n):
        for j in range(n - i): I.append([idx[i, j], idx[i + 1, j], idx[i, j + 1]]); (i + j < n - 1) and I.append([idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]])
    P = np.array(P); m.raw(np.c_[P, 0 * P[:, 0]], Z, P, I, 'marble', c=(.72, .62, .62))
    for k, (q, mt, r) in enumerate(((.93, 'brass', .05), (.84, 'neonpink', .035), (.80, 'neonamber', .03))): w = np.c_[np.r_[V, V[:1]] * q, np.full(4, .10)]; [m.tube([w[i], w[i + 1]], r, mt, 8) for i in range(3)]
    m.bev((-2.75, .55, 0), (2.75, 3.30, .28), 'brass', .06); m.box((-2.6, .7, .2), (2.6, 3.15, .30), 'dark', drop='z-'); m.panel((-2.3, .80, .305), X * 4.6, Y * 1.35, 'clock', uv=(0, 0, 1, 1)); sign2(m, 'closing', (-1.6, 2.25, .306), X * 3.2, Y * .8)
    for sx in (-1, 1): m.lathe([(1.0, .02), (1.0, .10), (.92, .13), (.9, .06), (.0001, .02)], 'brass', 32, (sx * 4.6, 2.3, 0)); m.lathe([(.9, .07), (.0001, .09)], 'grille', 32, (sx * 4.6, 2.3, 0))
    return m
def clockpost(m, x, y, a=0.):
    m.lathe([(.26, 0), (.26, .1), (.12, .18), (.07, .4), (.06, 3.0)], 'brass', 18, (x, y, 0)); o = Mesh(); o.bev((-.95, -.95, 3.0), (.95, .95, 3.98), 'brass', .05)
    for k in range(4): q = Mesh(); q.panel((-.85, -.957, 3.07), X * 1.7, Z * .5, 'clock', uv=(0, 0, 1, 1)); sign2(q, 'closing', (-.62, -.957, 3.60), X * 1.24, Z * .31); o.add(q, rot(90 * k))
    m.add(o, rot(a, p=(x, y, 0))); globe(m, (x, y, 4.2), .2)
def gate(m, w=7.0, key='ground'):
    """sign bridge over an arm, across y, at x = 0"""
    for y in (-w + .12, w - .12): m.lathe([(.16, 0), (.16, .1), (.09, .16), (.08, 5.4)], 'brass', 14, (0, y, 0))
    for z in (3.75, 5.45): m.tube([(0, -w + .12, z), (0, w - .12, z)], .05, 'brass', 10)
    m.bev((-.14, -4.1, 3.80), (.14, 4.1, 5.40), 'brass', .04); sign2(m, key, (-.145, 4.0, 3.86), -Y * 8, Z * 1.48); sign2(m, key, (.145, -4.0, 3.86), Y * 8, Z * 1.48)
    for y in np.arange(-6.4, 6.5, .8): globe(m, (0, y, 5.62), .075, 'bulb')
def infodesk(m, x, y):
    o = Mesh(); a0, a1 = .5, 2 * np.pi - .5; ring(o, 1.45, 1.95, 1.06, 'marble', 40, (1.1, 1.3, 1.3), a0, a1); o.lathe([(1.88, .0), (1.88, .1), (1.82, .12), (1.82, 1.0), (1.95, 1.02), (1.95, 1.06)], 'gloss', 40, c=(.52, .09, .08), a0=a0, a1=a1); o.lathe([(1.45, 1.06), (1.45, 0)], 'gloss', 40, c=(.3, .2, .15), a0=a0, a1=a1); o.lathe([(1.90, .55), (1.90, .60)], 'brass', 40, a0=a0, a1=a1)
    for a in (a0, a1): c, s = np.cos(a), np.sin(a); sg = 1 if a == a1 else -1; o.panel(((1.45 if sg > 0 else 1.88) * c, (1.45 if sg > 0 else 1.88) * s, 0), (sg * .43 * c, sg * .43 * s, 0), Z * 1.06, 'gloss', (.52, .09, .08), two=True)
    for i in range(3): q = np.pi + (i - 1) * .9; p = v3(1.7 * np.cos(q), 1.7 * np.sin(q), 1.06); o.lathe([(.09, 0), (.09, .02), (.012, .03), (.012, .34)], 'brass', 12, p); o.lathe([(.14, .32), (.05, .44)], 'globe', 16, p)
    for q in (0.9, 5.4): o.lathe([(.05, 0), (.04, 3.6)], 'brass', 10, (1.9 * np.cos(q), 1.9 * np.sin(q), 0))
    o.lathe([(2.0, 3.0), (2.05, 3.05), (2.05, 3.62), (2.0, 3.66), (1.7, 3.66), (1.7, 3.0), (2.0, 3.0)], 'brass', 48)
    for q in (np.pi, np.pi / 2, -np.pi / 2, 0):
        k = 8; w = 1.15
        for i in range(k): a, b = q - w / 2 + w * i / k, q - w / 2 + w * (i + 1) / k; u = SIGN2['info']; A, B = v3(2.056 * np.cos(a), 2.056 * np.sin(a), 3.08), v3(2.056 * np.cos(b), 2.056 * np.sin(b), 3.08); o.panel(A, B - A, Z * .5, 'sign2', uv=(u[0] + (u[2] - u[0]) * i / k, u[1] + .003, u[0] + (u[2] - u[0]) * (i + 1) / k, u[3] - .003))
    ring(o, 0, 1.7, 3.62, 'lit', 32); o.i[-1] = o.i[-1][:, ::-1]; o.n[-1] = -o.n[-1]
    m.add(o, mat(p=(x, y, 0)))
def cabinet(m, x, y, a, seed):
    g = np.random.default_rng(seed); o = Mesh(); pr = [(-.36, 0), (-.36, .92), (-.44, 1.0), (-.20, 1.12), (-.12, 1.62), (-.34, 1.70), (-.34, 1.92), (.36, 1.92), (.36, 0)]; sc = [(.02, .30), (.16, .42), (.42, .46), (.45, .86), (.86, .87), (.87, 1.)]
    for sx in (-1, 1): P = np.array([(sx * .36, q[0], q[1]) for q in pr]); c = P.mean(0); n = len(P); o.raw(np.r_[P, [c * [1, .6, 1]]], X * sx, P[:, 1:].tolist() + [[0, 1]], [[i, (i + 1) % n, n] if sx < 0 else [(i + 1) % n, i, n] for i in range(n)], 'gloss', c=[(.5, .06, .05), (.06, .12, .5), (.5, .32, .04), (.2, .05, .4), (.04, .34, .3)][g.integers(5)])
    vs = [0, .34, .40, .48, .86, .87, 1.0]
    for i in range(6): p, q = pr[i], pr[i + 1]; o.panel((-.36, p[0], p[1]), X * .72, (0, q[0] - p[0], q[1] - p[1]), 'arcade', uv=(0, vs[i], 1, vs[i + 1]))
    o.panel((-.36, -.34, 1.92), X * .72, Y * .70, 'dark'); o.panel((.36, .36, 0), -X * .72, Z * 1.92, 'dark'); m.add(o, rot(a, p=(x, y, 0)))
def kiosk(m, x, y, a, kind, face):
    o = Mesh(); c = wcol(face); o.bev((-1.0, -.6, .1), (1.0, .6, .95), 'gloss', .04, c); o.box((-1.02, -.62, .95), (1.02, .62, .99), 'brass'); o.panel((-.95, .02, 1.0), X * 1.9, Z * .95, 'w_' + kind, uv=(0, .2, .9, .85)); o.panel((.95, .03, 1.0), -X * 1.9, Z * .95, 'w_' + kind, uv=(.05, .2, .95, .85))
    for sx in (-.95, .95):
        for sy in (-.55, .55): o.tube([(sx, sy, .99), (sx, sy, 2.35)], .018, 'brass', 8, caps=False)
    for sg in (-1, 1): A = (-1.15 * sg, -.85 * sg, 2.18); o.panel(A, X * 2.3 * sg, (0, .85 * sg, .42), 'awning'); o.panel(np.add(A, (0, 0, -.02)) + np.array([0, .85 * sg, .42]), X * 2.3 * sg, (0, -.85 * sg, -.42), 'awning')
    o.tube([(-.9, 0, 2.3), (.9, 0, 2.3)], .02, 'bulb', 8)
    for sx in (-.6, .6): o.lathe([(.20, 0), (.20, .03), (.06, .05)], 'dark', 14, (sx, 0, 0)); o.box((sx - .05, -.4, .03), (sx + .05, .4, .1), 'dark')
    m.add(o, rot(a, p=(x, y, 0)))
