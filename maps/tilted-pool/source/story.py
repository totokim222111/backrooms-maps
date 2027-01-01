"""story.py: the take. eye(t) -> place, right, up, forward; things(t); state(t); EVENTS for the sound"""
import numpy as np, os
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial.transform import Rotation as Ro, RotationSpline
from dim import *; from plan import *; import plan
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); sm5 = lambda a, b, x: (lambda q: q ** 3 * (10 - 15 * q + 6 * q * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# ---- where the feet are, room by room: on the floor, on the drain, in the valley, on the low wall
def footx(r):
    th = TH[r]
    if th <= 20: return 0., 0.
    if th < 45: return .43, 0.
    if th == 45: return 1.12, .13
    if NAME[r] == 'round': return .95, ZC - np.sqrt(2.05 ** 2 - .95 ** 2)
    return .75, float(np.interp(th, [50, 90], [.16, .34]))
FT = np.array([w(r, *(lambda q: (q[0], 0, q[1]))(footx(r)))[[0, 2]] for r in range(19)]); TALL = np.interp(np.arange(19), [0, 9, 10, 13, 14, 16, 18], [1.62, 1.62, 1.60, 1.60, 1.50, 1.36, 1.22])
def base(y):
    """middle of the head for a place of the way, without steps"""
    r = room_at(y); f, h = FT[min(r, 18)].copy(), TALL[min(r, 18)]
    if r == 9: k = float(sm(Y0[9] + 5.0, Y0[9] + 6.9, y)); g = w(9, .35 + .33 * float(sm(Y0[9] + 9.3, Y0[9] + 10.9, y)), 0, 0)[[0, 2]]; f = f * (1 - k) + g * k
    for q in (r, r + 1):                                                        # over a doorstep
        if 0 < q <= 18:
            d = y - (Y0[q] - WALL)
            if abs(d) < 1.1: k = float(sm(-1.1, 1.1, d)); f = (w(9, .68, 0, 0)[[0, 2]] if q == 10 else FT[q - 1]) * (1 - k) + FT[q] * k; h = TALL[q - 1] * (1 - k) + TALL[q] * k; h -= .05 * (1 - (d / 1.1) ** 2) ** 2
    return f, h
_T = np.arange(0, SLIP + .01, 1 / 48); _V = np.gradient(YT(_T), _T); _V = np.convolve(np.pad(_V, 12, 'edge'), np.ones(25) / 25, 'valid'); SPD = PC(_T, _V); _w = np.r_[0, np.cumsum(_V[1:] * np.diff(_T))] / .70; PHS = PC(_T, _w); EVENTS = [(float(_T[i]), 'step', float(min(1, _V[i] / 1.2)), room_at(float(YT(_T[i])))) for i in np.where(np.diff(np.floor(_w)) > 0)[0]]
def slipk(t, t0, d, a, up=.8):
    """slide of the foot: quick, then held; back up slowly"""
    x = t - t0
    return a * float(sm(0, d, x)) * (1 - float(sm(d + .25, d + .25 + up * 1.6, x)))
SLIPS = [(72.9, .30, .13), (141.6, .34, .20), (264.3, .38, .24)]; EVENTS += [(t, 'slip', a / .24, room_at(float(YT(t)))) for t, d, a in SLIPS] + [(198.6, 'slip', 1.4, 11), (SLIP, 'slip', 1.4, 18)]
BIG = PC([198.2, 198.6, 199.3, 200.2, 200.9, 201.3, 202.0, 203.1, 203.9, 205.2], [0, .05, .95, 1.80, 1.98, 1.90, 1.40, .30, .0, 0]); BIGH = PC([198.2, 198.7, 199.4, 200.4, 201.2, 202.0, 203.8, 205.0], [0, -.12, -.55, -.70, -.78, -.60, -.20, 0]); EVENTS += [(201.25, 'grab', 1., 11)]
def walk(t):
    """place of the eye and shake: up, side, roll, pitch"""
    y = float(YT(t)); f, h = base(y); v = float(np.clip(SPD(t) / 1.1, 0, 1)); p = float(PHS(t)); b = v * .028 * np.cos(2 * np.pi * p); l = v * .020 * np.sin(np.pi * p); br = .006 * np.sin(t * 1.5); P = np.array((f[0] + l, y, f[1] + h - b + br)); r = room_at(y); dn = np.array((C[r], 0, -S[r])); ro = v * .30 * np.sin(np.pi * p); pi = v * .32 * np.sin(2 * np.pi * p + .6)
    for t0, d, a in SLIPS:
        k = slipk(t, t0, d, a)
        if k: P = P + dn * k + (0, 0, -.45 * k); ro += 14 * k; pi -= 16 * k
    if 331. < t < 341.: k = float(sm5(331.6, 334., t) - sm5(337.8, 340.2, t)); P = P + np.array((.80, .10, -.10)) * k
    if 198.2 < t < 205.4: k = float(BIG(t)); P = P + dn * k + (0, 0, float(BIGH(t))); q = float(sm(198.5, 199.2, t) - sm(200.9, 202.6, t)); ro += 6.5 * q; j = float(sm(201.1, 201.25, t)) * np.exp(-max(t - 201.25, 0) * 4.5); pi += 3.2 * j * np.cos((t - 201.25) * 19); ro += 2.2 * j * np.sin((t - 201.25) * 23)
    return P, ro, pi
# ---- where I look: time, yaw (0 along the way, + downhill), pitch; or time, room, place in the room
LOOK = [(-1, 0, -1), (2.4, 1, -1.0), (5.6, 1, -1.5), (7.6, 1, 2.6, 2.9, -.4), (9.0, 1, 4.0, 4.0, -.5), (11.0, 1, -2.0, 5.4, .4), (12.7, 1, 1.4, 5.6, .1), (14.2, 1, 3.4, 6.2, -.4), (16.8, 1, .4, 9., 1.35), (18.6, 0, -2), (21.6, 0, -4), (23.4, 2, -2.3, 6., .5), (24.9, 2, .2, 6.1, .3), (26.4, 2, 3.6, 6.4, -.2), (28.4, 2, 5.0, 7.2, -.4), (31., 2, .3, 9., 1.3), (34.2, 6, -3),
        (37.2, 3, 5.2, 6.5, .1), (40.6, 3, 8.2, 9.0, .8), (43.2, 3, -3.0, 11.6, 1.6), (46., 0, -2), (50., 0, 0), (52.8, 4, -2.3, 8.2, .4), (55.2, 4, -1.2, 9.4, .1), (57.6, 4, 1.9, 10.6, -.2), (60.6, 0, -2), (64., 5, 5.4, 4.4, 1.5), (65.8, 5, 5.6, 5.0, 1.0), (68.2, 5, -4.2, 7.8, 1.6), (69.9, 5, -4.6, 7.6, .7), (71.3, 5, -1.2, 9.2, .2), (72.6, 5, 3.4, 10.2, -.2), (74.9, 5, .8, 12., 1.2), (77., 0, -3),
        (79.6, 6, -7., 8.6, .5), (82., 6, -8.4, 6., .5), (83.8, 6, -4.5, 4.4, .3), (85.7, 6, 3.0, 5.4, .1), (87.9, 6, -5.5, 6.4, .4), (89.6, 6, -.5, 8.0, .1), (91.6, 6, 9.0, 8.4, -.6), (94., 6, -5.0, 11., .5), (97., 6, .6, 13.8, .4), (99.4, 6, 11.5, 14.4, -.6), (102.6, 0, -4), (106.4, 7, -4., 6.8, 1.0), (108.6, 7, -9.6, 6.0, 1.3), (111.6, 7, -8.2, 6.0, 1.1), (114., 7, -3.6, 6.2, .5), (117., 7, .8, 6.6, .1), (119.4, 7, 7.0, 6.4, -.8), (122., 7, 2.0, 8.6, .0), (125., 7, 5.0, 10.6, -.4), (128., 0, -4),
        (131.4, 8, -5., 7.4, .6), (134.4, 8, -9., 6.4, .8), (137.6, 8, -5.4, 5.4, .5), (140.4, 8, -1.4, 5.8, .2), (142., 8, 1.6, 6.4, .0), (144.6, 8, -5.8, 9.4, .5), (148.6, 8, -1.8, 11.2, .4), (151.6, 8, 4.4, 12.2, .2), (154.6, 0, -3), (158., 2, -10), (160.6, 9, .9, 7.4, .3), (163.6, 9, -4.2, 8.2, .6), (167., 9, .9, 8.6, 4.4), (170.4, 9, .3, 11.8, 2.2), (173.8, 2, -4), (177., -8, 4), (179.4, 10, -1.5, 4.9, 1.35), (182.0, 10, -.6, 6.6, 1.0), (185.6, 10, 5.6, 7.6, .4), (187.8, 2, -4),
        (190.8, 6, -14), (194., 11, 9., 6.4, .2), (196.6, 11, 19., 6.2, -.4), (198.3, 11, 1.6, 7.0, .2), (199.8, 11, 4.4, 8.4, .2), (201.2, 11, 3.0, 9.2, .8), (203.6, 11, .8, 11.2, 1.0), (206.6, 11, 11., 9.6, .6), (209.4, 11, .5, 12., 1.3), (212., 2, -4), (214.4, 12, 14., 14., 3.4), (218.4, 12, 28., 9.6, .6), (222.6, 12, 11., 13., 5.5), (224.8, 12, 4.6, 12., .4), (227.2, 12, 12., 11.6, -.5), (229.2, 12, 27., 11., -1.4), (232.2, 12, 9., 1.4, .2), (235.2, 12, 14., 18.4, .1), (238.4, 4, -5),
        (243., 0, 0), (246., 13, -1.2, 9., 2.8), (249., 13, 1.2, 12., 1.4), (251.6, 0, -4), (254.6, 14, 8., 7.2, 5.4), (258.8, 14, 8.6, 7., 4.8), (261.4, 14, 8.8, 7., 4.6), (263.0, 14, 21., 6.8, 1.4), (264.8, 14, 23., 7.2, .6), (267., 14, 5., 11.6, 3.), (269.4, 3, -5), (273.4, 15, -.6, 7.0, .8), (276.2, 15, -1.75, 5.7, .5), (279., 15, -1.7, 5.8, .5), (280.9, 15, 4.6, 6.6, -.4), (282.4, 15, .8, 9.5, 1.1), (285.4, 15, -1.45, 5.8, .5), (287.4, 15, -1.55, 5.75, .5), (290.2, 4, -5), (291.4, 3, -5),
        (293.6, 16, 6., 7., -.2), (298., 16, 9., 7.5, 0), (301.4, 16, -1.4, 10.4, .3), (304.4, 2, -4), (308.6, 17, -.5, 8.8, .3), (312., 17, -.7, 9.2, .1), (314.6, 17, -.62, 7.4, .0), (316.6, 17, -.60, 5.9, .0), (318.8, 17, -.55, 4.55, .0), (320.6, 17, -.55, 3.6, .1), (323.4, 17, -.2, 9.6, .5), (325.6, 17, .4, 12., 1.3), (327.4, 4, -3), (330., 18, 4., 6.2, 1.0), (333.8, 18, 21., 5.2, .9), (337.4, 18, 23., 5.6, 1.1), (341.6, 18, .7, 5.0, .4), (345.6, 18, .55, 5.0, .35), (347.4, 18, 4.5, 6.0, 1.0), (SLIP + .2, 18, 9., 6.0, 1.0)]
def _look():
    K = []
    for q in LOOK:
        if len(q) == 3: K.append(q); continue
        t, r, x, y, z = q; d = w(r, x, y, z) - walk(max(t, 0))[0]; K.append((t, np.degrees(np.arctan2(d[0], d[1])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))))
    K = np.array(K, float); K[:, 1] = np.degrees(np.unwrap(np.radians(K[:, 1]))); T_ = np.arange(-1, SLIP + 1, 1 / 24); out = []
    for i in (1, 2): v = PC(K[:, 0], K[:, i], extrapolate=True)(np.clip(T_, K[0, 0], K[-1, 0])); g = np.exp(-.5 * (np.arange(-14, 15) / 5.) ** 2); g /= g.sum(); out.append(PC(T_, np.convolve(np.pad(v, 14, 'edge'), g, 'valid')))
    return out
YAW, PIT = _look()
def frame(yaw, pit, roll): y, p, o = np.radians((yaw, pit, roll)); f = np.array((np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p))); x = np.array((np.cos(y), -np.sin(y), 0.)); u = np.cross(x, f); return x * np.cos(o) - u * np.sin(o), u * np.cos(o) + x * np.sin(o), f
def eyeA(t): P, ro, pi = walk(t); return (P, *frame(float(YAW(t)), float(PIT(t)) + pi, ro))
# ---- the fall, the water, the room that is a room again
R18 = W(18)[:3, :3]; ZW = LEV[18]; _P0 = walk(SLIP)[0]; TW_ = SLIP + .55 + np.sqrt(2 * (_P0[2] - .45 - ZW) / 9.81); OUT = 363.6
def fallp(t):
    x = t - SLIP; X = _P0[0] + (.42 - _P0[0]) * float(sm(.05, 1.25, x)); Y = _P0[1] + 1.35 * float(sm(.1, 2.4, x)); z0 = _P0[2] - .45 * float(sm(0, .75, x)); q = max(x - .55, 0.); Z = z0 - 4.905 * q * q
    if t > TW_: u = t - TW_; v = 9.81 * (TW_ - SLIP - .55); D = 3.1; Z = ZW - D * (1 - np.exp(-v / D * u)) 
    return np.array((X, Y, Z))
