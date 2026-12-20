"""Furniture, services, lamps and scanned props; near() assembles our half, the far half is the same collection mirrored."""
import bpy, math, numpy as np
from pathlib import Path
from st.dim import *
from st import mats as Q, kit as K, shell as H
from st.shell import Q_, g, _PZ, _PXz
from st.kit import box, cyl, tube, arc, extrude, mesh, grid_faces, link, COL
R = Path(__file__).resolve().parents[1]
zc_at = lambda x: float(SPR + (CROWN - SPR) * math.sqrt(max(0., 1 - (x / HW) ** 2)))      # vault height above x

def poster(i, cy, w, mfr):
    """glazed frame and pasted sheets that follow the curve of the wall."""
    s0, s1, b = s_at_z(.60), s_at_z(2.50), .105; W = w / 2; n = 36
    def on(y, s, e): x, z, _, _, nx, nz = vault(s); return np.stack([x + nx * e, np.broadcast_to(y, np.shape(x)), z + nz * e], -1)
    sec = [(0., -.02), (0., .030), (.010, .044), (.032, .050), (.046, .040), (.064, .058), (.086, .054), (b - .004, .036), (b, .006)]; V = []
    for d, e in sec:
        a, c, l, r = s0 + d, s1 - d, cy - W + d, cy + W - d; ss = np.linspace(a, c, n); V.append(np.concatenate([on(l, ss, e), on(np.linspace(l, r, n), np.full(n, c), e), on(r, ss[::-1], e), on(np.linspace(r, l, n), np.full(n, a), e)]))
    m = 4 * n; k = np.arange(len(sec) * m).reshape(len(sec), m); q = np.roll(k, -1, 1); o = mesh('poster frame', np.concatenate(V), np.stack([k[:-1], q[:-1], q[1:], k[1:]], -1).reshape(-1, 4)[:, ::-1], mfr, True); o.data.set_sharp_from_angle(angle=.5)
    yy, ss = np.meshgrid(np.linspace(cy - W + b - .004, cy + W - b + .004, 90), np.linspace(s0 + b - .004, s1 - b + .004, 60), indexing='ij'); wr = .0022 * np.sin(yy * 9 + ss * 3) * np.sin(ss * 4) + .0012 * np.sin(ss * 13 - yy * 4) + g.normal(0, .0004, yy.shape)
    x, z, _, _, nx, nz = vault(ss); e = .012 + wr; uv = np.stack([(cy + W - yy) / (2 * W), (ss - s0) / (s1 - s0)], -1); mesh('poster', np.stack([x + nx * e, yy, z + nz * e], -1).reshape(-1, 3), grid_faces(90, 60), Q.picture(f'poster {i}', R / 'maps' / f'poster{i}.jpg', .62), True, uv={'UVMap': uv.reshape(-1, 2)})

def sign(cy):
    """enamelled steel plate, slightly domed, on spacers."""
    w, h = 2.9, .612; z = 2.02 + h / 2 + .03; tilt = math.atan2(wall_x(z + h / 2) - wall_x(z - h / 2), h); x = wall_x(z) - .06; a, b = np.meshgrid(np.linspace(-1, 1, 50), np.linspace(-1, 1, 12), indexing='ij')
    e = np.clip((np.maximum(np.abs(a) * w / 2 - w / 2, np.abs(b) * h / 2 - h / 2) + .03) / .03, 0, 1); o = mesh('station name', np.stack([.012 * e ** 2 - .004 * np.cos(a * 1.57) * (1 - b * b), a * w / 2, b * h / 2], -1).reshape(-1, 3), grid_faces(50, 12), Q_['name'], True, uv={'UVMap': np.stack([(1 - a) / 2, (b + 1) / 2], -1).reshape(-1, 2)}); o.location = (x, cy, z); o.rotation_euler = (0, tilt, 0)
    for s in (-1, 1):
        for t in (-1, 1): q = t * (h / 2 - .055); cyl('sign bolt', .011, .012, (x - .004 + q * math.tan(tilt), cy + s * (w / 2 - .055), z + q), Q_['steel'], (0, math.pi / 2, 0), 18, bevel=.004)
    for t in (-1., 0, 1.): cyl('spacer', .012, .10, (x + .055, cy + t, z), Q_['rust'], (0, math.pi / 2, 0), 10)

