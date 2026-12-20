"""inside the refrigerator: the tunnel of frost, shelves, and the town of cartons"""
from kit import *; from dim import *
W, G = 10.5, np.random.default_rng(21)
def Z(x, y): return sag(x, y)
def placed(m, x, y, rz=0., lean=(0., 0.), z=None): return turn(m, (x, y, float(Z(x, y)) if z is None else z), rz, lean[0], lean[1])
# ---- frost: how thick it has grown at a point of the wall
def growth(y, hang): return .15 + 1.1 * ss(y, 25, 75) + 4.6 * ss(y, 70, 190) * (.75 + .5 * hang) + 3.5 * ss(y, 200, 330)
def tunnel():
    st = .62; x, z0, z1, r = IN['x'], IN['z0'], IN['z1'], 7.; c = [(x - r, z0 + r), (x - r, z1 - r), (-x + r, z1 - r), (-x + r, z0 + r)]; pts = []; nrm = []
    def line(a, b, n): k = max(int(np.linalg.norm(np.subtract(b, a)) / st), 1); t = np.arange(k)[:, None] / k; pts.append(np.asarray(a) * (1 - t) + np.asarray(b) * t); nrm.append(np.broadcast_to(n, (k, 2)))
    def arc(o, a0): k = int(r * np.pi / 2 / st); a = a0 + np.arange(k) / k * np.pi / 2; d = np.stack([np.cos(a), np.sin(a)], 1); pts.append(np.asarray(o) + r * d); nrm.append(-d)
    line((x, z0 + r), (x, z1 - r), (-1, 0)); arc(c[1], 0); line((x - r, z1), (-x + r, z1), (0, -1)); arc(c[2], np.pi / 2); line((-x, z1 - r), (-x, z0 + r), (1, 0)); arc(c[3], np.pi); line((-x + r, z0), (x - r, z0), (0, 1)); arc(c[0], -np.pi / 2)
    p = np.vstack(pts); n = np.vstack(nrm).astype(float); yy = np.concatenate([np.arange(.4, 200, st), np.arange(200, 400.1, st * 1.5)]); P = np.zeros((len(p), len(yy), 3)); P[..., 0] = p[:, None, 0]; P[..., 2] = p[:, None, 1]; P[..., 1] = yy[None]; N = np.zeros_like(P); N[..., 0] = n[:, None, 0]; N[..., 2] = n[:, None, 1]
    hang = ss(P[..., 2], 30, 92) + .7 * np.exp(-(np.minimum(abs(P[..., 2] - RACK), abs(P[..., 2])) / 5.) ** 2); melt = np.exp(-(((P - BULB) ** 2).sum(-1) / 26. ** 2)); g = growth(P[..., 1], hang) * (1 - .97 * melt)
    f1 = fbm(P / 17., 3); w1 = 1 - worley(P / 6.5 + f1[..., None] * .8, 5).reshape(g.shape).clip(0, 1); w2 = 1 - worley(P / 2.4 + f1[..., None], 6).reshape(g.shape).clip(0, 1); f2 = fbm(P / 1.7, 4); T = g * np.clip(.42 + 1.5 * f1 + .55 * (w1 - .45), .02, 2.4); T += np.minimum(T, 2.2) * (.34 * (w2 - .4) + .30 * f2); T = np.maximum(T, 0)
    side = abs(N[..., 0]) > .9                                                          # pressed ledges that carry the shelves
    for h in (RACK - 1.2, -1.6, LOW - 1.6, 26., 74.): T += side * 1.25 * ss(1.15 - abs(P[..., 2] - h), 0, .5) * (1 - ss(T, .5, 2))
    k = ss(T + .6 * f2, .22, .75); C = np.stack([np.ones_like(k), np.ones_like(k), np.ones_like(k), k], -1); return surf(P + N * T[..., None], 'liner', C, flip=False, wrap=True)
