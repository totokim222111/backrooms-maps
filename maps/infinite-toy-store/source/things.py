"""things.py: everything that moves, and where it is in each of the six levels"""
import numpy as np, story as St, eye, body
from kit import *; from toys import *; import toys, loco as Lo
def track():
    m = Mesh(); P = np.c_[St.PATH[::6], np.zeros(len(St.PATH[::6]))]; T_ = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); T_[0] = T_[-1] = (1, 0, 0); N = np.stack([-T_[:, 1], T_[:, 0], 0 * T_[:, 0]], 1)
    for s in (-1, 1): m.tube(P + N * s * .034 + Z * .0225, .0042, 'metal', 6); m.tube(P + N * s * .034 + Z * .017, .0052, 'metal', 4)
    q = np.arange(0, St.PLEN - .03, .062); g = np.random.default_rng(3)
    for a in q: p = St.at(a); t = unit(St.at(min(a + .03, St.PLEN - .021)) - St.at(max(a - .03, 0))); b = Mesh(); k = g.uniform(.75, 1.15); b.box((-.012, -.062, .0005), (.012, .062, .0135), 'bark', (2.2 * k, 1.8 * k, 1.5 * k), drop='z-'); M = np.eye(4); M[:2, 0] = t; M[:2, 1] = (-t[1], t[0]); M[:2, 3] = p; m.add(b, M)
    return m
def engine():
    m = Mesh(); m.add(Lo.loco(), mat(None, (0, 0, .022), .205)); return m
def wh(m, xs, y=.036, r=.030):
    for x in xs:
        for s in (-1, 1): m.lathe([(r, -.006), (r, .006), (r * .7, .007), (r * .2, .010), (1e-4, .011)], 'dark', 16, (x, s * y, r + .024), ax=(X, Z * s, -Y * s) if s > 0 else (X, -Z, Y), c=(2, 2, 2))
        m.tube([(x, -y, r + .024), (x, y, r + .024)], .004, 'metal', 6)
def frame(m, L, c):
    m.bev((-L / 2, -.055, .052), (L / 2, .055, .072), 'gloss', .006, (.05, .05, .055), 1); [m.tube([(s * L / 2, 0, .062), (s * (L / 2 + .035), 0, .062)], .005, 'metal', 6) for s in (-1, 1)]; wh(m, (-L * .30, L * .30))
def plush():
    """the bear for the wagon: seen from the side too, so its flanks get fur instead of stretched picture edges"""
    b = bear(3600); d = b.done(); v, n, u, I = d['v'], d['n'], d['u'].copy(), d['i']; f = np.abs(np.cross(v[I[:, 1]] - v[I[:, 0]], v[I[:, 2]] - v[I[:, 0]])); side = f[:, 1] < .72 * np.linalg.norm(f, axis=1); q = I[side].ravel(); u[q] = np.stack([.50 + v[q, 1] * .42, .12 + v[q, 2] * .30], 1); m = Mesh(); return m.raw(v, n, u, I, 'a_bear')
