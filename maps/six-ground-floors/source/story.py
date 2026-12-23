"""story.py: where the camera is at every moment, and when things happen. times in seconds of the film"""
import os, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from city import FR, H, wp, railway, edge_frame
from parts import step_edge
FPS, END, HZ = 24, 409., 96; T = np.arange(-1 * HZ, int(END * HZ) + HZ) / HZ; N = len(T); A0 = 14.                         # the clock starts at A0 with 6:00
CLOSE = {6: A0 + 60, 3: A0 + 120, 2: A0 + 180, 4: A0 + 240, 5: A0 + 300, 1: A0 + 360}; OPEN = 384.
sm = lambda a, b, t: (lambda u: u * u * u * (u * (u * 6 - 15) + 10))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)); ix = lambda t: np.clip(np.round((np.asarray(t, float) + 1) * HZ).astype(int), 0, N - 1)
def noise(seed, lo, hi):
    g = np.random.default_rng(seed); f = np.fft.rfft(g.standard_normal(N)); k = np.fft.rfftfreq(N, 1 / HZ); f *= np.exp(-(np.log2(np.maximum(k, 1e-4) / np.sqrt(lo * hi)) / (.5 * np.log2(hi / lo) + .35)) ** 2); x = np.fft.irfft(f, N); return x / x.std()
def ease(a, b, t, r=.2): u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); f = lambda x: (x / r) ** 3 * (1 - x / (2 * r)) * r; v = 1 / (1 - r); return np.where(u < r, f(np.minimum(u, r)), np.where(u > 1 - r, (1 - r) - f(np.clip(1 - u, 0, r)), u - r / 2)) * v
# ---- times of the rides
E1, E2 = (66.0, 94.0), (321.0, 347.5); SPD = 35.5 / 26.                                                                    # steps per second on every moving stair
PIT = (-.0, 8.6); TRAIN = (173., 207.); LIFT = (246., 287.); FLIP = (257., 276.); BLACK = (A0 + 360, 383.)
def pit_h(u): return np.interp(u, [-18.9, -17.9, -17.2, -12.9, -12.2, -11.9], [-4.8, -4.8, -4.55, -.25, 0, 0])
RP, RU = railway(); RS = np.arange(len(RP)) * .1; RL = 4 * 48 + 2 * np.pi * 12
_d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(RP, axis=0), axis=1))]
def rail_at(s): s = np.mod(s, _d[-1]); P = np.stack([np.interp(s, _d, RP[:, i]) for i in range(3)], -1); U = np.stack([np.interp(s, _d, RU[:, i]) for i in range(3)], -1); return P, U / np.linalg.norm(U, axis=-1, keepdims=True)
S2 = 24 + 6 * np.pi; sF2 = lambda v: S2 + v + 24                                                                            # rail distance of a place on floor 2 (v) and on floor 4 (u, running towards -u)
sF4 = lambda u: S2 + 48 + 6 * np.pi + 24 - u
STOP2, STOP4 = sF2(7.0), sF4(13.6)
def train_s(t):
    """distance of the locomotive: it circles, stops for me on floor 2, drops me on floor 4, goes on"""
    t = np.asarray(t, float); v = 2.0; a = STOP2 - v * (164.5 - t); b = STOP2 + (STOP4 - STOP2) * ease(*TRAIN, t, .10); c = STOP4 + v * (t - 212.) ; s = np.where(t < 160, STOP2 - 1.6 * (1) - v * (160 - t) + 0, 0); q = np.clip((t - 160) / 4.6, 0, 1); dec = STOP2 - 1.6 + 1.6 * (1 - (1 - q) ** 2) ; k = np.clip((t - 211.) / 3., 0, None); acc = np.where(k < 1, k * k * 3., 3. + v * (t - 214.)); return np.where(t < 160, s, np.where(t < TRAIN[0], dec, np.where(t < 211, b, STOP4 + acc)))
def lift_y(t):
    """height of the lift along world y: waits on floor 4 for me, later stays on floor 5"""
    t = np.asarray(t, float); early = 36 - 72 * (.5 - .5 * np.cos(2 * np.pi * np.clip(t - 6, 0, 200) / 100.)); y = np.where(t < 206, early, 36.); return np.where(t < LIFT[0], y, 36 - 72 * ease(*LIFT, t, .22))
