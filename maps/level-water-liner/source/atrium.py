"""the great hall with the pool"""
from kit import *; from dim import *
CR = (.94, .90, .80, 0); GOLD = (1., 1., 1., 0); g = np.random.default_rng(3)
ys = lambda a, b, s: np.linspace(a, b, int(np.ceil((b - a) / s)) + 1)
def floors():
    X, A, B = POOL['x'], POOL['y0'], POOL['y1']; e = .55; o = []; r = lambda x0, x1, y0, y1, m, st=.28, z=DECK: plane((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), m, st)
    T = 14.2; o += [r(-T, -X - e, A - 5, B + 4, 'deck', .22), r(X + e, T, A - 5, B + 4, 'deck', .22), r(-X - e, X + e, A - 5, A - e, 'deck', .22), r(-X - e, X + e, B + e, B + 4, 'deck', .22), r(-T, T, 0, A - 5, 'deck', .35), r(-T, T, B + 4, LY, 'deck', .4)]
    for s in (-1, 1): x0, x1 = sorted((s * (T + .09), s * HX)); o += [r(x0, x1, 0, LY, 'teak', .3), rbox((min(s * T, s * (T + .09)), 0, DECK - .03), (max(s * T, s * (T + .09)), LY, DECK + .006), 'brass', .004, 1.2, 1)]
    # the white stone that runs round the pool, a gutter behind it
    for s in (-1, 1): x0, x1 = sorted((s * (X - .06), s * (X + .34))); o += [rbox((x0, A - .34, DECK - .42), (x1, B + .34, DECK + .035), 'porcelain', .05, .3, 3), r(min(s * (X + .34), s * (X + e)), max(s * (X + .34), s * (X + e)), A - e, B + e, 'grate', .3, DECK - .012)]
    for y, s in ((A, -1), (B, 1)): y0, y1 = sorted((y - s * .06, y + s * .34)); o += [rbox((-X + .06, y0, DECK - .42), (X - .06, y1, DECK + .035), 'porcelain', .05, .3, 3), r(-X - e, X + e, min(y + s * .34, y + s * e), max(y + s * .34, y + s * e), 'grate', .3, DECK - .012)]
    return o
def basin():
    X, A, B = POOL['x'], POOL['y0'], POOL['y1']; o = []; Y = ys(A, B, .24)
    for s in (-1, 1):
        n = 20; t = np.linspace(0, 1, n + 1); yy, tt = np.meshgrid(Y, t, indexing='ij'); zb = floorz(yy); P = np.stack([np.full_like(yy, s * X), yy, zb + (DECK - .3 - zb) * tt], -1); o.append(surf(P, 'tile', flip=s > 0))
    for y, s in ((A, 1), (B, -1)): z = float(floorz(y)); o.append(plane((-X, y, z), (2 * X, 0, 0), (0, 0, DECK - .3 - z), 'tile', .24) if s < 0 else plane((X, y, z), (-2 * X, 0, 0), (0, 0, DECK - .3 - z), 'tile', .24))
    # the floor with five round windows
    h = 2.3
    def patch(x0, x1, y0, y1): u, v = np.meshgrid(ys(x0, x1, .24), ys(y0, y1, .24), indexing='ij'); return surf(np.stack([u, v, floorz(v)], -1), 'tile')
    o += [patch(-X, -h, A, B), patch(h, X, A, B)]; cuts = [A] + [q for y in PORT for q in (y - h, y + h)] + [B]
    for a, b in zip(cuts[::2], cuts[1::2]): o.append(patch(-h, h, a, b))
    for y in PORT:
        th = np.linspace(0, 2 * np.pi, 97); c, s = np.cos(th), np.sin(th); k = h / np.maximum(abs(c), abs(s)); t = np.linspace(0, 1, 7)[:, None]; r = PR * (1 - t) + k[None] * t; x, yy = r * c, y + r * s; o.append(surf(np.stack([x, yy, floorz(yy)], -1), 'tile'))
        z = float(floorz(y)); ring = lathe([(PR - .02, -.5), (PR - .02, .03), (PR + .06, .09), (PR + .26, .09), (PR + .32, .0), (PR + .32, -.02)][::-1], 'brass', 96, crease=25, step=.2); o.append(turn(ring, (0, y, z), rx=float(np.arctan((floorz(y + .5) - floorz(y - .5)) / 1.))))
        b = lathe([(.055, .08), (.055, .13), (.035, .15), (.004, .152)], 'brass', 10); o.append(many(b, [(np.cos(a) * (PR + .16), y + np.sin(a) * (PR + .16), z) for a in np.arange(16) * np.pi / 8]))
        for a in (0, np.pi / 2): o.append(turn(rbox((-PR, -.045, -.42), (PR, .045, -.30), 'steel', .02, .4, 1), (0, y, z), a))
    return o
