"""Second layer of furniture: clock, vending machine, exit sign, line map, signal, tunnel lamps, litter."""
import bpy, math, numpy as np
from st.dim import *
from st import mats as Q, kit as K
from st.shell import Q_, g, _PZ, _PXz
from st.kit import box, cyl, lathe, tube, arc, extrude, mesh, grid_faces, link, COL
from pathlib import Path
R = Path(__file__).resolve().parents[1]; MP = R / 'maps'
zc_at = lambda x: float(SPR + (CROWN - SPR) * math.sqrt(max(0., 1 - (x / HW) ** 2)))

def glow(name, color, e, gain=False):
    m = Q.M(name, color); e = m.mul(m.attr('gain', typ='OBJECT'), float(e)) if gain else e; m.bs(Emission_Color=color if isinstance(color, str) else color, Emission_Strength=e); return m.m
def glowpic(name, path, e, rough=.2, gain=False):
    m = Q.M(name, rough=rough); e = m.mul(m.attr('gain', typ='OBJECT'), float(e)) if gain else e; a = m.img(path, m.n('UVMap').outputs[0], data=False, ext='EXTEND')[0]; n = m.noise(7., 5.); d = m.mix(m.rng(n, .45, .75, 0., .5), a, '1a1510'); m.bs(Base_Color=d, Emission_Color=d, Emission_Strength=e); return m.m
def quad(name, c, u, v, mat, uvr=(0, 0, 1, 1), n=2):
    """flat picture centred at c with half axes u, v; the image reads correctly seen from u x v."""
    a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); c, u, v = map(np.array, (c, u, v)); P = c + a[..., None] * u + b[..., None] * v; x0, y0, x1, y1 = uvr
    return mesh(name, P.reshape(-1, 3), grid_faces(n, n), mat, False, uv={'UVMap': np.stack([x0 + (a + 1) / 2 * (x1 - x0), y0 + (b + 1) / 2 * (y1 - y0)], -1).reshape(-1, 2)})

def clock(y, x=4.15, z=2.62, t=(3, 7)):
    """double-faced station clock on a drop pipe; faces look up and down the platform."""
    ml, ms = Q_['iron'], Q_['steel']; zc = zc_at(x); r = .30; prof = [(0., -.075), (r - .03, -.075), (r, -.068), (r + .012, -.055), (r + .016, 0.), (r + .012, .055), (r, .068), (r - .03, .075), (r - .034, .062), (r - .036, .058)]
    lathe('clock case', [(r - .036, -.058), (r - .034, -.062)] + prof[1:], (x, y, z), ml, (math.pi / 2, 0, 0), 72); cyl('clock pipe', .017, zc - z - r, (x, y, (zc + z + r) / 2), ml, n=20, bevel=0); lathe('clock rose', [(0., .03), (.02, .03), (.05, .01), (.06, 0.), (.06, -.03), (0, -.03)], (x, y, zc - .02), ml, (math.pi, 0, 0)); lathe('clock boss', [(0., .06), (.026, .06), (.03, .04), (.026, .01), (.04, 0.), (0., 0.)], (x, y, z + r + .005), ml)
    md = glowpic('dial', MP / 'dial.png', .55); hand = Q.plain('clock hand', '0c0c0c', .35)
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); q = r - .034; fy = y + s * .052; p = np.stack([x + s * -1 * q * np.cos(a), np.full(72, fy), z + q * np.sin(a)], 1); mesh('dial', p, np.arange(72)[None] if s > 0 else np.arange(72)[None, ::-1], md, uv={'UVMap': np.stack([.5 + .5 * np.cos(a), .5 + .5 * np.sin(a)], 1)})
        for nm, ln, w, ang, d in [('hour', .155, .017, (t[0] % 12 + t[1] / 60) * 30, .004), ('minute', .225, .012, t[1] * 6, .007), ('second', .235, .0035, 222, .010)]:
            o = box(f'clock {nm}', (w, .0016, ln + .04), (0, 0, 0), hand if nm != 'second' else Q.plain('second hand', '8a1410', .4), .0004); o.data.transform(K.Matrix.Translation((0, 0, ln / 2 - .02))); o.location = (x, fy + s * d, z); o.rotation_euler = (0, math.radians(ang) * -s, 0); o['hand'] = nm; o['dir'] = -s
        gl = np.linspace(0, 1, 6); pr = [(q * k, .016 * (1 - k * k)) for k in gl]; o = lathe('clock glass', pr, (x, fy + s * .003, z), Q_['thin glass'], (-s * math.pi / 2, 0, 0), 48)

