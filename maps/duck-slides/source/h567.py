"""python h567.py h5|h6|h7    h5: a hall with its own weather, a ride over the duck.   h6: a sea, and the duck is the horizon.   h7: inside it"""
import sys; from scene import *; import h2 as K
BLUE = (.10, .30, .62, 0); WET = (.80, .93, .95, 0)
def pillar(x, y, w, z0, z1, st, tile, band=(0., 6.)):
    """a large square pillar, its tiles run round it"""
    m = K.column(0, 0, w / tile * .30, z0 / tile * .30, z1 / tile * .30, st / tile * .30); m['P'] = m['P'] * (tile / .30); z = m['P'][:, 2]; m['C'] = np.where(((z > band[0]) & (z < band[1]))[:, None], np.uint8([26, 76, 158, 0]), np.where((z < band[0])[:, None], np.uint8([204, 237, 242, 0]), m['C'])).astype(np.uint8); return turn(m, (x, y, 0))
# ------------------------------------------------ h5. the duck is 102 m long and floats at (0, 330), looking to -y
D5 = 102.; DP = np.array([0., 330.]); X5, L5, Z5, B5 = 300., 660., 232., -46.; T5 = 2.4
def back5(lift=3.3):
    """the line over crown, nape, back and tail, lift metres off the skin, in ducks, x to the front"""
    import things as Th; from skimage.measure import find_contours; from scipy.ndimage import gaussian_filter1d as gf; gx, gz = np.arange(-.70, .62, .004), np.arange(.05, 1.02, .004); X, Z = np.meshgrid(gx, gz, indexing='ij'); d = Th.dfield(np.stack([X, 0 * X, Z], -1).reshape(-1, 3).astype(np.float32))[0].reshape(X.shape); c = max(find_contours(d, lift / D5), key=len); c = np.stack([np.interp(c[:, 0], np.arange(len(gx)), gx), np.interp(c[:, 1], np.arange(len(gz)), gz)], 1)
    if c[0, 0] < c[-1, 0]: c = c[::-1]
    a = int(np.argmin(np.hypot(c[:, 0] - .30, c[:, 1] - (.62 + .24 + lift / D5)))); c = c[a:]; k = [0]                       # from the brow backwards; where the nape hangs over, straight down
    for i in range(1, len(c)):
        if c[i, 0] < c[k[-1], 0] - .0006 and c[i, 1] > .30: k.append(i)
        if c[i, 0] < -.50: break
    c = c[k]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; q = np.linspace(0, L[-1], 260); c = np.stack([np.interp(q, L, c[:, m]) for m in (0, 1)], 1); return np.stack([gf(c[:, m], 11, mode="nearest") for m in (0, 1)], 1)
def ride5():
    b = back5(); over = [(0., DP[1] - x * D5, z * D5) for x, z in b[::9]]                       # x to the front is -y
    pts = [(-26, -62, 163.), (-22, -48, 161.2), (-17, -34, 159.4), (-12, -20, 157.6), (-7, -6, 155.8), (-2, 10, 153.6), (8, 34, 150.), (20, 60, 146.), (24, 88, 141.6), (15, 116, 137.4), (-2, 140, 133.4), (-16, 166, 129.), (-15, 194, 124.4), (-3, 220, 119.4), (9, 244, 113.6), (9.5, 262, 107.4), (4.5, 276, 101.6), (1.0, 287, 96.4)] + [o for o in over if o[1] > 296.]; e = np.array(pts[-1]); pts += [tuple(e + vec(0, 5.5, 2.8)), tuple(e + vec(0, 11, 6.6))]; return Q.curve(pts, .4)
