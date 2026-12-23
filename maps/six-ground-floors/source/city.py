"""city.py: the whole mall as one mesh in world metres. face frames, edges, corners, tracks, lift shaft. -> data/static.npz, data/spots.json"""
import sys, json, time, numpy as np
from kit import *; import parts as P_; from parts import *
H = 36.; FR = {1: (X, Y, Z), 2: (Z, Y, -X), 3: (-Z, Y, X), 4: (X, Z, -Y), 5: (X, -Z, Y), 6: (-X, Y, -Z)}
def frame(k): ex, ey, up = FR[k]; return aff(ex, ey, up, -up * H)
def wp(k, u, v, h=0.): ex, ey, up = FR[k]; return -up * H + ex * u + ey * v + up * h
CLOSE = {6: 60., 3: 120., 2: 180., 4: 240., 5: 300., 1: 360.}                                                         # seconds after the first announcement
TR = -5.4                                                                                                              # world z of the railway
RAIL = {2: ('u', TR), 4: ('v', TR), 3: ('u', -TR), 5: ('v', -TR)}
KIND = {1: 'clothes shoes records perfume lamps books toys photo gifts candy tv travel shoes perfume lamps clothes', 2: 'food pretzel ice noodles candy food noodles pretzel food ice candy noodles pretzel food ice noodles', 3: 'toys candy gifts ice toys books candy gifts toys ice gifts candy toys gifts ice toys', 4: 'travel perfume shoes books photo lamps clothes travel perfume gifts shoes tv travel candy books perfume', 5: 'clothes perfume shoes clothes lamps clothes perfume shoes clothes shoes perfume clothes lamps clothes shoes perfume', 6: 'tv records photo tv records candy tv noodles photo records tv pretzel records tv photo ice'}
PATHS = {1: [(-12, -.95), (-11, -4.6), (-6, -5.2), (0, -5.3), (6, -4.0), (13, -1.4), (24, -1.2), (24, 0)], 2: [(-24, -1.2), (-13, -1.4), (-8, -1.0), (-6.6, 3), (-6.4, 9)], 4: [(14, -3.9), (11, -1.5), (7.6, 0)], 5: [(7.6, 0), (5.2, .4), (3.6, 3.2), (1.4, 8), (1.2, 24)]}
PATH1B = [(1.2, -24), (1.0, -12), (-3.6, -6.3), (-9.5, -3.4), (-11.6, -4.3)]
def segd(p, a, b): p, a, b = map(lambda q: np.asarray(q, float), (p, a, b)); d = b - a; t = np.clip((p - a) @ d / max(d @ d, 1e-9), 0, 1); return np.linalg.norm(p - a - d * t)
def free(k, u, v, r):
    if k in RAIL: ax, c = RAIL[k]; w = u if ax == 'u' else v; 
    if k in RAIL and abs(w - c) < r + .75: return False
    for L in [PATHS.get(k, [])] + ([PATH1B] if k == 1 else []):
        if any(segd((u, v), a, b) < r + .75 for a, b in zip(L[:-1], L[1:])): return False
    if k == 1 and -20.2 - r < u < -11.4 + r and abs(v) < 2.2 + r: return False
    if k in (4, 5) and abs(u - 7.6) < 1.5 + r and abs(v) < 1.5 + r: return False
    if abs(u) > 21.6 and abs(v) < 4.3 + r or abs(v) > 21.6 and abs(u) < 4.3 + r: return False
    return True
