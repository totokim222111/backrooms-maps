"""Four empty cars and a cab."""
import bpy, bmesh, math, numpy as np
from st.dim import *
from st import mats as Q, kit as K, props as X
from st.shell import Q_
from st.kit import box, cyl, lathe, tube, arc, extrude, mesh, grid_faces, link, COL, coll
from st.story import CARS, CARL
g = np.random.default_rng(21)
W2 = 1.20; FL = .02; Z0 = -.62; SILL = .92; HEAD = 1.74; CAN = 2.06; TOP = 2.46       # half width, floor, skirt, window sill/head, cantrail, roof

def car(cab=False):
    """one car, y from 0 (leading end) to CARL - .55, centred on x = 0."""
    Lc = CARL - .55; lo = Q.painted('train green', '1f3a2c', rough=.30, rustiness=.25, dirt=.6); up = Q.painted('train cream', 'b7ab86', rough=.30, rustiness=.2, dirt=.6); dk = Q_['iron']; st = Q_['steel']; inn = Q.painted('train inside', 'b9b596', rough=.35, rustiness=0., dirt=.35); fl = Q.plain('train floor', '2d2a27', .5); seat = Q.lacquer('train seat', '6e2a1c'); lampm = X.glow('train lamp', (1., .90, .70), 16.)
    doors = [2.2, 7.2, 12.2]; dw = 1.30; edges = [0.]
    for d in doors: edges += [d - dw / 2, d + dw / 2]
    edges.append(Lc)
    for s in (-1, 1):
        for i in range(len(edges) - 1):
            a, b = edges[i], edges[i + 1]; w = b - a; y = (a + b) / 2; isd = i % 2 == 1; off = .025 if isd else 0.; xx = s * (W2 - .02 - off); mlow, mup = (up, up) if isd else (lo, up); p = .07 if isd else .09
            box('side low', (.04, w - .004, SILL - Z0), (xx, y, (SILL + Z0) / 2), mlow, .004); box('side high', (.04, w - .004, CAN - HEAD), (xx, y, (HEAD + CAN) / 2), mup, .004)
            nwin = 2 if isd else max(1, int(round(w / 1.45))); step = (w - p) / nwin
            for k in range(nwin + 1): box('pillar', (.04, p, HEAD - SILL + .004), (xx, a + p / 2 + k * step, (SILL + HEAD) / 2), mup, .006)
            for k in range(nwin):
                ya, yb = a + p + k * step, a + (k + 1) * step; mesh('window', [(xx, ya, SILL), (xx, yb, SILL), (xx, yb, HEAD), (xx, ya, HEAD)], np.array([[0, 1, 2, 3]]), Q_['train glass'])
                for z in (SILL + .008, HEAD - .008): box('gasket', (.052, yb - ya + .02, .018), (xx, (ya + yb) / 2, z), dk, .003)
                for y2 in (ya, yb): box('gasket', (.052, .018, HEAD - SILL), (xx, y2, (SILL + HEAD) / 2), dk, .003)
            if isd: box('door seam', (.046, .012, CAN - Z0 - .3), (xx, y, (CAN + Z0) / 2 + .1), dk, 0); [cyl('handle', .011, .32, (s * (W2 + .012), y + q * .11, 1.05), st, n=12) for q in (-1, 1)]
        box('waist rail', (.03, Lc, .035), (s * (W2 + .004), Lc / 2, SILL - .05), st, .006); box('gutter', (.05, Lc, .03), (s * (W2 + .0), Lc / 2, CAN + .01), dk, .006)
    r = [(W2 * math.cos(a) ** .8 if math.cos(a) > 1e-6 else 0., CAN + (TOP - CAN) * math.sin(a) ** .8) for a in np.linspace(0, math.pi / 2, 12)]; sec = r + [(-x, z) for x, z in r[::-1]]; extrude('roof', sec, 0, Lc, Q.painted('roof', '3a3d3a', rough=.6, rustiness=.5), 6, closed=False); extrude('ceiling', [(x * .94, z - .07) for x, z in sec], .05, Lc - .05, inn, 6, closed=False)
    box('floor', (2 * W2 - .05, Lc, .06), (0, Lc / 2, FL - .03), fl, 0); box('underframe', (1.9, Lc - .3, .35), (0, Lc / 2, Z0 - .05), dk, .02)
    for y in np.arange(.9, Lc - .6, 1.25):
        box('lamp tray', (.17, .72, .03), (0, y, TOP - .115), inn, .005); box('train lamp', (.12, .66, .02), (0, y, TOP - .135), lampm, .006)
    for y in np.arange(1.1, Lc, 1.25):
        for s in (-1, 1): cyl('strap bar', .0, .0, (0, 0, -50), st) if False else None
    for s in (-1, 1): tube('rail', [(s * .55, y, 1.92) for y in np.linspace(.2, Lc - .2, 12)], .014, st, 10)
    for d in doors:
        for s in (-.55, .55): cyl('pole', .016, 1.92 - FL, (s, d - .78, (1.92 + FL) / 2), st, n=14, bevel=0); cyl('pole', .016, 1.92 - FL, (s, d + .78, (1.92 + FL) / 2), st, n=14, bevel=0)
    for a, b in [(3.15, 6.25), (8.15, 11.25)]:
        for y in np.linspace(a + .25, b - .25, 4):
            for s in (-1, 1): box('seat', (.86, .40, .09), (s * .70, y, .44), seat, .03, seg=3); box('seat back', (.86, .06, .50), (s * .70, y + (.20 if int(y * 3) % 2 else -.20), .72), seat, .028, seg=3); box('seat foot', (.05, .30, .40), (s * .70, y, .22), dk, .01)
    for y in (0.02, Lc - .02):
        if cab and y < 1: continue
        for s in (-1, 1): box('end wall', (.80, .04, CAN - Z0), (s * .80, y, (CAN + Z0) / 2), lo, .004)
        box('end top', (2 * W2 - .04, .04, .34), (0, y, CAN - .1), lo, .004); mesh('end cap', [(x, y, z) for x, z in sec], np.arange(len(sec))[None], lo)
    for y in (2.3, 4.0, Lc - 4.0, Lc - 2.3):
        for s in (-1, 1): cyl('wheel', .42, .12, (s * (GAUGE / 2 + .04), y, RAIL + .42), Q_['rust'], (0, math.pi / 2, 0), 36, bevel=.01)
    if cab: face(sec, lo, up, dk, st)

