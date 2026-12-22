"""python h34.py h3|h4    h3: the dark hall of pillars with a drain in the floor.   h4: a cube with a pool on every face"""
import sys; from scene import *; import h2 as K
BLUE = (.10, .30, .62, 0); WET = (.80, .93, .95)
# ------------------------------------------------ h3. x -40..40, y 0..262, water z 0, ceiling 15.5, floor -9
L3, X3, Z3, D3 = 262., 40., 15.5, -9.; PX = (-28.5, -9.5, 9.5, 28.5); PY = np.arange(14, 262, 19.); DR = (0., 156.5); DRR = 2.3
O3, O3s = Q.curve([(6, -52, 14.), (7.5, -44, 12.6), (8.0, -35, 11.0), (6.6, -26, 9.2), (3.6, -18, 7.4), (1.0, -10, 5.6), (.1, -4, 4.2), (0, 1.5, 3.0), (0, 5.0, 2.45)], .25); O3W = float(O3s[np.argmin(abs(O3[:, 1]))])
def h3():
    h = Hall('h3', 4., age=.6, fog=[.0030, 1.1, 7., 900.], key=.085, tone=[1.40, 1.26, -.01]); [h.table.__setitem__(n, ('board', .30, (.84, .85, .835), .070, .020, 1.)) for n in ('tile', 'tileuv')]; h.table['plaster'] = ('fine', 8., (1.02, 1.02, 1.0), .6, 0, .25)
    h.par['water'] = dict(loss=[.115, .0235, .0180], back=[.0015, .0100, .0120], lamp=.45, caus=[2.0, 1., .40, .55], wave=[.8, 1.1, .012, 3.6]); st = .55; G = []
    a = plane((-X3, 0, D3), (0, 0, Z3 - D3), (2 * X3, 0, 0), 'tile', st); a = cut(a, O3, .98); G += [a, plane((-X3, 0, D3), (0, L3, 0), (0, 0, Z3 - D3), 'tile', st), plane((X3, 0, D3), (0, 0, Z3 - D3), (0, L3, 0), 'tile', st), plane((-X3, L3, D3), (2 * X3, 0, 0), (0, 0, Z3 - D3), 'tile', st)]
    f = plane((-X3, 0, D3), (2 * X3, 0, 0), (0, L3, 0), 'tile', st, (*WET, 0)); c = f['P'][f['F']].mean(1); f['F'] = f['F'][np.hypot(c[:, 0] - DR[0], c[:, 1] - DR[1]) > DRR + .4]; G.append(f)
    for m in G[:4]: z = m['P'][:, 2]; m['C'] = np.where((z < 0)[:, None], np.uint8([204, 237, 242, 0]), m['C']).astype(np.uint8)
    e = .02; G += [plane((-X3 + e, 0, -.3), (0, L3, 0), (0, 0, .9), 'tile', st, BLUE), plane((X3 - e, 0, -.3), (0, 0, .9), (0, L3, 0), 'tile', st, BLUE), cut(plane((-X3, e, -.3), (0, 0, .9), (2 * X3, 0, 0), 'tile', st, BLUE), O3, 1.), plane((-X3, L3 - e, -.3), (2 * X3, 0, 0), (0, 0, .9), 'tile', st, BLUE)]
    col = K.column(0, 0, 3.6, D3, Z3, st); z = col['P'][:, 2]; col['C'] = np.where(((z > -.3) & (z < .6))[:, None], np.uint8([26, 76, 158, 0]), np.where((z < 0)[:, None], np.uint8([204, 237, 242, 0]), col['C'])).astype(np.uint8); G += [turn(col, (x, y, 0)) for x in PX for y in PY]; G += [turn(rbox((-2.1, -2.1, D3), (2.1, 2.1, D3 + .5), 'tile', .05, .6, 2, (*BLUE[:3], 0), '-z'), (x, y, 0)) for x in PX for y in PY]
    G.append(plane((-X3, 0, Z3), (0, L3, 0), (2 * X3, 0, 0), 'plaster', st)); G += [rbox((-X3, y - .45, Z3 - 1.3), (X3, y + .45, Z3), 'plaster', .06, .7, 2, (1, 1, 1, 0), '+z') for y in PY]
    # ceiling lamps: two in every bay of the nave, one in the aisles
    TL, TW = 5.6, 1.25
    for i, y in enumerate(PY[:-1] + 9.5):
        for x, on in ((0, 1), (-19, i % 2), (19, (i + 1) % 2)):
            G.append(rbox((x - TL / 2 - .1, y - TW / 2 - .1, Z3 - .30), (x + TL / 2 + .1, y + TW / 2 + .1, Z3), 'steel', .03, 2., 1, (.8, .82, .84, 0), '+z'))
            if on: h.add('troffer', lamp(plane((x - TL / 2, y - TW / 2, Z3 - .31), (0, TW, 0), (TL, 0, 0), 'emit', .6), (.93, .98, 1.), 1.), em=0, k=7.5); h.lamp('g0', 'AREA', (x, y, Z3 - .34), 9.5, (.93, .98, 1.), (TL, TW))
    # round lamps at the feet of the pillars, shining along the floor
    for x in PX:
        for i, y in enumerate(PY):
            s = -np.sign(x); p = np.array([x + s * 1.86, y, D3 + 2.6]); h.lamp('g1', 'SPOT', p + [s * .35, 0, 0], 30., (.60, .95, 1.), aim=(s, 0, .32), r=.4, cone=2.8); h.add('poollamp', turn(turn(lamp(lathe([(.50, 0), (.44, .1), (.004, .15)], 'emit', 28), (.72, .97, 1.), 1.), ry=s * np.pi / 2), p - [s * .06, 0, 0]), em=1, k=24.); h.add('ring', turn(turn(lathe([(.68, 0), (.68, .1), (.54, .18), (.50, .05)], 'steel', 28), ry=s * np.pi / 2), p - [s * .06, 0, 0]))
    [h.add('things', q) for q in (turn(Q.plate(.34, 0), (-9.5, 14 - 1.82, 5.6), -np.pi / 2, s=6.), turn(Q.plate(.34, 1), (X3, 40, 6.), np.pi, s=12.), turn(Q.plate(.34, 0), (-X3, 75, 6.), s=12.), turn(Q.plate(.34, 0), (9.5, 128 - 1.82, 5.6), -np.pi / 2, s=6.))]
    # the drain: a collar in the floor, a shaft below, and the turning water above it
    G.append(turn(lathe([(DRR + .9, 0), (DRR + .9, .10), (DRR + .05, .18), (DRR, .0), (DRR, -46.)], 'tileuv', 56, (.80, .93, .95, 0), step=.5), (*DR, D3))); s = np.linspace(0, 1, 90); zf = -44. * s ** 1.6 * np.sign(s) ; zf = np.r_[np.linspace(0, -9, 60), np.linspace(-9.4, -46, 60)]; rf = np.where(zf > -9, 1.15 + 8.5 * np.exp(zf / .85) + 1.0 * np.exp(zf / 4.), 1.42 + 0 * zf); th = np.linspace(0, 2 * np.pi, 73); A, B = np.meshgrid(th, np.arange(len(zf)), indexing='ij'); P = np.stack([DR[0] + rf[B] * np.cos(A), DR[1] + rf[B] * np.sin(A), zf[B] + .0], -1); L = np.r_[0, np.cumsum(np.hypot(np.diff(zf), np.diff(rf)))]; C = np.ones(A.shape + (4,)); C[..., :3] = (.015, .16, .17); C[..., 3] = np.clip(1.1 - np.exp(zf[B] / .5) * 1.0, .0, 1); w = surf(P, 'gelin', C, np.stack([(A * 1.3 + L[B] * .35).ravel(), (L[B] + A * 1.6).ravel()], 1)); w['Q'][:] = (min(round(6.5 * 8), 255), 64); nrm = w['P'] - np.array([*DR, 0]); flip = (w['N'] * nrm * [1, 1, 0]).sum(1).mean() > 0; w['N'] = -w['N'] if flip else w['N']; h.add('swirl', w, move='swirl', noshade=True, bake=False, link=[8., .30, .42, -1.])
    h.add('room', G, chunk=26.); slide(h, 'in', O3, O3s, 'white', caps=(False, True), link=[O3W, -1., 4., 30.]); ducky(h, (0, 150, 0), 6.4, -np.pi / 2, dyn=1, scum=.8, dust=.45); myraft(h, (0, 20, 0)); h.pool((-X3 - .05, -.05, D3 - 60.), (X3 + .05, L3 + .05, 0)); h.par['hole'] = [*DR, 0, 0]
    h.air((-X3, 0, D3), (X3, L3, Z3), 4.8); h.write()
