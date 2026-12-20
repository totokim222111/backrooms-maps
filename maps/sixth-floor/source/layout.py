"""Where everything stands.  python layout.py -> data/inst.npz {asset: (n, 16)}, counts and a plan edit/plan.png.   An instance: 3 x 4 matrix (row major), tint rgb, how many of its windows are lit"""
import json, pathlib, numpy as np
from dim import *
from kitn import *
import street, town, ground as gr, hall as hl
R = pathlib.Path(__file__).resolve().parent; g = np.random.default_rng(606)
def _of(f): return lambda l: (lambda b: (f(b), b)[1])(Part())
LOST = dict(f_chair=_of(lambda b: hl.chair(b, move(0, 0, -.45))), f_arm=_of(lambda b: hl.armchair(b, move(0, 0, -.45))), f_lamp=_of(lambda b: hl.floorlamp(b, move(0, 0, -.8))), f_clock=_of(lambda b: hl.clock(b, np.eye(4), .3)), f_pic=_of(lambda b: hl.picture(b, np.eye(4), .9, .7)), f_desk=_of(lambda b: hl.desk(b, move(0, 0, -.4))), f_door=_of(lambda b: hl.door(b, move(0, 0, -1.))), f_plant=_of(lambda b: hl.plant(b, move(0, 0, -.6))), f_table=_of(lambda b: hl.table(b, move(0, 0, -.3))))
street.ALL.update(LOST); make = street.make
FOOT = {}                                                                            # footprint of each asset: half sizes
def foot(n):
    if n not in FOOT: a = make(n, 1).arrays(); p = np.concatenate([x[0] for x in a.values()]); FOOT[n] = (p[:, :2].min(0), p[:, :2].max(0), p[:, 2].max())
    return FOOT[n]
INST, TAKEN = {}, {'ring': [], 'f4': [], 'f5': []}
CH = gr.charts(); GRID = {k: c.grid() for k, c in CH.items()}
def zone(c, a, b):
    A, B, G = GRID[c]; i, j = np.clip(np.searchsorted(A, a) - 1, 0, G.shape[0] - 1), np.clip(np.searchsorted(B, b) - 1, 0, G.shape[1] - 1); return np.array(gr.NAMES)[G[i, j]]
def mat(c, a, b, h, yaw):
    if c == 'ring': k, u, _ = ring(a); return ground(k, u, b, h, yaw)
    return ground(dict(f4=4, f5=5)[c], a, b, h, yaw)