_L = lambda p: W(18)[:3, :3] @ (np.asarray(p, float) - 0) + W(18)[:3, 3]
WLK = [(OUT - 1.2, 23.95, 9.42), (OUT, 23.1, 9.45), (366., 21.2, 9.45), (369., 19.9, 9.45), (372., 18.9, 9.45), (378., 14.6, 9.62), (384., 9.9, 9.90), (390., 5.2, 9.62), (394., 2.75, 9.25), (397., 1.45, 8.35), (400., .55, 7.05), (403., .1, 6.3), (406., 0., 6.05), (END + 2, 0., 6.0)]; _W = np.array(WLK); WX_, WY_ = (PC(_W[:, 0], _W[:, i]) for i in (1, 2)); _T2 = np.arange(OUT - 1.2, END + 1, 1 / 48); _v2 = np.hypot(np.gradient(WX_(_T2), _T2), np.gradient(WY_(_T2), _T2)); SPD2 = PC(_T2, _v2); _w2 = np.r_[0, np.cumsum(_v2[1:] * np.diff(_T2))] / .66; PH2 = PC(_T2, _w2); EVENTS += [(float(_T2[i]), 'step', float(min(1, _v2[i] / 1.1)), 18) for i in np.where(np.diff(np.floor(_w2)) > 0)[0] if OUT + .5 < _T2[i] < 404.5]
# yaw in the room: 0 = back along the pool (-x), + right (towards the next door, +y)
L2 = np.array([(OUT - 2, 0, 2), (OUT, -2, 0), (364.8, -4, -4), (366.6, -70, -3), (368.8, -168, -1), (370.8, -176, 0), (372.8, -100, -2), (375., -12, -4), (378., -16, -9), (382., -9, -5), (386., -3, -5), (390., -10, -6), (394., -2, -2), (397.5, 22, 0), (400.5, 66, 0), (403.5, 88, 0), (406., 90, -.4), (END + 2, 90, -.4)], float); Y2, P2 = (PC(L2[:, 0], L2[:, i]) for i in (1, 2))
def eyeD(t):
    q = np.clip(t, OUT - 1.2, END + 1); v = float(np.clip(SPD2(q) / 1.0, 0, 1)); p = float(PH2(q)); b = v * .028 * np.cos(2 * np.pi * p); l = v * .02 * np.sin(np.pi * p); yw, pt, ro = np.radians((float(Y2(q)), float(P2(q)) + v * .3 * np.sin(2 * np.pi * p + .6), v * .3 * np.sin(np.pi * p))); f = np.array((-np.cos(yw) * np.cos(pt), np.sin(yw) * np.cos(pt), np.sin(pt))); x = np.array((np.sin(yw), np.cos(yw), 0.)); u = np.cross(x, f); return _L((float(WX_(q)), float(WY_(q)) + l, 1.62 - b + .006 * np.sin(t * 1.5))), R18 @ (x * np.cos(ro) - u * np.sin(ro)), R18 @ (u * np.cos(ro) + x * np.sin(ro)), R18 @ f