def vending(cy):
    """drinks machine: lit window with real shelves of cans."""
    w, d, h = .98, .74, 1.83; xb = wall_x(.2) - .06; xf = xb - d; body = Q.lacquer('vending body', '8f1d17'); trim = Q_['steel']; blk = Q.plain('vending black', '0c0d0e', .35); wy0, wy1, wz0, wz1 = cy - .18, cy + w / 2 - .05, .56, 1.46          # window on the side nearer the tunnel
    for nm, sz, lc in [('back', (.03, w, h - .07), (xb - .015, cy, .07 + (h - .07) / 2)), ('side', (d, .03, h - .07), (xb - d / 2, cy - w / 2 + .015, .07 + (h - .07) / 2)), ('side', (d, .03, h - .07), (xb - d / 2, cy + w / 2 - .015, .07 + (h - .07) / 2)), ('top', (d, w, .03), (xb - d / 2, cy, h - .015)), ('floor', (d, w, .03), (xb - d / 2, cy, .085))]: box('vend ' + nm, sz, lc, body, .006)
    for dy in (-.4, .4): box('vend foot', (d - .1, .07, .07), (xb - d / 2, cy + dy, .035), blk, .004)
    fr = [((.04, w, wz0 - .07), (cy, (wz0 + .07) / 2)), ((.04, w, h - wz1), (cy, (h + wz1) / 2)), ((.04, wy0 - (cy - w / 2), wz1 - wz0), ((wy0 + cy - w / 2) / 2, (wz0 + wz1) / 2)), ((.04, cy + w / 2 - wy1, wz1 - wz0), ((wy1 + cy + w / 2) / 2, (wz0 + wz1) / 2))]
    for sz, (y, z) in fr: box('vend front', sz, (xf + .02, y, z), body, .005)
    for sz, y, z in [((.012, wy1 - wy0 + .05, .022), (wy0 + wy1) / 2, wz0), ((.012, wy1 - wy0 + .05, .022), (wy0 + wy1) / 2, wz1), ((.012, .022, wz1 - wz0 + .04), wy0, (wz0 + wz1) / 2), ((.012, .022, wz1 - wz0 + .04), wy1, (wz0 + wz1) / 2)]: box('vend bezel', sz, (xf - .004, y, z), trim, .004)
    mesh('vend glass', [(xf + .012, wy0, wz0), (xf + .012, wy1, wz0), (xf + .012, wy1, wz1), (xf + .012, wy0, wz1)], np.array([[0, 1, 2, 3]]), Q_['thin glass']); inn = Q.plain('vend liner', 'b9bab4', .4); xi = xf + .42
    mesh('vend liner', [(xi, wy0 - .02, wz0 - .04), (xi, wy1 + .02, wz0 - .04), (xi, wy1 + .02, wz1 + .04), (xi, wy0 - .02, wz1 + .04), (xf + .04, wy0 - .02, wz0 - .04), (xf + .04, wy1 + .02, wz0 - .04), (xf + .04, wy1 + .02, wz1 + .04), (xf + .04, wy0 - .02, wz1 + .04)], np.array([[0, 1, 2, 3], [0, 4, 5, 1], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2]]), inn)
    li = glow('vend tube', (.86, .95, 1.), 26., True)
    for y in (wy0 + .012, wy1 - .012): cyl('vend tube', .008, wz1 - wz0 - .04, (xf + .050, y, (wz0 + wz1) / 2), li, n=10, bevel=0)
    mc = Q.M('can', rough=.22, metal=.0); uv = m_uv = mc.n('UVMap').outputs[0]; mc.bs(Base_Color=mc.img(MP / 'cans.png', uv, data=False)[0], Coat_Weight=.4, Coat_Roughness=.08); al = Q.steel('can metal', 'c9c9c6', .25); n = 28; a = np.linspace(0, 2 * np.pi, n + 1)
    pr = np.array([(.0260, 0), (.0300, .004), (.0330, .012), (.0330, .104), (.0305, .112), (.0272, .117), (.0268, .1185), (.0250, .1180), (.0245, .1140), (0., .1140)]); V = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:], n + 1, 1)], -1); fc = grid_faces(len(pr), n + 1)[:, ::-1]; mi = np.repeat([1, 1, 0, 1, 1, 1, 1, 1, 1], n); nc = 7; pitch = (wy1 - wy0 - .03) / nc; nsh = 5; vs, fs, us, mm, hl = [], [], [], [], 0
    for s in range(nsh):
        zs = wz0 + .03 + s * .178; box('shelf', (.30, wy1 - wy0 - .02, .006), (xf + .22, (wy0 + wy1) / 2, zs), trim, .001); box('price rail', (.006, wy1 - wy0 - .02, .026), (xf + .071, (wy0 + wy1) / 2, zs - .006), Q_['cap'], .001)
        for c in range(nc):
            lab = [0, 0, 1, 2, 2, 3, 4][c] if s % 2 == 0 else [3, 3, 0, 0, 4, 1, 2][c]
            for k in range(3):
                if g.random() < (.22 if k == 0 else .05): continue
                th = g.uniform(0, 6.28); C, Sn = math.cos(th), math.sin(th); q = V.copy(); q = np.stack([q[..., 0] * C - q[..., 1] * Sn + xf + .112 + k * .071, q[..., 0] * Sn + q[..., 1] * C + wy0 + .015 + (c + .5) * pitch, q[..., 2] + zs + .003], -1); vs.append(q.reshape(-1, 3)); fs.append(fc + hl); hl += q.shape[0] * q.shape[1]; mm.append(mi); us.append(np.stack(np.broadcast_arrays((lab + (a / (2 * np.pi))[None]) / 5, ((pr[:, 1] - .012) / .092)[:, None]), -1).reshape(-1, 2))
    o = mesh('cans', np.concatenate(vs), np.concatenate(fs), [mc.m, al], True, uv={'UVMap': np.concatenate(us)}, mi=np.concatenate(mm)); o.data.set_sharp_from_angle(angle=.7)
    X = lambda y, z, hy, hz, m, nm, o=-.002: quad(nm, (xf + o, y, z), (0, -hy, 0), (0, 0, hz), m)
    X(cy, 1.645, .44, .13, glowpic('vend header', MP / 'header.png', 5., gain=True), 'vend header'); box('header rim', (.016, .92, .30), (xf + .006, cy, 1.645), trim, .004); X(cy - .335, 1.03, .105, .375, glowpic('vend panel', MP / 'panel.png', .5, gain=True), 'vend panel'); box('flap', (.02, .50, .17), (xf - .002, cy + .12, .30), blk, .006); box('flap rim', (.014, .56, .23), (xf + .006, cy + .12, .30), trim, .004)
    tube('vend cord', arc([(xb - .05, cy - w / 2 - .01, .25), (xb - .02, cy - w / 2 - .10, .06), (wall_x(.4) - .03, cy - w / 2 - .22, .16), (wall_x(.6) - .03, cy - w / 2 - .22, .52)], .1), .006, Q_['rubber'], 8); box('vend socket', (.04, .08, .08), (wall_x(.56) - .025, cy - w / 2 - .22, .56), Q_['cap'], .006)