def floors(m, k):
    mt = 'floor%d' % k; st = .3
    R = [(-24, -7, 24, 7), (-7, 7, 7, 21), (-7, -21, 7, -7), (-24, 21, 24, 24), (-24, -24, 24, -21), (21, 7, 24, 21), (-24, 7, -21, 21), (21, -21, 24, -7), (-24, -21, -21, -7)]
    if k == 1: R = R[1:] + [(-11.6, -7, 24, 7), (-24, -7, -19.5, 7), (-19.5, -7, -11.6, -1.9), (-19.5, 1.9, -11.6, 7)]
    for a, b, c, d in R: m.panel((a, b, 0), X * (c - a), Y * (d - b), mt, step=st, uv=(a, b, c, d))
    if k == 4:                                                                                                         # the flooded floor
        for a, b, c, d in R: m.panel((a, b, .16), X * (c - a), Y * (d - b), 'water', step=2.)
        for sx in (-1, 1):
            for a, b in ((-24, -4), (4, 24)): m.box((min(sx * 23.8, sx * 24), a, 0), (max(sx * 23.8, sx * 24), b, .22), 'mosaic', step=.6); m.box((a, min(sx * 23.8, sx * 24), 0), (b, max(sx * 23.8, sx * 24), .22), 'mosaic', step=.6)
        return
    bc = {1: (.95, .95, .95), 2: (1.0, 1.15, 1.0), 3: (.75, .5, .5), 5: (.9, 1.05, 1.05), 6: (.35, .28, .5)}[k]; z = .004  # inlays: a frame along the shops and a ring in the plaza
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            a, b = sorted((s1 * 6.9, s1 * 6.45)); c, d = sorted((s2 * 6.45, s2 * 21)); m.panel((a, c, z), X * (b - a), Y * (d - c), 'marble', bc, step=.6); c, d = sorted((s2 * 6.9, s2 * 21)); m.panel((c, a, z), X * (d - c), Y * (b - a), 'marble', bc, step=.6)
    if k != 5: ring(m, 4.55, 5.0, z, 'marble', 96, bc); ring(m, 5.06, 5.11, z, 'brass', 96)
def pit(m):
    """yellow basement below floor 1 with a moving stair up"""
    a, b, w, d = -19.5, -11.6, 1.9, -4.8; q = 'paper'
    m.panel((b, w, d), -X * (b - a), Z * -d, q, step=.4); m.panel((a, -w, d), X * (b - a), Z * -d, q, step=.4); m.panel((b, -w, d), Y * 2 * w, Z * -d, q, step=.4); m.panel((a, w, d + 2.6), -Y * 2 * w, Z * (-d - 2.6), q, step=.4)
    e = a - 9; m.panel((e, -w, d), X * (b - e), Y * 2 * w, 'shopfloor', c=(1.0, .9, .5), step=.4); m.panel((e, w, d + 2.6), X * (a - e), -Y * 2 * w, 'ceil', step=.4); m.panel((a, w, d), -X * (a - e), Z * 2.6, q, step=.4); m.panel((e, -w, d), X * (a - e), Z * 2.6, q, step=.4); m.panel((e, w, d), -Y * 2 * w, Z * 2.6, q, step=.4)
    for x in (-21., -24., -27.): m.box((x - .6, -.6, d + 2.56), (x + .6, .6, d + 2.595), 'yellowlit', drop='z+')
    for y in (-w + .02, w - .02): m.panel((a + .3, y, -.52) if y < 0 else (b - .3, y, -.52), X * (b - a - .6) * (1 if y < 0 else -1), Z * .06, 'yellowlit')
    rail(m, [(-12.4, -w - .12, 0), (a - .12, -w - .12, 0), (a - .12, w + .12, 0), (-12.4, w + .12, 0)]); m.box((a - .02, -w - .2, -.2), (b, -w, .006), 'brass', drop='z-'); m.box((a - .02, w, -.2), (b, w + .2, .006), 'brass', drop='z-')
    x0 = np.linspace(-18.9, -11.9, 40); z = np.interp(x0, [-18.9, -17.9, -17.2, -12.9, -12.2, -11.9], [d, d, d + .25, -.25, 0, 0]); e0 = .36 * np.sin(np.linspace(0, np.pi / 2, 10))[1:]; h0 = np.sqrt(np.maximum(.36 ** 2 - e0 ** 2, 0)) + 1e-4; q0 = np.linspace(0, np.pi, 15)
    xx = np.r_[(-18.9 - e0)[::-1], x0, -11.9 + e0]; zz = np.r_[np.full(9, d), z, np.zeros(9)]; hh = np.r_[h0[::-1], np.full(40, .36), h0]; xb = np.r_[-19.24, x0, -11.56]; zb = np.r_[d, z, 0.]
    HR = np.concatenate([np.c_[-18.9 - .385 * np.sin(q0), d + .595 - .385 * np.cos(q0)], np.c_[x0, z + .98][1:-1], np.c_[-11.9 + .385 * np.sin(q0), .595 + .385 * np.cos(q0)]])
    for y0 in (-.95, .95):
        for sg in (-1, 1):
            y = y0 + sg * .5675; strip(m, np.c_[xx, zz + .595 - hh], np.c_[xx, zz + .595 + hh], y, 'glass'); m.tube(np.c_[HR[:, 0], np.full(len(HR), y), HR[:, 1]], .034, 'rubber', 12); m.tube(np.c_[xb, np.full(len(xb), y), zb + .215], .036, 'brass', 8)
            for a_ in (.535, .60): strip(m, np.c_[xb, zb - .5], np.c_[xb, zb + .22], y0 + sg * a_, 'steel', two=True)
            for xe, ze, s_ in ((-19.24, d, -1), (-11.56, 0., 1)): m.quad([(xe, y - .0325 * s_, ze), (xe, y + .0325 * s_, ze), (xe, y + .0325 * s_, ze + .22), (xe, y - .0325 * s_, ze + .22)], 'steel')
        m.panel((-19.4, y0 - .52, d + .012), X * 1.2, Y * 1.04, 'steel'); m.panel((-12.5, y0 - .52, .012), X * 1.2, Y * 1.04, 'steel')
    m.panel((-17.9, -1.88, d - .02), X * 5.6 + Z * 4.6, Y * 3.76, 'dark')