def wagon(k):
    m = Mesh(); L = .33; frame(m, L, None); g = np.random.default_rng(k + 5); c = [(.04, .22, .08), (.03, .10, .40), (.62, .03, .03), (.80, .50, .04), (.55, .03, .03)][k]
    if k in (0, 1):                                                              # open wagons, presents and toys
        [m.bev(lo, hi, 'gloss', .004, c, 1) for lo, hi in (((-L / 2, -.062, .072), (L / 2, -.056, .130)), ((-L / 2, .056, .072), (L / 2, .062, .130)), ((-L / 2, -.062, .072), (-L / 2 + .006, .062, .130)), ((L / 2 - .006, -.062, .072), (L / 2, .062, .130)))]; [m.tube([(-L / 2, s * .062, .131), (L / 2, s * .062, .131)], .004, 'brass', 6) for s in (-1, 1)]
        if k == 0: [m.add(gift(w, w * .9, h, i, [CRE, YEL, RED, GRN][i % 4]), rot(a, 'z', (x, y, .075))) for x, y, w, h, i, a in ((-.115, .0, .085, .10, 2, 8), (-.02, .012, .075, .085, 5, -12), (.065, -.008, .080, .11, 3, 5), (.13, .01, .050, .075, 10, 20))]
        else: m.add(gift(.112, .100, .054, 9, GRN), mat(p=(-.080, 0, .076))); m.add(plush(), rot(-48, 'z', (-.080, 0, .131), .27)); m.add(gift(.078, .078, .072, 0), rot(78, 'z', (.035, .004, .080))); m.add(duck(YEL, .040), rot(-80, 'z', (.115, 0, .080)))
    if k == 2:                                                                   # coach with lit windows
        m.bev((-L / 2, -.060, .072), (L / 2, .060, .170), 'gloss', .006, c, 1); t = np.linspace(0, np.pi, 11); R_ = np.stack([.066 * np.cos(t), .166 + .036 * np.sin(t)], 1); [m.quad([(-L / 2 - .006, *a), (L / 2 + .006, *a), (L / 2 + .006, *b), (-L / 2 - .006, *b)], 'gloss', (.80, .74, .58)) for a, b in zip(R_[:-1], R_[1:])]
        for s in (-1, 1):
            for x in np.linspace(-.125, .125, 6): m.panel((x - s * -.016 if s > 0 else x - .016, s * .0607, .112), X * .032 * (-1 if s > 0 else 1), Z * .036, 'window')
            m.tube([(-L / 2, s * .061, .100), (L / 2, s * .061, .100)], .0022, 'brass', 5)
    if k == 3: [m.lathe([(.0, -.05), (.024, -.05), (.024, .05), (0, .05)], 'gloss', 14, (x, 0, .098), ax=(X, Z, -Y), c=[RED, CRE, GRN, CRE, RED][i]) for i, x in enumerate(np.linspace(-.12, .12, 5))]; [m.lathe([(.0, -.045), (.022, -.045), (.022, .045), (0, .045)], 'gloss', 14, (x, 0, .138), ax=(X, Z, -Y), c=[GRN, CRE, RED, CRE][i]) for i, x in enumerate(np.linspace(-.09, .09, 4))]
    if k == 4:                                                                   # last one: brake van with the red lamp
        m.bev((-L / 2 + .04, -.058, .072), (L / 2 - .02, .058, .160), 'gloss', .006, c, 1); m.bev((-L / 2 - .005, -.066, .160), (L / 2, .066, .170), 'gloss', .004, (.03, .03, .035), 1); m.bev((-.04, -.045, .168), (.05, .045, .205), 'gloss', .005, c, 1); m.bev((-.05, -.052, .203), (.06, .052, .211), 'gloss', .003, (.03, .03, .035), 1); [m.panel((x if s < 0 else x + .03, s * .0587, .105), X * .03 * -s, Z * .032, 'window') for x in (-.07, .0, .07) for s in (-1, 1)]
        for s in (-1, 1): sph(m, (-L / 2 + .030, s * .040, .128), .010, 'taillamp', (1, 1, 1), 10); m.lathe([(.013, 0), (.013, .012)], 'dark', 10, (-L / 2 + .040, s * .040, .128), ax=(Z, -Y, -X))
        star(m, (-L / 2 + .0385, .0, .118), -Y, Z, -X, .022)
    return m
CAR = .40
def load(S):
    S.add('track', track()); S.add('engine', engine()); [S.add(f'wagon{k}', wagon(k)) for k in range(5)]; eye.load(S); body.load(S)
def onrail(s, L, t):
    a, b = St.at(np.clip(s - L * .3, 0, St.PLEN - .03)), St.at(np.clip(s + L * .3, 0, St.PLEN - .03)); d = b - a; d = v3(*d, 0) if np.linalg.norm(d) > 1e-6 else X.copy(); d = unit(d); c = (a + b) / 2; w = .010 * np.sin(s * 31.) * min(1, .4 + 0 * t); M = np.eye(4); u = unit(v3(-d[1] * w, d[0] * w, 1)); M[:3, 0] = d; M[:3, 1] = np.cross(u, d); M[:3, 2] = u; M[:3, 3] = (*c, 0); return M
W1 = (1, 1, 1)
def turned(O, a):
    if a < .01: return O
    P = mat(None, (0, -3.32, 0)) @ rot(a, 'z', (0, 0, 0)) @ mat(None, (0, 3.32, 0)); return [(q[0], P @ q[1]) for q in O]
def one(t, n):
    """what stands and moves in a store at its own time t. n: level seen from me"""
    O = [('track', np.eye(4), 0, 1., W1)]; q = St.train(t)
    if .2 < q < St.PLEN + .85:
        lamp = 1. if t < 67.5 or t > 80.4 else .10
        for k in range(6):
            s = q - (0 if k == 0 else .43 + CAR * (k - 1))
            if .05 < s < St.PLEN - .05: O.append(('engine' if k == 0 else f'wagon{k - 1}', onrail(s, .3, t), 0, lamp, W1))
    b = St.body(t)
    if b and n != 0: O += [(a, M, 0, 1., W1) for a, M in (body.lying(breath=.012 * np.sin(t * 1.9)) if b[0] == 'lie' else turned(body.kneel(b[1], b[2], reach=b[4]), b[3]))]
    if n == 0 and t > 130.5: k = float(St.sm(130.5, 132.4, t)); O += [(a, mat(None, (0, -.35 * (1 - k), -.10 * (1 - k))) @ M, 0, 1., W1) for a, M in body.mittens()]
    z = float(St.EYEZ(t))
    if n > 0 and t > 134 and z < .046: O = [q for q in O if q[0] != 'b_face'] if z < .045 else O; g = St.gaze(t); O += eye.things((0, -2.6 + float(St.EYEY(t)) - .0005, .52 + z), St.lid(t), g)
    return O
def at(s, still=None): t = s % St.LOOP; L = range(-2, 4) if t < 12 or t > 132 else range(-1, 2); return [one((s - St.LAG * n) % St.LOOP if still is None else still, n) if n in L else [] for n in range(-2, 4)]
