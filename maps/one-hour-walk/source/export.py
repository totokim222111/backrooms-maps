"""python export.py [glb] [solid] [light] [props] [walk] [plan] [scene]      -> out/  (without a word: all of them)"""
import sys
import cv2; from common import *; from glb import Glb; from light import GROUP, beside; from mesh import rects, MATS
A = sys.argv[1:]; do = lambda k: not A or k in A; NAME = 'one_hour_walk'; EMIT = 40.; OUT.mkdir(parents=True, exist_ok=True)
TEXED = {'paper_lily': 'paper_lily', 'carpet': 'carpet', 'ceiling': 'ceiling', 'paper_plain': 'paper_plain', 'white_paint': 'white_paint', 'vinyl': 'vinyl', 'cloth': 'cloth', 'wood': 'wood', 'cardboard': 'cardboard', 'steel': 'steel', 'trim': 'trim', 'trim_white': 'trim_white', 'armchair': 'armchair'}
PLAIN = {'void': ((.012, .010, .008), 0., .95), 'lamp_frame': ((.52, .47, .36), .3, .4), 'glass': ((.012, .014, .013), 0., .12), 'brass': ((.42, .32, .14), .9, .35), 'feet': ((.05, .025, .012), 0., .5), 'plate': ((.50, .43, .29), 0., .4)}
def materials(G, use):
    m = {}
    for k in use:
        if k in TEXED:
            T = OUT / 'textures'; q = dict(name=k, pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.picture(T / f'{k}_color.jpg')), metallicRoughnessTexture=dict(index=G.picture(T / f'{k}_orm.jpg')), metallicFactor=1., roughnessFactor=1.))
            if (T / f'{k}_normal.jpg').exists(): q['normalTexture'] = dict(index=G.picture(T / f'{k}_normal.jpg'))
            m[k] = G.mat(**q)
        elif k == 'lamp': G.ext.add('KHR_materials_emissive_strength'); m[k] = G.mat(name=k, pbrMetallicRoughness=dict(baseColorFactor=[.5, .47, .4, 1], metallicFactor=0., roughnessFactor=.5), emissiveFactor=[1., .90, .66], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=9.)))
        elif k == 'water': m[k] = G.mat(name=k, pbrMetallicRoughness=dict(baseColorFactor=[.05, .075, .045, .62], metallicFactor=0., roughnessFactor=.05), alphaMode='BLEND')
        else: c, me, ro = PLAIN[k]; m[k] = G.mat(name=k, pbrMetallicRoughness=dict(baseColorFactor=[*c, 1.], metallicFactor=me, roughnessFactor=ro))
    return m
def chair_prims(G, m, light=None, shared={}):
    c = np.load(WORK / 'chair.npz')
    if id(G) not in shared: shared[id(G)] = dict(POSITION=G.acc(yup(c['P']).astype('<f4'), 'VEC3', mm=True), NORMAL=G.acc(yup(c['N']).astype('<f4'), 'VEC3'), TEXCOORD_0=G.acc(c['UV'].astype('<f4'), 'VEC2')), [G.index(c['T'][c['mat'] == k], len(c['P'])) for k in (0, 1)]
    a, i = shared[id(G)]; a = dict(a); (a.update(_LIGHT=G.acc(light.astype('<f4'), 'VEC3')) if light is not None else None); return [dict(attributes=a, indices=i[0], material=m['armchair']), dict(attributes=a, indices=i[1], material=m['feet'])]
def spin(c):
    """rotation of an armchair in glTF axes: dr quarter turns about the vertical, and head down for the one on the ceiling"""
    k = c['dr'] * np.pi / 2; q = np.array([0, np.sin(k / 2), 0, np.cos(k / 2)])
    return q.round(6).tolist()
