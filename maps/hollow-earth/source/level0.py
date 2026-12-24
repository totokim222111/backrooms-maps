"""level0.py: shell C, a yellow office on the inside of a drum. drum() -> mesh, skin() -> the ball of glass bricks that lights the pool"""
import numpy as np
from kit import *; from dim import RC, ZC, RC_OUT, stand
from pool import grid, side
L = 2 * np.pi * RC; HC = 2.75                                              # flat: x 0 .. L round the drum, y -10 .. 10, z up
OPEN = 52.                                                                 # rooms with a ceiling up to here, then the open floor
WALLS = [(4, -10, 4, -3.2), (4, -1.6, 4, 3.4), (4, 5.0, 4, 10), (4, 2.2, 13, 2.2), (14.6, 2.2, 22, 2.2), (13, 2.2, 13, 6.2), (13, 7.6, 13, 10), (8.5, -2.2, 21, -2.2), (8.5, -2.2, 8.5, -6.4), (15, -10, 15, -5), (21, -2.2, 21, -7.4), (22, 2.2, 22, 7.8), (26, -10, 26, -1.2), (26, .6, 26, 4.5), (26, 4.5, 34, 4.5), (30, -4.4, 40, -4.4), (30, -4.4, 30, -8.2), (36, 1.2, 36, 10), (36, 1.2, 43, 1.2), (40, -4.4, 40, -1.0), (47, -10, 47, -3.0), (47, 3.6, 47, 10), (52, -10, 52, -4.6), (52, -2.4, 52, 2.4), (52, 4.6, 52, 10), (61, -10, 61, -6.2), (61, 6.4, 61, 10), (70, 5.6, 77, 5.6), (74, -10, 74, -7.), (80, -6.2, 85.2, -6.2)]
def wall(M, x0, y0, x1, y1, h=HC, t=.14):
    a, b = np.array((min(x0, x1), min(y0, y1), 0.)), np.array((max(x0, x1), max(y0, y1), 0.)); k = np.array((0, t / 2, 0)) if y0 == y1 else np.array((t / 2, 0, 0)); M.box(a - k, b + k + Z * h, 'wallpaper', step=.5, drop='z-'); e = .012; k2 = k + np.where(k > 0, e, 0); M.box(a - k2, b + k2 + Z * .095, 'trim', step=.5, drop='z-')
    if h > 2: M.box(a - k2, b + k2 + Z * h, 'trim', drop='z-x+x-y+y-', step=.5)
def ceiling(M, x0, x1, y0, y1, seed=0, holes=()):
    """hung ceiling: tiles below, lamps in it, tin boxes and dust on top"""
    g = np.random.default_rng(seed); n, m = int(round((x1 - x0) / 1.2)), int(round((y1 - y0) / 1.2)); dx, dy = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            x, y = x0 + i * dx, y0 + j * dy
            if (i, j) in holes: continue
            lamp = i % 2 == 1 and j % 2 == 0; c = np.ones(3) * g.uniform(.9, 1.03); c = c * (.80, .68, .45) if g.random() < .025 else c; M.panel((x, y + dy, HC), (dx, 0, 0), (0, -dy, 0), 'ceil', c, .6); M.panel((x, y, HC + .03), (dx, 0, 0), (0, dy, 0), 'beige', np.ones(3) * g.uniform(.62, .8), .6)
            if lamp: M.panel((x + .02, y + dy * .75, HC - .012), (dx - .04, 0, 0), (0, -dy * .5, 0), 'lens', np.ones(3) * g.uniform(.9, 1.05), .6); M.box((x + .02, y + dy * .25, HC + .03), (x + dx - .02, y + dy * .75, HC + .13), 'steel', (1.4, 1.4, 1.4), .6, 'z-')
    for a, b, p, q in ((x0, x1, y0, y0), (x0, x1, y1, y1), (x0, x0, y0, y1), (x1, x1, y0, y1)): M.box((a - .03, p - .03, HC - .02), (b + .03, q + .03, HC + .05), 'grid', step=.5)
    for j in range(m + 1): M.box((x0, y0 + j * dy - .012, HC - .006), (x1, y0 + j * dy + .012, HC), 'grid', step=.6, drop='z+')
    for i in range(n + 1): M.box((x0 + i * dx - .012, y0, HC - .006), (x0 + i * dx + .012, y1, HC), 'grid', step=1.2, drop='z+')
    for y in np.arange(y0 + 1.6, y1, 3.6): M.tube([(x, y, HC + .42) for x in np.linspace(x0 + .3, x1 - .3, int((x1 - x0) / .6))], .16, 'steel', 12, (1.3, 1.3, 1.3))
