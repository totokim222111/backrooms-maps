"""story.py: what happens when. one world, many sizes: the store of level n lives at time (s - 7 n) mod LOOP, everything here is a function of that time"""
import numpy as np; from scipy.interpolate import PchipInterpolator as PC
FPS, LOOP, LAG, TAIL = 24, 190., 7., 20.; END = LOOP + TAIL; NX, NY = 0., -1.78
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); ip = lambda x, *k: float(np.interp(x, [q[0] for q in k], [q[1] for q in k])); v3 = lambda *a: np.array(a, float); unit = lambda a: np.asarray(a, float) / np.linalg.norm(a)
# ---- the round trip of the railway
def _path():
    r = .95; x1, y0, y1 = 6., NY, 12.7; P = [v3(0, y0)]; q = lambda cx, cy, a, b: [v3(cx + r * np.cos(t), cy + r * np.sin(t)) for t in np.radians(np.linspace(a, b, 16))]
    P += q(x1 - r, y0 + r, -90, 0) + q(x1 - r, y1 - r, 0, 90) + q(-x1 + r, y1 - r, 90, 180) + q(-x1 + r, y0 + r, 180, 270) + [v3(0, y0)]; P = np.array(P)[:, :2]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(0, L[-1], .02); return np.stack([np.interp(s, L, P[:, i]) for i in (0, 1)], 1), L[-1]
PATH, PLEN = _path()
def at(s): s = np.clip(s, 0, PLEN - .021) / .02; i = int(s); f = s - i; return PATH[i] * (1 - f) + PATH[min(i + 1, len(PATH) - 1)] * f
TRAIN = PC([0, 17, 19, 26, 40, 56, 62, 66.5, 84, 87, 96, 106, 116, 121.5, 126.5, 200, 240], np.array([0, 0, .5, 3.8, 11.6, 20.4, 22.4, 22.9, 22.9, 23.9, 31.0, 39.2, 47.0, 50.2, PLEN + .9, PLEN + .9, PLEN + .9]))
def train(t): return float(TRAIN(t)) if t < 126.5 else PLEN + .9                 # place of the engine
# ---- lamps, strings
def flick(t, k=0):
    """old tubes starting up"""
    g = np.random.default_rng(100 + k % 97); d = g.uniform(.25, 1.5); t = t - d
    if t < 0: return 0.
    b = np.sort(g.uniform(0, 1.3, 7)); n = int(np.searchsorted(b, t)); return 1. if t > 1.4 else (.95 if n % 2 else .06) * (.5 + .5 * min(t, 1))
def toff(r): return 76.4 - 9 * (1 - np.exp(-(r - 4) / 7.)) if r >= 4 else 77.4 + 4.2 * (1 - np.exp(-(3 - r) / 3.5))
R_ = np.arange(-64, 64); TOFF = np.array([toff(r) for r in R_])
def row(t):
    """brightness of the 128 rows of ceiling lamps"""
    if t < 3.2: return np.array([flick(t, int(r)) for r in R_])
    d = t - TOFF; o = np.where(d < 0, 1., np.where(d < .06, .35, np.where(d < .12, .8, .16 * np.exp(-(d - .12) / .22)))); return np.where(d > 1.6, 0., o)
def strings(t): a = 1. if t < LOOP - 7.6 + 7 - .55 else 0.; b = min(1., .25 + t / .6) if t < .5 else 1.; tw = .5 + .5 * np.sin(t * 1.25); return a * b * (.72 + .28 * tw), a * b * (1. - .28 * tw)
def day(t): return float(np.mean(row(t)[66:78]))                                 # how light it is, 0..1
# ---- my eye at the hole: height of the globe above the hole, how far open
EYEZ = PC([0, 133, 135.5, 137.6, 139, 148, 156, 159.3, 160.0, 160.9, 162.6, 174, 175.5, 177.2, 178.6, 190], [.9, .9, .30, .060, .0262, .0245, .0225, .0225, .038, .20, .70, .70, .30, .040, .0262, .0245])
EYEY = PC([0, 137, 139, 159.3, 160.0, 160.9, 162.6, 174, 176, 178.6, 190], [-.30, -.02, 0, 0, -.004, -.14, -.60, -.60, -.10, 0, 0])
def lid(t):
    if t < 139 or t > LOOP: return .0 if t < 138.2 else ip(t, (138.2, 0.), (139.0, 1.))
    o = 1.
    for b in (143.6, 151.9, 157.0, 180.9, 184.6): o = min(o, abs(t - b - .16) / .20 if abs(t - b - .16) < .20 else 1.)
    if t > LOOP - .95: o = min(o, ip(t, (LOOP - .95, 1.), (LOOP - .25, 0.)))
    return o
