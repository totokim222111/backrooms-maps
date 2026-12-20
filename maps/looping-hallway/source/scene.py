"""One hallway three times over: as it was, as it is, and under red lamps. Run by gamekit/convert.py."""
import math
from bl import *
PX, PY, BX = 8.2, 3.6, 4.; h = .68; H = 2.5      # one pass of the hallway; BX is the bathroom door
def wall(g):
    u = g.add(g.x, g.y); n = g.noise(g.P, 1.3, 5); f = g.noise(g.P, 24, 3); st = g.ramp(g.m('SINE', g.mul(u, 2 * math.pi / .105)), .2, .9)
    c = g.mix(g.mul(st, .30), rgb('A79A78'), rgb('8E7F5E')); c = g.mix(g.mul(g.ramp(n, .48, .72), .55), c, rgb('5D4D35'))
    run = g.noise(g.vec(g.mul(u, 5), 0., g.mul(g.z, .4)), 1.4, 4); c = g.mix(g.mul(g.mul(g.ramp(run, .5, .72), g.ramp(g.z, 1.2, 2.5)), .6), c, rgb('4A3B27'))
    return dict(col=c, rough=.75, normal=g.bump(f, .2, .004))
def planks(g):
    r = g.m('FLOOR', g.m('DIVIDE', g.y, .11)); i = g.white(g.vec(r, g.m('FLOOR', g.add(g.m('DIVIDE', g.x, 1.3), g.mul(g.white(g.vec(r, 1., 2.)), 5))), 0.))
    gr = g.noise(g.vec(g.mul(g.x, 2.5), g.mul(g.y, 34), i), 2., 5); c = g.mix(gr, rgb('22130A'), rgb('573219')); c = g.mix(g.mul(i, .4), c, rgb('1C0F08')); j = g.ramp(g.pp(g.y, .055), .0035, .001)
    return dict(col=g.mix(j, c, rgb('070403')), rough=g.add(.22, g.mul(g.noise(g.P, 3, 4), .3)), normal=g.bump(g.sub(gr, g.mul(j, 2.)), .2, .003))
def paint(g):
    n = g.noise(g.P, 5, 5); return dict(col=g.mix(g.mul(g.ramp(n, .5, .75), .6), rgb('CFC6AE'), rgb('7E6F52')), rough=.5, normal=g.bump(g.noise(g.vec(g.mul(g.x, 6), g.mul(g.y, 6), g.z), 6, 3), .12, .002))
def ceil(g):
    n = g.noise(g.P, 1.1, 5); return dict(col=g.mix(g.mul(g.ramp(n, .52, .66), .6), rgb('B5AB91'), rgb('5F4E35')), rough=.9, normal=g.bump(g.noise(g.P, 40, 2), .2, .003))
WA, FL, PA, CE = pbr('wall', wall), pbr('planks', planks), pbr('paint', paint), pbr('ceil', ceil)
FR = flat('frame', '1E130C', .35); BRS = flat('brass', '8E6C33', .3, 1.); PLA = flat('plastic', '14110F', .4); SIL = flat('tiles', '8D968F', .2)
def photo(g):
    ob = g.obj(); x, y, z = g.sep(ob); n = g.noise(ob, 5, 4); w = g.sub(z, .02); r = g.m('SQRT', g.add(g.mul(x, x), g.mul(w, w)))
    return dict(col=g.mix(g.ramp(g.add(r, g.mul(n, .12)), .06, .17), rgb('1D1812'), rgb('8A7A5C')), rough=.12)
PH = pbr('photo', photo); RED, _ = glow('red', (1., .04, .02), 5.)
seg = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '5': 'afgcd', '9': 'abcdfg'}
def digits(txt, m, par):
    x = 0
    for ch in txt:
        if ch == ':':
            boxes('dig', [(0, x + .006, z, -.002, x + .013, z + .008) for z in (.022, .046)], m, 0, par); x += .022; continue
        w, t_ = .030, .006
        S = dict(a=(0, .070, w, .076), b=(w - t_, .038, w, .076), c=(w - t_, 0, w, .038), d=(0, 0, w, t_), e=(0, 0, t_, .038), f=(0, .038, t_, .076), g=(0, .035, w, .041))
        boxes('dig', [(0, x + S[k][0], S[k][1], -.002, x + S[k][2], S[k][3]) for k in seg[ch]], m, 0, par); x += .042
