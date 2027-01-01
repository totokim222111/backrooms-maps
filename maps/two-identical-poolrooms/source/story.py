"""story.py: the film. eye(t), state(t), things(t), fov(t), expo(t); END in seconds. The way is written in the frame of the corridor one is in; all corridors are unrolled into one long way behind the scenes"""
import numpy as np
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import gates, stage
from dim import *
from stage import ease
G = 9.81; A_RUN = G * np.tan(A30); A_LIFT = .15 * G
CHAIN = [('C2', None, 'R'), ('C1', 'L', 'R'), ('C2', 'R', 'L'), ('C3', 'R', 'L'), ('C4', 'R', 'L'), ('C2', 'L', None)]; YAW = [0, 0, -180, -180, -180, 0]
U = [np.eye(4)]
for (a, _, ea), (b, eb, _) in zip(CHAIN, CHAIN[1:]): U.append(U[-1] @ np.linalg.inv(gates.leave(a, ea, b, eb)))
K, EV = [], {}; NOW = [0.]; AT = [0]
def k(dt, x, y, z=1.62, yaw=0., pitch=0., roll=0.):
    """one more place on the way, dt after the last; frame of the corridor"""
    NOW[0] += dt; c = AT[0]; p = U[c] @ np.append(org(CHAIN[c][0]) + (x, y, z), 1.); K.append((NOW[0], *p[:3], yaw + YAW[c], pitch, roll)); return NOW[0]
def mark(n, dt=0.): EV[n] = NOW[0] + dt; return EV[n]
def rel(dt, dx=0, dy=0, dz=0, dyaw=0, dp=0, dr=0): t, x, y, z, a, b, c = K[-1]; NOW[0] += dt; s = -1. if YAW[AT[0]] else 1.; K.append((NOW[0], x + s * dx, y + s * dy, z + dz, a + dyaw, b + dp, c + dr)); return NOW[0]
WAIT = (-2.75, 3.3, 1.62, 70., 0.)
def visit(c, s, z=1.62, first='door', dial=2.1, W=None):
    """into the room, to the balance, back to the place of waiting, five empty seconds; s: +1 walking towards +x. first: how one comes: 'door' from the end of the corridor, 'side' from the twin"""
    x0 = PITCH if c[0] == 'B' else 0.; f = c[1] == '3'; W = W or WAIT
    if first == 'door' and s > 0: k(1.1, x0 - 3.35, -1.8, z, 26, 0)
    if first == 'door' and s < 0: k(2.0, x0 + 1.4, -1.95, z, 128, -2, 2 * f); k(1.9, x0 - 1.7, -1.95, z, 100, -3, 1 * f)
    mark('in ' + c); k(1.4, x0 - 2.75, -.35, z, 74, -3, 3 * f); k(1.8, x0 - 2.75, 1.7, z, 66, -5, -2 * f); k(.9, x0 - 2.76, 2.15, z, 67, -4, -2 * f)
    th = A30 if c[1] == '2' else 0.; m = np.array(SCALE) + lean(th) @ np.array((0, 0, -.32)); e = np.array((-2.78, 5.42, 1.92)); d = m - e; yw, pt = np.degrees(np.arctan2(d[1], d[0])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1]))); k(2.4, x0 + e[0], e[1], e[2], yw, pt, 0); mark('dial ' + c); k(dial, x0 + e[0] + .015, e[1] + .06, e[2], yw + .4, pt + .2, 0); k(2.1, x0 + W[0], W[1], z, W[3], W[4], 1.5 * f); mark('wait ' + c); k(5.0, x0 + W[0] + .02, W[1] + .10, z, W[3], W[4], 1.5 * f); mark('open ' + c); return x0
def back(x0, s, z=1.62, f=0, dt=1.):
    """out again without turning away from the window"""
    k(1.7 * dt, x0 - 1.7, 6.5, z, 82, -2, -1.5 * f); k(2.0 * dt, x0 - 2.7, 2.7, z, 72, -3, 1.5 * f); k(1.7 * dt, x0 - 2.72, -.8, z, 71, -3, 0); k(1.0 * dt, x0 - 2.5 + .3 * s, -2.05, z, 74 if s > 0 else 80, -3, 0)