def standlamp(): M = Mesh(); M.lathe([(.16, 0), (.16, .03), (.02, .05), (.02, 1.95)], 'steel', 14); M.box((-.62, -.09, 1.95), (.62, .09, 2.02), 'steel', (1.5, 1.5, 1.5)); M.panel((-.60, .075, 1.946), (1.2, 0, 0), (0, -.15, 0), 'lens', step=.3); M.panel((-.60, -.075, 2.024), (1.2, 0, 0), (0, .15, 0), 'lens', step=.3); return M
def cabinet(): M = Mesh(); M.bev((-.23, -.31, 0), (.23, .31, 1.32), 'beige', .008); [M.bev((-.215, -.325, .03 + i * .32), (.215, -.305, .33 + i * .32), 'beige', .006, (1.05, 1.05, 1.05)) or M.bev((-.06, -.345, .20 + i * .32), (.06, -.322, .222 + i * .32), 'steel', .004) for i in range(4)]; return M
def drum():
    F = Mesh(); F.panel((0, -ZC, 0), (L, 0, 0), (0, 2 * ZC, 0), 'carpet', step=.42)
    for w in WALLS: wall(F, *w)
    for x0, x1, y0, y1, sd in ((4, 16, -10, 10, 1), (26, 47, -10, 4.5, 2), (36, 52, 1.2, 10, 3)): ceiling(F, x0, x1 if sd != 3 else 47, y0, y1 if sd != 3 else 10, sd, {(6, 9), (7, 9), (12, 3)} if sd == 1 else {(9, 5)})
    for x0, x1, sk in ((17.2, 25.6, 0), (53.6, 88.4, 1)):                     # open floor: the frame of a ceiling without tiles, only lamps in it
        for x in np.arange(x0, x1 + .01, 1.2):
            for y0, y1 in ((-9.6, -3.6), (3.6, 9.6)): F.box((x - .012, y0, HC - .02), (x + .012, y1, HC + .02), 'grid', step=1.2)
        for y in (*np.arange(-9.6, -3.5, 1.2), *np.arange(3.6, 9.7, 1.2)): F.box((x0, y - .012, HC - .02), (x1, y + .012, HC + .02), 'grid', step=.6)
        for i, x in enumerate(np.arange(x0, x1 - 1., 2.4)):
            for y in (-8.4, -6., -3.6 - 1.2, 3.6, 6., 8.4): F.panel((x + .02, y + .9, HC - .025), (1.16, 0, 0), (0, -.6, 0), 'lens', step=.6); F.box((x + .02, y + .3, HC - .02), (x + 1.18, y + .9, HC + .09), 'steel', (1.4, 1.4, 1.4), .6, 'z-'); F.panel((x + .02, y + .3, HC + .092), (1.16, 0, 0), (0, .6, 0), 'lens', (.45, .45, .45), step=.6)
        for x in np.arange(x0, x1 + .01, 4.8):
            for y in (-9.6, -3.6, 3.6, 9.6): F.tube([(x, y, z) for z in np.linspace(0, HC, 4)], .022, 'steel', 8, (1.2, 1.2, 1.2), caps=False)
    for s in (-1, 1):                                                       # the round end walls: paper that runs together at the axis
        W = Mesh(); nx = 180
        for z0, z1, n in ((0, 6., 10), (6., 11., 10), (11., RC - 1.3, 8)):
            u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, n + 1)); P = np.stack([u.ravel() * L, 0 * u.ravel(), z0 + v.ravel() * (z1 - z0)], 1); k = (np.arange(n)[:, None] * (nx + 1) + np.arange(nx)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + nx + 2], 1), np.stack([k, k + nx + 2, k + nx + 1], 1)]); W.raw(P, -Y, P[:, [0, 2]], I, 'wallpaper')
        W.box((0, -.014, 0), (L, 0, .095), 'trim', step=.5, drop='z-'); B = bend(W, RC); F_ = side(np.eye(4), s, ZC); (E if s < 0 else E2).append((B, F_))
    M = bend(F, RC)
    for q in (E, E2): [M.add(b, w) for b, w in q]
    for s in (-1, 1): T = Mesh(); T.panel((-np.pi * 1.3, -.05, 0), (2 * np.pi * 1.3, 0, 0), (0, 8.1, 0), 'wallpaper', step=.15); T.box((-np.pi * 1.3, -.06, 0), (np.pi * 1.3, .02, .05), 'trim', step=.15); [T.box((-.25 + a * 1.3, 1.2 + b, .0), (.25 + a * 1.3, 1.5 + b, .02), 'lens', step=.12, drop='z-') for a in (-2., 1.1) for b in (0, 3., 5.6)]; M.add(bend(T, 1.3), side(np.eye(4), s, ZC))
    for x, y, a in ((56.5, -7.5, 20), (58, 7.6, -30), (66, -8.4, 0), (67.5, 8.2, 60), (79, -8.8, 10), (80, 8.6, -20), (86, 7.8, 40), (1.5, -7.5, 90), (49.6, 0., 90)): M.add(standlamp(), stand(x / RC, -y, RC, np.radians(a)))
    for x, y, a in ((4.4, 8.9, 90), (4.4, 8.4, 90), (15.4, -9.0, 90), (61.4, -8.8, 90), (61.4, -8.3, 90), (71., 5.95, 0), (71.5, 5.95, 0), (72., 5.95, 0)): M.add(cabinet(), stand(x / RC, -y, RC, np.radians(a)))
    return M
