"""Four hotel halls around a square, a short hall to a lift, and the corridor behind the lift doors. Run by gamekit/convert.py."""
import math
from bl import *
HW, H, LX, LY, T = 1.1, 2.7, 14., 7., .12       # half width, height, the lift at the end of the short hall, wall thickness
WOOD = (12.6, 15.4); TRIKE = (26.62, 13.5); D1, D2 = 8.6, 9.2      # bare parquet where the halls cross; two doors with the same number
# ---------- carpet
def hexes(n=512):                       # ogee lattice with a flower in every field
    y, x = np.mgrid[0:n, 0:n]; x = (x + .5) / n; y = (y + .5) / n; f = np.cos(2 * np.pi * x) + np.cos(2 * np.pi * y); c = np.zeros((n, n), int); c[np.abs(f) < .20] = 1; c[(np.abs(np.abs(f) - .52) < .055)] = 2
    for a, b, s in ((0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1), (.5, .5, 0)):
        u, v = (x - a) * np.sqrt(3), (y - b) * 3 * .62; r = np.hypot(u, v); t = np.arctan2(v, u); p = r - .20 * (.72 + .28 * np.cos(6 * t)); c[p < 0] = 2 if s else 1; c[r < .055] = 1 if s else 2
    return c
def _old(n=512):
    s3 = math.sqrt(3); W, V = s3, 3.; y, x = np.mgrid[0:n, 0:n]; x = (x + .5) / n * W; y = (y + .5) / n * V; best = np.full((n, n), 9.); cx = np.zeros((n, n)); cy = np.zeros((n, n))
    for j in range(-1, 4):
        for i in range(-1, 3):
            a, b = (i + (j % 2) * .5) * s3, j * 1.5; dx, dy = abs(x - a), abs(y - b); d = np.maximum(dx, dx * .5 + dy * s3 / 2) / (s3 / 2); m = d < best; best[m] = d[m]; cx[m] = (x - a)[m]; cy[m] = (y - b)[m]
    d = best; stem = (np.abs(cx) < .105) & (cy < 0); ring = (d > .40) & (d < .78); c = np.zeros((n, n), int)          # 0 brown 1 orange 2 red
    c[ring] = 1; c[d < .30] = 2; c[stem & (d > .30) & (d < .86)] = 0; c[(np.abs(cx) < .045) & (cy < 0) & (d > .22)] = 2; c[d > .90] = 1; return c
idx = hexes(); pal = np.array([rgb('36101A')[:3], rgb('B98532')[:3], rgb('1E5450')[:3]]); px = np.ones((512, 512, 4), np.float32); px[..., :3] = pal[idx]
HEX = bpy.data.images.new('hex', 512, 512, float_buffer=True, is_data=True); HEX.pixels.foreach_set(px.reshape(-1)); HEX.update(); HEX.pack()
def carpet(g):
    R = .36; c = g.image(HEX, g.vec(g.m('DIVIDE', g.y, R * math.sqrt(3)), g.m('DIVIDE', g.x, R * 3), 0.)); f = g.noise(g.P, 190, 2, .7); w = g.noise(g.P, .9, 4); wear = g.mul(g.ramp(w, .46, .70), .30)
    c = g.mix(g.mul(g.ramp(f, .62, .30), .35), c, rgb('1D0C08')); return dict(col=g.mix(wear, c, rgb('5A3A28')), rough=.95, sheen=.2, normal=g.bump(f, .6, .008))
def paper(g):
    u = g.add(g.x, g.y); P = .34; a = g.sub(g.fr(g.m('DIVIDE', u, P)), .5); row = g.m('FLOOR', g.m('DIVIDE', u, P)); b = g.sub(g.fr(g.add(g.m('DIVIDE', g.z, P * 1.5), g.mul(g.m('MODULO', row, 2.), .5))), .5)
    r = g.m('SQRT', g.add(g.mul(a, a), g.mul(g.mul(b, b), 2.2))); an = g.m('ARCTAN2', g.mul(b, 1.5), a); petal = g.ramp(g.sub(r, g.mul(g.m('ABSOLUTE', g.m('COSINE', g.mul(an, 2.5))), .13)), .16, .13); stem = g.mul(g.ramp(g.m('ABSOLUTE', g.sub(a, g.mul(g.m('SINE', g.mul(b, 6.28)), .10))), .022, .012), .8)
    n = g.noise(g.P, 1.1, 5); c = g.mix(g.mul(g.m('MAXIMUM', petal, stem), .42), rgb('D8C7A0'), rgb('A98D5C')); c = g.mix(g.mul(g.ramp(n, .50, .74), .34), c, rgb('8C7245')); run = g.noise(g.vec(g.mul(u, 4), 0., g.mul(g.z, .4)), 1.4, 4); c = g.mix(g.mul(g.mul(g.ramp(run, .52, .72), g.ramp(g.z, 1.4, 2.7)), .4), c, rgb('7A6138'))
    return dict(col=c, rough=.7, normal=g.bump(g.noise(g.P, 60, 2), .12, .003))