def arms(m, k, spots):
    g = np.random.default_rng(100 + k); col = []
    def put(u, v, r, f): 
        if free(k, u, v, r) and all(np.hypot(u - a, v - b) > r + c + .25 for a, b, c in col): col.append((u, v, r)); f(); return True
    if k == 1: col += [(0, 0, 4.2), (11, 2.9, 2.2), (9.0, -3.55, .9)]
    if k == 2: col += [(-17.2, -2.95, .98)]; table(m, -17.2, -2.95, .45, .74, (.84, .80, .72), 4, 20, (.80, .30, .03), 5, seg=96); tray(m, -17.2, -2.78, .742, 12, np.random.default_rng(3)); tray(m, -17.32, -3.19, .742, 170, np.random.default_rng(8))
    if k == 3: col += [(0, 0, 4.5)]
    if k == 4: col += [(0, 0, 2.6)]
    if k == 5: col += [(0, 0, 3.2)]
    cp = {1: (6.0, 6.0), 2: (6.0, 6.0), 3: (-6.0, 6.0), 4: (6.0, 6.0), 5: (-6.0, -6.0), 6: (6.0, 6.0)}[k]; put(*cp, 1.0, lambda: clockpost(m, *cp, 0)); 
    if k not in (3,): c2 = (-cp[0], -cp[1]); put(*c2, 1.0, lambda: clockpost(m, *c2, 0))
    for i in range(4):
        R = rot(90 * i)[:2, :2]; at = lambda r, t: tuple(R @ np.array([r, t]))
        for sg in (-1, 1):
            for r, t in ((8.6, 5.6), (13.2, 5.6), (17.9, 5.6), (22.4, 9.5), (22.4, 15.5), (22.4, 5.4)): p = at(r, sg * t); put(*p, .6, lambda: planter(m, *p, .55, .75, int(g.integers(1e6)), g.uniform(2.6, 3.6) if k != 6 else 0))
            p = at(10.9, sg * 5.3); put(*p, .9, lambda: bench(m, *p, 90 * i + (0 if sg > 0 else 180)))
            p = at(15.6, sg * 5.2); put(*p, .9, lambda: bench(m, *p, 90 * i + (0 if sg > 0 else 180)))
            for r, t in ((12.0, 4.3), (20.2, 4.9), (7.4, 4.0)): p = at(r, sg * t); put(*p, .3, lambda: lamppost(m, *p))
        p = at(16.5, 2.2 if i % 2 else -2.4); kd = [['toys', 'candy'], ['food', 'candy'], ['toys', 'candy'], ['perfume', 'books'], ['perfume', 'lamps'], ['records', 'tv']][k - 1][i % 2]
        if k != 4: put(*p, 1.15, lambda: kiosk(m, *p, 90 * i, kd, k))
        M = rot(90 * i) @ mat(p=(20.4, 0, 0)); o = Mesh(); gate(o); m.add(o, M)
    return col, put, g
