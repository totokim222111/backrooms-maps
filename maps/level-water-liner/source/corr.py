"""the corridors, one cabin, the doors with round windows"""
from kit import *; from dim import *; from atrium import door, ys
g = np.random.default_rng(8); HR = .26
def leaf(back=True):
    """a steel door with a real hole for its round window. x across (-.44 .. .44), y -.05 .. .0 (front looks to -y), z 0 .. 2.05"""
    o = []; zc = 1.52; h = .34
    for y, s in ((-.055, -1), (.0, 1)):
        th = np.linspace(0, 2 * np.pi, 65); c, q = np.cos(th), np.sin(th); k = h / np.maximum(abs(c), abs(q)); t = np.linspace(0, 1, 4)[:, None]; r = HR * (1 - t) + k[None] * t; P = np.stack([r * c, np.full_like(r, y), zc + r * q], -1); f = [surf(P, 'cream')]
        for a, b in (((-.44, .02), (.44, zc - h)), ((-.44, zc + h), (.44, 2.06)), ((-.44, zc - h), (-h, zc + h)), ((h, zc - h), (.44, zc + h))): f.append(plane((a[0], y, a[1]), (b[0] - a[0], 0, 0), (0, 0, b[1] - a[1]), 'cream', .2))
        f = join(f); w = (f['N'][:, 1] * s < 0)[f['F'][:, 0]]; f['F'] = np.where(w[:, None], f['F'][:, ::-1], f['F']); f['N'] = np.where((f['N'][:, 1:2] * s < 0), -f['N'], f['N']); o.append(f)
        ring = lathe([(HR - .01, -.012), (HR - .01, .02), (HR + .015, .034), (HR + .055, .034), (HR + .07, .015), (HR + .07, 0)][::-1], 'brass', 48, crease=35); bl = many(lathe([(.012, .03), (.012, .042), (.003, .046)], 'brass', 7), [((HR + .035) * np.cos(a), (HR + .035) * np.sin(a), 0) for a in np.arange(8) * np.pi / 4]); o.append(turn(join(ring, bl), (0, y, zc), rx=np.pi / 2 if s < 0 else -np.pi / 2))
        o += [tube(bend([(.33, y, .98), (.33, y + s * .07, .98), (.19, y + s * .07, .98)], 5, .03), .012, 'brass', 8), rbox((.29, min(y, y + s * .008), .86), (.37, max(y, y + s * .008), 1.10), 'brass', .003, .5, 1), rbox((-.32, min(y, y + s * .01), .16), (.32, max(y, y + s * .01), .92), 'cream', .008, .4, 1)]
    o.append(rbox((-.44, -.0551, .02), (.44, .0001, 2.06), 'cream', .004, .3, 1, skip='-y+y')); return join(o)
def frame(depth, z1=2.09):
    """the lining of an opening through a wall. y from 0 (front) to depth"""
    o = [plane((-.47, 0, 0), (0, depth, 0), (0, 0, z1), 'cream', .15), plane((.47, depth, 0), (0, -depth, 0), (0, 0, z1), 'cream', .15), plane((-.47, 0, z1), (0, depth, 0), (.94, 0, 0), 'cream', .15), plane((-.47, 0, .003), (.94, 0, 0), (0, depth, 0), 'brass', .15)]
    for y, s in ((0, -1), (depth, 1)):
        y0, y1 = sorted((y, y + s * .06)); o += [rbox((-.60, y0, 0), (-.47, y1, z1 + .12), 'walnut', .02, .35, 2), rbox((.47, y0, 0), (.60, y1, z1 + .12), 'walnut', .02, .35, 2), rbox((-.60, y0, z1), (.60, y1, z1 + .12), 'walnut', .02, .35, 2)]
    return join(o)
