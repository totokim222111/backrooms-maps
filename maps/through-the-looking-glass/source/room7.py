"""room 7: colours. A glass house: we walk on its roof from inside, the garden hangs over us, and every colour is the one across the wheel"""
from make import *
from bays import bay, sign, GAS
SKY = (.62, .80, 1.)
def build():
    R = Room(7); bay(R, 7, 'B'); g = np.random.default_rng(21); m = Mesh(); X0, Y0, Y1, ZF = 11.7, 4.5, 40.5, -12.6; R.par.update(shadow=(.50, 1.4), amb=(.26, .31, .36), air=.007, haze=(.07, .10, .13), water=ZF + .42, caus=.4); W = dict(step=.75)
    # roof: panes over a bright sky, iron between them
    m.panel((-X0, Y1, H + .30), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'pane', (.050, .090, .165), step=2.)
    m.panel((-X0, Y1, H), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'glass', step=1.8)
    for x in np.arange(-X0, X0 + .01, .9): m.box((x - .022, Y0, H - .03), (x + .022, Y1, H + .02), 'paint', (1.1, 1.1, 1.05), step=2.)
    for y in np.arange(Y0, Y1 + .01, 1.8): m.box((-X0, y - .03, H - .036), (X0, y + .03, H + .021), 'paint', (1.1, 1.1, 1.05), step=2.)
    for y in np.arange(Y0, Y1 + .1, 5.4):                                        # big ribs with curled brackets
        yy = min(max(y, Y0 + .1), Y1 - .1); m.box((-X0, yy - .06, H - .34), (X0, yy + .06, H - .035), 'paint', (1.1, 1.1, 1.05), step=1.) if abs(yy - Y0) > .2 and abs(yy - Y1) > .2 else None
        for sx in (-1, 1): a = np.linspace(0, np.pi / 2, 16); m.tube(np.stack([sx * (X0 - 3.6 * (1 - np.sin(a))), 0 * a + yy, H - .3 - 3.6 * (1 - np.cos(a))], 1), .05, 'paint', 10, c=(1.1, 1.1, 1.05)); m.lathe([(.16, ZF), (.16, ZF + .4), (.10, ZF + .5), (.09, H - .3)], 'paint', 20, o=(sx * (X0 - .15), yy, 0), c=(1.1, 1.1, 1.05)); t = np.linspace(0, 2 * np.pi, 25)[:-1]; m.tube(np.stack([sx * (X0 - .75) + .5 * np.cos(t), 0 * t + yy, H - 1.05 + .5 * np.sin(t)], 1), .03, 'paint', 8, c=(1.1, 1.1, 1.05), closed=True)
    # sides: low wall, tall windows, light behind them
    for sx in (-1, 1):
        ya, yb = (Y0, Y1) if sx < 0 else (Y1, Y0); m.panel((sx * X0, ya, ZF), (0, yb - ya, 0), (0, 0, 1.2), 'brick', **W); m.box((min(sx * X0, sx * (X0 - .3)), Y0, ZF + 1.2), (max(sx * X0, sx * (X0 - .3)), Y1, ZF + 1.32), 'stone', step=1.); m.panel((sx * (X0 + .3), ya, ZF + 1.2), (0, yb - ya, 0), (0, 0, H - ZF), 'pane', (.040, .074, .140), step=2.); m.panel((sx * X0, ya, ZF + 1.2), (0, yb - ya, 0), (0, 0, H - ZF - 1.2), 'glass', step=2.)
        for y in np.arange(Y0, Y1 + .01, .9): m.box((sx * X0 - .03, y - .02, ZF + 1.2), (sx * X0 + .03, y + .02, H), 'paint', (1.1, 1.1, 1.05), step=2.)
        for z in np.arange(ZF + 3.1, H, 1.9): m.box((sx * X0 - .031, Y0, z - .02), (sx * X0 + .031, Y1, z + .02), 'paint', (1.1, 1.1, 1.05), step=2.)
    wallh(m, (X0, Y0, ZF), (-2 * X0, 0, 0), (0, 0, H - ZF), [(X0 - 2.7, -ZF, X0 + 2.7, H - ZF + 1)], 'brick', .75); wallh(m, (-X0, Y1, ZF), (2 * X0, 0, 0), (0, 0, H - ZF), [(X0 - 2.7, -ZF, X0 + 2.7, H - ZF + 1)], 'brick', .75)
    # the ground: chess path in the middle, beds, lawns, hedges
    P = 1.8; m.panel((-P, Y0, ZF), (2 * P, 0, 0), (0, Y1 - Y0, 0), 'chess', uv=(0, 0, 2 * P, Y1 - Y0), **W); m.panel((-X0, 21.6, ZF + .004), (2 * X0, 0, 0), (0, 1.8, 0), 'chess', uv=(0, 0, 2 * X0, 1.8), **W)
    for sx in (-1, 1):
        for a, b in ((Y0, 21.6), (23.4, Y1)): x = min(sx * P, sx * X0); m.panel((x, a, ZF - .002), (X0 - P, 0, 0), (0, b - a, 0), 'grass', **W); [m.box((min(sx * P, sx * (P + .12)), a, ZF), (max(sx * P, sx * (P + .12)), b, ZF + .10), 'stone', step=1.)]
        for i, y in enumerate((8.6, 14.0, 19.0, 26.4, 31.6, 37.2)): R.at(f'tree{(i + (sx > 0)) % 3}', sx * g.uniform(6.6, 7.8), y + g.uniform(-.6, .6), ZF, g.uniform(0, 360), g.uniform(.92, 1.15))
        for y in np.arange(Y0 + 1.6, Y1 - 1, 2.4): (abs(y - 22.5) > 1.6) and R.at('hedge', sx * 2.55, y, ZF, 90)
        for y in np.arange(Y0 + 2., Y1 - 1, 2.4): (abs(y - 22.5) > 1.8) and R.at('rosebush', sx * 3.7, y, ZF, g.uniform(0, 360), g.uniform(.95, 1.25))
        for _ in range(9): y = g.uniform(Y0 + 1, Y1 - 1); (abs(y - 22.5) > 2.2) and R.at('bush0', sx * g.uniform(9.2, 10.8), y, ZF, g.uniform(0, 360), g.uniform(.9, 1.5))
        [R.at('lawn', sx * (P + .12 + .5 + i), y, ZF, 90 * g.integers(4)) for i in range(9) for y in np.arange(Y0 + .5, Y1, 1.) if not 21.1 < y < 23.9]
    # a fountain where the paths cross: its water goes up to the roof, which is down to us
    f = Mesh(); f.lathe(sm_([(1.9, 0), (1.9, .10, 1), (1.72, .14), (1.70, .40), (1.86, .46), (1.90, .56, 1), (1.62, .56, 1), (1.58, .10)]), 'stone', 72); f.disc((0, 0, .11), 1.6, 'mosaic', 48); f.disc((0, 0, .42), 1.60, 'water', 64); f.lathe(sm_([(.34, .1), (.22, .5), (.16, 1.1), (.30, 1.35), (.80, 1.55), (.92, 1.68, 1), (.86, 1.68, 1), (.3, 1.55), (.001, 1.5)]), 'stone', 56); f.disc((0, 0, 1.62), .84, 'water', 48); f.lathe(sm_([(.10, 1.5), (.08, 2.0), (.16, 2.15), (.42, 2.32), (.46, 2.38, 1), (.40, 2.38), (.001, 2.25)]), 'stone', 40); m.add(f, T(0, 22.5, ZF))
    z = np.linspace(2.3, H - ZF - .05, 50); t = (z - 2.3) / (z[-1] - 2.3); r = .10 + .10 * np.exp(-t * 9) + .34 * t ** 3; a = np.linspace(0, 2 * np.pi, 41); q = Mesh(); PP = np.stack([np.stack([(rr * (1 + .1 * np.sin(4 * a + zz))) * np.cos(a), (rr * (1 + .1 * np.sin(4 * a + zz))) * np.sin(a), 0 * a + zz], 1) for rr, zz in zip(r, z)]); k = (np.arange(49)[:, None] * 41 + np.arange(40)).ravel(); q.raw(PP.reshape(-1, 3), np.tile(np.stack([np.cos(a), np.sin(a), 0 * a], 1), (50, 1)), np.stack(np.broadcast_arrays(a[None] * .3, z[:, None]), -1).reshape(-1, 2), np.concatenate([np.stack([k, k + 1, k + 42], 1), np.stack([k, k + 42, k + 41], 1)]), 'flow', (.9, 1, 1)); m.add(q, T(0, 22.5, ZF))
    R.add(m)
    for y, a in ((Y0, 180), (Y1, 0)):                                             # ivy on both end walls
        for i in range(110):
            x, z = g.uniform(-11, 11), ZF + 14.5 * g.random() ** 2.4; k = g.uniform(.8, 1.9)
            if abs(x) < 3.9 and z > -1.4: continue
            R.put('bush0', mat(None, (x, y, z)) @ rot(a, 'z') @ rot(90, 'x') @ rot(g.uniform(0, 360), 'z') @ np.diag([k, k, k * .20, 1.]))
    for x in (-7.8, 0, 7.8):
        for y in (9.9, 16.2, 28.8, 35.1): R.rect((x, y, H + .02), (3.2, 0, 0), (0, -2.6, 0), SKY, 9.)
    for x, y in ((-1.35, 12.2), (1.35, 17.6), (-1.35, 28.), (1.35, 33.)): R.at('pawns_w', x, y, ZF, 0, 1.8)
    R.at('kings_r', -1.2, 37.2, ZF, 0, 2.4); R.at('queens_r', 1.2, 37.2, ZF, 0, 2.4); R.at('teatable', 0, 26.6, ZF, 0, 1.); R.at('chair', .95, 26.6, ZF, -90); R.at('chair', -.95, 26.6, ZF, 90); R.at('teapot', 0, 26.6, ZF + .745)
    sign(R, 'THE GARDEN', 2.6, (0, 8.8, -.5), True, 'sign', 'iron', chain=H - .03, th=.02); sign(R, 'PLEASE STAY ON THE PATH', 2.6, (0, 30.6, -.5), True, 'sign', 'iron', chain=H - .03, th=.02)
    R.frame(T(0, Y1 + BD, 0)); bay(R, 8, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
def sm_(p):
    from things import sm; return sm(p, 30)
