"""things.py: everything that moves. load(S) puts the meshes on the card, at(S, t) lists what stands where"""
import json, os, numpy as np
from kit import *; from parts import step_edge, lane_steps, LANES, ring, sign2, globe
import models, story as St; from city import frame, edge_frame, EDGES, H, wp, FR
from mats import mid
NPH = 48; ONE = (1, 1, 1)
def _mids(a): u, i = np.unique(a, return_inverse=True); return np.array([mid(q) for q in u], 'i4')[i]
def asset(n):
    if n in ('loco', 'pop'): return getattr(models, n)().done()
    f = f'assets/m_{n}.npz'
    if os.path.exists(f): z = np.load(f); return dict(v=z['v'], n=z['n'], u=z['u'], c=z['c'], i=z['i'], m=np.array([mid(q) for q in z['m'].tolist()], 'i4') if len(z['m']) < 1 else _mids(z['m']), f=np.zeros(len(z['i']), 'i4'))
    f = f'assets/{n}.npz'
    if os.path.exists(f): z = np.load(f); k = len(z['v']); return dict(v=z['v'], n=z['n'], u=z['u'], c=np.ones((k, 3), 'f4'), i=z['i'], m=np.full(len(z['i']), mid('a_' + n), 'i4'), f=np.zeros(len(z['i']), 'i4'))
    m = Mesh(); c = dict(red=(.7, .05, .04), cam=(.18, .2, .1), dress=(.75, .5, .05), suit=(.35, .45, .75), koi=(.9, .3, .1), horse=(.85, .8, .7), loco=(.7, .06, .05), pop=(.8, .1, .1), bear=(.5, .3, .15))[n]                 # stand-in until the model is there
    if n in ('red', 'cam', 'dress', 'suit'): m.lathe([(.12, 0), (.14, .8), (.26, .9), (.24, 1.4), (.08, 1.5), (.11, 1.62), (.08, 1.76), (1e-4, 1.78)], 'paint', 16, c=c)
    elif n == 'koi': t = np.linspace(0, 1, 12); m.tube(np.c_[t - .5, 0 * t, .15 + 0 * t], .13 * np.sin(np.pi * t ** .7) + .01, 'paint', 12, c=c)
    else: m.bev(*dict(horse=((-.6, -.12, .2), (.6, .12, 1.1)), loco=((-1, -.45, .1), (1, .45, 1.3)), pop=((-.5, -.4, 0), (.5, .4, 1.9)), bear=((-.22, -.2, 0), (.22, .2, .6)))[n], 'paint', .06, c)
    return m.done()
def swim(d, ph, k=0.): v = d['v'].copy(); L = v[:, 0]; s = (L - L.min()) / (L.max() - L.min()); w = s if HEAD_LEFT else 1 - s; a = .11 * w ** 1.6; v[:, 1] = v[:, 1] + a * np.sin(2 * np.pi * (ph - w * .85)) + .02 * np.sin(2 * np.pi * ph); return {**d, 'v': v.astype('f4')}
HEAD_LEFT = True
def car():
    m = Mesh(); r = (.62, .035, .03); cr = (.86, .78, .60)
    m.bev((-.78, -.46, .16), (.78, .46, .24), 'gloss', .03, r)
    for sy in (-1, 1): m.bev((-.78, min(sy * .46, sy * .41), .22), (.78, max(sy * .46, sy * .41), .56), 'gloss', .02, r); m.tube([(-.78, sy * .435, .575), (.78, sy * .435, .575)], .022, 'brass', 8); m.bev((-.55, min(sy * .465, sy * .475), .28), (.55, max(sy * .465, sy * .475), .50), 'gloss', .004, cr)
    for x in (-.78, .73): m.bev((x, -.46, .22), (x + .05, .46, .72 if x < 0 else .60), 'gloss', .02, r)
    for i in range(2): m.bev((-.70, -.40 + i * .40, .24), (-.18, -.01 + i * .40, .42), 'leather', .05); m.bev((-.74, -.40 + i * .40, .40), (-.62, -.01 + i * .40, .84), 'leather', .05)
    for x in (-.5, .5):
        for sy in (-1, 1): m.lathe([(.15, -.03), (.16, -.02), (.16, .02), (.15, .03), (.05, .04), (1e-4, .05)], 'dark', 20, (x, sy * .36, .16), ax=(X, -Z * sy, Y * sy)); m.lathe([(.05, .042), (1e-4, .06)], 'brass', 10, (x, sy * .36, .16), ax=(X, -Z * sy, Y * sy))
    m.tube([(.42, -.30, .60), (.42, -.30, .78), (.42, .30, .78), (.42, .30, .60)], .018, 'brass', 8); m.tube([(.78, 0, .2), (1.02, 0, .2)], .025, 'dark', 6); return m