def corr(L, holes=(), doorsL=(), doorsR=(), st=.16):
    """a passage 2.2 wide along y, from 0 to L; left wall at x = 0, right wall at x = 2.2; floor z = 0. holes: (side, y0, y1, top)"""
    W, H = CX1 - CX0, CH; hy = [q for h in holes for q in h[1:3]]; Y = np.unique(np.r_[ys(0, L, st), hy]); o = []; tops = sorted({h[3] for h in holes}); R_ = [0., .95] + [t for t in tops if .95 < t < H] + [H]
    o.append(ext([(W, 0), (0, 0)][::-1], Y, 'carpet', None, st)); w = []
    pr = [('walnut', [(0, .95), (0, 0)]), ('cream', [(0, H)] + [(0, t) for t in tops[::-1] if .95 < t < H] + [(0, .95)]), ('cream', [(0, .16), (.022, .14), (.022, 0)]), ('cream', [(0, 1.02), (.03, 1.0), (.03, .93), (0, .91)]), ('cream', [(.07, H), (.07, H - .03), (.02, H - .10), (0, H - .12)])]
    for m, sec in pr: w.append(ext(sec, Y, m, None, st, left=True)); w.append(ext([(W - x, z) for x, z in sec], Y, m, None, st, left=False))
    w = join(w); c = w['P'][w['F']].mean(1); cut = np.zeros(len(c), bool)
    for sd, a, b, t in holes: cut |= (abs(c[:, 0] - (0 if sd < 0 else W)) < .1) & (c[:, 1] > a) & (c[:, 1] < b) & (c[:, 2] < t)
    w['F'] = w['F'][~cut]; o.append(w); o.append(ext([(W, H), (0, H)], Y, 'plaster', None, st, left=True))
    for y in np.arange(1.3, L, 2.6): o.append(rbox((0, y - .06, H - .07), (W, y + .06, H + .01), 'cream', .015, .4, 2, skip='+z'))
    for sd in (0, 1):                                                                       # the rail one holds on to, broken at the openings
        x = .085 if sd == 0 else W - .085; seg = []; a = 0.; hs = sorted([(h[1] - .16, h[2] + .16) for h in holes if (h[0] < 0) == (sd == 0)] + [(y - .72, y + .72) for y in (doorsL if sd == 0 else doorsR)])
        for q, r in hs + [(L, L)]:
            if q - a > .4: o.append(tube(bend([(x + (-.075 if sd == 0 else .075), a + .06, 1.02), (x, a + .06, 1.02), (x, q - .06, 1.02), (x + (-.075 if sd == 0 else .075), q - .06, 1.02)], 5, .05), .021, 'brass', 9)); seg.append((a, q))
            a = max(a, r)
    D = door()
    for ds, sd in ((doorsL, 0), (doorsR, 1)):
        if len(ds): o.append(many(D, [(0 if sd == 0 else W, y, 0) for y in ds], np.pi / 2 if sd == 0 else -np.pi / 2))
    for x, r, m in ((.30, .045, 'cream'), (.42, .028, 'brass'), (1.90, .06, 'cream')): o.append(tube(np.stack([np.full(len(Y[::4]), x), Y[::4], np.full(len(Y[::4]), H - .10 - r)], 1), r, m, 10, caps=False))
    lp = [(W / 2, y, H) for y in np.arange(2.6, L - .8, 3.9)]; o.append(many(turn(lathe([(.17, 0), (.17, .03), (.14, .055), (.13, .05)], 'brass', 28, crease=40), rx=np.pi), lp)); l = many(turn(lathe([(.135, .04), (.12, .085), (.07, .115), (.004, .125)], 'emit', 24), rx=np.pi), lp)
    return join(o), l, lp