def gaze(t):
    """degrees right and up of the eye at the hole: it looks at the small one"""
    g = [(139, 4, 3), (141, -9, 5), (142.4, 8, -6), (144.2, 0, 6), (148, 1.5, 5), (150, -1, 6), (153, 0, 5), (159, 0, 5), (178, 0, 9), (182, 0, 5), (183.8, 0, -4), (186, .8, 3.5), (190, 0, 3.5)]; k = [q[0] for q in g]; i = int(np.clip(np.searchsorted(k, t) - 1, 0, len(g) - 2)); f = float(sm(k[i + 1] - .10, k[i + 1], t)); a, b = np.array(g[i][1:]), np.array(g[i + 1][1:]); return a * (1 - f) + b * f + .35 * np.array([np.sin(t * 2.3) + np.sin(t * 5.1), np.cos(t * 1.9)])
def cover(t):
    """how much of the hole the eye shuts off"""
    return float(1 - sm(.03, .16, EYEZ(t))) if 133 < t < LOOP else 0.
def body(t):
    """the figure at time t: pose name and numbers"""
    if t < 9.5: return ('lie',)
    if t > 128.5:
        z = float(EYEZ(t)); k = sm(.03, .85, z); h = float(sm(160.4, 163.2, t) * (1 - sm(173.4, 175.8, t))); return ('kneel', 76 - 70 * float(k), -88 + 88 * float(k) + 80 * h, 180 * h, 1 - float(sm(159.6, 160.6, t)) * (1 - float(sm(174.6, 176.2, t))))
    return None
def ceil_in(t): return (1.55 * day(t) + .035) * (1 - cover(t)) + .02 * cover(t)   # what comes down through my hole into the store below: light above the stand
def floor_out(t): return 1.05 * day(t) + .13 * strings(t)[0]                     # what comes up out of my ceiling window
def world(s, still=None):
    """state of the levels -2..3 for the renderer"""
    T = [(s - LAG * n) % LOOP if still is None else still for n in range(-2, 5)]; L = range(6); A = np.array([strings(t) for t in T]); D = [day(t) for t in T]; col = np.array([1., .95, .83]); dk = np.array([.52, .36, .40]); spot, sd = np.zeros((12, 4)), np.zeros((12, 4), float)
    for l in L:
        t = T[l]; q = train(t)
        if 16.5 < t < 127.5 and q < PLEN: p, a = at(q + .235), unit(at(q + .30) - at(q + .10)); spot[l * 2] = (*p, .19, (.5 + 2.2 * float(sm(80.2, 80.8, t))) * (1 if t < 66 or t > 80.2 else .15)); sd[l * 2] = (a[0] * .995, a[1] * .995, -.10, .80)
    vil = [.75 + .25 * float(np.sin(t * 7) * np.sin(t * 3.1) > -.6) if t < 128 else ip(t, (128, 1.), (131, .45), (182, .45), (182.6, 0)) for t in T]
    fogb, fogd = np.array([.62, .58, .48]), np.array([.020, .017, .030]); far = [float(np.mean(row(t)[72:92])) for t in T]
    return dict(rows=np.array([row(T[l]) for l in L]), lv=np.array([[A[l, 0], A[l, 1], vil[l], 1.] for l in L]), sky=np.array([ceil_in(T[l + 1]) * (col * D[l + 1] + dk * (1 - D[l + 1])) for l in L]), hole=np.array([floor_out(T[l]) * (col * D[l] + np.array([1., .5, .55]) * (1 - D[l])) for l in L]), fogc=np.array([fogb * far[l] + fogd * A[l, 0] * (1 - .5 * far[l]) for l in L]), fogk=np.full(6, .0095), spot=spot, spotd=sd, pupil=np.array([pupil(T[l]) for l in L]))
