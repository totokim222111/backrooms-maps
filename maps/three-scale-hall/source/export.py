"""python export.py <room>    a packed piece of the film -> rooms/<room>/<room>.glb, air.bin, room.json   (Y up, metres, the way in ends at the origin)
steps: which triangles belong together, fewer triangles, pictures, light. film axes x, y, z up -> glTF x, z, -y"""
import json, re, struct, subprocess, sys, time, numpy as np; from packs import *; from rooms import ROOMS, ERR, SHARE
OUT = MAP; C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); TL = 7.8; LAY = MATERIALS['layers']
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def rz(deg): a = np.radians(deg); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
FLAT = tuple(SHARE)
HARD = ('ply', 'wood', 'doorwood', 'paint', 'plaster', 'concrete', 'enamel', 'ceiling', 'black', 'sand', 'gilt', 'book', 'wallpaper', 'carpet')
ATLAS = {'wallpaper': 'walls', 'carpet': 'floor', 'moss': 'floor', 'sand': 'floor', 'ceiling': 'ceiling'}      # with flag 5 these are parts of a storey: one picture each, baked by atlas.py
LAMPS = {'lamp': ((1., .66, .32), 10.), 'bulbglass': ((1., .54, .20), 2.4), 'tube': ((1., .95, .80), 5.)}
def table(J):
    """colour of a material = picture x factor. the pictures are stored with the strongest colour of all the materials that use them, so every factor is 1 or less"""
    K = {}
    for m in J['mats']: K[m['layer']] = np.maximum(K.get(m['layer'], np.zeros(3)), m['col'])
    G = MATERIALS['gain']; return K, [np.array(m['col']) / K[m['layer']] * G.get(LAY[m['layer']], 1.) for m in J['mats']]
def seedshift(sd, i):
    """the same material does not start at the same place on every board"""
    f = lambda a, k: (np.sin(a * 12.9898 + k * 78.233 + i * 37.719) * 43758.5453) % 1.; return np.stack([f(sd, 1.), f(sd, 2.), f(sd, 3.)], 1) * 5
