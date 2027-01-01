"""rooms.py: room(p) the room of pair p (1..4), corridor(p), leaves(p) its outer door. All in the frame of the room: both twins are the same mesh put down twice."""
import numpy as np
from parts import *; from dim import *
LOOKS = {1: dict(wall='tw', floor='floor', ceil='ceil', cw=W1, cf=W1, cc=W1, side='sm', bot='mo', cs=W1, cb=W1, band='ta'), 2: dict(wall='tw', floor='floor', ceil='ceil', cw=(1., .985, .94), cf=W1, cc=W1, side='sm', bot='mo', cs=W1, cb=W1, band='ta'),
         3: dict(wall='sm', floor='mo', ceil='sm', cw=(.20, .42, .74), cf=(.55, .72, .95), cc=(.12, .27, .52), side='mo', bot='mo', cs=(.70, .9, 1.), cb=(.70, .9, 1.), band=None), 4: dict(wall='sm', floor='floor', ceil='ceil', cw=(.30, .42, .42), cf=(.46, .52, .52), cc=(.26, .29, .29), side='sm', bot='mo', cs=(.36, .52, .52), cb=(.46, .64, .64), band=None)}
def frame_box(q, x0, x1, z0, z1, y0, y1, f=.14, sill=0., m='frame', st=.35, floor=True):
    """lining of an opening x0..x1, z0..z1 through a wall that goes from y0 to y1"""
    M = q.M; M.box((x0 - f, y0, z0), (x0, y1, z1 + f), m, step=st, drop='z-'); M.box((x1, y0, z0), (x1 + f, y1, z1 + f), m, step=st, drop='z-'); M.box((x0, y0, z1), (x1, y1, z1 + f), m, step=st, drop='x-x+')
    if sill: M.box((x0, y0, z0), (x1, y1, z0 + sill), m, step=st, drop='x-x+z-')
    elif floor: q.sheet((x0, y0, z0), X * (x1 - x0), Y * (y1 - y0), 'ta', Z)
def glass(q, o, a, b): q.M.panel(o, a, b, 'glass', W1, None)
def scale_arm(q):
    x, y, z = SCALE; M = q.M; M.bev((-HW, y - .07, z - .05), (-HW + .018, y + .07, z + .19), 'iron', .006); M.tube([(-HW + .01, y, z + .10), (x + .03, y, z + .10)], .016, 'iron', 12); M.tube([(-HW + .01, y, z - .02), (x - .30, y, z + .09)], .010, 'iron', 10); M.tube([(x, y, z + .095), (x, y, z + .03), (x + .018, y, z + .008), (x + .010, y, z - .012), (x - .012, y, z - .010)], .0075, 'iron', 10); [M.lathe([(.012, 0), (.012, .008), (0, .010)], 'steel', 10, (-HW + .018, y + a, z + b), ax=(Y, Z, X)) for a in (-.05, .05) for b in (-.03, .165)]