if do('glb'):
    G = Glb('one-hour-walk export.py'); g = np.load(WORK / 'geo.npz'); names = list(g['mats']); P, N, U, L, m, zone, chunk, col = (g[k] for k in ('P', 'N', 'U', 'L', 'm', 'zone', 'chunk', 'col')); base, chan = m % 100, m // 100; M = materials(G, [n for n in names if n != 'concrete'] + ['armchair', 'feet']); p = Plan(); tris = 0; IDX = np.array([0, 1, 2, 0, 2, 3])
    ox = G.node
    for n in range(1, 13):
        kids = []; z = zone == n
        for c in range(16):
            for b in np.unique(base[z & (chunk == c)]):
                for ch in np.unique(chan[z & (chunk == c) & (base == b)]):
                    q = np.flatnonzero(z & (chunk == c) & (base == b) & (chan == ch)); k = names[b]; nv = len(q) * 4; at = dict(POSITION=G.acc(yup(P[q]).reshape(-1, 3).astype('<f4'), 'VEC3', mm=True), NORMAL=G.acc(np.repeat(yup(N[q]), 4, 0).astype('<f4'), 'VEC3'), TEXCOORD_0=G.acc(U[q].reshape(-1, 2).astype('<f4'), 'VEC2'), TEXCOORD_1=G.acc(np.round(np.clip(L[q].reshape(-1, 2), 0, 1) * 65535).astype('<u2'), 'VEC2', norm=True))
                    if k == 'lamp': at['COLOR_0'] = G.acc(np.repeat(np.clip(col[q], 0, 1), 4, 0).astype('<f4'), 'VEC3')
                    nm = f'z{n:02d}_c{c:02d}_{k}' + (f'_group{ch}' if ch else ''); kids.append(G.node(name=nm, mesh=G.mesh(nm, [dict(attributes=at, indices=G.index((np.arange(len(q))[:, None] * 4 + IDX), nv), material=M[k])]))); tris += len(q) * 2
        c = next(c for c in p.chairs if origin(n)[0] * C <= c['x'] < (origin(n)[0] + Z) * C and origin(n)[1] * C <= c['y'] < (origin(n)[1] + Z) * C); f = WORK / f'light_{n:02d}.npz'; li = np.load(f)['chair'][:, :3] if f.exists() else np.full((len(np.load(WORK / 'chair.npz')['P']), 3), .2); nm = f'z{n:02d}_armchair'; q = dict(name=nm, mesh=G.mesh(nm, chair_prims(G, M, li)), translation=[c['x'], c['z'], -c['y']], rotation=spin(c))
        if c['up']: q['scale'] = [1, -1, 1]
        kids.append(G.node(**q)); G.node(True, name=f'zone_{n:02d}', children=kids)
    print('triangles', tris); G.save(OUT / f'{NAME}.glb')
def solid_quads(p, n):
    """walls, floors and ceilings again, without their materials; and slopes over everything a foot can climb"""
    ox, oy = origin(n); pad = lambda a, v: np.pad(a, 1, constant_values=v); F, T, M, FL = pad(p.zf, 9.), pad(p.zc, -9.), pad(p.mat, 0), pad(p.flag, 0); q = np.s_[oy + 1:oy + Z + 1, ox + 1:ox + Z + 1]; f, c, fl = F[q], T[q], FL[q]; op = f < c; Q, R = [], []; X0, Y0 = ox * C, oy * C
    for kind, h in ((0, f), (1, c)):
        key = np.where(op, np.round(h * 1000).astype(np.int64) + 20000, 0)
        for x0, y0, x1, y1, k in min(rects(key), [(b0, a0, b1, a1, k) for a0, b0, a1, b1, k in rects(key.T.copy())], key=len): z = float(h[y0, x0]); a, b, d, e = X0 + x0 * C, Y0 + y0 * C, X0 + x1 * C, Y0 + y1 * C; w = [(a, b, z), (d, b, z), (d, e, z), (a, e, z)]; Q.append(w if kind == 0 else w[::-1])
    for d, (dx, dy) in enumerate(DIRS):
        S = np.s_[oy + 1 + dy:oy + Z + 1 + dy, ox + 1 + dx:ox + Z + 1 + dx]; f2, c2, m2, g2 = F[S], T[S], M[S], FL[S]; o2 = f2 < c2
        for on, z0, z1, rise in ((op & ~o2, f, c, 0), (op & o2 & (f2 > f + 1e-3), f, f2, 1), (op & o2 & (c2 < c - 1e-3), c2, c, 0)):
            ys, xs = np.nonzero(on)
            if not len(ys): continue
            a, b = (xs, ys) if d < 2 else (ys, xs); o = np.lexsort((b, a)); a, b, ys, xs = a[o], b[o], ys[o], xs[o]; lo, hi = z0[ys, xs], z1[ys, xs]; box = ((m2[ys, xs] >> 15) & 31) == BOX; cut = np.ones(len(a), bool); cut[1:] = (a[1:] != a[:-1]) | (b[1:] != b[:-1] + 1) | (np.abs(lo[1:] - lo[:-1]) > 1e-3) | (np.abs(hi[1:] - hi[:-1]) > 1e-3) | (box[1:] != box[:-1]); st = np.flatnonzero(cut)
            for i, j in zip(st, np.r_[st[1:], len(a)]):
                pl = (a[i] + (1 if d % 2 == 0 else 0)) * C; u0, u1 = b[i] * C, (b[j - 1] + 1) * C; s = -1. if d % 2 == 0 else 1.; at = (lambda t, u, z: (X0 + pl + s * t, Y0 + u, z)) if d < 2 else (lambda t, u, z: (X0 + u, Y0 + pl + s * t, z)); w = [at(0, u0, lo[i]), at(0, u1, lo[i]), at(0, u1, hi[i]), at(0, u0, hi[i])]; nrm = (s, 0, 0) if d < 2 else (0, s, 0); fix = lambda w, nn: w if np.dot(np.cross(np.subtract(w[1], w[0]), np.subtract(w[2], w[0])), nn) > 0 else w[::-1]; Q.append(fix(w, nrm)); h = hi[i] - lo[i]
                if rise and h < .42 and not box[i]: t = 2 * h; R.append(fix([at(t, u0, lo[i]), at(t, u1, lo[i]), at(0, u1, hi[i]), at(0, u0, hi[i])], (0, 0, 1.)))
    return np.array(Q), np.array(R).reshape(-1, 4, 3)
