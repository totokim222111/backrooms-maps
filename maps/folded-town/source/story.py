"""story.py: where every piece of the town, the lamps, the red car and the camera are at second t. things(t) -> (instances, lamps); cam(t) -> (pos, right, up, forward); look(t) -> numbers for the picture"""
import os, pickle, functools, numpy as np, dim; from kit import mat, rot, aff, X, Y, Z
import bake; FPS = 24; BX = 48.; L = dim.L; G = dim.G; D3 = np.diag([1., 1, -1, 1]); PM = np.eye(4)[:, [1, 0, 2, 3]]; MX = np.diag([-1., 1, 1, 1])
tr = lambda x=0., y=0., z=0.: mat(None, (x, y, z)); sm = dim.sm; ramp = dim.ramp
# ---- seconds
DARK = 340.; REW = 343.5; MOVE = 374.; END = 383.; U0 = 360.                            # lights out, the way back at full speed, the town opens again; from MOVE on it rests, then the first fold begins again, so the last picture is the first one
def angles(t):
    if t >= U0: return dict(a1=90 - 28 * ramp(t, 366.5, MOVE + 1.) + 28 * ramp(t - END, -4., 9.), a2=90 * (1 - ramp(t, 362.2, 371.0)), a3=90 * (1 - ramp(t, 361.0, 367.0)), A=[90 * (1 - ramp(t, 359.6, 366.4)), 90., 90., 90., 0.])
    return dict(a1=62 + 28 * ramp(t, -4., 9.), a2=90 * ramp(t, 8., 40.), a3=90 * ramp(t, 24., 47.), A=[90 * ramp(t, 47., 71.), 90., 90., 90., 0.])
FOLD = [90., 90., 90., 90., 0.]; FR = [M @ PM for M in dim.frames(FOLD)]                   # leg n: (x, s, h) -> world, everything folded
# ---- the way: straight on every leg, a bend over every crease
EYE = 1.62; RB = [0, 3.0, 2.9, 3.2, 2.5, 2.2]
def way():
    P, R, S_, N = [], [], [], []; d = .05
    for n in range(6):
        a = (12. if n == 0 else RB[n]); b = L[n] - RB[n + 1] if n < 5 else 32.6
        for s in np.arange(a, b, d): P.append((FR[n] @ (0, s, EYE, 1))[:3]); R.append((n, 0.)); S_.append(s)
        if n < 5:
            p0 = (FR[n] @ (0, b, EYE, 1))[:3]; p2 = (FR[n + 1] @ (0, RB[n + 1], EYE, 1))[:3]; q = L[n] - EYE * dim.S[n + 1]; c = (FR[n] @ (0, q, EYE, 1))[:3]; u = np.linspace(0, 1, 400)[:, None]; B = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * c + u * u * p2; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]
            for q in np.arange(0, l[-1], d): k = np.interp(q, l, u[:, 0]); P.append([np.interp(q, l, B[:, i]) for i in range(3)]); R.append((n, k)); S_.append(b + k)
    return np.array(P), R, np.array(S_), d
WP, WR, WS, WD = way(); WL = len(WP) * WD
@functools.lru_cache(None)
def at(n, s):                                                              # length of the way at place s of leg n
    i = [k for k, (m, u) in enumerate(WR) if m == n and u == 0.]; return i[int(np.argmin(np.abs(WS[i] - s)))] * WD
