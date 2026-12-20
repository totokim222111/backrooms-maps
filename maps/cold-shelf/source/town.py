"""where everything stands on the shelves. objects: name -> dict(look -> mesh), plus zone, move"""
from cold import *; import cold; from cold import _ball, _slab; from pathlib import Path
O = {}; LAMPS = []
def put(name, zone='in', move=None, **looks): O[name] = dict(zone=zone, move=move, looks={k: (join(v) if isinstance(v, (list, tuple)) else v) for k, v in looks.items() if v is not None and len(v)})
def at(d, x, y, rz=0., lean=(0., 0.), z=None, s=1.): return {k: turn(v, (x, y, float(Z(x, y)) if z is None else z), rz, lean[0], lean[1], s) for k, v in d.items()}
CARTONS = [  # x, y, turn, height, art, seed, lit, lean
 (4.2, 15.5, .07, 24., 'carton_a', 11, 0., (0, 0)), (-19.5, 15, -.12, 24., 'carton_b', 12, .55, (0, 0)), (-32.6, 24, .10, 24., 'carton_c', 13, .5, (0, 0)), (20.5, 22, .16, 24., 'carton_e', 14, .6, (0, 0)), (33.2, 33, -.06, 20.5, 'carton_d', 15, .45, (0, 0)), (-20.2, 38.5, .05, 24., 'carton_d', 16, .6, (0, 0)), (-33, 49, -.08, 24., 'carton_a', 17, .5, (0, 0)), (19.2, 49, -.10, 24., 'carton_f', 18, .62, (0, 0)), (33.5, 62, .2, 24., 'carton_b', 19, .5, (0, 0)), (-31.8, 79, .12, 20.5, 'carton_e', 20, .5, (0, 0)), (31.5, 96, -.15, 24., 'carton_c', 21, .5, (0, .0)),
 (-30, 128, .3, 24., 'carton_f', 22, .42, (0, .05)), (29, 152, .5, 24., 'carton_a', 23, .4, (-.10, -.03)), (-27, 176, -.4, 24., 'carton_b', 24, .35, (-.16, .05)), (25, 203, .9, 20.5, 'carton_e', 25, .3, (-.24, -.08)), (-22, 226, .35, 24., 'carton_c', 26, .25, (-.36, .12)), (21, 251, -.6, 24., 'carton_d', 27, .2, (-.55, -.2)), (-15, 274, .9, 24., 'carton_f', 28, .12, (-.85, .25))]
