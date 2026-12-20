"""Two flights of a stone stair with torches, pictures and a rug, and the two doors. Run by gamekit/convert.py."""
import math
from bl import *
RUN, RISE, NS = .32, .16, 14; PX, PZ = RUN * NS, RISE * NS; W = 1.75; HT = 4.3      # one period is 14 steps
def brick(g, a, b, h=.30, w=.62, joint=.012):
    """coursed stone in wall coordinates; a horizontal, b vertical"""
    row = g.m('FLOOR', g.m('DIVIDE', b, h)); o = g.mul(g.fr(g.mul(row, .5)), w); c = g.m('FLOOR', g.m('DIVIDE', g.add(a, o), w)); e = g.m('MINIMUM', g.pp(g.add(a, o), w / 2), g.pp(b, h / 2)); j = g.ramp(e, joint, joint * .4); return g.white(g.vec(c, row, 3.)), j
def stone(g):
    v = g.sub(g.z, g.mul(g.x, RISE / RUN)); id, j = brick(g, g.add(g.x, g.y), g.z); n = g.noise(g.P, 9, 5); big = g.noise(g.P, .7, 3); c = g.mix(id, rgb('8C8676'), rgb('ACA48F')); c = g.mix(g.mul(g.ramp(n, .45, .75), .35), c, rgb('6A6455')); c = g.mix(g.mul(g.ramp(big, .5, .75), .35), c, rgb('5E5A4E')); c = g.mix(g.mul(j, .75), c, rgb('3A372F'))
    c = g.mix(g.mul(g.ramp(v, 3.1, 4.2), .4), c, rgb('2E2B26')); return dict(col=c, rough=.82, normal=g.bump(g.sub(g.add(n, g.mul(id, .5)), g.mul(j, 2.2)), .5, .012))
def step(g): n = g.noise(g.P, 12, 4); c = g.mix(g.ramp(n, .35, .7), rgb('A79E88'), rgb('857D6A')); return dict(col=c, rough=.6, normal=g.bump(n, .25, .004))
def rug(g):
    f = g.noise(g.P, 230, 2, .7); e = g.m('ABSOLUTE', g.y); gold = g.mul(g.ramp(e, .715, .73), g.ramp(e, .80, .785)); wear = g.mul(g.noise(g.P, 3, 4), g.ramp(e, .6, .1)); c = g.mix(g.ramp(f, .3, .7), rgb('8E1013'), rgb('C11C1C')); c = g.mix(g.mul(g.ramp(wear, .45, .7), .4), c, rgb('6B1714')); c = g.mix(gold, c, rgb('C9992F'))
    return dict(col=c, rough=.95, normal=g.bump(f, .5, .006))
def wood(g): n = g.noise(g.vec(g.mul(g.x, 3), g.mul(g.y, 22), g.mul(g.z, 2)), 2.2, 5); return dict(col=g.mix(g.ramp(n, .3, .7), rgb('3A2212'), rgb('6A4323')), rough=.45, normal=g.bump(n, .3, .004))
ST, SP, RG, WD = pbr('stone', stone), pbr('step', step), pbr('rug', rug), pbr('wood', wood); GOLD = flat('gold', 'D5A22E', .25, 1.); IRON = flat('iron', '1B1917', .45, .8); DARK = flat('dark', '030303', .9)
FLM, FLE = glow('flame', (1., .56, .18), 22.)
def liquid(g):      # the picture is a still surface that could ripple
    a = g.value(0., 'amp'); ph = g.value(0., 'phase'); ob = g.obj(); x, y, z = g.sep(ob); r = g.m('SQRT', g.add(g.mul(x, x), g.mul(z, z))); w = g.mul(g.m('SINE', g.sub(g.mul(r, 30), ph)), g.m('EXPONENT', g.mul(r, -1.3))); sky = g.mix(g.ramp(z, -.5, .6), rgb('2C4A6E'), rgb('86A6C4')); n = g.noise(ob, 2.2, 4); sky = g.mix(g.mul(g.ramp(n, .45, .7), .5), sky, rgb('B9C6CF'))
    return dict(col=sky, rough=.08, spec=.8, normal=g.bump(g.mul(w, a), 1., .06))
K = range(0, 2); paints = {}
sb, rb = [], []
for i in range(0, NS * 2):
    x = i * RUN; z = i * RISE; sb.append((x, -W - .1, z - .5, x + RUN + .02, W + .1, z)); sb.append((x - .022, -W - .1, z - .035, x + .03, W + .1, z - .001)); rb.append((x - .032, -.82, z - RISE - .001, x + .008, .82, z + .012)); rb.append((x - .032, -.82, z - .002, x + RUN + .01, .82, z + .012))