KEY = [(0, at(0, 12.)), (9, at(0, 17.5)), (26, at(0, 33.)), (47, at(0, 55.)), (60, at(0, 64.)), (72, at(0, 76.)), (78.5, at(1, 5.)), (112, at(1, 54.)), (150, at(1, 112.)), (164, at(1, 131.)), (171, at(1, 136.5)), (179, at(2, 4.)), (184, at(2, 8.5)), (216, at(2, 55.)), (228, at(2, 70.5)), (234, at(3, 4.)), (264, at(3, 42.5)), (270, at(4, 4.)), (296, at(4, 36.)), (302, at(5, 4.)), (326, at(5, 29.)), (334, at(5, 32.4)), (345, at(5, 32.5))]
def hermite(K):
    t = np.array([k[0] for k in K], float); v = np.array([k[1] for k in K], float); h = np.diff(t); d = np.diff(v) / h; m = np.r_[d[0], [0 if d[i] * d[i + 1] <= 0 else 3 * (h[i] + h[i + 1]) / ((2 * h[i + 1] + h[i]) / d[i] + (h[i + 1] + 2 * h[i]) / d[i + 1]) for i in range(len(d) - 1)], d[-1]]
    def f(x): x = float(np.clip(x, t[0], t[-1])); i = min(int(np.searchsorted(t, x, 'right')) - 1, len(h) - 1); u = (x - t[i]) / h[i]; return v[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + v[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)
    return f
fwd = hermite(KEY); BACK = hermite([(REW, at(5, 32.5)), (REW + 1.2, at(5, 30.)), (346.4, at(5, 6.)), (347.5, at(4, 34.)), (349.2, at(4, 6.)), (350.3, at(3, 41.)), (352.0, at(3, 7.)), (353.2, at(2, 68.)), (355.4, at(2, 12.)), (356.5, at(1, 134.)), (359.6, at(1, 14.)), (361.0, at(0, 74.)), (364.5, at(0, 42.)), (369., at(0, 17.)), (MOVE, at(0, 12.))])
walk = lambda t: BACK(t) if t >= REW else fwd(t)
# place across the leg, and how high one looks before and behind every crease: both go with the way, not with the clock
XK = hermite([(0, -6.3), (at(0, 76.), -6.2), (at(1, 30.), -6.2), (at(1, 78.), -2.4), (at(1, 112.), 0.), (at(3, 20.), -.5), (at(4, 20.), 0.), (at(5, 40.), 0.)])
RISE = [(9., 40.), (1.4, 26.), (4.5, -24.), (5., 34.), (3., 0.)]           # per crease: how many metres before it the look begins to turn, and how far
CR = [(at(n, L[n] - RB[n + 1]), at(n + 1, RB[n + 1])) for n in range(5)]
def rise(w):
    p = 0.
    for n, (m, q) in enumerate(RISE):
        c, e = CR[n]
        if c - m < w < c + .001: p += q * float(sm((w - c + m) / m))
        elif c <= w < e + 1.5: p += q * (1 - float(sm((w - c) / (e + 1.5 - c))))
    return p
YAW = hermite([(0, 13), (8, 17), (18, 10), (30, -6), (40, -16), (47, -4), (58, 8), (76, 4), (84, 8), (94, 20), (104, 10), (116, -10), (130, 6), (150, 0), (164, -14), (170, 4), (176, 22), (182, 0), (196, -9), (208, 10), (222, 0), (236, 0), (245, 14), (253, -12), (262, 0), (276, 6), (286, -8), (296, 0), (305, -16), (314, 18), (324, 0), (331, 4), (338, 16), (REW, 16), (REW + 1.5, 0), (356, 0), (362, -4), (367, 4), (MOVE, 13)])
PIT = hermite([(0, 17), (9, 22), (18, 32), (30, 38), (42, 34), (49, 14), (58, 14), (68, 16), (80, 16), (94, 32), (106, 18), (120, 26), (138, 14), (160, 4), (170, 2), (176, 4), (185, 6), (194, 24), (206, 16), (222, 0), (236, 4), (247, 20), (256, 12), (264, 4), (274, 10), (290, 6), (300, 4), (318, 2), (328, -4), (338, -14), (REW, -14), (REW + 1.5, 4), (356, 8), (360, 14), (364, 30), (369, 30), (MOVE, 17)])
def slerp(A, B, k):
    R = A.T @ B; a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-6: return A
    w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(a)); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); return A @ (np.eye(3) + np.sin(a * k) * K + (1 - np.cos(a * k)) * K @ K)
def ycp(R, yaw, pit, roll=0.):                                             # R columns: right, forward, up
    r, f, u = R.T; a, b, c = np.radians([yaw, pit, roll]); f1 = f * np.cos(a) + r * np.sin(a); r1 = r * np.cos(a) - f * np.sin(a); f2 = f1 * np.cos(b) + u * np.sin(b); u2 = u * np.cos(b) - f1 * np.sin(b); return r1 * np.cos(c) + u2 * np.sin(c), u2 * np.cos(c) - r1 * np.sin(c), f2