def _rot():
    K = []; mat3 = lambda e: np.stack([e[1], e[2], -e[3]], 1)
    for t in np.arange(SLIP - .3, SLIP + .01, .1): K.append((t, mat3(eyeA(t))))
    def k(t, f, up): f = unit(f); x = unit(np.cross(f, up)); K.append((t, np.stack([x, np.cross(x, f), -f], 1)))
    Zu, Xu = np.array((0, 0, 1.)), np.array((1., 0, 0)); k(SLIP + .75, (.55, .62, -.62), (.10, 0, 1)); k(SLIP + 1.7, (.12, .42, -.95), (.12, .5, .6)); k(TW_ + .15, (.05, .30, -1.), (.10, .8, .3)); k(TW_ + 2.2, (-.10, .62, -.70), (.35, .5, .6)); k(TW_ + 4.6, (.10, .95, -.05), (.62, .0, .72)); k(TW_ + 7.2, (.06, .72, .62), (.95, -.1, .15)); k(OUT - 2.2, (.02, .16, .98), (1, 0, 0))
    for t in np.arange(OUT - 1.2, OUT - .85, .1): K.append((t, mat3(eyeD(t))))
    return RotationSpline([a for a, _ in K], Ro.from_matrix([b for _, b in K]))
ROT = _rot(); _B = [(TW_ + 1.2, fallp(TW_ + 1.2)), (TW_ + 1.5, fallp(TW_ + 1.5))]; _pd = eyeD(OUT - 1.2)[0]; UW = PC([_B[0][0], _B[1][0], TW_ + 5., TW_ + 8., OUT - 2.0, OUT - 1.2, OUT - 1.1], np.array([_B[0][1], _B[1][1], (.35, Y0[18] + 7.3, ZW - 2.9), (.40, Y0[18] + 8.6, ZW - 2.45), (.38, Y0[18] + 9.3, ZW - 1.45), _pd, eyeD(OUT - 1.1)[0]]))
def eye(t):
    if t <= SLIP: return eyeA(t)
    if t >= OUT - 1.2: return eyeD(t)
    P = fallp(t) if t < TW_ + 1.2 else UW(t); M = ROT(t).as_matrix(); P = P + (.012 * np.sin(t * .9), .012 * np.sin(t * .7), 0) if t > TW_ + 1.6 and False else P; return P, M[:, 0], M[:, 1], -M[:, 2]
