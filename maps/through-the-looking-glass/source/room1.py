"""room 1: letters. The other half of the drawing room, then a reading room eleven metres high"""
from make import *
from bays import drawing, bay, sign, doorwall, GAS, FLU
def build():
    R = Room(1); drawing(R, 'B'); doorwall(R, 5.34); R.par.update(amb=(.06, .045, .03), air=.004, haze=(.040, .030, .018)); X0, Y0, Y1, HH = 7.2, 5.4, 34.2, 11.6; m = Mesh()
    m.panel((-X0, Y0, 0), (2 * X0, 0, 0), (0, Y1 - Y0, 0), 'chess', step=.6, uv=(0, 0, 2 * X0, Y1 - Y0)); W3 = dict(step=.7)
    wallh(m, (X0, Y0, 0), (-2 * X0, 0, 0), (0, 0, HH), [(X0 - 2.7, 0, X0 + 2.7, H)], 'plaster', .6); wallh(m, (-X0, Y1, 0), (2 * X0, 0, 0), (0, 0, HH), [(X0 - 2.7, 0, X0 + 2.7, H)], 'plaster', .6); m.panel((-X0, Y0, 0), (0, Y1 - Y0, 0), (0, 0, HH), 'plaster', **W3); m.panel((X0, Y1, 0), (0, Y0 - Y1, 0), (0, 0, HH), 'plaster', **W3)
    # coffered ceiling with a long skylight
    nx, ny = 6, 12; dx, dy = 2 * X0 / nx, (Y1 - Y0) / ny; m.panel((-X0, Y1, HH + .45), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'plaster', (.9, .8, .62), step=.8)
    for i in range(nx + 1): x = -X0 + i * dx; m.bev((x - .11, Y0, HH), (x + .11, Y1, HH + .46), 'mahog', .02); m.box((x - .16, Y0, HH + .33), (x + .16, Y1, HH + .46), 'mahog')
    for j in range(ny + 1): y = Y0 + j * dy; m.bev((-X0, y - .11, HH + .004), (X0, y + .11, HH + .46), 'mahog', .02); m.box((-X0, y - .16, HH + .334), (X0, y + .16, HH + .46), 'mahog')
    for i in range(nx):
        for j in range(ny): m.add(Mesh().lathe([(.001, -.10), (.05, -.09), (.10, -.05), (.20, -.03), (.26, 0)], 'gilt', 20), T(-X0 + (i + .5) * dx, Y0 + (j + .5) * dy, HH + .45))
    # storeys of books, galleries with railings
    LV = [(0., 3.55), (3.75, 7.15), (7.35, 10.9)]; g = np.random.default_rng(11)
    for lv, (z0, z1) in enumerate(LV):
        k = (z1 - z0) / 2.55; nb = int((Y1 - Y0 - 1.2) // (1.2 * k + .16)); st = (Y1 - Y0) / nb
        for sx in (-1, 1):
            for j in range(nb):
                y = Y0 + (j + .5) * st; R.put(f'case{g.integers(5)}', rot(90 if sx < 0 else -90, 'z', (sx * (X0 - .34 * k - .02), y - (.6 * k if sx < 0 else -.6 * k), z0), k) if False else rot(90 if sx < 0 else -90, 'z', (sx * (X0 - .34 * k - .02), y + (-.6 * k if sx < 0 else .6 * k), z0), k), tint=tuple(np.ones(3) * g.uniform(.85, 1.15)))
            for j in range(nb + 1): y = Y0 + j * st; m.bev((min(sx * X0, sx * (X0 - .34 * k - .10)), y - .09, z0), (max(sx * X0, sx * (X0 - .34 * k - .10)), y + .09, z1 + .02), 'mahog', .015, (.9, .9, .9))
            if lv:
                a, b = sx * X0, sx * (X0 - 1.75); m.bev((min(a, b), Y0, z0 - .20), (max(a, b), Y1, z0 - .02), 'mahog', .02, (.85, .85, .85)); mould(m, 'arch', [(b, Y0, z0 - .20), (b, Y1, z0 - .20)] if sx < 0 else [(b, Y1, z0 - .20), (b, Y0, z0 - .20)], 'gilt', up=(0, 0, 1), k=1.6, flip=False); m.panel((min(a, b), Y0, z0 - .0195), (abs(a - b), 0, 0), (0, Y1 - Y0, 0), 'plank', step=.7)
                xr = b + sx * .06; m.tube([(xr, Y0, z0 + 1.0), (xr, Y1, z0 + 1.0)], .028, 'mahog', 12); m.tube([(xr, Y0, z0 + .10), (xr, Y1, z0 + .10)], .014, 'iron', 8); m.tube([(xr, Y0, z0 + .86), (xr, Y1, z0 + .86)], .010, 'iron', 8)
                for y in np.arange(Y0 + .16, Y1, .16): m.tube([(xr, y, z0 - .02), (xr, y, z0 + 1.0)], .008, 'iron', 6, caps=False)
                for y in np.arange(Y0 + .08, Y1 - .1, .32): t = np.linspace(0, 2 * np.pi, 15); m.tube(np.stack([0 * t + xr, y + .08 + .07 * np.cos(t), z0 + .48 + .07 * np.sin(t)], 1), .006, 'iron', 6, closed=False)
                for y in np.arange(Y0, Y1 + .1, st): m.bev((xr - .035, min(max(y, Y0 + .04), Y1 - .04) - .035, z0 - .02), (xr + .035, min(max(y, Y0 + .04), Y1 - .04) + .035, z0 + 1.12), 'mahog', .008)
                for y in np.arange(Y0 + st, Y1 - .1, st): t = np.linspace(0, np.pi / 2, 12); m.tube(np.stack([a - sx * (.35 + 1.25 * np.sin(t)), 0 * t + y, z0 - .20 - .95 * np.cos(t) ** 1.], 1), .05, 'iron', 8)
    # end walls: pilasters and a clock-less frieze
    for y, sg in ((Y0, 1), (Y1, -1)):
        for x in (-6.9, -3.15, 3.15, 6.9): m.bev((x - .28, min(y, y + sg * .16), 0), (x + .28, max(y, y + sg * .16), HH - .3), 'mahog', .02); m.bev((x - .36, min(y, y + sg * .22), 0), (x + .36, max(y, y + sg * .22), .5), 'mahog', .02); m.bev((x - .36, min(y, y + sg * .24), HH - .6), (x + .36, max(y, y + sg * .24), HH - .2), 'mahog', .03)
        m.bev((-X0, min(y, y + sg * .20), H + .08), (X0, max(y, y + sg * .20), H + .42), 'mahog', .02); m.bev((-X0, min(y, y + sg * .30), H + .40), (X0, max(y, y + sg * .30), H + .50), 'mahog', .03)
        for x0, x1 in ((-6.6, -3.45), (3.45, 6.6)): panelling(m, (x0, y + sg * .02, 0) if sg < 0 else (x1, y + sg * .02, 0), (x1 - x0, 0, 0) if sg < 0 else (x0 - x1, 0, 0), 3.2, 1.05)
    # the page: eight metres of a poem, hung in the middle; and its signs
    PW = 4.8; yp, zp = 19.8, 4.35
    for sg in (-1, 1): m.panel((-sg * PW / 2 * -1 if sg > 0 else -PW / 2, yp + sg * .03, zp), (-PW if sg > 0 else PW, 0, 0), (0, 0, PW), 'page', uv=(1, 0, 0, 1), step=.4)
    m.box((-PW / 2, yp - .029, zp), (PW / 2, yp + .029, zp + PW), 'paper', drop='y-y+'); [m.lathe([(.001, -PW / 2 - .22), (.10, -PW / 2 - .2), (.10, -PW / 2 - .1), (.055, -PW / 2 - .06), (.055, PW / 2 + .06), (.10, PW / 2 + .1), (.10, PW / 2 + .2), (.001, PW / 2 + .22)], 'gilt', 28, o=(0, yp, z), ax=(Y, Z, X)) for z in (zp - .03, zp + PW + .03)]; [m.tube([(x, yp, zp + PW), (x, yp, HH + .1)], .012, 'brass', 8) for x in (-1.9, 1.9)]
    R.add(m)
    for t, w, c in (('READING ROOM', 2.8, (0, 8.4, 5.6)), ('SILENCE', 1.9, (-2.6, 14.4, 4.0)), ('A — F', 1.5, (-4.9, 11.4, 3.0)), ('G — M', 1.5, (4.9, 16.6, 3.0)), ('N — S', 1.5, (-4.9, 22.8, 3.0)), ('T — Z', 1.5, (4.9, 27.0, 3.0)), ('SILENCE', 1.9, (2.6, 25.2, 4.0))): sign(R, t, w, c, True, 'sign', 'iron', chain=HH, th=.02)
    for x, y, a in ((-3.6, 10.2, 0), (3.6, 10.2, 0), (-3.6, 14.4, 0), (3.6, 14.4, 0), (-3.6, 25.2, 0), (3.6, 25.2, 0), (-3.6, 29.4, 0), (3.6, 29.4, 0)):
        R.at('readingtable', x, y, 0, 90); [R.at('desklamp', x, y + d_, .771, 90) and R.ball((x, y + d_, 1.05), .05, GAS, .7) for d_ in (-.62, .62)]; [R.at('chair', x + s * .82, y + d_, 0, -90 * s + g.uniform(-14, 14)) for s in (-1, 1) for d_ in (-.62, .62) if g.random() < .8]
        for _ in range(4): R.at(f'book{g.integers(6)}', x + g.uniform(-.35, .35), y + g.uniform(-1.1, 1.1), .772, g.uniform(0, 360))
        R.at('openbook', x + g.uniform(-.2, .2), y + g.uniform(-.35, .35), .775, 90 + g.uniform(-20, 20)); R.at(f'sheet{g.integers(3)}', x + g.uniform(-.3, .3), y + g.uniform(-1, 1), .772, g.uniform(0, 360))
    for y in (10.8, 17.4 - .6, 23.4, 29.4):
        for x in (-2.9, 2.9): m2 = Mesh().tube([(x, y, HH + .1), (x, y, 7.6)], .010, 'brass', 8); R.add(m2); R.put('chandelier', T(x, y, 7.65) @ np.diag([1.35, 1.35, 1.35, 1.])); R.ball((x, y, 7.65 - 1.25), .55, GAS, 15.)
    for sx in (-1, 1):                                                            # ladders and stacks of books on the floor
        for y in (12.2, 24.4): l = Mesh(); [l.bev((x - .025, -.03, 0), (x + .025, .03, 3.7), 'mahog', .006) for x in (-.24, .24)]; [l.tube([(-.24, 0, z), (.24, 0, z)], .016, 'mahog', 8) for z in np.arange(.3, 3.6, .3)]; R.add(l, rot(90 if sx < 0 else -90, 'z', (sx * (X0 - 1.45), y, 0)) @ rot(-14, 'x'))
        for i in range(9):
            x, y = sx * g.uniform(1.6, 2.5), g.uniform(Y0 + 3, Y1 - 1); zz = 0.
            for q in range(g.integers(3, 12)): n = int(g.integers(6)); R.at(f'book{n}', x + g.normal(0, .012), y + g.normal(0, .012), zz, g.normal(0, 14) + 90 * (i % 2)); zz += (.035, .028, .045, .022, .04, .03)[n]
    for x, y, n, a in ((-5.0, 18.6, 'kings_w', 0), (5.0, 21.0, 'knights_w', 160)): R.at(n, x, y, 0, a, 2.0)
    R.frame(T(0, Y1 + BD, 0)); bay(R, 2, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