def exitsign():
    z = OPEN_H + .42; x = wall_x(z) - .07; box('exit box', (.10, 1.25, .34), (x, OPEN_Y, z), Q_['enclosure'], .010); quad('exit face', (x - .0515, OPEN_Y, z), (0, -.60, 0), (0, 0, .155), glowpic('exit face', MP / 'exit.png', 2.2))
    y = OPEN_Y + 1.95; z = 1.5; x = wall_x(z) - .045; t = math.atan2(wall_x(2.0) - wall_x(1.0), 1.); box('map frame', (.03, 1.16, .80), (x + .01, y, z), Q_['steel'], .006, (0, t, 0)); quad('line map', (x - .0075, y, z), (0, -.55, 0), (.365 * math.sin(t), 0, .365 * math.cos(t)), Q.picture('line map', MP / 'map.png', .3, True, .5))

def signal():
    """red aspect just inside the tunnel on our track, plus weak work lamps further in."""
    x, y, z = 3.05, L + 3.2, 1.35; ml = Q_['iron']; box('signal head', (.26, .20, .62), (x, y, z), ml, .02); tube('signal post', [(x + .12, y + .05, -1.2), (x + .12, y + .05, 1.1)], .035, ml)
    for k, (c, e) in enumerate([((1., .035, .015), 16.), ((.02, .10, .05), 0.)]):
        zz = z + .14 - .28 * k; lathe('lens', [(0., .022), (.05, .016), (.075, 0.)], (x, y - .102, zz), glow(f'lens {k}', c, e), (math.pi / 2, 0, 0)); p = [(.10 * math.cos(a), .10 * math.sin(a)) for a in np.linspace(-.5, math.pi + .5, 24)]; V = [(x + a, y - .10 - q * (1 if b > -.03 else .6), zz + b) for q in (0., .17) for a, b in p]; i = np.arange(48).reshape(2, 24); mesh('hood', V, np.stack([i[0, :-1], i[0, 1:], i[1, 1:], i[1, :-1]], -1), ml, True)
    wm = glow('work lamp', (1., .62, .30), 46.)
    for y in (L + 13., L + 33., L + 58., -11., -31., -56.):
        o = lathe('work lamp', [(0., .07), (.035, .062), (.055, .03), (.058, -.03), (.0, -.03)], (3.28, y, 1.9), wm, (0, -math.pi / 2, 0), 20); lathe('work lamp base', [(0., .0), (.08, .0), (.085, -.02), (.085, -.06), (0., -.06)], (3.31, y, 1.9), ml, (0, -math.pi / 2, 0), 24)
        for a in (0, math.pi / 2): tube('cage', [(3.31 - .10 * math.sin(t), y + .072 * math.cos(t) * math.cos(a), 1.9 + .072 * math.cos(t) * math.sin(a)) for t in np.linspace(0, math.pi, 16)], .0025, ml, 6)