def face(k):
    t = time.time(); m = Mesh(); spots = []; floors(m, k); ks = KIND[k].split()
    for i, (bu, bv) in enumerate(((-14, -14), (14, -14), (14, 14), (-14, 14))):
        sp = []; kk = ks[4 * i:4 * i + 4]
        if k == 1 and i == 0: kk = ['shoes', 'records', 'clothes', 'perfume']
        b = block(k, k * 100 + i, kk, sp); 
        if k == 1 and i == 0:                                                                                           # the window of the story: all glass towards the moving stair
            b = block(k, k * 100 + i, kk, sp, fix={2: 1}); sp = [s for s in sp if not (s[0][0] > .2 and s[0][1] > 5.8 and s[0][0] < 6.8)]; sp += [(np.array([7 - x, 6.2, .30]), a, w) for x, a, w in ((1.1, 170, 'dress'), (2.5, 186, 'suit'), (4.0, 180, 'cam'), (5.5, 172, 'dress'))]
        m.add(b, mat(p=(bu, bv, 0))); spots += [((np.asarray(p) + (bu, bv, 0)).tolist(), float(a), w) for p, a, w in sp]
    col, put, g = arms(m, k, spots)
    if k == 1: fountain(m); infodesk(m, 11, 2.9); pit(m); board(m, 9.0, -3.55)
    if k == 2:
        for i in range(900):
            r = g.uniform(2, 19); a = g.uniform(0, 6.283); u, v = r * np.cos(a), r * np.sin(a)
            if abs(u) > 6.2 and abs(v) > 6.2 or max(abs(u), abs(v)) > 18.5 or min(abs(u), abs(v)) > 5.9: continue
            def f(): 
                table(m, u, v, .45, .74, (.84, .80, .72), 4, g.uniform(0, 90), [(.80, .30, .03), (.05, .36, .34), (.75, .10, .08)][g.integers(3)], int(g.integers(1e6)))
                for q in range(g.integers(0, 3)): b = g.uniform(0, 6.28); tray(m, u + .2 * np.cos(b + q * 3), v + .2 * np.sin(b + q * 3), .742, np.degrees(b), g)
            put(u, v, .98, f)
            if len(col) > 64: break
        for p, a in (((3.6, -10.5), 30), ((-3.4, 13.5), 200)): spots.append(([*p, 0.], a, 'pop'))
    if k == 3:
        m.lathe([(4.35, 0), (4.35, .10), (4.25, .14)], 'brass', 64); ring(m, 0, 4.25, .14, 'marble', 64, (.7, .4, .4), k=4); [globe(m, (4.3 * np.cos(a), 4.3 * np.sin(a), .22), .05, 'bulb') for a in np.linspace(0, 2 * np.pi, 37)[:-1]]
        for i in range(60): 
            r = g.uniform(7, 19); s1, s2 = g.choice([-1, 1], 2); t = g.uniform(1.0, 4.2) * s1; u, v = (r * s2, t) if g.random() < .5 else (t, r * s2)
            def f(): c = [(.8, .1, .08), (.95, .65, .05), (.06, .45, .5), (.8, .3, .5)][g.integers(4)]; m.lathe([(.20, 0), (.20, .05), (.05, .1), (.05, .7), (.16, .76), (.19, .80)], 'gloss', 18, (u, v, 0), c=c); globe(m, (u, v, 1.05), .24, 'glass'); m.lathe([(.18 * np.cos(q) + 1e-5, 1.0 + .16 * np.sin(q)) for q in np.linspace(-1.5, .4, 6)] + [(1e-5, 1.07)], 'paint', 14, (u, v, 0), c=c); m.lathe([(.17, 1.26), (.12, 1.34), (1e-5, 1.37)], 'gloss', 16, (u, v, 0), c=c)
            put(u, v, .35, f)
        for i in range(8): a = np.radians(45 * i + 10); u, v = 6.3 * np.cos(a), 6.3 * np.sin(a); free(3, u, v, .4) and spots.append(([u, v, 0.], float(np.degrees(a) + 90), 'bear'))
    if k == 4:
        m.lathe([(2.5, 0), (2.5, .42), (2.3, .46), (2.2, .42), (2.2, .05), (1e-4, .05)], 'mosaic', 48); 
        for i in range(26):
            r = g.uniform(6, 20); s1, s2 = g.choice([-1, 1], 2); t = g.uniform(1.4, 6.0) * s1; u, v = (r * s2, t) if g.random() < .5 else (t, r * s2); c = [(.9, .35, .1), (.9, .8, .2), (.85, .25, .45), (.92, .9, .86)][g.integers(4)]; a = np.linspace(0, 2 * np.pi, 33)[:-1]; put(u, v, .6, lambda: m.tube(np.c_[u + .38 * np.cos(a), v + .38 * np.sin(a), np.full(32, .20)], .11, 'plastic', 12, c=c, closed=True))
    if k == 5:
        m.lathe([(2.9, 0), (2.9, .22), (2.86, .26)], 'white', 64); ring(m, 0, 2.86, .26, 'floor1', 64, k=5); m.lathe([(2.92, .10), (2.92, .14)], 'globe', 64)
        for i, (r, n) in enumerate(((.0, 1), (1.15, 6), (2.25, 11))):
            for j in range(n): a = 2 * np.pi * j / n + i * .4; spots.append(([r * np.cos(a), r * np.sin(a), .26], float(90 + g.uniform(-4, 4)), ('dress', 'suit')[(i + j) % 2]))
        for i in range(26):
            r = g.uniform(8.5, 18.5); s1, s2 = g.choice([-1, 1], 2); t = g.uniform(1.2, 3.9) * s1; u, v = (r * s2, t) if g.random() < .5 else (t, r * s2); a = float(g.uniform(0, 360)); put(u, v, .5, lambda: (spots.append(([u, v, .10], float(np.degrees(np.arctan2(v, u - 7.6)) - 90 + 180), ('dress', 'suit')[i % 2])), m.lathe([(.36, 0), (.36, .08), (.34, .10), (1e-5, .10)], 'chrome', 24, (u, v, 0))))
    if k == 6:
        for i in range(4):
            R = rot(90 * i)
            for sg in (-1, 1):
                for r in np.arange(8.0, 19.6, .86):
                    p = R[:2, :2] @ np.array([r, sg * 3.2]); put(*p, .36, lambda: cabinet(m, *p, 90 * i + (0 if sg > 0 else 180), int(g.integers(1e6))))
                    p = R[:2, :2] @ np.array([r, sg * 2.3]); put(*p, .36, lambda: cabinet(m, *p, 90 * i + (180 if sg > 0 else 0), int(g.integers(1e6)))) if r < 13 else None
        ring(m, 0, 4.4, .006, 'marble', 64, (.25, .2, .4), k=6)
        for r, mt in ((4.4, 'neonviolet'), (3.4, 'neonpink'), (2.4, 'neonteal'), (1.4, 'neonblue')): a = np.linspace(0, 2 * np.pi, 65)[:-1]; m.tube(np.c_[r * np.cos(a), r * np.sin(a), np.full(64, .05)], .03, mt, 8, closed=True)
        for q in np.linspace(0, 2 * np.pi, 9)[:-1]: a = np.linspace(0, np.pi, 17); r = 4.7; m.tube(np.c_[r * np.cos(a) * np.cos(q), r * np.cos(a) * np.sin(q), .1 + 4.2 * np.sin(a)], .03, ('neonpink', 'neonviolet')[int(round(q / .785)) % 2], 8) if q < np.pi - .1 else None
    w = Mesh(); w.add(m, frame(k)); print('floor', k, w.tris, 'tris', len(spots), 'spots', round(time.time() - t, 1), 's', flush=True)
    return w, [(k, *s) for s in spots]