def poollamps():
    """round lamps in the long walls, under water"""
    o, l = [], []; P = []
    for s in (-1, 1):
        for y in np.arange(25., 79, 4.5): z = float(floorz(y)) * .45 - .1; P.append((s * (POOL['x'] - .02), y, z, s)); R0 = lathe([(.15, .0), (.15, .05), (.21, .06), (.235, .03), (.24, 0)][::-1], 'brass', 28); G = lathe([(.15, .035), (.10, .05), (.004, .055)], 'emit', 24); T = lambda m: turn(m, (s * (POOL['x'] - .005), y, z), 0, 0, -s * np.pi / 2); o.append(T(R0)); l.append(lamp(T(G), (.55, 1., .93), .9))
    return o, l, P
def balconies():
    """five decks on both sides. fx bends the front in long waves"""
    o = []; Y = ys(0, LY, .36); fx = lambda x, z, y: (np.where(x < HX - .5, x + (edge(y) - EDGE) * np.clip((HX - x) / (HX - EDGE), 0, 1), x), z); posts = []; bal = []
    for k, z in enumerate(BAL):
        E = EDGE; sec_top = [(HX, z), (E + .16, z)]; o.append(ext(sec_top, Y, 'carpet', fx, .30, left=False)); fr = [(E + .16, z), (E + .16, z + .10), (E - .02, z + .10), (E - .06, z + .06), (E - .06, z - .02), (E, z - .06), (E, z - .34), (E - .05, z - .38), (E - .05, z - .44), (E + .05, z - .47)]
        o.append(ext(fr, Y, 'paint', fx, .3, left=False)); o.append(ext([(E + .05, z - .47), (HX, z - .47)], Y, 'plaster', fx, .32, left=False)); o.append(ext([(E - .075, z - .13), (E - .075, z - .19)], Y, 'brass', fx, .3, left=False)); o.append(ext([(E - .0, z - .13), (E - .075, z - .13)], Y, 'brass', fx, .3, left=True)); o.append(ext([(E - .075, z - .19), (E - .0, z - .19)], Y, 'brass', fx, .3, left=True))
        for y in np.arange(2.6, LY, 2.6): e_ = float(edge(y)) + .30; o.append(rbox((e_, y - .07, z - .60), (HX, y + .07, z - .46), 'paint', .018, .35, 1, skip='+z')) if abs(y % 5.2) > .1 else o.append(rbox((e_, y - .13, z - .68), (HX, y + .13, z - .46), 'paint', .022, .35, 2, skip='+z'))
        o.append(ext([(E + 2.0, z - .465), (E + 2.0, z - .60), (E + 2.03, z - .62), (E + 2.13, z - .62), (E + 2.16, z - .60), (E + 2.16, z - .465)], Y, 'paint', fx, .3, left=False))
        Yr = Y[Y < (93.9 if k == 0 else 999)]; rail = lambda h, r, sd: tube(np.stack([edge(Yr) + .07, Yr, np.full_like(Yr, z + h)], 1), r, 'brass', sd); o += [rail(1.12, .036, 10), rail(.98, .012, 5), rail(.24, .012, 5)]
        bal += [(edge(y) + .07, y, z + .10) for y in np.arange(.08, Yr[-1], .16)]; posts += [(edge(y) + .07, y, z + .10) for y in np.arange(1.3, Yr[-1], 2.6)]
    b = lathe([(.0085, .0), (.0085, .30), (.017, .42), (.022, .50), (.017, .58), (.0085, .70), (.0085, 1.0)], 'brass', 5, crease=180); o.append(many(b, bal)); p = lathe([(.05, 0), (.05, .05), (.03, .08), (.028, .95), (.045, 1.0), (.03, 1.04), (.05, 1.1), (.036, 1.16), (.004, 1.185)], 'brass', 12, crease=50); o.append(many(p, posts)); return o
