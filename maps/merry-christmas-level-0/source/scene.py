"""scene.py: which things stand where. at(t) for the film, tape(u) for the picture on the tube (seconds from the start of the tape)"""
import os, numpy as np, story as St, light; from kit import *; from rt import look
from things import JOBS
SP = light.SP; sm = St.sm; BOX = St.BOX; LAPM = mat(p=(-.37, 2.40, 0)); LEFT = np.diag([-1., 1, 1, 1])
def load(S):
    names = [n for n in JOBS if os.path.exists(f'data/th/{n}.npz')]
    for n in names: z = np.load(f'data/th/{n}.npz'); S.add(n, {k: z[k] for k in z.files})
    if os.path.exists('assets/santa.npz'):
        z = np.load('assets/santa.npz'); from mats import mid; S.add('santa', dict(v=z['v'], n=z['n'], u=z['u'], c=np.ones_like(z['v']), i=z['i'], m=np.full(len(z['i']), mid('a_santa'), 'i4'), f=np.zeros(len(z['i']), 'i4')))
class C_:                                                                                              # the frame of an eye
    def __init__(s, c): s.p, s.x, s.y, s.z = c
    def at(s, r, u, f): return s.p + s.x * r + s.y * u + s.z * f
    def dir(s, r, u, f): return unit(s.x * r + s.y * u + s.z * f)
def hand(name, wrist, fingers, palm, left=False):
    """fingers and palm: directions; the thumb of a right hand then points to palm x fingers"""
    ey = unit(np.asarray(fingers, float)); ez = -np.asarray(palm, float); ez = unit(ez - ey * (ez @ ey)); ex = np.cross(ey, ez); M = aff(ex, ey, ez, wrist); return name, M @ LEFT if left else M, 0, 1.
def track(t, K):
    """K: list of (t, value): soft in between"""
    for (a, u), (b, v) in zip(K[:-1], K[1:]):
        if t <= b: w = sm(a, b, t); return np.asarray(u) * (1 - w) + np.asarray(v) * w
    return np.asarray(K[-1][1], float)
def santa(S): return next(n for n in ('santa', 'santa0', 'standin') if n in S.dyn)
# ---- the way he went: from the hearth past the sofa and out
def route():
    P = np.array([(-.62, 4.30), (-1.00, 3.75), (-1.32, 3.0), (-1.38, 2.2), (-1.20, 1.2), (-.95, 0.), (-.75, -1.6), (-.45, -3.6), (-.10, -6.), (.25, -9.), (.35, -13.), (.1, -18.)], float); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as Q; f = Q(run, P, axis=0); L = []; g = np.random.default_rng(4)
    for i, r in enumerate(np.arange(.15, run[-1], .47)): p = f(r); d = unit(f(r + .05) - f(r - .05)); s = -1 if i % 2 else 1; q = p + np.array([d[1], -d[0]]) * s * .125 + g.normal(0, .012, 2); a = np.degrees(np.arctan2(-d[0], d[1])) - s * 9 + g.normal(0, 3); M = rot(a, 'z', (*q, .0125 if q[1] > 2.30 and abs(q[0]) < 1.43 else .0022)); M[:3, 0] *= s; L.append((f'print{0 if r < 14 else 1}', M, 2, float(np.clip(1.05 - r / 30, .35, 1))))
    return L
PRINTS = route(); PLATE = None if os.path.exists('assets/cookies.npz') else tuple(SP['table'][:2] + np.array([.02, .06])) + (SP['table'][2] + .0055,)
def common(t, slept):
    h = St.clock(t); C = np.array(SP['clock']); L = [('hour', mat(p=C) @ rot((h % 12) * 30, 'y'), 2, 1.), ('minute', mat(p=C - (0, .001, 0)) @ rot((h % 1) * 360, 'y'), 2, 1.)]; T = SP['cups'][1]
    L.append(('mug_empty', mat(p=(T[0] + .07, T[1] - .055, SP['table'][2] + .0006)) @ rot(35), 0, 1.) if slept else ('mug_full', mat(p=(T[0], T[1], SP['table'][2] + .0006)), 0, 1.))
    L.append(('slippers', rot(4, 'z', (.47, 2.90, .0125)) @ mat(k=1.26) if slept else rot(-2, 'z', (.41, 2.98, .0125)) @ mat(k=1.26), 0, 1.))
    if PLATE: L.append((f'cookies{int(slept)}', mat(p=PLATE) @ rot(20), 0, 1.))
    if not slept: L.append(('dig1', np.eye(4), 2, 1.))
    elif t % 1. < .55: L.append(('dig0', np.eye(4), 2, 1.))
    return L