def side(x1, s, z=1.62, dt=3.7): k(dt, x1 - 2.75 - .5 * s, -2.05, z, 76 if s > 0 else 84, -3)
def away(x0, s, z=1.62, f=0): k(1.7, x0 - 2.7 + 2.2 * s, -1.92, z, 0. if s > 0 else 180., 0, 0)
def walk(x, z=1.62, v=1.5, y=DYC, f=0): c = AT[0]; p = (np.linalg.inv(U[c]) @ np.append(K[-1][1:4], 1.))[0] - org(CHAIN[c][0])[0]; m = 180. if YAW[c] else 0.; k(abs(x - p) / v, x, y, z, m, 0, 3 * f)
def through_(x, v=1.5, z=1.62, f=0):
    """over the threshold; x: first place behind it"""
    c = AT[0]; e = XE[CHAIN[c][2]]; s = 1. if CHAIN[c][2] == 'R' else -1.; walk(e - s * .02, z, v, f=f); AT[0] += 1; c = AT[0]; e2 = XE[CHAIN[c][1]]; s2 = 1. if CHAIN[c][1] == 'L' else -1.; K.pop(); NOW[0] += .02 / v; k(0., e2, DYC, z, 0. if s2 > 0 else 180., 0, 2 * f); k(abs(x - e2) / v, x, DYC, z, 0. if s2 > 0 else 180., 0, 0)