def bench(cy):
    x = wall_x(.45) - .46; ml, mi = Q_['slat'], Q_['iron']; w = 1.9; seat = [.455, .451, .449, .451, .457]
    for k in range(5): box('slat', (.072, w, .030), (x - .17 + k * .084, cy, seat[k]), ml, .007, (0, .03, 0), 3)
    for k in range(4): box('slat', (.026, w, .078), (x + .235 + .018 * k, cy, .56 + .098 * k), ml, .007, (0, .18, 0), 3)
    for s in (-1, 0, 1):
        y = cy + s * (w / 2 - .16); tube('bench leg', arc([(x - .20, y, 0.), (x - .16, y, .425), (x + .20, y, .43), (x + .315, y, .92)], .09, 9), .016, mi, 12); tube('bench leg', arc([(x + .28, y, 0.), (x + .19, y, .28), (x + .12, y, .43)], .08, 7), .014, mi, 12)
        for q in (x - .20, x + .28): cyl('foot', .042, .010, (q, y, .006), mi, n=24, bevel=.003)
        for k in range(5): cyl('rivet', .008, .006, (x - .17 + k * .084, y, seat[k] + .017), Q_['steel'], n=12, bevel=.002)

def lamps(side):
    """the emitters: one object per tube so every lamp on each platform can fail on its own."""
    out = []; n = 14; a = np.linspace(0, 2 * np.pi, n, endpoint=False); ys = np.linspace(-.578, .578, 15); q = np.arange(15 * n).reshape(15, n); j = np.roll(q, -1, 1); f = np.stack([q[:-1], j[:-1], j[1:], q[1:]], -1).reshape(-1, 4)
    v = np.stack([np.tile(.013 * np.cos(a), 15), np.repeat(ys, n), np.tile(.013 * np.sin(a), 15)], 1)
    for i, y in enumerate(np.arange(LAMP_P / 2, L, LAMP_P)):
        for k in (-1, 1): o = mesh(f'tube {side:+d} {i:02d} {k:+d}', v, f, Q_['tube'], True, attrs=dict(end=np.repeat(ys / .578, n))); o.location = (side * LAMP_X + k * .052, y, LAMP_Z - .020); o['gain'] = 1.; o['age'] = float(g.random()) ** 2 * .6; o['lamp'] = i; o['side'] = side; out.append(o)
    return out

def fixtures():
    mh = Q_['enamel white']; zc = zc_at(LAMP_X)
    for y in np.arange(LAMP_P / 2, L, LAMP_P):
        extrude('batten', [(LAMP_X + a, LAMP_Z + b) for a, b in [(-.030, 0.), (-.034, .010), (-.034, .052), (-.026, .060), (.026, .060), (.034, .052), (.034, .010), (.030, 0.)]], y - .625, y + .625, mh, angle=30)
        for s in (-1, 1):
            for k in (-1, 1): box('lampholder', (.030, .022, .052), (LAMP_X + k * .052, y + s * .606, LAMP_Z - .018), Q_['cap'], .006); cyl('tube cap', .0135, .022, (LAMP_X + k * .052, y + s * .586, LAMP_Z - .020), Q_['steel'], (math.pi / 2, 0, 0), 18, bevel=.001)
            box('end plate', (.085, .018, .062), (LAMP_X, y + s * .633, LAMP_Z + .026), mh, .005); yy = y + s * .42; cyl('hanger', .0042, zc - LAMP_Z - .05, (LAMP_X, yy, (zc + LAMP_Z + .05) / 2), Q_['steel'], n=8, bevel=0); cyl('rose', .028, .014, (LAMP_X, yy, zc - .012), Q_['steel'], (0, .5, 0), 18, bevel=.004)
        box('junction', (.07, .10, .05), (LAMP_X, y, LAMP_Z + .088), Q_['conduit'], .006)
    tube('lamp conduit', [(LAMP_X, y, LAMP_Z + .091 + .006 * math.sin(y * 2.03)) for y in np.linspace(0, L, 300)], .0105, Q_['conduit'], 10)

def services():
    def along(z, r, mat, off, wob=.004):
        x = wall_x(z) - off; tube('service', [(x + wob * math.sin(y * 1.3 + z * 7), y, z + wob * math.sin(y * 2.2 + z * 3)) for y in np.linspace(0, L, 225)], r, mat, 12)
        for y in np.arange(.3, L, 1.15): box('saddle', (.012, .030, r * 2 + .05), (x + off - .012, y, z), Q_['steel'], .003); tube('saddle', [(x + off - .012, y, z + r + .006), (x - r - .003, y, z + r * .6), (x - r - .004, y, z - r * .6), (x + off - .012, y, z - r - .006)], .0035, Q_['steel'], 6)
    along(2.78, .030, Q_['pipe'], .07); along(2.90, .013, Q_['conduit'], .035); along(2.95, .013, Q_['conduit'], .035); along(3.00, .008, Q_['rubber'], .022, .012)
    for y, z0 in [(12.35, 1.35), (30.6, 1.45), (34.9, .4), (49.5, 1.2)]:
        tube('drop conduit', [(wall_x(z) - .028, y, z) for z in np.linspace(2.88, z0, 14)], .0105, Q_['conduit'], 10); box('box', (.055, .11, .13), (wall_x(z0 - .06) - .035, y, z0 - .06), Q_['enclosure'], .008)
        for z in np.arange(z0 + .2, 2.8, .55): box('saddle', (.008, .05, .016), (wall_x(z) - .016, y, z), Q_['steel'], .002)
    for y in (6.2, 28.4, 37.3):
        x = lambda z: float(np.interp(z, _PZ, _PXz)) - .07; tube('downpipe', [(x(z), y, z) for z in np.linspace(4.3, .04, 34)], .038, Q_['pipe'], 18)
        for z in (.35, 1.6, 2.5, 3.6): cyl('collar', .046, .05, (x(z), y, z), Q_['pipe'], n=24, bevel=.006)