def rose(q, x, y, h, m='chrome'): q.M.lathe([(.062, 0), (.062, -.012), (.030, -.030), (.012, -.034), (0, -.034)][::-1], m, 24, (x, y, h))
def room(p):
    q = Q(100 + p); M = q.M; K = LOOKS[p]; a, b, c, d, dp = POOL[p]; tilt = A30 if p == 2 else 0.; W2 = 2 * HW
    q.plate((-HW, 0, 0), X, Y, W2, RL, K['floor'], Z, [(a + HW, c, b + HW, d)], K['cf']); q.plate((-HW, 0, RH), X, Y, W2, RL, K['ceil'], -Z, (), K['cc'])
    back = (-3.9, 3.9, 2.9); q.plate((-HW, 0, 0), X, Z, W2, RH, K['wall'], Y, [(back[0] - .14 + HW, 0, back[1] + .14 + HW, back[2] + .14)], K['cw'])
    front = {1: (-1.7, 1.7, 0., 2.9), 2: (-3.9, 3.9, 0., 3.2), 3: None, 4: (-3.9, 3.9, .55, 3.0)}[p]
    if front: x0, x1, z0, z1 = front; q.plate((-HW, RL, 0), X, Z, W2, RH, K['wall'], -Y, [(x0 - .14 + HW, z0 - (.14 if z0 else 0), x1 + .14 + HW, z1 + .14)], K['cw']); frame_box(q, x0, x1, z0, z1, RL - .02, PLANE, sill={1: 0., 2: .10, 4: 0.}[p], floor=p != 4)
    if p == 4: M.box((x0 - .14, RL - .02, z0 - .14), (x1 + .14, PLANE, z0), 'frame', step=.35, drop='')
    if p == 2: glass(q, (x0, RL + .03, .10), X * (x1 - x0), Z * (z1 - .10)); [M.box((x - .02, RL + .01, .10), (x + .02, RL + .05, z1), 'white', step=1., drop='z-z+') for x in (-1.95, 0., 1.95)]
    if p == 4: glass(q, (x0, RL + .03, z0), X * (x1 - x0), Z * (z1 - z0)); [M.box((x - .02, RL + .01, z0), (x + .02, RL + .05, z1), 'iron', step=1., drop='z-z+') for x in (-1.3, 1.3)]
    if p == 1: glass(q, (x0, PLANE - .06, .06), X * (x1 - x0), Z * 1.0); M.tube([(x0, PLANE - .06, 1.08), (x1, PLANE - .06, 1.08)], .026, 'chrome', 16, caps=False); [M.box((x - .02, PLANE - .085, 0), (x + .02, PLANE - .035, 1.07), 'chrome') for x in (x0 + .03, -.57, .57, x1 - .03)]
    if p == 3:                                                                  # round opening: a plate cut out in fans, a short pipe behind it
        R, cz = 1.6, 1.85; n = 64; t = np.linspace(0, 2 * np.pi, n + 1); O = np.stack([np.cos(t) * R, 0 * t + RL, cz + np.sin(t) * R], 1); hx, hz0, hz1 = 1.8, .05, RH; k = 1 / np.maximum(np.abs(np.cos(t)) / hx, np.where(np.sin(t) > 0, np.sin(t) / (hz1 - cz), -np.sin(t) / (cz - hz0))); S_ = np.stack([np.cos(t) * k, 0 * t + RL, cz + np.sin(t) * k], 1); P = np.concatenate([O, S_]); i = np.arange(n); I = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)]); g = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] < 0; M.raw(P, -Y, P[:, [0, 2]], I if g else I[:, ::-1], K['wall'], K['cw'])
        for sx in (-1, 1):
            for sz, zz in ((-1, hz0), (1, hz1)): v = np.array((sx * hx, RL, zz)); th = np.arctan2(zz - cz, sx * hx) % (2 * np.pi); j = int(np.floor(th / (2 * np.pi) * n)); T = [S_[j], S_[j + 1], v]; f = np.cross(T[1] - T[0], T[2] - T[0])[1] < 0; M.raw(T if f else T[::-1], -Y, np.array(T if f else T[::-1])[:, [0, 2]], [[0, 1, 2]], K['wall'], K['cw'])
        q.plate((-HW, RL, 0), X, Z, W2, RH, K['wall'], -Y, [(HW - hx, hz0, HW + hx, hz1)], K['cw']); m = 48; t = np.linspace(0, 2 * np.pi, m + 1); ys = np.array([RL - .03, RL + .1, RL + .25, PLANE + .1]); P = np.array([(np.cos(u) * R, y, cz + np.sin(u) * R) for y in ys for u in t]); Nn = np.array([(-np.cos(u), 0, -np.sin(u)) for y in ys for u in t]); U = np.array([(u * R, y) for y in ys for u in t]); k = (np.arange(3)[:, None] * (m + 1) + np.arange(m)).ravel(); I = np.concatenate([np.stack([k, k + m + 1, k + m + 2], 1), np.stack([k, k + m + 2, k + 1], 1)]); g = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]) @ Nn[0] > 0; M.raw(P, Nn, U, I if g else I[:, ::-1], 'frame'); M.tube([(np.cos(u) * (R + .05), RL - .01, cz + np.sin(u) * (R + .05)) for u in np.linspace(0, 2 * np.pi, 73)[:-1]], .05, 'chrome', 14, closed=True)
        [M.lathe([(.032, 0), (.032, .012), (.018, .022), (0, .022)], 'chrome', 14, (np.cos(u) * (R + .22), RL, cz + np.sin(u) * (R + .22)), ax=(X, Z, -Y)) for u in np.linspace(0, 2 * np.pi, 17)[:-1] if cz + np.sin(u) * (R + .22) > .08]
        [M.box((-HW, RL + .13, z - .02), (-1.62, RL + .32, z + .02), 'steel') for z in ()]
    q.plate((-HW, 0, 0), Y, Z, RL, RH, K['wall'], X, (), K['cw']); q.plate((HW, 0, 0), Y, Z, RL, RH, K['wall'], -X, (), K['cw'])
    # the open side towards the corridor: a way in on the left, a glass wall before the pool
    frame_box(q, back[0], back[1], 0., back[2], -WT - .02, .02); M.box((-1.5, -WT - .02, 0), (-1.3, .02, back[2]), 'frame', step=.35, drop='z-z+'); M.box((-1.3, -WT - .02, 0), (back[1], .02, .10), 'frame', step=.35, drop='x-x+z-'); glass(q, (-1.3, -.20, .10), X * (back[1] + 1.3), Z * (back[2] - .10)); [M.box((x - .018, -.22, .10), (x + .018, -.18, back[2]), 'white' if p < 4 else 'iron', step=1., drop='z-z+') for x in ((1.3,) if p != 2 else ())]
    if K['band']:
        for z0, z1 in ((1.18, 1.34),): M.box((-HW, 0, z0), (-HW + .008, RL, z1), K['band'], step=.6, drop='x-'); M.box((HW - .008, 0, z0), (HW, RL, z1), K['band'], step=.6, drop='x+'); [M.box((s0, RL - .008, z0), (s1, RL, z1), K['band'], step=.6, drop='y+') for s0, s1 in ((-HW + .008, -1.84), (1.84, HW - .008))] if p == 1 else None
    for x, y in LAMPS[p]: rose(q, x, y, RH, 'chrome' if p < 4 else 'iron')
    scale_arm(q); f = lean(tilt)
    if p in (1, 2):
        basin(q, a, b, c, d, dp, K['side'], K['bot'], K['cs'], K['cb'], lanes=1 if p == 1 else 2, cop='xXyY' if p == 1 else 'x', lad=[('x', 2.6)] + ([('X', 6.0)] if p == 1 else []), lamps=2 if p == 1 else 0)
        for x, y in ((-3.0, 1.9), (-3.0, 5.0)): tube_light(q, x, y, RH, Y, NEON * 8.5, wid=.5)
        tube_light(q, 1.2 if p == 1 else 3.3, 4.4 if p == 1 else 5.9, RH, Y, NEON * 5.5, wid=.5)
        for y in np.arange(1.0, 4.3, .55): hook(M, (-HW, y, 1.66), X)
        for k, (y, col) in enumerate(((1.55, (.95, .95, .92)), (3.2, (.20, .52, .60)), (3.75, (.95, .95, .92)))): towel(M, (-HW + .062, y, 1.665), pull(tilt), Y, .46, .86, col, 7 + k, (.02, 0, 0))
        bench(M, (-HW + .40, 4.75, 0), -Y, 1.9) if False else None; vent(q, (-HW, 7.95, 2.55), Y, Z, .7, .32)
        if p == 1: plate_sign(q, 1, (-3.0, RL, 1.95), X, Z, .62); plate_sign(q, 4, (3.0, RL, 1.95), X, Z, .62); vent(q, (HW, 6.6, 3.05), -Y, Z, .8, .32)
        else: vent(q, (HW, 2.2, 3.12), -Y, Z, .8, .32); plate_sign(q, 1, (HW, 6.6, 2.45), -Y, Z, .62)
    if p == 2:                                                                  # lamps under water, on the wall that the water leans on
        for y in (1.5, 4.5, 7.5): pot(q, (b - .012, y, -.62), -X, Y, .13, np.array((.72, .96, 1.)) * 42.)
    if p == 3:
        basin(q, a, b, c, d, dp, K['side'], K['bot'], K['cs'], K['cb'], lad=[('x', 2.4)], lamps=2, col=(.55, .85, 1.), power=60.)
        for y in (2.3, 4.5, 6.7): pot(q, (HW - .004, y, 2.05), -X, Y, .24, np.array((1.05, .96, .80)) * 42.); pot(q, (-HW + .004, y, 2.45), X, -Y, .24, np.array((1.05, .96, .80)) * 42.) if y != 6.7 else None
        for y in (1.1, 3.4, 5.6, 7.9): M.tube([(-HW + .03, y, 0), (-HW + .03, y, RH - .03), (HW - .03, y, RH - .03), (HW - .03, y, 0)], .055, 'frame', 10, caps=False)
        tube_light(q, -2.7, 4.3, RH, Y, COOL * 6., wid=.4, ln=2.4)
    if p == 4:
        basin(q, a, b, c, d, dp, K['side'], K['bot'], K['cs'], K['cb'], lad=[('x', 2.4)], lamps=2, col=(.30, .95, .90), power=44.)
        for y in np.arange(1.0, 3.8, .55): hook(M, (-HW, y, 1.66), X)
        towel(M, (-HW + .062, 2.1, 1.665), -Z, Y, .40, .90, (.42, .46, .46), 5, (.02, 0, 0)); fl, zb = 5.0, 2.35; A = Mesh()          # the lamp whose light bends, clamped to an arm; the ring it is aimed at
        A.lathe([(0, -.36), (.030, -.36), (.034, -.35), (.034, -.10), (.046, -.05), (.062, -.02), (.066, 0), (.066, .012), (.058, .012)], 'iron', 28); A.lathe([(.036, -.30), (.038, -.29), (.038, -.16), (.036, -.15)], 'yel', 28); A.lathe([(.058, .004), (0, .006)], 'hot', 28, c=(4, 4, 4)); M.add(A, aff(Y, Z, X, (-3.45, fl, zb))); M.bev((-HW, fl - .06, zb - .10), (-HW + .018, fl + .06, zb + .10), 'iron', .006); M.tube([(-HW + .01, fl, zb), (-3.78, fl, zb)], .014, 'iron', 10); M.lathe([(.040, -.02), (.044, -.018), (.044, .018), (.040, .02)], 'steel', 24, (-3.66, fl, zb), ax=(Y, Z, X)); B = Mesh()
        for r0, r1, m_, c_ in ((.40, .47, 'gloss', (.85, .88, .85)), (.20, .27, 'gloss', (.85, .88, .85)), (0., .06, 'gloss', (.80, .10, .06))): B.disc((0, 0, .004), r1, m_, 48, c_, 1, r0)
        M.add(B, aff(-Y, Z, -X, (HW, fl, zb))) if np.linalg.det(np.stack([-Y, Z, -X], 1)) > 0 else M.add(B, aff(Y, Z, -X, (HW, fl, zb))); vent(q, (-HW, 7.95, 2.55), Y, Z, .7, .32)
    if p == 4: M.box((-3.9, RL + .055, 2.84), (3.9, RL + .08, 3.0), 'iron', step=1.); pot(q, (-HW + .004, 6.05, 2.96), X, Y, .075, np.array((1.1, .80, .50)) * 170.)
    if p == 4: q.lamp((HW - .03, 5.0, 2.35 - .0284 * 7.5 ** 2), Z * .16, Y * .16, np.array((1., .95, .82)) * 26.)   # what the bent light sends back from the wall
    # lamps that hang: only their light is kept here, the lamps themselves are loose things
    for x, y in LAMPS[p]: globe_lamp(q, np.array((x, y, RH)) + (f @ -Z) * CORD[p], .16, NEON * (30. if p < 3 else 24. if p == 3 else 26.), f @ Z)
    return q