XE = dict(L=gates.XL, R=gates.XR)
# ---- the way ------------------------------------------------------------------
V = (.45, -3.08, 1.55, 91., -3.)                                                # the framing that comes back
def lookin(dt, x0, j): k(dt, x0 + V[0], V[1] + .09 * j, V[2], V[3], V[4])
k(0, *V); mark('hook A2'); lookin(2.8, 0, 1); mark('open A2 0'); lookin(2.0, 0, 3); lookin(1.5, 0, 5); k(2.3, PITCH + V[0], *V[1:]); mark('hook B2'); lookin(2.8, PITCH, 1); mark('open B2 0'); lookin(2.0, PITCH, 3); lookin(2.5, PITCH, 6); k(1.8, PITCH + 2.6, -2.0, 1.62, 14, 0)
through_(-4.6, 1.75)
x = visit('A1', 1); k(1.4, x + WAIT[0] + .1, 3.7, 1.62, 72, 0); k(3.2, x - .7, 7.9, 1.62, 88, 0); k(3.0, x - .35, 8.75, 1.62, 97, 2); k(2.9, x + .25, 8.80, 1.62, 76, 1); back(x, 1); side(PITCH, 1)
x = visit('B1', 1, first='side'); k(1.4, x + WAIT[0] + .1, 3.7, 1.62, 72, 0); k(2.8, x - .7, 7.9, 1.62, 88, -3); k(3.4, x - .45, 8.80, 1.66, 92, -26); k(3.6, x + .05, 8.80, 1.62, 84, 16); k(1.3, x + .1, 8.7, 1.62, 84, 2); back(x, 1); away(x, 1); walk(14.2, v=1.95)
through_(13.2, 1.9)
x = visit('B2', -1); k(2.6, x + WAIT[0] + .1, 3.7, 1.62, 70, -1); k(3.2, x - 2.0, 7.2, 1.62, 76, -1); k(3.6, x - 1.85, 7.9, 1.62, 70, -1); mark('coast', -.6); k(2.4, x - 3.0, 7.2, 1.74, 28, -9); k(8.0, x - 3.1, 7.0, 1.76, 26, -9); mark('again', -1.4); k(4.2, x - 3.05, 6.7, 1.74, 27, -8); k(1.4, x - 2.8, 6.4, 1.70, 46, -6); back(x, -1); side(0., -1)
x = visit('A2', -1, first='side'); k(2.1, x + WAIT[0] + .1, 3.7, 1.62, 72, 0); k(3.2, x - 1.95, 7.0, 1.64, 84, -1); k(1.4, x - 1.95, 7.4, 1.66, 86, -1); mark('upright'); k(3.6, x - 2.0, 7.7, 1.68, 87, -3, -30); k(4.6, x - 1.9, 7.8, 1.68, 76, -4, -30); k(6.0, x - 1.8, 7.85, 1.72, 92, 7, -30); k(2.6, x - 2.1, 7.3, 1.66, 84, -3, 0); back(x, -1); away(x, -1)
through_(13.0, 1.5, 1.7, 1); W3 = (-1.55, 4.7, 1.72, 80., 0.)
x = visit('B3', -1, 1.72, W=W3); k(2.2, x - 1.35, 5.3, 1.74, 82, 0, 1); k(3.0, x - .55, 7.9, 1.80, 89, -3, -3); k(3.6, x - .15, 8.7, 1.85, 90, -34, 0); k(4.2, x + .10, 8.75, 1.85, 88, 26, 4); k(1.6, x - .3, 8.2, 1.8, 90, 0, 2); back(x, -1, 1.72, 1); side(0., -1, 1.72)
x = visit('A3', -1, 1.72, first='side', W=W3); k(2.6, x - 1.35, 5.3, 1.74, 82, 0, 1); k(4.0, x - .55, 7.9, 1.80, 89, 0, -3); k(4.6, x + .0, 8.85, 1.85, 96, 3, 3); k(8.0, x + .10, 8.90, 1.85, 74, -3, -5); k(4.4, x - .05, 8.92, 1.88, 90, 15, 2); k(1.6, x - .3, 8.2, 1.8, 90, 0, 0); back(x, -1, 1.72, 1); away(x, -1, 1.7)
through_(13.0, 1.5, 1.64)
x = visit('B4', -1); k(4.0, x + WAIT[0] + .1, 3.7, 1.64, 72, 0); k(3.4, x - 2.2, 7.0, 1.66, 74, -1); k(5.6, x - .9, 7.9, 1.66, 92, -2); k(6.4, x + .6, 7.95, 1.66, 106, 3); k(1.8, x - 1.6, 7.4, 1.64, 78, 0); back(x, -1); side(0., -1)
x = visit('A4', -1, first='side'); k(4.0, x + WAIT[0] + .1, 3.7, 1.64, 72, 0); k(3.4, x - 2.2, 7.0, 1.66, 74, -1); k(5.4, x - .9, 7.9, 1.66, 96, 3); k(6.0, x + .6, 7.95, 1.66, 82, -5); k(1.8, x - 1.6, 7.4, 1.64, 78, 0); back(x, -1); away(x, -1)
through_(-4.4, 1.6)
k(1.6, -2.2, -2.2, 1.6, 30, -1); k(2.4, *V); mark('back A2'); lookin(5.2, 0, 1); mark('open A2 9'); lookin(2.4, 0, 3); lookin(2.2, 0, 5); k(3.6, -2.7, -.5, 1.62, 72, -2); k(3.4, -2.75, 3.4, 1.62, 72, -1); k(3.6, -2.2, 6.9, 1.66, 86, 0); k(3.8, -2.4, 7.9, 1.68, 104, 1); k(5.6, -2.3, 8.0, 1.62, 98, 19); k(5.2, -2.1, 7.95, 1.66, 88, -4); k(7.2, -1.9, 7.95, 1.68, 74, -3); k(3.8, -2.3, 7.4, 1.68, 88, 6); mark('turn'); k(3.6, -2.7, 4.2, 1.64, 74, -1); k(3.6, -2.72, -.4, 1.62, 72, -3); k(3.2, *V); mark('shut'); lookin(2.2, 0, 0); mark('end'); lookin(18.5, 0, .5); END = NOW[0]
# -------------------------------------------------------------------------------
_t = np.arange(-1.5, END + 1.5, 1 / 96.); _K = np.array(K); _K = _K[np.concatenate([[True], np.diff(_K[:, 0]) > 1e-6])]; _p = PchipInterpolator(_K[:, 0], _K[:, 1:])(np.clip(_t, 0, END)); _p = gaussian_filter1d(_p, .30 * 96, axis=0, mode='nearest'); _v = np.linalg.norm(np.gradient(_p[:, :2], 1 / 96., axis=0), axis=1); _s = np.cumsum(_v) / 96.
FLOAT0, FLOAT1 = None, None
def _cross():
    """moments at which one steps through the doors between the corridors"""
    o, i0 = [], 0
    for c in range(len(CHAIN) - 1):
        q = np.c_[_p[i0:, :3], np.ones(len(_p) - i0)] @ np.linalg.inv(U[c]).T; x = q[:, 0] - org(CHAIN[c][0])[0]; y = q[:, 1] - org(CHAIN[c][0])[1]; i0 += int(np.argmax((x >= gates.XR if CHAIN[c][2] == 'R' else x <= gates.XL) & (np.abs(y - DYC) < DHW))); o.append(_t[i0])
    return o
