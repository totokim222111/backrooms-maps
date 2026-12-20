"""python game/export.py [textures] [map] [far]    the place as glTF files for games, Y up -> game/out      (first: python game/reduce.py)
shelf.glb      the inside of the refrigerator, every carton and fruit its own node
kitchen.glb    the kitchen, the hall, the refrigerator from outside, its door (turns about its own origin)
far/           refrigerators to put into the ice lattice, three distances, and the strut of ice between them"""
import json, pathlib, struct, sys, numpy as np, cv2
RT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(RT), str(RT / 'game')]; DST = RT / 'game/out'; [(DST / d).mkdir(parents=True, exist_ok=True) for d in ('textures', 'light', 'far')]
import mats; from kit import MATS; from dim import HINGE, BULB, HOLE, RS, DISC; from reduce import packed; W = RT / 'web/pack'
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); LAY = mats.LAYERS; S_ = 2048; OUTN = 1024; J_, V_, _ = None, None, None
def textures():
    """base colour, occlusion-roughness, relief and height of the thirteen surfaces; the printed cartons; the lettuce; the galaxy in the pot"""
    c, r = (np.memmap(W / f'{k}.bin', np.uint8, 'r').reshape(len(LAY), S_, S_, 4) for k in ('color', 'normal')); T = DST / 'textures'; J = lambda n, a, q=88: cv2.imwrite(str(T / n), a, [cv2.IMWRITE_JPEG_QUALITY, q]); sm = lambda a: cv2.resize(a, (OUTN, OUTN), interpolation=cv2.INTER_AREA)
    for i, n in enumerate(LAY):
        a, b = sm(np.array(c[i])), sm(np.array(r[i])); J(f'{n}_color.jpg', a[..., 2::-1]); xy = b[..., :2] / 127.5 - 1; z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), .05, 1)); J(f'{n}_normal.jpg', np.round((np.dstack([z, xy[..., 1], xy[..., 0]]) * .5 + .5) * 255).astype(np.uint8), 90); J(f'{n}_orm.jpg', np.dstack([np.full_like(a[..., 3], 255), a[..., 3], b[..., 3]])); J(f'{n}_height.jpg', b[..., 2])
    for p in json.load(open(W / 'pack.json'))['prints']: (T / f'{p}.jpg').write_bytes((W / f'{p}.jpg').read_bytes())
    a = cv2.imread(str(W / 'prop_lettuce.png'), cv2.IMREAD_UNCHANGED); J('lettuce_color.jpg', cv2.resize(a[..., :3], (2048, 2048), interpolation=cv2.INTER_AREA), 90); f = cv2.imread(str(W / 'feather.png'), cv2.IMREAD_UNCHANGED); cv2.imwrite(str(T / 'frost_feather.png'), f, [cv2.IMWRITE_PNG_COMPRESSION, 9]); galaxy(T / 'galaxy.jpg'); print('textures', len(list(T.iterdir())), round(sum(f.stat().st_size for f in T.iterdir()) / 1e6, 1), 'MB')