def toS(m): return turn(m, (CX0, CY0, CZ))
def toP(m): return turn(m, (-CX1, CY0, CZ))
def toX(m): return turn(m, (-CX1, XY1, CZ), -np.pi / 2)                                    # (x, y) -> (y, -x)
def build():
    O = {}; hw = .47; LS, LP, LX = CY1 - CY0, PY1 - CY0, 2 * CX1; S = lambda y: y - CY0; cabs = [y for y in np.arange(1.7, LS - 1, 3.2)]; yc = S(46.5); cabs = [y for y in cabs if abs(y - yc) > 2.6]
    O['corS'] = (corr(LS, [(-1, S(DOORS) - hw, S(DOORS) + hw, 2.09), (1, yc - hw, yc + hw, 2.09)], [], cabs), toS); O['corP'] = (corr(LP, [(1, S(y) - hw, S(y) + hw, 2.09) for y in HATCH], [y for y in np.arange(1.7, LP - 1, 3.2)], []), toP)
    dx = [6.2 + 3.7 * k for k in range(11)]; O['corX'] = (corr(LX, [(-1, 0, 2.2, 2.5), (-1, LX - 2.2, LX, 2.5)], [], dx), toX); R_ = {}
    for n, ((m, l, lp), T) in O.items(): R_[n] = (T(m), T(l), [T(dict(P=np.array([p], float), N=np.zeros((1, 3))))['P'][0] for p in lp])
    # end walls, with a closed door each
    W = CX1 - CX0; e = [plane((CX1, CY1, CZ), (-W, 0, 0), (0, 0, CH), 'walnut', .2), turn(door(), (CX0 + 1.1, CY1, CZ)), plane((-CX0, PY1, CZ), (-W, 0, 0), (0, 0, CH), 'walnut', .2), turn(door(), (-CX0 - 1.1, PY1, CZ))]
    for i in (0, 2): e[i] = e[i] if e[i]['N'][0, 1] < 0 else {**e[i], 'N': -e[i]['N'], 'F': e[i]['F'][:, ::-1]}
    YM = (XY0 + XY1) / 2; e += [plane((-CX1, XY0, CZ), (0, XY1 - XY0, 0), (0, 0, CH), 'walnut', .2), turn(door(), (-CX1, YM, CZ), np.pi / 2), plane((CX1, XY1, CZ), (0, XY0 - XY1, 0), (0, 0, CH), 'walnut', .2), turn(door(), (CX1, YM, CZ), -np.pi / 2)]                    # and the ends of the cross passage
    R_['ends'] = join(e); wx = CX0 - HX; R_['jambS'] = turn(frame(wx), (HX, DOORS, CZ), -np.pi / 2 + np.pi / 2 * 0) if 0 else turn(frame(wx), (HX, DOORS, CZ), -np.pi / 2); R_['jambP'] = join([turn(frame(wx), (-HX, y, CZ), np.pi / 2) for y in HATCH]); return R_