def timber(a, b, sc=1.):
    def fn(g):
        n = g.noise(g.vec(g.mul(g.add(g.x, g.y), 14 * sc), g.mul(g.sub(g.x, g.y), 14 * sc), g.mul(g.z, 1.2)), 1.6, 6); return dict(col=g.mix(g.ramp(n, .3, .7), rgb(a), rgb(b)), rough=g.add(.26, g.mul(n, .2)), normal=g.bump(n, .12, .002))
    return fn
def parquet(g):
    s = .32; i, j = g.m('FLOOR', g.m('DIVIDE', g.x, s)), g.m('FLOOR', g.m('DIVIDE', g.y, s)); k = g.m('MODULO', g.m('ABSOLUTE', g.add(i, j)), 2.); u = g.add(g.mul(g.x, k), g.mul(g.y, g.sub(1., k))); v = g.add(g.mul(g.y, k), g.mul(g.x, g.sub(1., k))); st = g.m('FLOOR', g.m('DIVIDE', u, s / 5)); id = g.white(g.vec(st, i, j)); gr = g.noise(g.vec(g.mul(u, 40), g.mul(v, 3), id), 1.5, 5); e = g.ramp(g.pp(u, s / 10), .0022, .0006)
    return dict(col=g.mix(e, g.mix(g.mul(id, .6), g.mix(gr, rgb('6E4320'), rgb('9A6736')), rgb('55310F')), rgb('1B0E05')), rough=g.add(.18, g.mul(gr, .15)), normal=g.bump(g.sub(gr, g.mul(e, 2.)), .12, .002))
def plaster(g): n = g.noise(g.P, .8, 5); return dict(col=g.mix(g.mul(g.ramp(n, .52, .70), .4), rgb('DDD3BB'), rgb('9B8A66')), rough=.9, normal=g.bump(g.noise(g.P, 35, 2), .15, .003))
CA, WP, DW, TR, PQ, PL = pbr('carpet', carpet), pbr('paper', paper), pbr('doorwood', timber('6B3A18', '9A5C2B')), pbr('trim', timber('4A2610', '70401D')), pbr('parquet', parquet), pbr('plaster', plaster)
TRL = pbr('trimlong', lambda g: (lambda n: dict(col=g.mix(g.ramp(n, .3, .7), rgb('4A2610'), rgb('70401D')), rough=g.add(.26, g.mul(n, .2)), normal=g.bump(n, .12, .002)))(g.noise(g.vec(g.mul(g.z, 22), 0., g.mul(g.add(g.x, g.y), 1.2)), 1.6, 6))); BR = flat('brass', 'B8924A', .25, 1.); WH = flat('white', 'E6DFCC', .45); BK = flat('black', '0A0908', .5); CH = flat('chrome', 'C9C9C9', .12, 1.); PIC = flat('photo', '4A453C', .15); MAT = flat('mat', 'D9D2BF', .6)
RDE = pbr('liftred', lambda g: dict(col=g.mix(g.noise(g.P, 3, 4), rgb('7C0F0D'), rgb('A0170F')), rough=.22, coat=.3)); GRN = pbr('roomgreen', lambda g: dict(col=g.mix(g.noise(g.P, 2, 4), rgb('7FA58A'), rgb('A8C4A2')), rough=.3))
LG, LGE = glow('lampon', (1., .80, .52), 7.5); LX2, LX2E = glow('lampdim', (1., .74, .42), 2.2)
# ---------- halls
walls = {'A': [(-12, -HW - T, 27.1 + T, -HW), (-12, HW, 2.9, HW + T), (5.1, HW, 12.9, HW + T), (15.1, HW, 24.9, HW + T), (-12 - T, -HW, -12, HW)],
         'B': [(27.1, -HW, 27.1 + T, 19.1 + T), (24.9 - T, HW + T, 24.9, 16.9)], 'C': [(2.9 - T, 19.1, 27.1, 19.1 + T), (5.1, 16.9 - T, 24.9 - T, 16.9)],
         'D': [(2.9 - T, HW + T, 2.9, 19.1), (5.1, HW + T, 5.1 + T, D2 - .45), (5.1, D2 + .45, 5.1 + T, 16.9 - T)], 'X': [(12.9 - T, HW + T, 12.9, LY + .2), (15.1, HW + T, 15.1 + T, LY + .2), (12.9, LY, LX - .78, LY + .2), (LX + .78, LY, 15.1, LY + .2)],
         'E': [(12.9 - T, LY + .2, 12.9, 48), (15.1, LY + .2, 15.1 + T, 48), (12.9, 48, 15.1, 48 + T)]}
