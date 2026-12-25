"""story.py: everything that moves. world(S, t, k): moving things of the rooms round room k, and the table F for that moment"""
import numpy as np, os
from kit import rot, mat
from prep import ORG
T_ = lambda *p: mat(None, p); SC = lambda *k: np.diag([*k, 1.]); tau = 2 * np.pi; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class World:
    def __init__(s, door=2.2, crown=1e9, shut=1e9, rings=()): s.crown = crown; s.shut = shut; s.rings = rings; s.par = {}; s.lamp0 = {}; s.door = door; z = np.load('data/scene.npz', allow_pickle=True); s.F0 = z['F'].copy(); s.names = set(z['mesh'].item()); [s.par.__setitem__(k, {**(q := np.load(f'data/parts/r_{k}.npz', allow_pickle=True))['par'].item(), 'E': q['E']}) for k in range(9) if os.path.exists(f'data/parts/r_{k}.npz')]; s.bell = {}
    def clock(s, o, k, W, t, c, bright=False):
        M, r, sec, t0, sp = c; G = W @ M; sg = np.sign(np.linalg.det(M[:3, :3])); d = 1. if k < 2 else -1.; quick = getattr(s, 'fast', 1.) if sec else 90.; T = (36610. if t0 is None else t0) + d * quick * t
        if sec: f = T - np.floor(T); T1 = np.floor(T) + ss(0, .22, f) if d > 0 else np.ceil(T) - ss(0, .22, np.ceil(T) - T)
        else: T1 = T
        for n, a, y in (('hand_h', T / 43200., -.006), ('hand_m', T / 3600., -.010)) + ((('hand_s', T1 / 60., -.014),) if sec else ()): o.append((n, G @ T_(0, y * (1 + r * 5), 0) @ rot(np.degrees(tau * a) * sg, 'y') @ SC(r * (getattr(s, 'bold', 1.) if n == 'hand_s' else 1.), r, r), k, 1., (1, 1, 1), 0))
    def room(s, o, F, rings, k, t):
        p = s.par.get(k); W = T_(*ORG(k)); f = 300 + int(F[k * 8, 2]) * 4
        if not p: return
        for c in p['clocks']: s.clock(o, k, W, t, c)
        for M, L, P, ph, mesh, amp, kk in p['pends']:
            a = amp * np.sin(tau * t / P + ph); G = W @ M @ rot(np.degrees(a), 'y') @ (rot(np.degrees(amp * .3 * np.cos(tau * t / P * .97 + ph)), 'x') if mesh == 'watch' else np.eye(4)); o.append((mesh, G @ T_(0, 0, -(L - kk)) @ SC(kk, kk, kk), k, 1., (1, 1, 1), 2 if mesh == 'swinglamp' else 0))
            if mesh == 'swinglamp': o.append(('rod', G @ SC(1.6, 1.6, L - kk), k, 1., (1, 1, 1), 2)); F[f + p['lamp'] * 4, :3] = (G @ [0, 0, -(L - .015 * kk), 1.])[:3]
            if mesh == 'watch': o.append(('rod', G @ SC(1, 1, L - kk), k, 1., (1, 1, 1), 0)); s.clock(o, k, np.eye(4), t, (G @ T_(0, -.052 * kk, -L), .235 * kk, False, 20000. + 9000 * ph, 1.))
        if 'doors' in p: a = 104. * ss(0, 3.4, t - s.door) * (t < s.shut); [o.append(('doorleaf', W @ M @ rot(a, 'z'), k, 1., (1, 1, 1), 0)) for M in p['doors']]
        up = k >= 3; g_ = 2.6; q = []
        for i, (M, z1, z0) in enumerate(p['drip']): G = (W @ M @ [0, 0, 0, 1.])[:3]; s.drop(o, q, k, G[0], G[1], z0, z1, 1.9, .7 * i, .0085, t, up, 3.2)
        for x, y, z0, z1, P, ph, r in p.get('rain', []): s.drop(o, q, k, x + W[0, 3], y + W[1, 3], z0, z1, P, ph, r, t, True, g_)
        for i, (n, M, L) in enumerate(p['loose']):
            if n == 'swimring': o.append((n, W @ M @ T_(.12 * np.sin(t * .21 + i * 2), .16 * np.sin(t * .17 + i), .014 * np.sin(t * .9 + i)) @ rot(t * 3.1 * (-1) ** i, 'z') @ rot(1.3 * np.sin(t * .8 + i), 'x'), k, 1., (1, 1, 1), 0))
            elif n.startswith('sheet'): a = L + t * .23; o.append((n, W @ M @ T_(1.6 * np.cos(a * .7), 1.6 * np.sin(a * .7), .5 * np.sin(a * 1.3)) @ rot(np.degrees(a) * 1.4, 'z') @ rot(38 * np.sin(a * 1.9), 'x') @ rot(30 * np.cos(a * 1.4), 'y') @ SC(1.5, 1.5, 1.5), k, 1., (1, 1, 1), 0))
        F[k * 8 + 3, 2:] = len(rings), min(len(q), 64); rings += q[:64]
        if k == 0 or k == 1 or k == 8: F[f + 1, :3] *= 1 + .10 * np.sin(t * 7.3) + .07 * np.sin(t * 17.1 + 1) + .05 * np.sin(t * 29. + 2)     # the fire
        s.extra(o, F, k, t, W, p, f)
    def extra(s, o, F, k, t, W, p, f):
        for i, M in enumerate(p['bells']): r = s.ring(t); o.append(('bell', W @ M @ T_(0, -.01, 0) @ rot(26 * r, 'z') @ rot(9 * r, 'x'), k, 1., (1, 1, 1), 0))
        for M in p.get('pawn', []): q = k == 0 and t > s.crown; o.append(('queens_w' if q else 'pawns_w', W @ M @ SC(.58, .58, .58), k, 1., (1, 1, 1), 0))
    def ring(s, t): return max((np.sin((t - a) * 31.) * np.exp(-(t - a) * 1.5) if t > a else 0.) if not b else (np.sin((a - t) * 31.) * np.exp(-(a - t) * 1.5) if t < a else 0.) for a, b in s.rings) if s.rings else 0.

    def drop(s, o, q, k, x, y, z0, z1, P, ph, r, t, up, g):
        """one drop again and again; up: the film of a falling drop run backwards"""
        h = z1 - z0; D = np.sqrt(2 * h / g); u = (t + ph) % P; life = 1.5
        w = u if not up else P - u                                                 # own time that runs on as in a falling drop
        if w < D: z = z1 - g * w * w / 2; v = g * w; st = 1 + min(v * .10, 1.2); o.append(('drop', T_(x, y, z) @ SC(r / st ** .5, r / st ** .5, r * st), k, 1., (1, 1, 1), 2))
        elif w < D + life: q.append((x, y, (w - D) if not up else life - (w - D), life if not up else -life))
    def at(s, t, k, span=1):
        F = s.F0.copy(); o, rings = [], []
        for j in (k, (k + 1) % 9, (k + 2) % 9, (k - 1) % 9): s.room(o, F, rings, j, t)
        q = np.array(rings, 'f4').reshape(-1, 4)[:290]; F[1100:1100 + len(q)] = q; return [x for x in o if x[0] in s.names], F

