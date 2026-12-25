"""room 6: sound. A concert hall over our heads: the seats, the boxes and the organ hang from what was its floor; we walk among the chandeliers"""
from make import *
from bays import bay, sign, GAS, FLU
from things import pipe, CH_LAMPS, sm
def build():
    R = Room(6); bay(R, 6, 'B'); g = np.random.default_rng(16); m = Mesh(); X0, Y0, Y1, ZF = 12.6, 4.5, 41.4, -16.2; R.par.update(shadow=(.42, 1.5), amb=(.060, .044, .032), air=.006, haze=(.034, .024, .015)); W = dict(step=.7)
    # ceiling (our floor): a path of chess squares, beside it plaster with gilt mouldings
    m.panel((-1.8, Y1, H), (3.6, 0, 0), (0, Y0 - Y1, 0), 'chess', uv=(0, 0, 3.6, Y1 - Y0), step=.45)
    for sx in (-1, 1): a, b = sorted((sx * 1.8, sx * X0)); m.panel((a, Y1, H), (b - a, 0, 0), (0, Y0 - Y1, 0), 'plaster', (1.15, 1.05, .85), **W)
    CY = np.arange(Y0 + 4.5, Y1 - 3, 6.6)
    for sx in (-1, 1):
        mould(m, 'dado', [(sx * 1.86, Y0, H), (sx * 1.86, Y1, H)] if sx > 0 else [(sx * 1.86, Y1, H), (sx * 1.86, Y0, H)], 'gilt', up=(0, 0, -1), k=1.6) 
        for y in CY: cx = sx * 6.6; [m.add(Mesh().lathe([(r, 0), (r + .03, .05), (r + .08, .07), (r + .13, .05), (r + .16, 0)], 'gilt', 72), T(cx, y, H) @ rot(180, 'x')) for r in (.9, 2.4)]; [m.add(Mesh().bev((1.05, -.05, 0), (2.35, .05, .045), 'gilt', .02), T(cx, y, H) @ rot(180, 'x') @ rot(a, 'z')) for a in np.arange(0, 360, 30)]
    # side walls with boxes in two rows, the wall behind them red
    m.panel((-X0, Y0, ZF), (0, Y1 - Y0, 0), (0, 0, H - ZF), 'plaster', (.62, .13, .085), **W); m.panel((X0, Y1, ZF), (0, Y0 - Y1, 0), (0, 0, H - ZF), 'plaster', (.62, .13, .085), **W)
    wallh(m, (X0, Y0, ZF), (-2 * X0, 0, 0), (0, 0, H - ZF), [(X0 - 2.7, -ZF, X0 + 2.7, H - ZF + 1)], 'plaster', .7, (.62, .13, .085)); wallh(m, (-X0, Y1, ZF), (2 * X0, 0, 0), (0, 0, H - ZF), [(X0 - 2.7, -ZF, X0 + 2.7, H - ZF + 1)], 'mahog', .7)
    for z in (-6.0, -10.8):
        for sx in (-1, 1):
            b = sx * (X0 - 2.6); m.panel((min(b, sx * X0), Y0, z), (2.6, 0, 0), (0, Y1 - Y0, 0), 'carpet', (.9, .25, .2), **W); m.panel((min(b, sx * X0), Y1, z - .4), (2.6, 0, 0), (0, Y0 - Y1, 0), 'plaster', (1.15, 1.05, .85), **W); ya, yb = (Y0, Y1) if sx < 0 else (Y1, Y0); m.panel((b, ya, z - .4), (0, yb - ya, 0), (0, 0, 1.35), 'plaster', (1.25, 1.15, .95), **W); m.panel((b - (-sx) * -.0 + sx * .10, yb, z), (0, ya - yb, 0), (0, 0, .95), 'velvet', **W); m.bev((min(b, b + sx * .16) - .06, Y0, z + .93), (max(b, b + sx * .16) + .06, Y1, z + 1.03), 'velvet', .04, step if False else (1, 1, 1))
            for zz, k in ((z - .38, 1.6), (z + .78, 1.5)): mould(m, 'dado', [(b, ya, zz), (b, yb, zz)], 'gilt', k=k)
            for y in np.arange(Y0 + 1.5, Y1, 3.0): m.add(Mesh().lathe(sm([(.34, 0), (.30, .05), (.20, .08), (.10, .13), (.001, .15)], 120), 'gilt', 28), mat(None, (b, y, z + .25)) @ rot(90 * -sx, 'y')); q = Mesh(); q.bev((min(sx * X0, sx * (X0 - 1.25)), y + 1.45, z), (max(sx * X0, sx * (X0 - 1.25)), y + 1.55, z + 2.5), 'velvet', .03); m.add(q); m.bev((min(sx * X0, sx * (X0 - 1.3)), y + 1.43, z + 2.48), (max(sx * X0, sx * (X0 - 1.3)), y + 1.57, z + 2.56), 'gilt', .02)
            for y in np.arange(Y0 + 1.5, Y1 - 1, 3.0): [R.at('seat', b + sx * 1.1, y + d_, z, 90 * sx * -1 if False else (-90 if sx > 0 else 90)) for d_ in (-.45, .45)]; R.put('tulip', mat(None, (sx * X0, y, z + 2.2)) @ rot(90 * -sx, 'z'))
    # pillars from the floor to the ceiling
    for y in np.arange(Y0 + 3., Y1, 6.):
        for sx in (-1, 1): x = sx * (X0 - 2.75); m.lathe(sm([(.52, ZF), (.52, ZF + .5, 1), (.38, ZF + .6), (.33, ZF + 1.2), (.30, H - 1.2), (.34, H - 1.1), (.46, H - .6), (.62, H - .35, 1), (.62, H)], 12), 'marble', 32, o=(x, y, 0), c=(1., .95, .88)); [m.lathe([(r, z_), (r + .05, z_ + .05), (r, z_ + .10)], 'gilt', 32, o=(x, y, 0)) for r, z_ in ((.37, ZF + .95), (.31, H - 1.32), (.33, -2.))]
    for x0, x1 in ((-9.6, -6.6), (-6.2, -3.4), (3.4, 6.2), (6.6, 9.6)):
        for z0, z1 in ((-14.6, -10.4), (-9.8, -5.6), (-5.0, -.8), (-.3, 2.6)): mould(m, 'arch', [(x1, Y0, z0), (x1, Y0, z1), (x0, Y0, z1), (x0, Y0, z0)][::-1], 'gilt', up=(0, 1, 0), closed=True, k=1.4)
    for sx in (-1, 1):
        for y in np.arange(Y0 + 1.5, Y1, 3.0):
            for z0, z1 in ((-9.6, -7.0), (-4.8, -2.2), (-.9, 2.4)): q = [(sx * X0, y - 1.05, z0), (sx * X0, y - 1.05, z1), (sx * X0, y + 1.05, z1), (sx * X0, y + 1.05, z0)]; mould(m, 'arch', q if sx < 0 else q[::-1], 'gilt', up=(-sx, 0, 0), closed=True, k=1.1)
    # the floor above us, rows of seats, an aisle
    m.panel((-X0, Y0, ZF), (2 * X0, 0, 0), (0, Y1 - Y0, 0), 'plank', **W); m.box((-.9, Y0 + 1, ZF), (.9, Y1 - 7, ZF + .012), 'carpet', (.9, .25, .2), step=.6, drop='z-')
    for y in np.arange(Y0 + 2.2, Y1 - 8.6, 1.08):
        for x in np.r_[-np.arange(1.3, 8.7, .60)[::-1], np.arange(1.3, 8.7, .60)]: R.put('seat', rot(180, 'z', (x, y, ZF)), tint=tuple(np.ones(3) * g.uniform(.8, 1.1)))
    # the stage and the organ
    ys = Y1 - 6.; m.box((-9.6, ys, ZF), (9.6, Y1, ZF + 1.1), 'plank', step=.7, drop='z-'); m.bev((-9.7, ys - .08, ZF + 1.06), (9.7, ys + .06, ZF + 1.16), 'gilt', .02); yo = Y1 - 1.5; zo = ZF + 1.1; m.box((-7.8, yo, zo), (7.8, Y1, zo + 3.0), 'mahog', step=.6); m.bev((-8.0, yo - .15, zo + 3.0), (8.0, Y1, zo + 3.25), 'gilt', .04)
    for i in range(41):
        u = (i - 20) / 20; x = u * 7.4; tw = np.cos(u * np.pi * 2.5) * .5 + .5; r = .10 + .085 * tw; L = 3.6 + 5.4 * tw * (1 - .35 * abs(u)) + 1.2 * (1 - abs(u)); q = Mesh(); pipe(q, x, yo - .02 + .25 * (i % 2), zo + 3.25, r, L, 'steel' if i % 5 else 'brass'); m.add(q)
    for x in (-7.8, -3.0, 3.0, 7.8): m.bev((x - .16, yo - .2, zo + 3.2), (x + .16, yo + .3, zo + 12.2), 'mahog', .03); m.add(Mesh().lathe(sm([(.001, .7), (.10, .6), (.22, .3), (.16, .1), (.24, .0), (.001, 0)][::-1], 60), 'gilt', 28), T(x, yo + .05, zo + 12.2))
    for i in range(3): m.box((-.8, yo - 1.0 + i * .16, zo + .80 + i * .10), (.8, yo - .84 + i * .16, zo + .84 + i * .10), 'white', step=.4)
    m.box((-1.0, yo - .8, zo), (1.0, yo, zo + .8), 'mahog'); m.box((-1.0, yo - .5, zo + 1.12), (1.0, yo, zo + 1.9), 'mahog'); m.bev((-.6, yo - 1.9, zo), (.6, yo - 1.5, zo + .5), 'mahog', .02)
    R.add(m); [R.at('chair', x, ys + y, zo, a) for x, y, a in ((-4, 1.6, 20), (-2.6, 1.2, 10), (2.6, 1.2, -10), (4., 1.6, -20), (-5.4, 2.4, 30), (5.4, 2.4, -30))]
    # chandeliers: hung from the ceiling, so they stand up around us
    K = 2.5
    for y in CY:
        for sx in (-1, 1): R.put('chandelier', T(sx * 6.6, y, H) @ np.diag([K, K, K, 1.])); R.ball((sx * 6.6, y, H - 1.2 * K), .85, GAS, 30.)
    for y in np.arange(Y0 + 2.4, Y1 - 1, 4.4):
        for sx in (-1, 1): R.at('chandelier', sx * 2.45, y, H, 0, .62) if False else None
    for i in range(16): x, y, z = g.uniform(-8, 8), g.uniform(8, 34), g.uniform(-9, .5); R.loose.append((f'sheet{i % 3}', T(x, y, z), g.uniform(0, 6.28)))
    sign(R, 'SILENCE', 2.0, (0, 9.6, -.2), True, 'sign', 'iron', chain=H, th=.02); R.at('pawns_w', -1.35, 14.0, ZF, 0, 2.0)
    R.frame(T(0, Y1 + BD, 0)); bay(R, 7, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