def sway(t): s = lambda f, p: np.sin(2 * np.pi * f * t + p); return .30 * s(.21, 0) + .18 * s(.47, 1.1) + .10 * s(.93, 2.), .26 * s(.17, .7) + .15 * s(.39, 2.2) + .08 * s(1.03, .4), .22 * s(.13, 1.9) + .10 * s(.31, .2)
def cam(t):
    sy, sp, sr = sway(t)
    w = np.clip(walk(t) / WD, 0, len(WP) - 1.001); i = int(w); u = w - i; j = min(i + 1, len(WP) - 1); P = WP[i] * (1 - u) + WP[j] * u; n, k = WR[i]; n2, k2 = WR[j]; k_ = k if n2 != n or k2 < k else k * (1 - u) + k2 * u
    R = FR[n][:3, :3] if k_ == 0 else slerp(FR[n][:3, :3], FR[n + 1][:3, :3], float(k_ * k_ * (3 - 2 * k_))); v = (walk(t + .02) - walk(t - .02)) / .04; v = min(abs(v), 1.) if t < REW else 0.; w_ = walk(t); ph = 2 * np.pi * w_ / 1.45; bob = .012 * np.sin(ph) * v; x, y, z = ycp(R, YAW(t) + sy, PIT(t) + rise(w_) * (1. if t < REW else .35) + sp, sr + .25 * np.sin(ph / 2) * v); return P + X * XK(w_) + R[:, 2] * bob, x, y, z
# ---- pieces: name -> its own lamps and cars
@functools.lru_cache(None)
def info(n):
    LP, CARS, _ = pickle.load(open(f'data/{n}.pkl', 'rb')); L_ = bake.lamps_of(LP); return L_, [(c[0], np.asarray(c[1]), c[2] if len(c) > 2 else 1., c[3] if len(c) > 3 else 0) for c in CARS]
PIECES = ['block1', 'block2', 'block3', 'block4', 'low', 'high', 'cube', 'arcade', 'morph']
TINT = [(1, 1, 1), (.55, .62, .75), (.85, .55, .40), (.45, .50, .42), (.95, .92, .85), (.35, .33, .32)]
C90 = np.linalg.inv(rot(-90, 'y') @ tr(BX) @ rot(-90, 'y')); J3 = np.linalg.inv(C90 @ (dim.upper([0.] * 5)[1][0] @ PM) @ D3) @ tr(BX, 56); FAR = [59., 362.4]                                                  # seconds between which the second standing road far ahead is there
def sheets(t):
    """[(piece, matrix, 1 when it belongs to the other half, whose lamps are cold)]"""
    a = angles(t); O = []; W = rot(-a['a1'], 'y'); C = W @ tr(BX) @ rot(-a['a2'], 'y'); E = C @ tr(BX) @ rot(-a['a3'], 'y')
    A = a['A']; F = [M @ PM for M in dim.frames(A)]; U = [(M @ PM, ln) for M, ln in dim.upper(A)]; n = leg(t); up2 = a['a2'] > 89.9
    if n <= 1:
        O += [('block1', tr(-BX, 0)), ('block2', tr(-BX, -80)), ('block3', W @ tr(0, -80)), ('block2', W), ('block1', W @ tr(0, 80)), ('block3', E @ tr(0, 56), 1), ('block2', tr(-2 * BX, 0)), ('block3', tr(-2 * BX, -80))]
        O += [(b, Q @ tr(0, y), 1) for Q, bb in ((C, ('block1', 'block3')), (E, ('block2', 'block1'))) for b, y in zip(bb, (-104, -24))]
    if n <= 2:                                                                                                                   # the road ahead, and the ceiling over it, which hangs on the ceiling here and goes with it
        O += [('block3', F[1] @ tr(-BX, 0)), ('block4', F[1] @ tr(-BX, 80)), ('block2', F[1] @ tr(0, 0)), ('block4', F[1] @ tr(BX, 80) @ MX), ('block1', F[1] @ tr(-2 * BX, 0)), ('block3', F[1] @ tr(-2 * BX, 80)), ('block1', F[1] @ tr(BX, 60))]
        Q = C @ C90 @ U[1][0] @ D3; O += [('block2', Q @ tr(-BX, 0), 1)] + ([('block1', Q, 1), ('block3', Q @ tr(BX, 0), 1)] if up2 or U0 < t < 366.45 else []) + ([('block3', Q @ J3, 1)] if a['a3'] > .01 else [])
    if 2 <= n <= 3 or (n <= 1 and FAR[0] < t < FAR[1]):
        Q = U[2][0] @ D3; O += [('low', F[2] @ tr(-BX, 0)), ('low', F[2] @ tr(BX, 0) @ MX), ('high', Q @ tr(-BX, 0), 1), ('high', Q @ tr(BX, 0) @ MX, 1), ('low', F[2] @ tr(BX, 0)), ('high', Q @ tr(BX, 0), 1), ('cube', F[1] @ tr(0, L[1]))] + ([('low', F[2] @ tr(-2 * BX, 0))] if n <= 2 else [])
    w = walk(t)
    if 2 <= n <= 4 or (n == 1 and w > at(1, 130.)): O += [('arcade', F[3])]
    if 3 <= n <= 5 or (n == 2 and w > at(2, 58.)): O += [('morph', F[4])]
    return O