def cab():
    m = Mesh(); q = 1.04
    m.panel((-q, -q, .0), X * 2 * q, Y * 2 * q, 'floor1'); m.box((-q, -q, -.10), (q, q, -.005), 'brass'); m.box((-q, -q, 2.42), (q, q, 2.50), 'brass'); m.box((-.92, -.92, 2.405), (.92, .92, 2.419), 'dark', drop='z+'); [(m.disc((.46 * i, .46 * j, 2.402), .085, 'lit', 28, up=-1), m.lathe([(.088, 2.404), (.100, 2.392), (.112, 2.404)], 'brass', 28, (.46 * i, .46 * j, 0))) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]
    for sx in (-1, 1):
        for sy in (-1, 1): m.tube([(sx * q, sy * q, 0), (sx * q, sy * q, 2.42)], .035, 'brass', 10)
    for sy in (-1, 1): m.panel((-q * sy * -1, sy * q, .12), X * -2 * q * sy, Z * 2.26, 'glass'); m.tube([(-q, sy * (q - .06), .95), (q, sy * (q - .06), .95)], .022, 'brass', 8); m.box((-q, min(sy * q, sy * (q - .02)), 0), (q, max(sy * q, sy * (q - .02)), .12), 'brass')
    m.bev((-.50, -q + .01, .82), (-.10, -q + .045, 1.86), 'brass', .012); sign2(m, 'lift', (-.10 - .09, -q + .047, .92), X * -.22, Z * .56); m.panel((-.13, -q + .047, 1.55), X * -.34, Z * .10, 'clock', uv=(0, 0, 1, 1)); sign2(m, 'closing', (-.15, -q + .047, 1.68), X * -.30, Z * .075)
    return m