EDGES = [(a, b) for a, b in [(1, 2), (1, 3), (1, 4), (1, 5), (6, 2), (6, 3), (6, 4), (6, 5), (2, 4), (2, 5), (3, 4), (3, 5)]]
def edge_frame(a, b): ua, ub = FR[a][2], FR[b][2]; d = -ub; return aff(d, np.cross(ua, d), ua, -ua * H + d * 24)
def edges():
    m = Mesh()
    for a, b in EDGES:
        o = Mesh(); F = edge_frame(a, b); w = F[:3, 1]; seg = [(-24, -4), (4, 24)]
        if a in (2, 3) or b in (2, 3) and a not in (1, 6):
            y = TR * w[2]; seg = [(-24, -4), (4, y - 1.0), (y + 1.0, 24)] if y > 0 else [(-24, y - 1.0), (y + 1.0, -4), (4, 24)]; t = np.linspace(0, np.pi / 2, 25); A = np.c_[12 * np.sin(t), 12 - 12 * np.cos(t)]; C = np.c_[A.mean(1), A.mean(1)]
            for i in range(24): p, q = A[i], A[i + 1]; o.panel((p[0], y - 1.0, p[1]), (q[0] - p[0], 0, q[1] - p[1]), Y * 2.0, 'marble', c=(.8, .8, .8), step=.5)
            strip(o, A, np.c_[A[:, 0], np.maximum(A[:, 0], A[:, 1])], y + 1.0, 'marble', two=True); strip(o, A, np.c_[A[:, 0], np.maximum(A[:, 0], A[:, 1])], y - 1.0, 'marble', two=True)
            for s in (-.92, .92): o.tube(np.c_[A[:, 0] , np.full(25, y + s), A[:, 1] + .06], .02, NEON[b], 6)
        for y0, y1 in seg:
            if y1 - y0 > .05: stairs(o, y0, y1, a, b)
        escalators(o, a)
        for y in (-22.5, -17., -11.5, 11.5, 17., 22.5):
            L = edge_xz(1.02, lead=.4); o.tube(np.c_[L[:, 0], np.full(len(L), y), L[:, 1]], .03, 'brass', 8)
            for i in np.arange(.75, 12, 1.5): o.tube([(i, y, i + .1), (i - .38, y, i + .62)], .016, 'brass', 6, caps=False)
        f = a if CLOSE[a] < CLOSE[b] else b; m.add(o, F, face=f * 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): s = np.array([sx, sy, sz], float); n = -s / 3 ** .5; u = unit(-sz * Z - n * (n @ (-sz * Z))); m.add(corner(), aff(np.cross(u, n), u, n, s * 28.), face=0)
    print('edges', m.tris, flush=True); return m
