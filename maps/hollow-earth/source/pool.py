"""pool.py: shell B, Poolrooms round a ring sea. cell(kind) -> mesh of 45 degrees round phi = 0 (kind 0: glass floor and diving tower), skin() -> the ball of office ceiling seen from the town"""
import numpy as np
from kit import *; from dim import RB, RW, RD, TB, NB, RB_OUT, stand
LB_ = 2 * np.pi / NB; G0 = RB
def side(W, s, z0): return (mat(p=(0, 0, -z0)) if s < 0 else mat(np.diag([1, 1, -1.]), (0, 0, z0))) @ W
def arcade(M, L, H, n, w, h, m, dep=1.1, back='tilea', lamp=True, step=1.1, seg=10):
    """wall facing -y with n round arches, w wide, h high at the crown, niche behind"""
    b = L / n; r = w / 2; hs = max(h - r, .2)
    for i in range(n):
        x0 = -L / 2 + i * b; c = x0 + b / 2; M.panel((x0, 0, 0), (c - r - x0, 0, 0), (0, 0, H), m, step=step); M.panel((c + r, 0, 0), (x0 + b - c - r, 0, 0), (0, 0, H), m, step=step); a = np.linspace(np.pi, 0, seg + 1); A = np.stack([c + np.cos(a) * r, 0 * a, hs + np.sin(a) * r], 1); T = A.copy(); T[:, 2] = H
        q = np.arange(seg); k = seg + 1; I = np.concatenate([np.stack([q, q + 1, q + 1 + k], 1), np.stack([q, q + 1 + k, q + k], 1)]); P = np.concatenate([A, T]); M.raw(P, -Y, P[:, [0, 2]], I, m)
        E = np.concatenate([[(c - r, 0, 0)], A, [(c + r, 0, 0)]]); F = E + Y * dep; k = len(E); q = np.arange(k - 1); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; ce = np.array((c, 0, hs)); N = np.concatenate([unit(ce - E)] * 2); N[[0, k]] = X; N[[k - 1, 2 * k - 1]] = -X; I = np.concatenate([np.stack([q, q + k, q + k + 1], 1), np.stack([q, q + k + 1, q + 1], 1)]); M.raw(np.concatenate([E, F]), N, np.concatenate([np.stack([run, 0 * run], 1), np.stack([run, 0 * run + dep], 1)]), I, 'tilew')
        k = len(F); M.raw(F, -Y, F[:, [0, 2]], [[0, j + 1, j] for j in range(1, k - 1)], back); M.panel((c - r, 0, .004), (w, 0, 0), (0, dep, 0), 'tilew', step=step)
        if lamp and i % 2 == 0: M.lathe([(.17, 0), (.19, .02), (.15, .05)], 'chrome', 14, (c, dep, hs), ax=(X, Z, -Y)); M.lathe([(.15, .03), (0, .055)], 'poollamp', 14, (c, dep, hs), ax=(X, Z, -Y))
def rail(M, L, y=.12, z=0., gap=1.35, x0=None): x0 = -L / 2 if x0 is None else x0; [M.tube([(x, y, z + h) for x in np.linspace(x0, x0 + L, max(3, int(L / 1.1)))], .021, 'chrome', 8, caps=False) for h in (1.02, .55)]; [M.tube([(x, y, z), (x, y, z + 1.02)], .018, 'chrome', 8, caps=False) for x in np.arange(x0 + gap / 2, x0 + L, gap)]
def stairs(M, x, H, r, w=1.5):
    """steps along the wall; the lighter you are, the higher the step"""
    z = 0.; k = 0; sx = x
    while z < H - .02: g = (r - z) / G0; h = min(.17 / max(g, .16), H - z); M.box((sx, -w, 0 if k < 1 else z - .10), (sx + .30, 0, z + h), 'tilew', step=1.2, drop='z-' if k < 1 else ''); M.box((sx - .004, -w, z + h - .035), (sx + .03, 0, z + h + .003), 'tilea', drop='z-'); z += h; sx += .30; k += 1
    M.tube([(x, -w + .05, 1.0), (sx, -w + .05, H + 1.0)], .021, 'chrome', 8); [M.tube([(x + (sx - x) * f, -w + .05, H * f), (x + (sx - x) * f, -w + .05, H * f + 1.)], .016, 'chrome', 6, caps=False) for f in np.linspace(.02, .98, max(2, int(H)))]; return sx