R5, R5s = ride5(); R5W = float(R5s[np.argmin(abs(R5[:, 1]))]); R5O = R5W + 5.
E5, E5s = Q.curve([(0, 640., .46), (0, 650, .42), (0, 661, .36), (2, 676, 0.), (6, 692, -1.2), (12, 708, -3.2), (20, 722, -6.)], .3)
def h5():
    h = Hall('h5', 20., age=.55, fog=[.00080, .60, 46., 1600.], mist=[44., 56., .0034, 90.], key=.25, tone=[1.46, 1.32, .012]); [h.table.__setitem__(n, ('board', T5, (.84, .85, .835), .09, .022, 1.)) for n in ('tile', 'tileuv')]; h.table['plaster'] = ('fine', 60., (1.15, 1.16, 1.15), .7, 0, .2); h.table['steel'] = ('fine', 1.2, (1.0, 1.01, 1.04), .22, 1, .3)
    h.par['water'] = dict(loss=[.055, .0125, .0100], back=[.0007, .0046, .0056], lamp=.5, caus=[9., .9, .22, .5], wave=[1.0, 1.1, .030, 16.]); st = 4.2; G = []
    W = [plane((-X5, 0, B5), (0, 0, Z5 - B5), (2 * X5, 0, 0), 'tile', st), plane((-X5, 0, B5), (0, L5, 0), (0, 0, Z5 - B5), 'tile', st), plane((X5, 0, B5), (0, 0, Z5 - B5), (0, L5, 0), 'tile', st), plane((-X5, L5, B5), (2 * X5, 0, 0), (0, 0, Z5 - B5), 'tile', st)]
    near = plane((-34, 0, 142), (0, 0, 34), (50, 0, 0), 'tile', .35); c = W[0]['P'][W[0]['F']].mean(1); W[0]['F'] = W[0]['F'][~((c[:, 0] > -34) & (c[:, 0] < 16) & (c[:, 2] > 142) & (c[:, 2] < 176))]; near = cut(near, R5, 1.0); far = plane((-8, L5, -8), (16, 0, 0), (0, 0, 14), 'tile', .35); c = W[3]['P'][W[3]['F']].mean(1); W[3]['F'] = W[3]['F'][~((np.abs(c[:, 0]) < 8) & (c[:, 2] > -8) & (c[:, 2] < 6))]; far = cut(far, E5, 1.02); G += W + [near, far, plane((-X5, 0, B5), (2 * X5, 0, 0), (0, L5, 0), 'tile', st, WET)]
    G += [rbox((-36, -.5, 176), (18, 1.2, 180), 'tile', .3, st, 1, (*BLUE[:3], 0)), rbox((-36, -.5, 138), (18, 1.2, 142), 'tile', .3, st, 1, (*BLUE[:3], 0)), rbox((-38, -.5, 138), (-34, 1.2, 180), 'tile', .3, st, 1, (*BLUE[:3], 0)), rbox((16, -.5, 138), (20, 1.2, 180), 'tile', .3, st, 1, (*BLUE[:3], 0)), rbox((-10, L5 - 1.2, -9), (-8, L5 + .5, 8), 'tile', .2, st, 1, (*BLUE[:3], 0)), rbox((8, L5 - 1.2, -9), (10, L5 + .5, 8), 'tile', .2, st, 1, (*BLUE[:3], 0)), rbox((-10, L5 - 1.2, 6), (10, L5 + .5, 8), 'tile', .2, st, 1, (*BLUE[:3], 0))]
    cols = [(x, y) for x in (-222., -128., 128., 222.) for y in np.arange(52, 640, 92.)]; G += [pillar(x, y, 25., B5, Z5, 2.6, T5, (-2.4, 9.6)) for x, y in cols]
    for a in (0., 57.6, 115.2, 172.8): G += [plane((-X5 + .3, 0, a), (0, L5, 0), (0, 0, 4.8), 'tile', st, BLUE), plane((X5 - .3, 0, a), (0, 0, 4.8), (0, L5, 0), 'tile', st, BLUE), plane((-X5, L5 - .3, a + 9.6 * (a == 0)), (2 * X5, 0, 0), (0, 0, 4.8), 'tile', st, BLUE)]
    # openings in the side walls that look like doors, a hundred metres up; balconies with rails give the scale
    lad = Q.ladder(1.0); L = Q.lounger()
    for sx in (-1, 1):
        for y in np.arange(40, 640, 60.):
            for z in (24., 81.6, 139.2): G.append(rbox((sx * X5 - 5 * (sx > 0), y - 9, z - .8), (sx * X5 + 5 * (sx < 0), y + 9, z), 'plastic', .15, 3., 1)); G += [tube(np.array([(sx * (X5 - 4.7), y - 8.8, z + q), (sx * (X5 - 4.7), y + 8.8, z + q)]), .05, 'steel', 6) for q in (.55, 1.1)] + [tube(np.array([(sx * (X5 - 4.7), t, z), (sx * (X5 - 4.7), t, z + 1.1)]), .05, 'steel', 6) for t in np.arange(y - 8.8, y + 9, 2.2)]; h.add('panel', lamp(rbox((sx * X5 - .4 * (sx > 0), y - 1.6, z + .2), (sx * X5 + .4 * (sx < 0), y + 1.6, z + 5.4), 'emit', .05, 3., 1), (1., .86, .62), 1.), em=3, k=5.5, noshade=True)
        for y in (150., 420.): G.append(turn(L, (sx * 262., y, 1.5), np.pi / 2 + .2 * sx, s=46.)); G.append(rbox((sx * 262 - 34, y - 60, B5), (sx * 262 + 34, y + 60, 1.5), 'tile', .4, st, 2, (1, 1, 1, .6), '-z'))
        G.append(turn(Q.plate(.34, 0), (sx * X5, 330, 100), np.pi if sx > 0 else 0., s=130.))
    G.append(turn(Q.plate(.34, 1), (120, L5, 120), -np.pi / 2, s=120.)); G.append(turn(Q.buoy(), (-X5, 200, 120), 0., s=62.))
    SK = [(x, y) for x in (-175., 0., 175.) for y in np.arange(66, 620, 88.)]; sw = (62., 50.); xs = sorted({-X5, X5, *[x + s * sw[0] / 2 for x, _ in SK for s in (-1, 1)]}); ys = sorted({0., L5, *[y + s * sw[1] / 2 for _, y in SK for s in (-1, 1)]}); glass = []
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for y0, y1 in zip(ys[:-1], ys[1:]):
            if not any(abs((x0 + x1) / 2 - a) < sw[0] / 2 and abs((y0 + y1) / 2 - b) < sw[1] / 2 for a, b in SK): G.append(plane((x0, y0, Z5), (0, y1 - y0, 0), (x1 - x0, 0, 0), 'plaster', st))
    for x, y in SK:
        lo, hi = (x - sw[0] / 2, y - sw[1] / 2), (x + sw[0] / 2, y + sw[1] / 2); G += inner((*lo, Z5), (*hi, Z5 + 14), 'plaster', st, '-z +z'); glass.append(plane((*lo, Z5 + 13), (0, sw[1], 0), (sw[0], 0, 0), 'emit', 6.)); G += [rbox((q - .5, lo[1], Z5 + 10), (q + .5, hi[1], Z5 + 12.6), 'plaster', .1, 6., 1) for q in np.linspace(lo[0], hi[0], 7)] + [rbox((lo[0], q - .5, Z5 + 10), (hi[0], q + .5, Z5 + 12.6), 'plaster', .1, 6., 1) for q in np.linspace(lo[1], hi[1], 6)]; h.lamp('g0', 'AREA', (x, y, Z5 + 9.5), 7.5, (.88, .96, 1.), (sw[0] * .96, sw[1] * .96))
    h.add('room', G, chunk=130.); h.add('skyglass', lamp(join(glass), (.90, .97, 1.), 1.), em=0, k=8., noshade=True)
    for x, y in cols:
        s = -np.sign(x); h.lamp('g1', 'SPOT', (x + s * 14.5, y, -14.), 1500., (.60, .95, 1.), aim=(s, 0, .1), r=2.5, cone=2.8); h.add('poollamp', turn(turn(lamp(lathe([(3.0, 0), (2.7, .6), (.01, .9)], 'emit', 28), (.72, .97, 1.), 1.), ry=s * np.pi / 2), (x + s * 12.6, y, -14.)), em=1, k=16.)
    F = Q.frames(R5, bank=.35, v=11.); a = int(np.searchsorted(R5s, R5O)); h.add('mine', Q.pipe(R5[:a + 1], R5s[:a + 1], part(F, 0, a + 1), .86, COL['red'], 1., caps=(False, True)), link=[R5W, -1., 5., 28.]); h.add('mine', Q.chute(R5[a:], R5s[a:], part(F, a, None), .86, COL['red'], 1., half=1.22), chunk=60.); over = np.hypot(R5[:, 0], R5[:, 1] - 290) ; last = int(np.argmax(R5[:, 1] > 288))
    for j in range(a + 30, last - 24, 36):                                                    # hung from the roof on cables, with a cradle
        p = R5[j] - F[1][j] * .92; w = F[2][j] * [1, 1, 0]; w = unit(w); G2 = [tube(np.array([p - w * 1.5, p + w * 1.5]), .07, 'steel', 8)] + [tube(np.array([p + s * w * 1.45, [p[0] + s * w[0] * 1.45, p[1] + s * w[1] * 1.45, Z5]]), .035, 'steel', 5, caps=False) for s in (-1, 1)]; h.add('cables', G2)
    slide(h, 'exit', E5, E5s, 'blue', caps=(True, False), link=[21., 1., 5., 60.]); ducky(h, (*DP, 0), D5, -np.pi / 2, dyn=0, scum=1., dust=.55); myraft(h, (0, 600, 0)); h.par['sun'] = dict(dir=unit(vec(-.36, -.30, .88)).tolist(), e=[17., 15.6, 13.2], at=[0, 330, 90], half=400., deep=420., soft=.0011, air=1.5); h.pool((-X5 - .2, -.2, B5 - 1), (X5 + .2, L5 + .2, 0)); h.air((-X5, 0, B5), (X5, L5, Z5), 24.); h.write()
