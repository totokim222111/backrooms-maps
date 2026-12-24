"""suburb.py: shell A, the town on the inside. Built flat (x along the street, y across, z up) and bent into a drum, cell by cell (30 degrees). cell(kind) -> mesh in the frame of the shell around phi = 0, plants [(name, matrix, tint)], lamps [(place, power, direction, cosine)]"""
import numpy as np, sys
from kit import *; from dim import RA, TA, HA, ZA, RA_OUT, NA, stand, cyl, local
from house import house, put, window, door, lantern, holes, COL
sys.path.insert(0, '../../sixth-floor/source'); LC = 2 * np.pi * RA / NA; H_ = {}
def hs(k, s):
    if (k, s) not in H_: H_[k, s] = house(k, s).one()
    return H_[k, s]
def old(name, cmap={}):
    """a prop of the earlier town turned into this kit"""
    import street; b = street.make(name, 0) if not name.startswith('car:') else street.car(0, name[4:]); M = Mesh(); import kitn; mp = dict(carpaint='carpaint', carglass='carglass', rubber='rubber', metal='metal', lamp='headlamp', plain='paint'); P, U, C = np.array(b.P, float), np.array(b.U, float), np.array(b.C, float)
    for i in range(len(P)):
        n = b.S[i] if b.S[i] is not None else unit(np.cross(P[i][1] - P[i][0], P[i][2] - P[i][0]) + 1e-12); M.raw(P[i], n, U[i], [[0, 1, 2], [0, 2, 3]], mp.get(kitn.MAT[b.M[i]], 'paint'), C[i][:, :3])
    return M.one()
def lamp():
    """street lamp, arm towards -y, head at 7.2 m"""
    M = Mesh(); M.lathe([(.20, 0), (.20, .05), (.13, .10), (.12, .9), (.085, 1.0), (.055, 7.0), (0, 7.02)], 'steel', 12, c=(.8, .8, .8)); M.box((-.05, -.14, .35), (.05, -.11, .75), 'steel', (.6, .6, .6)); M.tube([(0, 0, 6.6), (0, -.25, 6.95), (0, -.9, 7.22), (0, -1.9, 7.30)], .032, 'steel', 8, (.8, .8, .8)); M.lathe([(0, -.36), (.10, -.33), (.16, -.12), (.17, .12), (.13, .34), (.05, .42)], 'steel', 12, (0, -2.1, 7.30), (.75, .75, .73), ax=(X, Z * .6, Y)); M.lathe([(0, -.10), (.09, -.07), (.13, .0)], 'lamp', 12, (0, -2.12, 7.24)); return M
def pole():
    """wooden pole with wires' arm, box and two speaker horns"""
    M = Mesh(); M.lathe([(.16, 0), (.12, 9.2), (0, 9.22)], 'bark', 10, c=(.75, .7, .66)); M.box((-.06, -1.1, 8.3), (.06, 1.1, 8.42), 'wood', (.45, .38, .32)); [M.lathe([(.05, 0), (.06, .06), (.035, .12), (0, .14)], 'gloss', 8, (0, y, 8.42), (.35, .42, .40)) for y in (-.95, -.35, .35, .95)]; M.lathe([(.22, 0), (.24, .06), (.24, .75), (.20, .84), (0, .86)], 'steel', 14, (.36, 0, 6.9), (.8, .82, .82))
    for s in (-1, 1): M.lathe([(.045, 0), (.05, .16), (.09, .30), (.22, .50), (.235, .505), (.21, .49), (.08, .30), (0, .25)], 'paint', 16, (0, s * .1, 5.9), (.62, .62, .58), ax=(X, Z, Y * -s) if s > 0 else (X, -Z, Y * -s)); M.box((-.04, s * .05 - .03, 5.75), (.04, s * .05 + .03, 6.05), 'steel')
    return M