def ladder(): M = Mesh(); [M.tube([(x, .55, 0), (x, .55, .55), (x, .42, .82), (x, .12, .90), (x, -.10, .78), (x, -.14, .4), (x, -.14, -1.7)], .021, 'chrome', 8) for x in (-.26, .26)]; [M.box((-.25, -.20, z), (.25, -.08, z + .03), 'chrome') for z in (-.45, -.75, -1.05, -1.35)]; return M
def rib(M, x, h=9.5, w=1.0, d=.9, y0=18.2, n=26):
    """arch over the sea from deck to deck; stands on the deck (z from the pool bottom)"""
    zd = RB - RD; a = np.linspace(0, np.pi, n + 1); In = np.stack([0 * a, np.cos(a) * (y0 - d / 2), zd + 1.6 + np.sin(a) * (h - 1.6)], 1); Ou = np.stack([0 * a, np.cos(a) * (y0 + d / 2), zd + 1.6 + np.sin(a) * (h - 1.6 + d)], 1); base = lambda y: np.array([[0, y, zd]]); In = np.concatenate([base(y0 - d / 2), In, base(-y0 + d / 2)]); Ou = np.concatenate([base(y0 + d / 2), Ou, base(-y0 - d / 2)]); k = len(In); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(In, axis=0), axis=1))]; q = np.arange(k - 1); t = unit(np.gradient(In, axis=0)); nr = np.stack([0 * run, -t[:, 2], t[:, 1]], 1)
    for P, sg, fl in ((In, 1., False), (Ou, -1., True)):
        N = nr * sg; N = N * np.sign((N * (np.array((0, 0, zd + 1.)) - P)).sum(1) * sg + 1e-9)[:, None]; Q = np.concatenate([P + X * (x - w / 2), P + X * (x + w / 2)]); U = np.concatenate([np.stack([0 * run, run], 1), np.stack([0 * run + w, run], 1)]); I = np.concatenate([np.stack([q, q + k, q + k + 1], 1), np.stack([q, q + k + 1, q + 1], 1)]); g = np.cross(Q[I[4, 1]] - Q[I[4, 0]], Q[I[4, 2]] - Q[I[4, 0]]); I = I if g @ N[4] > 0 else I[:, ::-1]; M.raw(Q, np.concatenate([N, N]), U, I, 'tilew')
    for sx in (-1, 1): Q = np.concatenate([In, Ou]) + X * (x + sx * w / 2); I = np.concatenate([np.stack([q, q + 1, q + 1 + k], 1), np.stack([q, q + 1 + k, q + k], 1)]); g = np.cross(Q[I[4, 1]] - Q[I[4, 0]], Q[I[4, 2]] - Q[I[4, 0]]); I = I if g[0] * sx > 0 else I[:, ::-1]; M.raw(Q, X * sx, np.concatenate([np.stack([run, 0 * run], 1), np.stack([run, 0 * run + d], 1)]), I, 'tilea')
TW = dict(x=11., y=20.3, h=27., r=1.55)                                   # diving tower: place on the deck (flat), height, radius of the winding stair
def tower_steps():
    """(angle, height) of every tread"""
    z, a, o = 0., 0., []
    while z < TW['h'] - .01: g = (RD - z) / G0; z = min(z + .17 / g, TW['h']); a += np.radians(12.); o.append((a, z))
    return o