def lift_roll(t): return np.pi * sm(*FLIP, t) * (np.asarray(t) > 240)
# ---- the path of the feet. (time, floor, u, v)
W1 = [(8.6, 1, -11.9, -.95), (10.6, 1, -10.9, -2.2), (13.0, 1, -10.75, -4.6), (22., 1, -10.6, -4.75), (24.5, 1, -9.8, -4.2), (30., 1, -7.4, -4.4), (38., 1, -1.0, -5.5), (44., 1, 3.6, -4.9), (49., 1, 6.9, -3.6), (56., 1, 7.3, -3.35), (60.5, 1, 12.0, -1.9), (64.4, 1, 20.4, -1.22), (66., 1, 22.9, -1.2)]
W2 = [(94., 2, -22.9, -1.2), (97., 2, -21.2, -1.2), (102., 2, -18.6, -1.45), (105., 2, -18.0, -1.72), (112., 2, -17.8, -1.7), (116., 2, -17.6, -1.1), (146., 2, -17.5, -.7), (149., 2, -16.7, .3), (158., 2, -10.6, 3.1), (166., 2, -7.1, 5.1), (170.2, 2, -6.55, 5.45), (172., 2, -5.45, 5.45)]
W4 = [(208.6, 4, 14.9, -5.4), (210.4, 4, 14.4, -4.3), (214., 4, 13.4, -3.0), (222., 4, 11.6, -1.2), (230., 4, 10.6, -.1), (236., 4, 9.6, 0.), (239.5, 4, 8.15, .05), (246., 4, 7.95, .1)]
W5 = [(288.4, 5, 7.3, .1), (290.6, 5, 5.4, .25), (298., 5, 4.7, .9), (306., 5, 3.8, 2.6), (313.5, 5, 2.2, 6.6), (318., 5, 1.35, 15.), (320., 5, 1.2, 21.2), (321., 5, 1.2, 22.9)]
W6 = [(347.5, 1, 1.2, -22.9), (349.5, 1, 1.15, -20.0), (355., 1, .2, -10.5), (359., 1, -5.0, -6.2), (362., 1, -9.6, -5.1), (366.5, 1, -10.5, -4.9), (369.5, 1, -11.3, -3.9), (376., 1, -11.35, -3.8)]
P, R, KIND = np.zeros((N, 3)), np.zeros((N, 3, 3)), np.zeros(N, int)                                                          # feet, frame (columns: two in the floor, up), 0 walk 1 stair 2 train 3 lift 4 still
def rotm(ax, a): c, s = np.cos(a), np.sin(a); i = 'xyz'.index(ax); M = np.zeros((len(a), 3, 3)); M[:, i, i] = 1; b, d = (i + 1) % 3, (i + 2) % 3; M[:, b, b] = M[:, d, d] = c; M[:, b, d], M[:, d, b] = -s, s; return M
F1 = np.stack(FR[1], 1); F2 = np.stack(FR[2], 1); F4 = np.stack([(0, 0, 1.), (-1., 0, 0), (0, -1., 0)], 1); F5 = np.stack([(0, 0, -1.), (-1., 0, 0), (0, 1., 0)], 1); F6 = np.stack([(0, 1., 0), (-1., 0, 0), (0, 0, 1.)], 1)
def walk(W, F, t0, t1):
    k = np.array(W, float); m = (T >= t0) & (T < t1); u, v = (PchipInterpolator(k[:, 0], k[:, i])(np.clip(T[m], k[0, 0], k[-1, 0])) for i in (2, 3)); ex, ey, up = FR[int(k[0, 1])]; P[m] = -up * H + u[:, None] * ex + v[:, None] * ey; R[m] = F
def ride(e, a, b, y0, F, ax, sg):
    """on the moving stair from floor a to floor b; y0 in the axes of the edge"""
    m = (T >= e[0]) & (T < e[1]); q = np.clip(1.6 + (T[m] - e[0]) * (35.5 - 3.2) / (e[1] - e[0]), 0, 35.5); x, z = step_edge(q); ang = np.pi / 2 * sm(e[0] + (e[1] - e[0]) * .5 - 3.4, e[0] + (e[1] - e[0]) * .5 + 3.4, T[m]); k = ang / (np.pi / 2); L = np.stack([x + .2 * (1 - k), np.full(len(x), y0), z - .2 * k, np.ones(len(x))], 1); P[m] = (L @ edge_frame(a, b).T)[:, :3]; R[m] = rotm(ax, sg * ang) @ F; KIND[m] = 1