off = empty('flight', (0, 0, 0))
boxes('steps', sb, SP, .008, off); boxes('rug', rb, RG, 0, off)
def slope(name, y0, y1, h0, h1, m, y=0):
    y0, y1 = sorted((y0, y1))      # a band that follows the flight
    x0, x1 = 0., 2 * PX; z = lambda x: x / RUN * RISE; v = [(x, y, z(x) + h) for x in (x0, x1) for y in (y0, y1) for h in (h0, h1)]; f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)]; return mesh(name, v, f, m)
for s in (-1, 1): slope('wall', s * W, s * (W + .4), -1.2, HT + .6, ST); slope('string', s * (W - .05), s * W, -.02, .30, WD); slope('rail', s * (W - .03), s * W, .93, 1.0, WD)
slope('roof', -W - .4, W + .4, HT, HT + .4, ST)
for k in K:
    x = k * PX; z = k * PZ; b = []
    for s in (-1, 1): b += [(x - .16, s * W, z - .5, x + .16, s * (W - .20), z + HT + .4)]
    n = 10; pts = [(-W + .12 + (2 * W - .24) * i / n) for i in range(n + 1)]
    for a0, a1 in zip(pts, pts[1:]): m_ = (a0 + a1) / 2; h = HT - .95 + .80 * math.sqrt(max(0, 1 - (m_ / W) ** 2)); b.append((x - .16, a0, z + h, x + .16, a1, z + HT + .5))
    boxes('rib', b, ST, .01)
    for s in (-1, 1):                    # torch brackets
        tx, tz = x + PX * .5, z + PZ * .5 + 2.05; tube('arm', [(tx, s * W, tz - .18), (tx, s * (W - .14), tz - .10), (tx, s * (W - .17), tz + .02)], .012, IRON); lathe('cup', [(0, 0), (.03, .0), (.055, .06), (.05, .07)], (tx, s * (W - .17), tz + .01), IRON); fl = lathe('flame', [(0, 0), (.022, .03), (.026, .07), (.014, .13), (0, .19)], (tx, s * (W - .17), tz + .06), FLM); shade_only(fl); point('fire', (tx, s * (W - .26), tz + .16), 30, (1., .62, .28), .07)
    s = 1 if k % 2 else -1; cx, cz = x + PX * .5 + 1.12, z + PZ * .5 + 2.65; LQ = pbr(f'liquid{k}', liquid); o = mesh('paint', [(-.52, 0, -.66), (.52, 0, -.66), (.52, 0, .66), (-.52, 0, .66)], [(0, 1, 2, 3)], LQ); o.location = (cx, s * (W - .03), cz); paints[k] = LQ
    for a in ((-.60, -.74, .60, -.64), (-.60, .64, .60, .74), (-.60, -.74, -.50, .74), (.50, -.74, .60, .74)): boxes('frame', [(cx + a[0], s * W, cz + a[1], cx + a[2], s * (W - .07), cz + a[3])], GOLD, .015)
def door(name, flip):
    """double door with a brass lozenge; stands across the flight"""
    e = empty(name); h = 2.75; L = []
    for s in (-1, 1):
        p = empty('leaf', (0, s * 1.1, 0), 0, e); boxes('leafb', [(-.04, 0 if s < 0 else -1.1, 0, .04, 1.1 if s < 0 else 0, h)], WD, .01, p); q = (0, 1.1) if s < 0 else (-1.1, 0)
        boxes('pan', [(flip * .04, q[0] + .14, .2 + i * .86, flip * .075, q[1] - .14, .9 + i * .86) for i in range(3)], WD, .02, p); boxes('bands', [(flip * .04, q[0], z_, flip * .06, q[1], z_ + .07) for z_ in (.08, .98, 2.52)], IRON, 0, p); L.append(p)
        ring('ring', (flip * .09, q[1] - .12 if s < 0 else q[0] + .12, 1.05), .07, .011, IRON, 'x', p)
    boxes('wallabove', [(-.2, -W, h, .2, W, HT + 1.5), (-.2, -W, -1, .2, -1.1, h), (-.2, 1.1, -1, .2, W, h), (-.32 if flip < 0 else -1.2, -W, -1.2, 1.2 if flip < 0 else .2, W, 0)], ST, 0, e); a = np.arange(4) * math.pi / 2 + math.pi / 2; r = np.where(np.arange(4) % 2, .15, .28)
    v = [(flip * .10, r[i] * math.cos(a[i]), 2.02 + r[i] * math.sin(a[i])) for i in range(4)] + [(flip * .17, 0, 2.02)]; mesh('lozenge', v, [(i, (i + 1) % 4, 4) for i in range(4)], GOLD, False, e); boxes('void', [(.25 * -flip, -1.2, -.2, 1.9 * -flip, 1.2, 2.9)], DARK, 0, e); return e, L
TOP, TL = door('top', -1); BOT, BL = door('bottom', 1)
