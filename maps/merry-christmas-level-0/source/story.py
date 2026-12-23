"""story.py: where the eye is, what stands where, how bright - for every second. one take, 24 frames a second"""
import numpy as np, json, light
FPS = 24; SP = light.SP; END = 352.
sm = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1))
def spline(K):
    """keys (t, value...) with soft arrivals: monotone cubic through them"""
    from scipy.interpolate import PchipInterpolator; K = np.array(K, float); return PchipInterpolator(K[:, 0], K[:, 1:], axis=0)
CORD = np.array(SP.get('cord', [[0, -34, 0], [0, 0, 0]])); cx = lambda y: np.interp(y, CORD[:, 1], CORD[:, 0])
SIT = (-.37, 2.22, 1.13)                                                                             # my eyes in the left seat
TV = np.array(SP['tv']['c']) if 'tv' in SP else np.array((2., 5.1, .72)); TN = np.array(SP['tv']['n']) if 'tv' in SP else np.array((-.5, -.87, 0)); BOX = np.array((-.77, 4.79, .055)); VCR = np.array(SP.get('vcr', (1.8, 5., .3)))
W0, W1 = 0., 47.                                                                                       # the walk
YS = spline([(0, -21.2), (2, -20.6), (10, -16.4), (22, -10.6), (34, -5.6), (42, -2.6), (47, -1.15), (52, -.95)]); Q = TV + TN * .74 + (0, 0, .02); KN = TV + TN * .98 + (-.06, 0, .10)
P_ = [(47, None)]; POS = spline([(47, -.55, -1.15, 1.60), (52, -.50, -.95, 1.60), (57, -.95, .30, 1.58), (62, -1.32, 1.30, 1.57), (67, -1.40, 2.35, 1.55), (71, -1.18, 3.05, 1.45), (76, -.98, 3.25, 1.30), (81, -.72, 3.28, 1.34), (87, .22, 3.02, 1.46), (92, .30, 2.98, 1.46), (97, -.25, 2.92, 1.44), (101, -.37, 2.62, 1.30), (104.5, *SIT), (160, *SIT), (186, *SIT), (190, -.40, 2.52, 1.20), (193.5, -.62, 3.10, 1.18), (197, -.72, 3.78, .92), (200, -.76, 4.02, .74), (212, -.76, 4.03, .73), (216, -.30, 3.95, .82), (221, .95, 4.10, .74), (224, VCR[0] - .16, 4.42, .60), (229, VCR[0] - .16, 4.42, .60), (232, *KN), (236, *Q), (303.5, *Q), (306, *(Q + (-.05, -.04, .08))), (308.6, 1.00, 4.10, 1.22), (311, .05, 3.98, 1.45), (313.6, -.86, 3.70, 1.56), (316, -1.14, 3.36, 1.57), (324, -1.20, 3.06, 1.57), (326.6, -1.10, 3.08, 1.50), (329, -.80, 2.98, 1.38), (331.5, -.42, 2.64, 1.26), (334, *SIT), (END, *SIT)])
AIM = spline([(0, .1, 2.5, 1.12), (30, .0, 4.0, 1.05), (44, .0, 5.0, 1.02), (50, .0, 5.0, 1.05), (54, -1.2, 4.6, 1.15), (59, -1.75, 4.7, 1.12), (64, -1.75, 4.62, .72), (68, -1.6, 4.5, .30), (71, -.45, 3.05, .10), (75, .05, 3.45, .42), (79, .06, 3.47, .40), (82, .35, 2.98, .05), (84.5, .6, 4.0, .05), (88, 1.55, 5.3, 1.25), (91.5, 1.86, 5.6, 1.62), (95, .75, 5.2, 1.40), (98, .0, 5.0, 1.38), (104, .0, 5.0, .75), (110, .0, 5.0, .72), (118, .02, 5.0, .60), (122, 1.5, 5.1, .80), (125, *TV), (134, *TV), (139, .9, 5.0, .72), (144, .0, 5.0, .62), (152, .0, 5.0, .52), (160, -.05, 4.4, .20), (166, -.1, 4.2, .22), (168.5, -.36, 2.72, .52), (172, -.36, 2.80, .42), (174, .15, 3.35, .40), (177, .27, 3.38, .40), (180, .0, 4.6, .9), (182.5, .0, 5.0, 1.42), (185, -.55, 4.85, .35), (189, *(BOX + (0, 0, .10))), (197, *(BOX + (0, 0, .10))), (205, *(BOX + (0, .02, .14))), (212, *(BOX + (0, .02, .10))), (216, .8, 4.6, .4), (220, 1.7, 4.95, .40), (223, *VCR), (229.5, *VCR), (232.5, *TV), (304, *TV), (306.4, .75, 5.3, 1.22), (308.8, -1.9, 4.5, .88), (311, -2.0, 3.4, .40), (313.2, -1.40, 2.3, .06), (315.6, -1.22, .9, .06), (318.2, -.85, -2.2, .30), (321, -.25, -8, .85), (324.2, .1, -14, 1.15), (326.8, -2.6, .6, 1.0), (328.9, -3.0, 3.1, .92), (331.2, -1.6, 4.9, .74), (334.2, .0, 5.0, .72), (END, .0, 5.0, .72)])
STEP = 1.72                                                                                            # steps a second
def speed(t): return np.linalg.norm(eye0(t + .05)[0] - eye0(t - .05)[0]) / .1
def eye0(t):
    if t < 47: y = float(YS(t)[0]); p = np.array([cx(y + .5) * .75 - .20 * (1 - sm(36, 47, t)) - .55 * sm(38, 47, t) * 0, y, 1.60]); q = np.array([-.55, -1.15, 1.60]); p[0] = p[0] * (1 - sm(30, 47, t)) + q[0] * sm(30, 47, t); return p, AIM(t)
    return POS(t), AIM(t)