walk(W1, F1, -1, E1[0]); m = T < PIT[1]; u = -16.05 + (T[m] - 0) * (4.15 / 8.6); P[m] = np.stack([u, np.full(m.sum(), -.95), pit_h(u) - 36], 1); KIND[m] = 1
yl = lambda a, b, p: float((np.linalg.inv(edge_frame(a, b)) @ np.r_[p, 1])[1])
ride(E1, 1, 2, yl(1, 2, wp(1, 24, -1.2)), F1, 'y', -1); walk(W2, F2, E1[1], TRAIN[0])
m = (T >= 172.0) & (T < 208.6); ps, us = rail_at(train_s(T[m]) - 2.35); ang = np.pi / 2 * np.clip((train_s(T[m]) - 2.35 - (S2 + 48)) / (6 * np.pi), 0, 1); P[m] = ps + us * .24; R[m] = rotm('z', ang) @ F2; KIND[m] = 2
walk(W4, F4, 208.6, LIFT[0]); m = (T >= LIFT[0]) & (T < 288.4); a = lift_roll(T[m]); up = rotm('x', a) @ np.array([0, -1., 0]); P[m] = np.stack([np.full(m.sum(), 7.95), lift_y(T[m]), 0 * a + .1], 1) + 0 * up; R[m] = rotm('x', a) @ F4; KIND[m] = 3
CAB = 1.15                                                                                                                   # the cab turns about its middle, 1.15 m above its floor
P[m] = np.stack([np.full(m.sum(), 7.95), lift_y(T[m]) - np.interp(lift_y(T[m]), [-36, 36], [-CAB, CAB]), np.full(m.sum(), .1)], 1) - up * CAB
walk(W5, F5, 288.4, E2[0]); ride(E2, 1, 5, yl(1, 5, wp(5, 1.2, 24)), F1, 'x', 0)
m = (T >= E2[0]) & (T < E2[1]); q = np.clip(35.5 - 1.6 - (T[m] - E2[0]) * (35.5 - 3.2) / (E2[1] - E2[0]), 0, 35.5); x, z = step_edge(q); mid = sum(E2) / 2; k = sm(mid - 3.4, mid + 3.4, T[m]); L = np.stack([x + .2 * k, np.full(len(x), yl(1, 5, wp(5, 1.2, 24))), z - .2 * (1 - k), np.ones(len(x))], 1); P[m] = (L @ edge_frame(1, 5).T)[:, :3]; R[m] = rotm('x', np.pi / 2 * k) @ F5; KIND[m] = 1
walk(W6, F6, E2[1], N); m = T >= BLACK[1] - 1.; SILL = wp(1, -11.0, -7.80, .30); P[m] = SILL; R[m] = F6; KIND[m] = 4
sp = np.linalg.norm(np.gradient(P, 1 / HZ, axis=0), axis=1)
for a, b in ((-1, BLACK[1] - 1.2),): i, j = ix(a), ix(b); P[i:j] = gaussian_filter1d(P[i:j], .16 * HZ, axis=0, mode='nearest')
spd = np.linalg.norm(np.gradient(P, 1 / HZ, axis=0), axis=1); wk = gaussian_filter1d(np.where(KIND == 0, np.clip(spd / .9, 0, 1), 0.), .18 * HZ); pace = np.cumsum(np.clip(1.15 + .55 * spd, 1.2, 2.2) * (wk > .02)) / HZ                   # steps done
EYE = 1.60 * np.ones(N); EYE = np.interp(T, [-1, 170.4, 172.6, 207.6, 209.8, 500], [1.6, 1.6, 1.10, 1.10, 1.6, 1.6]); EYE = gaussian_filter1d(EYE, .3 * HZ)
# ---- what the camera looks at: (time, place, field of view). a place is (floor, u, v, h) or world xyz or a name
F_ = lambda k, u, v, h=1.4: wp(k, u, v, h)
RED = [(0, 76.5, 'stand', (2, -13.0, 1.2, 80.)), (77., 100., 'ride12', 0), (100., 172., 'stand', (1, 4.3, -1.9, 0.)), (172., 206., 'none', 0), (206., 260., 'none', 0), (260., E2[0] - 4., 'none', 0), (E2[0] - 4., E2[1] + 6., 'ride51', 0), (E2[1] + 6, BLACK[0] + 3, 'window', 0), (BLACK[1] - 1, 999, 'window', 0)]
def red_ride12(t): q = 35.5 - 1.2 - (t - 71.2) * (35.5 - 2.4) / 26.; x, z = step_edge(np.clip(q, 0, 35.5)); k = float(q < 17.75); L = np.array([x + .2 * k, yl(1, 2, wp(1, 24, 1.2)), z - .2 * (1 - k), 1.]); return (edge_frame(1, 2) @ L)[:3], (1 if k else 2)
def red_ride51(t): q = 35.5 - 1.6 - 3. - (t - E2[0]) * (35.5 - 3.2) / (E2[1] - E2[0]); q0 = q; x, z = step_edge(np.clip(q, 0, 35.5)); k = 1 - float(sm(17.75 - 2.4, 17.75 + 2.4, q)); L = np.array([x + .2 * k, yl(1, 5, wp(5, 3.0, 24)), z - .2 * (1 - k), 1.]); return (edge_frame(1, 5) @ L)[:3], k
def red_head(t):
    if 77 <= t < 100: p, f = red_ride12(t); return p + FR[f][2] * 1.45
    if E2[0] - 4 <= t < E2[1] + 6: p, k = red_ride51(t); u = FR[5][2] * np.cos(np.pi / 2 * k) + FR[1][2] * np.sin(np.pi / 2 * k); return p + u * 1.55
    if t < 77: return wp(2, -13., 1.2, 1.4)
    if t < 172: return wp(1, 4.3, -1.9, 1.0)
    return wp(1, -9.5, -7.8, 1.75)