def columns():
    p = [(.60, 0), (.60, .16), (.53, .22), (.50, .30), (.56, .36), (.50, .44), (.44, .50), (.44, .9), (.42, 21.3 - DECK), (.50, 21.4 - DECK), (.62, 21.7 - DECK), (.62, 22 - DECK)]; m = lathe(p, 'paint', 40, crease=30, step=.42); o = [many(m, [(s * COLX, y, DECK) for s in (-1, 1) for y in COLY])]; b = lathe([(.47, 0), (.47, .06), (.445, .08)], 'brass', 40, crease=30)
    b2 = lathe([(.445, -.09), (.475, -.07), (.475, .07), (.445, .09)], 'brass', 40, crease=30); o.append(many(b2, [(s * COLX, y, z) for s in (-1, 1) for y in COLY for z in (1.35, 3.62, 7.2, 10.8, 14.4, 18.0)])); return o
def door(ring=True):
    """a cabin door seen from its corridor: x along the wall, -y towards the eye, z from the floor"""
    o = [rbox((-.44, -.045, .02), (.44, .0, 2.06), 'cream', .05, .3, 3)]; pr = [(-.56, 0), (-.56, 2.18), (.56, 2.18), (.56, 0)]
    for a, b in (((-.60, -.075, 0), (-.47, 0, 2.21)), ((.47, -.075, 0), (.60, 0, 2.21)), ((-.60, -.075, 2.08), (.60, 0, 2.21))): o.append(rbox(a, b, 'walnut', .02, .35, 2))
    for z0, z1 in ((.18, .98),): o += [rbox((-.32, -.055, z0), (.32, -.045, z1), 'cream', .008, .5, 1)]
    w = lambda m: turn(m, (0, -.045, 1.56), 0, np.pi / 2); o += [w(lathe([(.165, 0), (.165, .022), (.18, .032), (.215, .032), (.23, .015), (.23, 0)][::-1], 'brass', 30, crease=40)), w(lathe([(.165, .010), (.004, .010)], 'glassdark', 24))]
    o += [tube(bend([(.30, -.045, 1.04), (.30, -.105, 1.04), (.17, -.105, 1.04)], 5, .03), .011, 'brass', 8), rbox((.265, -.052, .92), (.335, -.045, 1.16), 'brass', .003, .5, 1), rbox((-.05, -.05, 1.86), (.05, -.045, 1.93), 'brass', .002, .5, 1)]; return join(o)