def galaxy(to, n=1024):
    fr = lambda x: x - np.floor(x)
    def hs(x, y, z): p = fr(np.stack([x * .1031, y * .1030, z * .0973])); p = p + (p * (p[[1, 0, 2]] + 33.33)).sum(0); return fr((p[0] + p[1]) * p[2])
    def vn(x, y, z):
        i = [np.floor(v) for v in (x, y, z)]; f = [v - k for v, k in zip((x, y, z), i)]; f = [v * v * (3 - 2 * v) for v in f]; o = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): o = o + hs(i[0] + a, i[1] + b, i[2] + c) * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
        return o
    f3 = lambda x, y, z: vn(x, y, z) * .55 + vn(x * 2.3 + 7, y * 2.3 + 7, z * 2.3 + 7) * .3 + vn(x * 5.1 + 3, y * 5.1 + 3, z * 5.1 + 3) * .15; g = (np.arange(n) + .5) / n * 36 - 18; X, Y = np.meshgrid(g, -g); r = np.hypot(X, Y); w = np.arctan2(Y, X) + 5.2 * np.log(r + 1.4); Z = np.zeros_like(X); no = f3(X * .88 + 3, Y * .88 + 3, Z + 3); m = vn(np.cos(w) * 2, np.sin(w) * 2, r * .7); k = np.clip((17 - r) / 14, 0, 1); arm = (.5 + .5 * np.cos(2 * w + 1.7 * (no - .5))) ** 2.4 * k * k * (3 - 2 * k) * (.35 + 2.2 * no * m); core = np.exp(-r * r / 5.5); st = 0
    for i in range(3): z = 3. + 4 * i; a, b = np.floor(X * z), np.floor(Y * z); st = st + np.clip((.13 - np.hypot(X * z - a - .2 - .6 * hs(a, b, Z + i + 5), Y * z - b - .2 - .6 * hs(a + 71.7, b + 71.7, Z + i + 8.1))) / .13, 0, 1) * hs(a, b, Z + 8) ** 14 * (1 + 5 * arm)
    e = np.array([.5, .62, 1]) * (arm * .55)[..., None] + np.array([1, .72, .42]) * (core * 2.2 + arm * core)[..., None] + np.array([1, .45, .55]) * (arm ** 3 * no * .7)[..., None] + np.array([.9, .95, 1]) * (st * 3)[..., None]; cv2.imwrite(str(to), (np.clip(1 - np.exp(-e * 1.3), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1], [1, 90])
class Gltf:
    def __init__(s, name): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='The Cold Shelf', copyright='CC BY 4.0, totokim222111, github.com/totokim222111/backrooms-maps'), scene=0, scenes=[dict(name=name, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=[], textures=[]); s.mat, s.tex, s.ext = {}, {}, set(); s.tri = s.ver = 0
    def view(s, d, target=None): s.b += b'\0' * (-len(s.b) % 4); v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); v.update(dict(target=target) if target else {}); s.b += d; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, t, idx=False, norm=False):
        ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[a.dtype.name]; q = dict(bufferView=s.view(a.tobytes(), 34963 if idx else 34962), componentType=ct, count=len(a), type=t); q.update(dict(normalized=True) if norm else {})
        if t == 'VEC3' and ct == 5126: q['min'], q['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def texture(s, f):
        if f not in s.tex: p = DST / 'textures' / f; s.j['images'].append(dict(name=p.stem, mimeType='image/png' if f.endswith('png') else 'image/jpeg', bufferView=s.view(p.read_bytes()))); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1, name=p.stem)); s.tex[f] = len(s.j['textures']) - 1
        return dict(index=s.tex[f])
    def material(s, k, look):
        if k in s.mat: return s.mat[k]
        pbr = dict(baseColorFactor=[1., 1, 1, 1], metallicFactor=0., roughnessFactor=.5); M = dict(name=k, pbrMetallicRoughness=pbr, extras=dict(look=look)); glow = lambda c, e: (M.update(emissiveFactor=list(c), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=e))), s.ext.add('KHR_materials_emissive_strength'))
        if look == 'std':
            lay, tile, col, ro, me, bump = mats.T[k]; M['extras'].update(layer=lay, tile=tile, color=list(col), bump=bump, **({} if ro is None else dict(roughness=ro))); pbr.update(baseColorFactor=[*(min(1., c) for c in col), 1.], metallicFactor=float(me), roughnessFactor=1. if ro is None else float(min(1, ro * 1.1)), baseColorTexture=s.texture(lay + '_color.jpg')); M['normalTexture'] = dict(**s.texture(lay + '_normal.jpg'), scale=float(min(bump, 1.5)))
            if ro is None: pbr['metallicRoughnessTexture'] = s.texture(lay + '_orm.jpg'); M['occlusionTexture'] = s.texture(lay + '_orm.jpg')
        elif look.startswith(('carton_', 'label_')): pbr.update(baseColorTexture=s.texture(look + '.jpg'), roughnessFactor=.32 if look[0] == 'c' else .5)
        elif look == 'prop_lettuce': pbr.update(baseColorTexture=s.texture('lettuce_color.jpg'), roughnessFactor=.6); M['doubleSided'] = True
        elif look.startswith('prop_'): pbr.update(baseColorFactor=dict(tomatoes=[.68, .31, .19, 1], pickle=[1, 1, 1, 1], cheese=[1, 1, 1, 1]).get(look[5:], [1, 1, 1, 1]), roughnessFactor=.25)
        elif look == 'feather': pbr.update(baseColorTexture=s.texture('frost_feather.png'), roughnessFactor=.4); M.update(alphaMode='MASK', alphaCutoff=.4, doubleSided=True)
        elif look == 'floor': pbr.update(baseColorFactor=[.80, .90, .88, .34], roughnessFactor=.08); M.update(alphaMode='BLEND', doubleSided=True)
        elif look in ('drop', 'jar'): pbr.update(baseColorFactor=[.85, .93, .95, .20], roughnessFactor=.04); M.update(alphaMode='BLEND')
        elif look == 'bulb': pbr.update(baseColorFactor=[1., .97, .9, 1]); glow((1., .93, .80), 30.)
        elif look == 'galaxy': pbr.update(baseColorFactor=[.05, .04, .05, 1], roughnessFactor=.08); M['emissiveTexture'] = s.texture('galaxy.jpg'); glow((1., 1, 1), 1.6)
        elif look == 'room': pbr.update(baseColorFactor=[.03, .03, .035, 1], roughnessFactor=.12); glow((1., .70, .36), 3.) if k.endswith('_lit') else glow((1., .72, .40), 9.) if k.endswith('lamp') else None
        elif look == 'glow': pbr.update(baseColorFactor=[.02, .02, .02, 1]); glow((1., .86, .66), 8.) if k == 'hall_lamp' else glow((.10, .13, .20), 1.)
        s.j['materials'].append(M); s.mat[k] = len(s.j['materials']) - 1; return s.mat[k]
    def node(s, name, up=None, **k): s.j['nodes'].append(dict(name=name, **k)); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if up is None else s.j['nodes'][up].setdefault('children', [])).append(i); return i
    def prim(s, v, F, mat, look, o, ng):
        """one material.  v: arrays, F: triangles, o: origin, ng: light groups"""
        P = v['P']; U = v['U']; a = None
        if look == 'std':                                                               # no pictures laid out: from three sides, each triangle from the side it faces
            t = mats.T[mat][1]; fn = np.abs(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); ax = fn.argmax(1); f, a = F.ravel(), np.repeat(ax, 3)
        else: f = F.ravel(); a = np.zeros(len(f), int)
        key = f.astype(np.int64) * 3 + a; u, i = np.unique(key, return_inverse=True); i = i.reshape(-1); f, a = u // 3, u % 3; p = P[f]; N = v['N'][f] @ C3.T; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        if look == 'std': q = p / t; uv = np.where((a == 0)[:, None], q[:, [1, 2]], np.where((a == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); uv = np.c_[uv[:, 0], -uv[:, 1]]
        elif look == 'galaxy': uv = np.c_[(p[:, 0] + 9) / 36 + .5, .5 - (p[:, 1] - 47) / 36]
        else: uv = U[f].copy(); uv[:, 1] = uv[:, 1] if look in ('prop_lettuce', 'room') else 1 - uv[:, 1]
        C = v['C'][f]; at = dict(POSITION=s.acc(((p - o) @ C3.T).astype(np.float32), 'VEC3'), NORMAL=s.acc(N.astype(np.float32), 'VEC3'), TEXCOORD_0=s.acc(uv.astype(np.float32), 'VEC2'))
        if look not in ('floor', 'drop', 'jar', 'bulb', 'room', 'glow', 'galaxy', 'feather') : at['COLOR_0'] = s.acc(np.c_[C[:, :3], np.full(len(C), 255, np.uint8)].astype(np.uint8), 'VEC4', norm=True)
        else: at['_TINT'] = s.acc(np.c_[C[:, :3], np.full(len(C), 255, np.uint8)].astype(np.uint8), 'VEC4', norm=True)
        at['_DETAIL'] = s.acc(np.c_[C[:, 3], v['M'][f], np.zeros((len(C), 2), np.uint8)].astype(np.uint8), 'VEC4')
        for g in range(ng): l = v['L'][f, g]; m = l.max(1); e = np.clip(np.ceil(np.log2(np.maximum(m, 1e-9))), -120, 120); at[f'_LIGHT{g}'] = s.acc(np.c_[np.clip(np.round(l / (2. ** e)[:, None] * 255), 0, 255), np.where(m < 1e-9, 0, e + 128)].astype(np.uint8), 'VEC4')
        s.tri += len(i) // 3; s.ver += len(u); return dict(attributes=at, indices=s.acc(i.astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True), material=s.material(mat, look))
    def mesh(s, name, pr, **ex): s.j['meshes'].append(dict(name=name, primitives=pr, **(dict(extras=ex) if ex else {}))); return len(s.j['meshes']) - 1
    def write(s, f):
        s.b += b'\0' * (-len(s.b) % 4); s.j['buffers'][0] = dict(byteLength=len(s.b)); s.j.update(dict(extensionsUsed=sorted(s.ext)) if s.ext else {}); [s.j.pop(k) for k in ('images', 'textures', 'samplers', 'materials', 'extensions') if k in s.j and not s.j[k]]
        j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); print(f'{f.name:18} {f.stat().st_size / 1e6:6.1f} MB  nodes {len(s.j["nodes"])} materials {len(s.j.get("materials", []))} points {s.ver} triangles {s.tri}')