def backwall(): u, v = np.meshgrid(np.arange(-44, 44.1, 1.1), np.arange(-96, 96.1, 1.1), indexing='ij'); P = np.stack([u, np.full_like(u, 398.), v], -1); f = fbm(P / 15., 3); P[..., 1] -= 9 + 14 * f + 5 * (1 - worley(P / 7., 8).reshape(u.shape)) + 1.5 * fbm(P / 2., 3); return surf(P, 'liner', np.ones(u.shape + (4,)))
def icicles():
    o = []
    for i in range(150):
        y = G.uniform(70, 305); x = G.uniform(-40, 40); up = G.random() < .55; z = 95 - growth(y, 1) * .8 if up else RACK - .3 + float(rack_dz(x, y)); L = G.uniform(3, 9) * (1 + 1.6 * ss(y, 110, 220) * G.random()) * (1 if up else .62)
        if not up: x = round(x / 3.6) * 3.6
        if up and abs(y - BULB[1]) < 28: continue
        r = L * G.uniform(.045, .075); n = 14; t = np.linspace(0, 1, n); pr = [(r * (1 - s) ** .8 * (1 + .12 * np.sin(s * 40 + i)) + .015, L * (s - 1)) for s in t[::-1]]; pull = (HOLE - vec(x, y, z)); pull /= np.linalg.norm(pull); m = lathe([(0., -L)] + pr, 'glassy', 14, (1, 1, 1, .5)); b = .55 * ss(y, 190, 310); q = m['P'].copy(); d = np.clip(-q[:, 2], 0, None) / L; q[:, :2] += (pull[None, :2] * (d ** 1.6)[:, None] * L * b); o.append(turn({**m, 'P': q}, (x, y, z)))
    return join(o)
# ---- shelves
def rack_dz(x, y): return Z(x, y) * .55
def rack():
    o = []; ys = np.concatenate([np.arange(1., 170, 4.), np.arange(170, 398, 2.5)])
    for x in np.arange(-41.4, 41.5, 3.6): o.append(tube(np.stack([np.full_like(ys, x), ys, RACK + rack_dz(x, ys)], 1), .24, 'chrome', 10))
    for y in [1., *np.arange(44, 396, 44.)]: xs = np.linspace(-42.6, 42.6, 60); o.append(tube(np.stack([xs, np.full_like(xs, y), RACK - .55 + rack_dz(xs, y)], 1), .42, 'chrome', 12))
    xs = np.linspace(-42.6, 42.6, 40); o.append(tube(np.stack([xs, np.full_like(xs, .6), np.full_like(xs, RACK + 1.4)], 1), .42, 'chrome', 12)); return join(o)
def shelfglass():
    xs = np.arange(-42.6, 42.61, .4); ys = np.concatenate([np.arange(1.2, 175, .4), np.arange(175, 398, .7)]); x, y = np.meshgrid(xs, ys, indexing='ij'); P = np.stack([x, y, Z(x, y)], -1); ed = np.minimum(42.6 - abs(x), y - 1.2); fr = ss(fbm(P / 13., 5) + .55 * np.exp(-np.maximum(ed, 0) / 5.) + .30 * ss(y, 60, 260) + .25 * fbm(P / 2.3, 3), .20, .62); C = np.stack([np.ones_like(x)] * 3 + [fr], -1); return surf(P, 'ink', C, U=np.stack([x, y], -1), flip=False)