SPOTS = [(-18.6, 60, 7.2), (-17.5, 97, 6.), (-29.5, 106, 6.), (19, 80, 12.5), (21.5, 121, 10), (21.5, 112, 10), (21.5, 130, 10), (-16, 148, 9), (6.5, 69, 2.6), (-8.2, 82, 2.3), (9.5, 91, 2.4), (-25, 152, 12), (9, 168, 6)]
def ground_taken(x, y, pad=0.): return any(abs(x - c[0]) < 7.6 + pad and abs(y - c[1]) < 7.6 + pad for c in CARTONS) or any(np.hypot(x - a, y - b) < r + pad for a, b, r in SPOTS)
def build():
    g = np.random.default_rng(5); O.clear()
    put('tunnel', std=[tunnel(), backwall()]); put('icicles', std=icicles()); put('rack', std=rack()); put('shelf', floor=shelfglass()); put('trims', std=trims()); put('bulb', bulb=bulb())
    for i, (x, y, rz, H, art, sd, lit, lean) in enumerate(CARTONS):
        c = at(carton(H, 0, sd, lit, dress=i > 0, door=i > 0), x, y, rz, lean); put(f'carton{i:02d}', move='taken' if i == 0 else None, **{art: c['art'], 'std': c['std'], 'room': c['room']})
    # jars
    for n, (x, y, r, h, lab, lid) in dict(pickles=(-18.6, 60, 6.1, 19.5, 'label_pickle', 'brass'), jam=(-17.5, 97, 5., 13.5, 'label_jam', 'red'), jam2=(-29.5, 106, 5., 13.5, 'label_jam', 'steel')).items():
        gl, L = jar(r, h, lid=lid); a = g.uniform(-.5, .5) + (1.1 if x < 0 else -1.1)
        put('jar_' + n, jar=turn({**gl, 'M': np.full_like(gl['M'], dict(pickles=0, jam=1, jam2=1)[n])}, (x, y, 0), a), std=turn(L, (x, y, 0), a), **{lab: turn(wrap(r, h * .2, h * .64, 0), (x, y, 0), a)})
    b = bottle(); put('milkbottle', jar=turn({**b, 'M': np.full_like(b['M'], 2)}, (-36.5, 66, 0)), std=turn(lathe([(3.1, 30.4), (3.2, 30.5), (3.2, 31.5), (2.9, 31.8), (.01, 31.8)], 'foil', 60, (1., .45, .35, 0), wob=lambda t: 1 + .02 * np.cos(t * 30)), (-36.5, 66, 0)))
    # eggs
    T = turn(tray(2, 5), (21.5, 121, 0), .06); st, ro = [T], []
    for i in range(2):
        for j in range(5):
            if (i, j) == (0, 3): continue
            e = egghouse(i * 5 + j + 1); q = turn(dict(P=np.array([[(i - .5) * 7.5, (j - 2) * 7.5, .45]], np.float32), N=np.zeros((1, 3), np.float32)), (21.5, 121, 0), .06)['P'][0]; e = {k: turn(v, q, g.uniform(0, 6.28), *g.uniform(-.05, .05, 2)) for k, v in e.items()}; st.append(e['std']); ro.append(e['room'])
    put('eggs', std=st, room=ro); put('shell', std=turn(halfshell(), (-16, 148, 0), .4, -.95, .1), room=_ball((-15.2, 145.6, 1.1), .5, (1., .58, .16), .999)); P = O['shell']['looks']['std']['P']; P[:, 2] -= P[:, 2].min() + .05
    put('yolk', std=[tint(puddle(-12, 139, 3.2, 7), (.97, .93, .86)), turn(blob(1.5, 'red', (1., .62, .06, .6), 3, .04, 1, sq=(1, 1, .62)), (-12.3, 138.6, .75))])
    # street lamps made of toothpicks
    st, ro = [], []; LAMPS.clear()
    for x, y in ((9.6, 33), (-9.2, 50), (9.8, 61), (-9.4, 72), (9.4, 103), (-8.8, 112), (8.8, 141), (-8.5, 166), (10, 186)):
        d, o = lampstick(g); a = np.pi if x > 0 else 0.; d = at(d, x, y, a + g.uniform(-.4, .4)); st.append(d['std']); ro.append(d['room']); LAMPS.append(d['room']['P'].mean(0))
    put('lamps', std=st)
    # cables between the towers, with small bulbs
    ca = []
    for a, b, s in ((vec(-14.2, 36, 17), vec(13.9, 47, 15), 2.6), (vec(-14.9, 41, 21), vec(14, 52, 20), 3.), (vec(-14, 12, 19), vec(14.8, 24, 18), 3.2), (vec(14.5, 45, 10), vec(-12.8, 60, 12), 2.2)):
        t = np.linspace(0, 1, 40)[:, None]; p = a * (1 - t) + b * t - vec(0, 0, 1) * s * 4 * t * (1 - t); ca.append(tube(p, .045, 'black', 6)); ro += [_ball(p[i] - vec(0, 0, .16), .10, HUE[(i // 3) % 4], .999) for i in range(3, 38, 3)]
    put('cables', std=ca); O['lamps']['looks']['room'] = join(ro)
    # small things on the glass
    st = []; pts = []
    while len(pts) < 900:
        x, y = g.uniform(-41, 41), g.uniform(4, 300)
        if not ground_taken(x, y, .3): pts.append((x, y, float(Z(x, y))))
    pts = np.array(pts)
    for p in pts[:260]: r = .08 + .5 * g.random() ** 2.2; r = min(r, .10 + .05 * abs(p[0])); st.append(turn(blob(r, 'crumb', (1., .82, .55, 0), g.uniform(0, 99), .6, 1.9, (18, 12), (1, .8, .7)), p + vec(0, 0, r * .45), g.uniform(0, 6)))
    st.append(crystals(420, pts[260:680], g.uniform(.05, .16, 420))); st.append(crystals(60, pts[680:740], g.uniform(.5, .95, 60), 'sugar')); n = 900; st.append(crystals(n, vec(6.8, 47, 0) + np.stack([g.normal(0, 1.6, n), g.normal(0, 2.1, n), np.zeros(n)], 1), g.uniform(.06, .13, n)))
    for k, (x, y) in enumerate([(4.8, 57), (-6.2, 64), (3.4, 77), (10.2, 84), (-4.4, 101), (5.6, 109), (-10.5, 124), (3.2, 133), (-3.6, 153), (12, 160), (-12, 187), (6, 197), (-5, 211), (10, 222)]): st.append(turn(blob(.62, 'plaster', (.24, .46, .07, .5), k, .16, 1.5, (60, 40), (1, 1, .94)), (x, y, float(Z(x, y)) + .56), k))      # frozen peas
    put('crumbs', std=st); put('spill', std=[puddle(-12.2, 27.5, 3.1, 2), puddle(13.2, 66.5, 2.4, 5), turn(puddle(0, 0, .9, 9), (-9.2, 33.6, 0))])
    # under our feet, on the lower shelf
    pot = [lathe([(.01, .0), (17.5, 0), (18.6, .9), (18.8, 2), (18.8, 15.4), (19.6, 15.9), (19.6, 16.4), (18.9, 16.5), (18.2, 16.1), (18.1, 2), (.01, 1.2)], 'enamel', 120, (.36, .55, .62, 0), step=1.), *[tube(bend([(s * 18.5, -3.4, 12), (s * 22.6, -3.4, 12.6), (s * 22.6, 3.4, 12.6), (s * 18.5, 3.4, 12)], 8, 1.6), .62, 'black', 12) for s in (-1, 1)]]
    put('pot', std=turn(join(pot), (-9., 47, LOW), .5), galaxy=turn(lathe([(18.2, 12.6), (.01, 12.6)], 0, 90, crease=90, step=1.), (-9., 47, LOW)))
    cans = []; spots = ((27, 34), (30, 52), (18, 66), (33, 82), (-32, 20), (-34, 92))
    for x, y in spots: r, h = 5.2, 15.5; cans.append(turn(lathe([(.01, .2), (4.7, .2), (5.2, 0), (5.3, .3), (5.15, .6), (5.15, h - .6), (5.3, h - .3), (5.2, h), (4.8, h - .25), (4.7, h - .55), (3.3, h - .5), (3.2, h - .6), (.01, h - .55)], 'steel', 90, crease=50, step=.6), (x, y, LOW)))
    put('cans', std=cans, label_can=[turn(wrap(5.16, .9, 14.6, 0, -np.pi, np.pi), (x, y, LOW), a) for (x, y), a in zip(spots, (0, 1.2, 2.5, -.7, 1., .4))]); put('butter', label_butter=turn(wrapblock(), (-31, 108.5, LOW), .3))
    plate = lathe([(.01, .5), (9, .5), (11.5, 1.2), (14, 2.6), (14.2, 2.8), (14, 2.95), (11.2, 1.6), (9, 1.05), (.01, 1.0)], 'porcelain', 110, step=.8); put('plates', std=[turn(plate, (14, 100, LOW)), turn(plate, (-20, 78, LOW))])
    dew(g); props(g); hoar(g); return O
def wrapblock():
    b = rbox((-9, -5, 0), (9, 5, 5.6), 0, .5, 1.5, 3); b['P'] = b['P'] + ((.12 * fbm(b['P'] * .9, 3))[:, None] * b['N']).astype(np.float32); b['U'] = np.stack([(b['P'][:, 0] + 9) / 18, np.clip((b['P'][:, 1] + 5 + b['P'][:, 2]) / 16, 0, 1)], 1).astype(np.float32); return b
def dew(g):
    """water that has settled on glass, board and wire"""
    base = lathe([(1., 0), (.97, .16), (.88, .33), (.72, .48), (.5, .59), (.25, .645), (.004, .66)], 0, 16, crease=90); hi = lathe([(np.sin(a) + .004, .66 * np.cos(a)) for a in np.linspace(np.pi / 2, 0, 12)], 0, 30, crease=90); L = []
    def add(p, N, r, big=False):
        N = unit(np.asarray(N, float)); T = unit(np.cross(N, vec(.3, .5, .81) if abs(N[2]) < .9 else vec(1, 0, 0))); A = np.stack([T, np.cross(N, T), N], 1); b = hi if big else base; w = 1 + .10 * np.sin(np.arctan2(b['P'][:, 1], b['P'][:, 0]) * 2 + r * 91)
        L.append({**b, 'P': ((b['P'] * np.stack([w, 2 - w, np.ones_like(w)], 1) * r) @ A.T + p).astype(np.float32), 'N': (b['N'] @ A.T).astype(np.float32), 'U': b['P'][:, :2].astype(np.float32)})
    for k in range(5200):                                                                 # on the glass shelf, denser at the front and along the walk
        y = 3 + 200 * g.random() ** 1.6; x = np.clip(g.normal(0, 15), -42, 42) if g.random() < .7 else g.uniform(-42, 42)
        if ground_taken(x, y, -.6): continue
        r = .04 + .50 * g.random() ** 5.5; r = min(r, .07 + .10 * abs(x)) if y < 190 else r; add(vec(x, y, float(Z(x, y)) - .004), (0, 0, 1), r, r > .2)
    for x, y, rz, H, *_ in CARTONS[1:11]:
        for k in range(620):
            f = g.integers(4); th = rz + f * np.pi / 2; T = vec(np.cos(th), np.sin(th), 0); N = vec(np.sin(th), -np.cos(th), 0); u = g.uniform(-.46, .46) * W; z = H * g.random() ** .8; r = .03 + .22 * g.random() ** 4; pw = W / 4; a = (u + W / 2) % pw - pw / 2
            if abs(a) < .62 + r and z > 2.4: continue
            add(vec(x, y, z) + T * u + N * (W / 2 + .19 * np.sin(np.pi * (u / W + .5)) * np.sin(np.pi * z / H) - .01), N, r)
    for x, y, r0, h in ((-18.6, 60, 6.1, 19.5), (-17.5, 97, 5., 13.5), (-29.5, 106, 5., 13.5), (-36.5, 66, 4.95, 16)):
        for k in range(900): a = g.uniform(0, 6.28); z = g.uniform(.8, h * .72); r = .03 + .26 * g.random() ** 4; N = vec(np.cos(a), np.sin(a), 0); add(vec(x, y, z) + N * (r0 - .01), N, r)
    put('dew', drop=L)
def raspberry(seed):
    """about ninety little balls round a hollow cone, one unit high"""
    g = np.random.default_rng(seed); o = []; rows = 9
    for j in range(rows):
        h = j / (rows - 1); R = .40 * np.sin(np.pi * (.13 + .72 * h)) ** .72 * (1 - .10 * h) + .015; n = max(int(2 * np.pi * R / .145), 5); z = .10 + .80 * h
        for i in range(n):
            a = (i + .5 * (j % 2) + g.normal(0, .05)) / n * 2 * np.pi; r = g.uniform(.078, .092); c = np.array([R * np.cos(a), R * np.sin(a), z + g.normal(0, .008)]); u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 21), np.linspace(1e-3, np.pi - 1e-3, 14), indexing='ij'); d = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), -np.cos(v)], -1); d[-1] = d[0]; q = d * r * (1 + .05 * fbm(d * 1.7 + g.uniform(0, 50), 2)[..., None]); q[-1] = q[0]; k = g.uniform(.72, 1.18); o.append(surf(c + q * np.array([1.04, 1.04, 1.12]), 'berrymat', (min(k, 1), .55 * k, .62 * k, 0)))
            if g.random() < .8: t = c + np.array([np.cos(a), np.sin(a), .1]) * r; e = t + np.array([np.cos(a + g.normal(0, .5)), np.sin(a + g.normal(0, .5)), g.uniform(-.2, .7)]) * g.uniform(.03, .07); o.append(tube([t, (t + e) / 2 + g.normal(0, .004, 3), e], .0028, 'straw', 4, (.8, .62, .4, 0)))
    o.append(turn(lathe([(.30, .90), (.22, .93), (.15, .80), (.08, .45), (.01, .40)], 'berrymat', 30, (.8, .45, .5, 0)), (0, 0, 0))); return join(o)
