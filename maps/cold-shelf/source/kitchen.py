"""the yellow kitchen around the refrigerator, at 150 to one"""
from kit import *; from dim import *; import town, cold
def rr(hx, hz, r, n=12):
    """a rounded rectangle, closed"""
    p = []
    for (cx, cz), a0 in (((hx - r, hz - r), 0), ((-hx + r, hz - r), 90), ((-hx + r, -hz + r), 180), ((hx - r, -hz + r), 270)): a = np.radians(a0 + np.linspace(0, 90, n)); p.append(np.stack([cx + r * np.cos(a), cz + r * np.sin(a)], 1))
    q = np.vstack(p); q = np.vstack([q, q[:1]]); o = [q[0]]; [o.extend(np.linspace(a, b, max(int(np.linalg.norm(b - a) / 2.), 1) + 1)[1:]) for a, b in zip(q[:-1], q[1:])]; return np.array(o)
def even(q, n=420): L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, 1, n), L / L[-1], q[:, k]) for k in (0, 1)], 1)
def body():
    b = rbox((-54, -8, -108), (54, 95, 107), 'enamel', 10., 2.5, 8); P = b['P']; f = b['F']; c = P[f].mean(1); n = b['N'][f].mean(1); b['F'] = f[~((c[:, 1] < -6.5) & (abs(c[:, 0]) < 43.6) & (abs(c[:, 2]) < 95.6) & (n[:, 1] < -.5))]; o = [b]
    i, e = even(rr(43., 95., 7.)), even(rr(49.5, 102.5, 9.)); t = np.linspace(0, 1, 5)[None, :, None]; q = i[:, None] * (1 - t) + e[:, None] * t; o.append(surf(np.stack([q[..., 0], np.full(q.shape[:2], -8.1) - .35 * np.sin(np.pi * t[..., 0]), q[..., 1]], -1), 'liner'))
    y = np.linspace(-8.1, .5, 4); o.append(surf(np.stack([np.repeat(i[:, None, 0], 4, 1), np.repeat(y[None], len(i), 0), np.repeat(i[:, None, 1], 4, 1)], -1), 'liner', flip=True)); g = rr(47.2, 100., 8.); o.append(tube(np.stack([g[:, 0], np.full(len(g), -9.), g[:, 1]], 1), 1.15, 'rubber', 10, caps=False))
    o.append(rbox((-50, 4, -117), (50, 60, -107), 'black', 1., 4.)); o += [turn(lathe([(.01, 0), (3.2, 0), (3.2, 2), (1.4, 3), (1.4, 10)], 'black', 20), (x, y_, FLOOR)) for x in (-46, 46) for y_ in (6, 84)]
    for z in (88, -90): o.append(rbox((-57.2, -15, z - 5), (-50, -6, z + 5), 'chrome', 1.4, 2.)); o.append(turn(lathe([(.01, -6.2), (1.5, -6.2), (1.7, -5.8), (1.7, 5.8), (1.5, 6.2), (.01, 6.2)], 'chrome', 24), (-55.5, -12.5, z)))
    return join(o)