if do('solid'):
    G = Glb('one-hour-walk export.py'); p = Plan(); t = 0; mt = G.mat(name='collision', pbrMetallicRoughness=dict(baseColorFactor=[.4, .6, .4, 1], metallicFactor=0.))
    for n in range(1, 13):
        kids = []
        for nm, q in zip(('solid', 'slopes'), solid_quads(p, n)):
            if not len(q): continue
            v = yup(q).reshape(-1, 3).astype('<f4'); t += len(q) * 2; nm = f'z{n:02d}_{nm}-colonly'; kids.append(G.node(name=nm, mesh=G.mesh(nm, [dict(attributes=dict(POSITION=G.acc(v, 'VEC3', mm=True)), indices=G.index(np.arange(len(q))[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3]), len(v)), material=mt)])))
        G.node(True, name=f'zone_{n:02d}', children=kids)
    print('collision triangles', t); G.save(OUT / f'{NAME}_collision.glb')
if do('light'):
    (OUT / 'light').mkdir(exist_ok=True); rng = np.random.default_rng(1); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); PLAN = Plan()
    def spread(a, ok, k=6):
        """the colours at the rim of every piece go a few texels further out"""
        a, ok = a.copy(), ok.astype(np.float32)
        for _ in range(k):
            w = cv2.blur(ok, (3, 3)); b = cv2.blur(a * ok[..., None], (3, 3)); new = (ok == 0) & (w > 0); a[new] = b[new] / w[new][:, None]; ok[new] = 1
        return a
    half = lambda a, ok: (lambda w: cv2.resize(a * ok[..., None], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) / np.maximum(w, 1e-6)[..., None] * (w > 0)[..., None])(cv2.resize(ok.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    tame = lambda a, s: a * np.minimum(1, s / np.maximum(a.max(-1), 1e-6))[..., None]                   # the brightest spots keep their colour
    def png(f, a, s, best=9): v = srgb(np.clip(a / s, 0, 1)) * 255; cv2.imwrite(str(f), np.floor(v + rng.random(v.shape)).clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, best])
    only = [int(k) for k in A if k.isdigit()] or range(1, 13)
    for n in only:
        f = WORK / f'light_{n:02d}.npz'
        if not f.exists(): print('no light yet for', n); continue
        d = {k: v.astype(np.float32) if k in 'OQV' else v for k, v in np.load(f).items()}; ok = d['ok']; beside(n, PLAN, d); O_, Q, V = d['O'], d['Q'], d['V']; O = spread(O_, ok); s = float(np.percentile(O[ok > 0].max(1), 99.99)); O = tame(O, s); q = OUT / f'light/zone_{n:02d}'; png(f'{q}.png', O, s); ok2 = (cv2.resize(ok.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) > 0).astype(np.uint8);
        V = spread(half(half(V, ok), ok2), (cv2.resize(ok2.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) > 0).astype(np.uint8), 3); V = np.stack([V[..., 0], V[..., 2], -V[..., 1]], -1) / 127; cv2.imwrite(f'{q}_dir.png', np.round(V * 127 + 128).clip(0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); i = dict(light=f'light/zone_{n:02d}.png', direction=f'light/zone_{n:02d}_dir.png', scale=round(s, 5))
        if Q.max() > .01: Q = spread(half(Q, ok), ok2, 3); s2 = float(np.percentile(Q[ok2 > 0].max(1), 99.98)); png(f'{q}_groups.png', Q, s2); i.update(groups=f'light/zone_{n:02d}_groups.png', groups_scale=round(s2, 5))
        json.dump(i, open(WORK / f'sheet_{n:02d}.json', 'w')); print(n, i, [round((OUT / v).stat().st_size / 1e6, 1) for v in i.values() if isinstance(v, str)], flush=True)
if do('props'):
    G = Glb('one-hour-walk export.py'); M = materials(G, ['armchair', 'feet']); G.node(True, name='armchair', mesh=G.mesh('armchair', chair_prims(G, M))); G.save(OUT / 'props/armchair.glb')
if do('walk'):
    r = np.fromfile(SRC / 'data/route.bin', np.float32).reshape(-1, 6); J = json.load(open(SRC / 'data/route.json')); k = J['hz'] // 8; q = r[::k]; w = np.stack([q[:, 0], q[:, 2], -q[:, 1], q[:, 3] - np.pi / 2, q[:, 4]], 1).astype('<f4'); (OUT / 'film').mkdir(exist_ok=True); w.tofile(OUT / 'film/walk.bin'); json.dump(dict(file='walk.bin', format='float32 little endian', fields=['x', 'y', 'z', 'yaw', 'pitch'], hz=8, count=len(w), seconds=J['total'], places=[dict(place=v['zone'], from_=round(v['t0'], 2), to=round(v['t1'], 2)) for v in J['windows']]), open(OUT / 'film/walk.json', 'w'), indent=1); s = (OUT / 'film/walk.json').read_text().replace('from_', 'from'); (OUT / 'film/walk.json').write_text(s); print('walk', w.shape)
if do('plan'):
    p = Plan(); (OUT / 'plan').mkdir(exist_ok=True); o = p.zf < p.zc
    for k, h in (('floor', p.zf), ('ceiling', p.zc)): cv2.imwrite(str(OUT / f'plan/{k}.png'), np.where(o, np.round((h + 30) * 1000), 0).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 9])
if do('scene'):
    p = Plan(); w = np.fromfile(OUT / 'film/walk.bin', '<f4').reshape(-1, 5); J = json.load(open(SRC / 'data/route.json')); L = {f.stem[-2:].lstrip('0'): {k: v for k, v in json.load(open(f)).items() if k != 'exr'} for f in WORK.glob('sheet_*.json')}; gn = json.load(open(SRC / 'data/gain.json')); gv = np.array(gn['v']); r = lambda v, k=3: [round(float(x), k) + 0. for x in v]; info = {i['place']: i for i in json.load(open(WORK / 'info.json'))}
    FOG = {1: (.0022, (.20, .15, .066)), 2: (.0030, (.17, .14, .07)), 3: (.0040, (.22, .165, .075)), 4: (.0040, (.045, .034, .016)), 5: (.0045, (.13, .125, .075)), 6: (.0030, (.18, .135, .06)), 7: (.0050, (.022, .0165, .008)), 8: (.0022, (.21, .20, .165)), 9: (.0038, (.17, .125, .055)), 10: (.0022, (.15, .11, .05)), 11: (.0060, (.12, .115, .072)), 12: (.0022, (.20, .15, .066))}
    KEY = {1: (.205, 5.), 2: (.186, 5.), 3: (.201, 5.), 4: (.094, 3.4), 5: (.159, 5.), 6: (.174, 5.), 7: (.075, 4.6), 8: (.248, 5.), 9: (.188, 5.), 10: (.188, 5.), 11: (.155, 5.), 12: (.205, 5.)}
    floor = lambda x, z: float(p.zf[int(-z / C), int(x / C)]); places = []
    for n in range(1, 13):
        i, j = RING[n - 1]; t0, t1 = next((v['t0'], v['t1']) for v in J['windows'] if v['zone'] == n); q = w[int((t0 + 5) * 8)]; c = next(c for c in p.chairs if i * 110 <= c['x'] < i * 110 + 110 and j * 110 <= c['y'] < j * 110 + 110); a = np.s_[j * Z:j * Z + Z, i * Z:i * Z + Z]; o = p.zf[a] < p.zc[a]; wet = p.wat[a][o]; wet = wet[wet > -50]
        d = dict(place=n, name=NAMES[n - 1], node=f'zone_{n:02d}', min=r((i * 110, p.zf[a][o].min(), -(j * 110 + 110))), max=r((i * 110 + 110, p.zc[a][o].max(), -j * 110)), spawn=r((q[0], floor(q[0], q[2]), q[2])), look=round(float((q[3] + np.pi) % (2 * np.pi) - np.pi), 4), exposure=round(float(2 ** np.median(gv[int(t0 * gn['hz']):int(t1 * gn['hz'])])), 3), meter=dict(key=KEY[n][0], max=KEY[n][1]), fog=dict(color=list(FOG[n][1]), density=FOG[n][0]), chair=dict(pos=r((c['x'], c['z'], -c['y'])), turn=c['dr'] * 90, on_ceiling=bool(c['up'])), **L.get(str(n), {}))
        if len(wet): d['water'] = round(float(np.median(wet)), 3)
        places.append(d)
    c = p.chairs[0]; places[0].update(spawn=r((c['x'], 0, -(c['y'] - 2.6))), look=0.)
    lamps = [r((l['x'], l['z'], -l['y'], 2 * l['hx'], 2 * l['hy'], *l['c'])) + [next(n for n, (i, j) in enumerate(RING, 1) if i * 110 <= l['x'] < i * 110 + 110 and j * 110 <= l['y'] < j * 110 + 110), l['ch'], 1 if l['up'] else -1] for l in p.lamps.values()]
    S = dict(title='The One Hour Walk', walker='one-hour-walk', files=dict(map=f'{NAME}.glb', collision=f'{NAME}_collision.glb'), units='metres', up='Y (glTF)', note='Twelve places of 110 x 110 m in a ring, joined by passages with two turns. Plan x, y, z -> glTF x, z, -y. One cell of the plan is 0.2 m.', size=dict(width=440, depth=330, cell=C), spawn=places[0]['spawn'], look=places[0]['look'], places=places, ring=list(range(1, 13)), lamp_groups=dict(note='Lamps that fail together. The light of a group is one colour channel (r, g, b) of the groups sheet of its place, as brightness; the lamps carry the number at the end of their node name.', channels={str(k): 'rgb'[v - 1] for k, v in GROUP.items() if v}, tint=[1.16, .99, .60]), walk='film/walk.json', plan=dict(floor='plan/floor.png', ceiling='plan/ceiling.png', cell=C, note='16 bit grey. Row 0 is z = 0 and rows go to negative z, columns go to positive x. Value / 1000 - 30 is the height in metres, 0 is solid wall.'), views={}, lamps=dict(fields=['x', 'y', 'z', 'width', 'depth', 'red', 'green', 'blue', 'place', 'group', 'faces'], note='red, green, blue: radiance in the unit of the light sheets, in which 1 is the brightness of a lit white surface. faces: -1 down, 1 up', list=lamps))
    f = HERE / 'views.json'; V = json.load(open(f)) if f.exists() else {}
    for k, v in V.items():
        if 't' in v: q = w[min(int(v['t'] * 8), len(w) - 1)]; S['views'][k] = dict(pos=r(q[:3]), yaw=round(float(q[3]), 4), pitch=round(float(q[4]), 4), fov=v.get('fov', 60))
        else: S['views'][k] = v
    s = json.dumps(S, indent=1); import re; s = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m[1]) + ']', s); (OUT / 'scene.json').write_text(s); print('scene.json', len(s) >> 10, 'KB', [(q['place'], q['exposure'], q['spawn'], q['look']) for q in places])
