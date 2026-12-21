"""the lounge behind the great doors, the round terrace at the stern, and what is needed only in the second ship"""
from kit import *; from dim import *; from atrium import ys
LG = dict(x=12., y0=LY + .3, y1=122., z0=4., z1=8.0); TY1 = 136.; TX = 13.4
g = np.random.default_rng(31)
def chair():
    """a deep club chair, looks to +y"""
    m = lambda a, b, r=.06, c=(.52, .16, .12, .3): rbox(a, b, 'cloth', r, .12, 4, c)
    return join([m((-.42, -.40, .12), (.42, .42, .42)), m((-.33, -.26, .40), (.33, .44, .54), .07), turn(m((-.44, -.12, 0), (.44, .12, .62), .10), (0, -.36, .34), rx=.16), m((-.50, -.42, .10), (-.32, .42, .64), .08), m((.32, -.42, .10), (.50, .42, .64), .08), *[turn(lathe([(.03, 0), (.022, .12)], 'brass', 10), (x, y, 0)) for x in (-.38, .38) for y in (-.34, .36)]])
def lounge():
    a = LG; X, A, B, z0, z1 = a['x'], a['y0'], a['y1'], a['z0'], a['z1']; o, l = [], []; st = .24; Y = ys(A, B, st)
    o.append(plane((-X, A, z0), (2 * X, 0, 0), (0, B - A, 0), 'carpet', st)); o.append(plane((-X, A, z1), (0, B - A, 0), (2 * X, 0, 0), 'plaster', st))
    side = ext([(X, z0), (X, z0 + 1.1), (X, z1)], Y, 'walnut', None, st); trim = [ext([(X - .04, z0), (X - .04, z0 + .16), (X, z0 + .18)], Y, 'cream', None, st), ext([(X, z0 + 1.1), (X - .035, z0 + 1.11), (X - .035, z0 + 1.17), (X, z0 + 1.18)], Y, 'brass', None, st), ext([(X, z1 - .26), (X - .06, z1 - .2), (X - .14, z1 - .05), (X - .14, z1)], Y, 'cream', None, st), *[rbox((X - .14, y - .16, z0), (X, y + .16, z1), 'cream', .02, .4, 2) for y in np.arange(A + 1.6, B, 3.2)]]; s = join([side] + trim); o += [s, mirror(s)]
    f = [plane((x0, A, za), (0, 0, zb - za), (x1 - x0, 0, 0), 'walnut', st) for x0, x1, za, zb in ((-X, -1.72, z0, z1), (1.72, X, z0, z1), (-1.72, 1.72, 7.32, z1))]; o += [q if q['N'][0, 1] > 0 else {**q, 'N': -q['N'], 'F': q['F'][:, ::-1]} for q in f]
    for y in np.arange(A + 1.6, B, 3.2): o.append(rbox((-X, y - .16, z1 - .30), (X, y + .16, z1 + .01), 'cream', .025, .4, 2, skip='+z'))
    pn = [(x, y) for y in np.arange(A + 3.2, B, 3.2) for x in (-8, -4, 0, 4, 8)]
    for x, y in pn: o.append(rbox((x - .66, y - .36, z1 - .06), (x + .66, y + .36, z1 + .01), 'cream', .01, .4, 1, skip='+z')); l.append(lamp(plane((x - .6, y - .3, z1 - .065), (0, .6, 0), (1.2, 0, 0), 'emit', .3), (1., .93, .70), .80))
    # the window wall to the stern: seven bays, the middle one a pair of open doors
    for x in np.linspace(-X, X, 9):
        q = rbox((x - .09, B - .10, z0), (x + .09, B + .12, z1), 'paint', .02, .3, 2)
        if abs(x) < .1: q = {**q, 'P': np.stack([q['P'][:, 0], q['P'][:, 1], z1 - (z1 - q['P'][:, 2]) * (z1 - z0 - 2.46) / (z1 - z0)], 1)}                   # over the open doors only a short one
        o.append(q)
    o += [rbox((-X, B - .12, z1 - .5), (X, B + .14, z1), 'paint', .02, .3, 2), rbox((-X, B - .08, z0 + 2.45), (X, B + .10, z0 + 2.55), 'paint', .015, .3, 2)]
    for a_, b_ in ((-X, -1.5), (1.5, X)): o += [rbox((a_, B - .08, z0), (b_, B + .10, z0 + .55), 'paint', .015, .3, 2), rbox((a_, B - .16, z0 + .55), (b_, B + .12, z0 + .60), 'brass', .01, .3, 1)]
    gl = [plane((a_, B, z0 + .6), (b_ - a_, 0, 0), (0, 0, 1.9), 'glassdark', .5) for a_, b_ in zip(np.linspace(-X, X, 9)[:-1], np.linspace(-X, X, 9)[1:]) if abs(a_ + b_) > 3.1] + [plane((-X, B, z0 + 2.55), (2 * X, 0, 0), (0, 0, .95), 'glassdark', .6)]
    for s in (-1, 1): o.append(rbox((s * 1.5 - .05, B - .10, z0), (s * 1.5 + .05, B + .12, z0 + 2.5), 'brass', .015, .3, 2))
    C = join(chair()) if 0 else chair(); ps = []; tb = lathe([(.28, 0), (.28, .02), (.04, .05), (.035, .44), (.40, .46), (.42, .48), (.40, .50), (.004, .50)], 'brass', 36, crease=30)
    for x, y in ((-7.4, 109.5), (7.2, 110.2), (-7.0, 116.2), (7.5, 117.0)):
        o.append(turn(tb, (x, y, z0)))
        for k in range(4): f = k * np.pi / 2 + g.uniform(-.25, .25); d = g.uniform(1.05, 1.3); ps.append((x + d * np.cos(f), y + d * np.sin(f), z0, f + np.pi / 2 + g.uniform(-.2, .2)))
    ps = np.array(ps); o.append(many(C, ps[:, :3], ps[:, 3])); return o, l, gl