def face(sec, lo, up, dk, st):
    """slightly bowed cab front with a lit destination blind and two lamps."""
    bow = lambda x: -.16 * (1 - (x / W2) ** 2); n = 33; xs = np.linspace(-W2, W2, n)
    def band(nm, z0, z1, mat, xa=-W2, xb=W2, d=0., m=24): q = np.linspace(xa, xb, m); V = [(x, bow(x) - d, z) for z in (z0, z1) for x in q]; i = np.arange(2 * m).reshape(2, m); return mesh(nm, V, np.stack([i[0, :-1], i[0, 1:], i[1, 1:], i[1, :-1]], -1), mat, True)
    band('front low', Z0, SILL + .06, lo); band('front head', HEAD + .02, CAN + .02, lo); band('front dome', CAN + .02, TOP - .12, lo, -W2 * .72, W2 * .72); band('belt', SILL + .0, SILL + .05, st, d=.012); band('belt', Z0 + .25, Z0 + .34, up, d=.006); z0, z1 = SILL + .06, HEAD + .02
    cuts = [-W2, -W2 + .09, -.36, -.30, .30, .36, W2 - .09, W2]
    for k in range(7): band('front post' if k % 2 == 0 else 'windscreen', z0, z1, lo if k % 2 == 0 else Q_['train glass'], cuts[k], cuts[k + 1], m=8)
    X.quad('blind', (0, bow(0) - .02, CAN - .125), (.52, 0, 0), (0, 0, .085), X.glowpic('blind', X.MP / 'blind.png', 5.))
    box('cab back', (2.2, .05, 2.2), (0, 1.25, 1.1), dk, 0); box('buffer', (1.7, .18, .16), (0, -.22, Z0 + .02), dk, .03); box('coupler', (.24, .5, .24), (0, -.35, Z0 - .02), Q_['rust'], .03)
    for s in (-1, 1):
        x = s * .80; y = bow(x); lathe('headlamp rim', [(.135, 0.), (.140, .03), (.125, .045), (.112, .03), (.108, -.02)], (x, y, .42), st, (math.pi / 2, 0, 0), 36); lathe('headlamp', [(0., .020), (.06, .016), (.108, .0)], (x, y, .42), X.glow('headlamp', (1., .86, .62), 420.), (math.pi / 2, 0, 0), 36); lathe('marker', [(0., .014), (.03, .012), (.045, .0)], (s * .95, bow(.95) - .004, HEAD + .17), X.glow('marker', (1., .05, .02), 12.), (math.pi / 2, 0, 0), 20)
    for x in (-.7, .7): tube('wiper', [(x, bow(x) - .03, z1 - .02), (x + .1, bow(x) - .035, z0 + .18)], .006, dk, 6)

