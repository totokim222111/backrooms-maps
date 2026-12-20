"""python game/export.py [textures] [map] [props] [collision]    the place as glTF files for games, Y up, metres -> game/out
sixth_floor.glb            every building, tree and lamp is its own node; copies share their mesh.  mesh extras "lod1" names a lighter mesh that no node uses
props/<name>.gltf + .bin   one of each, textures shared in textures/
sixth_floor_collision.glb  simple shapes"""
import json, pathlib, struct, sys, numpy as np, cv2
RT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(RT)); OUT = RT / 'game/out'; [(OUT / d).mkdir(parents=True, exist_ok=True) for d in ('props', 'textures', 'light', 'gravity')]
from dim import *
import layout, works, hall as hl, ground as gr, pack
from kitn import Part, move
C4 = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); C3 = C4[:3, :3]                    # z up -> y up
TEX, MATS = pack.TEX, pack.MATS; LAYERS = sorted(TEX, key=lambda k: TEX[k][0]); USED = sorted({m[0] for m in MATS.values()} - {'plain'}, key=lambda k: TEX[k][0]); S = 1024
def textures():
    """base colour, roughness etc. and relief of every layer.  green of the relief points up in the picture, as glTF wants it"""
    n = len(LAYERS); c, r, o = (np.fromfile(RT / f'web/pack/tex_{k}.bin', np.uint8).reshape(n, S, S, 4) for k in ('color', 'normal', 'orm'))
    for k in USED:
        i = TEX[k][0]; q = lambda a: a[..., 2::-1]; W = lambda p, a, v: cv2.imwrite(str(OUT / 'textures' / p), a, [cv2.IMWRITE_JPEG_QUALITY, v])
        if k == 'leaf': cv2.imwrite(str(OUT / 'textures/leaf_color.png'), c[i][..., [2, 1, 0, 3]], [cv2.IMWRITE_PNG_COMPRESSION, 9])
        else: W(f'{k}_color.jpg', q(c[i]), 90)
        m = r[i].copy(); m[..., 1] = 255 - m[..., 1]; W(f'{k}_normal.jpg', q(m), 90); W(f'{k}_orm.jpg', q(o[i]), 88)
    print('textures', len(USED), round(sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) / 1e6, 1), 'MB')