def place(key, loc, rotz=0., scale=1., tilt=(0., 0.), pick=None):
    """a scanned set (or the named part of one), resting on loc."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(R / f'assets/mod/{key}/{key}.gltf')); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']; sel = [o for o in ms if pick is None or pick in o.name] or ms; P = np.array([o.matrix_world @ K.Vector(b) for o in sel for b in o.bound_box]); lo, hi = P.min(0), P.max(0); base = K.Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    T = K.Matrix.Translation(loc) @ K.Euler((tilt[0], tilt[1], rotz)).to_matrix().to_4x4() @ K.Matrix.Scale(scale, 4); W = {o: T @ base @ o.matrix_world for o in sel}
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
    for o in sel: o.parent = None; o.matrix_world = W[o]; link(o)
    print(key, np.round(hi - lo, 2), [o.name for o in ms][:8])
    return sel

def materials():
    C, P = Q.concrete, Q.painted
    Q_.update(tile=Q.tile(), tile2=Q.tile('tile passage', wall=False), grout=Q.grout(), mortar=C('mortar', 'concrete_floor_worn_001', 1.5, .55, .5, .5, .85), floor=Q.floor(), edge=Q.coping(), tact=Q.tactile(), concd=C('platform side', 'concrete_wall_006', 1., .72, .6, .6, .85), tunnel=C('tunnel lining', 'concrete_wall_006', .7, .45, .6, .6, .85),
        skirt=C('skirting stone', 'brushed_concrete', 1.8, .55, .4, .55, .6), pfloor=Q.asphalt(), ballast=Q.ballast(), bed=Q.bed(), sleeper=Q.wood(), board=Q.wood('guard board', '3a3026', '6a5a44'), slat=P('bench paint', '4a2a1c', rough=.34, rustiness=0., dirt=.6), rail=Q.rail())
    Q_.update(rust=P('rusty iron', '2c1d14', rough=.7, rustiness=1.4), iron=P('cast iron', '1c211e', rough=.42), steel=Q.steel(), rubber=Q.plain('cable', '15140f', .55), porcelain=Q.plain('porcelain', '4a2c1c', .15), conduit=P('conduit', 'a7a292', rough=.45), pipe=P('pipe', '6d7a6c', rough=.42, rustiness=.8), enclosure=P('grey box', '84877f', rough=.4),
        cap=Q.plain('lampholder', 'cfcabb', .4), tube=Q.tube(), dark=Q.plain('dark', '050505', .9), frame=Q.tile('frame ceramic', ('6b4a1e', '8a6428'), False), name=Q.picture('enamel', R / 'maps/sign.png', .16, False, .6)); Q_['enamel white'] = P('enamel white', 'c9c6b8', rough=.3, rustiness=.35, dirt=.7)

def near(props=True):
    q = Q_; H.sidewall(q['tile'], q['grout']); H.skirting(q['skirt']); H.platform(q['floor'], q['edge'], q['tact'], q['concd']); H.track(q['rail'], q['sleeper'], q['ballast'], q['bed']); H.passage(q['tile2'], q['skirt'], q['pfloor'], q['mortar'])
    for i, (y, w) in enumerate(POSTERS): poster(i, y, w, q['frame'])
    for y in SIGNS: sign(y)
    for y in (21.1, 32.6, 43.5): bench(y)
    fixtures(); services()
    for y, s in ((0., 1), (L, -1)): H.endwall(y, s, q['tile2'], q['mortar'], q['skirt'], q['tunnel'])
    from st import props as X; X.extras(); X.passage_fit()
    if not props: return
    x = wall_x(.3); place('vintage_suitcase', (x - .62, 34.15, .003), 1.35, pick='_01'); place('metal_trash_can', (x - .42, 28.9, .003), .4); place('security_camera_01', (wall_x(2.62) - .2, 14.2, 2.45), 2.6); place('WetFloorSign_01', (5.35, 24.6, .003), .5)
    place('utility_box_01', (x - .4, 54.6, 0.), -1.57); place('plastic_broom', (x - .2, 36.75, 0.), .2, tilt=(0., .2)); place('trashbag', (x - .5, 29.65, 0.), .7)