def put(n, c, a, b, h=0., yaw=0., tint=(1, 1, 1), lit=.15, s=1., take=True, M=None):
    M = mat(c, a, b, h, yaw) if M is None else M; M = M @ np.diag([s, s, s, 1.]); INST.setdefault(n, []).append(np.r_[M[:3].ravel(), tint, lit])
    if take and c in TAKEN:
        lo, hi, _ = foot(n); k = np.radians(yaw); r = np.array([[np.cos(k), -np.sin(k)], [np.sin(k), np.cos(k)]]); q = np.array([(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]) * s @ r.T + (a, b); TAKEN[c].append((*q.min(0), *q.max(0)))
def free(c, a, b, m=1.): return all(a < q[0] - m or a > q[2] + m or b < q[1] - m or b > q[3] + m for q in TAKEN[c])
def box_free(c, lo, hi, m=.6): return all(hi[0] < q[0] - m or lo[0] > q[2] + m or hi[1] < q[1] - m or lo[1] > q[3] + m for q in TAKEN[c])
OCH = [(.80, .58, .30), (.86, .70, .44), (.90, .80, .60), (.74, .47, .29), (.82, .62, .40), (.70, .62, .46), (.92, .86, .72), (.64, .50, .34), (.78, .66, .50)]
PALE = [(.94, .91, .84), (.90, .86, .76), (.86, .84, .80), (.95, .88, .74), (.80, .78, .72), (.92, .84, .70)]
SOFT = [(.90, .86, .74), (.80, .72, .52), (.74, .78, .70), (.88, .74, .60), (.70, .74, .76), (.92, .90, .84), (.82, .62, .46)]
pick = lambda L: L[g.integers(len(L))]
def tone(P): c = np.array(pick(P)) * g.uniform(.92, 1.04); return tuple(np.clip(c, 0, 1))
def row(c, a0, a1, b, face, names, pal, lit, gap=(1., 5.), maxh=99., along='a', jitter=0., chance=1.):
    """buildings side by side from a0 to a1 with their fronts on the line b.  face: yaw of the front; along 'b' runs the row in the other direction"""
    x = a0 + g.uniform(0, 2); prev = None
    for _ in range(60):
        L = [n for n in names if n != prev and foot(n)[2] <= maxh and foot(n)[1][0] - foot(n)[0][0] <= a1 - x]
        if not L: break
        n = pick(L); lo, hi, h = foot(n); w = hi[0] - lo[0]; s = 1 if face in (0, 90) else -1; mid_ = x + w / 2 - s * (lo[0] + hi[0]) / 2; off = -lo[1] + .6 + g.uniform(0, jitter); q = (mid_, b + s * off) if along == 'a' else (b - s * off, mid_)
        k = np.radians(face); r = np.array([[np.cos(k), -np.sin(k)], [np.sin(k), np.cos(k)]]); e = np.array([(i, j) for i in (lo[0], hi[0]) for j in (lo[1], hi[1])]) @ r.T + q
        if g.random() < chance and box_free(c, e.min(0), e.max(0)): put(n, c, *q, yaw=face, tint=tone(pal), lit=lit); prev = n
        x += w + g.uniform(*gap)
def infill(c, a0, a1, b0, b1, names, pal, lit, n=300, maxh=99., m=2.6, zones=('grass', 'lawn')):
    """more buildings wherever there is room left, square to the streets"""
    for _ in range(n):
        k = pick(names); lo, hi, h = foot(k)
        if h > maxh: continue
        a, b, y = g.uniform(a0, a1), g.uniform(b0, b1), int(g.choice([0, 90, 180, -90])); t = np.radians(y); r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); e = np.array([(i, j) for i in (lo[0], (lo[0] + hi[0]) / 2, hi[0]) for j in (lo[1], (lo[1] + hi[1]) / 2, hi[1])]) @ r.T + (a, b)
        if e[:, 0].min() < a0 or e[:, 0].max() > a1 or e[:, 1].min() < b0 or e[:, 1].max() > b1 or not set(zone(c, e[:, 0], e[:, 1]).astype(str)) <= set(zones) or not box_free(c, e.min(0), e.max(0), m): continue
        put(k, c, a, b, 0., y, tone(pal), lit)
TREES = ['tree_a', 'tree_b', 'tree_c']
def leaf(): k = g.random(); return tuple(np.array((1.02, 1.0, .78) if k < .55 else (1.25, 1.02, .55) if k < .75 else (.78, .92, .74)) * g.uniform(.85, 1.1))
def tree(c, a, b, names=TREES, s=None, h=.1): put(pick(names), c, a, b, h, g.uniform(0, 360), leaf(), 0, s or g.uniform(.8, 1.2), take=True)
def scatter(c, n, zones=('grass', 'lawn'), names=TREES, m=1.6, box=None):
    a0, a1, b0, b1 = box or CH[c].r; done = 0
    for _ in range(n * 6):
        a, b = g.uniform(a0, a1), g.uniform(b0, b1)
        if c == 'ring' and abs(b) > F and (a + F) % SIDE > 2 * F: continue
        if str(zone(c, a, b)) in zones and free(c, a, b, m): tree(c, a, b, names); done += 1
        if done >= n: break
CARS = ['sedan', 'sedan', 'wagon', 'van']; PAINT = [(.62, .52, .30), (.70, .66, .56), (.42, .16, .10), (.22, .28, .30), (.30, .34, .22), (.12, .12, .12), (.74, .72, .68), (.50, .34, .14), (.36, .42, .46)]
def cars(c, a0, a1, b, yaw, every=14., chance=.5, along='a'):
    for x in np.arange(a0 + 3, a1 - 3, every):
        if g.random() < chance:
            x_ = x + g.uniform(-3, 3); q = (x_, b) if along == 'a' else (b, x_)
            if free(c, *q, 2.4): put(pick(CARS), c, *q, .0, yaw + g.normal(0, 1.2), pick(PAINT), 0)