# ------------------------------------------------ h4. a cube of 112 m, middle at 0
S4 = 56.; PA, PB, PD = 36., 26., 6.5; DK = .35
FACE = [np.eye(3), np.diag([1., -1, -1]), np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]), np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]), np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]), np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])]      # up of each face: +z -z +x -x +y -y; column 2 is up
WL = -S4 - DK                                                                              # level of the water in the frame of a face
C4, C4s = Q.curve([(-6, 14, WL + 1.02), (0, 14, WL + 1.0), (8, 14.4, WL + 1.0), (18, 17, WL + 1.4), (30, 21, -51.5), (41, 23, -48.5), (48.5, 22, -41), (50.8, 18.5, -30), (50.2, 11.5, -19), (47.8, 4, -8), (49.5, -5, 3), (50.8, -15, 13), (48.5, -22, 24), (50.4, -24, 35), (47.5, -21.5, 45.5), (39, -17.5, 50.2), (27, -14, 51.0), (15, -14.5, 51.6), (4, -16.2, 53.4), (-4, -17, 54.6), (-8.5, -17, 55.0)], .3)
def ups4(P):
    """what is up along this pipe: away from the nearest face, turning over smoothly"""
    w = np.stack([np.clip(1 - (S4 - k * P[:, a]) / 26., 0, 1) ** 1.6 for a, k in ((2, -1), (0, 1), (2, 1))], 1); U = w @ np.array([[0, 0, 1.], [-1, 0, 0], [0, 0, -1]]); from scipy.ndimage import gaussian_filter1d as gf; return unit(gf(unit(U), 14, axis=0, mode='nearest'))