BALL = np.zeros(3); CORNER = lambda x, y, z: np.array([x, y, z]) * 28.
LOOK = [(-1, F_(6, 6, 0, 0), 84), (2.0, F_(6, 2, 0, 0), 86), (5.0, (3., 0, 2.), 86), (7.8, (10., -3., -14.), 84), (9.6, F_(5, -4, 26, 0), 82), (11.2, F_(1, -10.9, -7.8, 1.6), 74), (13.2, F_(1, -10.95, -7.8, 1.75), 60), (15.6, F_(1, -11.0, -7.8, 1.85), 46), (18.6, F_(1, -11.0, -7.8, 1.82), 40), (20.4, F_(1, -8.6, -7.8, 1.6), 58), (22.6, (4., -8, -20.), 80), (25.0, (6., 0, 0.), 86), (28.0, F_(6, 6, -4, 0), 88), (31.0, (0, 0, 2.), 84), (34., (3., 1., -24.), 80), (36.5, 'red', 70), (39.2, 'red', 26), (42.6, 'red', 22), (44.6, F_(2, -12, 0, 2), 66), (46.8, F_(1, 11, 2.0, 2.2), 74), (50., F_(1, 9.0, -3.55, 1.45), 60), (52.4, F_(1, 9.0, -3.55, 1.45), 40), (55.4, F_(1, 9.0, -3.55, 1.40), 40), (57.4, F_(1, 16, 1, 3.), 74), (60., (14., 8., 10.), 84), (63., F_(1, 26, -1.2, 3.), 78), (66.6, F_(2, -20, -1, 1.), 78)]
LOOK += [(70., F_(6, -4, 0, 3), 80), (73., F_(6, -2, 0, 3), 76), (77.4, F_(6, -6, 0, 3), 76), (79.6, 'red', 70), (81.6, 'red', 58), (84.4, 'red', 60), (86., 'red', 72), (88.4, F_(2, -6, -2, 1.5), 80), (92., F_(2, 0, 0, 2.5), 82), (97., F_(2, -8, 1.5, 1.2), 80), (101., F_(2, -15.5, -2.4, .9), 74), (105.6, 'tray', 60), (108.4, 'tray', 44), (112., 'tray', 46), (115., (12., 0., -6.), 80), (118.6, F_(3, -2, 0, 9.), 78), (122., F_(3, 0, 0, 2.5), 60), (125.6, F_(3, 0, 0, 2.2), 26), (131., F_(3, 0, 0, 2.2), 15), (141., F_(3, 0, 0, 2.2), 14), (144.4, F_(3, 0, 0, 2.2), 34), (147.6, F_(1, 6, 0, 1.5), 64), (150.2, 'red', 40), (154., 'red', 11), (157.6, 'red', 9.5), (159.6, 'red', 40), (161.6, F_(2, -5.4, -2, 1.0), 72), (164.6, F_(2, -5.4, 4., .9), 72), (168.6, F_(2, -5.4, 7.2, .9), 72), (171.6, F_(2, -5.4, 14, 1.2), 78)]
LOOK += [(175., F_(2, -5.4, 24, 3), 82), (181., F_(4, 20, -6, 1.0), 84), (186., F_(4, 14, -3, 1.), 84), (190.5, (4., 8., 0.), 82), (193.6, F_(2, -2, 8, 1.), 82), (199., F_(2, 0, 0, 1.), 80), (202.6, F_(2, 0, 4, 1.), 80), (205.4, F_(4, 6, -3, 1.), 80), (209.6, F_(4, 9, -2, .2), 78), (213., F_(4, 10.4, -2., 0.), 72), (217., F_(4, 0, 0, 3.), 76), (221., (0, 10., 0.), 80), (225., F_(4, 0, 0, 2.), 80), (229.6, F_(4, 7.6, 0, 2.2), 78), (233.4, F_(4, 8.6, -1.42, 1.3), 66), (236.0, F_(4, 8.25, -1.42, 1.3), 50), (240.2, 'panel', 44), (244.2, 'panel', 36), (247.6, 'panel', 42), (250.6, F_(4, 0, 0, 1.), 78), (256., F_(4, -4, 0, 0.), 84), (260., (0, 5., 0.), 80), (266., BALL, 74), (272., (0, -4., 0.), 80), (278., F_(5, -3, 0, 1.), 82), (285., F_(5, -2, 0, 1.5), 78), (289.6, F_(5, 0, 0, 1.8), 72), (294., F_(5, 0, 0, 1.75), 52), (299., F_(5, .6, .8, 1.75), 56), (303., F_(5, 0, 0, 1.7), 66), (307.6, F_(5, 0, 14, 1.8), 78), (312., F_(5, 1, 24, 2.), 78), (315.6, F_(5, 0, 8, 1.6), 78), (317.0, F_(5, 0, 1., 1.6), 60), (319.4, F_(5, 0, .5, 1.6), 56), (321.2, F_(1, 0, -10., 3.), 78)]
LOOK += [(325., 'red', 66), (329., 'red', 52), (333., 'red', 46), (336.4, 'red', 34), (340.2, 'red', 26), (342.6, 'red', 40), (345., F_(1, 0, -8., 1.5), 76), (349., (2., 2., 6.), 86), (352.6, (-2., 6., 0.), 84), (356., F_(1, -10, -6., 1.4), 76), (360.4, F_(1, -10.4, -7.8, 1.5), 66), (363., F_(1, -11.0, -7.8, 1.0), 52), (365.4, F_(1, -9.6, -7.8, 1.85), 40), (367.6, F_(1, -9.5, -7.8, 1.9), 34), (369.8, F_(1, -14., -.4, 0.), 74), (372.4, F_(1, -6., 0, 2.4), 80), (378., F_(1, -6., 0, 2.4), 80), (382., F_(1, -11.6, 1.5, 1.15), 74), (399.5, F_(1, -11.6, 1.5, 1.15), 74), (406.4, F_(1, -11.9, -.6, 1.25), 44), (409., F_(1, -11.95, -.95, 1.42), 31), (500., F_(1, -11.95, -.95, 1.42), 31)]
TRAYAT = np.array([2, -17.24, -2.92, .80]); PANEL = lambda t: panel_at(t)
def cab_frame(t): a = float(lift_roll(t)); Rm = rotm('x', np.array([a]))[0]; up = Rm @ np.array([0, -1., 0]); y = float(lift_y(t)); c = np.array([7.6, y - np.interp(y, [-36, 36], [-CAB, CAB]), 0.]); M = np.eye(4); M[:3, 0] = [1, 0, 0]; M[:3, 2] = up; M[:3, 1] = np.cross(up, [1, 0, 0]); M[:3, 3] = c - up * CAB; return M           # floor middle, z up
def panel_at(t): return (cab_frame(t) @ np.array([-.30, -.98, 1.32, 1.]))[:3]
def place(p, t):
    if isinstance(p, str): return red_head(t) if p == 'red' else wp(*TRAYAT) if p == 'tray' else panel_at(t)
    return np.asarray(p, float)