KIND = ('surface', 'window', 'leaf', 'lamp', 'tube', 'shade', 'dark_glass', 'painting', 'clear_glass', 'water', 'car_paint')
GLOW = dict(lamp=((1, .72, .40), 16.), lamp_red=((1, .05, .02), 5.), lens=((1, .91, .70), 5.2), shade=((1, .80, .50), 3.4), glass_lit=((1, .66, .30), 1.4))
class Gltf:
    def __init__(s, shared): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='The Sixth Floor', copyright='CC BY 4.0, totokim222111, github.com/totokim222111/backrooms-maps'), scene=0, scenes=[dict(name='sixth_floor', nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=[], textures=[]); s.mat, s.tex, s.shared, s.ext = {}, {}, shared, set()
    def view(s, d, target=None):
        s.b += b'\0' * (-len(s.b) % 4); v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); v.update(dict(target=target) if target else {}); s.b += d; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, t, idx=False, norm=False):
        ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[a.dtype.name]; q = dict(bufferView=s.view(a.tobytes(), 34963 if idx else 34962), componentType=ct, count=len(a), type=t)
        if norm: q['normalized'] = True
        if t == 'VEC3' and ct == 5126: q['min'], q['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def texture(s, f):
        if f not in s.tex:
            p = OUT / 'textures' / f; im = dict(name=p.stem, mimeType='image/png' if f.endswith('png') else 'image/jpeg'); im.update(dict(uri='../textures/' + f) if s.shared else dict(bufferView=s.view(p.read_bytes()))); im.pop('mimeType') if s.shared else None; s.j['images'].append(im); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1, name=p.stem)); s.tex[f] = len(s.j['textures']) - 1
        return dict(index=s.tex[f])
    def material(s, m, tint=None):
        k = (m, tint)
        if k in s.mat: return s.mat[k]
        q = m.replace('lamp_red', 'lamp').replace('glass_lit', 'glass'); layer, _, ro, me, rel, kind = MATS[q]; pbr = dict(baseColorFactor=[*(min(1., c) for c in tint or (1, 1, 1)), 1.], metallicFactor=float(me), roughnessFactor=float(min(ro, 1))); M = dict(name=m + ('' if tint is None else '_' + ''.join('%02x' % round(255 * c ** (1 / 2.2)) for c in tint)), pbrMetallicRoughness=pbr, extras=dict(material=m, kind=KIND[kind], **({} if layer == 'plain' else dict(layer=layer)), **(dict(tinted=True) if tint else {})))
        if kind in (0, 2, 7, 10) and layer != 'plain':
            pbr['baseColorTexture'] = s.texture('leaf_color.png' if layer == 'leaf' else layer + '_color.jpg')
            if kind == 0: pbr['metallicRoughnessTexture'] = s.texture(layer + '_orm.jpg'); M['normalTexture'] = dict(**s.texture(layer + '_normal.jpg'), scale=float(min(rel, 1.5)))
        if layer == 'plain': pbr['roughnessFactor'] = dict(carpaint=.28, rubber=.9, brass=.30, metal=.5).get(m, .55)
        if kind == 2: M.update(alphaMode='MASK', alphaCutoff=.45, doubleSided=True); pbr['roughnessFactor'] = .7
        if m == 'glass' or kind == 6: pbr.update(baseColorFactor=[.035, .033, .028, 1.], roughnessFactor=.08)
        if kind == 8: M.update(alphaMode='BLEND', doubleSided=True); pbr.update(baseColorFactor=[.75, .80, .72, .12], roughnessFactor=.05)
        if kind == 9: pbr.update(baseColorFactor=[.018, .026, .022, 1.], roughnessFactor=.06)
        if m in GLOW: c, e = GLOW[m]; M['emissiveFactor'] = list(c); M['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=e)); s.ext.add('KHR_materials_emissive_strength'); pbr['baseColorFactor'] = [.6, .5, .35, 1.]
        s.j['materials'].append(M); s.mat[k] = len(s.j['materials']) - 1; return s.mat[k]
    def prims(s, p):
        """Part -> list of (material, takes the tint?, accessors)"""
        o = []
        for m, (P, N, U, C) in p.arrays().items():
            kind = MATS[m][5]; tile = MATS[m][1] or TEX[MATS[m][0]][1]; U = U if kind in (1, 2, 4, 7) else U / tile; C = C.copy(); n = len(P) // 3
            if m == 'brass': C[:, :3] *= pack.BRASS
            t = C[::3, 3] > .5 if kind not in (1, 3, 4, 5, 8, 9) else np.zeros(n, bool); cls = [(m, w, t == w) for w in (False, True)]
            if kind == 3: red = C[::3, 1] < .05; cls = [('lamp', False, ~red), ('lamp_red', False, red)]
            if m == 'glass': on = (np.modf(C[::3, 0] * 7.13 + C[::3, 2] * 2.3 + .31)[0] > .87); cls = [('glass', False, ~on), ('glass_lit', False, on)]
            for name, w, sel in cls:
                if not sel.any(): continue
                k = np.repeat(sel, 3); a = np.zeros(int(k.sum()), [('p', '<f4', 3), ('n', '<f4', 3), ('u', '<f4', 2), ('c', 'u1', 4)]); a['p'] = P[k] @ C3.T; nn = np.round(N[k] @ C3.T, 4); a['n'] = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; a['u'] = U[k]; a['c'] = np.c_[np.clip(np.round(C[k, :3] * (127.5 if kind == 1 else 255)), 0, 255), np.full(int(k.sum()), 255)]
                u, i = np.unique(a.view('V36'), return_inverse=True); v = u.view(a.dtype); i = i.reshape(-1); q = v['n'].copy(); at = dict(POSITION=s.acc(v['p'].copy(), 'VEC3'), NORMAL=s.acc(q, 'VEC3'), TEXCOORD_0=s.acc(v['u'].copy(), 'VEC2'))
                at['_ROOM' if kind == 1 else 'COLOR_0'] = s.acc(v['c'].copy(), 'VEC4', norm=True)
                if kind in (3, 4, 5, 8, 9): at.pop('COLOR_0')
                o.append((name, w, dict(attributes=at, indices=s.acc(i.astype(np.uint16 if len(v) < 65536 else np.uint32), 'SCALAR', idx=True))))
        return o
    def mesh(s, name, pr, tint=None, **ex): s.j['meshes'].append(dict(name=name, primitives=[dict(**q, material=s.material(m, tint if w else None)) for m, w, q in pr], **(dict(extras=ex) if ex else {}))); return len(s.j['meshes']) - 1
    def node(s, name, up=None, **k):
        s.j['nodes'].append(dict(name=name, **k)); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if up is None else s.j['nodes'][up].setdefault('children', [])).append(i); return i
    def write(s, f):
        s.b += b'\0' * (-len(s.b) % 4); s.j['buffers'][0] = dict(byteLength=len(s.b)); s.j.update(dict(extensionsUsed=sorted(s.ext)) if s.ext else {}); [s.j.pop(k) for k in ('images', 'textures', 'samplers', 'materials') if not s.j.get(k) or (k == 'samplers' and not s.j.get('textures'))]
        if s.shared: s.j['buffers'][0]['uri'] = f.stem + '.bin'; f.with_suffix('.bin').write_bytes(s.b); f.write_text(json.dumps(s.j, separators=(',', ':')), encoding='utf8')
        else: j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b))
        return f.stat().st_size