CROSS = _cross()
def _clear():
    """small drops keep out of the way of the camera"""
    i = (_t > CROSS[2]) & (_t < CROSS[3]); q = (np.c_[_p[i, :3], np.ones(i.sum())] @ np.linalg.inv(U[3]).T)[::12, :3] - org('A3'); q[q[:, 0] > PITCH / 2, 0] -= PITCH; q = q[q[:, 1] > -.5]; stage.KEEP[:] = np.min(np.linalg.norm(stage.DROPS[:, None, :3] - q[None], axis=2), axis=1) > .55
_clear()
def _exact(c, t):
    """the step itself, between two marks of the path: a picture taken in the few thousandths of a second in between would look from behind the wall"""
    u = np.linspace(t - 1 / 96., t, 200); p = np.stack([np.interp(u, _t, _p[:, i]) for i in range(3)] + [np.ones(200)], 1) @ np.linalg.inv(U[c]).T; x = p[:, 0] - org(CHAIN[c][0])[0]; return float(u[int(np.argmax(x >= gates.XR if CHAIN[c][2] == 'R' else x <= gates.XL))])
CROSS = [_exact(c, t) for c, t in enumerate(CROSS)]
def link(t): return int(np.searchsorted(CROSS, t, 'right'))
def foot(t): return np.interp(t, _t, _s)
WAITS = [EV['wait ' + a + b] for b in '1234' for a in 'AB']
def eye(t):
    """place, right, up, forward"""
    t = min(max(t, 0.), END); p = np.array([np.interp(t, _t, _p[:, i]) for i in range(6)]); c = link(t); v = np.interp(t, _t, _v); fl = c == 3; g = min(v / 1.2, 1.) * (not fl); s = foot(t); h0 = lambda f, a, u: np.sin(2 * np.pi * f * u + a); i = int(np.argmin([abs(t - x - 2.5) for x in WAITS])); cl = float(ease(np.clip((4.5 - abs(t - WAITS[i] - 2.5)) / 1.6, 0, 1))); h = lambda f, a: h0(f, a, t) * (1 - cl) + h0(f, a, t - WAITS[i]) * cl
    q = 0. if t < EV['open B2 0'] + 2 or t > EV['back A2'] - .5 and t < EV['open A2 9'] + 1 else 1.; q *= min(1., abs(t - (EV['open B2 0'] + 2)) / 2.) if t < 60 else 1.
    z = p[2] + g * .011 * np.cos(2 * np.pi * s / .72) + (.02 * h(.13, 0) if fl else 0); yaw, pt, ro = np.radians([p[3] + q * (.30 * h(.19, .4) + .16 * h(.43, 2.)) + g * .22 * np.sin(np.pi * s / .72), p[4] + q * (.22 * h(.23, 1.) + .12 * h(.51, .3)) + g * .16 * np.cos(2 * np.pi * s / .72 + .6), p[5] + q * .22 * h(.17, 2.6) + g * .16 * np.sin(np.pi * s / .72)])
    f = np.array((np.cos(pt) * np.cos(yaw), np.cos(pt) * np.sin(yaw), np.sin(pt))); r = np.array((np.sin(yaw), -np.cos(yaw), 0.)); up = np.cross(r, f); r, up = r * np.cos(ro) - up * np.sin(ro), up * np.cos(ro) + r * np.sin(ro); M = np.linalg.inv(U[c]); return (M @ np.array((*p[:2], z, 1.)))[:3], M[:3, :3] @ r, M[:3, :3] @ up, M[:3, :3] @ f