# ------------------------------------------------ h6. the duck is 410 m long, at (0, 420), looking to -y; the drain is at (0, 96)
D6 = 410.; X6, L6, Z6, B6 = 900., 1500., 470., -190.; V6 = np.array([0., 96.]); Y6 = 530.; VR = 9.
def funnel(r): return -46. * np.exp(-(np.maximum(r, 0) / 15.) ** .92) - 5. * np.exp(-r / 34.)
def h6():
    h = Hall('h6', 60., age=.6, fog=[.00055, .62, 110., 2600.], mist=[70., 110., .0013, 260.], key=.105, tone=[1.46, 1.26, -.01]); [h.table.__setitem__(n, ('board', 9.6, (.80, .82, .81), .12, .024, 1.)) for n in ('tile', 'tileuv')]; h.table['plaster'] = ('fine', 200., (.95, .96, .96), .8, 0, .2)
    h.par['water'] = dict(loss=[.035, .0105, .0085], back=[.00040, .0025, .0031], lamp=.5, caus=[30., .6, .12, .4], wave=[1.1, 1.2, .045, 34.]); st = 17.; G = inner((-X6, -10, B6), (X6, L6, Z6), 'tile', st, '+z -y', {'-z': WET}); f = plane((-X6, -10, B6), (0, 0, Z6 - B6), (2 * X6, 0, 0), 'tile', st); c = f['P'][f['F']].mean(1); f['F'] = f['F'][~((np.abs(c[:, 0]) < 26) & (np.abs(c[:, 2] - 4) < 26))]; mo = plane((-34, -10, -26), (0, 0, 60), (68, 0, 0), 'tile', .8); mo = cut(mo, O6, 1.05); G += [f, mo]
    for a in (0., 230.): G += [plane((-X6 + 1, -10, a), (0, L6 + 10, 0), (0, 0, 19), 'tile', st, BLUE), plane((X6 - 1, -10, a), (0, 0, 19), (0, L6 + 10, 0), 'tile', st, BLUE), plane((-X6, L6 - 1, a), (2 * X6, 0, 0), (0, 0, 19), 'tile', st, BLUE)]
    G.append(plane((-X6, -10, Z6), (0, L6 + 10, 0), (2 * X6, 0, 0), 'plaster', st)); G += [pillar(x, y, 92., B6, Z6, 9.6, 9.6, (-9.6, 38.4)) for x in (-620., 620.) for y in (120., 520., 920., 1320.)]; h.add('room', G, chunk=420.)
    P = []
    for x in np.arange(-780, 781, 130.):
        for y in np.arange(60, 1480, 130.): P.append(lamp(plane((x - 38, y - 10, Z6 - 2), (0, 20, 0), (76, 0, 0), 'emit', 12.), (.93, .98, 1.), 1.)); h.lamp('g0', 'AREA', (x, y, Z6 - 3), 30., (.93, .98, 1.), (76, 20))
    h.add('panels', P, em=0, k=17., noshade=True)
    for x in (-420., -210., 0., 210., 420.): h.lamp('g1', 'SPOT', (x, 40., -120.), 26000., (.55, .95, 1.), aim=(0, .75, .6), r=16., cone=2.6)
    # the turning water: one skin from the edge to the throat
    rr = np.r_[np.geomspace(1.7, 62., 150)]; th = np.linspace(0, 2 * np.pi, 145); A, B = np.meshgrid(th, np.arange(len(rr)), indexing='ij'); zf = funnel(rr) - funnel(62.) - .02; zf[:6] -= np.linspace(26, 0, 6); q = np.stack([V6[0] + rr[B] * np.cos(A), V6[1] + rr[B] * np.sin(A), zf[B]], -1); L = np.r_[0, np.cumsum(np.hypot(np.diff(zf), np.diff(rr)))]; C = np.ones(A.shape + (4,)); C[..., :3] = (.012, .13, .15); C[..., 3] = np.clip((55 - rr[B]) / 26, 0, 1); w = surf(q, 'gelin', C, np.stack([(A * 9. - np.log(rr[B]) * 6.).ravel(), (A * 30. + L[B] * .9).ravel()], 1)); w['Q'][:] = (min(round(17 * 8), 255), 64 + 16);
    if w['N'][:, 2].mean() < 0: w['N'] = -w['N']
    h.add('swirl', w, move='swirl', noshade=True, bake=False, link=[24., .12, .13, -1.]); slide(h, 'in', O6, O6s, 'blue', caps=(False, True), link=[O6W, -1., 5., 30.]); ducky(h, (0, Y6, 0), D6, -np.pi / 2, dyn=0, scum=1., dust=.7); myraft(h, (0, 20, 0))
    # light out of the hole in the bottom
    hx = (0., Y6 - Q.HOLE[0] * D6); r = Q.HR * D6; h.add('hole', turn(lamp(lathe([(.01, 0), (r, 0)], 'emit', 64), (1., .80, .22), 1.), (*hx, Q.HOLE[2] * D6 - 1.1)), em=3, k=16., noshade=True); h.add('hole', turn(lathe([(r + 2.4, 0), (r + 2.4, 1.0), (r, 1.4), (r - .2, 0)], 'plastic', 72, (.95, .60, .05, 0)), (*hx, Q.HOLE[2] * D6 - .2), rx=np.pi)); h.lamp('g3', 'SPOT', (*hx, Q.HOLE[2] * D6 - 1.), 60000., (1., .78, .25), aim=(0, 0, -1), r=12., cone=2.7)
    h.pool((-X6 - 1, -10.5, B6 - 1), (X6 + 1, L6 + 1, 0)); h.par['hole'] = [*V6, 0, 0]; h.air((-X6, -10, B6), (X6, L6, Z6), 70.); h.write()