def lamps(c, a0, a1, b, yaw, every=24., n='lamp', along='a', h=.15):
    for x in np.arange(a0, a1, every):
        q = (x, b) if along == 'a' else (b, x)
        if free(c, *q, .4): put(n, c, *q, h, yaw, (1, 1, 1), 0)
def floor1():
    c = 'ring'; TAKEN[c] += [(HOUSE['x0'] - 1, HOUSE['y0'] - 1, HOUSE['x1'] + 1, -16), (LIFT['x'] - 17, -44, 15, -16), (14, -44, 27, -16), (84 - 4, -16, 91 + 4, 120), (66, -1, 77, 130), (HALL['s0'] - 3, -53, HALL['s0'] + 33, -16), (26, -44, 67.5, -16)]
    big, mid_, old = ['flats_a', 'flats_c', 'flats_d', 'office_a', 'tower_b', 'access'], ['flats_a', 'flats_b', 'flats_d', 'access', 'office_b'], ['old_a', 'old_b', 'old_c']
    for o, lit in ((0., .10), (S2, .16)):                                            # floor 1 and floor 2 share one plan
        st = (-62., 8., 87.5) if o == 0 else tuple(o + x for x in (62., 138., 196.)); e0, e1 = (-F - 10, F + 8) if o == 0 else (o - 8, o + 2 * F + 8); cut = [e0, *st, e1]
        for p, q in zip(cut, cut[1:]):
            a0, a1 = p + (7.5 if p != e0 else 0), q - (7.5 if q != e1 else 0)
            if a1 - a0 < 14: continue
            row(c, a0, a1, -17., 180, big + old, OCH, lit, maxh=40); row(c, a0, a1, -59.5, 0, mid_ + old, OCH, lit, maxh=30); row(c, a0, a1, -73., 180, big, OCH, lit, maxh=40, jitter=6.); row(c, a0, a1, 18.5, 0, ['old_b', 'house_b', 'house_a', 'old_a', 'house_c'], OCH, lit, gap=(3., 9.), maxh=15.5, jitter=2.); row(c, a0, a1, 56., 180, mid_ + old, OCH, lit, maxh=22.); row(c, a0, a1, 68.5, 0, big + ['flats_b'], OCH, lit, maxh=32.); row(c, a0, a1, -F + 2, 0, ['flats_b', 'old_b', 'old_a', 'garages'], OCH, lit, gap=(3., 12.))
        lo, hi = (-F, F) if o == 0 else (o, o + 2 * F); small = ['old_a', 'old_b', 'old_c', 'house_b', 'garages', 'flats_a', 'flats_b']; infill(c, lo, hi, -F, -18., big + small, OCH, lit, 900, 60.); infill(c, lo, hi, 68., F, big + small + ['tower_a'], OCH, lit, 700, 50.); infill(c, lo, hi, 18., 58., small, OCH, lit, 500, 15.5)
        for s in st:                                                                 # the cross streets
            if s == 87.5: cars(c, 20, 100, 86.2, 90, along='b'); lamps(c, 18, 104, 93., 90, 22., along='b'); continue
            for b0, b1 in ((-104, -74), (-58, -20), (18, 54), (68, 104)): cars(c, b0, b1, s + 2.4, 90, 9., .55, 'b'); cars(c, b0, b1, s - 2.4, -90, 9., .4, 'b'); lamps(c, b0, b1, s + 4.6, 90, 20., along='b')
        for b in (-66., 62.): cars(c, e0, e1, b + 2., 180, 9., .55); cars(c, e0, e1, b - 2., 0, 9., .45); lamps(c, e0 + 6, e1, b - 3.8, 180, 24.)