def door():
    """closed position. it swings about the hinge (-50, -9)"""
    o = []; b = rbox((-54, -24, -108), (54, -10.2, 107), 'enamel', 7., 2.5, 8); P = b['P'].astype(float); bow = 2.4 * np.cos(P[:, 0] / 54 * 1.45) * np.cos(P[:, 2] / 108 * 1.3); P[:, 1] -= bow * ss(-P[:, 1], 14, 20); b['P'] = P.astype(np.float32); b['N'] = facen(P, b['F']).astype(np.float32); o.append(b)
    h = bend([(44, -25, 8), (44, -31.5, 12), (45, -32.6, 34), (44, -31.5, 56), (44, -25, 60)], 14, 5.); o.append(tube(h, 1.75, 'chrome', 22)); o += [turn(lathe([(.01, 0), (3.4, 0), (3.5, .5), (3.1, 1.3), (1.9, 1.8)][::-1], 'chrome', 30), (44, -24.6, z), 0, np.pi / 2) for z in (8, 60)]
    o.append(rbox((-30, -27.6, 76), (2, -25.4, 78), 'chrome', .5, 1.5)); o.append(word('Nordlys', (-28, -27.4, 79.4), 8.5)); o.append(rbox((-54.2, -26.1, 64), (54.2, -24.6, 65.2), 'chrome', .5, 2.)); o.append(rbox((-44, -10.6, -97), (44, -6.2, 97), 'liner', 2., 2.2, 4))
    for z in (-82, -38, 2, 40, 72): o.append(rbox((-41, -7, z - 1.4), (41, 6.5, z), 'liner', .6, 2.)); o.append(tube(bend([(-41, -6, z + 5.5), (-41, 6, z + 5.5), (41, 6, z + 5.5), (41, -6, z + 5.5)], 6, 2.), .55, 'chrome', 12)); o.append(rbox((-41, 5.4, z), (41, 6.2, z + 3.4), 'glassy', .3, 2., c=(.8, .9, .95, .6)))
    def B(x, z, r, h, c, cap): o.extend([turn(lathe([(.01, 0), (r, 0), (r, h * .55), (r * .85, h * .66), (r * .36, h * .82), (r * .34, h * .95)], 'glassy', 40, c, step=1.2), (x, -.4, z)), turn(lathe([(r * .42, h * .93), (r * .42, h), (.01, h)], cap, 24), (x, -.4, z))])
    for x, r, h, c, cap in ((-32, 4.6, 34, (.16, .34, .10, .7), 'brass'), (-20, 4.9, 37, (.75, .08, .03, .2), 'porcelain'), (-8, 4.2, 30, (.55, .30, .06, .6), 'red'), (5, 5., 35, (.82, .78, .62, .3), 'brass'), (30, 4.4, 31, (.30, .12, .04, .5), 'black')): B(x, -82, r, h, c, cap)
    for x, r, h, c, cap in ((-30, 4., 22, (.80, .62, .10, .4), 'red'), (-12, 3.6, 18, (.35, .05, .05, .3), 'brass'), (14, 4.4, 24, (.10, .22, .12, .6), 'brass'), (29, 3.8, 19, (.85, .80, .70, .2), 'steel')): B(x, -38, r, h, c, cap)
    for k, x in enumerate(np.arange(-34, 35, 8.5)): o.append(turn(lathe(cold.egg(), 'plaster', 40, (.93, .82, .70, .3) if k % 3 else (.75, .52, .38, .3), crease=90), (x, -.2, 40.4)))
    for x, r, h, c, cap, a in DJ: o.append(turn(lathe([(.01, 0), (r - .3, 0), (r, .4), (r, h * .74), (r * .93, h * .80), (r * .82, h * .84), (r * .82, h * .86)], 'glassy', 64, c, step=.8), (x, -.4, 2))); o.append(turn(lathe([(r * .80, h * .84), (r * .90, h * .84), (r * .90, h * .855), (r * .875, h * .86), (r * .875, h * .97), (r * .84, h), (r * .70, h), (r * .68, h - .12), (.01, h - .12)], cap, 120, (.9, .9, .9, 0), crease=40, step=.3, wob=lambda t, r=r: 1 + .012 * np.cos(t * 36)), (x, -.4, 2)))
    for x, a in DC: r, h = 4.3, 12.8; o.append(turn(lathe([(.01, .17), (r * .9, .17), (r, 0), (r * 1.02, .25), (r * .99, .5), (r * .99, h - .5), (r * 1.02, h - .25), (r, h), (r * .92, h - .2), (r * .9, h - .45), (r * .63, h - .42), (r * .62, h - .5), (.01, h - .45)], 'steel', 80, crease=50, step=.6), (x, -.6, 2)))
    return join(o)