O6, O6s = Q.curve([(-9, -58, 5.4), (-8, -48, 4.8), (-5, -38, 4.0), (-2, -28, 3.0), (-.4, -20, 2.1), (0, -13, 1.35), (0, -7.4, 1.02)], .25); O6W = float(O6s[np.argmin(abs(O6[:, 1] + 10))])
# ------------------------------------------------ h7. yellow rooms, water to the ankle; at the end a door to the first pool
Z7 = 2.72; HOLE7 = (0., 4.); HR7 = 2.2
def h7():
    import h01; h = Hall('h7', 1.6, age=.75, fog=[.0022, 1., 3., 400.], key=.20, tone=[1.26, 1.22, .01]); h.table['wallpaper'] = ('wallpaper', 1.35, (.98, 1.30, 1.9), -1, 0, 1.2); h.table['pile'] = ('pile', 1.8, (1.0, 1.25, 1.6), -1, 0, 1.6); h.table['ceil'] = ('ceil', .62, (1.22, 1.24, 1.16), .9, 0, 1.); h.par['water'] = dict(loss=[.15, .10, .27], back=[.0085, .0085, .0035], lamp=.5, caus=[.7, .8, .4, .5], wave=[.45, 1.2, .0, 2.]); st = .16; G = []; WB = -.34
    # walls as pieces of a plan: x0 y0 x1 y1, with doors left open
    TH = .16
    def wall(x0, y0, x1, y1, gaps=()):
        ax_ = 0 if abs(x1 - x0) > abs(y1 - y0) else 1; a, b = (x0, x1) if ax_ == 0 else (y0, y1); a, b = min(a, b), max(a, b); q = y0 if ax_ == 0 else x0; cur = a; o = []
        def piece(u, v, z0, z1):
            if v - u < .02: return
            lo = [u, q - TH / 2, z0] if ax_ == 0 else [q - TH / 2, u, z0]; hi = [v, q + TH / 2, z1] if ax_ == 0 else [q + TH / 2, v, z1]; o.append(rbox(lo, hi, 'wallpaper', .008, st, 1, (1, 1, 1, 0), '-z +z'));
            if z0 < 0: lo2, hi2 = list(lo), list(hi); k = 1 if ax_ == 0 else 0; lo2[k] -= .014; hi2[k] += .014; hi2[2] = .13; lo2[2] = WB; o.append(rbox(lo2, hi2, 'plastic', .006, st, 1, (.80, .66, .30, 0), '-z'))
        for g0, g1, gz in sorted(gaps): piece(cur, g0, WB, Z7); piece(g0, g1, gz, Z7); cur = g1
        piece(cur, b, WB, Z7); return o
    R = [(-7, -6, 7, -6), (-7, -6, -7, 40, [(1, 5, 2.3), (14, 17, 2.3), (27, 33, 2.3)]), (7, -6, 7, 40, [(6, 9.5, 2.3), (20, 26, 2.3)]), (-7, 12, 7, 12, [(-2.2, 2.4, 2.35)]), (-7, 25, 7, 25, [(-5.4, -2.6, 2.3), (-1.0, 3.0, 2.35)]), (-7, 40, 7, 40, [(-1.25, 1.25, 2.3)]), (-3.6, 25, -3.6, 33), (3.4, 14.5, 3.4, 20.), (-3.2, 15.5, -3.2, 21.5), (-20, -6, -20, 40), (20, -6, 20, 40), (-20, -6, -7, -6), (7, -6, 20, -6), (-20, 40, -7, 40), (7, 40, 20, 40), (-20, 9, -7, 9, [(-15, -11, 2.3)]), (-20, 22, -7, 22, [(-12, -9, 2.3)]), (7, 13, 20, 13, [(10, 13, 2.3)]), (7, 30, 20, 30, [(12, 16, 2.3)]), (-13, 26, -13, 36), (13, 16, 13, 26), (-1.25, 40, -1.25, 45.4), (1.25, 40, 1.25, 45.4)]
    for w in R: G += wall(*w)
    f = plane((-20, -6, WB), (40, 0, 0), (0, 51.5, 0), 'pile', st, (.8, .8, .8, 1)); c = f['P'][f['F']].mean(1); f['F'] = f['F'][np.hypot(c[:, 0] - HOLE7[0], c[:, 1] - HOLE7[1]) > HR7]; G += [f, turn(lathe([(HR7 + .30, 0), (HR7 + .30, .05), (HR7 + .02, .07), (HR7, 0), (HR7, -5.5)], 'gel', 72, (.94, .60, .03, 0), step=.2), (*HOLE7, WB))]; G.append(plane((-20, -6, Z7), (0, 51.5, 0), (40, 0, 0), 'ceil', st))
    for x in np.arange(-19.8, 20, .62): G.append(rbox((x - .012, -6, Z7 - .010), (x + .012, 45.4, Z7 + .01), 'plastic', .003, 6., 1, (.95, .92, .80, 0), '+z'))
    for y in np.arange(-5.8, 45, .62): G.append(rbox((-20, y - .012, Z7 - .009), (20, y + .012, Z7 + .01), 'plastic', .003, 6., 1, (.95, .92, .80, 0), '+z'))
    g = np.random.default_rng(4); tr = []
    for x in np.arange(-16.7, 17, 3.72):
        for y in np.arange(-3.2, 44, 4.34):
            if g.random() < .12 or any((abs(x - w[0]) < 1.0 and abs(w[0] - w[2]) < .1 and min(w[1], w[3]) - .4 < y < max(w[1], w[3]) + .4) or (abs(y - w[1]) < .5 and abs(w[1] - w[3]) < .1 and min(w[0], w[2]) - .9 < x < max(w[0], w[2]) + .9) for w in R): continue
            if y > 40 and abs(x) > 1: continue
            tr.append((x, y)); h.add('troffer', lamp(plane((x - .6, y - .3, Z7 - .012), (0, .6, 0), (1.2, 0, 0), 'emit', .3), (1., .97, .88), 1.), em=0, k=7.5); h.lamp('g0', 'AREA', (x, y, Z7 - .02), 8., (1., .97, .86), (1.2, .6)); G += [rbox((x - .63, y - .33 + (.63 if s else 0), Z7 - .02), (x + .63, y - .30 + (.63 if s else 0), Z7), 'plastic', .004, 2., 1) for s in (0, 1)]
    # the shell of the duck shows beyond the last rooms: a curved yellow skin with light behind it
    for s in (-1, 1): a = np.linspace(0, 1, 60); b = np.linspace(-6, 40, 120); A, B = np.meshgrid(a, b, indexing='ij'); X_ = s * (19.8 - 3.4 * A ** 2.2); P = np.stack([X_, B, WB + (Z7 - WB) * A], -1); G.append(surf(P, 'gel', (.94, .60, .03, 0), None, flip=s > 0))
    # the door at the end and the light of the first pool behind it
    G += [rbox((-1.32, 45.30, WB), (-1.05, 45.62, 2.36), 'plastic', .012, .3, 2, (.95, .95, .93, 0)), rbox((1.05, 45.30, WB), (1.32, 45.62, 2.36), 'plastic', .012, .3, 2, (.95, .95, .93, 0)), rbox((-1.32, 45.30, 2.14), (1.32, 45.62, 2.36), 'plastic', .012, .3, 2, (.95, .95, .93, 0))]; h.add('beyond', lamp(plane((-1.3, 45.9, WB), (2.6, 0, 0), (0, 0, 2.6), 'emit', .3), (.86, .97, 1.), 1.), em=3, k=20., noshade=True); h.lamp('g3', 'AREA', (0, 45.7, 1.1), 22., (.86, .97, 1.), (2.1, 2.0), aim=(0, -1, 0))
    h.add('room', G, chunk=9.); h.add('duck', DUCK, base=mat4(rotz(-np.pi / 2), (0, 9, 0), .10), move='duck', dyn=1, duck=[.10, .2, 0, 0]); myraft(h, (0, 6, 0)); h.pool((-20.1, -6.1, -6.), (20.1, 45.62, 0)); h.air((-20, -6, WB), (20, 45.6, Z7), 1.05); h.write()
if __name__ == '__main__': [globals()[n]() for n in (sys.argv[1:] or ['h5', 'h6', 'h7'])]