def ring_road():
    c = 'ring'
    for s in np.arange(-F + 5, RING - F - 4, 13.):
        wet = S6 - 3 < s < S6 + 2 * F + 3
        if not wet and not 68 < s < 97:
            if free(c, s, -1.9, .5): tree(c, s, -1.9, ['tree_c', 'tree_a'], g.uniform(.75, .95), .15)
            if free(c, s + 6.5, -15.2, .3) and g.random() < .8: tree(c, s + 6.5, -15.4, ['tree_a'], g.uniform(1.25, 1.4), .15) if not 97 < s + 6.5 < 162 or 118 < s + 6.5 < 124 else None
        if not 74 < s + 4 < 92: put('lamp_old' if not wet else 'lamp', c, s + 4., -1.0 if not wet else -13.4, .15, 0 if not wet else 180)
        if g.random() < .45 and free(c, s + 8.6, -1.6, .5): put('bench', c, s + 8.6, -1.55, .15, 180)
        if g.random() < .3 and free(c, s + 2.2, -15.6, .2): put('bin', c, s + 2.2, -15.6, .15)
        if not wet and g.random() < .7: put('lamp', c, s - 2., 13.3, .15, 0)
    for s in np.arange(-F, RING - F, 17.):
        k = ring(s)[0]; ch = {1: .55, 2: .5, 6: .12, 3: .3}[k]
        if g.random() < ch and not 60 < s < 100 and not abs(s - 2 * SIDE + LIFT['x']) < 26: put(pick(CARS), c, s + g.uniform(-3, 3), -11.2, 0., g.normal(0, 1), pick(PAINT), 0)
        if g.random() < ch * .7 and not 60 < s < 100: put(pick(CARS), c, s + 7 + g.uniform(-3, 3), -4.8, 0., 180 + g.normal(0, 1), pick(PAINT), 0)
    for s in np.arange(-F, S6 - 12, 23.):
        if g.random() < .6: put('boat', c, s + g.uniform(-6, 6), g.choice([1.4, 10.6]), WATER - .08, g.choice([0, 180]) + g.normal(0, 4), pick([(.30, .42, .40), (.62, .30, .16), (.72, .66, .52), (.2, .24, .26)]), 0, take=False)
    for s in (66., 24., -20., S2 + 46): put('kiosk', c, s, -19., .15, 180, (1, 1, 1), .9) if free(c, s, -19., 1.) else None
    for a, b in ((72., -18.), (90., -18.5), (64., -22.), (50, -19), (57., -33), (33., -33.), (62., -36.), (40., -24.), (24., -36.), (21., -22.), (-22., -38.), (-3., -36.)): tree(c, a, b, ['tree_a', 'tree_b'], g.uniform(.85, 1.1), .15) if free(c, a, b, .2) or 60 < a < 100 else None
def floor3():
    """small houses, hedges, trees, in the shade: the lamps are on"""
    c = 'ring'; st = [S3 + x for x in (40., 108., 176.)]; cut = [S3 - 8, *st, S3 + 2 * F + 8]; H_ = ['house_a', 'house_b', 'house_c']
    for p, q in zip(cut, cut[1:]):
        a0, a1 = p + 6.5, q - 6.5
        for b, y in ((-19.5, 180), (-51., 0), (-65., 180), (-96., 0), (22., 0), (42.5, 180), (57., 0), (88., 180)): row(c, a0, a1, b, y, H_, SOFT, .62, gap=(7., 13.), jitter=3., chance=.92)
        for b in (-54.2, -61.6, 46.2, 53.8, -17.6, 19.6):
            for x in np.arange(a0, a1 - 3, 4.2):
                if g.random() < .62 and free(c, x + 2, b, .3): put('hedge', c, x + 2, b, .1, 0, leaf(), 0)
        for b in (-58., 50.): cars(c, a0, a1, b + 1.4, 180, 16., .5); lamps(c, a0 + 4, a1, b - 3.1, 180, 22.)
    infill(c, S3, S3 + 2 * F, -F, -18., H_, SOFT, .62, 500, 99., 4.); infill(c, S3, S3 + 2 * F, 18., F, H_, SOFT, .62, 500, 99., 4.)
    for s in st: lamps(c, -100, -20, s + 3.4, 90, 22., along='b'); lamps(c, 20, 104, s + 3.4, 90, 22., along='b')
    for a, b in ((S3 + 70, -36.), (S3 + 148, 31.), (S3 + 20, 72.)): put('swings', c, a, b, .1, g.uniform(0, 180)) if free(c, a, b, 2.) else None