def trims():
    o = [rbox((-42.8, -.6, -1.5), (42.8, 1.6, .55), 'steel', .5, 1.2), rbox((-42.8, 1.5, -1.1), (42.8, 1.9, -.62), 'steel', .1, 2.)]
    o.append(rbox((-42.8, 0, LOW - 3), (42.8, 190, LOW), 'liner', .6, 1.1, c=(.93, .95, .97, 0)))
    for s in (-1, 1):                                                                   # two drawers below
        a = (-42, 1., IN['z0'] + 2) if s < 0 else (.7, 1., IN['z0'] + 2); o.append(rbox(a, (a[0] + 41.3, 60, LOW - 4.5), 'glassy', 2., 2., c=(.75, .86, .92, .9))); o.append(rbox((a[0] + 11, -1.2, LOW - 13), (a[0] + 30, 1.5, LOW - 10), 'steel', .9, 1.))
    # lamp housing, thermostat
    o += [lathe([(0, 0), (7.5, 0), (7.5, -1.2), (6.6, -2.2), (3.4, -2.6), (2.6, -5.4), (0, -5.4)][::-1], 'porcelain', 40)]; o[-1] = turn(o[-1], (0, BULB[1], 95.2)); o.append(turn(lathe([(1.9, -7.8), (1.9, -5.2), (2.1, -5.2)], 'brass', 32), (0, BULB[1], 95.2)))
    k = turn(rbox((-9, 0, -7), (9, 12, 0), 'liner', 1.4, 1.), (23, 46, 95.5)); o.append(k); d = join(lathe([(0, 0), (4.2, 0), (4.2, .8), (3.8, 1.2), (0, 1.2)], 'porcelain', 40, wob=lambda t: 1 + .02 * np.cos(t * 14)), rbox((-.35, .4, 1.1), (.35, 3.9, 1.7), 'red', .15, 1.)); o.append(turn(d, (23, 46.2, 91.5), 0, np.pi / 2)); return join(o)
def bulb(): return turn(lathe([(0, -4.6), (1.2, -4.45), (2.6, -3.8), (3.8, -2.6), (4.5, -.9), (4.6, .3), (4.3, 1.9), (3.5, 3.4), (2.6, 4.7), (2., 5.8), (1.85, 7)], 'glassy', 40, (1, 1, 1, 0), step=.5), tuple(BULB))
# ---- cartons
HUE = [(1., .60, .26), (1., .72, .42), (1., .50, .20), (.86, .93, 1.), (1., .80, .52), (.55, .95, .70), (1., .42, .34)]
def face(w, h, win, m, aside, art0, seed):
    """a wall with openings cut by a knife: u along, v up, depth toward +n. returns lists in face space (u, n, v)"""
    us = np.unique(np.concatenate([np.linspace(0, w, 26)] + [[a, b] for a, _, b, _ in win]).round(4)); vs = np.unique(np.concatenate([np.linspace(0, h, 52)] + [[a, b] for _, a, _, b in win]).round(4)); cu, cv = (us[1:] + us[:-1]) / 2, (vs[1:] + vs[:-1]) / 2; hole = np.zeros((len(cu), len(cv)), bool)
    for a, b, c, d in win: hole |= ((cu > a) & (cu < c))[:, None] & ((cv > b) & (cv < d))[None]
    u, v = np.meshgrid(us, vs, indexing='ij'); q = quads(len(us), len(vs)).reshape(-1, 2, 3)[~hole.ravel()].reshape(-1, 3); return u, v, q