T = .1; DOORS = {}; BATH = {}; LAMPS = {}; solid = []
for k in range(0, 3):
    o = empty('copy', (k * PX, k * PY, 0)); st = k % 3; y1 = PY + h
    W = [(0, -h - T, 0, 7.18 + T, -h, H), (7.18, -h, 0, 7.18 + T, PY - h, H), (7.18, PY - h - T, 0, PX, PY - h, H), (0, h, 0, BX - .42, h + T, H), (BX + .42, h, 0, 5.82, h + T, H), (BX - .42, h, 2.04, BX + .42, h + T, H),
         (5.82 - T, h + T, 0, 5.82, y1, H), (5.82 - T, y1, 0, PX, y1 + T, H), (PX - T, PY - h, 0, PX, PY - .45, H), (PX - T, PY + .45, 0, PX, y1, H), (PX - T, PY - .45, 2.04, PX, PY + .45, H)]
    boxes('walls', W, WA, 0, o); solid += [(a + k*PX, b + k*PY, c, d + k*PX, e + k*PY, f) for a, b, c, d, e, f in W]
    s = .014
    boxes('skirt', [(0, -h, 0, 7.18, -h + s, .13), (7.18 - s, -h, 0, 7.18, PY - h, .13), (7.18 - s, PY - h, 0, PX - T, PY - h + s, .13), (0, h, 0, BX - .5, h - s, .13), (BX + .5, h, 0, 5.82 + s, h - s, .13), (5.82, h, 0, 5.82 + s, y1, .13), (5.82, y1, 0, PX - T, y1 - s, .13),
        (0, -h, H - .06, 7.18, -h + .03, H), (7.18 - .03, -h, H - .06, 7.18, PY - h, H), (0, h, H - .06, 5.82, h - .03, H), (5.82, h, H - .06, 5.85, y1, H), (5.82, y1, H - .06, PX - T, y1 - .03, H)], PA, 0, o)
    boxes('case', [(BX - .50, h, 0, BX - .42, h - .02, 2.12), (BX + .42, h, 0, BX + .50, h - .02, 2.12), (BX - .50, h, 2.04, BX + .50, h - .02, 2.12)]
          + [(x, PY + a, 0, x + .02, PY + b, 2.12) for x in (PX - T - .02, PX) for a, b in ((-.53, -.45), (.45, .53))] + [(x, PY - .53, 2.04, x + .02, PY + .53, 2.12) for x in (PX - T - .02, PX)], PA, 0, o)
    boxes('floor', [(0, -h, -.1, 7.18, h, 0), (5.82, h, -.1, 7.18, y1, 0), (7.18, PY - h, -.1, PX, y1, 0)], FL, 0, o); boxes('ceil', [(0, -h, H, 7.18, h, H + .1), (5.82, h, H, 7.18, y1, H + .1), (7.18, PY - h, H, PX, y1, H + .1)], CE, 0, o)
    def leaf(w, par, loc, side):
        e = empty('hinge', loc, 0, par); boxes('leaf', [(-.02, 0, .01, .02, side * w, 2.03)], PA, .003, e)
        boxes('pan', [(q * .02, side * .12, z0, q * .028, side * (w - .12), z1) for q in (-1, 1) for z0, z1 in ((.18, .85), (1.05, 1.88))], PA, .006, e)
        for q in (-1, 1):
            b = lathe('knob', [(0, 0), (.02, 0), (.024, .012), (.01, .03)], (0, 0, 0), BRS, 16, e); b.location = (q * .045, side * (w - .06), .98); b.rotation_euler[1] = math.pi / 2
        return e
    DOORS[k] = leaf(.9, o, (PX - T / 2, PY + .45, 0), -1)
    boxes('bathroom', [(BX - .9, h + T, -.02, BX + 1.2, h + 2.2, 0), (BX - .9, h + 2.2, 0, BX + 1.2, h + 2.3, H), (BX - 1., h + T, 0, BX - .9, h + 2.3, H), (BX + 1.2, h + T, 0, BX + 1.3, h + 2.3, H), (BX - 1, h + T, 2.4, BX + 1.3, h + 2.3, 2.5)], SIL, 0, o)
    lathe('basin', [(.02, .0), (.06, .02), (.06, .62), (.22, .74), (.25, .84), (.22, .84), (.12, .76), (0, .74)], (BX + .35, h + 1.9, 0), SIL, 24, o)
    BATH[k] = empty('bdoor', (BX - .42, h + T * .5, 0), -math.pi / 2, o); leaf(.84, BATH[k], (0, 0, 0), 1)
    # console at the first corner: clock, radio; framed photographs
    c = empty('console', (7.18, 0, 0), 0, o)
    boxes('table', [(-.30, -.42, .74, -.01, .42, .775), (-.28, -.40, .64, -.02, .40, .74)] + [(x, y, 0, x + .035, y + .035, .74) for x in (-.29, -.05) for y in (-.41, .375)], FR, .004, c)
    ck = empty('clock', (-.20, .12, .775), 0, c); boxes('cbox', [(0, -.11, 0, .09, .09, .105)], PLA, .008, ck)
    dg = empty('dg', (-.003, .075, .014), 0, ck); digits('23:59', RED, dg); dg.scale = (1, -1, 1)
    boxes('radio', [(-.21, -.34, .775, -.08, -.08, .93)], FR, .012, c); boxes('grille', [(-.214, -.32 + i * .016, .79, -.21, -.312 + i * .016, .915) for i in range(9)], BRS, 0, c); ring('dial', (-.213, -.125, .86), .022, .005, BRS, 'x', c); tube('aerial', [(-.1, -.1, .93), (-.12, .02, 1.28)], .0025, BRS, 6, c)
    rr = np.random.default_rng(5)
    for x, y, z, w_, t_, d in [(1.3, -h, 1.55, .17, .22, 'S'), (1.95, -h, 1.5, .13, .17, 'S'), (2.75, -h, 1.6, .2, .15, 'S'), (4.9, -h, 1.55, .16, .21, 'S'), (7.18, 0, 1.62, .24, .30, 'E'), (1.6, h, 1.55, .19, .15, 'N'), (2.5, h, 1.5, .14, .19, 'N'), (7.18, 2.1, 1.55, .17, .22, 'E'), (5.82, 1.5, 1.55, .15, .2, 'W'), (5.82, 2.4, 1.52, .19, .15, 'W')]:
        rz = {'S': 0, 'N': math.pi, 'E': math.pi / 2, 'W': -math.pi / 2}[d]; tilt = rr.uniform(-28, 28) if st == 2 else rr.uniform(-1, 1); e = empty('pic', (x, y, z), rz, o); i = empty('tilt', (0, 0, 0), 0, e); i.rotation_euler[1] = math.radians(tilt)
        boxes('fr', [(-w_, 0, -t_, w_, .022, -t_ + .025), (-w_, 0, t_ - .025, w_, .022, t_), (-w_, 0, -t_, -w_ + .025, .022, t_), (w_ - .025, 0, -t_, w_, .022, t_)], FR, .003, i); boxes('ph', [(-w_ + .02, .004, -t_ + .02, w_ - .02, .010, t_ - .02)], PH, 0, i)
    # lamps: one hangs over the corner, one in the second leg, one by the door we came from
    col = (1., .70, .40) if st != 2 else (1., .10, .05); pw = {0: 46, 1: 34, 2: 34}[st]; L = []
    for x, y, ln, e_ in ((6.5, 0.02, .55, 1.), (6.5, 2.9, .28, .7), (2.1, 0, .28, .62)):
        p = empty('lamp', (x, y, H), 0, o); tube('wire', [(0, 0, 0), (0, 0, -ln)], .004, PLA, 6, p); lathe('shade', [(.02, -ln), (.05, -ln - .02), (.13, -ln - .10), (.135, -ln - .11)], (0, 0, 0), BRS, 24, p)
        bm, be = glow('bulb', col, 14 if st != 2 else 9); shade_only(lathe('bulb', [(0, -ln - .10), (.025, -ln - .085), (.032, -ln - .055), (.015, -ln - .02)], (0, 0, 0), bm, 16, p)); q = point('light', (0, 0, -ln - .16), pw * e_, col, .05, p); L.append((p, q, be, pw * e_))
    LAMPS[k] = L
