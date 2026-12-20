"""A lift, a white corridor, an office, a corridor that closes in, and the same office again. Run by gamekit/convert.py."""
import math
from bl import *
H, RH = 2.42, 2.75                                            # height of the corridors and of the offices
# corridor centre lines and half widths. the second one closes in as it goes
C1 = [(-7, 0), (9, 0), (9, 6), (17, 6), (17, -3), (26, -3)]; W1 = [.80] * 6
C2 = [(38, -6), (45, -6), (45, 3), (54, 3), (54, -4), (62, -4)]; W2 = [.80, .78, .70, .58, .47, .45]
R1 = (26., -9., 38., 3.); R2 = (62., -10., 74., 2.)          # the same office, twice
ISL = (6.2, 6.0)                                              # middle of the desks, from the room's south-west corner
def wall(g):
    n = g.noise(g.P, .7, 4); sc = g.noise(g.vec(g.mul(g.add(g.x, g.y), .8), 0., g.mul(g.z, 9)), 1.5, 4); c = g.mix(g.mul(g.ramp(n, .5, .75), .22), rgb('E9E9E4'), rgb('C9CCC6')); c = g.mix(g.mul(g.mul(g.ramp(sc, .60, .72), g.ramp(g.z, .9, .2)), .30), c, rgb('9DA09A'))
    return dict(col=c, rough=.34, normal=g.bump(g.noise(g.P, 18, 2), .05, .002))
def vinyl(g): n = g.noise(g.P, 2.2, 5); sp = g.noise(g.P, 120, 2); return dict(col=g.mix(g.mul(g.ramp(sp, .55, .7), .25), g.mix(g.mul(g.ramp(n, .45, .7), .3), rgb('D3D5CE'), rgb('B4B8AF')), rgb('9A9E95')), rough=g.add(.16, g.mul(n, .22)))
def green(g): f = g.noise(g.P, 200, 2, .7); w = g.noise(g.P, .8, 4); c = g.mix(g.ramp(f, .3, .7), rgb('2F6B45'), rgb('4C9163')); return dict(col=g.mix(g.mul(g.ramp(w, .5, .72), .3), c, rgb('245036')), rough=.95, normal=g.bump(f, .5, .007))
WA, VI, GR = pbr('wall', wall), pbr('vinyl', vinyl), pbr('green', green); CE = flat('ceil', 'DADBD6', .8); SK = flat('skirt', 'C4C6C0', .4); DK = flat('dark', '17191B', .5); FRM = flat('gridbar', 'B9BBB5', .5); DO = flat('door', 'D8DAD5', .3); CHR = flat('chrome', 'BDBFC0', .15, 1.)
DESK = flat('desk', 'E4E3DC', .3); DIV = flat('divider', '7C93A0', .9); NAVY = flat('terminal', '1E3A55', .35); CRM = flat('cream', 'D9D4C4', .4); KEY = flat('keys', '2B4B66', .5); SEAT = flat('seat', '2C4A3B', .7)
solid = []; LEDm, LEDe = glow('panel', (1., 1., .95), 5.2)
# ---------- corridors: offset polylines with mitred corners
def hall(C, W, z=H):
    C = np.array(C, float); n = len(C); out = []
    for s in (1, -1):
        P = []
        for i in range(n):
            d0 = C[i] - C[i-1] if i else C[1] - C[0]; d1 = C[i+1] - C[i] if i < n - 1 else d0; d0 = d0 / np.hypot(*d0); d1 = d1 / np.hypot(*d1); n0, n1 = np.array([-d0[1], d0[0]]), np.array([-d1[1], d1[0]]); m = n0 + n1; m /= np.dot(m, n0) if abs(np.dot(m, n0)) > 1e-6 else 1; P.append(C[i] + s * W[i] * m)
        out.append(np.array(P))
    v, f, kv, kf = [], [], [], []
    for s, P in zip((1, -1), out):
        for a, b in zip(P, P[1:]):
            i = len(v); v += [(*a, 0), (*b, 0), (*b, z), (*a, z)]; f.append((i, i+1, i+2, i+3)); d = (b - a) / np.hypot(*(b - a)); q = -s * np.array([-d[1], d[0]]) * .012; j = len(kv); kv += [(*(a+q), 0), (*(b+q), 0), (*(b+q), .10), (*(a+q), .10), (*a, .10), (*b, .10)]; kf += [(j, j+1, j+2, j+3), (j+3, j+2, j+5, j+4)]
            SEGS.append((a, b))
    mesh('hallwall', v, f, WA); mesh('hallskirt', kv, kf, SK); L, R_ = out; fl = [(*p, 0) for p in L] + [(*p, 0) for p in R_]; q = [(i, i+1, n+i+1, n+i) for i in range(n-1)]; mesh('hallfloor', fl, q, VI); mesh('hallceil', [(x, y, z) for x, y, _ in fl], q, CE)
    for i in range(n - 1):              # light panels along each leg
        a, b = C[i], C[i+1]; L_ = np.hypot(*(b - a)); k = max(1, round(L_ / 2.4)); d = (b - a) / L_
        for j in range(k):
            t_ = (j + .5) / k; p = a + (b - a) * t_; w = W[i] + (W[i+1] - W[i]) * t_; wx, ly = min(.30, w * .62), .60; ex = (ly, wx) if abs(d[0]) > .5 else (wx, ly); o = shade_only(boxes('led', [(p[0]-ex[0], p[1]-ex[1], z-.012, p[0]+ex[0], p[1]+ex[1], z-.004)], LEDm)); boxes('ledrim', [(p[0]-ex[0]-.02, p[1]-ex[1]-.02, z-.014, p[0]+ex[0]+.02, p[1]+ex[1]+.02, z-.002)], FRM)
            for r_ in [o]: r_.location.z = -.004
            area('led', (p[0], p[1], z - .03), (2*ex[0], 2*ex[1]), 24 * (w / .8), (1., 1., .94))