def railway():
    """arc length table of the railway: positions, directions, up vectors. starts in the middle of floor 5 and goes 5 2 4 3"""
    P, U = [], []; c = [(24, -24), (24, 24), (-24, 24), (-24, -24)]; pts = []
    for i in range(4):
        a0 = -np.pi / 2 + i * np.pi / 2; q = np.array([np.cos(a0), np.sin(a0)]); d = np.array([-np.sin(a0), np.cos(a0)])
        for s in np.arange(-24 if i else 0, 24, .1): p = q * 36 + d * s; P.append((*p, TR)); U.append((*-q, 0))
        for t in np.linspace(0, np.pi / 2, 190)[:-1]: a = a0 + t; e = np.array([np.cos(a), np.sin(a)]); P.append((*(np.array(c[i]) + 12 * e), TR)); U.append((*-e, 0))
    for s in np.arange(-24, 0, .1): P.append((s, -36, TR)); U.append((0, 1, 0))
    return np.array(P, float), np.array(U, float)
def board(m, x, y):
    """the plan of the mall on two posts, facing -u"""
    for s in (-.62, .62): m.lathe([(.10, 0), (.10, .03), (.03, .05), (.03, 2.05), (.045, 2.08), (1e-5, 2.12)], 'brass', 14, (x, y + s, 0))
    m.bev((x - .035, y - .60, .95), (x + .035, y + .60, 1.95), 'brass', .02); sign2(m, 'plan', (x - .037, y + .55, 1.06), -Y * 1.10, Z * .69); sign2(m, 'info', (x - .037, y + .50, 1.77), -Y * 1.0, Z * .125); m.tube([(x - .09, y - .55, 2.0), (x - .09, y + .55, 2.0)], .018, 'bulb', 8)