def cameras():
    up = R[:, :, 2]; eye = P + up * EYE[:, None]; near = {}
    names = ('red', 'tray', 'panel'); keyt = np.array([k[0] for k in LOOK]); aims = {}
    def ang(p, i): d = R[i].T @ (p - eye[i]); return np.arctan2(d[1], d[0]), np.arctan2(d[2], np.hypot(d[0], d[1]))
    Y, Q, V = [], [], []; y0 = None
    for t, p, f in LOOK: i = ix(t); y, q = ang(place(p, t), i); y = y if y0 is None else y + 2 * np.pi * np.round((y0 - y) / (2 * np.pi)); y0 = y; Y.append(y); Q.append(q); V.append(np.log(f))
    a = PchipInterpolator(keyt, Y)(T.clip(keyt[0], keyt[-1])); b = PchipInterpolator(keyt, Q)(T.clip(keyt[0], keyt[-1])); f = np.exp(PchipInterpolator(keyt, V)(T.clip(keyt[0], keyt[-1])))
    for (t0, p0, _), (t1, p1, _) in zip(LOOK[:-1], LOOK[1:]):                                                                  # stay on a thing between two keys on it, also when both move
        same = (isinstance(p0, str) and isinstance(p1, str) and p0 == p1) or (not isinstance(p0, str) and not isinstance(p1, str) and np.linalg.norm(np.asarray(p0) - np.asarray(p1)) < 3.)
        if same:
            for i in range(ix(t0), ix(t1)):
                w = (T[i] - t0) / (t1 - t0); p = place(p0, T[i]) if isinstance(p0, str) else np.asarray(p0) * (1 - w * w * (3 - 2 * w)) + np.asarray(p1) * w * w * (3 - 2 * w); y, q = ang(p, i); a[i] = y + 2 * np.pi * np.round((a[i] - y) / (2 * np.pi)); b[i] = q
    still = ix(BLACK[1] - 1.2); s = .22 * HZ
    for z in (a, b, f): z[:still] = gaussian_filter1d(z[:still], s, mode='nearest')
    hold = np.where(T > BLACK[1] - 1.2, 0., 1.); zoom = np.clip(f / 78., .22, 1.1); amp = hold * zoom * np.where(KIND == 1, .75, 1.); st = 2 * np.pi * pace / 2; bob = wk * hold
    a += np.radians(.55) * amp * noise(1, .15, .7) + np.radians(.10) * amp * noise(2, 1.2, 4.) + np.radians(.35) * bob * np.sin(st) * zoom; b += np.radians(.42) * amp * noise(3, .15, .8) + np.radians(.09) * amp * noise(4, 1.2, 5.) + np.radians(.28) * bob * np.sin(2 * st + .6) * zoom; roll = np.radians(.5) * amp * noise(5, .1, .5) + np.radians(.35) * bob * np.sin(st + .4)
    d = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], 1); fwd = np.einsum('nij,nj->ni', R, d); x = np.cross(fwd, up); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(x, fwd); c, s_ = np.cos(roll)[:, None], np.sin(roll)[:, None]; x, y = x * c + y * s_, y * c - x * s_
    e = eye + up * (.020 * bob * -np.cos(2 * st) + .006 * hold * noise(6, .15, .5))[:, None] + x * (.016 * bob * np.sin(st) + .008 * hold * noise(7, .1, .4))[:, None]; return e, x, y, fwd, f
