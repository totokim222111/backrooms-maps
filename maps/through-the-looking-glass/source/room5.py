"""room 5: down. Level 0 as it should be, but the way in turned us over: we walk on its ceiling, over the lamps. In the middle the floor is missing for four storeys, with a pool at the bottom, which is the top"""
from make import *
from bays import bay, sign, FLU, GAS
def build():
    R = Room(5); bay(R, 5, 'B'); g = np.random.default_rng(6); m = Mesh(); X0, Y0, YA, Y1, ZF = 9.9, 4.5, 13.5, 35.1, -13.2; R.par.update(shadow=(.42, 1.5), amb=(.30, .26, .15), air=.007, haze=(.100, .084, .048), water=ZF - .15, caus=1.)
    W = dict(step=.6); gal = (-3.96, -8.28); dep = 2.6
    # ceiling = what we walk on
    m.panel((-X0, Y1, H), (2 * X0, 0, 0), (0, Y0 - Y1, 0), 'ceil', uv=(0, 0, 2 * X0, Y1 - Y0), **W)
    for x in np.arange(-X0 + .3, X0, .6): m.box((x - .012, Y0, H - .006), (x + .012, Y1, H), 'grid', drop='z+')
    for y in np.arange(Y1, Y0 - .01, -.6): m.box((-X0, y - .012, H - .0061), (X0, y + .012, H), 'grid', drop='z+')
    # the near part: a floor with carpet, walls, furniture
    m.panel((-X0, Y0, 0), (2 * X0, 0, 0), (0, YA - Y0, 0), 'carpet', **W); wallh(m, (X0, Y0, 0), (-2 * X0, 0, 0), (0, 0, H), [(X0 - 2.7, -1, X0 + 2.7, H + 1)], 'damask', .6); m.box((-X0, YA - .02, -.36), (X0, YA + .10, .0), 'mahog', step=.6)
    for a, b, c, d_ in ((-6.0, 7.2, -5.7, 11.4), (-5.7, 7.2, -3.3, 7.5), (4.2, 8.4, 4.5, YA - .3), (4.5, 8.4, 7.2, 8.7)): m.box((a, b, 0), (c, d_, H), 'damask', drop='z-z+', step=.6); mould(m, 'skirt', [(a, b, 0), (a, d_, 0), (c, d_, 0), (c, b, 0)], 'paint', (.75, .7, .5), closed=True, k=.7, flip=True)
    rail(m, (-X0, YA + .04, 0), (X0, YA + .04, 0))
    # the walls of the shaft, floor by floor, with galleries
    for sx in (-1, 1): m.panel((sx * X0, Y0 if sx < 0 else Y1, ZF), (0, (Y1 - Y0) * -sx, 0), (0, 0, H - ZF), 'damask', **W)
    m.panel((X0, YA, ZF), (-2 * X0, 0, 0), (0, 0, -.36 - ZF), 'damask', **W); wallh(m, (-X0, Y1, ZF), (2 * X0, 0, 0), (0, 0, H - ZF), [(X0 - 2.7, -ZF, X0 + 2.7, H - ZF + 1)], 'damask', .6)
    for z in gal:
        for (a, b, c, d_) in ((-X0, YA, -X0 + dep, Y1), (X0 - dep, YA, X0, Y1), (-X0 + dep, YA, X0 - dep, YA + dep), (-X0 + dep, Y1 - dep, X0 - dep, Y1)): m.panel((a, b, z), (c - a, 0, 0), (0, d_ - b, 0), 'carpet', **W); m.panel((a, d_, z - .34), (c - a, 0, 0), (0, b - d_, 0), 'ceil', uv=(0, 0, c - a, d_ - b), **W)
        i0, i1, j0, j1 = -X0 + dep, X0 - dep, YA + dep, Y1 - dep
        for p0, p1 in (((i0, j0), (i1, j0)), ((i1, j0), (i1, j1)), ((i1, j1), (i0, j1)), ((i0, j1), (i0, j0))): e = unit(np.subtract(p1, p0)); n_ = np.array((-e[1], e[0])); P = [(*p0, z - .34), (*p1, z - .34)]; m.panel((*p1, z - .34), (*np.subtract(p0, p1), 0), (0, 0, .36), 'mahog', **W); rail(m, (*(p0 - n_ * .05 + e * .05), z), (*(p1 - n_ * .05 - e * .05), z))
        for sx in (-1, 1):                                                       # doors along the galleries, some of them open to a lit room
            for j, y in enumerate(np.arange(YA + 2.1, Y1 - 1.5, 3.0)):
                op = (j + (sx > 0) + (z < -5)) % 4 == 1; G = mat_(np.stack([(0, -sx * 1., 0), (sx * 1., 0, 0), (0, 0, 1)], 1), (sx * (X0 - .001), y, z)); q = Mesh(); mould(q, 'arch', [(-.50, 0, 0), (-.50, 0, 2.12), (.50, 0, 2.12), (.50, 0, 0)], 'mahog', up=(0, -1, 0)); q.panel((-.5, -.004, 0), (1, 0, 0), (0, 0, 2.12), 'mahog' if not op else 'pane', (.8, .8, .8) if not op else (.10, .085, .045)); q.add(Mesh().lathe([(.03, 0), (.028, .02), (.012, .03), (.026, .05), (.001, .07)], 'brass', 16), T(.38, -.004, 1.) @ rot(90, 'x')) if not op else None; m.add(q, G)
        for x, y, a in [(sx * (X0 - 1.3), g.uniform(YA + 3, Y1 - 3), g.uniform(0, 360)) for sx in (-1, 1) for _ in range(3)]: R.at(('chair', 'armchair', 'sidetable')[g.integers(3)], x, y, z, a)
        for sx in (-1, 1): R.at(f'case{g.integers(5)}', sx * (X0 - .36), g.uniform(18, 30), z, -90 * sx); R.at('pawns_w', sx * (X0 - 2.0), g.uniform(17, 31), z, 0, 1.6)
        for x, y in [(sx * (X0 - 1.3), y) for sx in (-1, 1) for y in (18.6, 29.4)]: R.put('panel', T(x, y, z - .34)); R.rect((x, y, z - .35), (.57, 0, 0), (0, -.27, 0), FLU, 9.)
    # the pool at the bottom
    px, py0, py1 = 6.3, YA + 3.6, Y1 - 3.6; bt = ZF - 1.6; F_ = [(-X0, YA, X0, py0), (-X0, py1, X0, Y1), (-X0, py0, -px, py1), (px, py0, X0, py1)]
    for a, b, c, d_ in F_: m.panel((a, b, ZF), (c - a, 0, 0), (0, d_ - b, 0), 'chess', uv=(a + X0, b - YA, c + X0, d_ - YA), **W)
    m.panel((-px, py0, bt), (2 * px, 0, 0), (0, py1 - py0, 0), 'tilew', **W); m.panel((-px, py0, ZF - .15), (2 * px, 0, 0), (0, py1 - py0, 0), 'water', step=1.2)
    for o, a in (((px, py0, bt), (-2 * px, 0, 0)), ((-px, py1, bt), (2 * px, 0, 0)), ((-px, py0, bt), (0, py1 - py0, 0)), ((px, py1, bt), (0, py0 - py1, 0))): m.panel(o, a, (0, 0, ZF - bt), 'tilew', **W)
    for a, b, c, d_ in ((-px - .3, py0 - .3, px + .3, py0), (-px - .3, py1, px + .3, py1 + .3), (-px - .3, py0, -px, py1), (px, py0, px + .3, py1)): m.box((a, b, ZF), (c, d_, ZF + .05), 'tilea', step=.6, drop='z-')
    for y in (py0 + 2.4, (py0 + py1) / 2, py1 - 2.4):
        for sx in (-1, 1): q = Mesh().disc((0, 0, 0), .22, 'poollamp', 32); m.add(q, mat(None, (sx * (px - .004), y, ZF - .85)) @ rot(-90 * sx, 'y')); R.ball((sx * (px - .12), y, ZF - .85), .11, (.92, 1., .93), 6.)
    R.add(m)
    # lamps under our feet
    for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
        for y in (6.0, 10.2, 15.0, 19.8, 24.6, 29.4, 33.6):
            on = (abs(x) < 5 or y > 12) and not ((x == -1.5 and y == 10.2) or (x == 4.5 and y == 24.6)); lit = on and (int(round((x + 7.5) / 3)) + int(round(y / 4.8))) % 2 == 0; R.put('panel', T(x, y, H), em=1. if on else .02); lit and R.rect((x, y, H - .008), (.57, 0, 0), (0, -.27, 0), FLU, 48. if y > 13 else 24.)
    for n, x, y, a, k in (('chair', -1.9, 6.0, 30, 1), ('chair', 2.2, 7.6, 140, 1), ('readingtable', 1.9, 10.6, 80, 1), ('armchair', -2.0, 9.2, 200, 1), ('low0', -5.35, 9.4, 90, 1), ('chair', -1.4, 12.2, 320, 1), ('sidetable', -2.9, 11.4, 0, 1), ('cupboard', 7.6, 5.1, 180, 1), ('pawns_w', .9, 12.6, 0, 1.05), ('chair', 7.4, 11.4, 40, 1)): R.at(n, x, y, 0, a, k)
    R.at('desklamp', 1.9, 10.3, .771, 80); R.at('teacup', 1.7, 10.9, .771); R.at('openbook', 2.0, 11.2, .775, 90)
    for x, y, h in ((-2.8, 20.4, 0), (3.4, 27.2, 50), (1.0, 22.8, 80)): R.loose.append(('swimring', T(x, y, ZF - .10) @ rot(h, 'z'), 1.))
    for x, y, k, n in ((-8.2, 24.3, 2.2, 'kings_w'), (8.2, 24.3, 2.2, 'queens_r')): R.at(n, x, y, ZF, 0, k)
    sign(R, 'KEEP OFF THE CEILING', 2.2, (0, 12.4, 2.55), True, 'signg', 'iron', chain=H, th=.02); m = Mesh(); plate(m, 'THIS WAY UP', 2.0, (-6.6, Y1 - .004, 1.6), True, 'sign', (0, -1, 0)); plate(m, 'THIS WAY UP', 2.0, (6.6, Y1 - .004, 1.6), True, 'sign', (0, -1, 0)); R.add(m)
    for i in range(18): x, y = g.uniform(-5.4, 5.4), g.uniform(py0 + .6, py1 - .6); R.par.setdefault('rain', []).append((x, y, ZF - .15, H, g.uniform(4., 7.), g.uniform(0, 7), g.uniform(.012, .022)))
    R.frame(T(0, Y1 + BD, 0)); bay(R, 6, 'A'); R.frame(); R.E = T(0, Y1 + BD, 0); return R