def sconce(): b = [rbox((-.05, -.03, -.16), (.05, 0, .16), 'brass', .01, .3, 2), tube(bend([(0, -.03, -.06), (0, -.12, -.06), (0, -.12, .02)], 5, .05), .012, 'brass', 7)]; return join(b), turn(lathe([(.035, 0), (.055, .10), (.07, .19), (.066, .19), (.004, .05)], 'emit', 14), (0, -.12, .02))
def walls():
    """walnut between the doors, cream pillars and mouldings"""
    o, l = [], []; L = []; D = join(door()); SB, SG = sconce(); lv = [DECK] + BAL
    for s in (-1, 1):
        rz = np.pi / 2 if s < 0 else -np.pi / 2                                              # the eye stands towards the middle of the hall
        W = []; HO = [DOORS] if s > 0 else HATCH; Yh = np.unique(np.r_[ys(0, LY, .3), [y + d for y in HO for d in (-.47, .47)]])
        for k, z in enumerate(lv):
            z1 = (BAL[k] - .47) if k < 5 else SPR + .1; Y = Yh; W.append(ext([(HX, z), (HX, z + 2.09), (HX, z1)], Y, 'walnut', None, .3)); W.append(ext([(HX - .035, z), (HX - .035, z + .14), (HX, z + .16)], Y, 'cream', None, .3)); W.append(ext([(HX, z1 - .20), (HX - .05, z1 - .16), (HX - .09, z1 - .05), (HX - .09, z1)], Y, 'cream', None, .3)); W.append(ext([(HX, z + 1.0), (HX - .03, z + 1.01), (HX - .03, z + 1.06), (HX, z + 1.07)], Y, 'brass', None, .3))
            py = np.array([y + 2.6 for y in DOORY[:-1]]); W.append(many(rbox((-.045 - .0, -.13, 0), (.0, .13, z1 - z), 'cream', .02, .3, 2), [(HX, y, z) for y in py]))
        W = join(W); c = W['P'][W['F']].mean(1); cut = np.zeros(len(c), bool)
        for y in HO: cut |= (abs(c[:, 1] - y) < .47) & (c[:, 2] > 3.99) & (c[:, 2] < 6.09)
        W['F'] = W['F'][~cut]; o.append(W if s > 0 else mirror(W)); ps = [(s * HX, y, z) for z in lv for y in DOORY if not (z == 4. and min(abs(y - h) for h in HO) < .01)]; o.append(many(D, ps, rz)); q = [(s * HX, y + dy, z + 2.02) for z in lv for y in DOORY for dy in (-1.05, 1.05)]; o.append(many(SB, q, rz)); l.append(lamp(many(SG, q, rz), (1., .74, .40), .30)); L += q
    # small round lamps under every balcony
    dl = [(s * (edge(y) + 2.4), y, z - .475) for s in (-1, 1) for z in BAL for y in np.arange(5.2, 104, 5.2)]; o.append(many(lathe([(.17, .0), (.17, -.03), (.13, -.045), (.12, -.02)][::-1], 'brass', 20), dl)); l.append(lamp(many(turn(lathe([(.12, .02), (.08, .04), (.004, .05)], 'emit', 16), rx=np.pi), dl), (1., .78, .46), .42)); L += dl; return o, l, L
def roof():
    """black glass in riveted iron"""
    o = []; th = np.linspace(0, np.pi, 97); arc = lambda k, y: np.stack([np.cos(th) * (HX * k), np.full_like(th, y), SPR + np.sin(th) * (RISE * k)], 1); Y = ys(0, LY, .8); T, V = np.meshgrid(Y, th, indexing='ij'); P = np.stack([np.cos(V) * (HX + .10), T, SPR + np.sin(V) * (RISE + .10)], -1); o.append(surf(P, 'glassdark', U=np.stack([T.ravel(), (V * 26).ravel()], 1), flip=True))
    if ((o[0]['N'] * (np.array([0, 52, SPR]) - o[0]['P'])).sum(1) < 0).mean() > .5: o[0]['N'] *= -1; o[0]['F'] = o[0]['F'][:, ::-1]
    def beam(k0, k1, y, w, m='paint'):                                                         # a bow of flat iron
        a, b = arc(k0, y - w), arc(k0, y + w); c, d = arc(k1, y - w), arc(k1, y + w); S = np.stack([c, a, b, d], 1); q = []
        for i in range(3): f = surf(S[:, i:i + 2], m); mid = f['P'].reshape(-1, 3); 
        for i in range(3):
            f = surf(S[:, i:i + 2], m); want = [np.array([0, -1., 0]), None, np.array([0, 1., 0])][i]; want = np.tile(want, (len(f['P']), 1)) if want is not None else np.array([0, y, SPR]) - f['P']
            if (f['N'] * want).sum() < 0: f = {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}
            q.append(f)
        return q
    R = np.arange(0, LY + .1, RIB)
    for y in R: o += beam(.965, 1., y, .20); o += beam(.930, .966, y, .07); o += beam(.922, .934, y, .22)
    for y in np.arange(RIB / 4, LY, RIB / 4):
        if min(abs(R - y)) > .2: o += beam(.988, 1., y, .025)
    for a in np.linspace(0, np.pi, 15)[1:-1]:
        c = np.array([np.cos(a) * HX * .985, 0, SPR + np.sin(a) * RISE * .985]); w = .13 if abs(a % (np.pi / 7) - 0) < .01 or abs(a - np.pi / 2) < .01 else .05; b = rbox((-w, 0, -w * .9), (w, LY, w * .9), 'paint', .012, .9, 1); o.append(turn(b, c, ry=np.pi / 2 - a))
    rv = []; b = lathe([(.030, 0), (.026, .014), (.012, .022), (.002, .023)], 'paint', 7); base = []
    for a in np.linspace(.04, np.pi - .04, 150):
        for sd in (-.16, .16): base.append((a, sd))
    ring = [turn(b, (np.cos(a) * HX * .922, sd, SPR + np.sin(a) * RISE * .922), ry=-(np.pi / 2 + a) + 0) for a, sd in base]; ring = join(ring); o += [turn(ring, (0, y, 0)) for y in R[1:-1]]; return o
