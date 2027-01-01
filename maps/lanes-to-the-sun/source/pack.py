"""pack.py: meshes with stored light -> binary glTF that any engine opens. Film axes (x right, y ahead, z up) become glTF (x, z, -y).
TEXCOORD_0 in repeats, COLOR_0 = linear tint (16 bit), _LIGHT = light that falls on the corner, coded (value = x^power * scale, both in scene.json), things carry one mean light in extras.light"""
import json, pathlib, struct, subprocess, numpy as np, cv2
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); HERE = pathlib.Path(__file__).resolve().parent; POWER, SCALE = 3., 8.
u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1'); un9 = lambda c: np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1).astype('f4') * np.exp2((c >> 27).astype('f4') - 24)[..., None]
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
up = lambda p: np.asarray(p, float) @ C3.T
def turn(M):
    """a 4x4 of the film -> the same place in glTF, 16 numbers by columns"""
    T = np.eye(4); T[:3, :3] = C3 @ np.asarray(M, float)[:3, :3] @ C3.T; T[:3, 3] = C3 @ np.asarray(M, float)[:3, 3]; return T
rows = lambda M: [round(float(x), 5) for x in turn(M)[:3].ravel()]
class Glb:
    def __init__(s, who='backrooms-maps'): s.b, s.n = [], 0; s.ext = set(); s.J = dict(asset=dict(version='2.0', generator=who, copyright='CC BY 4.0 totokim222111'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
    def view(s, raw, target=None):
        raw += b'\0' * (-len(raw) % 4); v = dict(buffer=0, byteOffset=s.n, byteLength=len(raw)); s.b.append(raw); s.n += len(raw); s.J['bufferViews'].append(v)
        if target: v['target'] = target
        return len(s.J['bufferViews']) - 1
    def acc(s, a, kind, target=34962, mm=False, norm=False):
        a = np.ascontiguousarray(a); d = dict(bufferView=s.view(a.tobytes(), target), componentType={'f4': 5126, 'u4': 5125, 'u2': 5123, 'u1': 5121}[a.dtype.str[1:]], count=len(a), type=kind)
        if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
        if norm: d['normalized'] = True
        s.J['accessors'].append(d); return len(s.J['accessors']) - 1
    def mesh(s, name, prims): s.J['meshes'].append(dict(name=name, primitives=prims)); return len(s.J['meshes']) - 1
    def node(s, root=True, **k): s.J['nodes'].append(k); i = len(s.J['nodes']) - 1; (s.J['scenes'][0]['nodes'].append(i) if root else None); return i
    def index(s, t, n): return s.acc(np.asarray(t).ravel().astype('<u2' if n < 65535 else '<u4'), 'SCALAR', 34963)
    def save(s, f):
        if s.ext: s.J['extensionsUsed'] = sorted(s.ext)
        J = {k: v for k, v in s.J.items() if v != []}; J['buffers'] = [dict(byteLength=s.n)]
        if 'textures' not in J: J.pop('samplers', None)
        j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f = pathlib.Path(f); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + s.n) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', s.n, 0x004E4942) + b''.join(s.b)); print(f.name, round(f.stat().st_size / 1e6, 2), 'MB', len(J['nodes']), 'nodes', flush=True)
class Look:
    """materials of a map. add(name, ...) once, then use(name). Pictures: textures/<file>.jpg, one repeat = `repeat` metres of the uv of the film (None: uv 0..1)"""
    def __init__(s, out): s.out = pathlib.Path(out); s.M, s.gain = {}, {}
    def picture(s, name, rgb, size=1024, q=90, colour=True, gain=1.):
        """rgb: bytes, upright (first line is the top). gain: made brighter here so that the tint stays below one"""
        d = s.out / 'textures'; d.mkdir(parents=True, exist_ok=True); rgb = np.ascontiguousarray(rgb[..., :3])
        if max(rgb.shape[:2]) > size: k = size / max(rgb.shape[:2]); rgb = cv2.resize(rgb, (round(rgb.shape[1] * k), round(rgb.shape[0] * k)), interpolation=cv2.INTER_AREA)
        if colour and gain != 1.: rgb = u8(srgb(np.clip(lin(rgb / 255.) * gain, 0, 1)))
        s.gain[name] = gain if colour else 1.; cv2.imwrite(str(d / f'{name}.jpg'), rgb[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q]); return name
    def cut(s, name, rgba, size=1024):
        d = s.out / 'textures'; d.mkdir(parents=True, exist_ok=True); rgba = np.ascontiguousarray(rgba)
        if max(rgba.shape[:2]) > size: k = size / max(rgba.shape[:2]); rgba = cv2.resize(rgba, (round(rgba.shape[1] * k), round(rgba.shape[0] * k)), interpolation=cv2.INTER_AREA)
        s.gain[name] = 1.; cv2.imwrite(str(d / f'{name}.png'), rgba[..., [2, 1, 0, 3]]); return name
    def add(s, name, colour=(1, 1, 1), rough=.5, metal=0., glow=(0, 0, 0), tex=None, normal=None, repeat=1., bump=1., kind=None, f0=.04, see=None, deep=None, runs=None, ext='jpg', two=False, more=None): s.M[name] = dict(more=more or {}, colour=np.asarray(colour, float), rough=float(rough), metal=float(metal), glow=np.asarray(glow, float), tex=tex, normal=normal, repeat=repeat, bump=float(bump), kind=kind, f0=float(f0), see=see, deep=deep, runs=runs, ext=ext, two=two); return name
class Map(Glb):
    def __init__(s, look, who='backrooms-maps'): super().__init__(who); s.look, s.mt, s.im = look, {}, {}
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f.rsplit('.', 1)[0])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n, factor, glow, tinted):
        key = (n, tuple(np.round(factor, 4)), tuple(np.round(glow, 4)), tinted)
        if key in s.mt: return s.mt[key]
        q = s.look.M[n]; k = sum(1 for a in s.mt if a[0] == n); p = dict(baseColorFactor=[round(float(x), 5) for x in np.clip(factor, 0, 1)] + [1.], metallicFactor=q['metal'], roughnessFactor=max(q['rough'], .03)); m = dict(name=n if not k else f'{n}_{k}', pbrMetallicRoughness=p); x = {}
        if q['tex']: p['baseColorTexture'] = s.tex(f"{q['tex']}.{q['ext']}")
        if q['normal']: m['normalTexture'] = dict(s.tex(q['normal'] + '.jpg'), scale=q['bump'])
        if max(glow) > 0:
            e = max(1., float(max(glow))); m['emissiveFactor'] = [round(float(g / e), 5) for g in glow]
            if e > 1: m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=round(e, 4))); s.ext.add('KHR_materials_emissive_strength')
            if (q['more'] or {}).get('glow_picture'): m['emissiveTexture'] = s.tex(q['more']['glow_picture'] + '.jpg')
            elif q['tex']: m['emissiveTexture'] = dict(index=p['baseColorTexture']['index'])
        if q['kind']: x['kind'] = q['kind']
        if q['kind'] in ('glass', 'water', 'running water', 'falling water', 'drop'): m.update(alphaMode='BLEND', doubleSided=True); p['baseColorFactor'][3] = {'glass': .18, 'water': .55, 'running water': .5, 'falling water': .5, 'drop': .5}[q['kind']]
        if q['kind'] == 'numbered': m.update(alphaMode='BLEND')
        if q['kind'] == 'shade': m.update(alphaMode='BLEND', doubleSided=True); p['baseColorFactor'][3] = .35
        if q['kind'] == 'cutout': m.update(alphaMode='MASK', alphaCutoff=.5, doubleSided=True)
        if q['two']: m['doubleSided'] = True
        if q['f0'] != .04: x['f0'] = round(q['f0'], 4)
        for a in ('see', 'deep', 'runs'):
            if q[a] is not None: x[a] = q[a]
        x.update({k: v for k, v in (q.get('more') or {}).items() if k not in ('together', 'glow_picture')})
        if tinted: x['tinted_light'] = True
        if x: m['extras'] = x
        s.J['materials'].append(m); s.mt[key] = len(s.J['materials']) - 1; return s.mt[key]
    def solid(s, name, parts, axes=True):
        """parts: list of dict(mat, v, n, u, c, i[, l]) with one value for every corner that is listed in i. Returns the number of the mesh"""
        P = []
        for d in parts:
            n = d['mat']; q = s.look.M[n]; I = np.asarray(d['i']).reshape(-1, 3); g = np.cross(d['v'][I[:, 1]] - d['v'][I[:, 0]], d['v'][I[:, 2]] - d['v'][I[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-10; I, g = I[ok], g[ok]
            if not len(I): continue
            f = (g * d['n'][I].sum(1)).sum(1) < 0; I = np.where(f[:, None], I[:, ::-1], I); w = np.unique(I); at = np.zeros(len(d['v']), int); at[w] = np.arange(len(w)); I = at[I]; T = C3.T if axes else np.eye(3); N = unit(d['n'][w] @ T); N[np.linalg.norm(N, axis=1) < .5] = (0, 1, 0); uv = np.asarray(d['u'][w], float) / (q['repeat'] or 1.)
            c = np.clip(np.broadcast_to(np.asarray(d['c'], float), (len(d['v']), 3))[w], 0, None); glow = q['glow']; own = np.minimum(q['colour'] / s.look.gain.get(q['tex'], 1.), 1.) if q['more'].get('picture') else None   # a picture that glows a little also takes light
            if glow.max() > 0:                                                         # lamps of different colour are different materials, so that every engine lights them alike
                u, j = np.unique(np.round(c, 3), axis=0, return_inverse=True); j = j.ravel()
                if len(u) <= 24 and not q['more'].get('together'): sets = [(np.isin(I, np.flatnonzero(j == k)).all(1), np.zeros(3) + .5 if own is None else np.minimum(own * u[k], 1.), np.ones((len(w), 3)), glow * u[k], False) for k in range(len(u))]
                else: t = max(c.max(), 1e-3); sets = [(np.ones(len(I), bool), np.zeros(3) + .5 if own is None else np.minimum(own * t, 1.), c / t, glow * t, True)]
            else: k = q['colour'] * c / s.look.gain.get(q['tex'], 1.); t = np.maximum(k.max(0), 1e-4); sets = [(np.ones(len(I), bool), np.minimum(t, 1.), np.clip(k / np.minimum(t, 1.), 0, 1), np.zeros(3), False)]
            for ok, fac, tint, gl, tinted in sets:
                J = I[ok]
                if not len(J): continue
                w2, J = np.unique(J, return_inverse=True); J = J.reshape(-1, 3); uv2 = uv[w2]; uv2 = uv2 - np.floor(uv2.min(0)) if q['repeat'] else uv2; uv2 = np.stack([uv2[:, 0], 1 - uv2[:, 1]], 1); tt = tint[w2]; A = dict(POSITION=s.acc((d['v'][w[w2]] @ T).astype('f4'), 'VEC3', mm=True), NORMAL=s.acc(N[w2].astype('f4'), 'VEC3'), TEXCOORD_0=s.acc(uv2.astype('f4'), 'VEC2'))
                if np.ptp(tt, 0).max() > .002 or tt.min() < .998: A['COLOR_0'] = s.acc(np.c_[np.round(tt * 65535), np.full(len(tt), 65535)].astype('<u2'), 'VEC4', norm=True)
                if d.get('l') is not None: A['_LIGHT'] = s.acc(np.c_[u8(np.clip(d['l'][w[w2]] / SCALE, 0, 1) ** (1 / POWER)), np.full(len(w2), 255, 'u1')], 'VEC4', norm=True)
                if d.get('l2') is not None: A['_LIGHT_OUT'] = s.acc(np.c_[u8(np.clip(d['l2'][w[w2]] / SCALE, 0, 1) ** (1 / POWER)), np.full(len(w2), 255, 'u1')], 'VEC4', norm=True)
                P.append(dict(attributes=A, indices=s.index(J, len(w2)), material=s.material(n, fac, gl, tinted)))
        return s.mesh(name, P) if P else None
def split(d, names, L=None, LC=None, drop=(), L2=None):
    """one mesh of the film {v n u c i m} -> parts by material. L: light for every vertex, LC: light for every corner of every triangle (nt, 3, 3)"""
    O = []; v, n, u, c, I, m = (np.asarray(d[k]) for k in 'v n u c i m'.split())
    for k in np.unique(m):
        nm = names[k]
        if nm in drop: continue
        J = I[m == k]
        if LC is not None:
            l = LC[m == k].reshape(-1, 3); code = u8(np.clip(l / SCALE, 0, 1) ** (1 / POWER)).astype('i8'); key = np.c_[J.ravel(), code[:, 0] << 16 | code[:, 1] << 8 | code[:, 2]]; w, a, b = np.unique(key, axis=0, return_index=True, return_inverse=True); j = J.ravel()[a]; O.append(dict(mat=nm, v=v[j].astype(float), n=n[j].astype(float), u=u[j].astype(float), c=c[j, :3].astype(float), l=l[a], i=b.reshape(-1, 3)))
        else: w, j = np.unique(J, return_inverse=True); O.append(dict(mat=nm, v=v[w].astype(float), n=n[w].astype(float), u=u[w].astype(float), c=c[w, :3].astype(float), l=None if L is None else L[w], i=j.reshape(-1, 3), **({} if L2 is None else dict(l2=L2[w]))))
    return O
def weld(p, step=.001):
    """corners that are the same in everything become one"""
    K = np.c_[np.round(p['v'] / step), np.round(p['n'] * 64), np.round(p['u'] * 400), np.round(p['c'] * 64)]
    if p.get('l') is not None: K = np.c_[K, u8(np.clip(p['l'] / SCALE, 0, 1) ** (1 / POWER))]
    _, w, j = np.unique(K, axis=0, return_index=True, return_inverse=True); q = {**p, 'i': j.ravel()[p['i']], **{k: p[k][w] for k in ('v', 'n', 'u', 'c', *(['l2'] if p.get('l2') is not None else []))}}; q['l'] = None if p.get('l') is None else p['l'][w]; i = q['i']; q['i'] = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]; return q
def reduce(L, work):
    """fewer triangles: every part may carry keep (share that may stay) and err (metres); shape, normals, pictures, tint and light all count"""
    L = [p for p in L if len(p['i'])]; W = pathlib.Path(work); W.mkdir(parents=True, exist_ok=True); at = 0; G, P, A, I = [], [], [], []; two = any(p.get('l2') is not None for p in L)
    for p in L:
        e = max(p.get('err', .004), 1e-5); rep = 1.; l = np.zeros_like(p['v']) if p.get('l') is None else np.clip(p['l'] / SCALE, 0, 1) ** (1 / POWER); P.append(p['v']); l2 = np.zeros_like(p['v']) if p.get('l2') is None else np.clip(p['l2'] / SCALE, 0, 1) ** (1 / POWER); A.append(np.c_[p['n'], p['u'], p['c'], l, *([l2] if two else [])]); I.append(p['i'] + at); G.append(dict(i=[sum(map(np.size, I[:-1])), p['i'].size], keep=p.get('keep', 1.), err=e, w=[e * .25] * 3 + [e * 2.] * 2 + [e * 4.] * 3 + [e * p.get('lw', 14.)] * 3 + ([e * 6.] * 3 if two else []), flags=p.get('flags', []), firm=p.get('firm', False))); at += len(p['v'])
    np.concatenate(P).astype('<f4').tofile(W / 'p.bin'); np.concatenate(A).astype('<f4').tofile(W / 'a.bin'); np.concatenate(I).astype('<u4').tofile(W / 'i.bin'); (W / 'in.json').write_text(json.dumps(dict(na=14 if two else 11, groups=G))); subprocess.run(['node', str(HERE / 'reduce.mjs'), str(W)], check=True); R = json.loads((W / 'o.json').read_text()); o = np.fromfile(W / 'o.bin', '<u4').astype('i8'); at = 0
    for p, (a, n, _) in zip(L, R): i = o[a:a + n].reshape(-1, 3) - at; at += len(p['v']); w, j = np.unique(i, return_inverse=True); p.update({k: p[k][w] for k in ('v', 'n', 'u', 'c')}, i=j.reshape(-1, 3)); p['l'] = None if p.get('l') is None else p['l'][w]; p['l2'] = None if p.get('l2') is None else p['l2'][w]
    return L
def shells(v, f):
    """number of the connected body of every triangle"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.r_[f[:, :2], f[:, 1:]]; n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False); return lab[f[:, 0]]
def collision(solids, file, name, work, err=.015, small=.25, extra=(), axes=True):
    """solids: list of (corners, triangles) in film axes. Small bodies are left out, flat areas become few triangles. The name of the node ends in -colonly (Godot makes a body of it by itself)"""
    V, F, at = [], [], 0
    for v, f in solids: V.append(np.asarray(v, float)); F.append(np.asarray(f).reshape(-1, 3) + at); at += len(v)
    v, f = np.concatenate(V), np.concatenate(F); n0 = len(f); _, w, j = np.unique(np.round(v / .002), axis=0, return_index=True, return_inverse=True); v, f = v[w], j.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; lab = shells(v, f); lo, hi = np.full((lab.max() + 1, 3), 1e9), np.full((lab.max() + 1, 3), -1e9); np.minimum.at(lo, lab, v[f].min(1)); np.maximum.at(hi, lab, v[f].max(1)); f = f[(hi - lo).max(1)[lab] > small]
    if len(f) > 200 and err: w, j = np.unique(f, return_inverse=True); q = [dict(v=v[w], n=np.zeros((len(w), 3)), u=np.zeros((len(w), 2)), c=np.zeros((len(w), 3)), i=j.reshape(-1, 3), keep=.02, err=err)]; reduce(q, work); v, f = q[0]['v'], q[0]['i']
    for a, b in extra: f = np.r_[f, np.asarray(b) + len(v)]; v = np.r_[v, np.asarray(a, float)]
    f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-6]; w, j = np.unique(f, return_inverse=True); v, f = v[w], j.reshape(-1, 3); g = Glb(); g.node(name=f'{name}-colonly', mesh=g.mesh(f'{name}_collision', [dict(attributes=dict(POSITION=g.acc((v @ C3.T if axes else v).astype('f4'), 'VEC3', mm=True)), indices=g.index(f, len(v)))])); g.save(file); print('   collision', n0, '->', len(f), 'triangles'); return v, f
def box(a, b):
    """twelve triangles"""
    v = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for k, j, i in ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0))], float); return v, np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
def extent(v, pad=0.):
    """box of film corners in glTF axes"""
    q = np.asarray(v) @ C3.T; return [[round(float(x), 3) for x in q.min(0) - pad], [round(float(x), 3) for x in q.max(0) + pad]]
r3 = lambda a, k=3: [round(float(x), k) for x in np.asarray(a).ravel()]