def sheet(name, c, w, h, rz, mat, curl=.03, n=26, uvr=(0, 0, 1, 1)):
    """a piece of paper that has dried on a wet floor: mostly flat, corners lifted, creased."""
    a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); p = g.uniform(0, 6.28, 6); z = curl * (np.clip(a * math.cos(p[0]) + b * math.sin(p[0]) - .35, 0, 2) ** 2 + .5 * np.clip(-a * math.cos(p[1]) - b * math.sin(p[1]) - .7, 0, 2) ** 2) + .0025 * np.abs(np.sin(a * 5 + p[2]) * np.sin(b * 4 + p[3])) + .0012 * np.sin(a * 11 + b * 7 + p[4])
    X = a * w / 2; Y = b * h / 2; V = np.stack([c[0] + X * math.cos(rz) - Y * math.sin(rz), c[1] + X * math.sin(rz) + Y * math.cos(rz), c[2] + .0015 + z], -1); x0, y0, x1, y1 = uvr; return mesh(name, V.reshape(-1, 3), grid_faces(n, n), mat, True, uv={'UVMap': np.stack([x0 + (a + 1) / 2 * (x1 - x0), y0 + (b + 1) / 2 * (y1 - y0)], -1).reshape(-1, 2)})

def litter():
    mn = Q.picture('newspaper', MP / 'news.png', .75); mt = Q.plain('ticket', 'b9a988', .7); mw = Q.plain('paper', 'b5b1a4', .75); mk = Q.plain('kraft', '7c6146', .7)
    for x, y, r in [(5.55, 16.1, .5), (4.6, 27.9, 2.2), (5.9, 41.2, 1.1), (5.0, 48.7, 4.2)]: sheet('newspaper', (x, y, 0.), .40, .54, r, mn, .035)
    sheet('newspaper track', (2.2, 19.6, RAIL - .07), .40, .54, .9, mn, .05); sheet('newspaper track', (1.5, 31.0, RAIL - .07), .40, .54, 2.4, mn, .06)
    for i, (x, y, w, h, r, u) in enumerate([(6.10, 24.4, .34, .62, .3, (.1, .2, .25, .6)), (6.25, 25.9, .22, .50, 1.9, (.6, .3, .7, .62)), (6.15, 18.2, .30, .44, 2.6, (.3, .1, .42, .4)), (6.2, 39.9, .26, .7, .1, (.5, .2, .6, .7))]): sheet('fallen poster', (x, y, 0.), w, h, r, bpy.data.materials.get(f'poster {[1, 1, 0, 2][i]}') or mw, .07, uvr=u)
    n = 230; y = g.uniform(.5, L - .5, n); side = g.random(n) < .62; x = np.where(side, wall_x(0) - .10 - np.abs(g.normal(0, .13, n)), g.uniform(EDGE + .55, 6.2, n))
    for i in range(n): k = g.choice(3, p=[.45, .35, .2]); w, h = [(.030, .066), (g.uniform(.03, .09), g.uniform(.03, .08)), (.05, .09)][k]; sheet('scrap', (x[i], y[i], 0.), w, h, g.uniform(0, 6.28), [mt, mw, mk][k], g.uniform(.002, .014), 7)
    cup = [(0., .004), (.026, .004), (.028, 0.), (.030, .004), (.0405, .095), (.0425, .0965), (.042, .099), (.0395, .097), (.029, .008), (0., .008)]
    for x, y, rz, tip in [(5.15, 22.2, 1.2, 1), (6.2, 20.0, 0, 0), (5.75, 33.5, 2.8, 1), (4.35, 45.6, .6, 1)]: o = lathe('cup', cup, (x, y, .043 if tip else .001), mw, (math.pi / 2 - .12, 0, rz) if tip else (0, 0, 0))
    for i in range(34):                                                          # cigarette ends
        x, y = g.uniform(4.0, 6.2), g.choice([21.1, 32.6, 43.5, g.uniform(2, 54)]) + g.normal(0, .9); cyl('butt', .0039, .027, (x, y, .0042), Q_['cap'] if i % 3 else mk, (math.pi / 2, 0, g.uniform(0, 6.28)), 10, bevel=.0004)