def carton(H=24., art=0, seed=0, lit=.55, peak=5.2, door=True, dress=True):
    """returns dict of meshes by look: art (printed board), std, room"""
    g = np.random.default_rng(seed); w = W; A, S, Ro = [], [], []; n = 4; pw, ph = w / n, 3.05; rows = int((H - 3.6) // ph); corner = .32
    for f in range(4):
        th = f * np.pi / 2; T = vec(np.cos(th), np.sin(th), 0); N = vec(np.sin(th), -np.cos(th), 0); O = -T * w / 2 + N * w / 2; win = []; rooms = []
        for r in range(rows):
            for k in range(n):
                if g.random() < .13: continue
                a = k * pw + pw * .5 - .62; b = 3.2 + r * ph + .75; ww, hh = 1.24, 1.45; tall = g.random() < .24
                if tall: b -= .7; hh += .7
                win.append((a, b, a + ww, b + hh)); rooms.append((k, r, tall, g.random() < lit, g.integers(len(HUE)) if g.random() < .5 else 0))
        dr = None
        if f in (0, 2) and door: dr = (w / 2 - .8, .02, w / 2 + .8, 2.35); win.append(dr)
        u, v, F = face(w, H, win, None, None, art, seed); e = np.minimum(u, w - u); rnd = corner - np.sqrt(np.maximum(corner ** 2 - np.maximum(corner - e, 0) ** 2, 0)); bul = .22 * np.sin(np.pi * u / w) * np.sin(np.pi * np.clip(v / H, 0, 1)) + .10 * fbm(np.stack([u / 4, v / 5, np.full_like(u, seed * 3.1 + f)], -1), 3)
        P = O + u[..., None] * T + v[..., None] * vec(0, 0, 1) + (bul * ss(e, 0, 1.2) - rnd)[..., None] * N; nn = facen(P.reshape(-1, 3), F); U = np.stack([(u / w * .5 + (.5 if f % 2 else 0)), v / (H + peak)], -1); A.append(make(P, nn, F, art, U))
        for (a, b, c, d), rm in zip(win, rooms + [None]):
            at = lambda q, r_, dp: O + q * T + vec(0, 0, r_) + N * (.18 * np.sin(np.pi * q / w) * np.sin(np.pi * r_ / H) - dp); t_ = .17
            for p0, p1, nrm in (((a, b), (c, b), vec(0, 0, 1)), ((a, d), (c, d), vec(0, 0, -1)), ((a, b), (a, d), T), ((c, b), (c, d), -T)):
                q = np.array([at(*p0, -.02), at(*p1, -.02), at(*p1, t_), at(*p0, t_)]); fc = np.array([[0, 1, 2], [0, 2, 3]]); fc = fc if np.cross(q[1] - q[0], q[2] - q[0]) @ nrm > 0 else fc[:, ::-1]; S.append(make(q, np.broadcast_to(nrm, (4, 3)), fc, 'pulp', None, (1.5, 1.4, 1.25, 0)))
            if rm is None:                                                              # the street door
                S.append(_slab(at((a + c) / 2, b, .12), T, N, (c - a) * .98, d - b - .03, .06, 'wood' if g.random() < .5 else 'red')); S.append(_slab(at(c - .25, b + 1.05, .02), T, N, .07, .07, .08, 'brass')); cx = (a + c) / 2; S.append(_slab(at(cx, d + .05, -.0), T, N, 2.5, .05, 1.1, 'paper', (1., .5, .42, 0), tilt=.35)); S.append(_slab(at(cx, 0, 0), T, N, 2.4, .22, .7, 'cork')); Ro.append(_pane(at(cx, d + .35, -.06), T, N, .34, .34, (1., .78, .5), .999, 0)); continue
            k, r, tall, on, hue = rm; col = np.array(HUE[hue]); hgt = g.uniform(.55, 1.) if on else 0.; Ro.append(_pane(at((a + c) / 2, b, t_ - .01), T, N, c - a, d - b, col, hgt, g.integers(1, 250)))
            S.append(_slab(at((a + c) / 2, b - .02, .0), T, N, c - a + .24, .08, .16, 'wood', (1.4, 1.3, 1.1, 0)))
            for q in ((a + c) / 2,): S.append(_slab(at(q, b, t_ - .05), T, N, .055, d - b, .05, 'wood', (1.5, 1.4, 1.2, 0)))
            S.append(_slab(at((a + c) / 2, (b + d) / 2 + .1, t_ - .05), T, N, c - a, .05, .05, 'wood', (1.5, 1.4, 1.2, 0)))
            if not dress: continue
            z = g.random()
            if tall:                                                                    # a balcony of folded card with a rail of wire
                wd, dp = 1.9, .95; cx = (a + c) / 2; S.append(_slab(at(cx, b - .1, -.0), T, N, wd, .1, dp, 'board', (.95, .92, .85, .2))); rail = [at(cx - wd / 2 + .05, b + .95, 0), at(cx - wd / 2 + .05, b + .95, -dp + .05), at(cx + wd / 2 - .05, b + .95, -dp + .05), at(cx + wd / 2 - .05, b + .95, 0)]; S.append(tube(bend(rail, 4, .1), .035, 'steel', 5)); S.append(tube(bend([p - vec(0, 0, .45) for p in rail], 4, .1), .022, 'steel', 4))
                for q in np.linspace(-.5, .5, 7): S.append(tube([at(cx + q * (wd - .1), b, -dp + .05), at(cx + q * (wd - .1), b + .95, -dp + .05)], .018, 'steel', 4, caps=False))
                if g.random() < .5:
                    for q in (-.5, .05): cc = [(.9, .9, .86), (.75, .2, .15), (.25, .35, .55), (.8, .65, .25), (.35, .5, .35)][g.integers(5)]; S.append(_cloth(at(cx + q * wd * .8, b + .93, -dp - .02), T, N, wd * .34, g.uniform(.5, .85), cc, g))
                if g.random() < .4: S.append(turn(lathe([(0, 0), (.14, 0), (.19, .3), (.2, .32), (0, .3)], 'red', 10, (1., .55, .35, 0)), at(cx + .6, b, -dp + .25))); S.append(_bush(at(cx + .6, b + .34, -dp + .25), .26, g))
            elif z < .16: S.append(_slab(at((a + c) / 2, b - .62, 0), T, N, .95, .6, .42, 'porcelain', (.86, .84, .78, .3), r=.05)); S.append(_fan(at((a + c) / 2, b - .32, -.43), T, N, .23))
            elif z < .30: S.append(_slab(at((a + c) / 2, d + .02, 0), T, N, c - a + .3, .05, .7, 'cloth', [(1., .42, .3, 0), (.9, .85, .7, 0), (.35, .55, .5, 0)][g.integers(3)], tilt=.55))
            elif z < .36 and on: S.append(_slab(at((a + c) / 2, b, .03), T, N, .5, .36, .02, 'crumb', (.12, .1, .09, 0)))
    # folded top
    h = w / 2; z0, z1 = H, H + peak; q = .75; P4 = lambda x, y, z: vec(x, y, z)
    for s in (-1, 1):                                                                    # two sloping roofs, printed
        t = np.linspace(0, 1, 14); a = np.linspace(0, 1, 18); T_, A_ = np.meshgrid(a, t, indexing='ij'); y = -s * h * (1 - A_) - s * .14 * A_; x = (T_ - .5) * w; P = np.stack([x, y, z0 + (z1 - z0) * A_ - .35 * np.sin(np.pi * T_) * np.sin(np.pi * A_)], -1); U = np.stack([(T_ if s > 0 else 1 - T_) * .5, (H + A_ * peak) / (H + peak)], -1); m = surf(P, art, U=U, flip=s < 0); A.append(m)
        P = np.stack([x, np.full_like(x, -s * .14), z1 + 1.15 * A_], -1); A.append(surf(P, art, U=np.stack([(T_ if s > 0 else 1 - T_) * .5, .965 + .03 * A_], -1), flip=s < 0))
    for s in (-1, 1):                                                                    # ends pushed in
        t = np.linspace(0, 1, 12); v, a = np.meshgrid(t, t, indexing='ij'); y = (a - .5) * w * (1 - v) + (a - .5) * .28 * v; x = s * (h - v * (1.9 * (1 - 2 * abs(a - .5)) * 1. + .0)); z = z0 + (z1 - z0) * v; P = np.stack([x, y, z], -1); A.append(surf(P, art, U=np.stack([.5 + (a if s > 0 else 1 - a) * .5, (H + v * peak) / (H + peak)], -1), flip=s > 0)); 
    S.append(rbox((-w / 2, -.16, z1 + 1.1), (w / 2, .16, z1 + 1.2), 'pulp', .05, 1., 2, (1.5, 1.4, 1.25, 0)))
    if dress:
        for k in range(g.integers(1, 4)): x = g.uniform(-4, 4); L = g.uniform(1.4, 3.2); S.append(tube([(x, 0, z1 + 1.1), (x, 0, z1 + 1.1 + L)], .03, 'steel', 5)); [S.append(tube([(x - d, 0, z1 + 1.1 + L * e), (x + d, 0, z1 + 1.1 + L * e)], .018, 'steel', 4)) for e, d in ((.95, .5), (.82, .7), (.7, .6))]
        x = g.uniform(-3, 3); S.append(turn(lathe([(0, 0), (.12, 0), (.12, .25), (0, .25)], 'black', 10), (x, 0, z1 + 1.2))); Ro.append(_ball((x, 0, z1 + 1.55), .13, (1., .07, .04), .998))
        t = g.uniform(.1, .9); s = [-1, 1][g.integers(2)]; y = s * (h * (1 - t) + .14 * t); S.append(turn(lathe([(0, 0), (.9, 0), (.95, .1), (.95, 1.7), (.9, 1.8), (.15, 2.1), (0, 2.1)], 'wood', 20, (1.1, .9, .7, 0)), (g.uniform(-3, 3), y, z0 + peak * t + .55))); S += [tube([(x_, y + dy, z0 + peak * t - 1.), (x_, y + dy, z0 + peak * t + .7)], .05, 'steel', 5) for x_ in (S[-1]['P'][:, 0].mean() - .6, S[-1]['P'][:, 0].mean() + .6) for dy in (-.5, .5)]
        a = g.uniform(-4, 4); S.append(tube(bend([(a, -h - .14, .2), (a, -h - .16, H - .2), (a, -h + 1.2, H + 1.1)], 6, .5), .07, 'steel', 6)); S.append(tube([(a + .9, -h - .3, 0), (a + .9, -h - .3, 3.1)], .05, 'steel', 5))
    return dict(art=join(A), std=join(S), room=join(Ro))
def _slab(o, T, N, w, h, d, m, c=(1, 1, 1, 0), tilt=0., r=.02):
    b = rbox((-w / 2, 0, 0), (w / 2, d, h), m, min(r, h * .3), 3., 2, c); A = np.stack([T, N, vec(0, 0, 1)], 1)
    if tilt: c_, s_ = np.cos(tilt), np.sin(tilt); A = A @ np.array([[1, 0, 0], [0, c_, s_], [0, -s_, c_]])
    return affine(b, A, o)
def _pane(o, T, N, w, h, col, level, rid): p = np.array([o - T * w / 2, o + T * w / 2, o + T * w / 2 + vec(0, 0, h), o - T * w / 2 + vec(0, 0, h)]); return make(p, np.broadcast_to(N, (4, 3)), [[0, 1, 2], [0, 2, 3]], int(rid), [[0, 0], [w, 0], [w, h], [0, h]], (*col, level))
def _ball(o, r, col, level): m = lathe([(r * np.sin(a) + 1e-5, -r * np.cos(a)) for a in np.linspace(0, np.pi, 9)], 0, 14, (*col, level), crease=90); return turn(m, o)
def _cloth(o, T, N, w, h, c, g): u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 7), indexing='ij'); f = .05 * np.sin(u * 9 + g.uniform(0, 6)) * v; P = o + (u[..., None] - .5) * w * T - v[..., None] * h * vec(0, 0, 1) + (f + .02)[..., None] * N; a = surf(P, 'cloth', (*c, 0)); return join(a, {**a, 'N': -a['N'], 'F': a['F'][:, ::-1]})
def _fan(o, T, N, r): th = np.linspace(0, 2 * np.pi, 15); p = [o + T * r * k * np.cos(a) + vec(0, 0, 1) * r * k * np.sin(a) + N * .02 for k in (1., .6, .25) for a in th]; return join([tube(p[i * 15:(i + 1) * 15], .018, 'black', 4, caps=False) for i in range(3)])
def _bush(o, r, g): m = lathe([(r * np.sin(a) + 1e-4, -r * np.cos(a)) for a in np.linspace(0, np.pi, 12)], 'cloth', 18, (.22, .38, .12, 0), crease=90); d = 1 + .5 * fbm(m['P'] * 9 + g.uniform(0, 50), 3); P = m['P'] * d[:, None]; return {**m, 'P': (P + o).astype(np.float32), 'N': facen(P, m['F']).astype(np.float32)}
# ---- eggs, jars, bottles
def egg(n=56): t = np.linspace(0, np.pi, 34); return [(max(3.28 * np.sin(a) * (1 - .10 * np.cos(a)) , 1e-4), 4.35 - 4.35 * np.cos(a) * (1.)) for a in t]
def egghouse(seed):
    g = np.random.default_rng(seed); pr = np.array(egg()); m = lathe(pr, 'plaster', 72, (.98, .93, .85, .35) if seed % 3 else (.80, .58, .43, .35), crease=90); S = [m]; Ro = []
    def on(a, z): r = np.interp(z, pr[:, 1], pr[:, 0]); dr = (np.interp(z + .05, pr[:, 1], pr[:, 0]) - np.interp(z - .05, pr[:, 1], pr[:, 0])) / .1; N = unit(vec(np.cos(a), np.sin(a), -dr)); return vec(r * np.cos(a), r * np.sin(a), z), vec(-np.sin(a), np.cos(a), 0), N
    for k in range(g.integers(4, 8)):
        a, z, r = g.uniform(0, 6.28), g.uniform(4.2, 7.3), g.uniform(.28, .46); o, T, N = on(a, z); B = np.cross(N, T); A = np.stack([T, B, N], 1); S.append(affine(lathe([(r * 1.28, -.1), (r * 1.28, .10), (r * 1.15, .16), (r, .10), (r, -.06)], 'wood', 22, (1.2, 1.05, .85, 0)), A, o)); th = np.linspace(0, 2 * np.pi, 19)[:-1]; p = np.vstack([o + N * .03, o + N * .03 + r * (np.cos(th)[:, None] * T + np.sin(th)[:, None] * B)]); on_ = g.random() < .75; Ro.append(make(p, np.broadcast_to(N, (19, 3)), [[0, i + 1, (i + 1) % 18 + 1] for i in range(18)], int(g.integers(1, 250)), np.vstack([[r, r], np.stack([r + r * np.cos(th), r + r * np.sin(th)], 1)]), (1., .64, .3, g.uniform(.6, 1.) if on_ else 0)))
    return dict(std=join(S), room=join(Ro))