def door(): m = Mesh(); m.panel((0, -.50, .06), Y * 1.0, Z * 2.32, 'glass'); [m.box((-.012, y - .015, .02), (.012, y + .015, 2.42), 'brass') for y in (-.5, .5)]; m.box((-.012, -.5, .02), (.012, .5, .07), 'brass'); return m
def caro():
    m = Mesh(); m.lathe([(4.10, .15), (4.10, .32), (4.06, .36)], 'brass', 72); ring(m, 0, 4.06, .36, 'parquet', 72, (1.1, .9, .8), k=6); n = 16
    m.lathe([(1.1, .36), (1.1, .9), (1.02, 1.0), (1.02, 3.0), (1.25, 3.2), (1.25, 3.4)], 'gloss', 32, c=(.80, .68, .42))
    for i in range(8): a = i * np.pi / 4; c, s = np.cos(a), np.sin(a); M = aff((-s, c, 0), (-c, -s, 0), (0, 0, 1), (1.03 * c, 1.03 * s, 0)); o = Mesh(); o.panel((.30, 0, 1.15), X * -.60, Z * 1.6, 'chrome'); o.tube([(-.3, -.01, 1.15), (.3, -.01, 1.15), (.3, -.01, 2.75), (-.3, -.01, 2.75), (-.3, -.01, 1.15)], .02, 'brass', 6); m.add(o, M)
    for i in range(n):
        a, b = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n; p = lambda r, z, q: np.array([r * np.cos(q), r * np.sin(q), z]); c = (.62, .05, .05) if i % 2 else (.85, .78, .62); m.quad([p(1.7, 4.16, a), p(1.7, 4.16, b), p(.3, 4.85, b), p(.3, 4.85, a)], 'gloss', c, two=True) if 0 else [m.quad([p(1.7, 4.16, a), p(1.7, 4.16, b), p(.3, 4.85, b), p(.3, 4.85, a)][::e], 'gloss', c) for e in (1, -1)]; [m.quad([p(4.3, 3.5, a), p(4.3, 3.5, b), p(3.92, 3.60, b), p(3.92, 3.60, a)][::e], 'gloss', c) for e in (1, -1)]
        m.tube([p(4.3, 3.50, a), p(1.6, 4.20, a)], .035, 'brass', 6); [globe(m, p(r, 3.50 + (4.3 - r) * .26 + .05, a), .038, 'bulb') for r in (3.7, 3.1, 2.5, 1.9)]; m.quad([p(4.3, 3.12, a), p(4.3, 3.12, b), p(4.3, 3.5, b), p(4.3, 3.5, a)], 'gloss', (.85, .78, .62) if i % 2 else (.10, .34, .34)); m.quad([p(4.28, 3.12, b), p(4.28, 3.12, a), p(4.28, 3.5, a), p(4.28, 3.5, b)], 'gloss', (.85, .78, .62))
    for i in range(48): a = 2 * np.pi * i / 48; globe(m, (4.36 * np.cos(a), 4.36 * np.sin(a), 3.12), .05, 'bulb')
    for i in range(8): a = 2 * np.pi * i / 8; m.tube([(4.0 * np.cos(a), 4.0 * np.sin(a), .36), (4.0 * np.cos(a), 4.0 * np.sin(a), 3.56)], .035, 'brass', 8)
    m.lathe([(.3, 4.7), (.35, 4.9), (.12, 5.0), (.05, 5.5), (1e-4, 5.6)], 'brass', 20); return m
def pole(): m = Mesh(); m.tube([(0, 0, 0), (0, 0, 3.35)], .022, 'brass', 8); return m
def balloon(): m = Mesh(); t = np.linspace(-np.pi / 2, np.pi / 2, 13); m.lathe([(.17 * np.cos(q) * (1 + .10 * np.sin(q)) + 1e-5, .21 * np.sin(q)) for q in t], 'gloss', 20, hard=180); m.lathe([(.02, -.235), (.008, -.205)], 'gloss', 8); q = np.linspace(0, 1, 16); m.tube(np.c_[.03 * np.sin(q * 7), .03 * np.cos(q * 5) - .03, -.23 - .9 * q], .0025, 'plastic', 4, c=(3, 3, 3), caps=False); return m
def shutter(): m = Mesh(); m.panel((0, 0, -1), X * 1, Z * 1, 'grille', uv=(0, 0, 4., 1.8), two=True); m.box((0, -.03, -1.03), (1, .03, -1.0), 'steel'); return m
def pit_steps(ph):
    m = Mesh()
    for k in range(18): x = -18.9 + .4 * (k + ph); x < -12.0 and x > -19 and (m.panel((x, -.5, St.pit_h(x + .2)), X * .4, Y, 'step', uv=(0, 0, 1, 1)), m.panel((x, .5, St.pit_h(x + .2) - .42), -Y, Z * .42, 'step', uv=(0, 0, 1, 1))); 
    for a in range(len(m.u)):
        if a % 2 == 0: m.u[a] = np.array([(0., 0.), (0., 1.), (1., 0.), (1., 1.)])
    return m