NAMES = list(MATS); TITLE = dict(tunnel='walls', shelf='glass_shelf', rack='wire_rack', trims='trims', dew='water_drops', hoar='frost_feathers', prop_lettuce='lettuce', prop_tomatoes='tomatoes', prop_cheese='cheese', prop_pickle='pickle', pot='pot_with_galaxy', halllamps='hall_lamps', hallpendant='hall_pendant', night='night_window', fridge='refrigerator', shell='egg_shell', jar_jam2='jar_jam_2', milkbottle='milk_bottle', spill='spilt_milk')
MOVES = ('carton', 'eggs', 'berries', 'prop_', 'jar', 'butter', 'pot', 'milk', 'shell', 'yolk', 'plates', 'cans')
def parts(o, F, V):
    """an object's triangles by material"""
    m = V['M'][F[:, 0]]; k = o['look']
    if k == 'std': return [(NAMES[i], 'std', F[m == i]) for i in np.unique(m)]
    if k == 'room': a = V['C'][F[:, 0], 3]; c = [('window_lamp', m == 0), ('window_lit', (m != 0) & (a > 40)), ('window_dark', (m != 0) & (a <= 40))]; return [(n, k, F[w]) for n, w in c if w.any()]
    if k == 'glow': return [('night_sky' if o['name'] == 'night' else 'hall_lamp', k, F)]
    return [({'floor': 'shelf_glass', 'drop': 'water', 'jar': 'jar_glass', 'feather': 'frost_feather', 'bulb': 'bulb'}.get(k, k.replace('prop_', '')), k, F)]