def tray(nx=2, ny=5, p=7.5):
    x, y = np.meshgrid(np.arange(-nx * p / 2 - 1.6, nx * p / 2 + 1.61, .2), np.arange(-ny * p / 2 - 1.6, ny * p / 2 + 1.61, .2), indexing='ij'); cx = np.cos(2 * np.pi * (x / p + (.5 if nx % 2 == 0 else 0))); cy = np.cos(2 * np.pi * (y / p + (.5 if ny % 2 == 0 else 0))); h = 2.5 - 1.05 * (cx + cy) + .35 * cx * cy; e = np.minimum(nx * p / 2 - abs(x), ny * p / 2 - abs(y)); h = h * ss(e, -.2, .8) + (1 - ss(e, -.2, .8)) * 2.6; h *= ss(e, -1.6, -1.25); h += .09 * fbm(np.stack([x * 1.6, y * 1.6, h], -1), 4) + .05 * np.sin(y * 5.5) * (e < -.2); return surf(np.stack([x, y, np.maximum(h, 0)], -1), 'pulp', (1, 1, 1, 0))
def jar(r, h, neck=.86, lid='red', seg=96):
    """glass outside, the filling is drawn in the shader"""
    g = lathe([(r * .90, .02), (r * .98, .22), (r, .7), (r, h * .74), (r * .97, h * .80), (r * neck, h * .86), (r * neck, h * .965)], 0, seg, crease=90, step=.5); t = h * .94; L = lathe([(r * neck + .05, t - 1.6), (r * neck + .42, t - 1.6), (r * neck + .45, t + .25), (r * neck + .2, t + .5), (r * neck - .6, t + .52), (r * neck - .9, t + .38), (0.01, t + .38)], lid, 144, crease=50, step=.4, wob=lambda a: 1 + .006 * np.cos(a * 46)); return g, L