def trs(M):
    """z up matrix -> position, quaternion, scale in y up"""
    from scipy.spatial.transform import Rotation; M = C4 @ M @ C4.T; k = np.linalg.norm(M[:3, 0]); q = Rotation.from_matrix(M[:3, :3] / k).as_quat(); o = dict(translation=np.round(M[:3, 3], 4).tolist(), rotation=np.round(q, 6).tolist()); o.update(dict(scale=[round(float(k), 4)] * 3) if abs(k - 1) > 1e-3 else {}); return o
def face_of(p):
    q = np.abs(p); a = int(q.argmax()); return {(2, -1): 1, (0, 1): 2, (0, -1): 3, (1, 1): 4, (1, -1): 5, (2, 1): 6}[(a, int(np.sign(p[a])))]
def split_ring(p):
    """ground of the ring, cut into its four floors and four round edges"""
    Q = np.asarray(p.P).mean(1); hi = np.abs(Q[:, [0, 2]]) > F - 1e-3; e = hi.all(1); k = [f'edge_{"left" if q[0] < 0 else "right"}_{"low" if q[2] < 0 else "high"}' if x else f'ground_{face_of(q * (1, 0, 1))}' for q, x in zip(Q, e)]; o = {}
    for i, n in enumerate(k): d = o.setdefault(n, Part()); [getattr(d, a).append(getattr(p, a)[i]) for a in 'PUCMS']
    return o