def ends():
    """the two end walls, half an ellipse on top"""
    o, l = [], []; X = np.linspace(-HX, HX, 111)
    for y, s in ((0., 1), (LY, -1)):
        t = np.linspace(0, 1, 90); z = lambda x: vault(x); P = np.stack([np.repeat(X[:, None], 90, 1), np.full((111, 90), y), DECK + (z(X)[:, None] - DECK) * t[None]], -1); w = surf(P, 'walnut', flip=s > 0)
        if w['N'][:, 1].mean() * s < 0: w = {**w, 'N': -w['N'], 'F': w['F'][:, ::-1]}
        hi = w['P'][:, 2] > 21.95; w['M'] = np.where(hi, MID['paint'], w['M']).astype(np.uint8); c = w['P'][w['F']].mean(1); hole = (abs(c[:, 0]) < 1.75) & (c[:, 2] < 7.35) & (c[:, 2] > 3.9) if s < 0 else np.zeros(len(c), bool); w['F'] = w['F'][~hole]; o.append(w)
        for zz in ([4.] if s < 0 else []) + BAL[1:] + [22.]: o.append(rbox((-HX, min(y, y + s * .16), zz - .5), (HX, max(y, y + s * .16), zz + .02), 'cream', .03, .5, 2)); o.append(rbox((-HX, min(y + s * .16, y + s * .19), zz - .30), (HX, max(y + s * .16, y + s * .19), zz - .24), 'brass', .01, .6, 1))
        for x in np.arange(-19.5, 20, 3.9):
            if s < 0 and abs(x) < 2: continue
            o.append(rbox((x - .28, min(y, y + s * .22), DECK if s > 0 else 4), (x + .28, max(y, y + s * .22), 22), 'cream', .04, .5, 2))
    # brass sun rays over the great door
    for k in range(25): a = np.pi * (k + .5) / 25; o.append(turn(rbox((2.9, -.10, -.045), (6.2 + 1.5 * (k % 2), 0, .045), 'brass', .012, .5, 1), (0, LY - .02, 12.2), ry=-a))
    # an arched mirror wall behind the bar, forward
    for k in range(-3, 4): x = k * 3.9; o += [plane((x + 1.45, .24, 1.6), (-2.9, 0, 0), (0, 0, 2.0), 'mirror', .5) if 0 else plane((x - 1.45, .24, 1.6), (0, 0, 2.0), (2.9, 0, 0), 'mirror', .5)]
    o.append(rbox((-13, 2.2, DECK), (13, 2.9, 1.38), 'walnut', .03, .4, 2)); o.append(rbox((-13.2, 2.05, 1.38), (13.2, 3.05, 1.46), 'porcelain', .02, .4, 2)); o.append(tube([(-13, 3.12, .55), (13, 3.12, .55)], .03, 'brass', 10)); st = [lathe([(.20, 0), (.20, .03), (.03, .05), (.03, .70), (.19, .72), (.20, .78), (.17, .82), (.004, .83)], 'brass', 20, crease=40)]; o.append(many(join(st), [(x, 3.8, DECK) for x in np.arange(-12, 12.5, 1.6)]))
    bt = lathe([(.036, 0), (.038, .16), (.015, .23), (.014, .30), (.004, .30)], 'glassdark', 12); q = [(x + g.uniform(-.03, .03), .42, z) for z in (1.62, 2.1, 2.58) for x in np.arange(-12.6, 12.7, .17) if g.random() < .8]; o.append(many(bt, q, None, g.uniform(.8, 1.15, len(q)))); o += [rbox((-12.9, .24, z - .03), (12.9, .56, z), 'walnut', .005, .6, 1) for z in (1.62, 2.1, 2.58)]; return o, l