def terrace():
    """a half ellipse of teak, a white bulwark with a wooden rail"""
    o = []; B = LG['y1']; b = TY1 - B; th = np.linspace(0, np.pi, 121); r = np.linspace(0, 1, 40); T, Q = np.meshgrid(th, r, indexing='ij'); P = np.stack([np.cos(T) * TX * Q, B + np.sin(T) * b * Q, np.full_like(T, 3.96)], -1); m = surf(P, 'teak'); o.append(m if m['N'][:, 2].mean() > 0 else {**m, 'N': -m['N'], 'F': m['F'][:, ::-1]})
    e = lambda off, z, t=th: np.stack([np.cos(t) * (TX + off), B + np.sin(t) * (b + off), np.full_like(t, z)], 1); tf = np.linspace(-.02, np.pi + .02, 161)
    def band(off0, z0, off1, z1, m, inward): f = surf(np.stack([e(off0, z0, tf), e(off1, z1, tf)], 0), m); d = np.array([0, B, 5.]) - f['P']; s = (f['N'] * d).sum(1).mean() * (1 if inward else -1); return f if s > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}
    for z0, z1 in ((3.9, 4.25), (4.25, 4.6)): o += [band(-.02, z0, -.02, z1, 'paint', 1), band(.10, z0, .10, z1, 'paint', 0)]
    o += [tube(e(.04, 5.12, tf), .055, 'teak', 14), tube(e(.04, 4.94, tf), .014, 'brass', 7), tube(e(.04, 4.78, tf), .014, 'brass', 7), tube(e(.04, 4.61, tf), .05, 'paint', 10)]
    for t in np.linspace(0, np.pi, 29): c = e(.04, 4.6, np.array([t]))[0]; o.append(turn(lathe([(.03, 0), (.022, .06), (.022, .44), (.03, .50)], 'paint', 10), c))
    # the ship's side below, going down to the carpet
    for z0, z1, k0, k1 in ((3.9, 1.2, .10, .16), (1.2, -2.5, .16, -.3), (-2.5, -6.5, -.3, -1.8), (-6.5, -12, -1.8, -4.6)): o.append(band(k0, z0, k1, z1, 'paint' if z0 > 0 else 'hullblack', 0))
    # house front beside the windows, and a roof edge over the windows
    for s in (-1, 1): x0, x1 = sorted((s * LG['x'], s * 24.)); o.append(rbox((x0, B - .05, -4), (x1, B + .06, 11.), 'paint', .03, .5, 2))
    o.append(rbox((-24, B - .3, 8.), (24, B + 2.6, 8.22), 'paint', .05, .4, 2)); o.append(rbox((-24, B - .1, 8.2), (24, B + .1, 14.), 'paint', .05, .6, 2)); l = []
    for x in (-9, -3, 3, 9): o.append(turn(lathe([(.14, 0), (.14, .05), (.10, .07)], 'brass', 20), (x, B + 1.5, 8.0), rx=np.pi)); l.append(lamp(turn(lathe([(.10, .05), (.08, .10), (.004, .13)], 'emit', 18), (x, B + 1.5, 8.0), rx=np.pi), (1., .75, .42), .9))
    for s in (-1, 1): o += [turn(lathe([(.17, 0), (.20, .03), (.17, .06), (.16, .34), (.24, .40), (.25, .46), (.20, .50), (.004, .51)], 'hullblack', 28, crease=40), (s * 7.6, B + 9.4, 3.96)), turn(lathe([(.17, 0), (.20, .03), (.17, .06), (.16, .34), (.24, .40), (.25, .46), (.20, .50), (.004, .51)], 'hullblack', 28, crease=40), (s * 7.1, B + 10.1, 3.96))]
    return o, l