TITLE = dict(f_chair='chair', f_arm='armchair', f_lamp='floor_lamp', f_clock='clock', f_pic='picture', f_desk='desk', f_door='door', f_plant='plant', f_table='table', cab='lift_cab', cabdoor='lift_door')
def world():
    from scipy.cluster.vq import kmeans2
    G = Gltf(False); I = layout.build(); U = pack.uniques(); U['cab'], U['cabdoor'] = works.cab(), works.cabdoor(); allt = np.concatenate([a[:, 12:15] for a in I.values()]); np.random.seed(5); cen, _ = kmeans2(np.sqrt(allt), 30, iter=40, minit='++'); cen = np.unique(np.round(cen[np.isfinite(cen).all(1)] ** 2, 3), axis=0); floors = {k: G.node(f'floor_{k}') for k in range(1, 7)}; n_t = 0; MESH = {}
    for n, a in I.items():
        p0, p1 = G.prims(layout.make(n, 0)), G.prims(layout.make(n, 1)); l1 = G.mesh(n + '_lod1', p1); tinted = any(w for _, w, _ in p0); made = {}
        for i, r in enumerate(a):
            M = np.eye(4); M[:3] = r[:12].reshape(3, 4); k = int(((np.sqrt(r[12:15]) - np.sqrt(cen)) ** 2).sum(1).argmin()) if tinted else -1
            if k not in made: made[k] = G.mesh(n + ('' if k < 0 else f'_{len(made) + 1}'), p0, tuple(map(float, cen[k])) if k >= 0 else None, asset=n, lod1=l1)
            ex = dict(asset=n); ex.update(dict(tint=np.round(r[12:15], 3).tolist()) if tinted else {}); ex.update(dict(lit=round(float(r[15]), 2)) if r[15] > 0 else {}); G.node(f'{n}_{i + 1:03d}', floors[face_of(M[:3, 3])], mesh=made[k], extras=ex, **trs(M)); n_t += 1
    place = G.node('place')
    for n, p in U.items():
        if n in ('cab', 'cabdoor'): continue
        for m, q in (split_ring(p) if n == 'ground_ring' else {dict(ground_f4='ground_4', ground_f5='ground_5', ground_corner='corners', shell='hall_shell').get(n, n): p}).items(): G.node(m, place, mesh=G.mesh(m, G.prims(q), asset=m))
    c = G.prims(U['cab']); d = G.prims(U['cabdoor']); cab = G.node('lift_cab', mesh=G.mesh('lift_cab', c, asset='lift_cab'), **trs(move(LIFT['x'], LIFT['y'], -H + .15))); dm = G.mesh('lift_door', d, asset='lift_door')
    for side, y in (('a', -1.1), ('b', 1.1)):
        for e, M in ((1, move(-.8, y, 0)), (2, move(.8, y, 0) @ np.diag([-1., -1., 1., 1.]))): G.node(f'lift_door_{side}{e}', cab, mesh=dm, **trs(M))
    t = G.prims(layout.make('tram', 0)); p, a = ring_xyz(2 * SIDE, -8., 0.); M = np.eye(4); M[:3, :3] = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1.]]); M[:3, 3] = p; G.node('tram', mesh=G.mesh('tram', t, asset='tram'), **trs(M)); lost = G.node('lost_things')
    for i, q in enumerate(json.load(open(RT / 'data/lost.json'))):
        if q['a'] not in MESH: MESH[q['a']] = G.mesh(TITLE[q['a']], G.prims(layout.make(q['a'], 0)), asset=TITLE[q['a']])
        ax = C3 @ np.array(q['ax']); G.node(f'lost_{i + 1:03d}', lost, mesh=MESH[q['a']], translation=np.round(C3 @ q['p'], 3).tolist(), extras=dict(asset=TITLE[q['a']], axis=np.round(ax, 3).tolist(), turns_per_minute=q['w'], phase=q['f']))
    d = C3 @ SUN; from scipy.spatial.transform import Rotation; z = d; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); G.j['extensions'] = dict(KHR_lights_punctual=dict(lights=[dict(name='sun', type='directional', color=[1., .80, .55], intensity=60.)])); G.ext.add('KHR_lights_punctual'); G.node('sun', rotation=np.round(Rotation.from_matrix(np.stack([x, np.cross(z, x), z], 1)).as_quat(), 6).tolist(), translation=np.round(d * 260, 2).tolist(), extensions=dict(KHR_lights_punctual=dict(light=0)))
    z = G.write(OUT / 'sixth_floor.glb'); J = G.j; cnt = lambda m: sum(J['accessors'][p['indices']]['count'] // 3 for p in J['meshes'][m]['primitives']); tri = sum(cnt(n['mesh']) for n in J['nodes'] if 'mesh' in n); print('map', round(z / 1e6, 1), 'MB  nodes', len(J['nodes']), 'meshes', len(J['meshes']), 'materials', len(J['materials']), 'triangles', tri, 'of one of each', sum(cnt(i) for i in range(len(J['meshes'])) if not J['meshes'][i]['name'].endswith('_lod1') and not J['meshes'][i]['name'][-2:-1] == '_')); return tri
def props():
    tot = 0; L = {n: (lambda n=n: (layout.make(n, 0), layout.make(n, 1))) for n in layout.street.ALL}; L['cab'] = lambda: (works.cab(), None); L['cabdoor'] = lambda: (works.cabdoor(), None); rows = []
    for n, f in L.items():
        a, b = f(); G = Gltf(True); t = TITLE.get(n, n); p0 = G.prims(a); q = trs(move(0, 0, 0)) and {}; G.node(t, mesh=G.mesh(t, p0, (.86, .70, .44) if t not in ('sedan', 'wagon', 'van', 'boat') else (.42, .16, .10)))
        tri = lambda p: sum(G.j['accessors'][x['indices']]['count'] // 3 for _, _, x in p); r = [t, tri(p0)]
        if b is not None and not n.startswith('f_'):
            p1 = G.prims(b)
            if tri(p1) < tri(p0) * .9: G.mesh(t + '_lod1', p1, (.86, .70, .44)); r.append(tri(p1)); Q = Gltf(True); Q.node(t + '_lod1', mesh=Q.mesh(t + '_lod1', Q.prims(b), (.86, .70, .44) if t not in ('sedan', 'wagon', 'van', 'boat') else (.42, .16, .10))); Q.write(OUT / f'props/{t}_lod1.gltf'); G.j['meshes'].pop()
        G = Gltf(True); p0 = G.prims(a); G.node(t, mesh=G.mesh(t, p0, (.86, .70, .44) if t not in ('sedan', 'wagon', 'van', 'boat') else (.42, .16, .10))); G.write(OUT / f'props/{t}.gltf'); P = np.concatenate([x[0] for x in a.arrays().values()]); r.insert(1, [round(float(v), 1) for v in np.ptp(P, axis=0)[[0, 2, 1]]]); rows.append(r)
    json.dump(rows, open(RT / 'game/props.json', 'w')); print('props', len(rows), round(sum(f.stat().st_size for f in (OUT / 'props').iterdir()) / 1e6, 1), 'MB')
if __name__ == '__main__':
    W = sys.argv[1:] or ['textures', 'map', 'props']
    if 'textures' in W: textures()
    if 'map' in W: world()
    if 'props' in W: props()