extra = {'D': [(5.1, D2 - .45, 2.06, 5.1 + T, D2 + .45, H)], 'X': [(LX - .78, LY, 2.15, LX + .78, LY + .2, H)]}
OBJ = {k: [] for k in 'ABCDXE'}; solid = []
floors = {'A': [(-12, -HW, WOOD[0], HW), (WOOD[1], -HW, 27.1, HW)], 'B': [(24.9, HW, 27.1, 19.1)], 'C': [(5.1, 16.9, 24.9, 19.1)], 'D': [(2.9, HW, 5.1, 19.1)], 'X': [(12.9, HW, 15.1, LY)], 'E': [(12.9, LY + .2, 15.1, 48)]}
for k, ws in walls.items():
    bs = [(a, b, 0, c, d, H) for a, b, c, d in ws]; solid += [] if k == 'E' else bs; OBJ[k].append(boxes('wall' + k, bs + extra.get(k, []), WP)); tr = []
    for a, b, c, d in ws:      # skirting, dado and crown on both faces
        o = .016; tr += [(a - o, b - o, 0, c + o, d + o, .15), (a - .022, b - .022, .88, c + .022, d + .022, .94), (a - .03, b - .03, H - .09, c + .03, d + .03, H)]
    if k == 'X': tr += [(12.9, LY - .03, H - .09, 15.1, LY, H)]
    if k == 'D': tr += [(5.07, D2 - .5, H - .09, 5.1, D2 + .5, H)]
    OBJ[k].append(boxes('trim' + k, tr, TRL, .004)); OBJ[k].append(boxes('floor' + k, [(a, b, -.1, c, d, 0) for a, b, c, d in floors[k]], CA)); OBJ[k].append(boxes('ceil' + k, [(a, b, H, c, d, H + .1) for a, b, c, d in floors[k]] + ([(WOOD[0], -HW, H, WOOD[1], HW, H + .1)] if k == 'A' else []), PL))
OBJ['A'].append(boxes('wood', [(WOOD[0], -HW, -.1, WOOD[1], HW, 0)], PQ)); OBJ['A'].append(boxes('sill', [(x - .03, -HW, 0, x + .03, HW, .008) for x in WOOD], BR)); OBJ['X'].append(boxes('liftsill', [(LX - .78, LY - .02, -.1, LX + .78, LY + .24, .006)], BR))
def number(txt, par, size=.075):
    c = bpy.data.curves.new('num', 'FONT'); c.body = txt; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .002; c.materials.append(BK); o = bpy.data.objects.new('num', c); sc.collection.objects.link(o); o.parent = par; o.rotation_euler = (math.pi / 2, 0, 0); return o