# ---------------------------------------------------------------- the way of the camera
from scipy.interpolate import PchipInterpolator as PCH
from scipy.ndimage import gaussian_filter1d
V, ST, SG, HZ = .85, 2.2, .70, 48; ZM = {1: 1.92, **{k: 1.62 for k in range(2, 9)}}
K = {0: (13.5, [(0, (0, -5.30, 1.60), (0, 0, 1.78), .80), (4, (-.05, -4.55, 1.62), (0, 0, 1.80), .80), (8, (-.02, -3.0, 1.76), (0, 0, 1.90), .80)]),
 1: (56., [(6.5, (0, 4.9, 1.66), (0, 19, 3.2), .85), (11, (.2, 8.6, 2.1), (0, 19.8, 5.6), 1.), (17, (.4, 12.6, 4.2), (0, 19.8, 6.4), 1.), (22, (.3, 15.6, 4.2), (-5, 24, 6.), 1.), (27, (0, 19.6, 2.6), (-6, 27, 7.5), 1.), (34, (1.1, 23.6, 1.7), (3.6, 25.6, 1.), .95), (40, (.8, 27.4, 1.66), (-4.5, 33, 4.5), 1.), (46, (.1, 31.6, 1.66), (0, 38.7, 1.7), .9)]),
 2: (56., [(5, (0, 4.6, 1.66), (0, 30, 5.5), .9), (12, (-.4, 10.4, 2.6), (2.5, 22, 9.), 1.05), (19, (-.3, 16.4, 4.4), (-4.5, 24, 8.5), 1.05), (26, (.9, 21.8, 4.4), (5.5, 28, 6.), 1.), (33, (.5, 27.4, 3.2), (-5.5, 31.5, 3.), 1.), (40, (0, 33.2, 2.), (0, 43, 8.6), 1.), (46, (0, 38.4, 1.66), (0, 47.7, 1.7), .9)]),
 3: (62., [(5, (0, 4.7, 1.66), (0, 20, 2.2), .9), (12, (-.6, 9.4, 1.6), (-5, 12.5, 1.), 1.), (19, (.7, 14.4, 1.7), (4.9, 15.3, 5.2), 1.), (26, (.3, 19.6, 1.5), (-5, 22, .2), 1.), (33, (0, 25.2, 1.66), (0, 32, 3.2), 1.), (38, (0, 28., 1.75), (2.9, 31, 2.2), 1.), (46, (0, 32.4, 4.34), (0, 37, 4.2), 1.), (51, (.2, 34.5, 4.34), (-4, 36, 4.3), .95), (55, (-2.2, 35.1, 4.33), (-7.2, 35.1, 4.3), .9)]),
 4: (54., [(5, (0, 4.7, 1.62), (0, 20, 3.), .9), (11, (-.9, 9.2, 1.2), (-3, 16.6, 4.), 1.), (19, (-1.1, 14.4, 1.15), (6, 22, 4.5), 1.), (27, (.9, 20.2, 1.3), (-9, 24, 3.), 1.05), (34, (1.2, 25.6, 1.5), (5, 34, 3.6), 1.), (40, (.3, 30.2, 1.62), (-5, 36, 4.), 1.), (46, (0, 34.6, 1.62), (0, 41.4, 1.7), .9)]),
 5: (64., [(5, (0, 4.7, 1.62), (0, 16, 1.2), .9), (10, (.3, 8.6, 1.55), (-1.5, 16, .3), 1.), (16, (0, 13.2, 1.5), (0, 24, -4.), 1.), (23, (-.6, 17.2, 1.5), (1, 24, -13), 1.1), (31, (-.9, 22.4, 1.5), (-9, 27, -6), 1.05), (39, (.6, 26.8, 1.5), (8, 29, -9), 1.05), (46, (.3, 30.8, 1.55), (0, 39, -.6), 1.), (53, (0, 35., 1.62), (0, 39.6, 1.62), .9)]),
 6: (58., [(5, (0, 4.7, 1.62), (0, 20, 0), .9), (12, (-.2, 10., 1.2), (0, 28, -5), 1.), (20, (.8, 16.4, -.8), (-8, 24, -6), 1.05), (28, (.5, 22.6, -3.2), (0, 41, -8), 1.), (36, (-.4, 28.4, -2.4), (6, 30, -16), 1.05), (43, (0, 33.6, .6), (0, 41, -1.5), 1.), (49, (0, 38.4, 1.55), (0, 45.9, 1.62), .9)]),
 7: (62., [(5, (0, 4.7, 1.62), (0, 18, .5), .9), (12, (.4, 9.6, 1.4), (-5, 18, -6), 1.), (20, (1.3, 15.4, 1.), (0, 22.5, -9), 1.05), (28, (1.7, 21.6, .9), (-3, 24, -10), 1.05), (36, (1.2, 26.8, 1.), (2.2, 34, -3.2), 1.05), (42.5, (.4, 31.8, 1.2), (-3.2, 41, -4.5), 1.), (48, (0, 36., 1.6), (0, 45, 1.2), .85)]),
 8: (31.5, [(9, (0, 5.2, 1.85), (0, 12, 1.92), 1.3), (15, (0, 6.9, 1.92), (0, 12, 1.92), 2.15), (18, (0, 6.9, 1.92), (0, 12, 1.92), 2.15), (30.3, (0, .62, 1.92), (0, 12, 1.92), .0405), (31.5, (0, .60, 1.92), (0, 12, 1.92), .0400)]),
 9: (36., [(0, (0, 0, 1.92), (0, -9, 1.92), .0400), (1., (0, 0, 1.92), (0, -9, 1.92), .0400), (6, (0, -.8, 1.92), (0, -9, 1.92), .80), (11, (0, -3.2, 1.72), (0, -14, 1.6), .85), (15.5, (0, -5.2, 1.64), (-9, -7.2, 1.5), .85), (21, (0, -5.3, 1.60), (0, 0, 1.78), .80), (36, (0, -4.75, 1.60), (0, 0, 1.72), .80)])}