def floor6():
    """a town that went under. causeway and jetty stay dry"""
    c = 'ring'; TAKEN[c] += [(S6, -17, S6 + 2 * F, .5), (2 * SIDE - LIFT['x'] - 20, -46, 2 * SIDE - LIFT['x'] + 20, -15), (2 * SIDE - 100, -60, 2 * SIDE + 100, -16) if False else (0, 0, 0, 0)]; names = ['flats_a', 'flats_c', 'flats_d', 'tower_a', 'tower_b', 'old_a', 'old_b', 'old_c', 'office_a', 'access', 'flats_b', 'house_b']; deep = dict(old_a=(4, 9), old_b=(3, 8), old_c=(6, 13), house_b=(2, 5), flats_b=(5, 10))
    for a, b, n, d in ((2 * SIDE - LIFT['x'] + 28, -33, 'old_c', 8.5), (2 * SIDE - LIFT['x'] - 34, -34, 'old_b', 5.), (2 * SIDE - LIFT['x'] + 62, -30, 'old_a', 6.), (2 * SIDE - LIFT['x'] + 18, 16, 'old_b', 6.2), (2 * SIDE - LIFT['x'] + 48, 24, 'flats_a', 9.), (2 * SIDE - LIFT['x'] - 22, 20, 'old_c', 11.)): put(n, c, a, b, -d, g.choice([0, 180]), tone(OCH), .05)
    t = 0
    while t < 46:
        n = pick(names); a, b = S6 + g.uniform(12, 2 * F - 12), g.uniform(-F + 8, F - 8); y = g.choice([0, 90, 180, -90]); lo, hi, h = foot(n); e = max(abs(lo).max(), abs(hi).max()); t += 1
        if not box_free(c, (a - e, b - e), (a + e, b + e), 3.): continue
        d = g.uniform(*deep.get(n, (h * .25, h * .75))); put(n, c, a, b, -d, y, tone(OCH + PALE), .04)
    for _ in range(90):
        a, b = S6 + g.uniform(4, 2 * F - 4), g.uniform(-F, F)
        if free(c, a, b, 1.5): k = g.random(); put('lamp' if k < .5 else 'pole', c, a, b, -g.uniform(2.5, 5.5), g.uniform(0, 360), (1, 1, 1), 0)
    for _ in range(26):
        a, b = S6 + g.uniform(4, 2 * F - 4), g.uniform(-F, F)
        if free(c, a, b, 3.): put('boat', c, a, b, WATER - .08, g.uniform(0, 360), pick([(.30, .42, .40), (.62, .30, .16), (.72, .66, .52)]), 0)
    for _ in range(60):
        a, b = S6 + g.uniform(4, 2 * F - 4), g.uniform(-F, F)
        if free(c, a, b, 2.): tree(c, a, b, ['tree_b', 'poplar'], 1., -g.uniform(4.5, 7.))
def floor4():
    c = 'f4'; w = WIN; TAKEN[c] += [(w['x0'] - 5, w['z0'] - 5, w['x1'] + 5, w['z1'] + 4)]; names = ['flats_a', 'flats_c', 'flats_d', 'old_a', 'old_b', 'old_c', 'office_a', 'access', 'flats_b']
    for p, q in ((-F, -75.5), (-64.5, -1.5), (9.5, 64.5), (75.5, F)): row(c, p, q, 53., 0, names, OCH, .3, maxh=24); row(c, p, q, 75., 180, names, OCH, .3, maxh=20) if False else None; row(c, p, q, 87., 0, names, OCH, .3, maxh=30)
    infill(c, -F, F, w['z1'] + 12, F, names, OCH, .3, 500, 30.)
    for a in (-F + 2, 97.): lamps(c, -90, 40, a, 90, 22., along='b')
    cars(c, -F, F, w['z1'] + 9, 0, 13., .4); cars(c, -F, F, 79.5, 0, 13., .4); cars(c, -F, F, 82.5, 180, 13., .4); lamps(c, -F, F, 77., 180, 24.); lamps(c, -90, 92, w['z0'] - 3.6, 180, 20.); lamps(c, -90, 92, w['z1'] + 3.2, 180, 20., 'lamp_old')
    for x in np.arange(-96, 98, 8.): tree(c, x, -104.5, TREES, None, .1)