RZ = {'S': math.pi, 'N': 0, 'E': -math.pi / 2, 'W': math.pi / 2}          # wall the thing hangs on; local -y looks into the hall
def door(hall, x, y, side, num, key=False, open_=None):
    e = empty('door', (x, y, 0), RZ[side]); L = OBJ[hall]; c = [(-.56, -.035, 0, -.44, .02, 2.16), (.44, -.035, 0, .56, .02, 2.16), (-.56, -.035, 2.04, .56, .02, 2.16)]; L.append(boxes('case', c, TR, .006, e)); p = empty('leaf', (-.44, 0, 0), 0, e)
    L.append(boxes('leaf', [(0, -.012, .01, .88, .03, 2.035)], DW, 0, p)); L.append(boxes('panel', [(.12, -.024, z0, .76, -.010, z1) for z0, z1 in ((.22, .86), (1.04, 1.84))], DW, .010, p)); L.append(boxes('plate', [(.785, -.018, .90, .835, -.010, 1.10)], BR, .003, p)); L.append(lathe('knob', [(0, 0), (.014, 0), (.014, .03), (.030, .045), (.030, .06), (0, .07)], (0, 0, 0), BR, 20, p)); L[-1].location = (.81, -.015, 1.03); L[-1].rotation_euler[0] = math.pi / 2
    L.append(boxes('numplate', [(.34, -.030, 1.50, .54, -.022, 1.60)], WH, .004, p)); q = empty('n', (.44, -.032, 1.55), 0, p); L.append(number(num, q)); k = None
    if key: L.append(boxes('key', [(.805, -.06, .935, .815, -.01, .955)], BR, 0, p)); k = empty('tag', (.81, -.055, .94), 0, p); L.append(ring('kring', (0, 0, -.015), .014, .002, BR, 'y', k, 20)); L.append(boxes('fob', [(-.022, -.004, -.125, .022, .004, -.03)], flat('fob', 'A51B12', .3), .003, k))
    if open_ is not None: p.rotation_euler[2] = open_
    return p, k
def sconce(hall, x, y, side, on=True):
    e = empty('sconce', (x, y, 1.82), RZ[side]); OBJ[hall] += [boxes('scplate', [(-.05, -.02, -.12, .05, 0, .10)], BR, .01, e), tube('scarm', [(0, -.02, -.04), (0, -.09, -.07), (0, -.11, -.01)], .008, BR, 8, e), shade_only(lathe('scshade', [(.035, 0), (.075, .13), (.07, .13), (.03, .01)], (0, -.11, 0), LX2 if on else MAT, 20, e))]
n = iter(range(201, 299)); DOORS = {}
def number_of():
    v = next(n); return str(v if v != 214 else next(n))
for x in (-9, -5.6, -2.2, 1.2, 7.2, 10.8, 17.2, 20.8, 24.0): door('A', x, -HW, 'S', number_of())
for x in (-7.3, -3.9, -.6, 7.2, 10.4, 17.6, 21.2): door('A', x, HW, 'N', number_of())
for y in (2.6, 6.2, 10.4, 14.6): door('B', 27.1, y, 'E', number_of())
for y in (4.6, 12.8): door('B', 24.9, y, 'W', number_of())
K1 = door('B', 24.9, D1, 'W', '214', True)
for x in (22.6, 18.8, 15.0, 11.2, 7.4): door('C', x, 19.1, 'N', number_of())
for x in (20.6, 13.0, 9.2): door('C', x, 16.9, 'S', number_of())
for y in (16.0, 12.4, 6.0, 2.6): door('D', 2.9, y, 'W', number_of())
for y in (13.6, 5.0): door('D', 5.1, y, 'E', number_of())
K2 = door('D', 5.1, D2, 'E', '214', True, 0.)
for i, y in enumerate(range(10, 47, 4)): door('E', 12.9, y + 1.2, 'W', '214'); door('E', 15.1, y, 'E', '214')
# the lit room behind the second door with that number
r = D2; OBJ['D'].append(boxes('room', [(5.22, r - 1.6, -.02, 8.6, r + 1.6, 0), (8.6, r - 1.6, 0, 8.7, r + 1.6, H), (5.22, r - 1.7, 0, 8.6, r - 1.6, H), (5.22, r + 1.6, 0, 8.6, r + 1.7, H), (5.22, r - 1.6, H, 8.6, r + 1.6, H + .1)], GRN)); OBJ['D'].append(boxes('tub', [(7.4, r - 1.3, 0, 8.4, r + 1.0, .55)], WH, .08)); OBJ['D'].append(tube('rail', [(7.35, r - 1.5, 2.0), (7.35, r + 1.5, 2.0)], .012, CH)); RM = area('roomlamp', (6.8, r, H - .05), (.8, .8), 60, (.62, 1., .72))
# ---------- ceiling lamps
LAMP = {}
def ceil_lamp(hall, i, x, y, e=34, on=True):
    OBJ[hall] += [lathe('rose', [(.19, 0), (.19, -.025), (.17, -.03)], (x, y, H), BR, 32)]; m, me = glow('bowl', (1., .80, .52), 6.5 if on else .0); b = lathe('bowl', [(.17, -.03), (.15, -.075), (.09, -.10), (0, -.108)], (x, y, H), m, 32); OBJ[hall].append(b)
    if on: shade_only(b); L = area('lamp', (x, y, H - .13), (.34, .34), e, (1., .80, .54)); L.data.shape = 'DISK'; LAMP[hall, i] = (L, me, e); OBJ[hall].append(L)