def hose():
    y = 46.9; z = 1.25; x = wall_x(z) - .10; box('cabinet', (.20, .62, .72), (x, y, z), Q.painted('hose cabinet', '8e1b15', rough=.32, rustiness=.35), .010); box('cabinet door', (.012, .56, .66), (x - .104, y, z), Q.painted('hose door', '9a201a', rough=.3, rustiness=.3), .006); box('cabinet latch', (.02, .03, .07), (x - .112, y - .24, z), Q_['steel'], .005)
    for yy in (10.6, 26.9, 45.0): zz = 3.30; xx = float(np.interp(zz, _PZ, _PXz)); lathe('horn', [(.018, -.16), (.022, -.10), (.036, -.05), (.075, .02), (.13, .075), (.138, .078), (.134, .070), (.072, .012), (.0, -.04)], (xx - .28, yy, zz), Q_['cap'], (.12, -math.pi / 2 + .35, 0), 32); tube('horn arm', [(xx, yy, zz + .05), (xx - .12, yy, zz + .03)], .012, Q_['steel'])

def extras():
    m = Q.M('thin glass', 'ffffff', .02); t = m.t; gl = m.n('BsdfGlossy'); tr = m.n('BsdfTransparent'); fr = m.n('Fresnel'); mx = m.n('MixShader'); gl.inputs['Roughness'].default_value = .02; bf = m.n('NewGeometry').outputs['Backfacing']; m.put(fr.inputs[0], m.fmix(bf, 1.5, 1 / 1.5)); t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], m.o.inputs[0]); Q_['thin glass'] = m.m
    clock(27.0); vending(36.0 - 8.6); exitsign(); signal(); litter(); hose()

def passage_fit():
    """what a real corridor has: bulkhead lamps on a conduit, handrails, a little rubbish."""
    iron, st = Q_['iron'], Q_['steel']; on = glow('bulkhead', (1., .80, .52), 34.); off = Q.plain('bulkhead dead', '6d675a', .25); top = OPEN_H - .004
    for x, m in ((8.75, on), (11.35, off)):
        lathe('bulkhead base', [(.0, .0), (.135, .0), (.140, -.012), (.135, -.040), (.118, -.046), (.112, -.036)], (x, OPEN_Y, top), iron, n=48); lathe('bulkhead glass', [(.110, -.038), (.108, -.060), (.092, -.088), (.060, -.106), (.0, -.112)], (x, OPEN_Y, top), m, n=40)
        for a in (0, math.pi / 2): c, s = math.cos(a), math.sin(a); tube('cage', [(x + r * c, OPEN_Y + r * s, top + h) for r, h in ((-.125, -.040), (-.118, -.078), (-.085, -.112), (0, -.126), (.085, -.112), (.118, -.078), (.125, -.040))], .0045, iron, 8)
    tube('passage conduit', [(x, OPEN_Y + .02, top - .012) for x in (7.2, 8.6)], .011, Q_['conduit'], 12); tube('passage conduit', [(x, OPEN_Y + .02, top - .012) for x in (8.9, 11.2)], .011, Q_['conduit'], 12)
    box('threshold', (.11, OPEN_W + .02, .010), (wall_x(0) - .035, OPEN_Y, .004), st, .003)
    for q in np.linspace(-1.15, 1.15, 8): cyl('screw', .009, .003, (wall_x(0) - .035, OPEN_Y + q, .010), iron, n=14, bevel=.0005)
    for s in (-1, 1):
        y = OPEN_Y + s * (OPEN_W / 2 - .075); tube('handrail', [(7.55, y + s * .05, .93), (7.60, y, .95), (9.5, y, .95), (13.1, y, .95)], .019, st, 18)
        for x in (7.95, 9.6, 11.2, 12.8): tube('rail bracket', [(x, y, .935), (x, y, .89), (x, y + s * .07, .87)], .008, iron, 10); cyl('rose', .028, .008, (x, y + s * .071, .87), iron, (math.pi / 2, 0, 0), 24, bevel=.001)