def cabin():
    """one cabin that stands open. its window looks at a yellow wall that goes by"""
    a, b = CAB, []; x0, x1, y0, y1, z0, z1 = (a[k] for k in 'x0 x1 y0 y1 z0 z1'.split()); st = .16
    b.append(plane((x0, y0, z0), (x1 - x0, 0, 0), (0, y1 - y0, 0), 'carpet', st)); b.append(plane((x0, y0, z1), (0, y1 - y0, 0), (x1 - x0, 0, 0), 'plaster', st)); b.append(plane((x0, y0, z0), (0, 0, z1 - z0), (x1 - x0, 0, 0), 'cream', st)); b.append(plane((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 'cream', st))
    yc = 46.5; h = .47                                                                      # the wall towards the corridor, with its opening
    for p, q in ((y0, yc - h), (yc + h, y1)): b.append(plane((x0, p, z0), (0, q - p, 0), (0, 0, z1 - z0), 'walnut', st))
    b.append(plane((x0, yc - h, z0 + 2.09), (0, 2 * h, 0), (0, 0, z1 - z0 - 2.09), 'walnut', st)); b.append(turn(frame(x0 - CX1), (CX1, yc, CZ), -np.pi / 2)); wy, wz, r0 = 46.9, 5.55, .34                     # the ship's side with its window
    th = np.linspace(0, 2 * np.pi, 65); c, s = np.cos(th), np.sin(th); hh = .5; k = hh / np.maximum(abs(c), abs(s)); t = np.linspace(0, 1, 4)[:, None]; r = r0 * (1 - t) + k[None] * t; f = surf(np.stack([np.full_like(r, x1), wy + r * c, wz + r * s], -1), 'cream'); f = f if f['N'][:, 0].mean() < 0 else {**f, 'N': -f['N'], 'F': f['F'][:, ::-1]}; b.append(f)
    for (p, q), (u, v) in (((y0, z0), (y1, wz - hh)), ((y0, wz + hh), (y1, z1)), ((y0, wz - hh), (wy - hh, wz + hh)), ((wy + hh, wz - hh), (y1, wz + hh))): b.append(plane((x1, p, q), (0, 0, v - q), (0, u - p, 0), 'cream', st))
    b.append(turn(lathe([(r0 - .02, -.22), (r0 - .02, .03), (r0 + .02, .05), (r0 + .08, .05), (r0 + .10, .02), (r0 + .10, 0)][::-1], 'brass', 48, crease=35), (x1, wy, wz), 0, 0, -np.pi / 2))
    # a bunk, a desk, a chair, a mirror
    b += [rbox((x0 + .9, y0 + .02, z0), (x1 - .25, y0 + .98, z0 + .42), 'walnut', .02, .3, 2), rbox((x0 + .95, y0 + .06, z0 + .40), (x1 - .3, y0 + .95, z0 + .60), 'cloth', .07, .12, 4, (.92, .90, .84, .2)), rbox((x0 + 1.45, y0 + .04, z0 + .585), (x1 - .28, y0 + 1.0, z0 + .64), 'cloth', .025, .1, 3, (.42, .10, .10, .3)), turn(rbox((-.22, -.34, -.07), (.22, .34, .07), 'cloth', .065, .08, 4, (.95, .93, .88, .2)), (x0 + 1.18, y0 + .5, z0 + .67), .06, 0, -.12), rbox((x0 + .84, y0 + .02, z0), (x0 + .92, y0 + 1.0, z0 + 1.0), 'walnut', .02, .3, 2), rbox((x1 - .27, y0 + .02, z0), (x1 - .2, y0 + 1.0, z0 + .85), 'walnut', .02, .3, 2)]
    b += [rbox((x1 - .62, 47.75, z0 + .70), (x1 - .02, y1 - .05, z0 + .74), 'walnut', .012, .3, 2), rbox((x1 - .60, 47.78, z0), (x1 - .04, 47.84, z0 + .7), 'walnut', .01, .3, 1), rbox((x1 - .60, y1 - .12, z0), (x1 - .04, y1 - .06, z0 + .7), 'walnut', .01, .3, 1)]
    lampb = [lathe([(.09, 0), (.09, .02), (.02, .05), (.016, .28), (.03, .30)], 'brass', 20, crease=40)]; b.append(turn(join(lampb), (x1 - .22, 48.5, z0 + .74))); shade_ = turn(lathe([(.16, .20), (.10, .42)], 'emit', 28), (x1 - .22, 48.5, z0 + .74)); lf = turn(leaf(), (x0 + .02, 46.5 + .47, z0), 0); lf = turn(leaf(), (x0 + .45, yc + .52, z0), 0)
    b.append(lf); return join(b), lamp(shade_, (1., .72, .36), .30), (x1 - .22, 48.5, z0 + 1.05)
def outwall():
    """what goes by outside: a wall of an old office corridor, 30 m, repeating"""
    o = [plane((31.2, -15, 0), (0, 0, 11), (0, 30, 0), 'wallpaper', .5)]; o[0] = o[0] if o[0]['N'][0, 0] < 0 else {**o[0], 'N': -o[0]['N'], 'F': o[0]['F'][:, ::-1]}
    for y in (-10, 0, 10): o += [rbox((31.02, y - .6, 3.2), (31.2, y - .48, 6.3), 'walnut', .02, .6, 1), rbox((31.02, y + .48, 3.2), (31.2, y + .6, 6.3), 'walnut', .02, .6, 1), rbox((31.02, y - .6, 6.2), (31.2, y + .6, 6.35), 'walnut', .02, .6, 1), rbox((31.1, y - .48, 3.2), (31.18, y + .48, 6.2), 'black', .01, .8, 1)]
    o.append(rbox((31.1, -15, 3.0), (31.2, 15, 3.2), 'cream', .02, 1., 1)); return join(o)