def world():
    J, V, _ = packed(); rg = json.load(open(RT / 'game/work/o.json')); I = np.fromfile(RT / 'game/work/o.bin', '<u4'); G = dict(shelf=Gltf('shelf'), kitchen=Gltf('kitchen')); seen = {}
    fr = frame(); done = set()
    for o in J['objects']:
        if o['name'] in done: continue
        done.add(o['name']); g = G['shelf' if o['zone'] == 'in' else 'kitchen']; all_ = [(q, I[a:a + n].reshape(-1, 3)) for q, (a, n) in zip(J['objects'], rg) if q['name'] == o['name']]; name = TITLE.get(o['name'], o['name'].replace('carton', 'carton_')); lo, hi = np.min([q['lo'] for q, _ in all_], 0), np.max([q['hi'] for q, _ in all_], 0); org = np.array([*HINGE, 0.]) if o['name'] == 'door' else np.array([*(lo + hi)[:2] / 2, lo[2]]).round(3) if o['name'].startswith(MOVES) else np.zeros(3)
        pr = [g.prim(V, F, n, k, org, 4 if o['zone'] == 'in' else 3) for q, f in all_ for n, k, F in parts(q, f, V)]; pr += [g.prim(fr, fr['F'], 'enamel', 'std', org, 3)] if o['name'] == 'fridge' else []; g.node(name, mesh=g.mesh(name, pr), translation=(C3 @ org).round(4).tolist(), extras=dict(film=o['name']))
    k = G['shelf']; k.ext.add('KHR_lights_punctual'); k.j['extensions'] = dict(KHR_lights_punctual=dict(lights=[dict(name='bulb', type='point', color=[1., .93, .80], intensity=3000.)])); k.node('bulb_light', translation=(C3 @ BULB).tolist(), extensions=dict(KHR_lights_punctual=dict(light=0))); k.node('black_hole', translation=(C3 @ HOLE).tolist(), extras=dict(radius=RS, disc=[float(x) for x in DISC], axis=(C3 @ (np.array([.10, -.10, 1]) / np.linalg.norm([.10, -.10, 1]))).round(4).tolist()))
    for n, g in G.items(): g.write(DST / f'{n}.glb')