FOV = PC([0, 210, 216, 238, 244, SLIP, SLIP + 1.6, TW_ + 1, OUT, 372, 400, 406, END], [74, 74, 80, 80, 74, 74, 82, 76, 74, 74, 74, 74, 74]); fov = lambda t: float(FOV(np.clip(t, 0, END)))
EX = np.array([(0, 1.), (31, 1.), (35, 1.08), (46, 1.08), (50, 1.12), (60, 1.1), (64, .98), (76, .98), (80, .74), (103, .76), (107, 1.1), (128, 1.1), (132, 1.12), (154, 1.12), (158, 1.05), (173, 1.05), (177, 1.2), (187, 1.15), (191, .92), (211, .9), (215, .66), (239, .66), (243, 1.18), (251, 1.1), (255, .80), (269, .84), (273, 1.05), (289, 1.1), (294, 2.5), (304, 2.3), (309, 1.18), (326, 1.12), (330, 1.), (TW_ - .3, 1.), (TW_ + .6, 2.3), (358., 2.0), (OUT - 1.6, 1.45), (OUT + .8, 1.), (END, 1.)]); expo = lambda t: float(np.interp(t, EX[:, 0], EX[:, 1]))
# ---- loose things
DATA = {}
def load():
    for k in plan.SIMS:
        f = f'{os.path.dirname(os.path.abspath(__file__))}/data/sim_{k}.npz'
        if k != 'short' and os.path.exists(f): z = np.load(f); DATA[k] = {q: z[q] for q in ('out', 'slide', 'knock', 'wet', 'look', 'rad', 'r', 't0', 'kind')}