def props(g):
    k = [(6.5, 69, 4.6, .5, (.4, 0)), (-8.2, 82, 4.0, 2., (1.2, .3)), (9.5, 91, 4.3, 4., (.1, .9)), (-6.4, 119, 3.8, 1., (2., .2)), (8.6, 176, 4.2, 5., (.8, .8))]; L = []
    for i, (x, y, s, a, l) in enumerate(k): q = turn(raspberry(i), (0, 0, 0), a, l[0], l[1], s * 1.12); q['P'] = q['P'] + np.array([x, y, float(Z(x, y)) - .05 - q['P'][:, 2].min()], np.float32); L.append(q)
    put('berries', std=L)
    for k, places in dict(lettuce=[(19, 80, -.6, 24., .3, (0, 0))], cheese=[(-25, 152, -.1, 21., 1.2, (0, 0))], pickle=[(9, 168, -.15, 17., .9, (0, 0))], tomatoes=[(-20, 40, RACK + .2, 13.5, .4, (0, 0)), (15, 62, RACK + .2, 14.5, 2., (.1, 0)), (-6, 92, RACK + .2, 12.6, 4., (0, .12)), (28, 120, RACK + .2, 14., 1., (0, 0))]).items():
        f = Path(f'ref/{k}.glb')
        if not f.exists(): print('not there yet:', k); continue
        sk = Path(f'data/skin_{k}.npz')
        if sk.exists():
            q = np.load(sk); l = q['L']; s = np.median(l, 0); t = dict(pickle=lambda l: np.clip(l / s, .5, 1.7) * [.17, .23, .055], tomatoes=lambda l: np.where((l[:, 1:2] > l[:, :1] * .8), l * 1.6, np.clip(l / s, .55, 1.5) * [.62, .075, .03]), cheese=lambda l: np.clip(l * 1.25, .02, .85))[k](l); m = make(q['P'], q['N'], q['F'], 'berrymat', None, np.c_[np.clip(t, 0, 1), np.ones(len(l))])
        else: m, _, _ = glb(f)
        c = (m['P'].min(0) + m['P'].max(0)) / 2; m['P'] = ((m['P'] - c) / (m['P'].max(0) - m['P'].min(0)).max()).astype(np.float32); L = []
        for x, y, z, s, a, l in places: q = turn(m, (0, 0, 0), a, l[0], l[1], s); q['P'] = q['P'] + np.array([x, y, z - q['P'][:, 2].min()], np.float32); L.append(q)
        put('prop_' + k, **{'prop_' + k: L})