def stairs():
    """the great stair to the after doors: 22 steps, twelve metres wide"""
    o = []; n = 22; y0, y1 = 86., 94.; r, t = (4 - DECK) / n, (y1 - y0) / n; w = 6.
    for i in range(n): y, z = y0 + i * t, DECK + i * r; o.append(rbox((-w, y - .03, z), (w, y + t + .02, z + r), 'porcelain', .018, .4, 2, skip='-z')); o.append(rbox((-1.9, y - .042, z + .0), (1.9, y + t, z + r + .012), 'carpet', .015, .3, 2, skip='-z')); o.append(tube([(-1.95, y + t - .02, z + r + .025), (1.95, y + t - .02, z + r + .025)], .011, 'brass', 6))
    for s in (-1, 1):
        P = [(s * (w + .2), y0 - .5, DECK + .95), (s * (w + .2), y0, DECK + 1.05), (s * (w + .2), y1, 5.05), (s * (w + .2), y1 + .6, 5.1)]; o.append(tube(bend(P, 6, .6), .045, 'brass', 12)); q = [(s * (w + .2), y0 + (k + .5) * t / 2 * 1., DECK + (k * .5 + .25) * r) for k in range(2 * n)]; o.append(many(lathe([(.014, 0), (.014, .4), (.026, .52), (.014, .64), (.014, 1.03)], 'brass', 6, crease=180), q)); x0, x1 = sorted((s * w, s * (w + .4)))
        # the cheek of the stair
        c = np.array([(y0 - .3, DECK), (y0 - .3, DECK + .16), (y0, DECK + .22), (y1, 4.12), (y1, DECK)]); from_ = []
        Yy = np.linspace(y0 - .3, y1, 40); top = np.interp(Yy, [y0 - .3, y0, y1], [DECK + .16, DECK + .22, 4.12]); tt = np.linspace(0, 1, 14); A = lambda x: np.stack([np.full((40, 14), x), np.repeat(Yy[:, None], 14, 1), DECK + (top[:, None] - DECK) * tt[None]], -1)
        for x, d in ((x0, -1), (x1, 1)): f = surf(A(x), 'paint'); f = f if f['N'][:, 0].mean() * d > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; o.append(f)
        f = surf(np.stack([np.stack([np.full(40, x0), Yy, top], 1), np.stack([np.full(40, x1), Yy, top], 1)], 0), 'porcelain'); f = f if f['N'][:, 2].mean() > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; o.append(f); nw = lathe([(.20, 0), (.20, .1), (.13, .16), (.11, .9), (.16, .98), (.10, 1.06), (.17, 1.22), (.12, 1.38), (.004, 1.44)], 'brass', 24, crease=40); o.append(turn(nw, (s * (w + .2), y0 - .55, DECK)))
    # the landing, joined to the balconies
    o.append(rbox((-EDGE - .8, y1, 3.55), (EDGE + .8, LY, 4.0), 'cream', .04, .4, 2, skip='+z')); o.append(plane((-EDGE - .9, y1, 4.004), (2 * EDGE + 1.8, 0, 0), (0, LY - y1, 0), 'carpet', .3)); f = plane((-EDGE - .8, y1 + .5, DECK), (2 * EDGE + 1.6, 0, 0), (0, 0, 3.3), 'walnut', .4); o.append(f)
    for s in (-1, 1): Xs = np.linspace(s * (w + .5), s * (EDGE - .9), 40); o.append(tube(np.stack([Xs, np.full(40, y1 + .10), np.full(40, 5.1)], 1), .036, 'brass', 10)); o.append(many(lathe([(.0085, .0), (.0085, .30), (.017, .42), (.022, .50), (.017, .58), (.0085, .70), (.0085, 1.0)], 'brass', 6, crease=180), [(x, y1 + .10, 4.08) for x in np.arange(min(Xs), max(Xs), .16)]))
    for x in np.arange(-13.5, 14, 4.5): o.append(turn(lathe([(.30, 0), (.30, .1), (.22, .2), (.2, 2.9), (.3, 3.1), (.3, 3.25)], 'cream', 24, crease=35, step=.4), (x, y1 + .25, DECK)))
    return o
