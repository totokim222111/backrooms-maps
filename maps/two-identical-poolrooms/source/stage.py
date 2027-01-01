"""stage.py: loose things of the rooms. room_things(S, c, ...) -> list for eng: (name, matrix, tint, cell, light, level). All in the frame of the room, moved to the place of the cell at the end"""
import numpy as np
from dim import *
from parts import rot, aff
from kit import mat
import worlds
X, Y, Z = np.eye(3); I4 = np.eye(4)
def T(v): M = np.eye(4); M[:3, 3] = v; return M
def F(R, p=(0, 0, 0), s=1.): M = np.eye(4); M[:3, :3] = np.asarray(R) * s; M[:3, 3] = p; return M
def turn(ax, a): ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def between(a, b, s=1.):
    """matrix that lays the unit piece 0..1 along y from a to b"""
    d = b - a; l = np.linalg.norm(d); d = d / l; u = np.cross(d, Z); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else X; return aff(u * s, d * l, np.cross(u, d) * s, a)
def ease(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
NEED = {k: np.random.default_rng(k) for k in range(8)}
def door(S, c, q):
    """leaves of the outer door, q 0 shut .. 1 open"""
    p = ID[c] // 2 + 1; o, L = T(org(c)), S.names_leaf; e = []; put = lambda n, M: e.append((n, o @ M, None, c, L[n, ID[c]][0]))
    if p == 1: put('leaf1L', T((-1.71 * q, 0, 0))); put('leaf1R', T((1.71 * q, 0, 0)))
    if p == 2: [put(f'leaf2{k}', T((0, 0, 3.27 * np.clip(np.atleast_1d(q)[k % np.size(q)], 0, 1)))) for k in range(4)]
    if p == 3: s = 3.45 * q; put('leaf3', T((-s, 9.2, 1.85)) @ F(turn(Y, -s / 1.69)))
    if p == 4: a = np.radians(3. + 84. * np.clip(q / .38, 0, 1)); zs = np.arange(.55 + .1, 3.0, .2); lo = .55 + 2.75 * ease((q - .34) / .66); [e.append(('blade', o @ T((0, 9.2, max(z, lo + .034 * k))) @ F(turn(X, -a)), None, c)) for k, z in enumerate(zs)]
    return e
def scale(c, th, value, sway=0.):
    """the balance, hanging along the pull; value on its dial"""
    M = T(org(c)) @ T(SCALE) @ F(lean(th) @ turn(X, sway)); return [('balance', M, None, c), ('needle', M @ T((0, -.0325, -.30)) @ F(turn(Y, np.radians((value - 5.) * 30.))), None, c)]
def lamps_(c, th, wob=0.):
    p = ID[c] // 2 + 1; n = {1: 'pend1', 4: 'pend4'}.get(p, 'pend'); o = []
    for k, (x, y) in enumerate(LAMPS[p]): R = lean(th + wob * np.sin(k * 2.1 + .6)) @ turn(X, wob * .6 * np.cos(k * 1.7)); o.append((n, T(org(c)) @ T((x, y, RH)) @ F(R), None, c, None, {1: 1., 2: 1., 3: .8, 4: .86}[p]))
    return o
def on(c, w, x, y):
    """place on the water of the room (n, d) over x, y"""
    n, d = np.asarray(w[0], float), w[1]; return np.array((x, y, (d - n[0] * x - n[1] * y) / n[2]))
def upright(n):
    n = np.asarray(n, float); u = X - n * n[0]; u = u / np.linalg.norm(u); return np.stack([u, np.cross(n, u), n], 1)
def rope(c, w, x0, y0, y1, t, amp=.012, step=.19):
    """lane line on the water: beads on a rope along y"""
    n = np.asarray(w[0], float); R = upright(n); o = []; ys = np.arange(y0, y1, step); u = R[:, 0]
    for i, y in enumerate(ys): v = on(c, w, x0, y) + n * (.012 + amp * np.sin(1.9 * y - 1.3 * t) * .6) + u * .05 * np.sin(.8 * y + .31 * t); col = ((.86, .10, .07), (.93, .93, .90))[(i // 4) % 2]; o.append(('bead', T(org(c) + v) @ F(R @ turn(X, np.pi / 2 + .07 * np.sin(1.9 * y - 1.3 * t))), np.array(col), c))
    return o
def ball(c, w, x, y, r, t, name='ball0', turn_=0.):
    n = np.asarray(w[0], float); v = on(c, w, x, y) + n * r * .70; return [(name, T(org(c) + v) @ F(upright(n) @ turn((.3, .9, .2), .5 + turn_) @ turn(X, .10 * np.sin(.9 * t)), s=r), None, c)]
# floating water ------------------------------------------------------------
_g = np.random.default_rng(54)
B0 = np.array([(.55, 5.5, 1.60, .66), (1.25, 5.1, 1.85, .52), (1.80, 5.7, 1.42, .56), (2.35, 5.2, 1.78, .40), (2.3, 3.3, 2.2, .42), (2.75, 3.6, 1.95, .32), (2.9, 6.9, 1.05, .46), (2.4, 7.2, .72, .34), (-.45, 3.1, .80, .27), (-3.1, 7.55, 1.75, .27), (.9, 2.3, .72, .36), (1.35, 2.0, .92, .26), (.2, 7.9, 2.95, .26), (3.2, 2.2, 2.7, .24)])
def blobs(t):
    """balls of water: slow, and they pull each other in and out"""
    o = B0.copy(); o[:4, 3] *= 1.12; i = np.arange(len(o)); o[:, 0] += .10 * np.sin(.23 * t + i * 1.7); o[:, 1] += .10 * np.sin(.19 * t + i * 2.3); o[:, 2] += .09 * np.sin(.27 * t + i * 1.1 + .7); o[:, 3] *= 1 + .05 * np.sin(1.1 * t + i * 2.); return o
_q = _g.random((230, 7)); DROPS = np.c_[_q[:, 0] * 7.4 - 3.7, _q[:, 1] * 7.9 + .6, _q[:, 2] * 3.1 + .25, .007 + .050 * _q[:, 3] ** 4]; DV = (_q[:, 4:7] - .5) * .05
KEEP = np.ones(len(DROPS), bool)
def drops(c, t):
    o = []; b = B0; k = DROPS[:, :3] + DV * np.sin(t * .11 + _q[:, 4:7] * 6.) * 9.
    for i in range(len(k)):
        if not KEEP[i] or np.min(np.linalg.norm(b[:, :3] - k[i], axis=1) - b[:, 3]) < .22: continue
        r = DROPS[i, 3]; o.append(('dropf' if r > .022 else 'drop', T(org(c) + k[i]) @ F(turn(Y, i), s=1.) @ np.diag((r * (1 + .08 * np.sin(3.1 * t + i)), r, r * (1 - .08 * np.sin(3.1 * t + i)), 1.)), None, c))
    return o
FL = [('tow0', (-.1, 2.1, 2.45), (.4, 1, .3), 1.1, .035, None), ('tow1', (2.95, 5.3, 1.35), (1, .2, .5), 2.3, -.03, None), ('tow2', (2.6, 7.9, 2.75), (.1, .5, 1), .4, .025, None), ('chair', (2.75, 1.9, 1.55), (.6, .8, .2), 2.6, .045, None), ('sign', (2.0, 7.5, 2.1), (.2, 1, .5), 1.7, .055, None), ('buoy', (-2.0, 8.2, 2.75), (1, .4, .1), .9, .06, None)]
def afloat(c, t):
    o = [(n, T(org(c) + np.asarray(p) + .07 * np.sin(np.array((.17, .13, .21)) * t + np.array((1, 2, 3)) * i)) @ F(turn(a, a0 + w * t)), None, c) for i, (n, p, a, a0, w, _) in enumerate(FL)]; return o + [('ball0', T(org(c) + np.array((.75, 3.9, 1.35)) + .06 * np.sin(np.array((.2, .15, .23)) * t)) @ F(turn((.3, .9, .2), .5 + .12 * t), s=.18), None, c)]
def slack(c, t):
    """lane line without weight: a long curve through the room"""
    s = np.linspace(0, 1, 46); P = np.stack([3.5 - 3.1 * s + .45 * np.sin(s * 8 + .11 * t), 8.1 - 7.0 * s, .45 + 2.0 * s + .42 * np.sin(s * 7.3 + 1. + .09 * t)], 1); o = []
    for i in range(1, len(P) - 1): d = P[i + 1] - P[i - 1]; d /= np.linalg.norm(d); u = np.cross(d, Z); u /= np.linalg.norm(u); o.append(('bead', aff(u, np.cross(d, u), d, org(c) + P[i]), np.array(((.86, .10, .07), (.93, .93, .90))[(i // 4) % 2]), c))
    return o
def seated(c, st, t, th=None, value=5., q=0., wob=0., sway=0.):
    """everything of one room: th lean of the pull, value of the balance, q how far the door is open"""
    p = ID[c] // 2 + 1; w = st.water.get(c); th = {2: A30}.get(p, 0.) if th is None else th; e = door(S_[0], c, q) + lamps_(c, th, wob) + scale(c, th, value, sway)
    if p == 1: e += ball(c, w, 1.9 + .25 * np.sin(.07 * t), 5.4 + .2 * np.sin(.09 * t + 1), .18, t) + rope(c, w, .9, 1.65, 7.1, t)
    if p == 2: r = .18; n = np.asarray(w[0], float); xs = HW - r - .004 - 1.5 * (1 - ease(th / .38)); e += ball(c, w, xs, 4.05, r, t) + rope(c, w, 2.05 if th > .2 else 1.4 + .65 * np.clip(th / .2, 0, 1), .12, 8.9, t)
    if p == 3: st.blobs[c] = blobs(t); e += drops(c, t) + afloat(c, t) + slack(c, t)
    if p == 4: e += ball(c, w, 2.6 + .1 * np.sin(.07 * t), 3.0 + .1 * np.sin(.09 * t + 1), .18, t)
    return e
S_ = [None]
def drum(phi): n, M = worlds.drum(phi); return [(a, m, None, 'pods', S_[0].of[a]) for a, m in zip(n, M)]
def furnish(S, st, D):
    S_[0] = S; t = 3.; return sum((seated(c, st, t, None, {'B2': 5.77, 'A3': 0., 'B3': 0., 'B4': 8., 'A4': 9.2}.get(c, 5.), D, .0 if c[1] != '3' else .5) for c in CELLS[:8]), [])