def tower():
    """rigid, z up from the deck, -y ... the board points to the sea (+y)"""
    M = Mesh(); M.lathe([(.60, 0), (.60, .12), (.34, .16), (.34, TW['h'] + .9), (.10, TW['h'] + 1.0), (0, TW['h'] + 1.0)], 'tilew', 24); S = tower_steps(); r = TW['r']
    for a, z in S: b = np.radians(13.5); p = [(np.cos(a - b / 2) * .30, np.sin(a - b / 2) * .30), (np.cos(a - b / 2) * r, np.sin(a - b / 2) * r), (np.cos(a + b / 2) * r, np.sin(a + b / 2) * r), (np.cos(a + b / 2) * .30, np.sin(a + b / 2) * .30)]; M.poly(p, z - .07, z, 'steel', 'tilea'); M.poly([q[::-1] for q in []] or p[::-1], z - .0701, z - .07, 'steel') if False else None; M.quad([(q[0], q[1], z - .07) for q in p[::-1]], 'steel'); M.tube([(np.cos(a) * r, np.sin(a) * r, z - .07), (np.cos(a) * r, np.sin(a) * r, z + 1.0)], .012, 'chrome', 6, caps=False)
    M.tube([(np.cos(a) * r, np.sin(a) * r, z + 1.0) for a, z in S], .022, 'chrome', 8); H = TW['h']; a1 = S[-1][0]
    M.box((-1.6, .3, H - .16), (1.6, 3.4, H), 'tilew', step=.8); M.box((-.28, 3.0, H + .02), (.28, 7.4, H + .07), 'tilea', step=.7)
    for x in (-1.55, 1.55): M.tube([(x, .35, H + 1.), (x, 3.35, H + 1.), (x * .28, 3.38, H + 1.)], .022, 'chrome', 8); [M.tube([(x, y, H), (x, y, H + 1.)], .017, 'chrome', 6, caps=False) for y in (.4, 1.4, 2.4, 3.35)]
    for z in (7., 14.): M.box((-1.0, .3, z - .12), (1.0, 2.6, z), 'tilew', step=.8); M.box((-.24, 2.4, z + .02), (.24, 4.8, z + .06), 'tilea', step=.7)
    return M
WIN = dict(x=-9., y=20.2, a=2.5, b=4.1)                                    # glass floor on the deck: middle (flat), half size on top, half size at the skin
def well(M):
    x, y, a, b = WIN['x'], WIN['y'], WIN['a'], WIN['b']; zt, zb = RB - RD, RB - 57.2; T = np.array([(x - a, y - a, zt), (x + a, y - a, zt), (x + a, y + a, zt), (x - a, y + a, zt)]); B = np.array([(x - b, y - b, zb), (x + b, y - b, zb), (x + b, y + b, zb), (x - b, y + b, zb)])
    for i in range(4):
        j = (i + 1) % 4; n = 6; u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); u, v = u.ravel()[:, None], v.ravel()[:, None]; P = (T[i] * (1 - u) + T[j] * u) * (1 - v) + (B[i] * (1 - u) + B[j] * u) * v; k = (np.arange(n)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]); c = np.array((x, y, (zt + zb) / 2)); g = np.cross(P[1] - P[0], P[n + 1] - P[0]); I = I if g @ (c - P[0]) > 0 else I[:, ::-1]; M.raw(P, unit(g * np.sign(g @ (c - P[0]))), np.c_[u * 2 * a, v * 5.4], I, 'tilew')
    for i in range(3):
        for j in range(3): d = 2 * a / 3; M.box((x - a + i * d + .03, y - a + j * d + .03, zt - .09), (x - a + (i + 1) * d - .03, y - a + (j + 1) * d - .03, zt - .012), 'hatch')
    for t in np.linspace(-a, a, 4): M.box((x + t - .035, y - a, zt - .16), (x + t + .035, y + a, zt), 'steel', step=.8); M.box((x - a, y + t - .035, zt - .16), (x + a, y + t + .035, zt - .001), 'steel', step=.8)