E_, X_, Y_, Z_, FOV = cameras()
def cam(t):
    i = (np.clip(t, 0, END) + 1) * HZ; k = int(i); w = i - k; L = lambda a: a[k] * (1 - w) + a[k + 1] * w; x, y, z = L(X_), L(Y_), L(Z_); z = z / np.linalg.norm(z); x = x - z * (x @ z); x /= np.linalg.norm(x); return L(E_), x, np.cross(x, z), z
fov = lambda t: float(np.interp(t, T, FOV))
# ---- lamps. each floor goes dark quarter by quarter; quarter = (u > 0) + 2 (v > 0)
ORDER = {6: (0, 2, 1, 3), 3: (3, 1, 2, 0), 2: (0, 2, 1, 3), 4: (3, 1, 2, 0), 5: (1, 0, 3, 2), 1: (3, 1, 2, 0)}; GAP = {6: 1.7, 3: 1.6, 2: 1.9, 4: 1.7, 5: 1.5, 1: 1.0}
def off_at(k, q): return CLOSE[k] + ORDER[k].index(q) * GAP[k] if k != 1 else CLOSE[1] - 3.2 + ORDER[1].index(q) * GAP[1]
def on_at(k, q): return OPEN + (0. if (k, q) == (1, 0) else 3.0 + (k * 7 + q * 3) % 11 * .28 + (0 if k == 1 else .9))
def levels(t):
    L = np.ones(28)
    for k in range(1, 7):
        for q in range(4): a, b = off_at(k, q), on_at(k, q); L[k * 4 + q] = 1. if t < a else 1. * (np.exp(-(t - a) * 14)) if t < b else (1. if t > b + .55 else (.75 if (t - b) % .17 < .07 else .05))
    return L