DJ = ((-33, 4.1, 13.5, (.60, .05, .04, .5), 'red', .5), (-22.5, 4.1, 13.5, (.62, .06, .05, .5), 'steel', -.4), (35, 3.9, 14.5, (.42, .50, .10, .6), 'brass', .2)); DC = ((4, .5), (14.5, 2.6))                     # jars and tins in the door
def door_prints(): f = lambda m, x, a: turn(m, (x, -.5, 2), a + np.pi); return dict(label_jam=[f(cold.wrap(r, h * .16, h * .62, 0), x, a) for x, r, h, _, _, a in DJ[:2]], label_pickle=f(cold.wrap(DJ[2][1], DJ[2][2] * .18, DJ[2][2] * .64, 0), DJ[2][0], DJ[2][5]), label_can=[f(cold.wrap(4.29, .8, 12., 0, -np.pi, np.pi), x, a) for x, a in DC])
def word(s, o, size, m='chrome', depth=.9):
    """raised metal script"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; import trimesh, shapely.geometry as sg
    pol = None
    for p in TextPath((0, 0), s, size=size, prop=FontProperties(fname='C:/Windows/Fonts/segoescb.ttf')).to_polygons():
        if len(p) > 3: q = sg.Polygon(p).buffer(0); pol = q if pol is None else pol.symmetric_difference(q)
    M = []
    for q in (pol.geoms if hasattr(pol, 'geoms') else [pol]): t = trimesh.creation.extrude_polygon(q, depth); v = t.vertices[t.faces].reshape(-1, 3); n = np.repeat(t.face_normals, 3, 0); M.append(make(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) + np.asarray(o), np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1), np.arange(len(v)).reshape(-1, 3), m))
    return join(M)
def wall(o, a, b, m, n, st=3., c=(1, 1, 1, 0)):
    o, a, b, n = (np.asarray(q, float) for q in (o, a, b, n)); nu, nv = (max(int(np.linalg.norm(q) / st), 1) + 1 for q in (a, b)); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = o + u[..., None] * a + v[..., None] * b; return make(P, np.broadcast_to(n, P.shape), quads(nu, nv, np.cross(a, b) @ n < 0), m, np.stack([u * np.linalg.norm(a), v * np.linalg.norm(b)], -1), c)
KNOB = [(1.3, 0), (.9, 1.2), (1.6, 2.), (2.1, 3.4), (1.5, 4.3), (.01, 4.4)]
def room():
    o = []; X0, X1, Y0, Y1, Z0, Z1 = ROOM['x0'], ROOM['x1'], ROOM['y0'], WALL, FLOOR, CEIL; H = Z1 - Z0; dw, dh = 78., 310.; W_ = lambda *a, **k: o.append(wall(*a, **k)); B = lambda lo, hi, m='cabinet', r=.8, st=3., **k: o.append(rbox(lo, hi, m, r, st, 3, **k))
    W_((X0, Y0, Z0), (X1 - X0, 0, 0), (0, Y1 - Y0, 0), 'lino', (0, 0, 1), 2.4); W_((X0, Y0, Z1), (X1 - X0, 0, 0), (0, Y1 - Y0, 0), 'plaster', (0, 0, -1), 5.)
    wx = (150., 292., 62., 186.); P_ = 'wallpaper'; W_((X0, Y1, Z0), (wx[0] - X0, 0, 0), (0, 0, H), P_, (0, -1, 0)); W_((wx[1], Y1, Z0), (X1 - wx[1], 0, 0), (0, 0, H), P_, (0, -1, 0)); W_((wx[0], Y1, Z0), (wx[1] - wx[0], 0, 0), (0, 0, wx[2] - Z0), P_, (0, -1, 0)); W_((wx[0], Y1, wx[3]), (wx[1] - wx[0], 0, 0), (0, 0, Z1 - wx[3]), P_, (0, -1, 0))
    W_((X0, Y0, Z0), (0, Y1 - Y0, 0), (0, 0, H), P_, (1, 0, 0)); W_((X1, Y0, Z0), (0, Y1 - Y0, 0), (0, 0, H), P_, (-1, 0, 0)); W_((X0, Y0, Z0), (-dw - X0, 0, 0), (0, 0, H), P_, (0, 1, 0)); W_((dw, Y0, Z0), (X1 - dw, 0, 0), (0, 0, H), P_, (0, 1, 0)); W_((-dw, Y0, Z0 + dh), (2 * dw, 0, 0), (0, 0, H - dh), P_, (0, 1, 0))
    for a in ((X0, Y1 - 2.4, -54.5, Y1), (54.5, Y1 - 2.4, 62, Y1), (X0, Y0, X0 + 2.4, Y1), (X1 - 2.4, Y0, X1, 8), (X0, Y0, -dw - 12, Y0 + 2.4), (dw + 12, Y0, X1, Y0 + 2.4)): B((a[0], a[1], Z0), (a[2], a[3], Z0 + 17))
    for s in (-1, 1): B((s * dw - (12 if s < 0 else 0), Y0 - 18, Z0), (s * dw + (12 if s > 0 else 0), Y0 + 3.2, Z0 + dh + 12))
    B((-dw - 12, Y0 - 18, Z0 + dh), (dw + 12, Y0 + 3.2, Z0 + dh + 12))
    for a, b in (((X0, Y1 - 5, Z1 - 7), (X1, Y1, Z1)), ((X0, Y0, Z1 - 7), (X0 + 5, Y1, Z1)), ((X1 - 5, Y0, Z1 - 7), (X1, Y1, Z1))): B(a, b, 'plaster', 2.)
    # window, night behind it
    for a, b in (((wx[0] - 9, Y1 - 3, wx[2] - 9), (wx[1] + 9, Y1 + 2, wx[2])), ((wx[0] - 9, Y1 - 3, wx[3]), (wx[1] + 9, Y1 + 2, wx[3] + 9)), ((wx[0] - 9, Y1 - 3, wx[2]), (wx[0], Y1 + 2, wx[3])), ((wx[1], Y1 - 3, wx[2]), (wx[1] + 9, Y1 + 2, wx[3])), ((219, Y1 + 1, wx[2]), (223, Y1 + 5, wx[3])), ((wx[0], Y1 + 1, 122), (wx[1], Y1 + 5, 126)), ((wx[0] - 12, Y1 - 12, wx[2] - 12), (wx[1] + 12, Y1 + 2, wx[2] - 8))): B(a, b)
    for s, a, b in ((-1, wx[0] - 6, wx[0] + 34), (1, wx[1] - 34, wx[1] + 6)):
        u, v = np.meshgrid(np.linspace(0, 1, 120), np.linspace(0, 1, 40), indexing='ij'); f = 2.4 * np.sin(u * 46 + 2 * fbm(np.stack([u * 5, v * 2, u * 0 + s], -1), 2)) * (.4 + .6 * v); q = surf(np.stack([a + (b - a) * u, Y1 - 8 + f, wx[3] + 8 - v * 126], -1), 'cloth', (.72, .60, .40, .3)); o += [q, {**q, 'N': -q['N'], 'F': q['F'][:, ::-1]}]
    o.append(tube([(wx[0] - 14, Y1 - 8, wx[3] + 9), (wx[0] + 60, Y1 - 8, wx[3] + 9), (wx[1] + 14, Y1 - 8, wx[3] + 9)], .9, 'brass', 12))
    # counter, sink, tap
    c = COUNTER; B((c['x0'], c['y0'] + 3, Z0 + 14), (c['x1'], c['y1'], c['z'] - 34)); B((c['x0'], c['y0'] + 3, c['z'] - 34), (c['x1'], c['y0'] + 8, c['z'] - 5)); B((c['x0'], c['y0'] + 9, Z0), (c['x1'], c['y1'], Z0 + 14), 'black'); n = 5; w = (c['x1'] - c['x0']) / n
    for i in range(n):
        a = c['x0'] + i * w; B((a + 2, c['y0'] + .6, Z0 + 18), (a + w - 2, c['y0'] + 3.6, c['z'] - 32), r=1.2); B((a + 7, c['y0'] - .2, Z0 + 24), (a + w - 7, c['y0'] + 1.2, c['z'] - 38), r=.9); B((a + 2, c['y0'] + .6, c['z'] - 29), (a + w - 2, c['y0'] + 3.6, c['z'] - 8), r=1.2)
        for z in (c['z'] - 18, c['z'] - 46): o.append(turn(lathe(KNOB, 'brass', 24), (a + w / 2 if z > c['z'] - 30 else a + (8 if i % 2 else w - 8), c['y0'] + .6, z), 0, np.pi / 2))
    sx = (168., 232., 24., 78.); top = c['z']; stone = dict(c=(.80, .77, .68, .4))
    for a, b in (((c['x0'] - 2, c['y0'] - 2, top - 5), (sx[0], c['y1'], top)), ((sx[1], c['y0'] - 2, top - 5), (c['x1'], c['y1'], top)), ((sx[0], c['y0'] - 2, top - 5), (sx[1], sx[2], top)), ((sx[0], sx[3], top - 5), (sx[1], c['y1'], top))): B(a, b, 'porcelain', 1.2, 2.5, **stone)
    for a, u, v, k in (((sx[0], sx[2], top - 1.4), (0, sx[3] - sx[2], 0), (0, 0, -28), (1, 0, 0)), ((sx[1], sx[2], top - 1.4), (0, sx[3] - sx[2], 0), (0, 0, -28), (-1, 0, 0)), ((sx[0], sx[2], top - 1.4), (sx[1] - sx[0], 0, 0), (0, 0, -28), (0, 1, 0)), ((sx[0], sx[3], top - 1.4), (sx[1] - sx[0], 0, 0), (0, 0, -28), (0, -1, 0)), ((sx[0], sx[2], top - 29.4), (sx[1] - sx[0], 0, 0), (0, sx[3] - sx[2], 0), (0, 0, 1))): W_(a, u, v, 'porcelain', k, 2.5)
    o.append(turn(lathe([(3.6, 0), (3.4, .5), (2.4, .4), (2.2, -.3), (.01, -.4)], 'chrome', 30), (200, 48, top - 29.2))); o.append(tap()); W_((c['x0'], Y1 - .8, 18.), (c['x1'] - c['x0'], 0, 0), (0, 0, 33), 'porcelain', (0, -1, 0), 3., c=(.78, .82, .70, .55))
    # wall cabinets
    for a, b in ((62, 138), (302, 340)):
        B((a, Y1 - 48, 96), (b, Y1, 206)); k = 2 if b - a > 50 else 1; w = (b - a) / k
        for i in range(k): B((a + i * w + 1.6, Y1 - 50.6, 98), (a + (i + 1) * w - 1.6, Y1 - 47.6, 204), r=1.2); B((a + i * w + 7, Y1 - 51.5, 105), (a + (i + 1) * w - 7, Y1 - 50, 197), r=.9); o.append(turn(lathe(KNOB, 'brass', 24), (a + (i + (.86 if i % 2 == 0 else .14)) * w, Y1 - 50.6, 108), 0, np.pi / 2))
    # cooker and kettle
    X = -206; B((X, 12, Z0 + 8), (X + 88, Y1 - 2, 17), 'enamel', 3., 3.); B((X + 5, 10, Z0 + 14), (X + 83, 14, Z0 + 96), 'enamel', 2.5); B((X + 18, 8.6, Z0 + 44), (X + 70, 11, Z0 + 80), 'black', 2.); o.append(tube(bend([(X + 14, 11, Z0 + 89), (X + 14, 5.5, Z0 + 89), (X + 74, 5.5, Z0 + 89), (X + 74, 11, Z0 + 89)], 8, 3.), 1.2, 'chrome', 16)); B((X, Y1 - 8, 17), (X + 88, Y1 - 2, 44), 'enamel', 2.5)
    o += [turn(lathe([(3.6, 0), (3.6, 1.), (3.1, 1.5), (3.0, 3.6), (2.6, 4.2), (.01, 4.2)], 'black', 30, wob=lambda t: 1 + .03 * np.cos(t * 12)), (X + 14 + i * 20, 11, 4), 0, np.pi / 2) for i in range(4)]
    for x, y, r in ((22, 34, 13), (64, 34, 10), (22, 72, 10), (64, 72, 13)): o.append(tube([(X + x + q * np.cos(a), y + q * np.sin(a), 18.6) for a, q in zip(np.linspace(0, 8 * np.pi, 170), np.linspace(2.5, r, 170))], .8, 'black', 8)); o.append(turn(lathe([(r + 3.2, .1), (r + 2.4, .6), (r + 1, 0)], 'chrome', 50), (X + x, y, 17)))
    rd = (.75, .22, .16, 0); k = [lathe([(.01, 0), (13, 0), (14, 1.2), (14, 4), (12, 11), (8, 15.5), (5.4, 16.6), (5.4, 17.2), (.01, 18.6)], 'red', 70, rd, step=1.), lathe([(.8, 18.2), (.8, 19.4), (1.9, 20.4), (1.7, 21.8), (.01, 22.2)], 'black', 24), tube(bend([(12.5, 0, 5), (17.5, 0, 8), (19.5, 0, 14.5)], 12), np.linspace(2.3, 1.3, 14), 'red', 18, rd), tube(bend([(-9.5, 0, 14), (-10, 0, 28), (10, 0, 28), (9.5, 0, 14)], 14, 8.), .95, 'black', 14)]; o.append(turn(join(k), (X + 22, 34, 19.4), 2.3))
    # table with two chairs, a lamp above
    tx, ty = -176, -232; B((tx - 74, ty - 58, -8), (tx + 78, ty + 58, -3.6), 'floorwood', 1.8); [B((x - 3, y - 3, Z0), (x + 3, y + 3, -8), 'floorwood', 1.) for x in (tx - 66, tx + 70) for y in (ty - 50, ty + 50)]; B((tx - 68, ty - 52, -19), (tx + 72, ty + 52, -8), 'floorwood', .8)
    for y, r in ((ty - 78, .25), (ty + 80, np.pi - .4)): o.append(turn(chair(), (tx + 8, y, Z0), r))
    o.append(turn(mug(), (tx + 34, ty - 18, -3.6), .7)); o.append(turn(lathe([(.01, .3), (9, .3), (13, 2.2), (13.2, 2.5), (9, 1.), (.01, .8)], 'porcelain', 90), (tx - 4, ty + 12, -3.6))); o.append(tube([(tx, ty, CEIL), (tx, ty, 200), (tx, ty, 148)], .45, 'black', 8)); o.append(turn(lathe([(.01, -2.4), (7, -2), (7, 0)], 'brass', 30), (tx, ty, CEIL)))
    sh = [(26, -9.5), (25.2, -8.5), (20, 0), (9, 8.6), (4.4, 10.5), (4.4, 14), (2, 15)]; o.append(turn(lathe(sh, 'enamel', 80, (.26, .42, .30, 0)), (tx, ty, 138))); o.append(turn(lathe([(a - .5, b - .3) for a, b in sh][::-1], 'porcelain', 80), (tx, ty, 138)))
    # clock, switch, socket, tea towel
    ck = [lathe([(17, 0), (17, 2.4), (16.4, 3.6), (14.4, 3.4), (14, 2.2)], 'chrome', 80), lathe([(14, 2.25), (.01, 2.3)], 'porcelain', 60)] + [turn(rbox((-.3, 11.2, 2.3), (.3, 13.2, 2.6), 'black', .05, 5, 1), (0, 0, 0), a) for a in np.arange(12) * np.pi / 6] + [turn(rbox((-.5, -2, 2.6), (.5, 8, 2.9), 'black', .1, 5, 1), (0, 0, 0), -2.2), turn(rbox((-.35, -2.5, 3.), (.35, 11.5, 3.2), 'black', .1, 5, 1), (0, 0, 0), .9)]; o.append(turn(join(ck), (-112, Y1, 176), 0, np.pi / 2))
    B((-84, Y1 - 1.6, 42), (-72, Y1, 60), 'porcelain', .8); B((-79.4, Y1 - 3.4, 49), (-76.6, Y1 - 1, 54), 'porcelain', .4); B((X1 - 1.5, -60, 40), (X1, -44, 52), 'porcelain', .8)
    u, v = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 40), indexing='ij'); f = 1.6 * np.sin(u * 17) * (.3 + v); q = surf(np.stack([104 + 22 * u, 5.0 + f * .6, -18 - 52 * v], -1), 'cloth', (.85, .80, .66, .2)); o += [tube([(98, 8.6, -17.6), (98, 4.6, -17.6), (99.5, 3.9, -17.6), (130.5, 3.9, -17.6), (132, 4.6, -17.6), (132, 8.6, -17.6)], .55, 'chrome', 10), q, {**q, 'N': -q['N'], 'F': q['F'][:, ::-1]}]; return join(o, corridor(Y0 - 18, dw, dh))
def tap():
    """the long neck ends above the basin at TAP"""
    c = COUNTER['z']; o = [turn(lathe([(.01, 0), (6.4, 0), (6.6, .8), (5.6, 2.4), (3.4, 3.6), (3.1, 16), (3.6, 17), (3.6, 20), (2.4, 21.5), (.01, 22)], 'chrome', 60, step=.8), (200, 89, c))]; p = bend([(200, 89, c + 19), (200, 89, 94), (200, 62, 94), (200, 62, 64.5)], 22, 13.5); o.append(tube(p, 2.05, 'chrome', 48, caps=False)); o.append(turn(lathe([(1.5, 2.4), (1.5, .55), (1.75, .05), (2.2, 0.), (2.55, .3), (2.6, 1.), (2.6, 3.6), (2.15, 4.)], 'chrome', 72), tuple(TAP)))
    for s in (-1, 1): m, cc = ('red', (1, 1, 1, 0)) if s < 0 else ('ink', (.2, .3, .8, 0)); o += [turn(lathe([(.01, 0), (4.4, 0), (4.6, .7), (3.2, 2.), (2., 2.6), (2., 8), (3., 9), (3.1, 12), (2.2, 13.5), (.01, 13.8)], 'chrome', 44, step=.8), (200 + s * 21, 89, c)), *[turn(rbox((-8.4, -1.1, 10.2), (8.4, 1.1, 12.2), 'chrome', 1., 1.5), (200 + s * 21, 89, c), a) for a in (.35, .35 + np.pi / 2)], turn(lathe([(1.5, 13.7), (1.4, 14.1), (.01, 14.2)], m, 24, cc), (200 + s * 21, 89, c))]
    return join(o)
def chair():
    B = lambda a, b, m='floorwood', r=.9: rbox(a, b, m, r, 3.); return join(B((-28, -28, 62), (28, 28, 66)), [B((x - 2.4, y - 2.4, 0), (x + 2.4, y + 2.4, 62)) for x in (-24, 24) for y in (-24, 24)], [B((x - 2.4, -27, 66), (x + 2.4, -22, 136)) for x in (-24, 24)], B((-24, -26.5, 116), (24, -22.5, 134)), B((-24, -26, 92), (24, -23, 102)), B((-23, -25, 26), (23, -23, 30)), rbox((-25, -25, 66), (25, 25, 70), 'red', 2., 2., 4, (.62, .18, .12, 0)))
def mug(): g = (.35, .50, .46, 0); return join(lathe([(.01, .4), (5.6, .4), (6.2, 0), (6.3, .6), (6.3, 13.4), (6.1, 13.7), (5.8, 13.5), (5.7, 1.2), (.01, 1.1)], 'porcelain', 60, g, step=.8), tube(bend([(6, 0, 11.2), (10.8, 0, 11), (10.8, 0, 3.2), (6, 0, 3)], 12, 4.), .75, 'porcelain', 14, g), lathe([(5.7, 10.2), (.01, 10.2)], 'ink', 40, (.06, .03, .02, 0)))
def corridor(y1, dw, dh):
    """it never ends: ten bays of the same two doors"""
    y0 = y1 - 3000; w = 112.; Z0 = FLOOR; H = CEIL - Z0; o = [wall((-w, y0, Z0), (2 * w, 0, 0), (0, y1 - y0, 0), 'lino', (0, 0, 1), 5.), wall((-w, y0, CEIL), (2 * w, 0, 0), (0, y1 - y0, 0), 'plaster', (0, 0, -1), 9.), wall((-w, y1, Z0), (w - dw, 0, 0), (0, 0, H), 'wallpaper', (0, -1, 0)), wall((dw, y1, Z0), (w - dw, 0, 0), (0, 0, H), 'wallpaper', (0, -1, 0)), wall((-dw, y1, Z0 + dh), (2 * dw, 0, 0), (0, 0, H - dh), 'wallpaper', (0, -1, 0)), wall((-w, y0, Z0), (2 * w, 0, 0), (0, 0, H), 'black', (0, 1, 0), 30.)]
    for s in (-1, 1): o.append(wall((s * w, y0, Z0), (0, y1 - y0, 0), (0, 0, H), 'wallpaper', (-s, 0, 0), 6.)); o.append(rbox((s * w - 2.4, y0, Z0), (s * w + 2.4, y1, Z0 + 17), 'cabinet', .8, 8.))
    for i in range(10):
        y = y1 - 150 - i * 285; o.append(turn(lathe([(15.5, -3.2), (17, -2.5), (17, 0)], 'brass', 50), (0, y - 40, CEIL)))
        for s in (-1, 1): y_ = y - (90 if s > 0 else 0); a = s * w; o += [rbox((min(a, a - s * 1.5), y_ - 62, Z0), (max(a, a - s * 1.5), y_ + 62, Z0 + 306), 'cabinet', .5, 6., c=(.8, .66, .48, .2)), *[rbox((min(a, a - s * 4.4), y_ + q - 6, Z0), (max(a, a - s * 4.4), y_ + q + 6, Z0 + 318), 'cabinet', 1., 6.) for q in (-68, 68)], rbox((min(a, a - s * 4.4), y_ - 74, Z0 + 306), (max(a, a - s * 4.4), y_ + 74, Z0 + 318), 'cabinet', 1., 6.), turn(lathe([(3.2, 0), (2.6, 1.4), (1.1, 2.), (1.1, 5), (2.9, 6.4), (3.6, 8.4), (2.8, 10.6), (.01, 11.2)], 'brass', 30), (a - s * 1.5, y_ + s * 50, Z0 + 148), 0, 0, -s * np.pi / 2)]
    return o
CLAMPS = [(0, ROOM['y0'] - 18 - 190 - i * 285, CEIL - 7) for i in range(10)]
def lamps(): return join([turn(lathe([(.01, -9.5), (7, -9), (12, -7), (15, -3.4), (15.2, -2.6)], 0, 40, (1., .78, .48, .999), crease=90), (x, y, CEIL)) for x, y, _ in CLAMPS])
def night(): return wall((150, WALL + 6, 62), (142, 0, 0), (0, 0, 124), 0, (0, -1, 0), 20., (.16, .30, .62, .999))
def build():
    town.put('fridge', 'out', std=body()); town.put('door', 'door', 'door', std=door(), **door_prints()); town.put('room', 'out', std=room()); town.put('halllamps', 'out', glow=lamps()); town.put('hallpendant', 'out', glow=turn(lathe([(.01, -5.6), (3.4, -4.4), (5.2, -1.6), (5.4, .6), (4., 3.4), (2., 5.4), (1.8, 7.)], 0, 40, (1., .80, .50, .999), crease=90), (-176, -232, 141))); town.put('night', 'out', glow=night()); return town.O