def sign(cell_, w=.75, h=.75, z=1.9, shape=None):
    M = Mesh(); M.box((-.03, .01, 0), (.03, .05, z + h * .5), 'steel'); u0, v0 = (cell_ % 4) / 4, 1 - (cell_ // 4 + 1) / 4; a = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8 if shape == 'oct' else None
    if shape == 'oct': P = np.stack([np.cos(a) * w * .54, 0 * a, z + np.sin(a) * h * .54], 1); U = np.stack([u0 + .125 + np.cos(a) * .125 * .98, v0 + .125 + np.sin(a) * .125 * .98], 1); I = [[0, i, i + 1] for i in range(1, 7)]; M.raw(P, -Y, U, I, 'sign'); M.raw(P + Y * .008, Y, 0, [q[::-1] for q in I], 'steel')
    else: M.quad(((-w / 2, 0, z - h / 2), (w / 2, 0, z - h / 2), (w / 2, 0, z + h / 2), (-w / 2, 0, z + h / 2)), 'sign', uv=((u0 + .004, v0 + .004), (u0 + .246, v0 + .004), (u0 + .246, v0 + .246), (u0 + .004, v0 + .246))); M.quad(((w / 2, .006, z - h / 2), (-w / 2, .006, z - h / 2), (-w / 2, .006, z + h / 2), (w / 2, .006, z + h / 2)), 'steel')
    return M
def mailbox(): M = Mesh(); M.box((-.045, -.045, 0), (.045, .045, 1.05), 'wood', (.8, .78, .74)); M.box((-.10, -.26, 1.05), (.10, .26, 1.18), 'steel', (.5, .52, .55)); M.lathe([(.10, -.26), (.10, .26), (0, .26)], 'steel', 14, (0, 0, 1.18), (.5, .52, .55), ax=(X, Z, -Y)); M.box((.10, .02, 1.16), (.108, .05, 1.36), 'paint', (.7, .05, .04)); M.box((.10, .02, 1.30), (.108, .14, 1.36), 'paint', (.7, .05, .04)); return M
def hydrant(): M = Mesh(); M.lathe([(.16, 0), (.16, .04), (.10, .06), (.10, .52), (.13, .54), (.13, .58), (.10, .66), (.05, .72), (.03, .78), (0, .78)], 'paint', 14, c=(.62, .07, .04)); [M.lathe([(.045, 0), (.05, .13), (0, .13)], 'paint', 10, (0, 0, .40), (.62, .07, .04), ax=ax) for ax in ((Y, Z, X), (Y, -Z, -X), (X, Z, -Y))]; return M
def bin_(): M = Mesh(); M.lathe([(.22, 0), (.27, .82), (.28, .84)], 'plastic', 16, c=(.06, .13, .08)); M.lathe([(.29, .84), (.29, .88), (.12, .97), (0, .98)], 'plastic', 16, c=(.05, .11, .07)); return M
def fence(L, h=1.8, seed=0):
    M, g = Mesh(), np.random.default_rng(seed); n = int(L / .15); x = np.arange(n) * L / n
    for z in (.35, 1.45): M.box((0, .02, z), (L, .07, z + .09), 'wood', (.42, .36, .30), step=2.5)
    for a in x: c = g.uniform(.38, .58) * np.array((1, .92, .82)); t = h + g.normal(0, .012); M.box((a + .004, 0, .03), (a + L / n - .004, .02, t), 'wood', c, drop='z-')
    return M
def pickets(L): M = Mesh(); [M.box((0, .01, z), (L, .045, z + .07), 'trim', step=2.) for z in (.22, .66)]; [M.box((a, -.015, .04), (a + .07, .01, .92), 'trim', drop='z-') for a in np.arange(.03, L - .05, .14)]; return M
def swimming(M, x, y, w=8., d=4.2):
    """a back garden pool, its water shows the light of the ball"""
    M.box((x - .9, y - .9, .13), (x + w + .9, y, .17), 'walk', step=1.2); M.box((x - .9, y + d, .13), (x + w + .9, y + d + .9, .17), 'walk', step=1.2); M.box((x - .9, y, .13), (x, y + d, .17), 'walk', step=1.2); M.box((x + w, y, .13), (x + w + .9, y + d, .17), 'walk', step=1.2); M.panel((x, y, .06), (w, 0, 0), (0, d, 0), 'mosaic', (.55, 1., 1.05), .8); [M.box(a, b, 'tilew') for a, b in (((x - .02, y - .02, .05), (x + w + .02, y + .03, .172)), ((x - .02, y + d - .03, .05), (x + w + .02, y + d + .02, .172)))]
def valley(kind, special=False):
    """main street: |y| < 46 of the drum of radius 200"""
    g = np.random.default_rng(100 + kind); F, Rg, P, Lm = Mesh(), [], [], []; h = LC / 2; hc = h - 4.
    ys = [-4., -.17, -.06, .06, .17, 4.]
    for a, b, m in zip(ys[:-1], ys[1:], ('asphalt', 'liney', 'asphalt', 'liney', 'asphalt')): F.panel((-h, a, 0), (LC, 0, 0), (0, b - a, 0), m, step=1.6 if b - a > 1 else 3.)
    for s in (-1, 1):
        def sheet(x0, x1, y0, y1, z, m, c=(1, 1, 1), st=1.5): a, b = (y0, y1) if s > 0 else (-y1, -y0); F.panel((x0, a, z), (x1 - x0, 0, 0), (0, b - a, 0), m, c, st)
        def bx(x0, x1, y0, y1, z0, z1, m, c=(1, 1, 1), st=1.5): a, b = (y0, y1) if s > 0 else (-y1, -y0); F.box((x0, a, z0), (x1, b, z1), m, c, st, 'z-')
        bx(-hc, hc, 4., 4.16, 0, .15, 'curb', st=2.); sheet(-hc, hc, 4.16, 5.6, .14, 'lawn', st=.9)
        for x in np.arange(-hc, hc - .1, 1.5): bx(x + .006, min(x + 1.494, hc), 5.6, 7.1, .05, .15 + g.normal(0, .002), 'walk', np.ones(3) * g.uniform(.90, 1.06), .75)
        sheet(-hc, hc, 7.1, 46., .14, 'lawn', st=1.6); sheet(-h, -hc, 4., 46., .0, 'asphalt', st=1.6); sheet(hc, h, 4., 46., .0, 'asphalt', st=1.6); bx(-hc - .16, -hc, 4., 46., 0, .15, 'curb'); bx(hc, hc + .16, 4., 46., 0, .15, 'curb')
        for i in range(4):                                                       # four lots
            cx = -hc + (2 * hc) * (i + .5) / 4; k = int(g.integers(3)); mir = g.random() < .5; sd = int(g.integers(12)); f = -1. if mir else 1.; x0 = cx + (-1.2 if k == 0 else .6 if k == 1 else 1.2) * f; ph = x0 / RA; W = stand(ph, -s * 15., RA - .14, 0. if s > 0 else np.pi) @ mat(np.diag([f, 1, 1.])); Rg.append((hs(k, sd), W, None)); q = f * s
            dx, dw, d1 = (5.2, 3.6, 16.) if k == 0 else (7.4, 3.0, 24.) if k == 1 else (5.6, 3.0, 23.); a = x0 + q * dx; sheet(a - dw / 2, a + dw / 2, 4.16, d1, .152, 'walk', (.84, .84, .84), .9)
            dx = -2.3 if k == 0 else 0. if k == 1 else -3.6; a = x0 + q * dx; sheet(a - .55, a + .55, 7.1, 13.2 if k < 2 else 14.6, .151, 'walk', (.95, .95, .95), .8)
            lx, ly = {0: (-1.62, -.12), 1: (-.82, -.12), 2: (-2.95, .68)}[k]; Lm.append(((x0 + q * lx, s * (15 + ly), .14 + .55 + 1.95), .9, None, -2.))
            for e in range(5):                                                   # bushes under the windows
                bxx = x0 + q * (-5.6 + 2.9 * e + g.uniform(-.4, .4)); 
                if abs(bxx - (x0 + q * dx)) < 1.1 or (k == 0 and q * (bxx - x0) > 2.6): continue
                P.append((f'bush{g.integers(3)}', (bxx, s * (13.9 if k != 1 else 11.6), .14), g.uniform(0, 6.3), g.uniform(.75, 1.15)))
            Rg.append((MB, stand((x0 + q * (dx + .95)) / RA, -s * 4.75, RA - .14, 0 if s > 0 else np.pi), None))
            if g.random() < .45: Rg.append((BIN, stand((x0 + q * (5.2 if k == 0 else 7.4) + 2.1) / RA, -s * 5.0, RA - .14, 0), None))
            if g.random() < .7: c = g.choice(len(CARC)); Rg.append((CAR[g.integers(2)], stand((x0 + q * (5.2 if k == 0 else 7.4 if k == 1 else 5.6)) / RA, -s * g.uniform(9.6, 11.), RA - .155, np.pi / 2 * (1 if g.random() < .5 else -1)), CARC[c]))
            xf = -hc + (2 * hc) * i / 4
            if i: Rg.append((FY, stand(xf / RA, -s * 27.5, RA - .14, np.pi / 2 * s), None))
            if g.random() < .5 and i in (1, 2): Rg.append((PKT, stand((xf + .3) / RA, -s * 7.5, RA - .14, 0), None))
            if g.random() < .38: SP = Mesh(); swimming(SP, 0, 0) ; F.add(SP, mat(p=(cx - 4, s * 30. if s > 0 else s * 30. - 4.2, 0)))
            for _ in range(3): P.append((f'tree{g.integers(4)}', (cx + g.uniform(-10, 10), s * g.uniform(29, 45), .14), g.uniform(0, 6.3), g.uniform(.8, 1.25)))
            if g.random() < .6: P.append((f'tree{g.integers(4)}', (cx + g.uniform(-9, 9), s * g.uniform(8.6, 10.), .14), g.uniform(0, 6.3), g.uniform(.6, .9)))
        Rg.append((FB, stand(-hc / RA, -s * 37.5, RA - .14, 0), None)); Rg.append((FB, stand(0., -s * 37.5, RA - .14, 0), None))
        for x in np.arange(-hc + 6, hc, 12.1): P.append((f'tree{g.integers(4)}', (x + g.uniform(-1, 1), s * 4.9, .14), g.uniform(0, 6.3), g.uniform(.75, 1.0)))
        for x in ((-34., 18.) if s > 0 else (-8., 44.)): Rg.append((LAMP, stand(x / RA, -s * 4.55, RA - .14, 0 if s > 0 else np.pi), None)); Lm.append(((x, s * (4.55 - 2.12), 7.2), 26., (0, 0, -1), .10))
        for x in (-hc + 1, -14.7, 18.): Rg.append((POLE, stand(x / RA, -s * 39., RA - .14, 0), None))
        for w in (-.95, -.35, .35, .95): F.tube([(x, s * 39. + w, 8.7 - .9 * (1 - (2 * ((x + h) / LC * 3 % 1) - 1) ** 2)) for x in np.linspace(-h, h, 37)], .012, 'dark', 4)
    Rg.append((SIGN_STOP, stand((hc - .8) / RA, 5.1, RA - .14, 0), None)); Rg.append((SIGN_STOP, stand((-hc + .8) / RA, -5.1, RA - .14, np.pi), None)); Rg.append((SIGN_ST, stand((hc - .5) / RA, -4.7, RA - .14, 0.), None))
    if special: Rg.append((SIGN_UP, stand(-26 / RA, 5.0, RA - .14, -np.pi / 2), None)); Rg.append((SIGN_3, stand(-16 / RA, -5.0, RA - .14, -np.pi / 2), None)); Rg.append((SIGN_25, stand(-44 / RA, 5.0, RA - .14, -np.pi / 2), None))
    if special: Rg.append((SIGN_FLAT, stand(-37.6 / RA, -7.9, RA - .14, -np.pi / 4), None))
    Rg.append((HYD, stand((hc - 9) / RA, -4.7, RA - .14, 0), None))
    if special: F.box((14 - 3.3, -2.7, .0), (14 + 3.3, 2.7, .03), 'carpet', step=.6, drop='z-')
    M = bend(F, RA)
    for o, W, c in Rg: M.add(o, W, c)
    pl = [(n, stand(x / RA, -y, RA - z, a) @ mat(k=k), (1, 1, 1)) for n, (x, y, z), a, k in P]; lm = [(cyl(x / RA, -y, RA - z), pw, None if d is None else local(x / RA)[2] * -1., cs) for (x, y, z), pw, d, cs in Lm]; return M, pl, lm
CARC = [(.55, .56, .58), (.10, .14, .20), (.62, .60, .50), (.20, .24, .16), (.75, .74, .70), (.16, .05, .05)]
def terraces(kind, lod=0):
    """steps up to both openings: walls with galleries of doors, streets, houses, woods"""
    g = np.random.default_rng(300 + kind); M, P, Lm = Mesh(), [], []; ph = np.pi / NA
    for s in (-1, 1):
        for t in range(1, len(TA)):
            z0, r = TA[t]; r0 = TA[t - 1][1]; z1 = TA[t + 1][0] if t + 1 < len(TA) else RA_OUT; H = r0 - r; L0, L = 2 * ph * r0, 2 * ph * r; D = z1 - z0
            W = Mesh(); a = X; n = -Y                                                    # wall: x along, facing -y (towards the valley), z up from the lower ground
            if t == 1: W.panel((-L0 / 2, 0, 0), (L0, 0, 0), (0, 0, H), 'brick', (.85, .85, .85), 1.); W.box((-L0 / 2, -.18, H - .02), (L0 / 2, .30, H + .9), 'concrete', step=1.6, drop='z-')
            elif t == len(TA) - 1: W.panel((-L0 / 2, 0, 0), (L0, 0, 0), (0, 0, H), 'wallpaper', step=1.6); W.box((-L0 / 2, -.10, 0), (L0 / 2, 0, .45), 'trim', step=2.); W.box((-L0 / 2, -.25, H - .35), (L0 / 2, 0, H), 'trim', step=2.)
            else:
                fl = max(1, int(H / 3.15)); fh = H / fl; nb = max(2, int(round(L0 / 5.4))); bw = L0 / nb
                for f in range(fl):
                    zf = f * fh; hh = fh; ops = []
                    for b in range(nb): x = b * bw; ops += [(x + .9, .02, x + 1.85, 2.10), (x + 2.7, .85, x + 4.3, 2.15)]
                    holes(W, (-L0 / 2, 0, zf), X, L0, hh, ops, 'wallpaper', step=2.2, dep=.08)
                    for b in range(nb):
                        x = -L0 / 2 + b * bw; put(W, DOORS[int(g.integers(3))], (x + .9, 0, zf + .02), X); on = g.random() < .34; put(W, WINS[int(g.integers(6))] if on else WIND, (x + 2.7, 0, zf + .85), X)
                        if b % 2 == 0: put(W, LANT, (x + 2.2, 0, zf + 1.95), X); Lm.append((t, s, (x + 2.2, -.12, zf + 1.95), .55))
                    W.box((-L0 / 2, -.03, zf), (L0 / 2, 0, zf + .16), 'trim', step=2.5, drop='z-')
                    if f: W.box((-L0 / 2, -1.45, zf - .16), (L0 / 2, 0, zf), 'concrete', step=1.4); W.tube([(x, -1.38, zf + 1.02) for x in np.linspace(-L0 / 2, L0 / 2, 12)], .028, 'steel', 6, (.35, .34, .30)); W.box((-L0 / 2, -1.40, zf + .10), (L0 / 2, -1.36, zf + .13), 'steel', (.35, .34, .30), step=3.); [W.box((x - .009, -1.39, zf), (x + .009, -1.372, zf + 1.0), 'steel', (.35, .34, .30), drop='z-z+') for x in np.arange(-L0 / 2, L0 / 2, .17 if t < 5 else .30)]
                W.box((-L0 / 2, -.30, H - .25), (L0 / 2, .30, H + .12), 'trim', step=2.); W.tube([(x, 0, H + 1.05) for x in np.linspace(-L0 / 2, L0 / 2, 12)], .03, 'steel', 6, (.35, .34, .30)); [W.box((x - .01, -.01, H + .1), (x + .01, .01, H + 1.05), 'steel', (.35, .34, .30), drop='z-z+') for x in np.arange(-L0 / 2, L0 / 2, .20)]
            B = bend(W, r0); T = rot(0) if s < 0 else rot(180, 'x'); 
            M.add(B, mat(p=(0, 0, -z0)) if s < 0 else mat(np.diag([1, 1, -1.]), (0, 0, z0)))
            Q = Mesh(); half = L / 2                                                   # ground of the terrace, y = distance from the wall top
            if t <= 4:
                Q.panel((-half, .3, 0), (L, 0, 0), (0, 2.7, 0), 'walk', step=1.6); Q.panel((-half, 3., 0), (L, 0, 0), (0, 5., 0), 'asphalt', step=1.7); Q.panel((-half, 8., 0), (L, 0, 0), (0, D - 8., 0), 'lawn', step=2.); nh = max(1, int(L / 21))
                for i in range(nh):
                    x = (i + .5) * L / nh - half; k = int(g.integers(3)); W2 = stand(x / r, 0., r, 0.) @ mat(np.diag([1. if g.random() < .5 else -1., 1, 1])); W2[2, 3] = -(11.5); put_house(M, hs(k, int(g.integers(12))), W2, s, z0)
                    P += [(t, s, f'tree{g.integers(4)}', (x + g.uniform(-9, 9), g.uniform(20.5, D - 1.), 0), g.uniform(0, 6.3), g.uniform(.7, 1.15)) for _ in range(2)] + [(t, s, f'bush{g.integers(3)}', (x + g.uniform(-6, 6), 10.4, 0), g.uniform(0, 6.3), 1.)]
                    if i % 2 == 0: M.add(LAMP, side(stand((x + 9) / r, -2.6, r, np.pi), s, z0)); Lm.append((t, s, (x + 9, 2.6 + 2.1, 7.2), 22., 1))
            else:
                Q.panel((-half, .3, 0), (L, 0, 0), (0, D - .3, 0), 'lawn', step=2.)
                if t < len(TA) - 1: P += [(t, s, f'tree{g.integers(4)}', (g.uniform(-half, half), g.uniform(2.5, max(3., D - 2.)), 0), g.uniform(0, 6.3), g.uniform(.6, 1.2)) for _ in range(int(L * D / 62))]
            M.add(bend(Q, r), mat(p=(0, 0, -z0)) if s < 0 else mat(np.diag([1, 1, -1.]), (0, 0, z0)))
    pl = [(n, side(stand(x / TA[t][1], -y, TA[t][1] - z, a) @ mat(k=k), s, TA[t][0]), (1, 1, 1)) for t, s, n, (x, y, z), a, k in P]; lm = []
    for q in Lm:
        t, s, (x, y, z), pw = q[:4]; r = TA[t][1] if len(q) > 4 else TA[t - 1][1]; W = side(np.block([[np.eye(3), cyl(x / r, -y, r - z)[:, None]], [np.zeros((1, 3)), 1]]), s, TA[t][0]); d = -local(x / r)[2] if len(q) > 4 else None; lm.append((W[:3, 3], pw, d, .10 if len(q) > 4 else -2.))
    return M, pl, lm
def side(W, s, z0): return (mat(p=(0, 0, -z0)) if s < 0 else mat(np.diag([1, 1, -1.]), (0, 0, z0))) @ W
def put_house(M, o, W, s, z0): M.add(o, side(W, s, z0))
def rim(): M = Mesh(); a = np.linspace(0, 2 * np.pi, 145); return M
DOORS = [door(.95, 2.08, c).one() for c in ((.30, .05, .04), (.10, .16, .13), (.42, .30, .14))]; WINS = [window(1.6, 1.3, i % 6, .75 + .1 * i, (2, 2)).one() for i in range(6)]; WIND = window(1.6, 1.3, 0, 0., (2, 2)).one(); LANT = lantern().one(); LAMP = lamp().one(); POLE = pole().one(); MB = mailbox().one(); HYD = hydrant().one(); BIN = bin_().one(); FB = fence(LC / 2 - 4., seed=1).one(); FY = fence(10., seed=2).one(); PKT = pickets(16.).one()
SIGN_STOP = sign(0, .76, .76, 2.1, 'oct').one(); SIGN_UP = sign(1, .76, .76, 1.9).one(); SIGN_3 = sign(2, .62, .62, 1.75).one(); SIGN_25 = sign(3, .6, .6, 1.9).one(); SIGN_FLAT = sign(14, .85, .85, .72).one(); SIGN_ST = sign(12, .9, .9, 2.4).one(); CAR = [old('car:sedan'), old('car:wagon')]
if __name__ == '__main__':
    import time; t = time.time(); M, P, L = valley(0, True); print('valley', M.tris, M.k, len(P), len(L), round(time.time() - t, 1)); t = time.time(); M, P, L = terraces(0); print('terraces', M.tris, M.k, len(P), len(L), round(time.time() - t, 1))
