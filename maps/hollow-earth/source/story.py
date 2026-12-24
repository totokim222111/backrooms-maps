"""story.py: the take. eye(t) -> place, right, up, forward in the master frame of the world I am in; layers(t) -> moving things of the shells; state(t) -> light and air; EVENTS for the sound"""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
from scipy.spatial.transform import Rotation as Ro, Slerp
from dim import *
from kit import mat, rot
from pool import WIN, TW, tower_steps
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); sm5 = lambda a, b, x: (lambda q: q ** 3 * (10 - 15 * q + 6 * q * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
EYE = 1.65; EVENTS = []; WA = np.sqrt(9.8 / RA)
# ---------- leaps with the weight of the place: runs along z, falls outwards
def fall(ground, R, zs, r0, vr0, t0, t1, hop, seed=0):
    """zs(t) place along the axis; returns r of the feet and the knee dip"""
    dt = 1 / 240; T = np.arange(t0, t1 + dt, dt); r, v, dip, dv = r0, vr0, 0., 0.; out = np.zeros((len(T), 2)); on = False; last = -9
    for i, t in enumerate(T):
        z = float(zs(t)); g = 9.8 * r / R; G = ground(z)
        if on:
            r = G if G <= r + .25 else r; edge = ground(float(zs(t + .10))) > G + .5; sp = abs(float(zs(t + .05) - zs(t - .05))) / .1
            if G > r + .25: on = False
            elif edge or (t - last > .24 and sp > .8 and hop > 0): v = -(min(2.6, .30 + .34 * g) if edge else hop * min(1., .5 + g / 14.)); on = False; EVENTS.append((t, 'push', min(1., g / 9.8)))
        if not on:
            v += g * dt; r += v * dt
            if r >= G: k = v; r = G; v = 0.; on = True; last = t; dv += min(k, 9.) * .55; EVENTS.append((t, 'land', float(min(1., k / 12))))
        dv += (-dip * 90. - dv * 15.) * dt; dip += dv * dt; out[i] = r, np.clip(dip, -.1, .75)
    return PC(T[::4], out[::4, 0]), PC(T[::4], out[::4, 1])
def keys(K, tan=None): K = np.asarray(K, float); return [PC(K[:, 0], K[:, i]) for i in range(1, K.shape[1])]
def bobs(t, sp):
    """steps of a walk: up, side, roll"""
    return 0., 0., 0.
class Walk:
    """keys (t, x along the ground, z, yaw, pitch); ground radius fn; steps counted by the way made"""
    def __init__(s, K, R, ground, rate=.74, amp=1.):
        s.K = np.asarray(K, float); s.t0, s.t1 = s.K[0, 0], s.K[-1, 0]; s.x, s.z, s.yaw, s.pit = keys(K); s.R, s.g, s.amp = R, ground, amp; T = np.arange(s.t0, s.t1 + .01, 1 / 48); d = np.hypot(np.gradient(s.x(T), T), np.gradient(s.z(T), T)); s.sp = PC(T, np.convolve(np.pad(d, 12, 'edge'), np.ones(25) / 25, 'valid')); w = np.r_[0, np.cumsum(d[1:] * np.diff(T))] / rate; s.ph = PC(T, w); k = np.floor(w); [EVENTS.append((float(T[i]), 'step', float(min(1, d[i] / 1.4)))) for i in np.where(np.diff(k) > 0)[0]]
    def __call__(s, t):
        q = np.clip(t, s.t0, s.t1); p = float(s.ph(q)); a = float(np.clip(s.sp(q) / 1.3, 0, 1)) * s.amp; b = a * .030 * np.cos(2 * np.pi * p); l = a * .022 * np.sin(np.pi * p); z = float(s.z(q)); return float(s.x(q)) / s.R, z, s.g(z) - EYE - b, float(s.yaw(q)), float(s.pit(q)) + a * .35 * np.sin(2 * np.pi * p + .6), a * .30 * np.sin(np.pi * p), l
def at(phi, z, r, yaw, pitch, roll=0., side=0.):
    """shell frame: eye on radius r; yaw 0 along the spin, 90 towards +z"""
    a, b, u = local(phi); y, p, o = np.radians((yaw, pitch, roll)); h = a * np.cos(y) + b * np.sin(y); f = h * np.cos(p) + u * np.sin(p); up = u * np.cos(p) - h * np.sin(p); x = np.cross(f, up); P = cyl(phi, z, r) + x * side; return P, np.stack([x * np.cos(o) + up * np.sin(o), up * np.cos(o) - x * np.sin(o), f], 1)
def aim(P, f, up): f = unit(f); x = unit(np.cross(f, up)); return np.asarray(P, float), np.stack([x, np.cross(x, f), f], 1)
# ---------- A: out of the north opening, down the steps, the street, the room that goes up
PHL = -.2618; ZS = PC([-2, 0, 8, 14, 17, 20.5, 22.2, 26, 27.3, 30.9, 32.3, 35.3, 36.9, 39.5, 41.5, 43.6, 45.7, 47.5, 49.8, 51.2, 54, 55, 57], [213., 212., 210.2, 207.6, 205.9, 202.4, 197.9, 191, 183.9, 175, 165.9, 156, 145.9, 137, 123.9, 115, 99.9, 90.5, 73.9, 64, 45.9, 41, 39.5]); RS, DS = fall(rA, RA, ZS, 38., .35, 14., 60., 1.5); R0 = PC([-2, 0, 6, 14.0], [-.3, 0., 6., 38.]); RSL = lambda t: float(RS(np.clip(t, 14., 60.))) if t > 14. else float(R0(max(t, -2)))
def a_down(t):
    r = RSL(t) - EYE * float(sm(4, 15, t)) + (float(DS(np.clip(t, 14, 60))) if t > 14 else 0.); pit = float(PC([-2, 0, 6, 14, 22, 30, 44, 52, 58], [0, 0, -3, -9, -13, -10, -4, 2, 6])(np.clip(t, -2, 58))); return at(PHL, float(ZS(np.clip(t, -2, 57))), r, -90 + 2.5 * np.sin(t * .21), pit, 1.4 * np.sin(t * .33))
XR, HR0 = 14.0, 136.4                                                       # the room: place on the street, way up
def room_h(t): return HR0 * (1 - float(sm5(58., 104., t))) + HR0 * float(sm5(129., 172., t))
A_W = Walk([(56.5, -52.4, 39.7, -90, 5), (61, -52.4, 33.5, -90, 9), (70, -52.2, 13, -86, 12), (75.5, -50, 4.4, -48, 12), (80.5, -44.5, -.6, -6, 10), (84.5, -39.5, -1.4, -26, 2), (88, -35.2, -1.4, -38, -5), (91.5, -31, -1.4, -14, 8), (96, -24.5, -1.3, 2, 34), (101, -16.5, -1.2, 1, 30), (106, -8.5, -1.0, 0, 9), (112, .5, -.6, 0, 3), (118, 9.2, -.1, 0, 1), (122, 13.6, .1, 6, 0), (124.5, 14.6, .2, 70, -2), (128, 14.4, .25, 176, 0)], RA, lambda z: RA - float(np.interp(abs(z), [3.9, 4.2], [0, .15])))
RYP = keys([(128, 176, 0, .4), (134, 183, -4, .4), (141, 180, -14, -.4), (148, 178, -26, -1.5), (152, 180, -33, -1.6), (158, 181, -30, -1.4), (165, 184, -16, -1.2), (170, 181, 6, -1.4), (174, 180, 46, -2.0), (177, 180, 78, -2.6)])
PHR = lambda t: XR / RA                                                       # angle of the room (it goes straight up)
def a_room(t):
    q = np.clip(t, 128, 177); yaw, pit, dx = (float(f(q)) for f in RYP); r = RA - room_h(t) - .10 - EYE; j = .004 * np.sin(t * 31.) * float(sm(129, 131, t) - sm(168, 172, t)); return at(PHR(t) + (dx + .0) / max(r, 60.), .2 * (1 - float(sm(168, 174, t))), r + j, yaw, pit)
def a_hole(t):
    """jump off the edge of the room, through the missing tiles, up the axis of the ball"""
    x = float(PC([170, 174, 177.0, 180.5, 185, 192, 200], [61.95, 61.95, 61.6, 59.9, 57.8, 54.6, 52.5])(np.clip(t, 170, 200))); y = float(PC([170, 174, 177.0, 180.0, 200], [2.2, 2.0, 1.0, .0, 0])(np.clip(t, 170, 200))); return aim((x, y, 0.), (-1., -.02 * (1 - float(sm(176, 181, t))), 0), (0, 1., 0))
# ---------- B: out of the pole, down to the sea, the glass floor, the tower, the leap round the sun
PHB = -.392; ZB = PC([184, 190, 194, 198, 201.5, 205, 207.5, 211, 213.5, 216.3, 218.6, 220.9, 222.9, 225, 227.2, 229, 231.6, 233.2, 236], [57.5, 54.9, 53.9, 53.2, 52.55, 51.4, 50.35, 48.2, 46.55, 43.9, 41.95, 38.8, 36.45, 33.2, 30.4, 27.6, 23.9, 22.2, 21.4]); RSB, DSB = fall(rB, RB, ZB, .9, .55, 194., 240., 0.); 
def b_axis(t): z = float(PC([176, 180.5, 185, 192, 196, 200], [61.6, 59.9, 57.8, 54.6, 53.55, 53.0])(np.clip(t, 176, 200))); return aim((0, 0, z), (0, 0, -1.), -np.r_[cyl(PHB, 0, 1.)[:2], 0])
def b_down(t):
    q = np.clip(t, 194, 240); r = float(RSB(q)) - EYE * float(sm(194, 200, t)) + float(DSB(q)); pit = float(PC([194, 199, 206, 218, 230, 237], [0, 3, 8, 12, 17, 22])(np.clip(t, 194, 237))); return at(PHB, float(ZB(np.clip(t, 184, 236))), max(r, .02), -90 + 3 * np.sin(t * .23), pit, 1.2 * np.sin(t * .4))
WX, WY = WIN['x'], WIN['y']
B_W = Walk([(236.5, PHB * RB, 21.3, -90, 22), (241, -20.2, 19.6, -88, 30), (245, -17.5, 17.7, -92, 40), (249, -14.6, 18.0, -60, 18), (253, -12.4, 19.6, -10, -22), (257, -10.6, 20.2, 4, -50), (263, -8.6, 20.2, 10, -64), (268, -6.9, 20.0, 4, -44), (272.5, -3, 19.6, -4, 4), (279, 5.4, 20.5, 2, 26), (282, 9.3, 22.35, 8, 18), (284, 11.8, 22.4, -36, 14), (285.2, 12.55, 21.4, -74, 13), (286, 12.05, 20.25, -90, 14)], RB, lambda z: RD)
ST = tower_steps(); SA, SH = np.array([a for a, _ in ST]), np.array([h for _, h in ST]); TK = PC([286, 288, 313, 315.5], [0, 2, len(ST) - 1.5, len(ST) - 1]); TWM = stand(TW['x'] / RB, TW['y'], RD, 0.); TOPY = PC([315, 318, 322, 325.5, 328], [.95, 2.2, 3.4, 6.6, 6.9])
def b_tower(t):
    k = float(TK(np.clip(t, 286, 315.5))); i = min(int(k), len(ST) - 2); f = k - i; a = np.interp(k, np.arange(len(ST)), SA); h = np.interp(k, np.arange(len(ST)), SH) - .5 * (SH[i + 1] - SH[i]) * np.sin(np.pi * f) * .25; w = float(sm(313.5, 318, t)); p = np.array((np.cos(a), np.sin(a), 0)) * 1.02; p = p * (1 - w) + np.array((0, float(TOPY(np.clip(t, 315, 328))), 0)) * w; P = TWM @ np.r_[p + Z * (h + EYE), 1.]
    yaw = float(PC([286, 292, 300, 308, 316, 321, 326], [-90, -40, -120, -60, -96, -90, -78])(np.clip(t, 286, 326))); pit = float(PC([286, 292, 300, 308, 314, 319, 323, 326.5], [14, 22, 8, 16, 4, -30, -14, 6])(np.clip(t, 286, 326.5))); ph = np.arctan2(P[1], P[0]); return at(ph, P[2], np.hypot(P[0], P[1]), yaw, pit, .8 * np.sin(t * 1.3))
FL = CS([324.5, 326.8, 331, 338, 345, 350.5, 354, 359, 364], [(.20, 23.05, 13.6), (.215, 22.4, 12.6), (.34, 21.9, 11.6), (.80, 22.4, 8.4), (1.30, 22.9, 3.2), (1.555, 21.3, .25), (np.pi / 2, 18.9, 0), (np.pi / 2, 14.6, 0), (np.pi / 2, 10.0, 0)], bc_type='natural'); flp = lambda t: (lambda q: cyl(q[0], q[2], q[1]))(FL(np.clip(t, 324.5, 364)))
def b_fly(t):
    P = flp(t); v = flp(t + .6) - flp(t - .6); e = -unit(P); w = float(sm(343, 351, t)); f = unit(v) * (1 - w) * (.75 + .25 * float(sm(326, 332, t))) + (np.array((0, 0, -.35)) - .25 * e) * float(1 - sm(327, 334, t)) + e * (w + .22 * float(sm(329, 335, t))); up = local(np.arctan2(P[1], P[0]))[2]; up = up * (1 - w) + np.array((0, 0, 1.)) * w * 1. + 1e-3; return aim(P, f, up)
# ---------- C: the yellow drum
CX0 = -1.2; ZCS = PC([353, 359, 364, 367, 371, 374.5, 377], [18.9, 14.6, 10., 7.6, 3.6, .7, -.2]); RSC, DSC = fall(lambda z: RC, RC, ZCS, .5, .5, 364., 378., 0.)
def c_axis(t): return aim((0, 0, float(ZCS(np.clip(t, 353, 377)))), (0, 0, -1.), -np.r_[cyl(CX0 / RC, 0, 1.)[:2], 0])
def c_down(t): q = np.clip(t, 364, 378); return at(CX0 / RC, float(ZCS(np.clip(t, 353, 377))), max(float(RSC(q)) - EYE * float(sm(364, 368, t)) + float(DSC(q)), .02), -90 + 90 * float(sm5(369.5, 376, t)), float(PC([364, 370, 376], [0, 8, 6])(np.clip(t, 364, 376))))
C_W = Walk([(376, CX0, .2, 0, 6), (379, 2.2, 2.0, 18, 4), (381.2, 4.8, 2.3, 0, 3), (384, 8.0, .6, -14, 2), (389, 14.5, .1, 0, 5), (394, 21.6, .1, 0, 3), (398, 26.6, .3, -5, 0), (403, 33.5, .5, 4, 2), (408, 40.6, -.1, 0, 3), (412, 46.0, -.4, 4, 8), (414.4, 49.2, -1.6, 20, 9), (417.2, 52.8, -3.3, 8, 8), (420.5, 57.6, -2.6, 4, 15), (423.5, 61.5, -1.4, 4, 23), (426, 62.2, -1.2, 2, 30)], RC, lambda z: RC)
_p0 = at(62.2 / RC, -1.2, RC - EYE, 0, 30)[0]; UP = CS([424, 429, 437, 446, 453, 460], [_p0, _p0 * (1, .965, 1), (.9, -8.6, -.9), (2.6, -4.1, -.4), (2.3, -.9, -.05), (1.25, 0, 0)], bc_type=((1, np.zeros(3)), (1, np.array((-.10, 0, 0)))))
ROLL = 7.55
def c_up(t):
    if t < 460: P = UP(max(t, 424.))
    else: P = np.array((0.2356 + 1.0144 * np.exp(-(t - 460) / 10. - .0125 * (t - 460) ** 1.55), 0, 0)); w = float(sm5(489, 498, t)); P = P * (1 - w) + np.array((float(ZS(max(t - 500., -2.))) / K, 0, 0)) * w
    u0 = local(62.2 / RC)[2]; q = np.radians(ROLL) * float(sm5(464, 497, t)); u0 = np.array((u0[0], u0[1] * np.cos(q) - u0[2] * np.sin(q), u0[1] * np.sin(q) + u0[2] * np.cos(q))); return aim(P, -unit(P) + np.array((.0, 0, .25)) * float(1 - sm(428, 440, t)), u0 + np.array((1e-3, 0, 0)))
# ---------- all together: (shell, function, from, to) overlapping stretches are blended in the master frame
SEG = [(0, a_down, -9, 57.5), (0, A_W, 56.5, 128.6), (0, a_room, 127.4, 178), (0, a_hole, 175, 189), (1, b_axis, 180, 199), (1, b_down, 195, 237.6), (1, B_W, 236.5, 286.8), (1, b_tower, 285.6, 327), (1, b_fly, 325, 361), (2, c_axis, 353.5, 367), (2, c_down, 364, 377), (2, C_W, 376, 427), (2, c_up, 424.4, 999)]
def noise(t, k=1.): return np.array([sum(a * np.sin(t * w + p) for a, w, p in q) for q in (((.35, .73, 0), (.22, 1.31, 2), (.10, 2.9, 1)), ((.30, .61, 4), (.24, 1.53, .4), (.09, 3.3, 3)), ((.22, .47, 1), (.12, 1.13, 5)))]) * k
FLIP = np.array((1., 1., -1.))                                                # right, up, forward is left handed
def eye(t):
    F = frames(t); S = []
    for i, (sh, fn, a, b) in enumerate(SEG):
        if a <= t <= b: q = fn(t); q = at(*q) if len(q) == 7 else q; w = 1.; pb = SEG[i - 1][3] if i else -9; S.append((F[sh] @ q[0], F[sh] @ q[1], float(sm5(a, pb, t)) if pb > a and t < pb else 1.))
    P, C, _ = S[0]
    for p, c, w in S[1:]: P = P * (1 - w) + p * w; C = Slerp([0, 1], Ro.from_matrix(np.stack([C, c]) * FLIP))(w).as_matrix() * FLIP
    k = .9 * float(1 - sm(470, 492, t)) * float(sm(0, 5, t)); n = np.radians(noise(t, k)); C = C @ Ro.from_euler('xyz', [n[1], n[0], n[2] * .8]).as_matrix(); inside = t > 460 and np.linalg.norm(P) < RG
    if inside: P = F[3].T @ P * K; C = F[3].T @ C
    return P, C[:, 0], C[:, 1], C[:, 2]
# ---------- things
CAR_T = 70.; car_x = lambda t: XR + (t - 89.) / CAR_T * 2 * np.pi * RA
def free(P0, V0, w, t): c, s = np.cos(-w * t), np.sin(-w * t); Vi = V0 + w * np.array((-P0[1], P0[0], 0)); Q = P0 + Vi * t; return np.array((c * Q[0] - s * Q[1], s * Q[0] + c * Q[1], Q[2]))          # inertial straight line seen from the turning shell
TB_ = 147.5; _r = RA - room_h(TB_) - .2; _B0 = cyl(PHR(TB_) + (-3.05) / _r, .55, _r - .9); _BV = -local(PHR(TB_))[0] * 1.2 + local(PHR(TB_))[2] * 1.0
def ball_at(t):
    if t < TB_ - 1.1 : r = RA - room_h(t) - .10; return cyl(PHR(t) + (-2.2) / r, .75, r - .11)
    if t < TB_: f = (t - TB_ + 1.1) / 1.1; r = RA - room_h(t) - .10; return cyl(PHR(t) + (-2.2 - .85 * f * f) / r, .75 - .2 * f, r - .11 - .79 * f)
    q = free(_B0, _BV, WA, t - TB_); r = np.hypot(q[0], q[1]); return q if r < RA - .11 else None
_g = np.random.default_rng(12); DROPS = [(326.8 + _g.uniform(0, 24), _g.uniform(-3.2, 3.2), _g.uniform(-2.6, 2.6), _g.choice([.03, .05, .08, .13, .30], p=[.3, .3, .2, .14, .06]), _g.uniform(0, 6.3, 3)) for _ in range(150)]
_d = []
for tt, a, b, r, ph in DROPS:
    P = flp(tt); v = unit(flp(tt + .3) - flp(tt - .3)); s = unit(np.cross(v, Z)); u = np.cross(s, v); k = np.hypot(a, b); a, b = (a, b) if k > .75 + r * 1.6 else np.array((a, b)) / max(k, .05) * (.8 + r * 1.8); Q = P + s * a + u * b
    if np.linalg.norm(Q) > RC_OUT + 1. and tt < 352: _d.append((Q, r, ph))
DROPS = _d
SPR = [(-41., -7.4, 1.), (-20.5, -8.6, -1.), (-33., 8.2, 1.)]                # sprinklers: x, z
DESKS = [(59.5, 2.8, 15), (63.8, -3.6, 185), (66.8, 2.6, -8), (69.5, -2.2, 170), (58.4, -6.2, 95)]
g2 = np.random.default_rng(5); FLO = []                                       # things that lift off: name, place on the floor (x, z, height), yaw, drift, spin
for x, z, a in DESKS:
    q = np.radians(a); f = lambda lx, ly: (x + lx * np.cos(q) - ly * np.sin(q), -(-z + lx * np.sin(q) + ly * np.cos(q)))
    for n, lx, ly, h, ya in [('chair', .15, -.75, 0, 0), ('crt', .28, .12, .735, 0), ('phone', -.45, .05, .735, 20), ('handset', -.45, .05, .735, 20), ('mug', -.1, -.12, .735, 60)] + [(f'paper{k % 3}', g2.uniform(-.6, .3), g2.uniform(-.25, .1), .737 + k * .002, g2.uniform(-40, 40)) for k in range(7)]: X_, Z_ = f(lx, ly); FLO.append((n, X_, Z_, h, a + ya, g2.uniform(.18, .62) * (1.4 if n[0] == 'p' and n != 'phone' else 1.), g2.normal(0, .32, 3) * (.5 if n in ('crt', 'chair') else 1.), g2.normal(0, .10, 2)))
def rigid(P, A): M = np.eye(4); M[:3, :3] = A; M[:3, 3] = P; return M
def clockset(M, t): s = 2 * 3600 + 59 * 60 + 60 - (T_STOP - min(t, T_STOP + 0.)) ; h = s / 3600; return [('clock', M, 0)] + [(n, M @ rot(a, 'y'), 0) for n, a in (('hand_h', h * 30), ('hand_m', (h * 60 % 60) * 6), ('hand_s', np.floor(s % 60) * 6))]
def gone(t): return max(0., t - (T_STOP + 3.))
def layers(t):
    A, B, C = [], [], []; w = lambda n, M, f=0, e=1., c=(1, 1, 1), o=None: (n, M, f, e, c, o)
    x = car_x(t if t < 455 else t - 500.); A.append(w('redcar', stand(x / RA, 2.05, RA - .005, 0.), c=(1.15, .035, .03)))
    h = room_h(t); R = stand(PHR(t), 0., RA - h - .03, 0.); 
    if t < 215 or t > 480: A.append(w('room', R, o='room')); 
    if t < 215:
        for sx, sz, an in ((-1, -1, -150), (-1, 1, 150), (1, -1, -35), (1, 1, 35)):   # cables to the trolleys on the ring rail of the ball
            p = (R @ np.r_[sx * 3., -sz * 2.4, 3.3, 1.])[:3]; q = np.array((59.35, 9.5 * np.cos(np.radians(an)), 9.5 * np.sin(np.radians(an)))); d = q - p; L = np.linalg.norm(d); e = unit(np.cross(d, Y + .1 * Z)); A.append(w('cable', mat(np.stack([e, np.cross(unit(d), e), d], 1), p)))
        b = ball_at(t); A.append(w('ball', rigid(b, Ro.from_rotvec([t * 2.2 * (t > TB_), .4, .3]).as_matrix()))) if b is not None else None
    if 56 < t < 126:
        for i, (sx, sz, d) in enumerate(SPR):
            S = stand(sx / RA, sz, RA - .15, 0.); an = t * 1.9 * d + i; A.append(w('sprinkler', S @ rot(np.degrees(an))));
            for arm in (0, 1):
                for k in range(46):
                    a_ = k / 34. + (i * 7 + arm * 3 + k * 5 % 11) / 400.; te = t - a_ - (t * 60 % 1) / 60 * 0; ph = 1.9 * d * te + i + arm * np.pi; loc = np.array((np.cos(ph) * .16, np.sin(ph) * .16, .22)); v = np.array((np.cos(ph + .5 * d) * 5.4, np.sin(ph + .5 * d) * 5.4, 5.0)); q = free((S @ np.r_[loc, 1.])[:3], S[:3, :3] @ v, WA, a_)
                    if np.hypot(q[0], q[1]) < RA - .14: A.append(w('bead', mat(np.eye(3) * (.007 + .006 * a_), q), 2))
    if 232 < t < 300:                                                          # the other one: always on the far side of the axis
        q = B_W(min(t, 286.)); ph, z = q[0] + np.pi, -q[1]; sp = float(B_W.sp(np.clip(t, 236.5, 286))); n = 'person' if sp < .25 else f'walk{int(float(B_W.ph(np.clip(t, 236.5, 286))) * 4) % 8}'; B.append(w(n, stand(ph, z, RD, np.pi / 2 if t < 285 and sp > .25 else np.pi)))
    if 320 < t < 364:
        for Q, r, ph in DROPS: k = 1 + .10 * np.sin(t * 2.1 / max(r, .05) ** .5 * .4 + ph[0]); B.append(w('drop', mat(Ro.from_euler('xyz', ph + t * .1).as_matrix() * np.array((r * k, r / np.sqrt(k), r / np.sqrt(k))), Q + .03 * np.sin(t * .5 + ph)), 2))
    if t > 350:
        for x, z, a in DESKS: C.append(w('desk', stand(x / RC, z, RC, np.radians(a))))
        gt = gone(t)
        for n, x, z, hh, a, v, sp, dr in FLO:
            up = v * (gt ** 2 / (gt + 3.5)); up = min(up, 13.2 - 1.2 * v - hh); M = stand(x / RC, z, RC, np.radians(a)); u = M[:3, 2].copy(); th = sp * (gt ** 2 / (gt + 4.)); M[:3, 3] += u * (hh + up) + M[:3, 0] * dr[0] * gt * .5 + Z * dr[1] * gt * .5; M[:3, :3] = Ro.from_rotvec(th).as_matrix() @ M[:3, :3]; C.append(w(n, M))
        for x, z, yw in ((51.92, -.6, np.pi / 2 * -1), (61. - .08, -7.6, -np.pi / 2)): [C.append(w(n, M, f)) for n, M, f in clockset(stand(x / RC, z, RC - 2.12, yw), t)]
        if t < 424.5: q = C_W(max(t, 376.)); C.append(w('person', stand(q[0] + np.pi, -q[1], RC, np.pi / 2)))
        else:
            P = -c_up(min(t, 460.))[0] * (1 if t < 446 else 1 + .35 * float(sm(446, 460, t))); u = local(62.2 / RC + np.pi)[2]; f = -unit(P); f = unit(f - u * (f @ u) * .6); s = unit(np.cross(u, -f)); up = np.cross(-f, s) * 1.; C.append(w('person', rigid(P - up * 1.62, np.stack([s, -f, up], 1)), 0)); th = torch_at(t); d = th[1]; e = unit(np.cross(d, up)); C.append(w('torch', rigid(th[0] - d * .19, np.stack([e, np.cross(d, e), d], 1)), 2, 1. if th[2] > 0 else 0.))
    return [A, B, C]
def torch_at(t):
    """torch of the other one: place, direction (frame C), power"""
    P = -c_up(min(t, 460.))[0] * (1 if t < 446 else 1 + .35 * float(sm(446, 460, t))); u = local(62.2 / RC + np.pi)[2]; f = -unit(P); s = unit(np.cross(u, -f)); p = P + f * .42 + s * .24 - u * .22; me = c_up(min(t, 460.))[0]; d = unit(me * .85 + .25 * np.array((np.sin(t * .9), np.cos(t * .7), np.sin(t * 1.1))) * float(1 - sm(440, 450, t)) - p); on = 1. if t > 429.5 and not (447.2 < t < 447.45 or 448.0 < t < 448.2 or 448.8 < t < 449.0) else 0.; return p, d, on
_FL = PC([0, .12, .30, .52, .72, 1.10, 1.35], [1., .42, .88, .30, .58, .06, 0.])
def flick(t, t0, seed):
    """a third of the lamps goes out: two soft dips, never a strobe"""
    return 1. if t < t0 else float(_FL(min(t - t0, 1.35)))
GRP = lambda c: [(1.45, 10.5, 4.6, 0), (.36, 14., 1., 0), (*[1.7 * q for q in c], 1.7)]; FOG = [(.036, .058, .108, .0014), (.045, .15, .18, .0028), (.55, .50, .36, .0019)]
def state(t):
    c = [flick(t, T_STOP + 1.2 + .9 * i, i) for i in range(3)]; em = .10 * float(sm(T_STOP + 2.2, T_STOP + 4.4, t)); c = [max(q, em) for q in c]; C = frames(t)[2]; sp = np.zeros((2, 4)); sd = np.zeros((2, 4))
    if t > 424: p, d, on = torch_at(t); sp[0] = [*(C @ p), 26. * on]; sd[0] = [*(C @ d), .90]; g_ = float(sm(424, 428, t)); sp[1] = [*(C @ np.array((RG * .99, 0, 0))), 9. * g_]; sd[1] = [*(C @ np.array((1., 0, 0))), -.15]
    return dict(grp=GRP(c), fog=FOG, spot=sp, spotd=sd, spots=[2, 2], cloud=.38, caus=1.)
CUES = [(0, 78, 1.), (50, 80, 1.), (90, 78, 1.), (118, 82, 1.), (150, 84, 1.), (172, 86, 1.), (190, 88, 1.), (232, 86, 1.), (256, 80, 1.), (290, 86, 1.), (330, 90, 1.), (352, 88, 1.), (376, 82, 1.), (418, 84, 1.), (440, 84, 1.), (470, 72, 1.), (500, 78, 1.)]
fov = PC([c[0] for c in CUES], [c[1] for c in CUES]); expo = PC([-9, 0, 56, 62, 128, 172, 180, 196, 350, 362, 376, 421, 426, 432, 462, 474, 500, 999], [1.55, 1.55, 1.55, 1.6, 1.6, 1.4, 1.5, 1.85, 1.85, 1.45, 1.4, 1.4, 1.9, 2.5, 2.5, 1.55, 1.55, 1.6])
if __name__ == '__main__':
    T = np.arange(0, 500, .5); P = np.array([eye(t)[0] for t in T]); print(len(EVENTS), 'events'); print('jumps', [(float(a), round(float(b), 1)) for a, b in zip(T[1:], np.linalg.norm(np.diff(P, axis=0), axis=1) / .5) if b > 14][:12])
    F = np.array([eye(t)[3] for t in T]); w = np.degrees(np.arccos(np.clip((F[1:] * F[:-1]).sum(1), -1, 1))) / .5; print('fast turns', [(float(a), round(float(b))) for a, b in zip(T[1:], w) if b > 40][:14]); print('lands', [(round(t, 1), round(p, 2)) for t, k, p in EVENTS if k == 'land'][:40])
    for t in (0, 60, 120, 200, 260, 330, 400, 440, 495): L = layers(t); print(t, [len(x) for x in L], np.round(eye(t)[0], 2))