def leg(t): i = int(np.clip(walk(t) / WD, 0, len(WP) - 1)); n, k = WR[i]; return n
# ---- the red car: always somewhere, always calm. returns [(matrix, light, scale)]
RZ = lambda a: rot(a, 'z')
def along(w, x, back=False, h=0.):                                         # on the way itself, at way length w, x to the right; for the chase
    i = int(np.clip(w / WD, 0, len(WP) - 1)); n, k = WR[i]; R = FR[n][:3, :3] if k == 0 else slerp(FR[n][:3, :3], FR[n + 1][:3, :3], k * k * (3 - 2 * k)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = WP[i] - R[:, 2] * (EYE - h) + X * x; return M @ (RZ(0) if back else RZ(180))
def cars(t):
    a = angles(t); W = rot(-a['a1'], 'y'); C = W @ tr(BX) @ rot(-a['a2'], 'y'); O = []
    if t < 62:
        s = 10.5 * (t - 1.6) - 2.; r = 3.2; y1 = 78. - r                    # from behind, past us, right at the crossing, up the wall, over the ceiling
        if s < y1: O.append((tr(-1.75, s) @ RZ(180), 1., 1.))
        elif s < y1 + 3.6: k = (s - y1) / 3.6; O.append((tr(-1.75 + 1.75 * k * k, y1 + r * np.sin(k * np.pi / 2)) @ RZ(180 - 90 * k), 1., 1.))
        else:
            u = (s - y1 - 3.6) * .55
            if u < 48: O.append((W @ tr(u, 78.) @ RZ(90), 1., 1.))
            elif u < 90: O.append((C @ tr(u - 48, 78.) @ RZ(90), 1., 1.))
    F = [M @ PM for M in dim.frames(a['A'])]
    if 90 < t < 124: U = dim.upper(a['A'])[1][0] @ PM @ D3; O.append((U @ tr(1.9, 78. - 6.5 * (t - 92)) @ RZ(0), 1., 1.))
    if 236 < t < 262: O.append((F[3] @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 6.], [0, 0, 0, 1.]]) @ tr(-1.45, 56. - 5.2 * (t - 238.5)) @ RZ(0), 1., 1.))
    if 262 < t < 300: O.append((F[4] @ tr(1.5, 14.6, .10) @ RZ(28), .5, .5))
    if 324 < t < DARK + 1.4: O.append((F[5] @ tr(1.35 - .19 * (t - 327.5), 33.93, .125) @ RZ(90 - 180), .0012, .022))
    if t >= REW + 1.: w = walk(t) + 9. - 5.5 * ramp(t, 362., 368.) - 14. * ramp(t, 366.5, 371.); O += [(along(w, -1.6 if w < at(1, 60.) else -.0, True), 1., 1.)] if w > 0 else []
    return O
def people(t):
    a = angles(t); F = [M @ PM for M in dim.frames(a['A'])]; O = []
    if t < 70 or t > 362: O.append(rot(-a['a1'], 'y') @ tr(6.3, 36.5, .17) @ RZ(150))
    if 84 < t < 140 or 356.5 < t < 360: O.append(F[1] @ tr(-6.6, 74., .17) @ RZ(185))
    if 226 < t < 268: O.append(F[3] @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 6.], [0, 0, 0, 1.]]) @ tr(3.75, 26., .12) @ RZ(160))
    if 296 < t < 313.5: O.append(F[5] @ tr(-5.4, 30.5, .125) @ RZ(170))
    return O
# ---- street signs, 1st to 7th, one at every crease: (number, seconds from, to, matrix of its sheet at t, place)
def signs(t):
    a = angles(t); W = rot(-a['a1'], 'y'); C = W @ tr(BX) @ rot(-a['a2'], 'y'); F = [M @ PM for M in dim.frames(a['A'])]; n = leg(t); O = []
    if n <= 1: O += [(1, tr(-4.55, 17.6, .16) @ RZ(6)), (2, W @ tr(43.4, 41., .16) @ RZ(90)), (3, C @ tr(43.4, 33., .16) @ RZ(90)), (4, F[0] @ tr(-4.62, 73.2, .16) @ RZ(8))]
    if n in (1, 2): O.append((5, F[1] @ tr(-5.1, 131.2, .16) @ RZ(4)))
    if n in (2, 3): O.append((6, F[2] @ tr(4.75, 68.6, .16) @ RZ(-6)))
    if n in (3, 4): O.append((7, F[3] @ tr(-3.3, 41.2, .13) @ RZ(5)))
    return O