def cell(kind):
    g = np.random.default_rng(500 + kind); F = Mesh(); L0 = LB_ * RB; h = L0 / 2; F.panel((-h, -16.5, 0), (L0, 0, 0), (0, 33., 0), 'mosaic', step=.75)
    for y in (-11., -5.5, 0., 5.5, 11.): F.panel((-h, y - .15, .004), (L0, 0, 0), (0, .3, 0), 'mosaic', (.16, .30, .36), .75)
    for x in (-h / 2, h / 2): rib(F, x)
    M = bend(F, RB)
    for s in (-1, 1):
        for t in range(1, len(TB)):
            z0, r = TB[t]; r0 = TB[t - 1][1]; z1 = TB[t + 1][0] if t + 1 < len(TB) else 54.4; H = r0 - r; L = LB_ * r0; D = z1 - z0; W = Mesh()
            if t == 1:
                W.panel((-L / 2, 0, 0), (L, 0, 0), (0, 0, H - .32), 'tilew', step=.75); W.panel((-L / 2, 0, H - .32), (L, 0, 0), (0, 0, .32), 'tilea', step=.75); W.box((-L / 2, -.05, H - .06), (L / 2, .30, H + .012), 'tilea', step=.75, drop='z-'); 
                for x in np.arange(-L / 2 + 2.7, L / 2, 5.4): W.lathe([(.20, 0), (.22, .03), (.17, .06)], 'chrome', 16, (x, 0, 1.35), ax=(X, Z, -Y)); W.lathe([(.17, .04), (0, .07)], 'poollamp', 16, (x, 0, 1.35), ax=(X, Z, -Y))
                for x in (-L / 4 + 3, L / 4 + 3): W.add(ladder(), mat(p=(x, 0, H)))
            else:
                n = max(1, int(round(L / (4.6 if t < 5 else 3.4)))); b = L / n; hh = min(H - .75, 2.9 if t < 4 else 4.4); arcade(W, L, H, n, min(b * .56, 2.3), hh, 'tilew' if t % 2 == 0 else 'tilea', back='tilea' if t % 2 == 0 else 'tilew'); W.box((-L / 2, -.10, H - .22), (L / 2, .22, H + .10), 'tilew', step=1.1, drop='z-'); W.box((-L / 2, -.02, 0), (L / 2, 0, .12), 'tilea', step=1.1, drop='z-y+')
                if (t + kind) % 2 == 0 or t == 2: stairs(W, -L / 2 + b * .06 + (b if n > 2 else 0), H, r0, 1.4 if t < 6 else .9)
                if hh + 2.2 < H: [W.lathe([(.26, 0), (.28, .04), (.22, .07)], 'chrome', 16, (x, 0, H - .95), ax=(X, Z, -Y)) or W.lathe([(.22, .05), (0, .09)], 'poollamp', 16, (x, 0, H - .95), ax=(X, Z, -Y)) for x in -L / 2 + (np.arange(n) + .5) * b]
            if t >= 2: rail(W, L, .06, H + .10)
            M.add(bend(W, r0), side(np.eye(4), s, z0)); Q = Mesh(); L = LB_ * r; hx = L / 2; dm = 'tilew'
            if kind == 0 and t == 1 and s > 0:                                 # deck round the glass floor (its y runs towards the pole)
                x, y, a = WIN['x'] * r / RB, WIN['y'] - z0, WIN['a']; ax = a * r / RB; Q.panel((-hx, .3, 0), (x - ax + hx, 0, 0), (0, D - .3, 0), dm, step=.8); Q.panel((x + ax, .3, 0), (hx - x - ax, 0, 0), (0, D - .3, 0), dm, step=.8); Q.panel((x - ax, .3, 0), (2 * ax, 0, 0), (0, y - a - .3, 0), dm, step=.6); Q.panel((x - ax, y + a, 0), (2 * ax, 0, 0), (0, D - y - a, 0), dm, step=.6)
            else: Q.panel((-hx, .3 if t == 1 else 0, 0), (L, 0, 0), (0, D - (.3 if t == 1 else 0), 0), dm, step=.8)
            if t in (2, 3, 4) and g.random() < .8:
                for x in np.arange(-hx + 3, hx - 2, 6.5): Q.bev((x, D - 1.0, .02), (x + 1.7, D - .5, .45), 'tilea', .02)
            M.add(bend(Q, r), side(np.eye(4), s, z0))
        a0, r8 = LB_, TB[-1][1]; E = Mesh(); n = 6; ph = np.linspace(-a0 / 2, a0 / 2, n + 1); rr = np.linspace(1.6, r8, 7); P = np.array([(q * np.cos(p), q * np.sin(p), 0) for q in rr for p in ph]); k = (np.arange(6)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]); E.raw(P, Z, P[:, :2], I, 'tilew'); M.add(E, side(mat(p=(0, 0, 0)), s, 54.4))
        T = Mesh(); T.panel((-a0 / 2 * 1.6, 0, 0), (a0 * 1.6, 0, 0), (0, 5.2, 0), 'tilea', step=.42); T.add(BAND, None); M.add(bend(T, 1.6), side(np.eye(4), s, 54.4))
    if kind == 0:
        W = Mesh(); well(W); M.add(bend(W, RB), mat(np.diag([1, 1, -1.]))); M.add(tower().one(), stand(TW['x'] / RB, TW['y'], RD, 0.))
    return M