def floor5():
    """the estate that faces the sun"""
    c = 'f5'; C = [(.96, .94, .90), (.90, .88, .84), (1, .97, .90)]
    for n, a, b, y in (('terraces', -62, -94, 0), ('terraces', -22, -94, 0), ('terraces', 54, -94, 0), ('terraces', 94, -94, 0), ('access', -70, -36, 0), ('access', -20, -37, 0), ('tower_a', -99, -64, 0), ('tower_a', -99, -36, 0), ('tower_a', -99, -8, 0), ('tower_a', -99, 20, 0), ('tower_b', 52, -34, 0), ('tower_b', 52, -6, 0), ('tower_b', 52, 22, 0), ('access', 92, -34, 90), ('access', 92, 14, 90), ('flats_c', -62, -8, 0), ('flats_c', -62, 18, 0), ('flats_d', -62, 43, 0), ('terraces', -16, 42, 0), ('flats_d', 14, 43, 0), ('office_b', 14, -36, 0), ('access', -70, 71, 0), ('tower_a', -22, 72, 0), ('tower_a', 14, 72, 0), ('access', 62, 72, 0), ('tower_b', 98, 72, 0), ('terraces', 62, 98, 0), ('flats_a', -70, 98, 180), ('flats_a', -24, 98, 180), ('flats_a', 12, 98, 180), ('tower_a', 99, 98, 0), ('garages', 75, 44, 0), ('garages', 54, 46, 90), ('kiosk', 18, -2, 90), ('kiosk', -30, 14, -90)): put(n, c, a, b, 0., y, pick(C), .05)
    for a in (-46., 34.): cars(c, -F, F, a + 2.2, 90, 10., .5, 'b'); cars(c, -F, F, a - 2.2, -90, 10., .4, 'b'); lamps(c, -F, F, a + 4.6, 90, 24., along='b')
    for b in (-50., 56.): cars(c, -F, F, b + 1.8, 180, 10., .5); cars(c, -F, F, b - 1.8, 0, 10., .4); lamps(c, -F, F, b - 4.4, 180, 24.)
    for a, b in ((0, -18), (-34, -4), (-84, 50), (74, 30), (-84, -22)): put('swings', c, a, b, .1, g.uniform(0, 180)) if free(c, a, b, 2) else None
    for x in (-16, -8, 0, 5): put('bench', c, x, 15., .15, 0); put('bench', c, x, -13., .15, 180)
    for b in np.arange(-100, 104, 11.): [tree(c, a, b, ['poplar', 'tree_a'], None) for a in (-84 + 3.4, 72 + 3.4, -8 - 3.4) if str(zone(c, a, b)) == 'lawn' and free(c, a, b, 1.2)]