def pupil(t):
    """wide in the dark, small when the small store lights up"""
    if t < 139: return .56
    return ip(t, (139, .60), (143, .56), (159, .54), (178, .58), (183, .60), (184.4, .56), (186.2, .27), (190, .25)) + .012 * np.sin(t * 3.3)
# ---- the camera
def noise(t, k, a): return a * (np.sin(t * .83 + k) + .6 * np.sin(t * 1.71 + 2.1 * k) + .35 * np.sin(t * 3.9 + 3.7 * k) + .15 * np.sin(t * 7.3 + 5 * k)) / 2.1
CS = PC([0, 24, 28, 32, 40, 56, 62, 66, 84, 87.5, 96, 106, 114, 118, 122, 200], [3.7, 3.7, 3.9, 5.0, 9.3, 18.0, 19.5, 19.8, 19.8, 21.0, 28.5, 36.8, 43.2, 45.6, 46.4, 46.4])   # my own place along the rails
CX = PC([0, 9.5, 12.5, 16, 19.5, 23, 27, 200], [0, 0, .05, .45, 1.6, 2.9, 3.7, 3.7]); CY = PC([0, 7.6, 9.5, 12.5, 16, 19.5, 23, 27, 200], [-3.5, -3.5, -3.75, -4.35, -4.95, -4.75, -3.8, -2.9, -2.9])
CZ = PC([0, 7.8, 9.6, 11.8, 14, 18, 21, 26, 34, 41, 50, 60, 66, 84, 92, 100, 112, 120, 128, 130.5, 133], [.24, .24, .55, 1.25, 1.56, 1.45, 1.0, .85, .70, .95, .72, 1.0, 1.52, 1.45, 1.05, .85, 1.2, 1.5, 1.52, 1.2, 1.15])
YAW = PC([0, 9, 12, 15, 18, 22, 25], [-90, -90, -84, -108, -128, -112, -40])
def smooth_at(s): return np.mean([at(max(s + d, .0)) for d in (-.9, -.6, -.3, 0, .3, .6, .9)], 0)
def wrap(a): return (a + 180) % 360 - 180
def cam(s):
    """place, right, up, forward, width of view, lens opening, distance in focus"""
    t = s if s < LOOP else s - LOOP; fov, ap, fo, roll = 78., .0012, 4., 0.
    if t < 32: p = v3(CX(t), CY(t), CZ(t)); yaw = float(YAW(t)); pit = ip(t, (0, 89), (7.2, 89), (9.2, 80), (11.8, 6), (14, -2), (17, -14), (20, -16), (23, -14), (27, -12)); pit = float(PC([0, 7.2, 8.6, 10.2, 11.8, 14, 17, 20, 23, 27], [88.5, 88.5, 82, 48, 8, -3, -12, -17, -15, -12])(t)); fov = ip(t, (0, 84), (7.5, 84), (12, 78), (40, 76)); fo = ip(t, (0, 12), (8, 12), (14, 5), (27, 2.4))
    if 13 < t < 32: T0 = v3(*at(max(train(t) - .25, .30 + .95 * float(sm(16.6, 18.8, t)))), .14) - v3(*p[:2], p[2]); k = float(sm(13.6, 17.6, t)); b0 = float(sm(13., 13.6, t)); yaw = yaw * (1 - b0) - 90 * b0; yaw = yaw + (float(np.degrees(np.arctan2(T0[1], T0[0]))) - yaw) * k; pit = pit * (1 - k) + float(np.degrees(np.arctan2(T0[2], np.hypot(T0[0], T0[1])))) * .78 * k; fo = fo * (1 - k) + float(np.linalg.norm(T0)) * k
    if t >= 27 and t < 122:
        q = train(t); c = smooth_at(max(float(CS(t)), .6)); T = at(min(q - .35, PLEN - .1)); d = v3(*(T - c), 0); z = float(CZ(t)); D = max(np.linalg.norm(d), .3); y2 = np.degrees(np.arctan2(d[1], d[0])); p2 = float(np.degrees(np.arctan2(.13 - z, D))) * .62 - 2.; f2 = max(D, .6); bob = np.abs(np.sin(t * 4.1)) * .016
        n = float(sm(62.5, 66.5, t) * (1 - sm(81.3, 84.8, t))); y2 = y2 + wrap(91.5 - y2) * n; p2 = p2 * (1 - n) - 3.5 * n; f2 = f2 * (1 - n) + 9 * n;         lk = float(sm(46, 47.4, t) * (1 - sm(49.6, 51.2, t))); y2 += 24 * lk; p2 += 11 * lk
        c = c + np.array([.75, 0]) * n
        if t < 32: k = float(sm(27, 32, t)); p = p * (1 - k) + v3(*c, z + bob) * k; yaw = yaw + wrap(y2 - yaw) * k; pit = pit * (1 - k) + p2 * k; fo = fo * (1 - k) + f2 * k
        else: p = v3(*c, z + bob); yaw, pit, fo = y2, p2, f2
        fov = 77.
    if t >= 118:                                                                  # round the stand to its south side, down on the knees, to the hole
        A = PC([116, 119, 122, 125, 128, 130.5, 133], [[-5.95, 2.6, 1.42], [-4.6, .35, 1.50], [-2.9, -1.15, 1.52], [-2.35, -3.0, 1.52], [-.75, -3.75, 1.46], [-.05, -3.42, 1.14], [0, -3.18, 1.10]]); B = A(min(t, 133.)); tg = PC([116, 119, 122, 125, 128, 131, 133], [[-5., -1.6, .15], [-2.6, -1.8, .15], [-1.1, -1.9, .22], [-.2, -2.0, .40], [0, -2.35, .5], [0, -2.6, .52], [0, -2.6, .52]])(min(t, 133.)); e = tg - B; y3, p3 = np.degrees(np.arctan2(e[1], e[0])), np.degrees(np.arctan2(e[2], np.hypot(e[0], e[1]))); k = float(sm(118, 122, t)); f3 = float(np.linalg.norm(e))
        if t < 122: p = p * (1 - k) + B * k; yaw = yaw + wrap(y3 - yaw) * k; pit = pit * (1 - k) + p3 * k; fo = fo * (1 - k) + f3 * k
        else: p, yaw, pit, fo = B, y3, p3, f3
        fov = 77.
    if t >= 133:
        ez, ey = float(EYEZ(t)), float(EYEY(t)); up = v3(0, -3.18, 1.10); near = v3(0, -2.6 + ey, .52 + max(ez - .0125, .004)); k = float(sm(.06, .80, ez)); p = near * (1 - k) + up * k if ez > .05 else near; look_in = float(1 - sm(.05, .5, ez)); g = gaze(t) if 139 <= t < 159.6 or t > 178 else np.array([0, -12.]); dn = -84. + 0 * t
        e = v3(0, -2.6, .52) - p; far = np.degrees(np.arctan2(e[2], np.hypot(e[0], e[1]) + 1e-6)); yaw = 90.; lk2 = float(1 - sm(.045, .10, ez)); pit = max(far, -90.) * (1 - lk2) + dn * lk2; fo = max(float(np.linalg.norm(e)), .012); fov = 77. - 13 * look_in; ap = .0012 * (1 - look_in) + .0008 * look_in
        if ez < .06: out, fo0 = pit, fo; tip = ip(t, (139, -90), (144, -86), (150, -84.5), (159, -84.5), (178, -90), (182, -86), (184, -87), (190, -86.5)); pit = tip + .3 * noise(t, 4, 1.); d = near[2] - .52; fo = d + ip(t, (139, 4.6), (144, 3.9), (150, 3.7), (182, 3.9), (184, 4.5), (190, 4.5)) / 300; ap = .00075; q = float(sm(.055, .035, ez)); fo = fo * q + fo0 * (1 - q); pit = pit * q + out * (1 - q); fov = fov - q * (18 * float(sm(149.5, 154, t) * (1 - sm(159.2, 159.8, t))) + 14 * float(sm(183.6, 188, t)))
        if 159.4 < t < 178: h = float(sm(160.3, 163.3, t) * (1 - sm(173.2, 175.8, t))); hy = float(sm(160.5, 163.1, t) * (1 - sm(173.4, 175.6, t))); ho = float(sm(160.3, 161.6, t) * (1 - sm(174.6, 176, t))); el = ip(t, (163, 85), (166.5, 84), (168.5, 82), (173, 82)); pit = pit * (1 - h) + el * h; yaw = 90 + 180 * hy; fov = fov * (1 - ho) + 92 * ho - 8 * float(sm(164, 166.5, t) * (1 - sm(166.5, 169, t))); fo = fo * (1 - ho) + 10 * ho; ap = ap * (1 - ho) + .0008 * ho; p = p + v3(0, -.32, .10) * ho
    w = 1 - .82 * float(sm(137.4, 139.6, t) * (1 - sm(158.4, 160.4, t)) + sm(177.2, 179.4, t)) - .65 * float(1 - sm(6.4, 9., t)); yaw += noise(t, 1., .9 * w); pit += noise(t, 5., .7 * w); roll += noise(t, 9., .8 * w)
    wp = float(1 - sm(131.6, 134.2, t) + sm(161.3, 163.4, t) * (1 - sm(172.8, 174.8, t))); p = p + wp * v3(noise(t, 2, .012), noise(t, 3, .012), noise(t, 6, .008))
    y, a, r = np.radians(yaw), np.radians(pit), np.radians(roll); f = v3(np.cos(a) * np.cos(y), np.cos(a) * np.sin(y), np.sin(a)); x = v3(np.sin(y), -np.cos(y), 0); u = np.cross(x, f); return p, x * np.cos(r) + u * np.sin(r), u * np.cos(r) - x * np.sin(r), f, float(fov), float(ap), float(max(fo, .008))