load()
def qmat(q): x, y, z, w_ = q[:, 1], q[:, 2], q[:, 3], q[:, 0]; R = np.empty((len(q), 3, 3)); R[:, 0] = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w_), 2 * (x * z + y * w_)], 1); R[:, 1] = np.stack([2 * (x * y + z * w_), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w_)], 1); R[:, 2] = np.stack([2 * (x * z - y * w_), 2 * (y * z + x * w_), 1 - 2 * (x * x + y * y)], 1); return R
def tracks(d, t, r=None, sc=None):
    o = d['out']; u = np.clip((t - float(d['t0'])) * 60, 0, len(o) - 1.001); i = int(u); f = u - i; a, b = o[i], o[i + 1]; P = a[:, :3] * (1 - f) + b[:, :3] * f; s = np.sign((a[:, 3:] * b[:, 3:]).sum(1, keepdims=True)); q = a[:, 3:] * (1 - f) + b[:, 3:] * f * np.where(s == 0, 1, s); q /= np.linalg.norm(q, axis=1, keepdims=True); M = np.tile(np.eye(4), (len(P), 1, 1)); M[:, :3, :3] = qmat(q) * d['rad'][:, None, None]; M[:, :3, 3] = P; return W(int(d['r']) if r is None else r) @ M
def put(r, x, y, yaw, z, s=1.): M = np.eye(4); c, n = np.cos(yaw), np.sin(yaw); M[:3, :3] = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]]) * s; M[:3, 3] = x, y, z; return W(r) @ M
def fly(P0, V0, tau, size, long_):
    """drops on their way: drawn out along the speed"""
    g = np.array((0, 0, -9.81)); P = P0 + V0 * tau[:, None] + .5 * g * tau[:, None] ** 2; V = V0 + g * tau[:, None]; s = np.linalg.norm(V, axis=1, keepdims=True); z = V / np.maximum(s, 1e-6); a = np.where(np.abs(z[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]); x = np.cross(a, z); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(z, x); M = np.tile(np.eye(4), (len(P), 1, 1)); L = size * (1 + long_ * np.minimum(s[:, 0], 9.)); M[:, :3, 0] = x * size[:, None]; M[:, :3, 1] = y * size[:, None]; M[:, :3, 2] = z * L[:, None]; M[:, :3, 3] = P; return M
_g = np.random.default_rng(21)
# mushroom: a curtain that falls plumb; showers: they start when I come
MR = 1.13; _mo = np.array((5.6, 4.3, -.8)); _ma = np.linspace(0, 2 * np.pi, 41)[:-1]; _mp = np.array([w(5, *(_mo + (np.cos(a) * MR, np.sin(a) * MR, 2.43))) for a in _ma]); _mf = np.sqrt(2 * np.maximum(_mp[:, 2] - LEV[5], .05) / 9.81); _mph = _g.random((40, 7))
SHOWER = (1.6, 3.2, 4.8, 6.4); SHT = [when(10, y) - 2.3 for y in SHOWER]; _sh = np.array([(-3. + .52 + .075 * np.cos(a) * q, y + .075 * np.sin(a) * q, 2.40) for y in SHOWER for q, n in ((.35, 5), (1., 9)) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]]); _sw = w(10, _sh[:, 0], _sh[:, 1], _sh[:, 2]); _si = np.repeat(np.arange(4), 14); _nz = W(10)[:3, :3] @ (0, 0, -1.); _sph = _g.random((56, 9)); EVENTS += [(t, 'shower', 1., 10) for t in SHT]
def rainm(t):
    k = np.arange(7) / 7.; tau = ((t / _mf[:, None] + _mph[:, :1] + k) % 1.) * _mf[:, None]; P = np.repeat(_mp, 7, 0); V = np.zeros_like(P); V[:, 0] = np.repeat(np.cos(_ma) * .12, 7); V[:, 1] = np.repeat(np.sin(_ma) * .12, 7); return fly(P, V, tau.ravel(), .0042 + .0035 * _mph.ravel(), 1.9)