def hoar(g):
    """feathers of ice: cards cut out by a picture"""
    L = []; m = O['tunnel']['looks']['std']; P, N, C = m['P'], m['N'], m['C']; ok = np.flatnonzero((C[:, 3] > 200) & (P[:, 1] > 40) & (P[:, 1] < 300)); w = np.exp(-np.abs(P[ok, 1] - 150) / 90)
    for i in g.choice(ok, 7000, p=w / w.sum()):
        n = unit(N[i] + g.normal(0, .55, 3)); t = unit(np.cross(n, g.normal(size=3))); L.append(_feather(P[i] - N[i] * .15, t, n, g.uniform(.8, 2.6), g))
    for _ in range(2600):
        x, y = g.uniform(-42, 42), 30 + 230 * g.random()
        if ground_taken(x, y, .2) or (abs(x) < 4.5 and y < 190): continue
        a = g.uniform(0, 6.28); n = unit(vec(g.normal(0, .35), g.normal(0, .35), 1)); L.append(_feather(vec(x, y, float(Z(x, y)) - .03), vec(np.cos(a), np.sin(a), 0), n, g.uniform(.4, 1.5) * (1 + .6 * ss(y, 110, 200)), g))
    put('hoar', feather=L)
def _feather(o, t, n, s, g):
    w = s * .5; k = int(g.integers(4)); p = np.array([o - t * w, o + t * w, o + t * w + n * s, o - t * w + n * s]); b = np.cross(t, n); b = b if b @ vec(.2, -1, .3) > 0 else -b; u0, v0 = (k % 2) * .5, (k // 2) * .5; return make(p, np.broadcast_to(n * .7 + b * .5, (4, 3)), [[0, 1, 2], [0, 2, 3]], 0, [[u0, v0], [u0 + .5, v0], [u0 + .5, v0 + .5], [u0, v0 + .5]], (1, 1, 1, g.random()))