U4, U4s = Q.curve([(-35.6, 6, -WL - .42), (-38, 6, -WL - .38), (-43, 6.6, -WL - .3), (-49, 9, -WL - .1), (-55, 13, -WL + .6), (-60, 18.5, -WL + 1.8), (-63, 25, -WL + 3.4), (-64, 32, -WL + 5.2)], .25); U4W = float(U4s[np.argmin(abs(U4[:, 0] + PA))])
WX, WZ = 6.2, 34.                                                                          # half the size of the two windows in the face that looks to +y
def more4(h, mine):
    """windows with bars, sun, and slides of three sizes that run from face to face"""
    A = FACE[4]; G = []
    for s in (-1, 1):
        x0, x1 = s * 46. - WX, s * 46. + WX; f = lambda lo, hi, m='plaster', r=.05: affine(rbox(lo, hi, m, r, 2.5, 1), A); G += [f((x0 - .3, -WZ - .3, -S4 - 2.2), (x0 + .05, WZ + .3, -S4 + .12)), f((x1 - .05, -WZ - .3, -S4 - 2.2), (x1 + .3, WZ + .3, -S4 + .12)), f((x0, -WZ - .3, -S4 - 2.2), (x1, -WZ + .05, -S4 + .12)), f((x0, WZ - .05, -S4 - 2.2), (x1, WZ + .3, -S4 + .12))]
        G += [f((x - .10, -WZ, -S4 - 1.6), (x + .10, WZ, -S4 - 1.2), 'steel', .03) for x in np.linspace(x0, x1, 5)] + [f((x0, y - .10, -S4 - 1.58), (x1, y + .10, -S4 - 1.22), 'steel', .03) for y in np.linspace(-WZ, WZ, 13)]; h.add('winglass', affine(lamp(plane((x0, -WZ, -S4 - 1.7), (2 * WX, 0, 0), (0, 2 * WZ, 0), 'emit', 2.), (.90, .97, 1.), 1.), A), em=0, k=9., noshade=True)
        for y in np.linspace(-WZ + 8.5, WZ - 8.5, 4): h.lamp('g0', 'AREA', A @ np.array([s * 46., y, -S4 - 1.1]), 9., (.90, .97, 1.), (2 * WX * .95, 16.), aim=A[:, 2])
    h.add('windows', G, chunk=40.); h.par['sun'] = dict(dir=unit(vec(.30, -.80, .46)).tolist(), e=[13., 12., 10.2], at=[0, 0, 0], half=100., deep=120., soft=.0014, air=.30); g = np.random.default_rng(11); taken = [(mine[::3], 2.2)]; want = [(4., 3.44, 2), (2., 1.72, 5), (1., .86, 9)]; cs = ['yellow', 'blue', 'white', 'red', 'yellow', 'green', 'blue', 'white']; n = 0; DU = np.array([6., 2., 40.]); E0, E1 = np.array([-7.5, -5., -55.]), np.array([6., 0., 44.]); sight = lambda C: (lambda t: (np.linalg.norm(C - E0 - t[:, None] * (E1 - E0), axis=1) - 2.5 - 15. * t).min())(np.clip((C - E0) @ (E1 - E0) / ((E1 - E0) @ (E1 - E0)), 0, 1)); SEE = np.array([-19., -14., 54.]); near_ = lambda C: (lambda t: (np.linalg.norm(C - SEE - t[:, None] * (DU - SEE), axis=1) - 2. - 11. * t).min())(np.clip((C - SEE) @ (DU - SEE) / ((DU - SEE) @ (DU - SEE)), 0, 1))
    for k, r, w in want:
        got = 0
        for _ in range(16000):
            if got >= w: break
            i, j = g.choice(6, 2, replace=False); a, b = FACE[i], FACE[j]; ea = lambda F, out: F @ np.array([g.uniform(-32, 32), g.uniform(-22, 22), 0.]); p0 = ea(a, 0); p1 = ea(b, 0); e0 = p0 - a[:, 2] * (S4 + .35 - r - .3); e1 = p1 - b[:, 2] * (S4 + .35 - r - .3); t0 = unit(a @ np.array([*unit(g.normal(size=2)), .05])); t1 = unit(b @ np.array([*unit(g.normal(size=2)), .05])); hgt = g.uniform(7, 22)
            P = np.vstack([e0, e0 + t0 * 8 * k ** .4 + a[:, 2] * .4 * k, e0 + t0 * 18 * k ** .3 + a[:, 2] * hgt * .5, (e0 + t0 * 22 + a[:, 2] * hgt + e1 + t1 * 22 + b[:, 2] * hgt) / 2 + g.normal(0, 6, 3), e1 + t1 * 18 * k ** .3 + b[:, 2] * hgt * .5, e1 + t1 * 8 * k ** .4 + b[:, 2] * .4 * k, e1])
            try: C, s = Q.curve(P, .4 * k)
            except Exception: continue
            wl = np.max(np.abs(C), 1)
            if wl.max() > S4 + .4 or sight(C) < r or near_(C) < r or np.linalg.norm(C - DU, axis=1).min() < 19 + r or np.linalg.norm(np.gradient(unit(np.gradient(C, axis=0)), axis=0), axis=1).max() / (.4 * k) > .22 / k ** .5: continue
            low = np.abs(C) > S4 - r - .25; q = np.abs(C); inpool = np.zeros(len(C), bool)
            for f in FACE: l = C @ f; inpool |= (l[:, 2] < -S4 + r + .25) & (np.abs(l[:, 0]) < PA - r) & (np.abs(l[:, 1]) < PB - r)
            if (low.any(1) & ~inpool).any() or any(cKDTree(q_).query(C[::2])[0].min() < r + s_ + 1. for q_, s_ in taken): continue
            taken.append((C[::3], r)); F = Q.frames(C, bank=.3, ups=np.stack([np.interp(np.linspace(0, 1, len(C)), [0, 1], [a[q_, 2], b[q_, 2]]) + 1e-3 for q_ in range(3)], 1)); h.add(f'pipe{n}', Q.pipe(C, s, F, r, COL[cs[n % len(cs)]], k, na=[0, 20, 24, 0, 36][int(k)], caps=(True, True))); n += 1; got += 1
        print('from face to face', k, got)