def expo(s):
    t = s if s < LOOP else s - LOOP; d = ip(t, (0, 1.7), (1.8, 1.7), (4, 1.65), (10, 1.7), (16, 1.95), (66, 1.95), (72, 2.05), (80, 3.0), (84, 3.5), (120, 3.5), (134, 3.6), (138.5, 5.3), (159.6, 5.2), (160.6, 3.6), (161.8, 3.4), (163.4, 5.4), (172.6, 5.4), (174.4, 3.4), (176.6, 3.2), (178.6, 5.2), (182.4, 5.2), (183.2, 5.0), (185, 1.6), (190, 1.5)); return d
def beam(s): t = s % LOOP; return (.010 * float(sm(122, 130, t)) * (1 - float(sm(134, 137, t))) + .02 * float(sm(163, 165, t) * (1 - sm(174, 176, t))), .9)
BLINKS = [(6.79, 6.955, 7.045, 7.29), (166.93, 167.08, 167.22, 167.50)]            # I blink too: the large one falls asleep, the large one lifts its head
def blink(t):
    for a, b, c, d in BLINKS:
        if a < t < d: return float(1 - sm(a, b, t)) if t < (b + c) / 2 else float(sm(c, d, t))
    return 1.
def lidmask(s):
    """my own eyelids: 1 open .. 0 shut"""
    t = s if s < LOOP else s - LOOP
    if blink(t) < 1: return blink(t)
    if s < LOOP and t > LOOP - .75: return 1 - float(sm(LOOP - .75, LOOP - .12, t))
    return float(sm(-.10, .50, t)) if t < .5 else 1.