def troffers():
    """rows of office lamps hung under the glass of the second ship"""
    o, l = [], []; P = []
    for i, x in enumerate(np.arange(-15.6, 16, 5.2)):
        for j, y in enumerate(np.arange(4.2, 102, 6.5)): P.append((x, y, 21.4 + .0 * i))
    bx = join([rbox((-.42, -1.3, 0), (.42, 1.3, .10), 'ceil', .02, .4, 2, skip='-z'), *[rbox((a, -1.3, -.03), (a + .04, 1.3, .02), 'ceil', .005, .4, 1) for a in (-.42, .38)], *[rbox((-.42, b, -.03), (.42, b + .04, .02), 'ceil', .005, .4, 1) for b in (-1.3, 1.26)], *[tube([(sx * .36, sy, .10), (sx * .36, sy, 3.2)], .006, 'steel', 4, caps=False) for sx in (-1, 1) for sy in (-1.1, 1.1)]]); o.append(many(bx, P)); l.append(lamp(many(plane((-.38, -1.26, .0), (0, 2.52, 0), (.76, 0, 0), 'emit', .4), P), (1., .94, .70), 1.)); l.append(lamp(many(plane((-.30, -1.2, .102), (.60, 0, 0), (0, 2.4, 0), 'emit', .4), P), (1., .90, .60), .16)); return o, l, P