E, E2 = [], []
def skin(n=56):
    M = Mesh(); g = np.random.default_rng(4)
    def f(P, a, sg):
        for i in range(n):
            for j in range(n):
                q = np.array([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]); m = q.mean(0)
                if a == 2 and np.linalg.norm(m[:2]) < 1.84: continue
                k = .90; p = (m + (q - m) * k) * (1 + .035 / RC_OUT); N = unit(q); c = np.ones(3) * g.uniform(.72, 1.12) * np.array((g.uniform(.94, 1.), 1., g.uniform(.97, 1.03))); M.raw(p, N, [(0, 0), (1, 0), (1, 1), (0, 1)], [[0, 1, 2], [0, 2, 3]], 'gbrick', c); V = np.concatenate([q, p]); I = [x for e in range(4) for x in ([e, (e + 1) % 4, 4 + (e + 1) % 4], [e, 4 + (e + 1) % 4, 4 + e])]; M.raw(V, np.concatenate([N, N]), 0, I, 'gmortar')
    grid(RC_OUT, n, f)
    for s in (-1, 1): C = Mesh(); C.lathe([(1.36, .10), (1.36, .16), (2.2, .10), (2.25, -.12)][::-1], 'chrome', 120); M.add(C, mat(p=(0, 0, 17.95)) if s > 0 else mat(np.diag([1, -1, -1.]), (0, 0, -17.95)))
    return M
if __name__ == '__main__':
    import time; t = time.time(); M = drum(); print('drum', M.tris, M.k, round(time.time() - t, 1)); t = time.time(); M = skin(); print('skin', M.tris, M.k, round(time.time() - t, 1))