class Room:
    def __init__(s, name):
        D = s.D = ROOMS[name]; s.name = name; p = s.p = Pack(D['piece'], D.get('src', SHOOT)); J = s.J = p.J; x, y, z, yaw = J['throats'][0]; s.entry = np.array([x, y, z - TL]); s.R0 = rz(yaw); s.yaw0 = yaw
        ex = D.get('exit') or J['throats'][1]; s.exit = [*s.at(np.array([ex[:3]]))[0].tolist(), (yaw - ex[3] + 180) % 360 - 180 or 0.]; s.K, s.fac = table(J); s.X = json.load(open(p.dir / 'web/pack' / D['piece'] / 'pack.json'))['meta']
        s.objs = [o for o in J['objects'] if o['zone'] not in ('thin', 'thout', 'own') and D.get('objects', lambda n: True)(o['name'])]; s.window = {}; s.more = []; s.put = []; s.anim = {}; s.water = None
        if D.get('how'): import stage; s.objs = stage.HOW[D['how']](s); s.exit = [*s.at(np.array([J['throats'][1][:3]]))[0].tolist(), s.exit[3]]
        s.loose = {d['of'] for d in s.put}; assert not s.loose or not s.entry.any()
    def at(s, P): return (np.asarray(P, float) - s.entry) @ s.R0.T
    def load(s):
        """points in the frame of the room, one long list"""
        p = s.p; P, N, U, Cc, M, L, F, G = [], [], [], [], [], [], [], []; o0 = 0; Nn, Ll = p.N, p.L; i0 = 0
        for o in s.objs:
            m = np.eye(4) if o['m'] is None else np.array(o['m']).reshape(4, 4).T; size = o['size']; q = o.get('mesh')
            if q is None: a, n = o['v']; q = dict(P=p.P[a:a + n], N=Nn[a:a + n], U=p.U[a:a + n], C=p.C[a:a + n], M=p.M[a:a + n], L=Ll[a:a + n], F=p.F[o['i'][0] // 3:sum(o['i']) // 3].astype(np.int64) - a)
            n = len(q['P']); w = q['P'].astype(float); f = q['F']; P.append(s.at(w @ m[:3, :3].T + m[:3, 3])); N.append(unit(unit(q['N'] @ m[:3, :3].T) @ s.R0.T)); U.append(q['U']); Cc.append(q['C']); M.append(q['M']); L.append(q['L']); s_ = 2. ** (q['M'][:, 1] / 16. - 4); s.local = getattr(s, 'local', []); s.local.append(np.c_[w, s_, np.full(n, size), q['N']])
            if o['mirror']: f = f[:, ::-1]
            mt, fl = q['M'][f[:, 0], 0], q['M'][f[:, 0], 3]; key = mt.astype(int) * 4 + ((fl == 5) & np.isin(mt, [MID[k] for k in ATLAS]) | (fl == 1) & (mt == MID['china'])) + 2 * ((fl == 9) & (mt == MID['wallpaper']))
            for k in np.unique(key): t = f[key == k]; g = MATS[k // 4]; G.append(dict(o=o, mat=g, atlas=k % 4 == 1 and g != 'china', bare=k % 4 == 1 and g == 'china', night=k % 4 == 2, view=g == 'tube' and o['name'] == 'evening', look=o['look'], n=len(t))); F.append(t + o0)
            o0 += n
        s.P, s.N, s.U, s.C, s.M, s.L, s.loc = (np.concatenate(v) for v in (P, N, U, Cc, M, L, s.local)); s.G = G; s.F = F
    def reduce(s):
        """fewer triangles until the shape is off by err, a length that grows with the scale of a thing. a changed normal, colour, light or picture counts like a length too"""
        w = WORK / s.name; w.mkdir(parents=True, exist_ok=True); lg = np.log2(s.L @ [.3, .59, .11] + .004); at = 0; J = []
        A = np.c_[s.N, s.C[:, :3] / 255., lg, s.C[:, 3] / 255., s.U].astype(np.float32); s.P.astype('<f4').tofile(w / 'p.bin'); A.tofile(w / 'a.bin'); np.concatenate(s.F).astype('<u4').tofile(w / 'i.bin'); T = s.loc[:, 3] * s.loc[:, 4]
        for g, f in zip(s.G, s.F):
            k = g['look'] if g['look'] in ('glass', 'lamp', 'sheet') else g['mat']; t = float(np.median(T[f[:, 0]])) ** .85; far = s.D.get('far', {}).get(g['o']['name'], 1.); t *= far
            if g['view']: J.append(dict(i=[at, f.size], keep=1., err=0., w=[0.] * 10)); at += f.size; continue
            e = ERR.get(k, .004) * s.D.get('coarse', 1.) * s.D.get('coarser', {}).get(k, 1.) * s.D.get('coarser', {}).get(g['o']['name'], 1.) * (s.D.get('loose', 1.) if g['o']['name'] in s.loose else 1.) * t; n, li, uv = (0., 0., .05) if g['look'] in ('lamp', 'glass') else (8. if k == 'gilt' and s.window else 1.3, 6., .5 if g['mat'] in ('book', 'map', 'leaf', 'pages') else .15 if g['mat'] == 'china' else 0.)
            if n and s.D.get('share', {}).get(k, SHARE.get(k)) and g['o']['name'] not in s.D.get('hold', {}) and g['o']['name'] not in s.loose:      # large and even: what has to survive is the light on it, so a share of the triangles is kept, those where the light changes
                J.append(dict(i=[at, f.size], keep=min(.9, s.D.get('share', {}).get(k, SHARE[k]) / far), err=e * 40, raw=1, w=[.22] * 3 + [.12] * 3 + [1 / 7, .30, 0, 0])); at += f.size; continue
            J.append(dict(i=[at, f.size], keep=.004, err=e, w=[e * n] * 3 + [e * 5] * 3 + [e * li, e * (12. if g['mat'] in ('paint', 'wood', 'doorwood', 'enamel') else 1.)] + [t * .03 * uv] * 2)); at += f.size
        json.dump(dict(na=10, groups=J), open(w / 'in.json', 'w')); subprocess.run(['node', str(TOOLS / 'reduce.mjs'), str(w)], check=True); I = np.fromfile(w / 'o.bin', '<u4').astype(np.int64)
        s.full = sum(map(len, s.F)); s.F = [I[a:a + n].reshape(-1, 3) for a, n, _ in json.load(open(w / 'o.json'))]
        if s.D.get('how'): s.F = [f[np.linalg.norm(np.cross(s.P[f[:, 1]] - s.P[f[:, 0]], s.P[f[:, 2]] - s.P[f[:, 0]]), axis=1) > 1e-9] for f in s.F]
        T = {}
        for g, f, j in zip(s.G, s.F, J): q = T.setdefault(g['mat'] + ('*' if g['atlas'] else ''), [0, 0]); q[0] += j['i'][1] // 3; q[1] += len(f)
        print('  '.join(f'{k} {a}>{b}' for k, (a, b) in sorted(T.items(), key=lambda q: -q[1][1])))
class Gltf:
    def __init__(s, name): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='Three-Scale Hall', copyright='CC BY 4.0, totokim222111, github.com/totokim222111/backrooms-maps'), scene=0, scenes=[dict(name=name, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=[], textures=[]); s.mat, s.tex, s.ext = {}, {}, set(); s.tri = s.ver = 0
    def acc(s, a, t, idx=False, norm=False, plain=False):
        s.b += b'\0' * (-len(s.b) % 4); d = a.tobytes(); s.j['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(d), **({} if plain else dict(target=34963 if idx else 34962)))); s.b += d; ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[a.dtype.name]; q = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=ct, count=len(a), type=t); q.update(dict(normalized=True) if norm else {})
        if t == 'SCALAR' and ct == 5126: q['min'], q['max'] = [float(a.min())], [float(a.max())]
        if t == 'VEC3' and ct == 5126: q['min'], q['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def texture(s, uri):
        if uri not in s.tex: s.j['images'].append(dict(uri=uri)); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1)); s.tex[uri] = len(s.j['textures']) - 1
        return dict(index=s.tex[uri])
    def material(s, name, make):
        if name not in s.mat: s.j['materials'].append(dict(name=name, **make())); s.mat[name] = len(s.j['materials']) - 1
        return s.mat[name]
    def node(s, name, up=None, **k): s.j['nodes'].append(dict(name=name, **k)); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if up is None else s.j['nodes'][up].setdefault('children', [])).append(i); return i
    def mesh(s, name, pr, **ex): s.j['meshes'].append(dict(name=name, primitives=pr, **(dict(extras=ex) if ex else {}))); return len(s.j['meshes']) - 1
    def write(s, f):
        s.b += b'\0' * (-len(s.b) % 4); s.j['buffers'][0] = dict(byteLength=len(s.b)); s.j.update(dict(extensionsUsed=sorted(s.ext)) if s.ext else {}); [s.j.pop(k) for k in ('images', 'textures', 'samplers', 'materials') if k in s.j and not s.j[k]]
        j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); print(f'{f.name:26} {f.stat().st_size / 1e6:6.1f} MB  nodes {len(s.j["nodes"])} primitives {sum(len(m["primitives"]) for m in s.j["meshes"])} materials {len(s.j.get("materials", []))} points {s.ver} triangles {s.tri}')
TEX = '../../textures/'
def surface(g, J, fac, name, look, tex=TEX, storey=None, bare=False, night=False, view=False, old=False):
    """a material of the glTF file. unlit: the colours of the points hold the baked light, so the room looks right in any program at once"""
    m = J['mats'][MID[name]]; lay = LAY[m['layer']]; ro = m['rough']
    def make():
        if view: g.ext.add('KHR_materials_unlit'); return dict(pbrMetallicRoughness=dict(baseColorFactor=[1., 1, 1, 1], baseColorTexture=g.texture(tex + 'dusk.jpg'), metallicFactor=0., roughnessFactor=1.), extensions=dict(KHR_materials_unlit={}), doubleSided=True, extras=dict(look=look, surface='evening', gain=1., tile=1., bump=0.))
        u = dict(KHR_materials_unlit={}); s = dict(baseColorFactor=[1., 1, 1, 1], metallicFactor=float(m['metal']), roughnessFactor=1. if ro < 0 else float(min(1, ro * 1.1))); M = dict(pbrMetallicRoughness=s, extras=dict(look=look, surface=name, gain=1.0 if storey is not None or bare else atlas.LOUD if name == 'book' else round(float(max(1., fac[MID[name]].max())), 4), tile=m['tile'], bump=m['bump']));  lamp = LAMPS.get(name)
        if lamp: s.update(baseColorFactor=[.05, .05, .05, 1]); M.update(emissiveFactor=list(lamp[0]), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=lamp[1]))); g.ext.add('KHR_materials_emissive_strength'); return M
        g.ext.add('KHR_materials_unlit'); M['extensions'] = u
        if name == 'china' and bare: s.update(baseColorFactor=[.78, .72, .62, 1.], roughnessFactor=.18, metallicFactor=0.); M['extras'].update(bare=1); return M
        if look == 'glass': s.update(baseColorFactor=[.86, .92, .88, .22], roughnessFactor=.05, metallicFactor=0.); M.update(alphaMode='BLEND', doubleSided=True); return M
        if storey is not None: s.update(baseColorTexture=g.texture(f'{tex}storey_{storey}_color.jpg'), metallicRoughnessTexture=g.texture(f'{tex}storey_{storey}_orm.jpg'), roughnessFactor=1., metallicFactor=0.); M['normalTexture'] = dict(**g.texture(f'{tex}{lay}_normal.jpg'), texCoord=1, scale=1.); M['extras']['detail'] = f'{tex}{lay}_color.jpg'; return M
        if night: s.update(baseColorTexture=g.texture(tex + 'wallpaper_night_color.jpg'), metallicRoughnessTexture=g.texture(tex + 'wallpaper_night_orm.jpg'), roughnessFactor=1., metallicFactor=1.); M['normalTexture'] = dict(**g.texture(f'{tex}{lay}_normal.jpg'), scale=.15); M['extras'].update(surface='wallpaper_night', gain=1., tile=m['tile'] * 6, bump=.15); return M
        if name == 'book': s.update(baseColorTexture=g.texture(tex + 'books_color.jpg'), metallicRoughnessTexture=g.texture(tex + 'books_orm.jpg'), roughnessFactor=1., metallicFactor=1.); return M
        s.update(baseColorFactor=[*np.round(fac[MID[name]] / max(1., fac[MID[name]].max()), 4).tolist(), 1.], baseColorTexture=g.texture(f'{tex}{lay}_color.jpg')); M['normalTexture'] = dict(**g.texture(f'{tex}{lay}_normal.jpg'), scale=float(min(m['bump'], 1.5)))
        if ro < 0: s['metallicRoughnessTexture'] = g.texture(f'{tex}{lay}_orm.jpg'); M['occlusionTexture'] = g.texture(f'{tex}{lay}_orm.jpg')
        if look == 'sheet': M['doubleSided'] = True
        if old and name == 'paint': M['extras'].update(surface='oldpaint', detail=tex + 'wood_color.jpg')
        return M
    return make