LAMP = lambda t: float(np.interp(t, [CLOSE[1] - .4, CLOSE[1] + 1.2, OPEN + 4.2, OPEN + 6.5], [1, 0, 0, 1])); ALWAYS = lambda t: float(np.interp(t, [CLOSE[1] - .1, CLOSE[1], OPEN + 3, OPEN + 3.1], [1, .5, .5, 1]))
def faces(t):
    """the lamp in the middle has a shutter towards each floor"""
    return np.array([1.] + [1. if k == 1 or t > OPEN else 1. - float(sm(off_at(k, ORDER[k][3]) + .2, off_at(k, ORDER[k][3]) + 3.0, t)) for k in range(1, 7)])
hand = lambda t: float(np.interp(t, [0, 11, 13.5, 19.5, 22, 194, 200, 254, 262, 300, 316, 340, 350, 359, 361.5, 367, 370, 374, 376, 383, 383.1, 386, 390.2, 393.], [1, 1, 1.45, 1.45, 1, 1, 1.05, 1.05, 1.1, 1.1, 1.25, 1.35, 1.4, 1.4, 1.6, 1.6, 1.45, 1.45, 2., 2., 2.6, 2.6, 1.5, 1.1]))
def _meter():
    """slow exposure of a camera: darker views open it up a little, bright ones close it"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'meter.npz')
    if not os.path.exists(f): return None
    z = np.load(f); g = np.clip(.45 * np.log(.24 / z['a'][:, 0]), np.log(.55), np.log(1.75)); T = z['t']; k = np.exp(-.5 * ((T[:, None] - T[None]) / 1.6) ** 2) * (T[None] < St_BLACK) * 1. + 1e-9; k2 = np.exp(-.5 * ((T[:, None] - T[None]) / 1.6) ** 2) * (T[None] > 392) + 1e-9; k = np.where(T[:, None] < St_BLACK, k, k2); return T, np.exp((k * g[None]).sum(1) / k.sum(1))
St_BLACK = 373.; _M = _meter()
def expo(t):
    if _M is None: return hand(t)
    a = float(np.interp(t, *_M)); w = float(np.clip((t - 372) / 2.5, 0, 1) * np.clip((394 - t) / 3., 0, 1)); return a * (1 - w) + hand(t) * w
def _keys(t):
    """lamps of the shop window: x y z power"""
    p = levels(t)[4]; return [(*wp(1, -11.1, -7.22, 2.62), 7. * p), (*wp(1, -9.5, -7.22, 2.62), 6. * p), (*wp(1, -11.2, -7.35, .42), 1.1 * p), (*wp(1, -9.5, -7.35, .42), .9 * p)] if t < 24 or t > 356 else []
def keys(t):
    k = _keys(t); f = float(np.clip((t - 396) / 3, 0, 1)); return k[:3] + [(*wp(1, -11.2, -3.1, 2.9), 24. * f)] if f > 0 and len(k) > 3 else k
clock = lambda t: 360. if t < A0 else CLOSE[1] - t if t < OPEN else 360.
if __name__ == '__main__':
    v = np.linalg.norm(np.gradient(E_, 1 / HZ, axis=0), axis=1); g = np.degrees(np.arccos(np.clip((Z_[1:] * Z_[:-1]).sum(1), -1, 1))) * HZ; print('fastest walk', v[ix(9):ix(384)].max().round(2), 'at', T[ix(9) + v[ix(9):ix(384)].argmax()]); j = np.linalg.norm(np.diff(E_, axis=0), axis=1) * HZ
    for t in range(0, 408, 6): i = ix(t); print(t, KIND[i], E_[i].round(1), 'fov', FOV[i].round(), 'v', v[i].round(2), 'turn', g[i:i + HZ].max().round(), end=' | ' if t % 12 else '\n')