for i, x in enumerate((-8, -3, 2.4, 7.6, 14, 19.4, 24.6)): ceil_lamp('A', i, x, 0, 34, x > -5)
for i, y in enumerate((4.2, 9.2, 14.2, 18)): ceil_lamp('B', i, 26, y, 34)
for i, x in enumerate((20.6, 15.2, 9.8, 4.2)): ceil_lamp('C', i, x, 18, 28, i != 1)
for i, y in enumerate((13.4, 8.4, 3.4)): ceil_lamp('D', i, 4, y, 22, i != 1)
ceil_lamp('X', 0, LX, 4.4, 24)
for i, y in enumerate(range(10, 47, 5)): ceil_lamp('E', i, LX, y, 34)
for hall, x, y, s in [('A', 5.9, -HW, 'S'), ('A', 9.0, HW, 'N'), ('A', 19.1, HW, 'N'), ('A', 22.4, -HW, 'S'), ('B', 27.1, 8.4, 'E'), ('B', 24.9, 14.8, 'W'), ('C', 16.9, 19.1, 'N'), ('C', 11.1, 16.9, 'S'), ('D', 2.9, 8.2, 'W'), ('X', 12.9, 5.6, 'W'), ('X', 15.1, 5.6, 'E')]: sconce(hall, x, y, s)
rr = np.random.default_rng(1980)
for hall, x, y, s in [('A', 3.6, -HW, 'S'), ('A', 4.5, -HW, 'S'), ('A', 13.6, -HW, 'S'), ('A', 14.4, -HW, 'S'), ('A', 8.8, -HW, 'S'), ('A', 19.0, -HW, 'S'), ('B', 27.1, 12.4, 'E'), ('B', 27.1, 4.4, 'E'), ('C', 2.9, 18, 'W'), ('C', 18.6, 16.9, 'S'), ('D', 2.9, 10.3, 'W'), ('D', 5.1, 3.6, 'E'), ('B', 27.1, 0, 'E')]:
    w, q = rr.choice([(.24, .18), (.18, .24), (.28, .2)]); e = empty('pic', (x, y, 1.58), RZ[s]); OBJ[hall] += [boxes('frame', [(-w, -.025, -q, w, 0, -q + .025), (-w, -.025, q - .025, w, 0, q), (-w, -.025, -q, -w + .025, 0, q), (w - .025, -.025, -q, w, 0, q)], BK, .003, e), boxes('mat', [(-w + .02, -.008, -q + .02, w - .02, 0, q - .02)], MAT, 0, e), boxes('ph', [(-w + .07, -.011, -q + .06, w - .07, 0, q - .06)], PIC, 0, e)]
for hall, x, y, s in [('A', 11.9, HW, 'N'), ('B', 27.1, 17.2, 'E'), ('C', 6.2, 16.9, 'S')]:      # radiators
    e = empty('rad', (x, y, 0), RZ[s]); OBJ[hall].append(boxes('radiator', [(-.45 + i * .075, -.14, .10, -.395 + i * .075, -.04, .72) for i in range(12)], WH, .018, e))