def torch(): m = Mesh(); m.disc((0, 0, 0), .035, 'headlamp', 14); return m
def recled(): m = Mesh(); globe(m, (0, 0, 0), .011, 'rec'); return m
G = np.random.default_rng(12); NF = 15
FISH = [dict(r=G.uniform(2.3, 4.7), w=G.choice([-1, 1], p=[.3, .7]) * G.uniform(.16, .30), a=G.uniform(0, 6.28), inc=G.uniform(-1.2, 1.2), nod=G.uniform(0, 6.28), s=G.uniform(.95, 1.75), ph=G.uniform(0, 1), wob=G.uniform(.05, .16)) for _ in range(NF)]
BAL = [dict(d=unit(G.normal(size=3) * [1, 1, 1.0]), r=G.uniform(7.2, 10.5), c=[(.75, .04, .04), (.85, .55, .04), (.05, .35, .5), (.8, .75, .7), (.75, .2, .4)][i % 5], p=G.uniform(0, 6.28)) for i in range(34)]; BAL = [b for b in BAL if not (abs(b['d'][2] * b['r']) < 2.2 and b['d'][0] > .3) and abs(b['d'][0]) + abs(b['d'][1]) > .25 and abs(b['d'][0]) + abs(b['d'][2]) > .25][:22]
CLOTH = dict(dress=[(1, 1, 1), (.26, .72, 1.5), (1.12, 1.55, 2.7), (.34, .40, .50), (.48, .88, .95), (.42, .38, 1.35), (1.15, .92, .45)], suit=[(1, 1, 1), (2.3, 1.5, .72), (3.1, 2.5, 1.45), (.55, .55, .45), (1.1, 1.9, 1.15), (2.9, 2.2, .75)])
def tint(i, w): c = CLOTH.get(w); return (1, 1, 1) if c is None else c[(i * 7 + i // 3) % len(c)]
def flip(i, w): return mat(np.diag([-1., 1, 1])) if w in ('dress', 'suit') and (i * 5 // 2) % 2 else mat()
def load(S):
    for n in ('red', 'cam', 'dress', 'suit', 'horse', 'loco', 'pop', 'bear'): S.add(n, asset(n))
    k = asset('koi')
    for i in range(16): S.add(f'koi{i}', swim(k, i / 16))
    for i in range(NPH): S.add(f'st{i}', lane_steps(i / NPH)); S.add(f'ps{i}', pit_steps(i / NPH))
    for n, f in (('car', car), ('cab', cab), ('door', door), ('caro', caro), ('pole', pole), ('bal', balloon), ('shut', shutter), ('torch', torch), ('rec', recled)): S.add(n, f())
    sp = json.load(open('data/spots.json')); S.spots = []
    for f, p, a, w in sp:
        if f == 1 and w in ('dress', 'suit') and abs(p[0] + 9.5) < .3 and abs(p[1] + 7.8) < .3: S.spots.append((f, p, a, 'WIN')); continue
        S.spots.append((f, p, a, w))
    S.stat = [(w, frame(f) @ rot(a, p=p) @ flip(i, w), 0, 1., tint(i, w)) for i, (f, p, a, w) in enumerate(S.spots) if w in S.dyn and w != 'cam' and f != 5]; S.five = [(w, p, a, i) for i, (f, p, a, w) in enumerate(S.spots) if f == 5 and w in S.dyn]
    S.shut = []
    for f in range(1, 7):
        for bu, bv in ((-14, -14), (14, -14), (14, 14), (-14, 14)):
            for q in range(4):
                Rq = mat(p=(bu, bv, 0)) @ rot(90 * q) @ mat(p=(-7, -7, 0))
                for ax in (0, 1): M = frame(f) @ Rq @ (mat() if ax == 0 else mat(np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]), (0, 7, 0))) @ mat(p=(.25, -.14, 2.95)); S.shut.append((f, int(bu > 0) + 2 * int(bv > 0), M))
def facing(eye, f, p):
    """turn (degrees) that makes a figure at p on floor f look at the eye"""
    ex, ey, up = FR[f]; d = eye - wp(f, *p[:2]); return np.degrees(np.arctan2(d @ ey, d @ ex)) + 90
LANE = [(edge_frame(a, b) @ mat(p=(0, y, 0)), 1 if y < 0 else -1) for a, b in EDGES for y in LANES]; PL1 = [(frame(1) @ mat(p=(0, y, 0)), 1 if y < 0 else -1) for y in (-.95, .95)]
STOPPED = St.CLOSE[1]
def red_at(t):
    for a, b, k, q in St.RED:
        if a <= t < b: break
    else: return None
    if k == 'stand': f, u, v, a = q; return frame(f) @ rot(facing(St.cam(155.)[0], 1, (u, v)) if t > 146 else a, p=(u, v, 0))
    if k == 'ride12': p, f = St.red_ride12(t); M = frame(f); up = FR[f][2]; return aff(*_yaw(up, Y * -1.), p)
    if k == 'ride51': p, k_ = St.red_ride51(t); c, s = np.cos(np.pi / 2 * k_), np.sin(np.pi / 2 * k_); up = FR[5][2] * c + FR[1][2] * s; fw = -Z * c + Y * s; face = float(St.sm(327, 334, t)); s2 = -X; d = unit(fw * (1 - face) + s2 * face); return aff(*_yaw(up, d), p)
    if k == 'window': return frame(1) @ rot(186, p=(-9.5, -7.8, .30))
def _yaw(up, front): b = -unit(front - up * (front @ up)); return np.cross(b, up), b, up                                     # x, y, z axes of a figure whose front (-y) looks along front
def swimmers(t):
    o = []
    for f in FISH:
        def pos(q): a = f['a'] + f['w'] * q; r = f['r'] * (1 + .10 * np.sin(q * .23 + f['ph'] * 6)); p = np.array([r * np.cos(a), r * np.sin(a), 0]); c, s = np.cos(f['inc'] + .10 * np.sin(q * .11)), np.sin(f['inc'] + .10 * np.sin(q * .11)); p = np.array([p[0], p[1] * c, p[1] * s]); c, s = np.cos(f['nod']), np.sin(f['nod']); return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]]) + f['wob'] * np.array([0, 0, np.sin(q * .7 + f['a'])])
        p, d = pos(t), pos(t + .05) - pos(t - .05); d = unit(d); up = unit(np.array([0, 0, 1.]) * .3 - unit(p) * .0 + np.cross(np.cross(d, Z), d)); y = np.cross(up, -d if HEAD_LEFT else d); ph = int((t * (.55 + abs(f['w']) * 1.6) / f['s'] ** .4 + f['ph']) * 16) % 16; s = f['s']; M = aff(-d * s if HEAD_LEFT else d * s, unit(y) * s, up * s, p - up * .16 * s); o.append((f'koi{ph}', M, 1, 0.))
    return o