def at(S, t):
    slept = t > St.SLEPT; L = common(t, slept); c = C_(St.cam(t)); n1 = light.n1; wob = lambda s: np.array([n1(t * .9, s) - .5, n1(t * .8, s + 1) - .5, n1(t * .85, s + 2) - .5]) * .008
    if t < 103: L.append(('slippers', rot(3, 'z', (-.41, 2.97, .0125)), 0, 1.))
    if t < 187.2 and t > 101: L.append(('slippers', rot(1, 'z', (-.37, 3.00, .0125)), 0, 1.))
    if slept:
        L += [(n, M, f, e, (1.9, 1.95, 2.0) if M[1, 3] > 2.3 else (7.5, 7.8, 8.2)) for n, M, f, e in PRINTS]
        if t < 187.2: L.append(('blanket', LAPM, 0, 1.))
        else: L.append(('folded', mat(p=(-.44, 2.44, .485)) @ rot(12) @ rot(4, 'x'), 0, 1.))
        up = mat(p=BOX) @ rot(8); L.append(('box', up, 0, 1.))
        # tag: hangs over the front edge, is taken up to the eye, and put back
        w = sm(196.8, 199.0, t) * (1 - sm(203.6, 205.0, t)); A = up @ mat(p=(.048, -.121, .118)) @ rot(-9, 'y') @ rot(-7, 'x'); q = c.at(.006, -.018, .245) + wob(61) * .5; B = aff(unit(c.x), c.z, unit(c.y), q); M = np.eye(4); R = A[:3, :3] * (1 - w) + B[:3, :3] * w; ex = unit(R[:, 0]); ez = unit(R[:, 2] - ex * (R[:, 2] @ ex)); M[:3, :3] = np.stack([ex, np.cross(ez, ex), ez], 1); M[:3, 3] = A[:3, 3] * (1 - w) + B[:3, 3] * w + np.array([0, -.10, .06]) * 4 * w * (1 - w); L.append(('tag', M, 0, 1.))
        h = sm(195.6, 197.0, t) * (1 - sm(204.2, 205.6, t))
        if h > 0: tp = M[:3, :3] @ v3(.050, -.004, -.030) + M[:3, 3]; e = unit(c.dir(-.55, .30, .55)); off = (1 - h) * (c.dir(.6, -1, -.2)) * .30; L.append(hand('grip_me', tp - e * .128 + off + c.y * -.012, e, c.dir(-.25, .1, 1.)))
        # lid: both hands lift it off and lay it down to the left
        k = track(t, [(206.4, (0, 0, .110)), (207.9, (0, -.05, .30)), (209.4, (-.34, -.10, .20)), (210.2, (-.36, -.10, .004))]); LM = mat(p=BOX + (k - (0, 0, .110)) + (0, 0, .110)) @ rot(8 - 20 * sm(208, 210, t)); L.append(('lid', LM, 0, 1.)); h = sm(205.2, 206.4, t) * (1 - sm(210.2, 211.2, t))
        if h > 0:
            o = LM[:3, 3] + (0, 0, .018); dn = (1 - h) * v3(0, -.30, -.16)
            for s, lf in ((1, False), (-1, True)): L.append(hand('grip_me', o + v3(s * .150, -.105, -.012) + dn, v3(-s * .30, .95, .05), v3(-s, -.25, 0), lf))
        # the tape
        if t > 206 and t < 229.2:
            a = up @ mat(p=(0, .0, .098)) @ rot(-10); q0 = a[:3, 3]; hold = c.at(.012, -.004, .37) + wob(71); car = c.at(.13, -.17, .42) + wob(74); V = np.array(SP['vcr']); near = V + (0, -.16, -.012); inn = V + (0, .075, -.012)
            w1, w2, w3, w4 = sm(211.4, 213.2, t), sm(215.6, 217.2, t), sm(222.2, 224.8, t), sm(226.2, 228.0, t); p = q0 * (1 - w1) + hold * w1; p = p * (1 - w2) + car * w2; p = p * (1 - w3) + near * w3; p = p * (1 - w4) + inn * w4; ey = unit(c.y * .95 + c.z * .28); show = np.stack([unit(c.x), ey, np.cross(unit(c.x), ey)], 1); R = a[:3, :3] * (1 - w1) + show * w1; R = R * (1 - w3) + np.eye(3) * w3; ex = unit(R[:, 0]); ez = unit(R[:, 2] - ex * (R[:, 2] @ ex)); M = aff(ex, np.cross(ez, ex), ez, p); L.append(('vhs', M, 0, 1.))
            h = sm(210.4, 211.4, t) * (1 - sm(228.2, 229.2, t)); push = sm(225.0, 226.2, t); g = p + M[:3, 0] * .082 * (1 - push) - M[:3, 1] * (.050 + .02 * push); f = unit(M[:3, 0] * -.45 * (1 - push) + M[:3, 1] * .9); L.append(hand('grip_me', g - f * .115 + (1 - h) * v3(.10, -.32, -.18) - M[:3, 2] * .010, f, unit(-M[:3, 2] * .8 - M[:3, 0] * .5 * (1 - push))))
    if 104 < t < 187: L.append(('sleeper', LAPM, 4 | 2, 1.))                                            # only the dark glass of the television shows me
    return L