def h4():
    h = Hall('h4', 5., age=.4, fog=[.0011, 1., 9., 900.], key=.30); [h.table.__setitem__(n, ('board', .30, (.84, .85, .835), .070, .020, 1.)) for n in ('tile', 'tileuv')]; h.table['deck'] = ('board', .20, (.74, .72, .665), .26, .04, .9)
    h.par['water'] = dict(loss=[.13, .021, .016], back=[.0016, .0130, .0145], lamp=.45, caus=[2.0, 1., .45, .30], wave=[1.0, 1.0, .015, 3.4]); st = .62; g = np.random.default_rng(5); lo_, L = Q.lounger_far(), Q.ladder(1.0); T4 = np.vstack([C4, U4]); mine = cKDTree(T4)
    for i, A in enumerate(FACE):
        G = []; Z = -S4; q = lambda m: affine(m, A)
        for lo, hi in (((-S4, -S4), (-PA, S4)), ((PA, -S4), (S4, S4)), ((-PA, -S4), (PA, -PB)), ((-PA, PB), (PA, S4))):
            m = join(deckcut(lo, hi, Z, 'tile', st, U4 @ A, .872)) if i == 1 else plane((*lo, Z), (hi[0] - lo[0], 0, 0), (0, hi[1] - lo[1], 0), 'tile', st)
            if i == 4: c = m['P'][m['F']].mean(1); m['F'] = m['F'][~((np.abs(np.abs(c[:, 0]) - 46.) < WX) & (np.abs(c[:, 1]) < WZ))]
            G.append(m)
        b = inner((-PA, -PB, WL - PD), (PA, PB, Z), 'tile', st, '+z');
        if i == 1: b = [cut(m, U4 @ A, 1.35) for m in b]
        G += [tint(m, (.80, .93, .95)) for m in b]; [G.append(plane((x - .8, -PB + 3, WL - PD + .01), (1.6, 0, 0), (0, 2 * PB - 6, 0), 'tile', st, (.12, .34, .62, 0))) for x in np.arange(-30, 31, 10.)]
        for lo, hi in (((-PA - .7, -PB - .7), (-PA + .08, PB + .7)), ((PA - .08, -PB - .7), (PA + .7, PB + .7)), ((-PA, -PB - .7), (PA, -PB + .08)), ((-PA, PB - .08), (PA, PB + .7))): G.append((lambda q_: cut(q_, U4 @ A, 1.08) if i == 1 else q_)(rbox((*lo, Z - .3), (*hi, Z + .09), 'plastic', .07, .3 if i == 1 else .6, 3, (.93, .94, .92, 0), '-z')))
        for x, y, a in [(s * PA, t, 0 if s > 0 else np.pi) for s in (-1, 1) for t in (-14., 14.)] + [(t, s * PB, s * np.pi / 2) for s in (-1, 1) for t in (-20., 20.)]: G.append(turn(L, (x, y, Z), a, s=2.2))
        # beds in rows, as large as ours, some fallen over
        for y0, sy in ((PB + 4.5, 1), (PB + 9.5, 1), (-PB - 4.5, -1), (-PB - 9.5, -1)):
            xs = np.arange(-34, 35, 2.6); keep = g.random(len(xs)) > .22; p = np.stack([xs, np.full_like(xs, y0), np.full_like(xs, Z)], 1)[keep]; r = np.full(len(p), -sy * np.pi / 2) + g.normal(0, .06, len(p)); w = p @ A.T; ok = mine.query(w)[0] > 3.; p, r = p[ok], r[ok]
            if len(p): G.append(many(lo_, p, r))
        for x0, sx in ((PA + 5, 1), (-PA - 5, -1)):
            ys = np.arange(-24, 25, 2.6); keep = g.random(len(ys)) > .3; p = np.stack([np.full_like(ys, x0), ys, np.full_like(ys, Z)], 1)[keep]; r = np.full(len(p), np.pi if sx > 0 else 0.) + g.normal(0, .06, len(p)); w = p @ A.T; ok = mine.query(w)[0] > 3.; p, r = p[ok], r[ok]
            if len(p): G.append(many(lo_, p, r))
        G.append(turn(Q.plate(.34, 0), (-PA + .02, -21, WL - 2.2), s=5.)); h.add('face', [q(m) for m in G], chunk=38.)
        # lamps let into the tiles round the pool, and in the pool
        for x, y in [(s * 46., t) for s in (-1, 1) for t in np.arange(-44, 45, 22.) if i != 4 or abs(t) > 40] + [(t, s * 44.) for s in (-1, 1) for t in (-22., 0., 22.)]:
            c = np.array([x, y, Z]); h.add('panel', q(turn(lamp(rbox((-1.5, -1.5, -.05), (1.5, 1.5, .05), 'emit', .04, 1.5, 1), (1., .96, .90), 1.), c)), em=0, k=9., noshade=True); h.add('panelrim', q(turn(join([rbox((-1.62, s * 1.56 - .06, -.02), (1.62, s * 1.56 + .06, .09), 'steel', .02, 2., 1) for s in (-1, 1)] + [rbox((s * 1.56 - .06, -1.62, -.02), (s * 1.56 + .06, 1.62, .09), 'steel', .02, 2., 1) for s in (-1, 1)]), c))); h.lamp('g0', 'AREA', A @ (c + [0, 0, .08]), 14., (1., .96, .90), (3., 3.), aim=A[:, 2])
        for x, y, n in [(s * PA, t, (-s, 0)) for s in (-1, 1) for t in (-16., 0., 16.)] + [(t, s * PB, (0, -s)) for s in (-1, 1) for t in (-24., -8., 8., 24.)]:
            p = np.array([x + n[0] * .08, y + n[1] * .08, WL - 2.6]); a = np.arctan2(n[1], n[0]); N = A @ np.array([*n, 0.]); h.lamp('g1', 'SPOT', A @ (p + np.array([*n, 0]) * .4), 15., (.62, .95, 1.), aim=N, r=.4, cone=2.7); h.add('poollamp', q(turn(turn(lamp(lathe([(.55, 0), (.48, .1), (.004, .15)], 'emit', 26), (.75, .97, 1.), 1.), ry=np.pi / 2), p, a)), em=1, k=16.); h.add('ring', q(turn(turn(lathe([(.75, 0), (.75, .1), (.60, .18), (.55, .05)], 'steel', 26), ry=np.pi / 2), p, a)))
        lo, hi = np.sort(np.stack([A @ np.array([-PA - .05, -PB - .05, WL - PD - .3]), A @ np.array([PA + .05, PB + .05, WL])]), 0); h.pool(lo, hi, i)
    more4(h, T4)
    F = Q.frames(C4, bank=.35, v=8., ups=ups4(C4)); h.add('climb', Q.chute(C4, C4s, F, .86, COL['red'], 1., half=1.55), chunk=30.); h.add('things', collar((-PA - .02, 6., -WL - .42), (1, 0, 0), .885, .62, .07, COL['red'], 'gel')); slide(h, 'exit', U4, U4s, 'red', caps=(True, False), F=Q.frames(U4, up=(0, 0, -1)), link=[U4W, 1., 5., 30.])
    for j in range(24, len(C4) - 20, 30):                                                     # brackets to the nearest wall
        p = C4[j] - F[1][j] * .95; k = int(np.argmin([S4 + p[2], S4 - p[0], S4 - p[2]])); n = np.array([[0, 0, -1.], [1, 0, 0], [0, 0, 1]])[k]; d = [S4 + p[2], S4 - p[0], S4 - p[2]][k]
        if .8 < d < 9 and not (abs(p[(0 if k != 1 else 2)]) < PA and abs(p[1]) < PB): h.add('posts', tube(np.array([p, p + n * d]), .10, 'steel', 12))
    ducky(h, (6., 2., -WL), 25.6, 0., dyn=0, scum=.9, dust=.25, up=np.diag([1., -1, -1]) @ rotz(np.pi / 2)); myraft(h, (-6, 6, WL)); lid(h, U4); h.air((-S4, -S4, -S4), (S4, S4, S4), 5.6); [h.air(np.array(q['lo']) + .1, np.array(q['hi']) - .1, 5.) for q in h.pools[:2]]; h.write()
if __name__ == '__main__': [globals()[n]() for n in (sys.argv[1:] or ['h3', 'h4'])]