def boxuv(p, fn, tile):
    """laid on from three sides, every triangle from the side it faces. p, fn: (n, 3, 3), (n, 3)"""
    a = np.abs(fn).argmax(1); i = np.array([[1, 2], [0, 2], [0, 1]])[a]; return np.take_along_axis(p, i[:, None, :].repeat(3, 1), 2) / tile
import atlas; from stage import said
def prim(g, r, G, F, name, storey=None, chart=None, books=None, expo=2.):
    """one material of one thing. r: the room with its points"""
    mat = G['mat']; look = G['look']; m = r.J['mats'][MID[mat]]; f = F.ravel(); P, N = r.P, r.N; loc = r.loc; uv1 = None; tint = r.C[f].astype(float) / 255.
    if look in ('std', 'sheet'):
        q = loc[f, :3] / loc[f, 3:4]; ln = loc[f, 5:8]; fn = np.cross(q[1::3] - q[::3], q[2::3] - q[::3]); fl = r.M[f, 3]
        if mat not in ('plaster', 'wallpaper', 'carpet', 'ceiling'): q = q + seedshift(r.M[f, 2].astype(float), MID[mat])
        if mat in ('wood', 'doorwood') or mat == 'paint' and r.D.get('old'):
            for k, o in ((1, [2, 1, 0]), (2, [0, 2, 1])): w = fl == k; q[w] = q[w][:, o]; w3 = w[::3]; fn[w3] = fn[w3][:, o]
        uv = boxuv(q.reshape(-1, 3, 3), fn, m['tile'] * (6. if G.get('night') else r.D.get('tile', {}).get(mat, 1.))).reshape(-1, 2)
        if storey is not None: uv1 = uv; uv = chart(F, mat)
        elif mat == 'book': uv, tint = books(r, F)
        elif mat == 'map': sd = r.M[f, 2]; uv = (r.U[f] * .97 + .015 + np.c_[sd & 1, sd >> 1 & 1]) * .5; look = 'sheet'
        elif mat == 'china': uv = r.U[f] * (2., 1.1) + seedshift(r.M[f, 2].astype(float), 7)[:, :2]
        elif mat == 'paper' and (fl >= 6).any(): uv1 = r.U[f].astype(float)
        elif mat == 'leaf': uv = r.U[f].astype(float)
        elif mat == 'wallpaper' and (fl == 2).all(): uv = r.U[f] / m['tile']
    else: uv = r.U[f].astype(float)
    NN = unit(np.where(np.linalg.norm(N[f], axis=1, keepdims=True) > .5, N[f], [0, 0, 1.]))
    if mat in HARD:      # where a bevel was given up, its slanted normals would make a square post look round
        wn = unit(np.cross(P[f[1::3]] - P[f[::3]], P[f[2::3]] - P[f[::3]])).repeat(3, 0); d = (NN * wn).sum(1); off = (d < (.97 if mat == 'ply' else .8)) & (d > -.2) & (np.linalg.norm(wn, axis=1) > .5); NN = np.where(off[:, None], wn, NN)
    keyed = [np.round(NN * 256).astype(np.int64)[:, :2], np.round(NN[:, 2:] * 256).astype(np.int64).repeat(2, 1), np.round(uv * 16384).astype(np.int64)] + ([] if uv1 is None else [np.round(uv1 * 4096).astype(np.int64)]); _, first, inv = np.unique(np.c_[(f, *[k[:, j] for k in keyed for j in (0, 1)])], axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); v = f[first]; n = len(v)
    # points in the order in which the triangles ask for them
    order = np.full(n, -1); u, fi = np.unique(inv, return_index=True); rank = np.argsort(np.argsort(fi)); inv = rank[inv]; sel = np.empty(n, np.int64); sel[rank] = first; v = f[sel]
    ex = 1. if storey is not None or G['bare'] or G.get('night') else atlas.LOUD if mat == 'book' else max(1., r.fac[MID[mat]].max()); L = r.L[v]; c = tint[sel, :3]; x = (L @ [.3, .59, .11]) * expo; at = dict(POSITION=g.acc((P[v] @ C3.T).astype('<f4'), 'VEC3'), NORMAL=g.acc((NN[sel] @ C3.T).astype('<f4'), 'VEC3'), TEXCOORD_0=g.acc(uv[sel].astype('<f4'), 'VEC2'))
    if uv1 is not None: at['TEXCOORD_1'] = g.acc(uv1[sel].astype('<f4'), 'VEC2')
    if look == 'glass': k = r.M[v, 3]; c = np.where((k == 4)[:, None], [.86, .92, .88], np.where((k == 5)[:, None], [.80, .46, .10], c))      # drops and tea keep their thickness in the tint, that is not a colour
    lit = c * ex * L * (expo / (1 + x))[:, None]; mx = L.max(1); e = np.clip(np.ceil(np.log2(np.maximum(mx, 1e-9))), -120, 120)
    if look not in ('lamp', 'lampglass'): at['COLOR_0'] = g.acc(np.c_[np.round(np.clip(lit, 0, 1) * 65535), np.full(n, 65535)].astype('<u2'), 'VEC4', norm=True)
    at['_TINT'] = g.acc(np.round(np.clip(tint[sel], 0, 1) * 255).astype('u1'), 'VEC4', norm=True); at['_LIGHT'] = g.acc(np.c_[np.clip(np.round(L / (2. ** e)[:, None] * 255), 0, 255), np.where(mx < 1e-9, 0, e + 128)].astype('u1'), 'VEC4')
    sc = np.clip(np.round((np.log2(loc[v, 3] * loc[v, 4]) + 4) * 16), 0, 255); at['_SURFACE'] = g.acc(np.c_[sc, r.M[v, 2], r.M[v, 3], np.zeros(n)].astype('u1'), 'VEC4')
    g.tri += len(inv) // 3; g.ver += n; nm = name + ('_night' if G.get('night') else '_solid' if mat == 'glass' and (r.M[f[0], 3] == 1) else '_top' if mat == 'glass' and r.M[f[0], 3] == 2 else '_plain' if G['bare'] else '_strip' if mat == 'wallpaper' and look == 'sheet' else ''); nm = 'evening' if G.get('view') else nm
    if look == 'sheet' and nm in g.mat and not g.j['materials'][g.mat[nm]].get('doubleSided'): nm += '_sheet'
    return dict(attributes=at, indices=g.acc(inv.astype('<u2' if n < 65536 else '<u4'), 'SCALAR', idx=True), material=g.material(nm, surface(g, r.J, r.fac, mat, look, tex=G.get('tex', TEX), storey=storey, bare=G['bare'], night=G.get('night', False), view=G.get('view', False), old=r.D.get('old', False))))