TM = {0: .80, 1: .80, 2: .80, 3: .80, 4: .80, 5: .80, 6: .80, 7: .80, 8: .50}                 # tan at the glass where room k begins
START = np.r_[0, np.cumsum([K[k][0] for k in range(10)])]; END = float(START[-1]); CROSS = START[1:9]; EXPO = [1., 1.1, 1.05, 1.25, 1.45, 1.5, 1.05, .95, 1.15, 1.]
def dirang(e, l): d = np.subtract(l, e); return np.degrees(np.arctan2(d[0], d[1])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))
def off(E, n, u, T, e, gap=.004):
    """keeps the eye 4 mm away from the glass it is going through: a ray that starts nearer misses the glass"""
    if n < 8 and abs(u - T) < .1: h = E[n][:3, 1]; d = float(np.dot(e - E[n][:3, 3], h)); e = e - h * max(0., d + gap)
    if 1 <= n <= 8 and abs(u) < .1: e = np.array([e[0], max(e[1], gap), e[2]])
    return e
class Path:
    def __init__(s, E):
        s.S = {}; s.E = E
        for k in range(10):
            T, ks = K[k]; R = []                                                   # t, x, y, z, yaw, pitch, log tan
            if 1 <= k <= 8: R += [(t, 0, V * t, ZM[k], 0, 0, np.log(TM[k])) for t in (-4, 0, ST)]
            for t, e, l, ta in ks: R.append((t, *e, *dirang(e, l), np.log(ta)))
            if k < 8:
                G = E[k]; h = G[:3, 1]; y0 = np.degrees(np.arctan2(h[0], h[1]))
                for t in (T - ST, T, T + 4): p = G[:3, 3] + h * V * (t - T) + [0, 0, ZM[k + 1]]; R.append((t, *p, y0, 0, np.log(TM[k + 1])))
            R = np.array(R, float); R[:, 4] = np.unwrap(R[:, 4], period=360); a, b = R[0, 0], R[-1, 0]; pad = 4.
            t = np.arange(min(a, -pad), max(b, T + pad), 1 / HZ); q = PCH(R[:, 0], R[:, 1:])(np.clip(t, a, b)); s.S[k] = (t, gaussian_filter1d(q, SG * HZ, axis=0, mode='nearest'))
    def at(s, t, seg=None):
        """room, place, right, up, forward, tan, window; all in the world"""
        t = float(np.clip(t, 0, END - 1e-6)); n = int(np.searchsorted(START, t, 'right') - 1); n = n if seg is None else seg; u = t - START[n]; tt, q = s.S[n]; q = np.array([np.interp(u, tt, q[:, i]) for i in range(6)]); k = n % 9; e = q[:3]; tan = np.exp(q[5]); win = 0.
        calm = 1. if n < 8 else 0. if n == 8 and u > 4 else 1.
        if n == 8: calm = 1 - ss(3, 8, u); W = None
        if n == 9:
            f = ss(.5, 4.6, u); win = .456 * (1 - f); g = ss(5.5, 8.5, u); tan = np.exp((np.log(.0400) * (1 - f) + np.log(.80) * f) * (1 - g) + np.log(tan) * g); calm = ss(6, 9, u) * (1 - .6 * ss(24, 28, u)); e[1] = min(e[1], -.0005)
        up = -1. if 5 <= k <= 8 else 1.; ph = t * 1.72 * np.pi; yaw = q[3] + calm * (.22 * np.sin(t * .83) + .13 * np.sin(t * 1.71 + 1)); pit = q[4] + calm * (.16 * np.sin(t * .97 + 2) + .07 * np.sin(ph * 2)); a, b = np.radians([yaw, pit]); z = np.array([np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)]); x = np.cross(z, [0, 0, up]); x /= np.linalg.norm(x); y = np.cross(x, z); r = np.radians(calm * (.20 * np.sin(t * .61 + .5) + .10 * np.sin(ph))); x, y = x * np.cos(r) + y * np.sin(r), y * np.cos(r) - x * np.sin(r)
        e = off(s.E, n, u, K[n][0], e + (x * (.010 * np.sin(ph) + .012 * np.sin(t * .7)) + y * (.007 * np.cos(ph * 2) + .008 * np.sin(t * .9 + 1))) * calm); return k, e + ORG(k), x, y, z, tan, win, n