def cups(t):
    A, B = SP['cups']; k = 1. if t < St.SLEPT else .30; return [[*A, k], [*B, 1. if t < St.SLEPT else 0.], [0, 0, 0, 0], [0, 0, 0, 0]]
_puff = {}
def puffs(t):
    o = np.zeros((6, 4)); n = 0; per = 3.7
    for i in range(int(t / per) - 1, int(t / per) + 1):
        t0 = i * per + 1.1; a = (t - t0) / 2.6
        if i < 0 or not 0 < a < 1 or t0 > 44: continue
        if i not in _puff: _puff[i] = C_(St.cam(t0))
        c = _puff[i]; k = 1 - .75 * sm(30, 46, t0)
        for j, (s, d) in enumerate(((.0, .34), (.10, .46), (-.02, .58))):
            b = a * 1.08 - s * .8
            if n < 6 and 0 < b < 1: o[n] = (*(c.at(.03 * (j - 1), -.135 + .07 * a, d + .34 * (1 - np.exp(-3 * a)) + .9 * a * St.speed(t0) * .9)), b); n += 1
    return o * 1.
# ---- the tape
SEG = [(0, 13.), (13., 24.), (24., 34.), (34., 50.), (50., 62.), (62., 68.)]
MIR0, MIR1 = 118., 142.; HERE0, HERE1 = 130.4, 135.6
def mirror(S, t):
    """what the dark tube gives back of the room behind me -> camera, things. the picture is turned left to right afterwards. somebody stands where the lights on the carpet end"""
    E = np.array(St.TV) + np.array(St.TN) * .06 + (0, 0, .10); c = look(E, (-.62, -1.2, .98)); L = [q for q in common(t, False)] + [('sleeper', LAPM, 0, 1., (1.6, 1.6, 1.6))]; L.append(('slippers', rot(1, 'z', (-.37, 3.00, .0125)), 0, 1.))
    if HERE0 < t < HERE1: L.append((santa(S), rot(150, 'z', (-1.02, -1.55, 0)), 0, 1., (2.6, 2.5, 2.4)))
    return c, L
def side():
    import os; q = os.environ.get('SIDE'); return [float(x) for x in q.split(',')] if q else [.10, 3.22, 1.12]