def build():
    floor1(); ring_road(); floor3(); floor6(); floor4(); floor5()
    P = [('ring', 260, (-F - 16, S6 - 4, -F - ARC, -F + 6)), ('ring', 260, (-F - 16, S6 - 4, F - 6, F + ARC)), ('ring', 190, (S3 - 26, S3 + 2 * F + 22, -F - ARC, F + ARC)), ('ring', 200, (-F, S6 - 10, -F, F)), ('ring', 160, (S6 + 2 * F + 4, S3 + 2 * F, -F, F)), ('f4', 70, None), ('f5', 210, None)]
    for c, n, b in P: scatter(c, n, box=b)
    for e in range(4): a = SIDE * e + F; scatter('ring', 60, box=(a - 6, a + ARC + 6, -F, F), m=1.2)                      # a wood on every round edge
    for c, n in (('ring', 260), ('f5', 90), ('f4', 40)):
        a0, a1, b0, b1 = CH[c].r
        for _ in range(n * 3):
            a, b = g.uniform(a0, a1), g.uniform(b0, b1)
            if str(zone(c, a, b)) in ('grass', 'lawn') and not (c == 'ring' and abs(b) > F and (a + F) % SIDE > 2 * F) and free(c, a, b, .8): put('bush', c, a, b, .1, g.uniform(0, 360), leaf(), 0, g.uniform(.7, 1.5)); n -= 1
            if n <= 0: break
    O = {k: np.array(v, np.float32) for k, v in INST.items()}; n = 0
    for k in sorted(O):                                                                 # neighbours share walls: a few centimetres keep their faces out of one plane
        if k in town.BLOCKS:
            for q in O[k]: M = q[:12].reshape(3, 4); M[:, 3] += M[:, 0] * ((n * 7 % 11 - 5) * .011) + M[:, 1] * ((n * 3 % 11 - 5) * .011) + M[:, 2] * .012; n += 1
    return O
def lost(n=96):
    """things that float in the middle, where nothing falls: (asset, place, axis, turns per minute, phase)"""
    r = np.random.default_rng(66); K = list(LOST); o = [];
    for i in range(n):
        d = unit(r.standard_normal(3)); p = d * GAP * r.uniform(.12, 1.) ** .5 * np.array([1.25, .8, 1.25]); p = p + np.array([LIFT['x'] * .15, -6., 0])
        if -29. < p[1] < -14.5 and (abs(p[0] - LIFT['x']) < 5.5 or abs(p[2] + 101) < 4): continue
        o.append(dict(a=K[i % len(K)], p=[round(float(x), 2) for x in p], ax=[round(float(x), 3) for x in unit(r.standard_normal(3))], w=round(float(r.uniform(.4, 2.2) * r.choice([-1, 1])), 2), f=round(float(r.uniform(0, 6.28)), 2)))
    return o
if __name__ == '__main__':
    I = build(); np.savez(R / 'data/inst.npz', **I); json.dump(lost(), open(R / 'data/lost.json', 'w')); t0 = t1 = 0
    for k in sorted(I): a, b = make(k, 0).tris, make(k, 1).tris; t0 += a * len(I[k]); t1 += b * len(I[k]); print(f'{k:10s} {len(I[k]):5d}  {a * len(I[k]) / 1e6:6.2f} M  {b * len(I[k]) / 1e6:6.2f} M')
    print('copies', sum(map(len, I.values())), f'{t0 / 1e6:.1f} M fine, {t1 / 1e6:.1f} M coarse'); import cv2
    S = 4; im = np.full((int((2 * (F + ARC)) * S), int(RING * S), 3), 30, np.uint8); A, B, G = GRID['ring']; col = dict(grass=(60, 110, 70), walk=(150, 160, 165), plaza=(170, 180, 190), road=(70, 70, 70), water=(130, 90, 40), sea=(130, 90, 40), quay=(120, 130, 140), path=(100, 140, 160), deck=(90, 130, 190), hole=(20, 20, 200), yard=(140, 140, 140), lawn=(60, 120, 80), lane=(80, 80, 80), bed=(40, 90, 50))
    for i in range(len(A) - 1):
        for j in range(len(B) - 1): cv2.rectangle(im, (int((A[i] + F) * S), int((B[j] + F + ARC) * S)), (int((A[i + 1] + F) * S), int((B[j + 1] + F + ARC) * S)), col[gr.NAMES[G[i, j]]], -1)
    for q in TAKEN['ring']: cv2.rectangle(im, (int((q[0] + F) * S), int((q[1] + F + ARC) * S)), (int((q[2] + F) * S), int((q[3] + F + ARC) * S)), (60, 130, 220), 1 if q[2] - q[0] > 4 else -1)
    cv2.imwrite(str(R / 'edit/plan.png'), cv2.resize(im[::-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