NODE = [(r'^t(\d+)$', lambda m: f'shelves_{int(m[1]):02d}'), (r'^floor(\d)$', lambda m: f'storey_{m[1]}'), (r'^litterA$', lambda m: 'things_on_the_table'), (r'^litterB$', lambda m: 'things_on_the_floor'), (r'^litterC$', lambda m: 'things_by_the_door'), (r'^w(cup|ink|books)$', lambda m: f'wall_of_the_{m[1]}'), (r'^wwindow$', lambda m: 'wall_of_the_window'), (r'^boat$', lambda m: 'umbrella_boat'), (r'^umb$', lambda m: 'umbrella'), (r'^post(-?1)(-?1)$', lambda m: 'corner_%d' % ((m[1] == '1') * 2 + (m[2] == '1') + 1)), (r'^dial$', lambda m: 'clock_dial')]
def nodename(n):
    for a, b in NODE:
        m = re.match(a, n)
        if m: return b(m)
    return n
def air(r):
    """light in the air: six directions and the mean, turned into the frame of the room"""
    a = r.J['air']; n = a['n']; D = np.fromfile(r.p.air, '<f2').reshape(n[2], n[1], 7, n[0], 4)[..., :3].transpose(3, 1, 0, 2, 4).astype(np.float32); o, st = np.array(a['o'], float), np.array(a['step'], float); half = abs(round(r.yaw0)) % 360 == 180
    if half: D = D[::-1, ::-1][:, :, :, [1, 0, 3, 2, 4, 5, 6]]
    q = dict(kind=a['kind'], n=n)
    if a['kind'] == 'shaft': q.update(share=float(o[0]), top=a['sh'][0] - r.entry[2], bottom=a['sh'][1] - r.entry[2], size=[a['sh'][2], a['sh'][3]], growth=a.get('p', 1.))
    else:
        e = o + st * (np.array(n) - 1); lo = (o[:2] - r.entry[:2]) @ r.R0[:2, :2].T; hi = (e[:2] - r.entry[:2]) @ r.R0[:2, :2].T; q.update(origin=[*np.minimum(lo, hi).tolist(), float(o[2] - (r.entry[2] if a['kind'] == 'box' else 0))], step=st.tolist())
        if a['kind'] == 'floors':
            nf = r.D.get('floors', a['nf'] if r.D.get('objects') is None else 1); q.update(first=a['first'] - r.entry[2], pitch=a['pitch'], floors=nf, layers=a['nl']); D = D[:, :, :nf * a['nl']]; q['n'] = [n[0], n[1], nf * a['nl']]
    return D, q