# ---- what the rooms do ---------------------------------------------------------
def span(t, a, d): return float(np.clip((t - a) / d, 0, 1))
def ramp(t, a, d): return ease(span(t, a, d))
TC, TA, TR = EV['coast'], EV['again'], 5.0                                     # the running room stops getting faster, starts again; gently enough that the water hardly rocks
_ti = np.arange(EV['in B2'] - 3, EV['in A2'] + 30, 1 / 240.); _a = A_RUN * (1 - ease((_ti - TC) / TR) + ease((_ti - TA) / TR))
def _swing():
    th, w, o = A30, 0., []
    for a in _a: g = np.hypot(G, a); w += (-(1.86 ** 2) * np.sin(th - np.arctan2(a, G)) * g / G - 2 * .22 * 1.86 * w) / 240.; th += w / 240.; o.append(th)
    return np.array(o)
_th = _swing(); _vrun = 4. + np.cumsum(_a) / 240. - np.interp(EV['open B2'], _ti, np.cumsum(_a) / 240.); _srun = np.cumsum(_vrun) / 240.
def tilt(c, t): return float(np.interp(t, _ti, _th)) if c == 'B2' and _ti[0] < t < _ti[-1] else (A30 if c[1] == '2' else 0.)
def clock(c, t):
    """each room lives in a time of its own, so that twins show the same moment while one waits"""
    if c == 'A2': return t if t < CROSS[1] - 2 else t - EV['back A2'] if t > CROSS[3] else t - EV['wait A2'] + 40.
    if c == 'B2': return t - EV['hook B2'] if t < CROSS[1] - 2 else t - EV['wait B2'] + 40.
    return t - EV[f'wait {c}'] + 40. if c[0] in 'AB' and len(c) == 2 else t
def door(c, t):
    """how far each leaf is open"""
    fan = lambda a, d=1.7: np.array([ramp(t, a + .28 * q, d) for q in (1, 0, .5, 1.5)])
    if c == 'A2':
        if t < CROSS[1] - 2: return fan(EV['open A2 0'])
        if t > CROSS[3]: return fan(EV['open A2 9'], 2.2) * (1 - fan(EV['shut'] - 1.6, 2.4))
        return fan(EV['open A2'], 2.0)
    if c == 'B2': return fan(EV['open B2 0']) if t < CROSS[1] - 2 else fan(EV['open B2'], 2.2)
    return ramp(t, EV[f'open {c}'], {'1': 2.2, '3': 1.9, '4': 3.6}[c[1]])
def way(c, t):
    """metres gone and speed of a room that moves"""
    if c == 'B2':
        if t < CROSS[1] - 2: q = t - EV['open B2 0']; return 8. * q + A_RUN * q * q / 2 + 300, 8. + A_RUN * q
        return float(np.interp(t, _ti, _srun)) + 400, float(np.interp(t, _ti, _vrun))
    if c == 'B1': q = t - EV['open B1']; q = max(q, -1.2); return 2.2 * q + A_LIFT * q * q / 2 + 200, max(2.2 + A_LIFT * q, .3)
    if c == 'B3': q = max(t - EV['open B3'], -.1); return 1. * q + G * q * q / 2 + 100, 1. + G * q
    return 0., 0.
ROW = {'B1': (5., 20.), 'B2': (9., 72.), 'B3': (5., 15.)}                          # how far apart the rooms outside are, and after how many metres they repeat
def smear(c, v):
    """length of the trace within one picture: a shutter first; when more than two rooms a second go by they run together as they do for the eye, so that nothing flickers; at last all of them become one"""
    if c not in ROW: return 0.
    p, r = ROW[c]; v = abs(v); return v / 24. * .62 + (.97 * p - v / 24. * .62) * float(ease((v / p - 1.7) / 1.9)) + (.8 * r - p) * float(ease((v / p - 4.5) / 6.))
VAL = {'A1': 5., 'B1': 5.75, 'A2': 5., 'B2': 5.77, 'A3': 0., 'B3': 0., 'A4': 9.2, 'B4': 8.}
          # A2 comes back on the turning wheel at the end: there it weighs as much as in B2
def shown(t):
    """rooms that can be seen now"""
    c = link(t); a = int(CHAIN[c][0][1]); o = {f'A{a}', f'B{a}'}; n = CHAIN[c + 1][0] if c + 1 < len(CHAIN) and t > CROSS[c] - 14 else None; b = CHAIN[c - 1][0] if c and t < CROSS[c - 1] + 5 else None
    for q in (n, b):
        if q: o |= {f'A{q[1]}', f'B{q[1]}'}
    return sorted(o)