def clino():
    """a great dial that tells how far the ship leans. the needle always hangs"""
    c = (0, LY - .30, 9.6); a = np.linspace(-np.pi * .62, np.pi * .62, 90); o = [turn(lathe([(2.25, 0), (2.25, .05), (2.15, .12), (2.05, .12), (2.0, .05), (.004, .05)], 'paint', 96, crease=30, step=.3), (0, LY - .16, 9.6), rx=np.pi / 2), turn(lathe([(2.28, .0), (2.32, .10), (2.20, .18), (2.12, .12)][::1], 'brass', 96, crease=30), (0, LY - .16, 9.6), rx=np.pi / 2)]
    for d in range(-90, 91, 5): r = np.radians(d); L = .34 if d % 15 == 0 else .18; w = .022 if d % 15 == 0 else .011; o.append(turn(rbox((-w, -.012, -1.98), (w, .0, -1.98 + L), 'black' if abs(d) <= 35 else 'hullred', .002, .5, 1), (0, LY - .222, 9.6), ry=-r))
    nd = [rbox((-.035, -.02, -1.72), (.035, .02, .30), 'black', .012, .3, 1), turn(lathe([(.16, -.03), (.16, .03), (.06, .06), (.004, .07)], 'brass', 24), rx=np.pi / 2), turn(lathe([(.17, -.025), (.17, .025)], 'black', 24), (0, 0, -1.45), rx=np.pi / 2), turn(lathe([(.17, .025), (.004, .026)], 'brass', 24), (0, 0, -1.45), rx=np.pi / 2)]
    return o, nd, c
def greatdoor():
    o = [];
    for a, b in (((-2.15, LY - .28, 4), (-1.7, LY + .3, 7.7)), ((1.7, LY - .28, 4), (2.15, LY + .3, 7.7)), ((-2.15, LY - .28, 7.3), (2.15, LY + .3, 7.75))): o.append(rbox(a, b, 'cream', .04, .4, 2))
    leaf = []
    for s in (-1, 1): x0, x1 = sorted((0., s * 1.7)); L = [rbox((x0 + .01, LY + .02, 4.02), (x1 - .01, LY + .09, 7.29), 'walnut', .02, .35, 2), tube([(s * .16, LY - .06, 4.9), (s * .16, LY - .06, 5.9)], .022, 'brass', 10), *[turn(lathe([(.02, 0), (.02, .09)], 'brass', 8), (s * .16, LY - .05, z), rx=-np.pi / 2) for z in (4.95, 5.85)], turn(lathe([(.36, 0), (.36, .03), (.40, .04), (.46, .02), (.46, 0)][::-1], 'brass', 40), (s * .85, LY + .02, 6.1), rx=np.pi / 2), turn(lathe([(.36, .012), (.004, .012)], 'glassdark', 32), (s * .85, LY + .02, 6.1), rx=np.pi / 2)]; leaf.append(join(L))
    return o, leaf