def at(S, t, eye=None):
    eye = St.cam(t)[0] if eye is None else eye; I = list(S.stat); L = St.levels(t); run = min(t, STOPPED) if t < St.OPEN else STOPPED + (t - St.OPEN); win = t > St.BLACK[1] - 1.
    turned = 313.2 < t < St.BLACK[1]
    for w, p, a, i in S.five: I.append((w, frame(5) @ rot(facing(St.cam(318.)[0], 5, p) if turned and abs(p[0]) < 12 and abs(p[1]) < 12 else a, p=p) @ flip(i, w), 0, 1., tint(i, w)))
    ph = (run * St.SPD) % 1.; d = eye
    for M, s in LANE: k = int(((ph if s > 0 else 1 - ph) % 1) * NPH) % NPH; I.append((f'st{k}', M, 0, 0.))
    p0 = ((-16.05 + run * 4.15 / 8.6 + 18.9) / .4 - .5) % 1.
    for M, s in PL1: k = int(((p0 if s > 0 else 1 - p0) % 1) * NPH) % NPH; I.append((f'ps{k}', M, 0, 0.))
    s0 = float(St.train_s(run)) if t < St.OPEN else float(St.train_s(150.)) + 2 * (t - St.OPEN)
    for j, off in enumerate((0, 2.35, 4.35, 6.35)):
        P, U = St.rail_at(np.array([s0 - off - .25, s0 - off + .25, s0 - off])); T_ = unit(P[1] - P[0]); up = unit(U[2]); y = np.cross(up, T_); M = aff(T_, y, up, P[2] + up * .05)
        if j == 0: I.append(('loco', M @ LOCO, 0, 1.)); I.append(('torch', M @ aff(-Y, Z, X, (1.02, 0, .62)), 2, 1.)) if t < STOPPED or t > St.OPEN else None
        else: I.append(('car', M, 0, 0.))
    C = St.cab_frame(t); I.append(('cab', C, 0, 1. if t < STOPPED or t > St.OPEN + 3 else 0.))
    near4 = St.sm(228, 230, t) * (1 - St.sm(242.6, 244.8, t)); near5 = St.sm(287.4, 289.6, t) * (1 - St.sm(300, 302, t))
    for x, o in ((1.04, near4), (-1.04, near5)):
        for sy in (-1, 1): I.append(('door', C @ mat(p=(x, sy * (.50 + .52 * float(o)), 0)), 0, 1.))
    a3 = St.CLOSE[3]; q = np.clip((t - (a3 - 4)) / 12., 0, 1); ang = .38 * (min(t, a3 - 4) + 12. * (q - q * q / 2)) if t < St.OPEN else .38 * (t - St.OPEN); l3 = float(L[12:16].mean()); F3 = frame(3); I.append(('caro', F3 @ rot(np.degrees(ang)), 0, l3))
    for i in range(18): r = (3.35, 2.15)[i % 3 == 2]; a = ang + 2 * np.pi * i / 18; z = .62 + .16 * np.sin(ang * 5 + i * 2.1); M = F3 @ aff((-np.sin(a), np.cos(a), 0), (-np.cos(a), -np.sin(a), 0), (0, 0, 1), (r * np.cos(a), r * np.sin(a), 0)); I.append(('pole', M @ mat(p=(0, 0, .36)), 0, 0.)); I.append(('horse', M @ mat(p=(0, 0, z)) @ HORSE, 0, 0.))
    I += swimmers(t)
    for b in BAL: p = b['d'] * (b['r'] + .25 * np.sin(t * .31 + b['p'])) + .2 * np.array([np.sin(t * .23 + b['p']), np.cos(t * .19 + b['p'] * 2), np.sin(t * .17)]); u = unit(-p); I.append(('bal', aff(*_yaw(u, np.cross(u, Z) + 1e-3), p), 0, 0., b['c']))
    M = red_at(t); M is not None and I.append(('red', M, 0, 0.))
    if t < 77 or 100 < t < St.CLOSE[1] - 26: I.append(('suit', frame(1) @ rot(186, p=(-9.5, -7.8, .30)), 0, 0.))
    if t < 60: W = frame(1) @ rot(180, p=(-11.0, -7.80, .30)); I.append(('cam', W, 0, 0.)); I.append(('rec', W @ mat(p=CAMREC), 2, 1. if (t % 1.) < .55 else .06))
    if win: W = frame(1) @ rot(180, p=(-11.0, -7.80, .30)); I.append(('cam', W, 4, 0.)); I.append(('rec', W @ mat(p=CAMREC), 4 | 2, 1. if (t % 1.) < .55 else .06))
    if t > 394.5: u = -18.4 + (t - 394.5) * 4.15 / 8.6 * 1.0; u = min(u, -12.0); q = float(np.clip((t - 404.) / 2.4, 0, 1)); q = q * q * (3 - 2 * q); W = frame(1) @ rot(90 - 98 * q, p=(u, -.95, float(St.pit_h(u)))); I.append(('cam', W, 0, 0.)); I.append(('rec', W @ mat(p=CAMREC), 2, 1. if (t % 1.) < .55 else .06))
    for f, q, M in S.shut:
        o, b = St.off_at(f, q), St.on_at(f, q); s = float(St.sm(o + .1, o + 2.4, t) * (1 - St.sm(b, b + 2.2, t)))
        if f == 1 and q == 0: s = 0.
        if s > .01: I.append(('shut', M @ mat(k=(6.6, 1, 2.93 * s)), 2, 0.))
    s = float(St.sm(300, 304, t) * (1 - St.sm(St.OPEN + 3.5, St.OPEN + 6.5, t)))
    if s > .01: I.append(('shut', frame(1) @ aff(Y * 3.8, Z, -X * -8.0 * s, (-19.55 + 8.0 * s, -1.9, -.03)), 2, 0.))
    return I
LOCO = mat(); HORSE = mat(); CAMREC = (-.028, -.331, 1.681)
def still(S, t=20.): return at(S, t)