def state(t):
    s = gates.State(t); c = link(t)
    for q in [q for q in (c + 1, c - 1, c) if 0 <= q < len(CHAIN) - 1]: a, _, e = CHAIN[q]; b, f, _ = CHAIN[q + 1]; s.link[a, e] = (b, f); s.link[b, f] = (a, e)
    if c == 0: s.link['C1', 'R'] = ('C2', 'R')
    for r in CELLS[:8]:
        s.clock[r] = clock(r, t); q = door(r, t); s.door[r] = float(np.mean(q)); g, v = way(r, t); m = smear(r, v); s.way[r] = (g - m / 2, g + m / 2); s.looks[r] = 1 if r not in ('B1', 'B2', 'B3') else 2 if m < .45 else 3 if m < 1.5 else 5 if m < 4 else 8
    s.way['A4'] = (0., 20.); s.looks['A4'] = 8; s.tint['A4'] = (.62, .85, 1.35)
    if t > CROSS[3]: s.out['A2'] = 'pods'; s.tint['A2'] = (.55, .75, .95)
    s.level.update(A4=1.7, B4=1.7, C4=1.5)
    th = tilt('B2', t); s.water['B2'] = fill(2, th, WATER2); s.unrest['B2'] = 1. + 2.2 * min(1., abs(np.interp(t + .5, _ti, _th) - np.interp(t - .5, _ti, _th)) / .14)
    return s
OM = np.sqrt(G * np.tan(A30) / worlds_R) if (worlds_R := stage.worlds.RW) else 0
def things_(t, st):
    o = []
    for r in shown(t): o += stage.seated(r, st, clock(r, t), tilt(r, t), 5. / np.cos(max(tilt(r, t), 0)) if r == 'B2' or (r == 'A2' and t > CROSS[3]) else VAL[r], door(r, t), .5 if r[1] == '3' else 0., .006 * np.sin(1.7 * clock(r, t)))
    if link(t) >= 4 and t > CROSS[4] - 14 and t > EV['open A2 9'] - .1 and np.max(door('A2', t)) > 0: o += stage.drum(-OM * (t - EV['open A2 9']))
    if EV['open A3'] - 1 < t < EV['in B4']: q = t - EV['open A3']; o.append(('case', stage.T(BASE['void'] + np.array((-1.5 + .13 * q, 6.4 + .02 * q, 2.7 - .035 * q))) @ stage.F(stage.turn((.3, .5, 1.), .6 + .16 * q)), None, 'void'))
    return o
def things(t): st = state(t); return things_(t, st)
def full(t): st = state(t); things_(t, st) if '3' in str(shown(t)) else None; return st.full()
def fov(t): return 74.
def run(t, cam=None):
    """way of the outside in the frame of the camera and length of its trace, for the last filter"""
    c = eye(t); a = CHAIN[link(t)][0][1]; r = {'1': 'B1', '2': 'B2', '3': 'B3', '4': 'A4'}[a]; q = np.max(door(r, t)); w = np.array(gates.WAY[gates.OUT[r]][:3], float); m = 20. if r == 'A4' else smear(r, way(r, t)[1]); return (*[float(w @ e) for e in c[1:]], float(m) if q > 0 else 0.)
_E = [(0, 1.), (EV['open A1'] + 1, 1.), (EV['open A1'] + 5, .86), (EV['in B1'] - 4, 1.), (CROSS[2] - 1, 1.), (CROSS[2] + 3, 1.18), (CROSS[3] - 1, 1.18), (CROSS[3] + 4, 1.95), (CROSS[4] - 1, 1.95), (CROSS[4] + 2.5, 1.), (END, 1.)]
def expo(t): return float(np.interp(t, *zip(*_E)))
if __name__ == '__main__':
    print('END', round(END, 1), 'doors', np.round(CROSS, 1)); print({a: round(b, 1) for a, b in EV.items()}); print('swing', round(np.degrees(_th.min()), 2), 'speed when the wall opens and at the end', _vrun[int((EV['open B2'] - _ti[0]) * 240)], _vrun[int((EV['in A2'] - _ti[0]) * 240)]); print('fastest walk', _v.max(), 'fastest turn', np.abs(np.gradient(_p[:, 3], 1 / 96.)).max())