def wrap(r, z0, z1, art, a0=-1.9, a1=1.9, dr=.03): a, z = np.meshgrid(np.linspace(a0, a1, 70), np.linspace(z0, z1, 12), indexing='ij'); rr = r + dr; P = np.stack([rr * np.sin(a), -rr * np.cos(a), z], -1); return surf(P, art, U=np.stack([(a - a0) / (a1 - a0), (z - z0) / (z1 - z0)], -1))
def bottle(): return lathe([(.01, 0), (4.4, 0), (4.9, .5), (4.95, 1.), (4.95, 17), (4.6, 20), (3.2, 24.5), (2.75, 27), (2.75, 29.4), (3.05, 29.8), (3.05, 31), (2.8, 31.3)], 0, 80, crease=70, step=.6)
def lampstick(g):
    L = g.uniform(8.5, 9.8); lean = g.uniform(-.06, .06, 2); top = vec(lean[0] * L, lean[1] * L, L); s = [tube(np.linspace((0, 0, .4), top, 12), [.17] * 11 + [.12], 'wood', 10, (1.25, 1.05, .75, 0)), lathe([(0.01, 0), (1.3, 0), (1.35, .15), (1.25, 1.5), (1.15, 1.6), (0, 1.6)], 'cork', 26)]; hook = bend([top - vec(0, 0, .3), top + vec(.5, 0, .9), top + vec(1.35, 0, .55), top + vec(1.35, 0, .0)], 8); s.append(tube(hook, .045, 'black', 7)); o = top + vec(1.35, 0, -.25); s.append(turn(lathe([(.10, .3), (.26, .22), (.62, -.05), (.60, -.08), (.2, .12)], 'black', 20), o)); return dict(std=join(s), room=_ball(o + vec(0, 0, -.12), .24, (1., .60, .24), .999)), o