def ex():
    J = json.load(open(W / 'ex.json')); n = J['nv']; b = np.fromfile(W / 'ex_v.bin', np.uint8); at = lambda t, o, k: np.frombuffer(b[o * n:o * n + n * k * np.dtype(t).itemsize].tobytes(), t).reshape(n, k); q = at('<i2', 12, 2) / 32767.; N = np.c_[q, 1 - np.abs(q).sum(1)]; w = N[:, 2] < 0; N[w, :2] = (1 - np.abs(N[w, 1::-1])) * np.where(N[w, :2] >= 0, 1, -1); N /= np.linalg.norm(N, axis=1)[:, None]
    return J, dict(P=at('<f4', 0, 3), N=N, U=at('<f4', 16, 2), C=at('u1', 24, 4), M=at('u1', 28, 4)[:, 0], L=np.zeros((n, 4, 3))), np.fromfile(W / 'ex_i.bin', '<u4')
def frame():
    """the clean lip round the opening"""
    J, V, I = ex(); o = next(o for o in J['objects'] if o['name'] == 'frame'); a = {k: v[o['v'][0]:sum(o['v'])] for k, v in V.items()}; a['F'] = I[o['i'][0]:sum(o['i'])].reshape(-1, 3).astype(np.int64) - o['v'][0]; from scipy.spatial import cKDTree; K, D, _ = packed(); f = next(q for q in K['objects'] if q['name'] == 'fridge'); s = slice(f['v'][0], sum(f['v'])); a['L'] = D['L'][s][cKDTree(D['P'][s]).query(a['P'], k=6)[1]].mean(1); return a
def far():
    J, V, I = ex(); T = DST / 'textures'; (T / 'labels_far.jpg').write_bytes((W / 'atlas.jpg').read_bytes())
    for n, t in dict(cell0='refrigerator_near', cell1='refrigerator_mid', cell2='refrigerator_far', bond='ice_strut').items():
        o = next(q for q in J['objects'] if q['name'] == n); F = I[o['i'][0]:sum(o['i'])].reshape(-1, 3).astype(np.int64); g = Gltf(t); pr = []; m = V['M'][F[:, 0]]
        for i in np.unique(m):
            if i == 39: g.s_ = None; mt = g.prim(V, F[m == i], 'labels_far', 'atlas', np.zeros(3), 0); g.j['materials'][mt['material']]['pbrMetallicRoughness']['baseColorTexture'] = g.texture('labels_far.jpg'); pr.append(mt)
            else: pr.append(g.prim(V, F[m == i], NAMES[i], 'std', np.zeros(3), 0))
        g.node(t, mesh=g.mesh(t, pr)); g.write(DST / f'far/{t}.glb')
    s = np.fromfile(W / 'sites.bin', '<f4').reshape(-1, 4); q = s.copy(); q[:, :3] = s[:, :3] @ C3.T; q.astype('<f4').tofile(DST / 'far/sites.bin'); (DST / 'far/crystal_relief.bin').write_bytes((W / 'relief.bin').read_bytes()); print('sites', len(s))
if __name__ == '__main__':
    A = sys.argv[1:] or ['textures', 'map', 'far']
    if 'textures' in A: textures()
    if 'map' in A: world()
    if 'far' in A: far()