SEGS = []; hall(C1, W1); hall(C2, W2); boxes('cap', [(-7.1, -.8, 0, -7, .8, H)], WA); boxes('lift', [(-7.0, -.5, 0, -6.97, -.004, 2.1), (-7.0, .004, 0, -6.97, .5, 2.1)], CHR)
for x, y, ax in [(4.2, .8, 'y'), (5.8, -.8, 'y'), (9.8, 3.2, 'x'), (13.4, 6.8, 'y'), (12.2, 5.2, 'y'), (17.8, 1.6, 'x'), (21.6, -2.2, 'y'), (41.5, -6.8, 'y')]:      # flush doors, no handles worth using
    s = 1 if (x, y) in [(4.2, .8), (13.4, 6.8), (21.6, -2.2), (9.8, 3.2), (17.8, 1.6)] else -1; o = .006 * -s
    if ax == 'y': boxes('fd', [(x - .43, y, .005, x + .43, y + o * 1.5, 2.06)], DO); boxes('fdg', [(x - .445, y, 0, x - .43, y + o, 2.075), (x + .43, y, 0, x + .445, y + o, 2.075), (x - .445, y, 2.06, x + .445, y + o, 2.075)], DK); boxes('fdp', [(x + .55, y, 1.46, x + .72, y + o * 2, 1.54)], NAVY)
    else: boxes('fd', [(x, y - .43, .005, x + o * 1.5, y + .43, 2.06)], DO); boxes('fdg', [(x, y - .445, 0, x + o, y - .43, 2.075), (x, y + .43, 0, x + o, y + .445, 2.075), (x, y - .445, 2.06, x + o, y + .445, 2.075)], DK); boxes('fdp', [(x, y + .55, 1.46, x + o * 2, y + .72, 1.54)], NAVY)
# ---------- the office
IMG = {}
def picture(name):
    if name not in IMG: IMG[name] = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'screens', name + '.png'))
    return IMG[name]
SCR = {}
def screen_mat(key):
    m = bpy.data.materials.new('screen' + key); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; g = G(m); t = g.node('ShaderNodeTexImage', extension='EXTEND'); t.name = 'pic'; t.image = picture('num00'); g.set(t.inputs[0], g.uv()); p.inputs['Base Color'].default_value = (.01, .012, .015, 1); p.inputs['Roughness'].default_value = .12; g.l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.6; SCR[key] = (m, t, p); return m