class Film:
    def __init__(s): s.W = World(door=2.2, crown=START[9] + 2., shut=START[8] + 20., rings=((CROSS[5] - 3.4, False), (CROSS[5] + 3.6, True))); s.P = Path({k: v['E'] for k, v in s.W.par.items()})
    def lap(s, t): return .5 + .5 * float(np.clip((t - START[9]) / .5, -1, 1)) if abs(t - START[9]) < .5 else None        # weight of the later side
    def cam(s, t, seg=None): k, e, x, y, z, tan, win, n = s.P.at(t, seg); return (e, x, y, z, k, int(k in (7, 8)), tan, win)
    def expo(s, t): n = int(np.searchsorted(START, min(t, END - 1e-6), 'right') - 1); u = t - START[n]; T = K[n][0]; a = EXPO[n] + (.35 * (1 - ss(14, 20, u)) if n == 9 else 0.); b = EXPO[max(n - 1, 0)]; c = EXPO[min(n + 1, 9)] + (.35 if n == 8 else 0.); w0 = .5 - .5 * ss(0, 2.5, u) if n else 0.; w1 = .5 * ss(T - 2.5, T, u) if n < 9 else 0.; return a * (1 - w0 - w1) + b * w0 + c * w1
    def fade(s, t): return 1 - ss(END - 1.4, END - .15, t)
    def table(s, t, seg=None):
        """things that move and the table, for one moment"""
        k = s.P.at(t, seg)[0]; o, F = s.W.at(t, k)
        for i, c in enumerate(CROSS):
            d = c - t
            if 0 < d < 5: am = .030 * ss(3.6, 1.0, d) * ss(.06, .75, d); F[100 + (i + 1) * 8 + 4] = .5, .5, am, 5. - d
        if not hasattr(s, 'lv'): s.lv = [.35 + .8 * float(np.dot(F[r * 8 + 1, :3], (.2126, .7152, .0722))) for r in range(9)]
        i = int(np.argmin([abs(t - c) for c in CROSS])); w = ss(-.42, .42, t - CROSS[i]); F[1390] = s.lv[i] * (1 - w) + s.lv[(i + 1) % 9] * w, 0, 0, 0; return o, F
    def veil(s, t): d = min(abs(t - c) for c in CROSS); return .34 * (1 - ss(0, .42, d))