def halfshell():
    n, k = 120, 40; a, t = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, k), indexing='ij'); rim = 3.6 + .9 * fbm(np.stack([np.cos(a) * 1.5, np.sin(a) * 1.5, a * 0 + 4], -1), 2) + .55 * abs(noise(np.stack([np.cos(a) * 7, np.sin(a) * 7, a * 0], -1))); z = t * rim; r = 3.3 * np.sqrt(np.clip(1 - ((z - 4.35) / 4.35) ** 2, 0, 1)); o = [];
    for d, f in ((0., False), (-.14, True)): P = np.stack([(r + d).clip(0) * np.cos(a), (r + d).clip(0) * np.sin(a), z - (d * .5)], -1); P[-1] = P[0]; o.append(surf(P, 'plaster', (.97, .93, .86, .3), flip=f))
    return join(o)
def crystals(n, at, size, m='sugar'): return join([turn(rbox((-.5, -.5, -.5), (.5, .5, .5), m, .06, 9., 1), (p[0], p[1], p[2] + s * .42), G.uniform(0, 6), G.uniform(-.6, .6), G.uniform(-.6, .6), s) for p, s in zip(at, size)])
def blob(r, m, c, seed, amp=.25, f=1.6, n=(40, 28), sq=(1, 1, 1)): u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n[0]), np.linspace(1e-3, np.pi - 1e-3, n[1]), indexing='ij'); d = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), -np.cos(v)], -1); k = 1 + amp * fbm(d * f + seed * 7.3, 4); P = d * k[..., None] * r * np.array(sq); P[-1] = P[0]; return surf(P, m, c)
def puddle(cx, cy, r, seed): a, t = np.meshgrid(np.linspace(0, 2 * np.pi, 160), np.linspace(0, 1, 26), indexing='ij'); R_ = r * (1 + .55 * fbm(np.stack([np.cos(a) * .9, np.sin(a) * .9, a * 0 + seed], -1), 3)); s = np.sin(t * np.pi / 2); z = .16 * np.sqrt(np.clip(1 - s ** 6, 0, 1)); P = np.stack([cx + R_ * s * np.cos(a), cy + R_ * s * np.sin(a) * 1.35, z], -1); P[-1] = P[0]; return surf(P, 'porcelain', (.98, .97, .93, 0))