_ph = None
def phase(t):
    global _ph
    if _ph is None:
        T = np.arange(0, END + 1, 1 / 24); X = np.array([eye0(u)[0][:2] for u in T]); v = np.linalg.norm(np.gradient(X, axis=0), axis=1) * 24; v = np.convolve(v, np.ones(9) / 9, 'same'); k = np.clip(v / .45, 0, 1); _ph = T, np.cumsum(np.clip(v / .62, 0, STEP)) / 24, k
    return np.interp(t, _ph[0], _ph[1]), np.interp(t, _ph[0], _ph[2])
def cam(t):
    p, a = eye0(t); n, k = phase(t); w = np.pi * n; n1 = light.n1; j = lambda s, f: 2 * n1(t * f, s) - 1; sit = sm(103, 105, t) * (1 - sm(186, 189, t)) + sm(333, 335, t); calm = 1 - .55 * sit - .55 * sm(234, 238, t) * (1 - sm(302, 304, t)); p = p + np.array([.016 * k * np.sin(w), 0, .021 * k * np.abs(np.sin(w)) - .010 * k]) + calm * np.array([.010 * j(41, .33), .010 * j(42, .29), .007 * j(43, .37)]); br = .0035 * np.sin(2 * np.pi * t / 4.4) * (1 - k); p[2] += br
    d = a - p; d /= np.linalg.norm(d); yaw, pit = np.arctan2(d[0], d[1]), np.arcsin(np.clip(d[2], -1, 1)); yaw += calm * np.radians(.85 * j(51, .23) + .22 * j(52, .9)) + np.radians(.30) * k * np.sin(w); pit += calm * np.radians(.65 * j(53, .27) + .18 * j(54, 1.1)) + np.radians(.22) * k * np.cos(2 * w); roll = calm * np.radians(.45 * j(55, .21)) + np.radians(.32) * k * np.sin(w + .6)
    nod = np.radians(7) * sm(148, 158, t) * (1 - sm(162, 165, t)); pit -= nod
    z = np.array([np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), np.sin(pit)]); x = np.array([np.cos(yaw), -np.sin(yaw), 0.]); y = np.cross(x, z); c, s = np.cos(roll), np.sin(roll); return p, x * c + y * s, y * c - x * s, z
FOV = spline([(0, 58), (30, 62), (47, 70), (70, 72), (104, 72), (112, 66), (119, 62), (125.5, 27), (136, 25), (141, 60), (150, 62), (166, 68), (190, 66), (200, 56), (212, 56), (222, 62), (232, 62), (237, 52), (303, 52), (307, 66), (314, 70), (326, 72), (334, 68), (END, 66)])
fov = lambda t: float(FOV(t)[0])
# ---- light
OUT = [(6., 2), (13., 1), (21., 0)]                                                                    # the tubes behind and beside the way go out, one group after another
def buzz(t, t0): return float(np.where(t < t0, 1., np.where(t < t0 + .9, .35 + .65 * (light.n1(t * 17, 5) > .5), np.exp(-(t - t0 - .9) * 7))))
def tubes(t):
    if t > 306:                                                                                         # he walks away: the tubes wake over him one group after another and go out again behind him
        w = lambda a_, b_, k: k * (0. if t < a_ else float(np.where(t < a_ + .8, .15 + .85 * (light.n1(t * 19, 7) > .52), 1.))) * float(np.where(t < b_, 1., np.exp(-(t - b_) * 6)))
        return [w(319.4, 325.4, .85), w(315.0, 320.6, .80), w(313.4, 318.2, .60), .10]
    a = 1 - sm(14, 40, t); return [buzz(t, 17.), buzz(t, 10.), buzz(t, 26.), .16 + .84 * a if t < 300 else .10]
def lids(t):                                                                                           # 0 open .. 1 shut
    b = 0.
    for t0, d in ((143.0, .5), (149.2, .9), (153.6, 1.4)): b = max(b, (1 - abs(np.clip((t - t0) / d * 2 - 1, -1, 1))) ** .6 * (.9 if d < 1 else 1.))
    return float(max(b, sm(156.6, 158.4, t) * (1 - sm(162.8, 164.6, t)) - .35 * np.exp(-((t - 163.6) / .16) ** 2) * 0, (1 - abs(np.clip((t - 165.6) / .4 * 2 - 1, -1, 1))) ** .6))
SLEPT = 160.
def clock(t): return (11 + 52 / 60 + t / 3600 / 1.) if t < SLEPT else (12 + 25 / 60 + (t - 180) / 3600)
TAPE0, TAPE1 = 234.6, 302.6                                                                            # the picture on the tube
def expo(t): return float(spline_e(t)[0])
spline_e = spline([(0, 2.6), (20, 2.7), (40, 2.2), (55, 1.75), (63, 1.9), (71, 2.9), (83, 2.9), (90, 1.75), (100, 1.6), (118, 1.6), (125, 2.1), (136, 2.1), (142, 1.6), (150, 1.6), (190, 1.65), (225, 1.65), (236, 1.15), (302.5, 1.15), (305.2, 1.75), (308, 1.8), (313, 2.1), (316, 2.6), (323, 2.8), (328, 1.9), (333, 1.55), (END, 1.55)])
def state(t):
    tv = np.zeros(3); on = 0.
    if 230.4 < t < TAPE1 + 1.2: on = 1.; tv = None
    f = light.fire(t, 1. - .10 * sm(105, 160, t)); return on, tv, f