def showers_(t):
    V0 = _nz * 2.2; h = 3.55; vz = -V0[2]; tf = (-vz + np.sqrt(vz * vz + 2 * 9.81 * h)) / 9.81; k = np.arange(9) / 9.; on = np.array(SHT)[_si]; tau = (((t / tf + _sph[:, :1] + k) % 1.) * tf); ok = (t - tau) > on[:, None]; n = np.repeat(np.arange(56), 9).reshape(56, 9); j = n[ok]; T_ = tau[ok]; P = _sw[j]; V = np.tile(V0, (len(j), 1)) + (_sph[j][:, 1:4] - .5) * .22; M = fly(P, V, T_, .0032 + .0016 * _sph[ok], 2.6); L_ = (M[:, 0, 3] * C[10] - M[:, 2, 3] * S[10], M[:, 0, 3] * S[10] + M[:, 2, 3] * C[10] + ZC); return M[L_[1] > .01]
# splashes out of the tracks
def _spl():
    o = []
    for k, d in DATA.items():
        wt, P = d['wet'], d['out'][:, :, :3]; r = int(d['r']); t0 = float(d['t0'])
        for i in range(wt.shape[1]):
            on = wt[:, i] > .02; e = np.flatnonzero(on[1:] & ~on[:-1]) + 1; last = -99
            for f in e:
                if f - last < 24 or on[max(f - 40, 0):f].any(): continue
                v = np.linalg.norm(P[f, i] - P[max(f - 3, 0), i]) * 20; last = f
                if v < .35: continue
                X = w(r, *P[f, i]); big = {'lounger': 1.5, 'chair': 1.2, 'sign': .8, 'buoy': .7}.get(str(d['kind'][i]), .45); o.append((t0 + f / 60, X[0], X[1], float(np.clip(v / 5, .1, 1.4)) * big, r))
    return np.array(sorted(o)) if o else np.zeros((0, 5))
SPL = _spl(); SPL = np.array(sorted([tuple(s) for s in SPL] + [(TW_, .42, _P0[1] + 1.3, 1.9, 18), (OUT - .05, .35, Y0[18] + 8.7, .55, 18)])); EVENTS += [(float(s[0]), 'splash', float(s[3]), int(s[4])) for s in SPL]
def burst(t, r0):
    o = []
    for n, (ts, X, Y, a, r) in enumerate(SPL):
        x = t - ts
        if not 0 <= x < 1.5 or abs(r - r0) > 2: continue
        g = np.random.default_rng(n); k = int(np.clip(26 * a, 6, 44)); an = g.uniform(0, 2 * np.pi, k); v = g.uniform(.3, 1.3, k) * a ** .5; up = g.uniform(1.0, 4.2, k) * a ** .6; V = np.stack([np.cos(an) * v, np.sin(an) * v, up], 1); P = np.tile((X, Y, LEV[int(r)]), (k, 1)).astype(float); P[:, :2] += V[:, :2] * .06; ok = x < 2 * up / 9.81
        if ok.any(): o.append(fly(P[ok], V[ok], np.full(ok.sum(), x), g.uniform(.004, .013, k)[ok] * min(1., a + .4), .10))
    return np.concatenate(o) if o else np.zeros((0, 4, 4))
# air that I took down with me
_bn = 260; _bg = np.random.default_rng(77); _b0 = np.stack([_bg.normal(.42, .42, _bn), _bg.normal(_P0[1] + 1.4, .5, _bn), ZW - 3.4 * _bg.random(_bn) ** .7], 1); _br = .004 + .020 * _bg.random(_bn) ** 3; _bt = TW_ + (ZW - _b0[:, 2]) / 3.4 * .35
def bubbles(t):
    x = t - _bt; v = .16 + 9. * _br; z = _b0[:, 2] + v * np.maximum(x - .3, 0); ok = (x > 0) & (z < ZW - .02)
    if not ok.any(): return np.zeros((0, 4, 4))
    M = np.tile(np.eye(4), (ok.sum(), 1, 1)); q = np.flatnonzero(ok); wob = .03 * np.sin(x[q] * 5 + q); s = _br[q]; M[:, 0, 0] = s * 1.15; M[:, 1, 1] = s * 1.15; M[:, 2, 2] = s * .85; M[:, 0, 3] = _b0[q, 0] + wob; M[:, 1, 3] = _b0[q, 1] + .03 * np.cos(x[q] * 4.3 + q); M[:, 2, 3] = z[q]; return M