def exterior():
    """the ship from outside, for the dark water and for the carpet. same axes. a hole is left where the glass roof stands"""
    o, l = [], []; Y = np.unique(np.r_[np.linspace(-92, 160, 127), 0, LY]); half = lambda y: 29. * np.clip(1 - np.clip((-(y) - 20) / 72, 0, 1) ** 2.2, 0, 1) * np.sqrt(np.clip((160 - y) / 34, 0, 1).clip(.0, 1))
    t = np.linspace(0, 1, 34); T, V = np.meshgrid(Y, t, indexing='ij'); z = 14 - V * 38; fl = 1 - .10 * (V * 1.0) ** 1.5 - .75 * np.clip((V - .72) / .28, 0, 1) ** 2.2; rake = np.clip((-T - 40) / 52, 0, 1) * V * 16; x = half(T + rake * 0 - 0) * fl
    for s in (-1, 1): f = surf(np.stack([s * x, T + np.where(T < -40, rake * .8, 0), z], -1), 'hullblack'); f = f if (f['N'][:, 0] * s).mean() > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; h = f['P'][:, 2] < -15.5; f['M'] = np.where(h, MID['hullred'], f['M']).astype(np.uint8); o.append(f)
    X = lambda z, y, k=1.: half(np.asarray(y, float)) * k
    def deck(z, k, y0, y1, hole=False):                                                       # planks, with the vault cut out
        yy = Y[(Y >= y0) & (Y <= y1)]; u = np.linspace(-1, 1, 41); A, U_ = np.meshgrid(yy, u, indexing='ij'); xx = X(z, A, k) * U_; f = surf(np.stack([xx, A, np.full_like(xx, z)], -1), 'teak'); f = f if f['N'][:, 2].mean() > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}
        if hole: c = f['P'][f['F']].mean(1); f['F'] = f['F'][~((abs(c[:, 0]) < HX) & (c[:, 1] > 0) & (c[:, 1] < LY))]
        return f
    o.append(deck(14., 1., -90, 158, True))
    # the white house: three decks of cabins with lit windows, open walks between
    for z0, z1, k, y0, y1 in ((14, 17.4, .93, -34, 138), (17.4, 20.6, .90, -28, 132), (20.6, 22.4, .87, -20, 126)):
        yy = np.linspace(y0, y1, 130)
        for s in (-1, 1): f = surf(np.stack([np.stack([s * np.maximum(X(0, yy, k), 0), yy, np.full_like(yy, z)], 1) for z in (z0, (z0 + z1) / 2, z1)], 0), 'paint'); f = f if (f['N'][:, 0] * s).mean() > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; o.append(f); rr = np.stack([s * X(0, yy, k + .035), yy, np.full_like(yy, z1 + .02)], 1); o += [tube(rr + [0, 0, h], .04, 'paint', 5, caps=False) for h in (.4, .75, 1.1)]; o.append(many(lathe([(.03, 0), (.03, 1.1)], 'paint', 5), rr[::2]))
        o.append(deck(z1, k + .04, y0 - 2, y1 + 2, True))
        for yq in (y0, y1): w = float(X(0, yq, k)); f = plane((-w, yq, z0), (2 * w, 0, 0), (0, 0, z1 - z0), 'paint', 1.); f = f if f['N'][0, 1] * (1 if yq == y1 else -1) > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; o.append(f)
        if z1 < 22:
            wy = np.arange(y0 + 2, y1 - 1, 2.4)
            for s in (-1, 1): l.append(join([lamp(turn(rbox((-.45, -.03, -.5), (.45, .03, .5), 'emit', .02, .9, 1), (s * (float(X(0, y, k)) + .03), y, z0 + 1.75), np.pi / 2), (1., .78, .40), .85 if g.random() < .8 else .08) for y in wy]))
    # portholes along the black side, five rows
    ph = turn(lathe([(.30, .0), (.004, .03)], 'emit', 14), ry=np.pi / 2); rg = turn(lathe([(.30, 0), (.32, .05), (.40, .05), (.42, 0)][::-1], 'brass', 16), ry=np.pi / 2)
    for z in (11.6, 8.4, 5.2, 2.0, -1.2):
        v = (14 - z) / 38; k = 1 - .10 * v ** 1.5; y = np.arange(-62, 146, 2.6); xx = half(y) * k
        for s in (-1, 1): q = np.stack([s * (xx + .02), y, np.full_like(y, z)], 1); rz = np.full(len(y), 0. if s > 0 else np.pi) + s * np.arctan(np.gradient(xx, y)) * -1.; o.append(many(rg, q, rz)); on = g.random(len(y)) < .72; l.append(lamp(many(ph, q[on], rz[on]), (1., .76, .36), .9)); o.append(many({**ph, 'M': np.full(len(ph['P']), MID['glassdark'], np.uint8)}, q[~on], rz[~on]))
    # funnels, a mast, boats
    for y in (-14., -40., 128.):
        if y > 100: continue
        a = np.linspace(0, 2 * np.pi, 49); sec = [(22.4, 1.), (38, 1.), (38.01, 1.015), (44, 1.015), (44.01, 1.05), (44.6, 1.05), (44.61, .93), (40, .93)]; S_ = np.stack([np.stack([3.6 * k * np.cos(a), y + (zz - 22) * .16 + 5.0 * k * np.sin(a), np.full(49, zz)], 1) for zz, k in sec], 0); f = surf(S_, 'hullred'); f = f if (f['N'][:, 0] * f['P'][:, 0]).mean() > 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; f['M'] = np.where(f['P'][:, 2] > 37.9, MID['hullblack'], f['M']).astype(np.uint8); o.append(f); o.append(tube([(3.7, y + 2, 23), (3.7, y + 5, 43)], .16, 'brass', 8)); o.append(tube([(-3.7, y + 2, 23), (-3.7, y + 5, 43)], .16, 'brass', 8))
    o.append(tube(np.stack([np.zeros(20), np.full(20, -66.), np.linspace(14, 52, 20)], 1), np.linspace(.42, .12, 20), 'paint', 12)); o += [tube([(sx * .1, -66, 50), (sx * 17, yy, 15)], .035, 'steel', 4, caps=False) for sx in (-1, 1) for yy in (-52, -58)]; o.append(tube([(0, -66, 50), (0, -16, 45)], .035, 'steel', 4, caps=False))
    n = 26; u = np.linspace(-1, 1, n); a = np.linspace(-np.pi / 2, np.pi / 2, 15); w = 1.25 * np.sqrt(1 - .96 * u ** 2); hl = surf(np.stack([w[:, None] * np.sin(a)[None], np.repeat(u[:, None] * 4.4, 15, 1), -1.15 * np.sqrt(1 - .75 * u[:, None] ** 2) * np.cos(a)[None] + .25 * u[:, None] ** 4], -1), 'paint'); hl = hl if (hl['N'][:, 2]).mean() < 0 else {**hl, 'N': -hl['N'], 'F': hl['F'][:, ::-1]}; cv = surf(np.stack([w[:, None] * np.sin(a)[None], np.repeat(u[:, None] * 4.4, 15, 1), .55 * np.sqrt(1 - .9 * u[:, None] ** 2) * np.cos(a)[None] + .25 * u[:, None] ** 4], -1), 'cloth', (.93, .90, .80, 0)); cv = cv if cv['N'][:, 2].mean() > 0 else {**cv, 'N': -cv['N'], 'F': cv['F'][:, ::-1]}; bt = join(hl, cv)
    for s in (-1, 1): yb = np.arange(-14, 122, 12.); o.append(many(bt, [(s * (float(X(0, y, .93)) + .4), y, 24.6) for y in yb])); o += [tube(bend([(s * (float(X(0, y, .87)) - .5), y + dy, 22.4), (s * (float(X(0, y, .87)) - .3), y + dy, 26.6), (s * (float(X(0, y, .93)) + .4), y + dy, 27.0)], 6, 1.), .11, 'paint', 7) for y in yb for dy in (-3.4, 3.4)]
    # vents
    for x, y in ((-24, -8), (24, -8), (-15, -26), (15, -26), (-10, 112), (10, 112)): o.append(tube(bend([(x, y, 22.4), (x, y, 25.4), (x, y - 1.6, 25.8)], 8, .9), .55, 'paint', 18))
    return o, l
def roofshell():
    """the outside of the glass vault of the second ship"""
    from atrium import roof; return None