def leaves(p):
    """parts of the outer door, where they stand when it is shut: name -> mesh"""
    o = {}
    if p == 1:
        for s, n in ((-1, 'L'), (1, 'R')):
            M = Mesh(); x0, x1 = (-1.73, -.004) if s < 0 else (.004, 1.73); M.bev((x0, 9.16, .012), (x1, 9.24, 2.93), 'gloss', .012, (.70, .80, .80)); w = x1 - x0
            for k in range(3): z = .22 + k * .90; M.bev((x0 + .16, 9.142, z), (x1 - .16, 9.17, z + .74), 'gloss', .010, (.76, .86, .86))
            M.box((-.02 if s < 0 else .004, 9.150, .02), (-.004 if s < 0 else .02, 9.17, 2.92), 'rubber'); hx = -.11 if s < 0 else .11; M.tube([(hx, 9.16, .86), (hx, 9.09, .86), (hx, 9.09, 1.30), (hx, 9.16, 1.30)], .013, 'chrome', 12); o[f'leaf1{n}'] = M
    if p == 2:
        for k in range(4):
            M = Mesh(); x0 = -3.93 + 1.965 * k; x1 = x0 + 1.965; nz = 33; h = 3.30; z = np.linspace(0, h, nz * 6 + 1); ph = (z / (h / nz)) % 1; y = 9.20 - .022 * np.abs(np.sin(np.pi * z / (h / nz))) ** .6; dz = np.gradient(y, z); P = np.concatenate([np.stack([0 * z + x, y, z], 1) for x in np.linspace(x0 + .006, x1 - .006, 5)]); Nn = np.concatenate([np.stack([0 * z, 0 * z - 1, dz], 1)] * 5); U = P[:, [0, 2]]; m = len(z); q_ = (np.arange(4)[:, None] * m + np.arange(m - 1)).ravel(); I = np.concatenate([np.stack([q_, q_ + m, q_ + m + 1], 1), np.stack([q_, q_ + m + 1, q_ + 1], 1)]); g = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] < 0; M.raw(P, unit(Nn), U, I if g else I[:, ::-1], 'gloss', (.80, .88, .88)); M.bev((x0 + .006, 9.165, .0), (x1 - .006, 9.23, .085), 'steel', .008); M.box((x0 + .01, 9.17, -.012), (x1 - .01, 9.225, .0), 'rubber'); M.box((x0 + .006, 9.225, 0), (x1 - .006, 9.23, h), 'gloss', (.4, .44, .44)); [M.box((x - .010, 9.150, 0), (x + .010, 9.225, h), 'white', step=1.1) for x in (x0 + .012, x1 - .012)]; o[f'leaf2{k}'] = M
    if p == 3:                                                                  # a disc that rolls aside; its middle is its origin
        M = Mesh(); R = 1.69; e = (X, Z, -Y); M.lathe([(R, -.05), (R, .05), (R - .10, .062), (R - .14, .035), (.46, .035), (.42, .075), (.20, .09), (0, .09)], 'gloss', 72, c=(.80, .86, .88), ax=e); M.lathe([(0, -.05), (R, -.05)], 'gloss', 72, c=(.4, .44, .46), ax=e)
        for k in range(8): A = Mesh(); A.bev((.40, -.045, .02), (R - .12, .045, .085), 'gloss', .014, (.86, .91, .92)); M.add(A, aff(X, Z, -Y) @ rot(k * 45.))
        [M.lathe([(.030, .05), (.030, .078), (.016, .086), (0, .086)], 'chrome', 12, (np.cos(u) * (R - .06), 0, np.sin(u) * (R - .06)), ax=e) for u in np.linspace(0, 2 * np.pi, 25)[:-1]]; M.tube([(np.cos(u) * .33, -.13, np.sin(u) * .33) for u in np.linspace(0, 2 * np.pi, 41)[:-1]], .017, 'chrome', 12, closed=True); [M.tube([(0, -.09, 0), (np.cos(u) * .33, -.13, np.sin(u) * .33)], .012, 'chrome', 10) for u in np.linspace(0, 2 * np.pi, 6)[:-1]]; o['leaf3'] = M
    if p == 4:                                                                  # one blade; its long middle line is its origin
        M = Mesh(); M.bev((-3.895, -.010, -.112), (3.895, .010, .112), 'gloss', .009, (.23, .26, .27)); o['blade'] = M
    return o