ZONE = {}
def office(key, R, exit_open, missing):
    x0, y0, x1, y1 = R; T = .12; dy0, dy1 = y0 + 6, y0 + 3; D = .45; dh = 2.1
    bs = [(x0 - T, y0 - T, 0, x0, dy0 - D, RH), (x0 - T, dy0 + D, 0, x0, y1 + T, RH), (x0 - T, dy0 - D, dh, x0, dy0 + D, RH), (x0, y0 - T, 0, x1, y0, RH), (x0, y1, 0, x1, y1 + T, RH), (x1, y0 - T, 0, x1 + T, dy1 - D, RH), (x1, dy1 + D, 0, x1 + T, y1 + T, RH), (x1, dy1 - D, dh, x1 + T, dy1 + D, RH)]
    boxes('room', bs, WA); solid.extend(bs); k = .014; boxes('rskirt', [(x0, y0, 0, x0 + k, dy0 - D, .10), (x0, dy0 + D, 0, x0 + k, y1, .10), (x0, y0, 0, x1, y0 + k, .10), (x0, y1 - k, 0, x1, y1, .10), (x1 - k, y0, 0, x1, dy1 - D, .10), (x1 - k, dy1 + D, 0, x1, y1, .10)], SK); boxes('rfloor', [(x0 - T, y0, -.1, x1 + T, y1, 0)], GR); boxes('rceil', [(x0, y0, RH + .04, x1, y1, RH + .1)], CE)
    if not exit_open: boxes('shut', [(x1 + .02, dy1 - D, 0, x1 + .05, dy1 + D, dh)], DO)
    n = 10; s = (x1 - x0) / n; boxes('grid', [(x0 + i * s - .03, y0, RH, x0 + i * s + .03, y1, RH + .03) for i in range(n + 1)] + [(x0, y0 + i * s - .03, RH, x1, y0 + i * s + .03, RH + .03) for i in range(n + 1)], FRM)
    for z, (a, b) in enumerate(((0, 3), (3, 7), (7, 10))):      # three banks of ceiling light, west to east
        m, e = glow(f'bank{key}{z}', (1., 1., .95), 3.4); shade_only(boxes('bank', [(x0 + a * s, y0, RH + .032, x0 + b * s, y1, RH + .036)], m)); Ls = [area('bank', (x0 + (a + b) / 2 * s, y0 + (j + .5) * 4, RH - .02), ((b - a) * s, 4.), 92 * (b - a) / 3.3, (1., 1., .94)) for j in range(3)]; ZONE[key, z] = (e, Ls, Ls[0].data.energy)
    cx, cy = x0 + ISL[0], y0 + ISL[1]; S_ = 1.5; boxes('desk', [(cx + i * S_ if i < 0 else cx, cy + j * S_ if j < 0 else cy, .70, cx + (i + 1) * S_ if i < 0 else cx + S_, cy + (j + 1) * S_ if j < 0 else cy + S_, .74) for i in (-1, 0) for j in (-1, 0)], DESK, .012); boxes('ped', [(cx + i * 1.40 - .04, cy + j * 1.25 - .22, 0, cx + i * 1.40 + .04, cy + j * 1.25 + .22, .70) for i in (-1, 1) for j in (-1, 1)] + [(cx - .3, cy - .3, 0, cx + .3, cy + .3, .70)], DESK)
    boxes('div', [(cx - .025, cy - 1.5, .50, cx + .025, cy + 1.5, 1.28), (cx - 1.5, cy - .025, .50, cx + 1.5, cy + .025, 1.28)], DIV, .01); solid.append((cx - 1.5, cy - 1.5, 0, cx + 1.5, cy + 1.5, 1.3)); sm = screen_mat(key)
    for i in (-1, 1):
        for j in (-1, 1):
            e = empty('term', (cx + i * .74, cy + j * .70, .74), 0 if i < 0 else math.pi); boxes('foot', [(-.16, -.15, 0, .14, .15, .05)], CRM, .012, e); boxes('body', [(-.20, -.25, .05, .24, .25, .44)], NAVY, .035, e); boxes('bezel', [(-.225, -.245, .065, -.19, .245, .435)], CRM, .014, e)
            q = mesh('scr', [(-.2275, .205, .10), (-.2275, -.205, .10), (-.2275, -.205, .408), (-.2275, .205, .408)], [(0, 1, 2, 3)], sm, False, e); u = q.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); boxes('kb', [(-.56, -.23, 0, -.38, .19, .035)], CRM, .008, e); boxes('kk', [(-.545 + r * .04, -.215 + c * .04, .035, -.513 + r * .04, -.183 + c * .04, .044) for r in range(4) for c in range(10)], KEY, 0, e); b = lathe('ball', [(0, 0), (.03, .0), (.036, .02), (.026, .045), (0, .055)], (-.47, .28, 0), NAVY, 20, e)
            boxes('paper', [(-.50, -.62, 0, -.29, -.33, .004)], CRM, 0, e)
            if (i, j) == missing: continue
            chair(cx + i * 1.95, cy + j * (.70 if i * j > 0 else .86), (0 if i < 0 else 180) + (14 if j > 0 else -8))
def chair(x, y, rz, name='chair'):
    e = empty(name, (x, y, 0), math.radians(rz)); boxes('cs', [(-.23, -.23, .43, .23, .23, .50)], SEAT, .03, e); boxes('cb', [(-.27, -.21, .62, -.21, .21, .98)], SEAT, .03, e); boxes('cbar', [(-.25, -.03, .46, -.235, .03, .66)], CHR, 0, e); tube('post', [(0, 0, .08), (0, 0, .44)], .022, CHR, 10, e)
    for q in range(5): a = q * 2 * math.pi / 5; tube('leg', [(0, 0, .09), (.27 * math.cos(a), .27 * math.sin(a), .05)], .014, CHR, 8, e); lathe('cast', [(0, 0), (.022, .0), (.022, .05), (0, .05)], (.27 * math.cos(a), .27 * math.sin(a), 0), DK, 10, e)
    return e
office('a', R1, True, (9, 9)); office('b', R2, False, (-1, -1))
hingeb = empty('hinge', (R2[0], R2[1] + 6 + .45, 0)); boxes('leaf', [(-.02, -.90, .01, .02, 0, 2.09)], DO, .003, hingeb); boxes('lever', [(.02, -.84, 1.0, .07, -.72, 1.02)], CHR, .004, hingeb)
ha = empty('hinge', (R1[0], R1[1] + 6 + .45, 0), math.radians(95)); boxes('leaf', [(-.02, -.90, .01, .02, 0, 2.09)], DO, .003, ha)