def names(t): return [i[0] for i in things(t)[0]]
def things(t):
    I, Ls = [], []; P = cam(t)[0]; have = HAVE; lev = levels(t)
    for q_ in sheets(t):
        n, M = q_[:2]; cold = len(q_) > 2
        c = M[:3, :3] @ np.array([24., 40, 0]) + M[:3, 3]
        lw, ll = lev(n); I.append((n, M, 48 if cold else 16, lw, (1, 1, 1), ll)); L_, CARS = info(n)
        if len(L_):
            p = L_[:, :3] @ M[:3, :3].T + M[:3, 3]; d = np.linalg.norm(p - P, axis=1); k = d < 75
            if k.any(): q = L_[k].copy(); q[:, :3] = p[k]; q[:, 8:11] = q[:, 8:11] @ M[:3, :3].T; q[:, 4:7] *= (.50, 1.32, 4.0) if cold else 1.; q[:, 4:7] *= ll * np.clip((75 - d[k]) / 20, 0, 1)[:, None]; Ls.append((d[k], q))
        for kind, C, lv, ti in CARS:
            if kind not in have: continue
            Q = M @ C
            if np.linalg.norm(Q[:3, 3] - P) < 90: I.append((kind, Q, 0, 1., TINT[ti] if kind.startswith('car') else (1, 1, 1), 1.))
    for M, on, k in cars(t):
        if 'car_red' in have: I.append(('car_red', M @ np.diag([k, k, k, 1.]), 0, float(min(on, 1.)), (1, 1, 1), 1.))
        for sx in (-.60, .60):
            for y, c, kd in ((-1.98, (52., 44., 31.), 2.), (1.98, (.9, .02, .01), 0.)): q = np.zeros(12); q[:3] = (M @ np.r_[np.array([sx, y, .60]) * k, 1])[:3]; q[3] = ((40. if kd else 7.) * max(k, .05)) ** 2; q[4:7] = np.array(c) * on; q[7] = kd; d = M[:3, :3] @ np.array([0, -1. if y < 0 else 1., -.06]); q[8:11] = d / np.linalg.norm(d); q[11] = .05 * k; Ls.append((np.zeros(1), q[None]))
    I += [(f'sign{k}', M, 0, 1., (1, 1, 1), 1.) for k, M in signs(t)]
    if 'umbrella' in have: I += [('umbrella', M, 0, 1., (1, 1, 1), 1.) for M in people(t)]
    if Ls: d = np.concatenate([a for a, _ in Ls]); q = np.concatenate([b for _, b in Ls]); o = np.argsort(d)[:200]; Ls = q[o].astype('f4')
    else: Ls = np.zeros((0, 12), 'f4')
    return I, Ls
HAVE = {a for a in ('car_sedan', 'car_wagon', 'car_red', 'hydrant', 'mailbox', 'armchair', 'sofa', 'umbrella') if os.path.exists(f'assets/{a}.npz')}
def levels(t):
    """level of the windows and of the lamps for a piece"""
    k = float(1 - ramp(t, DARK, DARK + 1.3) + ramp(t, REW + .2, REW + 1.6)); return lambda n: (k, k)
EXP = hermite([(at(0, 12.), 1.7), (at(0, 40.), 2.1), (at(0, 60.), 2.7), (at(0, 76.), 3.0), (at(1, 60.), 2.8), (at(1, 128.), 2.7), (at(1, 134.), 1.5), (at(2, 5.), 1.5), (at(2, 12.), 2.6), (at(2, 66.), 2.4), (at(3, 6.), 1.6), (at(3, 36.), 1.9), (at(4, 14.), 2.0), (at(4, 30.), 1.6), (at(5, 4.), 1.45), (at(5, 33.), 1.4)]); FOG = hermite([(at(0, 12.), .0062), (at(0, 60.), .0075), (at(1, 120.), .009), (at(2, 40.), .011), (at(3, 20.), .010), (at(4, 20.), .006), (at(5, 33.), .005)])
def look(t):
    """sky, mist and exposure"""
    c = float(ramp(t, 30., 68.) - ramp(t, 360.4, 368.)); w = walk(t); k = levels(t)('x')[1]; return dict(skyK=2.2 * float(1 - .97 * (ramp(t, 40., 69.) - ramp(t, 360.4, 365.))), skA=1 - c, amb=tuple(np.array([.020, .019, .021]) * c * k), fill=tuple(np.array([.044, .054, .070]) * c * (.1 + .9 * k)), halk=1 - .45 * c, fog=FOG(w) * .55, expo=EXP(w) * 1.9, fov=76.)