BAND = Mesh(); [BAND.box((-LB_ * .8, y, 0), (LB_ * .8, y + .16, .02), 'chrome', step=.3, drop='z-') for y in (.02, 2.5, 5.0)]; [BAND.box((-.10, y, .0), (.10, y + .5, .03), 'poollamp', step=.3, drop='z-') for y in (1.0, 3.6)]
def grid(R, n, f):
    """cube ball: calls f(corners, i, j, face) with quads of the same angle, counter clockwise from outside"""
    t = np.tan(np.linspace(-np.pi / 4, np.pi / 4, n + 1)); 
    for a in range(3):
        for sg in (-1, 1):
            e, b = (a + 1) % 3, (a + 2) % 3; P = np.zeros((n + 1, n + 1, 3)); P[..., e] = t[None]; P[..., b] = t[:, None]; P[..., a] = sg; P = unit(P) * R; f(P if sg > 0 else P[:, ::-1], a, sg)
def skin(n=40):
    """office ceiling round the pool ball: 2.4 m plates of sixteen tiles, a lamp in most; four half plates are missing at the poles"""
    M = Mesh(); g = np.random.default_rng(9)
    def f(P, a, sg):
        for i in range(n):
            for j in range(n):
                q = np.array([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]); N = unit(q); mid_ = a == 2 and i in (n // 2 - 1, n // 2) and j in (n // 2 - 1, n // 2); c = np.ones(3) * g.uniform(.93, 1.04)
                S = lambda u, v, k=0.: ((q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v) * (1 + k / RB_OUT)
                if a == 0 and hidden(q): continue
                for u, v in ((0, 0), (.5, 0), (0, .5), (.5, .5)):
                    if mid_ and np.linalg.norm(S(u + .25, v + .25)[:2]) < 1.3: continue
                    p = [S(u, v), S(u + .5, v), S(u + .5, v + .5), S(u, v + .5)]; M.raw(p, unit(p), [(u * 2.4, v * 2.4), (u * 2.4 + 1.2, v * 2.4), (u * 2.4 + 1.2, v * 2.4 + 1.2), (u * 2.4, v * 2.4 + 1.2)], [[0, 1, 2], [0, 2, 3]], 'skytile', c)
                if not mid_ and (i + j) % 2 == 0 and g.random() > .04: p = [S(.252, .502, .012), S(.748, .502, .012), S(.748, .748, .012), S(.252, .748, .012)]; M.raw(p, unit(p), [(0, 0), (1.2, 0), (1.2, .6), (0, .6)], [[0, 1, 2], [0, 2, 3]], 'skylens', np.ones(3) * g.uniform(.85, 1.1))
    ph = WIN['x'] / RB; c0 = np.array([np.cos(ph), np.sin(ph), 0.]); 
    def hidden(q): m = q.mean(0); f_ = np.arctan2(m[1], m[0]) - ph; return m[0] > 0 and abs(f_ * RB) < WIN['b'] + .6 and abs(m[2] - WIN['y']) < WIN['b'] + .6
    H0 = hidden
    def both(P, a, sg): f(P, a, sg)
    hid = H0; f.__globals__['hidden'] = hid; grid(RB_OUT, n, both)
    for s in (-1, 1): R9 = Mesh(); R9.tube([(np.cos(q) * 9.5, np.sin(q) * 9.5, s * 59.42) for q in np.linspace(0, 2 * np.pi, 97)[:-1]], .07, 'steel', 10, closed=True); M.add(R9)
    for s in (-1, 1): C = Mesh(); C.disc((0, 0, 0), 3.2, 'tilew', 32, up=1, r0=1.6); M.add(C, mat(p=(0, 0, 59.55)) if s > 0 else mat(np.diag([1, -1, -1.]), (0, 0, -59.55)))
    return M
if __name__ == '__main__':
    import time
    for k in range(2): t = time.time(); M = cell(k); print('cell', k, M.tris, M.k, round(time.time() - t, 1))
    t = time.time(); M = skin(); print('skin', M.tris, M.k, round(time.time() - t, 1), len(tower_steps()))