TURN = 282.6; SWAP = TW_ + 3.                                                  # the chair turns while I look away; the room is set out again
def extra(t):
    """things that stand where nothing can stand"""
    o = []; o.append(('chair', put(15, -1.55, 5.75, np.pi / 2 if t < TURN else -.28, .42), 15)); o.append(('ball0', put(15, -3.0, 3.4, .4, .17, .17), 15)); o.append(('sign', put(16, -1.7, 9.4, 1.2, .27), 16)); o.append(('sign', put(13, -.62, 9.8, 1.2, ZC - np.sqrt(2.05 ** 2 - .62 ** 2) + .27), 13))
    p, s = chute_at(t)
    if t < CH0 + CHL: M = put(5, *p[:2], 0, p[2] - .10 + .17 * .9, .17); a = s / .17; R = Ro.from_rotvec(np.array((np.cos(.6), np.sin(.6), 0)) * a).as_matrix(); M[:3, :3] = M[:3, :3] @ R; o.append(('ball0', M, 5))
    if t > SWAP: o += [('sign', put(18, 17.2, 10.05, 1.25, .27), 18), ('chair', put(18, 10.6, 9.08, -np.pi / 2 + .25, .42), 18), ('ball0', put(18, 5.4, 8.98, .4, .17, .17), 18), ('lounger', put(18, -2.4, 7.4, .1, .30), 18)]
    if t > SWAP:
        d = DATA['1']; tt = float(np.clip((t - 408.) + .5, 0., 30.)); M = tracks(d, tt, 19); o.append(('sign', M[0], 19)); o.append(('chair', put(19, -2.7, 5.4, -1.45, .42), 19)); o.append(('ball0', put(19, -2.2, 7.6, .3, .17, .17), 19))
    return o
def things(t):
    P = eye(t)[0]; r0 = room_at(P[1]); N_, M_, R_ = [], [], []
    for k, d in DATA.items():
        r = int(d['r'])
        if not -3 <= r - r0 <= 7: continue
        if k == '5' and t < CH0 + CHL: m = tracks(d, t); sel = [i for i in range(len(m)) if i != 2]; N_ += [str(d['look'][i]) for i in sel]; M_.append(m[sel]); R_ += [r] * len(sel); continue
        m = tracks(d, t); N_ += [str(q) for q in d['look']]; M_.append(m); R_ += [r] * len(m)
    for n, m, r in extra(t):
        if -3 <= r - r0 <= 7: N_.append(n); M_.append(m[None]); R_.append(r)
    D = []
    if 3 <= r0 <= 6: D.append((rainm(t), 5))
    if 8 <= r0 <= 11 and t > SHT[0]: D.append((showers_(t), 10))
    D.append((burst(t, r0), None))
    if TW_ - .1 < t < OUT + 1: D.append((bubbles(t), 18))
    for m, r in D: N_ += ['drop'] * len(m); M_.append(m); R_ += [room_at(q) if r is None else r for q in m[:, 1, 3]]
    return N_, np.concatenate(M_), np.ones((len(N_), 3)), np.array(R_)
# ---- footprints
PRN = []
def trail(r, P, t0=-99., dt=0., stride=.60, st=1., side0=1):
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(d[-1] / stride)
    for i in range(n + 1): s = min(i * stride, d[-1]); p = [np.interp(s, d, P[:, k]) for k in (0, 1)]; q = [np.interp(min(s + .05, d[-1]), d, P[:, k]) - np.interp(max(s - .05, 0), d, P[:, k]) for k in (0, 1)]; a = np.arctan2(q[0], q[1]); sd = side0 * (1 if i % 2 else -1); PRN.append((r, p[0] + np.cos(a) * .085 * sd, p[1] - np.sin(a) * .085 * sd, a + .10 * sd, t0 + i * dt, sd, st))
trail(2, [(1.35, 3.0), (-1.6, 3.6), (-3.8, 5.6), (-4.6, 8.4)], st=.8); trail(3, [(1.0, 4.4), (-2.2, 4.9), (-5.2, 4.3), (-8.9, 4.2)], st=.9); trail(4, [(.8, 4.6), (-.6, 5.6), (-1.4, 6.6), (-2.35, 7.2)]); trail(5, [(1.9, 6.4), (-1.2, 6.2), (-3.2, 3.6), (-6.9, 2.4)]); trail(6, [(8.6, 8.9), (4., 9.3), (-2., 9.1), (-9.6, 9.6), (-12.8, 9.4)]); trail(6, [(8.7, 4.9), (.8, 5.6), (-6., 4.8), (-12.8, 5.2)], side0=-1)
trail(8, [(2.0, 7.6), (-4., 7.5), (-9., 7.7), (-14.8, 7.5)]); trail(9, [(.9, 5.4), (-1.6, 5.2), (-2.4, 1.5), (-7.6, 1.2)]); trail(10, [(.5, 7.7), (-1.2, 7.6), (-2.9, 7.7)]); trail(11, [(11.6, 5.6), (6., 5.9), (1.6, 5.5), (-1.6, 5.7), (-3.9, 5.5)]); trail(12, [(34., 1.6), (20., 1.3), (9., 1.7), (2.2, 1.2), (1.3, 1.1)]); trail(12, [(2.2, 18.2), (12., 18.6), (24., 18.2), (35., 18.5)], side0=-1); trail(12, [(.4, 12.2), (-3., 12.6), (-8.9, 12.4)])
trail(14, [(1.4, 1.0), (7., .9), (16., 1.1), (29., .9)]); trail(14, [(.5, 9.2), (-2., 9.4), (-4.9, 9.2)]); _a = np.linspace(.3, 5.6, 20); trail(15, np.stack([-1.6 + .82 * np.cos(_a), 5.7 + .82 * np.sin(_a)], 1), stride=.5); trail(16, [(-.3, 11.6), (-.6, 7.5), (-.5, 3.5)], st=.9)
PT0, PDT = 311.6, .46; trail(17, [(-.55, 11.8), (-.62, 9.), (-.52, 6.), (-.60, 3.), (-.45, .25)], PT0, PDT, .56); trail(18, [(-.45, .3), (-.6, 3.), (-.5, 5.6), (-.8, 9.6), (-.3, 10.3)], st=.95); trail(18, [(22.6, 9.75), (16., 9.72), (8., 9.75), (2.2, 9.6), (.35, 9.1), (.1, 10.35)], st=.9, side0=-1)
def _prints():
    a = sorted(PRN, key=lambda q: q[0]); b = np.zeros((2048 * 8,), 'f4')[:16384].reshape(-1, 8); k = np.zeros((N, 2), 'i4')
    for i, (r, x, y, d, t, s, st) in enumerate(a): b[i] = x, Y0[r] + y, d, t, s, st, 0, 0; k[r, 1] += 1
    k[1:, 0] = np.cumsum(k[:, 1])[:-1]; return b.ravel(), k