def tape(S, u):
    """-> camera, things, dict of light. he is 2 m tall and in no hurry"""
    k = next((i for i, (a, b) in enumerate(SEG) if u < b), len(SEG) - 1); a, b = SEG[k]; v = u - a; n1 = light.n1; j = lambda s, f=.5: 2 * n1(u * f + 50 * k, s) - 1; step = lambda sp: np.array([.020 * np.sin(np.pi * sp * u), 0, .024 * abs(np.sin(np.pi * sp * u))]); L = []; walk = 0.; slept = True; tb = [1, 1, .8, .5]; ex = 2.3; fv = 58; hour = 23 + 31 / 60
    if k == 0:
        ym = -27.5 + 1.02 * v; y = ym - 4.3 + .5 * sm(6, 11, v); p = np.array([St.cx(y) * .7 - .25, y, 1.92]) + step(1.5); down = sm(6.6, 7.8, v) * (1 - sm(10.6, 11.8, v)); tg = np.array([St.cx(ym) * .8, ym, 1.15]); c = look(p, tg * (1 - down) + (p + np.array([.0, 1.15, -.95])) * down); slept = False
        ph = (v * 1.72 / 2) % 1; i = int(ph * 8) % 8; f = np.array([St.cx(ym) * .8, ym, 0]); L.append((f'walk{i}', rot(180, 'z', f), 0, 1.)); E = C_(c); h = sm(5.6, 7.0, v) * (1 - sm(11.2, 12.4, v)); q = E.at(0, -.235 - .30 * (1 - h), .52); R = aff(E.x, unit(E.z * .75 + E.y * -.66), unit(E.y * .75 + E.z * .66), q)
        if h > 0:
            L += [('box', R @ rot(0) @ mat(p=(0, 0, -.10)), 0, 1.), ('lid', R @ mat(p=(0, 0, .010)), 0, 1.)]
            for s, lf in ((1, False), (-1, True)): L.append(hand('mitt_red', q + E.x * s * .150 - R[:3, 1] * .13 - R[:3, 2] * .04, R[:3, 1] - E.x * s * .16, -E.x * s, lf))
    elif k == 1: y = -6.4 + 3.6 * sm(0, 10, v); p = np.array([-.75 + .2 * v / 11, y, 1.93]) + step(1.1) * (1 - sm(7, 10, v)); c = look(p, (-.25, 3.4, .95)); L.append(('sleeper', LAPM, 0, 1.)); slept = False; tb = [0, 0, 0, .25]; hour = 23 + 58 / 60; ex = 1.9
    elif k == 2:
        p = np.array([-.95 + .10 * v / 10, 3.42, 1.42]) ; c = look(p, (-.38, 2.45, .80)); E = C_(c); L += [('sleeper', LAPM, 0, 1.), ('blanket', LAPM, 0, 1.)]; tb = [0, 0, 0, .2]; ex = 2.9; hour = 8 / 60; slept = False; w = track(v, [(0, 0.), (1.2, 0.), (3.2, 1.), (4.6, .25), (6.0, 1.), (7.4, 1.), (8.8, -1.4), (10, -1.4)]); g = v3(-.52, 2.80, .665) + v3(.03, -.20, .02) * w; L.append(hand('mitt_red', g + v3(-.16, .22, .10 + .02 * abs(1 - w)) + (0, .25 * max(0, -w), .0), v3(.42, -.85, -.18), v3(.1, .1, -1.), False)); g2 = v3(-.22, 2.92, .66) + v3(.02, -.16, .02) * w; L.append(hand('mitt_red', g2 + v3(.02, .26, .10) + (0, .25 * max(0, -w), .0), v3(-.05, -.97, -.15), v3(0, .1, -1.), True))
    elif k == 3:
        lk = sm(6.2, 9.0, v) * (1 - sm(12.9, 15.3, v)); p = np.array([.42, 2.22, 1.24]) * (1 - lk) + np.array(side()) * lk; c = look(p, np.array([.05, 5.0, .82]) * (1 - lk) + np.array([-.36, 2.36, 1.06]) * lk); E = C_(c); L += [('sleeper', LAPM, 0, 1.), ('blanket', LAPM, 0, 1.)]; tb = [0, 0, 0, .15]; ex = 1.3 + 2.3 * lk; hour = 14 / 60; up = track(v, [(0, 0.), (1.6, 0.), (3.2, 1.), (4.6, 1.), (6.0, 0.), (16, 0.)]); q = np.array([.50, 2.66, .80]) * (1 - up) + np.array([.46, 2.47, 1.10]) * up; T = mat(p=q) @ rot(18 * up, 'x'); L.append(('mug_full' if v < 3 else 'mug_empty', T, 0, 1.)); L.append(hand('grip_red', q + v3(.115, -.085, .035), v3(-.62, .75, .05), v3(-.8, -.55, 0), False)); L.append(('M', None, 0, 0))
    elif k == 4:
        tn = sm(6.2, 8.8, v); p = np.array([-.62, 3.86, 1.30]) + step(1.) * .3; q = track(v, [(0, (-.72, 4.52, .30)), (2.6, (-.77, 4.79, .056)), (5, (-.77, 4.79, .056)), (12, (-.77, 4.79, .056))]); c = look(p, np.array([-.75, 4.78, .16]) * (1 - tn) ** 2 + 2 * tn * (1 - tn) * np.array([2.2, 3.8, .9]) + np.array([-.36, 2.42, .95]) * tn ** 2); h = 1 - sm(4.4, 6.0, v); tw = 26 * (1 - sm(2.8, 4.2, v)); B = mat(p=q) @ rot(8 + tw); L += [('box', B, 0, 1.), ('lid', B @ mat(p=(0, 0, .110)), 0, 1.), ('tag', B @ mat(p=(.048, -.121, .118)) @ rot(-9, 'y') @ rot(-7, 'x'), 0, 1.), ('sleeper', LAPM, 0, 1.), ('blanket', LAPM, 0, 1.)]; tb = [0, 0, 0, .15]; ex = 1.2 + 1.7 * sm(6.8, 9.2, v); hour = 21 / 60
        if h > 0:
            for s, lf in ((1, False), (-1, True)): L.append(hand('mitt_red', q + v3(s * .150, -.135, .10) + (1 - h) * v3(s * .15, -.35, .20), v3(-s * .16, .95, -.28), v3(-s, 0, 0), lf))
    else: y = -4. - 1.05 * v; p = np.array([-.35, y, 1.92]) + step(1.4); c = look(p, (.0, 5, 1.05)); L += [('sleeper', LAPM, 0, 1.), ('box', mat(p=BOX) @ rot(8), 0, 1.), ('lid', mat(p=BOX + (0, 0, .110)) @ rot(8), 0, 1.)]; tb = [0, 0, 0, .2]; ex = 1.9; fv = 50; hour = 24 / 60
    L = [q for q in L if q[0] != 'M']; own = common(170. if slept and k in (4, 5) else 10., k in (4, 5)); C = np.array(SP['clock']); own = [q for q in own if q[0] not in ('hour', 'minute') and not (q[0] == 'mug_full' and k == 3)]; own += [('hour', mat(p=C) @ rot((hour % 12) * 30, 'y'), 2, 1.), ('minute', mat(p=C - (0, .001, 0)) @ rot((hour % 1) * 360, 'y'), 2, 1.)]
    if k == 3: own = [q for q in own if q[0] != 'slippers']
    if k: own.append(('slippers', rot(1, 'z', (-.37, 3.00, .0125)), 0, 1.))
    P, x, y_, z = c; r = np.radians(1.1 * j(3, .35)); d = unit(z + x * np.radians(1.3) * j(1) + y_ * np.radians(1.1) * j(2)); x = unit(x - d * (x @ d)); y_ = np.cross(x, d); c = (P, x * np.cos(r) + y_ * np.sin(r), y_ * np.cos(r) - x * np.sin(r), d)
    return c, L + own, dict(tubes=tb, expo=ex, fov=fv, k=k, v=v, hour=hour, cups=[[*SP['cups'][0], 1.], [*SP['cups'][1], 1. if k < 3 else 0.], [0] * 4, [0] * 4])