def pond(g, r, root):
    """the surface of the water: one plane, seen from both sides"""
    a, b = r.water['box']; P = r.at(np.array([[a[0], a[1], r.water['level']], [b[0], a[1], r.water['level']], [b[0], b[1], r.water['level']], [a[0], b[1], r.water['level']]])) @ C3.T; g.ext.add('KHR_materials_unlit'); m = g.material('water', lambda: dict(pbrMetallicRoughness=dict(baseColorFactor=[.045, .16, .17, .62], metallicFactor=0., roughnessFactor=.05), alphaMode='BLEND', doubleSided=True, extensions=dict(KHR_materials_unlit={}), extras=dict(look='water', surface='water'))); g.node('water', root, mesh=g.mesh('water', [dict(attributes=dict(POSITION=g.acc(P.astype('<f4'), 'VEC3'), NORMAL=g.acc(np.tile([0, 1, 0], (4, 1)).astype('<f4'), 'VEC3')), indices=g.acc(np.array([0, 1, 2, 0, 2, 3], '<u2'), 'SCALAR', idx=True), material=m)])); g.tri += 2; g.ver += 4
def box(r, w): q = r.at(np.array([w[0], w[1]])) @ C3.T; return [q.min(0).round(3).tolist(), q.max(0).round(3).tolist()]
def run(name):
    t0 = time.time(); r = Room(name); r.load(); r.reduce(); g = Gltf(name); root = g.node(name); A = atlas.Charts(name, r) if any(G['atlas'] for G in r.G) else None; B = atlas.Books(); by = {}; ids = {}
    for G, F in zip(r.G, r.F): by.setdefault(G['o']['name'], []).append((G, F))
    for n, L in by.items():
        st = int(n[-1]) if re.match(r'^floor\d$', n) else r.D.get('storeys', {}).get(n, 0); pr = []
        for G, F in L:
            if not len(F): continue
            if G['atlas']: pr.append(prim(g, r, G, F, f'storey_{st}_{ATLAS[G["mat"]]}', st, A.uv, expo=r.D['exposure']))
            else: pr.append(prim(g, r, G, F, G['mat'], books=B.uv, expo=r.D['exposure']))
        w = r.window.get(n); ids[n] = g.mesh(nodename(n) if n not in r.loose else said(n), pr)
        if n in r.loose: continue
        g.node(nodename(n), root, mesh=ids[n], **(dict(extras=dict(seen_through=box(r, w))) if w else {}))
    turnm = C3 @ r.R0; T = np.eye(4); T[:3, :3] = turnm; T[:3, 3] = -turnm @ r.entry; num = {}
    for q in r.more:
        mm = np.round(T @ q['m'] @ np.linalg.inv(T), 7); ex = dict(matrix=mm.T.ravel().tolist(), extras=dict(seen_through=box(r, q['window'])))
        if q.get('group'): up = g.node(q['group'], root, **ex); [g.node(f"{q['group']}_{nodename(n)}", up, mesh=ids[n]) for n in q['names']]
        else:
            for n in q['names']: num[n] = num.get(n, 1) + 1; g.node(f'{nodename(n)}_{num[n]}', root, mesh=ids[n], **ex)
    group = {}; at = {}; gq = lambda q: [*(turnm @ np.asarray(q)[:3]).tolist(), float(q[3])]; gs = lambda s: (np.abs(turnm) @ np.asarray(s)).tolist()
    for q in r.put:
        if q['group'] not in group: group[q['group']] = g.node(q['group'], root)
        at[q['node']] = g.node(q['node'], group[q['group']], mesh=ids[q['of']], translation=(turnm @ q['t']).tolist(), rotation=gq(q['q']), scale=gs(q['s']))
    for name_, a in r.anim.items():
        S, C = [], []; ti = g.acc(np.asarray(a['times'], '<f4'), 'SCALAR', plain=True)
        for node_, T_, Q_, S_ in a['ways']:
            for path, v, t in (('translation', T_ @ turnm.T, 'VEC3'), ('rotation', np.c_[Q_[:, :3] @ turnm.T, Q_[:, 3]], 'VEC4'), ('scale', S_ @ np.abs(turnm).T, 'VEC3')):
                if np.ptp(v, axis=0).max() < 1e-6 and path != 'translation': continue
                S.append(dict(input=ti, output=g.acc(v.astype('<f4'), t, plain=True), interpolation='LINEAR')); C.append(dict(sampler=len(S) - 1, target=dict(node=at[node_], path=path)))
        g.j.setdefault('animations', []).append(dict(name=name_, samplers=S, channels=C))
    y = lambda v: [round(float(x), 4) for x in C3 @ np.asarray(v[:3], float)]; q = np.radians(r.exit[3]) / 2; g.node('entry', root); r.water and pond(g, r, root); g.node('exit', root, translation=y(r.exit), rotation=[0., float(np.sin(q)), 0., float(np.cos(q))]); d = OUT / 'rooms' / name; g.write(d / f'{name}.glb')
    D, q = air(r); D.transpose(2, 1, 0, 3, 4).astype('<f2').tofile(d / 'air.bin'); m = r.X; LI = []
    for l in r.J['lights']:
        p = r.at(np.array([l['p']]))[0]
        if l.get('dark') or r.window and max(abs(p[0]), abs(p[1])) > 2.9 and p[2] > -36.9 or r.D.get('objects') and not (-3.6 < p[2] < .5): continue
        LI.append(dict(kind=l['kind'], position=y(p), color=[round(c, 4) for c in l['col']], strength=round(l['k'], 4), size=round(l['S'], 3), radius=l['r'], **(dict(area=l['sz'], direction=y(r.R0 @ np.array(l['d']))) if l['kind'] in ('area', 'panel') else {})))
    solid_ = np.unique(np.concatenate([F.ravel() for G, F in zip(r.G, r.F) if G['o']['name'] not in r.loose and not G['view']])); lo, hi = r.P[solid_].min(0), r.P[solid_].max(0); c = np.array([lo, hi]) @ C3.T; H = dict(name=name, title=r.D['title'], about=r.D['about'], files=dict(model=f'{name}.glb', collision=f'{name}_collision.glb', air='air.bin'), triangles=g.tri, triangles_in_the_film=sum(o['i'][1] // 3 for o in Pack(r.D['piece'], r.D['src']).J['objects'] if o['zone'] not in ('thin', 'thout')) if r.D.get('how') else r.full, bounds=dict(min=c.min(0).round(3).tolist(), max=c.max(0).round(3).tolist()), entry=dict(position=[0, 0, 0], turn=0), exit=dict(position=y(r.exit), turn=r.exit[3]), fall_speed=r.D['fall'], air=dict(q, layout='half floats, r g b. order: up, away from you (z up, y), x, then +x -x +y -y +z -z mean. axes z up', axes='x, y, z up'), fog=dict(density=m.get('fog', .01), light=m.get('fogl', .30), tint=m.get('tint', [1, .7, .4]), **({'floors': m['ff']} if 'ff' in m else {})), white=m.get('wb', [1, 1, 1]), lights=LI)
    o = json.load(open(r.p.dir / f"data/{dict(corridor='Z').get(name, r.D['piece'])}/story.json"))['open']; H['way_in'] = dict(pattern=o['mode'], mist=o['mist'], light=o['light']); H['eye'] = r.D.get('eye', 1.); H.update(look=r.D['look']) if r.D.get('look') else None
    if r.water: w = r.at(np.array([[*r.water['box'][0], r.water['level']], [*r.water['box'][1], r.water['level']]])) @ C3.T; H['water'] = dict(node='water', level=round(float(w[0, 1]), 4), bottom=round(float(r.water['bottom']), 4), min=w.min(0).round(3).tolist(), max=w.max(0).round(3).tolist(), note='level and bottom are heights (y). the water lies between them inside the rectangle and does not run out through the hole in the floor')
    if r.X.get('events'): H['events'] = [dict({k: v for k, v in e.items() if k != 'at'}, position=y(r.at(e['at']))) for e in r.X['events']]
    if r.anim: H['animations'] = {k: round(float(a['times'][-1]), 2) for k, a in r.anim.items()}
    if 'shade' in m:
        S = np.array(m['shade']); S[:, :3] = r.at(S[:, :3]); S[:, 3] += np.radians(r.yaw0); S[:, 8:10] = S[:, 8:10] @ r.R0[:2, :2].T; H['small_shadows'] = S.round(4).tolist()
    if r.D.get('camera'):
        X = r.D['camera']; sj = json.load(open(r.p.dir / f'data/{X}/story.json')); T = np.fromfile(r.p.dir / f'data/{X}/track.bin', '<f4').reshape(-1, sj['keys'])[:sj['n']]; ev = json.load(open(r.p.dir / f'data/{X}/ev.json')); ca = json.load(open(r.p.dir / f'data/{X}/calm.json')); E = np.array(ev['ev']) * np.array([*ca, *[ca[-1]] * 40])[:len(ev['ev'])]; n = min(sj['frames'] + 1, len(T)); T = T[:n]
        if getattr(r, 'path', None):      # the camera follows the things to their new places. where the way is shorter the time is shorter too
            z = T[:, 2]; s = np.clip(r.path.derivative()(z), .45, 1.); w = np.r_[0, np.cumsum((s[1:] + s[:-1]) / 2)]; n = int(w[-1]) + 1; at = np.interp(np.linspace(0, w[-1], n), w, np.arange(len(w))); T = np.stack([np.interp(at, np.arange(len(T)), T[:, j]) for j in range(T.shape[1])], 1); E = np.interp(at, np.arange(len(E)), E); T[:, 2] = r.path(T[:, 2])
        q = np.c_[r.at(T[:, :3]) @ C3.T, T[:, 3:6] @ r.R0.T @ C3.T, T[:, 6:9] @ r.R0.T @ C3.T, np.degrees(T[:, 9]), E[:n]]; q.astype('<f4').tofile(d / 'camera.bin'); H['camera'] = dict(file='camera.bin', fps=24, frames=n, floats=11, layout='position 3, forward 3, up 3, horizontal angle of view in degrees, exposure. the first and the last frame are in the middle of a throat')
    json.dump(H, open(d / 'room.json', 'w'), indent=1); print(name, 'done', round(time.time() - t0), 's')
def tone(mean, col):
    """the boards of the throat are bleached: how much of each colour is left on average"""
    a = np.array(mean) * col; b = .28 * a + .72 * (a @ [.45, .45, .10]) * np.array([1.50, 1.12, .80]); return b / a
def connector():
    """the wooden throat between two rooms: one file, its top opening in the origin, 7.8 m down"""
    global THROAT
    r = Room.__new__(Room); r.D = dict(exposure=1.6, coarse=.4); r.name = 'throat'; p = r.p = Pack('C'); r.J = p.J; r.entry = np.zeros(3); r.R0 = np.eye(3); r.K, r.fac = table(p.J); r.objs = [{**o, 'm': None, 'name': 'throat'} for o in p.J['objects'] if o['zone'] == 'thout']; keep = r.objs
    for o in r.objs:
        q = [k for k in p.J['objects'] if k['v'] == o['v'] and k['mirror'] == o['mirror']][0]; o['m'] = np.diag([-1. if o['mirror'] else 1., 1, 1, 1]).T.ravel().tolist()
    THROAT = tone(p.J['mean'][p.J['mats'][MID['wood']]['layer']], p.J['mats'][MID['wood']]['col']); r.fac[MID['wood']] = r.fac[MID['wood']] * THROAT; T_ = THROAT; THROAT = np.ones(3); r.load(); r.reduce(); g = Gltf('throat'); root = g.node('throat'); pr = []
    for G, F in zip(r.G, r.F): G['tex'] = '../textures/'; pr.append(prim(g, r, G, F, G['mat'], expo=1.6))
    g.node('boards', root, mesh=g.mesh('boards', pr)); g.node('mouth_below', root, translation=[0, -TL, 0]); d = OUT / 'connector'; g.write(d / 'throat.glb'); J = p.J
    json.dump(dict(name='throat', files=dict(model='throat.glb', collision='throat_collision.glb'), triangles=g.tri, length=TL, opening=[2.2, 2.2], origin='middle of the top opening. the shaft goes straight down (-y) to y = -7.8', joint=dict(depth=2.7, direction=[0, -1, 0], speed=2.0, rule='2.7 m below the top of the throat one room is exchanged for the next. all that can be seen there is boards and mist'), mist=dict(from_depth=J['plug'][0], to_depth=J['plug'][1], thickness=J['plug'][2], color=J['glow'], strength=.034, above=[.2, 2.2]), exposure=J['thev']), open(d / 'connector.json', 'w'), indent=1); print('connector done')
THROAT = np.ones(3)
if __name__ == '__main__': [connector() if n == 'connector' else run(n) for n in sys.argv[1:]]