PRB = _prints(); EVENTS += [(q[4], 'bare', 1., 17) for q in PRN if q[4] > 0]
# ---- light, air, water
def lights(t):
    L_ = np.ones(N); n = lambda s, k: float(np.sin(t * 37 * k + s) * np.sin(t * 23 * k + s * 3) > -.15)
    if 246.4 < t < 249.2: L_[13] = .10 + .9 * float(sm(248.6, 248.9, t)) + (.5 * n(1, 1) if t < 247. else 0)
    L_[13] = min(L_[13], 1.); 
    if 281.5 < t < 282.7: L_[15] = 1. - .62 * float(sm(281.6, 281.72, t) * (1. - sm(281.84, 281.98, t))) - .5 * float(sm(282.2, 282.32, t) * (1. - sm(282.42, 282.58, t)))    # two slow dips: never more than three flashes in a second
    return L_
EVENTS += [(246.4, 'off', 1., 13), (248.65, 'on', 1., 13), (281.6, 'buzz', .8, 15), (CH0, 'chute', 1., 5)] + [(SLIP, 'fall', 1., 18), (TW_, 'plunge', 1., 18), (OUT, 'emerge', 1., 18)]
def state(t):
    rw = np.zeros((N, 4), 'f4'); rw[:, 0] = LEV; rw[:, 1] = [1., 1., 1., 1., .9, 1.5, 1.2, 1.4, 1.1, .6, 1.2, 1.2, 1.5, .5, 1.4, 1., .8, 1., 1.2] + [1.] * 6; rw[:, 2] = lights(t); rw[:, 3] = .8; rw[12, 3] = .55; rw[14, 3] = .55
    P = eye(t)[0]; r0 = room_at(P[1]); a = sorted([s for s in SPL if 0 <= t - s[0] < 9 and abs(s[4] - r0) <= 2], key=lambda s: -s[3] * np.exp(-.42 * (t - s[0])))[:24]; ev = np.zeros((24, 4), 'f4')
    for i, s in enumerate(a): ev[i] = s[1], s[2], s[0], s[3]
    return dict(rw=rw, fog=(.55, .66, .68, .006 - .0032 * float(np.clip(sm(211, 215, t) - sm(238, 241, t) + sm(253, 256, t) - sm(268, 271, t) + sm(329, 332, t) - sm(395, 400, t), 0, 1))), ev=ev, prints=PRB, inwater=lambda p: p[2] < LEV[room_at(p[1])] and -99 < p[2])
EVENTS.sort()
if __name__ == '__main__':
    print('water at', round(TW_, 2), 'events', len(EVENTS), 'prints', len(PRN), 'splashes', len(SPL)); n = [len(things(t)[0]) for t in np.arange(0, END, 7.)]; print('things', n)
    T_ = np.arange(0, END, 1 / 24); M = np.array([np.stack(eye(t)[1:], 1) for t in T_]); P = np.array([eye(t)[0] for t in T_]); a = np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', M[1:], M[:-1]) - 1) / 2, -1, 1))) * 24; v = np.linalg.norm(np.diff(P, axis=0), axis=1) * 24
    k = np.argsort(-a)[:400]; print('fastest turns', sorted({int(T_[i]) for i in k}), round(a.max(), 1)); ac = np.linalg.norm(np.diff(P, 2, axis=0), axis=1) * 576; k = np.argsort(-ac)[:12]; print('jolts', [(round(T_[i], 2), round(ac[i], 1)) for i in k])