# ---------- lift
e = empty('lift', (LX, LY, 0)); boxes('surround', [(-.98, -.06, 0, -.78, 0, 2.35), (.78, -.06, 0, .98, 0, 2.35), (-.98, -.06, 2.15, .98, 0, 2.35), (-.90, -.075, 0, -.86, -.06, 2.35), (.86, -.075, 0, .90, -.06, 2.35)], TR, .008, e)
LD = []
for s in (-1, 1):
    p = empty('ld', (0, .10, 0), 0, e); x0, x1 = (-.80, -.002) if s < 0 else (.002, .80); boxes('liftdoor', [(x0, -.02, 0, x1, .02, 2.17)], RDE, .003, p); boxes('liftpan', [(x0 + .12, -.032, z0, x1 - .12, -.018, z1) for z0, z1 in ((.18, 1.0), (1.14, 1.98))], RDE, .012, p); boxes('lifttrim', [(x0 + .07, -.026, z0, x0 + .08, -.018, z1) for z0, z1 in ((.12, 2.04),)] + [(x1 - .08, -.026, .12, x1 - .07, -.018, 2.04)], BR, 0, p); LD.append(p)
a = np.linspace(0, math.pi, 25); tube('dial', [(.30 * math.cos(q), -.07, 2.40 + .16 * math.sin(q) * 1.2) for q in a], .012, BR, 10, e); boxes('dialb', [(-.30, -.03, 2.38, .30, 0, 2.60)], MAT, .0, e); NEED = empty('needle', (0, -.075, 2.40), 0, e); boxes('ned', [(-.006, 0, 0, .006, .006, .165)], BK, 0, NEED); boxes('call', [(1.10, -.02, 1.02, 1.20, 0, 1.20)], BR, .004, e); cb, cbe = glow('callb', (1., .5, .15), 3.); boxes('callb', [(1.135, -.028, 1.095, 1.165, -.018, 1.125)], cb, .004, e)
# ---------- tricycle
def trike(loc, rz):
    g_ = empty('trike', (*loc, 0), rz); RB = flat('rubber', '15130F', .7); FR = flat('trikered', 'B3130F', .22); FR2 = flat('trikeblue', '1C4C9A', .25); W = lambda c, R: (ring('tyre', c, R - .016, .017, RB, 'y', g_), ring('rim', c, R - .036, .007, CH, 'y', g_, 32), [tube('spoke', [c, (c[0] + (R - .03) * math.cos(q), c[1], c[2] + (R - .03) * math.sin(q))], .003, CH, 6, g_) for q in np.arange(8) * math.pi / 4], boxes('hub', [(c[0] - .02, c[1] - .035, c[2] - .02, c[0] + .02, c[1] + .035, c[2] + .02)], CH, .006, g_))
    W((.30, 0, .19), .19); W((-.28, .21, .125), .125); W((-.28, -.21, .125), .125); tube('axle', [(-.28, -.21, .125), (-.28, .21, .125)], .011, CH, 10, g_); tube('frame', [(-.28, 0, .13), (-.12, 0, .22), (.08, 0, .31), (.21, 0, .46)], .017, FR, 12, g_); tube('back', [(-.28, -.16, .14), (-.2, 0, .19), (-.28, .16, .14)], .013, FR, 10, g_); tube('seatpost', [(-.09, 0, .23), (-.11, 0, .36)], .012, CH, 10, g_)
    for s in (-1, 1): tube('fork', [(.30, s * .04, .19), (.235, s * .035, .44)], .010, CH, 8, g_); tube('pedal', [(.30, s * .035, .19), (.30 + s * .06, s * .055, .19 - s * .05), (.30 + s * .06, s * .12, .19 - s * .05)], .008, CH, 8, g_); boxes('pad', [(.27 + s * .06, s * .07, .18 - s * .05 - .012, .33 + s * .06, s * .13, .18 - s * .05 + .012)], RB, .004, g_)
    tube('stem', [(.235, 0, .42), (.195, 0, .58)], .014, CH, 10, g_); tube('bar', [(.10, -.20, .60), (.17, -.14, .62), (.195, 0, .58), (.17, .14, .62), (.10, .20, .60)], .010, CH, 10, g_)
    for s in (-1, 1): tube('grip', [(.135, s * .17, .612), (.06, s * .23, .592)], .015, FR2, 10, g_)
    v = boxes('seat', [(-.21, -.10, .355, .01, .10, .385)], FR2, .014, g_); boxes('step', [(-.36, -.15, .155, -.24, .15, .170)], FR, .004, g_); return g_
TK = trike(TRIKE, math.radians(80))