def world_bits():
    m = Mesh(); g = np.random.default_rng(5)
    for r, w in ((.055, .9), (.10, .55), (.17, .30)): z = np.linspace(-34.6, -5.8, 60); m.tube(np.c_[.03 * np.sin(z * .7 + r * 30), .03 * np.cos(z * .6), z], r * np.interp(z, [-34.6, -20, -6.5, -5.8], [.7, .9, 1.5, 3.0]), 'jet', 10, c=(w, w, w), caps=False)
    for r, w in ((.22, .95), (.36, .7), (.52, .42)): y = np.linspace(5.8, 35.9, 60); m.tube(np.c_[.05 * np.sin(y * .5 + r * 9), y, .05 * np.cos(y * .4 + r * 5)], r * np.interp(y, [5.8, 7., 20, 33, 35.9], [2.4, 1.1, .9, 1.1, 1.9]), 'jet', 14, c=(w, w, w), caps=False)
    for r, w in ((1.0, .55), (1.6, .35), (2.1, .22)): a = np.linspace(0, 2 * np.pi, 33)[:-1]; m.tube(np.c_[r * np.cos(a), np.full(32, 35.70), r * np.sin(a)], .14, 'jet', 8, c=(w, w, w), closed=True)
    P, U = railway(); m.add(track(np.r_[P[::4], P[:1]], np.r_[U[::4], U[:1]]), face=0)
    for sx in (-1.12, 1.12):                                                                                            # the lift shaft
        for sz in (-1.12, 1.12): m.tube([(7.6 + sx, -36, sz), (7.6 + sx, 36, sz)], .035, 'brass', 8)
    for y in np.arange(-34, 34.1, 4.):
        c = [(7.6 + a * 1.12, y, b * 1.12) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; [m.tube([c[i], c[i + 1]], .022, 'brass', 6) for i in range(4)]
    for k in (4, 5):
        F = frame(k); o = Mesh()
        for y in (-1.3, 1.3): o.bev((6.35, y - .12, 0), (8.85, y + .12, 2.75), 'marble', .02, (1, 1, 1))
        for x, s in ((8.86, 1), (6.34, -1)): sign2(o, 'ground', (x + .02 * s, -1.4 * s, 2.86), Y * 2.8 * s, Z * .52); o.box((min(x, x - .1 * s), -1.45, 2.80), (max(x, x - .1 * s), 1.45, 3.42), 'brass')
        sign2(o, 'plan', (8.6, -1.425, 1.0), -X * .9, Z * .56); m.add(o, F, face=0)
    m.lathe([(.05, .52), (.05, .46), (.30, .40), (.34, .34)], 'brass', 20); m.lathe([(.34, -.34), (.30, -.40), (.05, -.46), (.05, -.52)], 'brass', 20)
    for a in np.linspace(0, 2 * np.pi, 9)[:-1]: t = np.linspace(-1.2, 1.2, 9); m.tube(np.c_[.42 * np.cos(t) * np.cos(a), .42 * np.cos(t) * np.sin(a), .37 * np.sin(t)], .010, 'brass', 6)
    m.lathe([(.27 * np.cos(q) + 1e-5, .27 * np.sin(q)) for q in np.linspace(-np.pi / 2, np.pi / 2, 13)], 'lamp', 24, hard=180); print('world', m.tris, flush=True); return m
def main():
    from multiprocessing import Pool
    with Pool(8) as p: R = [p.apply_async(face, (k,)) for k in range(1, 7)]; E = p.apply_async(edges); W = p.apply_async(world_bits); R = [r.get() for r in R]; E = E.get(); W = W.get()
    m = Mesh(); spots = []
    for k, (w, s) in enumerate(R, 1): m.add(w, face=k * 4); spots += s
    m.add(E); m.add(W); d = m.done(); c = d['v'][d['i']].mean(1); f = d['f'] // 4; q = np.zeros(len(f), 'i4')
    for k in range(1, 7): ex, ey, up = FR[k]; s = f == k; q[s] = (c[s] @ ex > 0) + 2 * (c[s] @ ey > 0)
    d['f'] = (f * 4 + q).astype('i4'); np.savez('data/static.npz', **d); json.dump(spots, open('data/spots.json', 'w')); print('total', len(d['i']), 'triangles', len(d['v']), 'corners', len(spots), 'spots')
if __name__ == '__main__': t = time.time(); main(); print(round(time.time() - t, 1), 's')