BLADES = np.arange(.55 + .1, 3.0, .2)                                         # heights of the blades
def corridor(p):
    q = Q(200 + p); M = q.M; dark = p == 4; L_ = X1C - X0C; y0, y1 = -WT - CD, -WT; look = {1: ('tw', 'floor', 'ceil', W1, W1, W1), 2: ('tw', 'floor', 'ceil', (1., .97, .88), W1, W1), 3: ('sm', 'mo', 'sm', (.20, .42, .74), (.55, .72, .95), (.12, .27, .52)), 4: ('sm', 'floor', 'ceil', (.30, .42, .42), (.46, .52, .52), (.26, .29, .29))}[p]; w_, f_, c_, cw, cf, cc = look; tilt = A30 if p == 2 else 0.
    q.plate((X0C, y0, 0), X, Y, L_, CD, f_, Z, (), cf); q.plate((X0C, y0, CH), X, Y, L_, CD, c_, -Z, (), cc); q.plate((X0C, y0, 0), X, Z, L_, CH, w_, Y, (), cw); q.plate((X0C, y1, 0), X, Z, L_, CH, w_, -Y, [(o - 4.04 - X0C, 0, o + 4.04 - X0C, 3.04) for o in (0., PITCH)], cw)
    for x, s in ((X0C, 1), (X1C, -1)):
        q.plate((x, y0, 0), Y, Z, CD, CH, w_, X * s, [(DYC - DHW - .14 - y0, 0, DYC + DHW + .14 - y0, DHH + .14)], cw); a, b = sorted((x + .02 * s, x - DTH * s))
        for lo, hi in (((a, DYC - DHW - .14, 0), (b, DYC - DHW, DHH + .14)), ((a, DYC + DHW, 0), (b, DYC + DHW + .14, DHH + .14)), ((a, DYC - DHW, DHH), (b, DYC + DHW, DHH + .14))): M.box(lo, hi, 'frame', step=.35, drop='z-')
        q.sheet((a, DYC - DHW, 0), X * (b - a), Y * 2 * DHW, 'ta', Z)
    if p < 3:
        band = lambda xa, xb, y, s: M.box((xa, min(y, y + .008 * s), 1.18), (xb, max(y, y + .008 * s), 1.34), 'ta', step=.6, drop='y-' if s > 0 else 'y+'); band(X0C, X1C, y0, 1); [band(a, b, y1, -1) for a, b in ((X0C, -4.04), (4.04, PITCH - 4.04), (PITCH + 4.04, X1C))]
    for k in range(5):
        x = -4.6 + 4.6 * k
        if p < 3: tube_light(q, x, DYC, CH, X, NEON * 7.5, wid=.5)
        elif p == 3: tube_light(q, x, DYC, CH, X, COOL * 5., wid=.3, ln=1.8)
        else: pot(q, (x, y0 + .004, 2.4), Y, X, .09, np.array((1.1, .62, .32)) * 60.)
    for x in (0., PITCH):
        bench(M, (x - 1.2, y0 + .02, 0), X, 2.4, c=(1.1, .86, .58) if p < 4 else (.5, .4, .3)) if p != 3 else None
        for k in range(5): hook(M, (x - 1.1 + .55 * k, y0, 1.72), Y)
        if p != 3: [towel(M, (x - 1.1 + .55 * k, y0 + .06, 1.725), pull(tilt), X, .46, .86, col if not dark else np.array(col) * .45, 11 + k, (0, .03, 0)) for k, col in ((0, (.95, .95, .92)), (3, (.86, .42, .30)))]
    for x in (4.6, X0C + 1.3, X1C - 1.3): vent(q, (x, y0, 2.62), -X, Z, .9, .30)
    pc = ((.90, .90, .88), (.22, .50, .60)) if p < 3 else ((.16, .30, .50),) * 2 if p == 3 else ((.16, .17, .17),) * 2
    for k, (y, z, r) in enumerate(((y0 + .13, CH - .14, .060), (y0 + .30, CH - .11, .038))): M.tube([(X0C, y, z), (X1C, y, z)], r, 'gloss', 16, pc[k], caps=False); [M.lathe([(r * 1.0, -.03), (r * 1.22, -.03), (r * 1.22, .03), (r, .03)], 'steel', 16, (x, y, z), ax=(Y, Z, X)) for x in np.arange(X0C + .9, X1C, 2.3)]
    if p != 3: M.box((X0C + .5, y0 + .52, .001), (X1C - .5, y0 + .60, .004), 'steel', step=2.); [M.box((x, y0 + .525, .0042), (x + .012, y0 + .595, .0046), 'rubber') for x in np.arange(X0C + .55, X1C - .55, .05)]
    return q
if __name__ == '__main__':
    for p in range(1, 5): a, b = room(p), corridor(p); print(p, 'room', a.M.tris, len(a.L), 'corridor', b.M.tris, len(b.L), {k: v.tris for k, v in leaves(p).items()})