def train():
    """two collections (cab car, plain car) instanced behind one empty; returns the empty and the headlight objects."""
    m = Q.M('train glass'); t = m.t; gl = m.n('BsdfGlossy'); tr = m.n('BsdfTransparent'); df = m.n('BsdfDiffuse'); fr = m.n('Fresnel'); a, b = m.n('MixShader'), m.n('MixShader'); gl.inputs['Roughness'].default_value = .04; bf = m.n('NewGeometry').outputs['Backfacing']; m.put(fr.inputs[0], m.fmix(bf, 1.5, 1 / 1.5)); m.put(df.inputs[0], '4a4234'); tr.inputs[0].default_value = (.86, .90, .84, 1)
    n = m.noise(3., 6.); m.put(b.inputs[0], m.rng(n, .40, .75, .05, .34)); t.links.new(tr.outputs[0], b.inputs[1]); t.links.new(df.outputs[0], b.inputs[2]); t.links.new(fr.outputs[0], a.inputs[0]); t.links.new(b.outputs[0], a.inputs[1]); t.links.new(gl.outputs[0], a.inputs[2]); t.links.new(a.outputs[0], m.o.inputs[0]); Q_['train glass'] = m.m
    lib = []
    for nm, cb in (('car cab', True), ('car', False)): c = bpy.data.collections.new(nm); old = COL[0]; COL[0] = c; car(cb); COL[0] = old; lib.append(c)
    E = bpy.data.objects.new('train', None); link(E)
    for i in range(CARS): o = bpy.data.objects.new(f'train {i}', None); link(o); o.instance_type = 'COLLECTION'; o.instance_collection = lib[0 if i == 0 else 1]; o.location = (TRK, i * CARL, 0.); o.parent = E
    hl = []
    for s in (-1, 1): l = bpy.data.lights.new('headlight', 'SPOT'); l.energy = 5200.; l.color = (1., .86, .64); l.spot_size = math.radians(46); l.spot_blend = .7; l.shadow_soft_size = .09; o = bpy.data.objects.new('headlight', l); link(o); o.location = (TRK + s * .80, -.30, .42); o.rotation_euler = (math.radians(-90 - 2.5), 0, 0); o.parent = E; hl.append(o)
    for s in (-1, 1): o = lathe('tail lamp', [(0., .016), (.04, .012), (.06, 0.)], (TRK + s * .86, CARS * CARL - .55 + .02, .50), X.glow('tail', (1., .04, .02), 40.), (-math.pi / 2, 0, 0), 24); o.parent = E
    return E, hl
