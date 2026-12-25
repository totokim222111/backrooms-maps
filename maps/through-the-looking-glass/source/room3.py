"""room 3: water. A bath hall where the water goes up: pillars of water out of the pool into the ceiling, a stream that climbs the stairs, drops that leave the pool"""
from make import *
from bays import bay, sign, GAS, FLU
POOL = (.92, 1., .93)
def build():
    R = Room(3); bay(R, 3, 'B'); X0, Y0, Y1, HH = 8.1, 4.5, 37.8, 9.0; YS, YE, UP = 27.9, 32.4, 2.7; WL, BOT = -.14, -1.35; m = Mesh(); g = np.random.default_rng(9); R.par.update(amb=(.16, .185, .165), air=.006, haze=(.11, .135, .12), water=WL, caus=1.)
    W = dict(step=.6); cw = (1.06, 1.05, .98)
    # deck: a chessboard walk down the middle, edges of tiles, pools left and right
    m.panel((-1.8, Y0, 0), (3.6, 0, 0), (0, YS - Y0, 0), 'chess', uv=(0, 0, 3.6, YS - Y0), **W); LX = [(-X0, -X0 + .6), (X0 - .6, X0)]
    m.panel((-X0, Y0, 0), (X0 - 1.8, 0, 0), (0, .9, 0), 'tilew', c=cw); m.panel((1.8, Y0, 0), (X0 - 1.8, 0, 0), (0, .9, 0), 'tilew', c=cw)
    for sx in (-1, 1):
        a, b = sorted((sx * 1.8, sx * X0)); y0, y1 = Y0 + .9, YS; m.panel((a, y0, BOT), (b - a, 0, 0), (0, y1 - y0, 0), 'tilew', c=cw, **W); m.panel((a, y0, WL), (b - a, 0, 0), (0, y1 - y0, 0), 'water', step=1.2)
        m.panel((b, y0, BOT), (a - b, 0, 0), (0, 0, -BOT), 'tilew', c=cw, **W); m.panel((a, y1, BOT), (b - a, 0, 0), (0, 0, 2.7 - BOT) if False else (0, 0, -BOT), 'tilew', c=cw, **W); x = sx * 1.8; m.panel((x, y1 if sx < 0 else y0, BOT), (0, (y0 - y1) if sx < 0 else (y1 - y0), 0), (0, 0, -BOT), 'tilew', c=cw, **W) if False else m.panel((x, (y1 if sx < 0 else y0), BOT), (0, (y0 - y1) * (1 if sx < 0 else -1), 0), (0, 0, -BOT - .10), 'tilew', c=cw, **W)
        m.box((min(x, x - sx * .06), y0, -.10), (max(x, x + sx * .03), y1, .002), 'tilea', step=.6)
        for y in np.arange(y0 + 2.2, y1 - 1, 4.5): q = Mesh().disc((0, 0, 0), .20, 'poollamp', 32); q.lathe([(.20, .004), (.225, .012), (.235, .0)], 'steel', 32); m.add(q, mat(None, (x + sx * .004, y, -.72)) @ rot(90 * sx, 'y')); R.ball((x + sx * .10, y, -.72), .10, POOL, 2.2)
    # walls and ceiling with wells of light
    for sx in (-1, 1): o, a = ((-X0, Y0, BOT), (0, Y1 - Y0, 0)) if sx < 0 else ((X0, Y1, BOT), (0, Y0 - Y1, 0)); ho = [] if sx > 0 else [(32.4 - Y0, UP - BOT, 37.8 - Y0, UP + H - BOT)]; wallh(m, o, a, (0, 0, HH - BOT), ho if False else [], 'tilew', .6, cw); m.box((min(sx * X0, sx * (X0 - .02)), Y0, 2.1), (max(sx * X0, sx * (X0 - .02)), Y1, 2.3), 'tilea', step=.6)
    wallh(m, (X0, Y0, 0), (-2 * X0, 0, 0), (0, 0, HH), [(X0 - 2.7, -1, X0 + 2.7, H)], 'tilew', .6, cw); wallh(m, (-X0, Y1, UP), (2 * X0, 0, 0), (0, 0, HH - UP), [(X0 - 7.3, -1, X0 - 2.7, H + .02)], 'tilew', .6, cw)
    WE = [(sx * 4.95, y) for y in (9.0, 15.3, 21.6) for sx in (-1, 1)] + [(0, 12.2), (0, 18.5), (0, 24.8), (0, 35.1), (-5.2, 30.2), (5.2, 30.2)]; rw = 1.05; sq = 1.2
    wallh(m, (-X0, Y1, HH), (2 * X0, 0, 0), (0, Y0 - Y1, 0), [(x + X0 - sq, Y1 - y - sq, x + X0 + sq, Y1 - y + sq) for x, y in WE], 'tilew', .9, cw)
    for i, (x, y) in enumerate(WE):
        n = 48; a = np.linspace(0, 2 * np.pi, n + 1); c_ = np.stack([np.cos(a), np.sin(a)], 1); s_ = c_ / np.abs(c_).max(1, keepdims=True) * sq; P = np.concatenate([np.c_[c_ * rw, 0 * a], np.c_[s_, 0 * a]]) + [x, y, HH]; q = np.arange(n); I = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)]); m.raw(P, (0, 0, -1), P[:, :2], I, 'tilew', cw); cy = Mesh().lathe([(rw, 0), (rw, 1.3)], 'tilew', n, c=cw); cy.n = [-v for v in cy.n]; cy.i = [v[:, ::-1] for v in cy.i]; m.add(cy, T(x, y, HH)); q = Mesh().disc((0, 0, 0), rw, 'skylight', n, up=-1); m.add(q, T(x, y, HH + 1.3)); R.rect((x, y, HH + 1.29), (.88, 0, 0), (0, -.88, 0), (.90, 1., .92), 19. if i < 9 else 15.)
    # pillars of tiles along the walls of the walk
    for y in (12.15, 18.45, 24.75):
        for sx in (-1, 1): m.lathe([(.42, BOT), (.42, HH)], 'mosaic', 40, o=(sx * 7.0, y, 0), c=(.75, .95, .92)); m.lathe([(.55, HH - .35), (.60, HH - .25), (.60, HH)], 'tilew', 40, o=(sx * 7.0, y, 0))
    # the pillars of water: thin in the middle, spread out at the pool and in the well
    for i in range(6):
        x, y = WE[i]; z = np.linspace(WL, HH + 1.25, 60); t = (z - WL) / (HH + 1.25 - WL); r = .30 + .30 * np.exp(-t * 14) + .22 * np.exp(-(1 - t) * 9) + .035 * np.sin(t * 13 + i); a = np.linspace(0, 2 * np.pi, 49); P = np.stack([np.stack([x + (q * (1 + .08 * np.sin(5 * a + zz * .8 + i))) * np.cos(a), y + (q * (1 + .08 * np.sin(5 * a + zz * .8 + i))) * np.sin(a), 0 * a + zz], 1) for q, zz in zip(r, z)]); U = np.stack(np.broadcast_arrays(a[None] * .36, (z - WL)[:, None]), -1); N = np.stack([np.cos(a), np.sin(a), 0 * a], 1); k = (np.arange(59)[:, None] * 49 + np.arange(48)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 50], 1), np.stack([k, k + 50, k + 49], 1)]); m.raw(P.reshape(-1, 3), np.tile(N, (60, 1)), U.reshape(-1, 2), I, 'flow', (.80, 1, 1)); R.par.setdefault('foam', []).append((x, y))
    # stairs with a stream on each side that climbs
    ns = 15; rs, tr = UP / ns, (YE - YS) / ns
    for i in range(ns): y, z = YS + i * tr, i * rs; m.box((-1.8, y, z - .02), (1.8, YE + .02, z + rs), 'chess' if False else 'tilew', c=cw, drop='z-y+x-x+z+'); m.panel((-1.8, y, z + rs), (3.6, 0, 0), (0, tr, 0), 'chess', uv=(0, 23.4 + i * .9, 3.6, 24.3 + i * .9) if False else (0, i * tr, 3.6, (i + 1) * tr)); m.box((-1.8, y - .012, z + rs - .035), (1.8, y + .03, z + rs + .003), 'tilea')
    for sx in (-1, 1):
        a, b = sorted((sx * 1.8, sx * 2.1)); t = np.linspace(0, 1, 16)
        for (xa, xb) in (sorted((sx * 1.8, sx * 2.05)), sorted((sx * 4.2, sx * 4.45))):                       # the low walls that hold it
            pts = [(YS - .3, .55), (YS, .55), (YE, UP + .55), (YE + .3, UP + .55)]
            for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
                f = lambda x, y, z: (x, y, z); m.quad([f(xa, y0, z0), f(xb, y0, z0), f(xb, y1, z1), f(xa, y1, z1)], 'tilea'); m.quad([f(xb, y0, -.2), f(xb, y1, -.2), f(xb, y1, z1), f(xb, y0, z0)], 'tilew', cw); m.quad([f(xa, y1, -.2), f(xa, y0, -.2), f(xa, y0, z0), f(xa, y1, z1)], 'tilew', cw)
            y0, z0 = pts[0]; m.quad([f(xa, y0, -.4), f(xb, y0, -.4), f(xb, y0, z0), f(xa, y0, z0)], 'tilew', cw)
        xa, xb = sorted((sx * 2.05, sx * 4.2)); yy = [YS - .55, YS - .15, YS, *np.linspace(YS, YE, 31)[1:-1], YE, YE + .5]; zz = [WL - .02, .02, .10, *(np.linspace(0, UP, 31)[1:-1] + .12), UP + .10, UP - .05]; yy, zz = np.array(yy), np.array(zz); run = np.r_[0, np.cumsum(np.hypot(np.diff(yy), np.diff(zz)))]; nx = 14; xs = np.linspace(xa, xb, nx); P = np.stack([np.stack([xs, 0 * xs + y, z + .03 * np.sin(xs * 9 + y * 3)], 1) for y, z in zip(yy, zz)]); n0 = len(yy); k = (np.arange(n0 - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + nx + 1], 1), np.stack([k, k + nx + 1, k + nx], 1)]); N = tk.facen(P.reshape(-1, 3), I); U = np.stack(np.broadcast_arrays((xs - xa)[None], run[:, None]), -1); m.raw(P.reshape(-1, 3), N, U.reshape(-1, 2), I, 'flow', (.62, 1, 1)); m.quad([(xa, YS - .3, -.4), (xb, YS - .3, -.4), (xb, YE, UP - .02), (xa, YE, UP - .02)], 'mosaic', (.7, .95, .95)); m.panel((xa, YS - .3, BOT) if False else (xa, YS, -.4), (xb - xa, 0, 0), (0, 0, .4), 'tilew', cw)
        # the pool on the landing that the stream fills; beside it the hall wall
        xo = sx * 4.45; m.panel((min(xo, sx * X0), YS, 0), (X0 - 4.45, 0, 0), (0, 0, 2.7), 'tilew', c=cw, **W); m.panel((xo, YS if sx < 0 else YE, 0), (0, (YE - YS) * (1 if sx < 0 else -1), 0), (0, 0, 2.7), 'tilew', c=cw, **W); m.panel((min(xo, sx * X0), YS, 2.7), (X0 - 4.45, 0, 0), (0, YE - YS, 0), 'tilew', c=cw, **W)
    # landing
    m.panel((-2.7, YE, UP), (5.4, 0, 0), (0, Y1 - YE, 0), 'chess', uv=(0, 0, 5.4, Y1 - YE), **W); m.panel((2.7, YE, UP), (X0 - 2.7, 0, 0), (0, Y1 - YE, 0), 'tilew', c=cw, **W); m.panel((-X0, YE, UP - .001), (X0 - 2.7, 0, 0), (0, Y1 - YE, 0), 'tilew', c=cw, **W)
    for sx in (-1, 1):
        for y in np.arange(YE + .9, Y1, 1.2): pass
    # the way out stands on the landing like a house of its own
    q = Mesh(); q.box((-7.45, YE - .06, UP), (-2.7, YE - .015, UP + H + .22), 'tilew', c=cw, drop='z-y+', step=.6); q.box((-7.45, YE - .06, UP + H + .02), (-2.7, Y1, UP + H + .22), 'tilew', c=cw, drop='z-', step=.6); m.add(q); m.box((-2.72, YE - .02, UP + H), (-2.66, Y1, UP + H + .22), 'tilea', step=.6); m.box((-2.72, YE - .02, UP), (-2.66, YE + .06, UP + H), 'tilea'); m.box((-2.72, Y1 - .06, UP), (-2.66, Y1, UP + H), 'tilea')
    R.add(m); sign(R, 'NO DIVING', 1.7, (0, 11.2, 3.9), True, 'sign', 'steel', chain=HH, th=.02); sign(R, 'DEEP END', 1.7, (0, 21.0, 3.9), True, 'sign', 'steel', chain=HH, th=.02)
    for x, y in ((-1.35, 9.45), (1.35, 13.95), (-1.35, 18.45), (1.35, 22.95)): R.at('pawns_w', x, y, 0, 0, 1.05)
    R.at('kings_w', 1.35, 36.9 - .45, UP, 180, 1.4); R.at('knights_w', 2.2, 33.4, UP, 200, 1.3)
    for x, y, h in ((-6.0, 12.4, 20), (5.8, 18.0, 70), (-3.6, 19.5, 0), (3.3, 10.8, 40)): R.loose.append(('swimring', R.G @ T(x, y, WL + .05) @ rot(h, 'z'), 1.))
    # drops that leave the pool: place, how high, seconds, start, size
    for i in range(46): sx = -1 if i % 2 else 1; x, y = sx * g.uniform(2.1, 7.6), g.uniform(5.8, 27.4); (abs(abs(x) - 4.95) > .9 and R.par.setdefault('rain', []).append((x, y, WL, HH, g.uniform(3.2, 6.), g.uniform(0, 6), g.uniform(.011, .021))))
    R.frame(T(-7.2, 35.1, UP) @ rot(90, 'z')); bay(R, 4, 'A'); R.E = R.G.copy(); R.frame(); return R
