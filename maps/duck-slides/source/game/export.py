"""python game/export.py [reduce] [textures] [halls] [duck] [solid] [light] [scene]      the pools as glTF for games, Y up, metres -> game/out
one file for every hall, the duck and the ring by themselves.  Blender x, y, z -> glTF x, z, -y"""
import json, pathlib, struct, subprocess, sys, numpy as np, cv2
RT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(RT), str(RT / 'game')]; import os; os.chdir(RT); DST = RT / 'game/out'; WK = RT / 'game/work'; [d.mkdir(parents=True, exist_ok=True) for d in (DST / 'textures', DST / 'light', DST / 'ride', WK)]
import scene as SC; from kit import MATS; C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); NAMES = list(MATS); LAY = SC.LAY
HALL = dict(h0=('small_pool', 'The small pool'), h1=('same_pool', 'The same pool, four times as large'), h2=('knot', 'The knot of slides'), h3=('pillars', 'The dark hall'), h4=('six_pools', 'Water on six sides'), h5=('mist', 'The hall with its own weather'), h6=('sea', 'The sea'), h7=('yellow_rooms', 'Inside'))
KEEP = dict(room=.34, things=.5, face=.42, windows=.5, posts=.30, cables=.4, pipe=.30, mine=.42, climb=.42, blue=.5, toy=.55, inlet=.5, ghost=.4, exit=.45, panelrim=.25, ring=.5, poollamp=.5, troffer=.2, hole=.5, swirl=.5, glass=.2, skyglass=.2, winglass=.3, panel=.3, panels=.5)
ONLY = [h for h in HALL if not os.environ.get('HALLS') or h in os.environ['HALLS'].split()]
def keep(n): return max(((len(k), v) for k, v in KEEP.items() if n.startswith(k)), default=(0, .5))[1]
_G = {}
def geo(h):
    import pack
    if h not in _G: _G[h] = pack.fix(h, json.load(open(f'data/{h}/geo.json')))
    return _G[h], np.load(f'data/{h}/geo.npz')
def lightof(h):
    import pack; J, D = geo(h); I = np.load(f'data/{h}/bake_in.npz'); L = np.zeros((len(D['P']), 4, 3), np.float32); go = pack.smoother(I['P'], I['N'], I['F'], J['par']['size']); on = []
    for k in range(4):
        p = pathlib.Path(f'data/{h}/bk_g{k}.npz')
        if p.exists(): v = np.nan_to_num(np.load(p)['mesh'].astype(np.float32)); assert len(v) == len(I['ix']), (h, k); L[I['ix'], k] = go(v, 2); on.append(k)
    return L, on
def reduce():
    for h in ONLY:
        J, D = geo(h); L, on = lightof(h); np.savez(WK / f'{h}_light.npz', L=L.astype(np.float16), on=on); P, N, C, F = D['P'], D['N'], D['C'], D['F']; sz = J['par']['size']; lg = np.log2(L[:, on].mean(-1) + .02) / 8; A = np.hstack([N, C[:, :3] / 255., lg]).astype(np.float32); O = []; I = np.zeros(len(F) * 3, np.uint32)
        for o in J['objects']:
            a, n = o['i']; I[a:a + n] = F[a // 3:(a + n) // 3].ravel(); k = keep(o['name']) * (.8 if h in ('h2', 'h4') else 1.); O.append(dict(name=o['name'], look=o['look'], v=o['v'], i=o['i'], target=int(n * (1. if o['look'] in ('duck', 'raft') else k) / 3) * 3, err=1., sloppy=True, flags=[], w=[*[.30] * 3, *[.25] * 3, *[0. if o['look'] == 'emit' else .9] * len(on)]))
        P.astype('<f4').tofile(WK / 'p.bin'); A.tofile(WK / 'a.bin'); I.tofile(WK / 'i.bin'); json.dump(dict(na=A.shape[1], objects=O), open(WK / 'in.json', 'w')); subprocess.run(['node', 'game/reduce.mjs'], check=True, stdout=open(WK / f'reduce_{h}.txt', 'w')); (WK / 'o.bin').replace(WK / f'{h}_o.bin'); (WK / 'o.json').replace(WK / f'{h}_o.json'); print(h, open(WK / f'reduce_{h}.txt').read().splitlines()[-1], 'of', len(F), flush=True)
def textures():
    S = 1024; c, r = (np.fromfile(f'tex/{k}.bin', np.uint8).reshape(len(LAY), S, S, 4) for k in ('color', 'normal')); T = DST / 'textures'; J = lambda n, a, q=90: cv2.imwrite(str(T / n), a, [cv2.IMWRITE_JPEG_QUALITY, q])
    for i, n in enumerate(LAY):
        a, b = c[i], r[i]; J(f'{n}_color.jpg', a[..., 2::-1]); xy = b[..., :2] / 127.5 - 1; z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), .05, 1)); J(f'{n}_normal.jpg', np.round((np.dstack([z, xy[..., 1], xy[..., 0]]) * .5 + .5) * 255).astype(np.uint8)); J(f'{n}_orm.jpg', np.dstack([np.full_like(a[..., 3], 0), a[..., 3], b[..., 3]]))
    # eight by eight glazed tiles, the way the renderer of the film draws them
    k = 8; g = np.random.default_rng(6); y, x = np.mgrid[0:S, 0:S] / S * k; ix, iy = x.astype(int), y.astype(int); fx, fy = x % 1, y % 1; q = g.random((k, k, 3))[iy, ix]
    for n, gw, col, ro in (('tile', .020, (.84, .85, .835), .08), ('deck', .045, (.72, .70, .645), .30)):
        ex, ey = np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy); ss = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); t = ss(ex, gw, gw + .03) * ss(ey, gw, gw + .03); al = np.array(col) * (.94 + .09 * q[..., :1]); al = al * t[..., None] + np.array([.60, .59, .55]) * .8 * (1 - t[..., None]); sr = np.where(al <= .0031308, al * 12.92, 1.055 * al ** (1 / 2.4) - .055); bx = (1 - ss(ex, gw, gw + .075)) * np.sign(fx - .5) * .5 * t + (q[..., 1] - .5) * .02; by = (1 - ss(ey, gw, gw + .075)) * np.sign(fy - .5) * .5 * t + (q[..., 2] - .5) * .02; nz = np.sqrt(np.maximum(1 - bx * bx - by * by, .05)); J(f'{n}_color.jpg', (sr[..., ::-1] * 255).round().astype(np.uint8)); J(f'{n}_normal.jpg', ((np.dstack([nz, -by, bx]) * .5 + .5) * 255).round().astype(np.uint8)); J(f'{n}_orm.jpg', (np.dstack([0 * t, ro * t + .8 * (1 - t), .55 + .45 * t]) * 255).round().astype(np.uint8))
    print('textures', len(list(T.iterdir())), round(sum(f.stat().st_size for f in T.iterdir()) / 1e6, 1), 'MB')
class Gltf:
    def __init__(s, name, table): s.b = bytearray(); s.table = table; s.j = dict(asset=dict(version='2.0', generator='Duck Slides', copyright='CC BY 4.0, totokim222111, github.com/totokim222111/backrooms-maps'), scene=0, scenes=[dict(name=name, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=[], textures=[]); s.mat, s.tex, s.ext = {}, {}, set(); s.tri = s.ver = 0
    def view(s, d, target=None): s.b += b'\0' * (-len(s.b) % 4); v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); v.update(dict(target=target) if target else {}); s.b += d; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, t, idx=False, norm=False):
        ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[a.dtype.name]; q = dict(bufferView=s.view(a.tobytes(), 34963 if idx else 34962), componentType=ct, count=len(a), type=t); q.update(dict(normalized=True) if norm else {})
        if t == 'VEC3' and ct == 5126: q['min'], q['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def texture(s, f):
        if f not in s.tex: p = DST / 'textures' / f; s.j['images'].append(dict(name=p.stem, mimeType='image/jpeg', bufferView=s.view(p.read_bytes()))); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1, name=p.stem)); s.tex[f] = len(s.j['textures']) - 1
        return dict(index=s.tex[f])
    def material(s, k, look, lamp=None):
        key = k + (lamp or '');
        if key in s.mat: return s.mat[key]
        pbr = dict(baseColorFactor=[1., 1, 1, 1], metallicFactor=0., roughnessFactor=.5); M = dict(name=key, pbrMetallicRoughness=pbr, extras=dict(look=look, surface=k)); t = s.table[MATS.index(k)]; col = t['col']; M['extras'].update(layer=LAY[t['layer']], size=t['tile'], color=col, rough=t['rough'], metal=t['metal'], bump=t['bump'])
        if look == 'emit': pbr['baseColorFactor'] = [.05, .05, .05, 1]; M.update(emissiveFactor=[1., 1., 1.], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=6.))); s.ext.add('KHR_materials_emissive_strength')
        elif k in ('gel', 'gelin'): pbr.update(roughnessFactor=.16); M['doubleSided'] = False
        elif k in ('duck', 'raft'): pbr.update(roughnessFactor=.24 if k == 'duck' else .18)
        elif k in ('tile', 'tileuv', 'deck'): n = 'deck' if k == 'deck' else 'tile'; pbr.update(baseColorTexture=s.texture(n + '_color.jpg'), metallicRoughnessTexture=s.texture(n + '_orm.jpg'), roughnessFactor=1.); M['normalTexture'] = dict(**s.texture(n + '_normal.jpg'), scale=1.)
        else:
            lay = LAY[t['layer']]; pbr.update(baseColorFactor=[*(min(1., c * (.85 if lay == 'fine' else 1.)) for c in col), 1.], metallicFactor=float(k == 'steel'), roughnessFactor=1. if t['rough'] < 0 else float(min(1, t['rough'] * 1.1)), baseColorTexture=s.texture(lay + '_color.jpg')); M['normalTexture'] = dict(**s.texture(lay + '_normal.jpg'), scale=float(min(t['bump'], 1.5)))
            if t['rough'] < 0: pbr['metallicRoughnessTexture'] = s.texture(lay + '_orm.jpg')
        s.j['materials'].append(M); s.mat[key] = len(s.j['materials']) - 1; return s.mat[key]
    def node(s, name, up=None, **k): s.j['nodes'].append(dict(name=name, **k)); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if up is None else s.j['nodes'][up].setdefault('children', [])).append(i); return i
    def prim(s, A, F, mat, look, slots, lamp=None):
        P, N, U, C, Q, L = A; f, a = F.ravel(), np.zeros(F.size, int); planar = look == 'std' and mat not in ('tileuv', 'sign'); t = s.table[MATS.index(mat)]['tile'] * (8 if mat in ('tile', 'deck', 'tileuv') else 1)
        if planar: fn = np.abs(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); a = np.repeat(fn.argmax(1), 3)
        u, i = np.unique(f.astype(np.int64) * 3 + a, return_inverse=True); i = i.reshape(-1); f, a = u // 3, u % 3; p = P[f]; n = N[f] @ C3.T; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; n[np.linalg.norm(n, axis=1) < .5] = [0, 1, 0]
        at = dict(POSITION=s.acc((p @ C3.T).astype(np.float32), 'VEC3'), NORMAL=s.acc(n.astype(np.float32), 'VEC3')); c = C[f].copy(); gel = look == 'gel'; col = np.asarray(s.table[MATS.index(mat)]['col'])
        if planar: q = p / t; uv = np.where((a == 0)[:, None], q[:, [1, 2]], np.where((a == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); at['TEXCOORD_0'] = s.acc(np.c_[uv[:, 0], -uv[:, 1]].astype(np.float32), 'VEC2')
        elif look != 'emit': uv = U[f] / (t if mat == 'tileuv' else 1.); at['TEXCOORD_0'] = s.acc(np.c_[uv[:, 0], -uv[:, 1] if not gel else uv[:, 1]].astype(np.float32), 'VEC2')
        wet = c[:, 3].copy(); c[:, 3] = 255; at['COLOR_0'] = s.acc(c.astype(np.uint8), 'VEC4', norm=True)
        if gel or mat in ('deck', 'pile'): at['_WET'] = s.acc(np.c_[wet, Q[f], np.zeros(len(f), np.uint8)].astype(np.uint8), 'VEC4')                # water on it, speed x 8, 64 + 16 log2(size)
        for g, k in enumerate(slots): l = np.asarray(L[f, k]).astype(np.float64); m = l.max(1); e = np.clip(np.ceil(np.log2(np.maximum(m, 1e-9))), -120, 120); at[f'_LIGHT{g}'] = s.acc(np.c_[np.clip(np.round(l / (2. ** e)[:, None] * 255), 0, 255), np.where(m < 1e-9, 0, e + 128)].astype(np.uint8), 'VEC4')
        s.tri += len(i) // 3; s.ver += len(u); return dict(attributes=at, indices=s.acc(i.astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True), material=s.material(mat, look, lamp))
    def mesh(s, name, pr, **ex): s.j['meshes'].append(dict(name=name, primitives=pr, **(dict(extras=ex) if ex else {}))); return len(s.j['meshes']) - 1
    def write(s, f):
        s.b += b'\0' * (-len(s.b) % 4); s.j['buffers'][0] = dict(byteLength=len(s.b)); s.j.update(dict(extensionsUsed=sorted(s.ext)) if s.ext else {}); [s.j.pop(k) for k in ('images', 'textures', 'samplers', 'materials') if k in s.j and not s.j[k]]
        j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); print(f'{f.name:26} {f.stat().st_size / 1e6:6.1f} MB  nodes {len(s.j["nodes"])} materials {len(s.j.get("materials", []))} points {s.ver} triangles {s.tri}', flush=True)
LAMPN = {0: 'lamp_panel', 1: 'lamp_pool', 3: 'lamp_warm'}
def halls():
    for h, (name, _) in ((h, HALL[h]) for h in ONLY):
        J, D = geo(h); q = np.load(WK / f'{h}_light.npz'); L, on = q['L'], [int(x) for x in q['on']]; I = np.fromfile(WK / f'{h}_o.bin', '<u4'); rg = json.load(open(WK / f'{h}_o.json')); g = Gltf(name, J['mats']); A = (D['P'], D['N'], D['U'], D['C'], D['Q'], L); M = D['M']; seen = {}
        for o, (a, n) in zip(J['objects'], rg):
            if o['look'] in ('duck', 'raft') or o['name'] in ('toyraft', 'lid') or not n: continue
            F = I[a:a + n].reshape(-1, 3).astype(np.int64); m = M[F[:, 0]]; look = o['look']; k = seen[o['name']] = seen.get(o['name'], -1) + 1; ex = {x: o[x] for x in ('link', 'em', 'k') if o.get(x)}; mv = 'over' if h == 'h5' and o['name'] == 'mine' and o['lo'][1] >= 299 else o['move']; ex.update(dict(move=mv) if mv else {})
            g.node(f"{o['name']}_{k}", mesh=g.mesh(o['name'], [g.prim(A, F[m == i], NAMES[i], look, [] if look == 'emit' or not o['bake'] else on, LAMPN.get(o['em']) if look == 'emit' else None) for i in np.unique(m)], **ex))
        g.write(DST / f'{name}.glb')
def duck():
    """the duck, one metre long, with its paint in the vertex colours, and the ring"""
    import things as Q; T = geo('h0')[0]['mats']; d = Q.duck(200); P = d['P']; C = np.zeros((len(P), 4)); b = d['C'][:, 3:4] / 255.; C[:, :3] = np.array([.94, .585, .022]) * (1 - b) + np.array([.90, .215, .012]) * b; e = np.stack([np.abs(P[:, 1]) - .108, (P[:, 2] - .700) * .80], 1); r = np.linalg.norm(e, axis=1) / .036; k = np.clip((1.02 - r) / .05, 0, 1) * (P[:, 0] > .25); C[:, :3] = C[:, :3] * (1 - k[:, None]) + .01 * k[:, None]; h = np.linalg.norm(e - np.stack([.008 * np.sign(P[:, 1]), np.full(len(P), .0125)], 1), axis=1) / .0105; k = np.clip((1.04 - h) / .1, 0, 1) * (P[:, 0] > .25); C[:, :3] = C[:, :3] * (1 - k[:, None]) + .85 * k[:, None]; C[:, 3] = 1
    for n, m in (('duck', {**d, 'C': np.round(C * 255).astype(np.uint8)}), ('ring', Q.raft())):
        g = Gltf(n, T); A = (m['P'], m['N'], m['U'], m['C'], m['Q'], None); g.node(n, mesh=g.mesh(n, [g.prim(A, m['F'][m['M'][m['F'][:, 0]] == i], NAMES[i], 'duck' if NAMES[i] == 'duck' else 'raft' if NAMES[i] == 'raft' else 'std', []) for i in np.unique(m['M'])])); g.write(DST / f'{n}.glb')
def solid():
    """plain shapes to stand on and to run into: walls, floors, pillars, slides; the names end in -colonly"""
    for h, (name, _) in ((h, HALL[h]) for h in ONLY):
        J, D = geo(h); P, F = D['P'], D['F']; O = []; I = np.zeros(len(F) * 3, np.uint32); ob = [o for o in J['objects'] if o['look'] in ('std', 'gel') and o['name'] not in ('swirl', 'lid', 'panelrim', 'ring', 'cables')]
        for o in ob: a, n = o['i']; I[a:a + n] = F[a // 3:(a + n) // 3].ravel(); O.append(dict(name=o['name'], look=o['look'], v=o['v'], i=o['i'], target=max(int(n * (.012 if o['look'] == 'std' else .06) / 3) * 3, 36), err=.04, sloppy=True, flags=[], w=[]))
        P.astype('<f4').tofile(WK / 'p.bin'); np.zeros((len(P), 0), np.float32).tofile(WK / 'a.bin'); I.tofile(WK / 'i.bin'); json.dump(dict(na=0, objects=O), open(WK / 'in.json', 'w')); subprocess.run(['node', 'game/plain.mjs'], check=True, stdout=open(WK / f'solid_{h}.txt', 'w')); X = np.fromfile(WK / 'o.bin', '<u4'); rg = json.load(open(WK / 'o.json')); g = Gltf(name + '_collision', J['mats']); seen = {}
        for o, (a, n) in zip(ob, rg):
            f = X[a:a + n].astype(np.int64); u, i = np.unique(f, return_inverse=True)
            if len(u) < 3: continue
            k = seen[o['name']] = seen.get(o['name'], -1) + 1; g.tri += len(i) // 3; g.ver += len(u); g.node(f"{o['name']}_{k}-colonly", mesh=g.mesh(o['name'], [dict(attributes=dict(POSITION=g.acc((P[u] @ C3.T).astype(np.float32), 'VEC3')), indices=g.acc(i.reshape(-1).astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True))]))
        g.write(DST / f'{name}_collision.glb')
def light():
    """the grids of light in the air, turned to glTF axes"""
    out = {}
    for h, (name, _) in HALL.items():
        J = json.load(open(f'web/pack/{h}/pack.json')); wx, hy, _z = J['air']; A = np.memmap(f'web/pack/{h}/air.bin', '<f2', 'r').reshape(-1, hy, wx, 4); L = []; on = [int(x) for x in np.load(WK / f'{h}_light.npz')['on']]
        for i, v in enumerate(J['vol']): nx, ny, nz = v['n']; o, s = v['o'], v['s']; a = np.array(A[v['z']:v['z'] + nz * 28, :ny, :nx, :3]).reshape(4, 7, nz, ny, nx, 3)[on]; b = a.transpose(0, 1, 3, 2, 4, 5)[:, :, ::-1][:, [0, 1, 4, 5, 3, 2, 6]]; f = f'light/{name}{i or ""}.bin'; b.astype('<f2').tofile(DST / f); L.append(dict(file=f, size=[nx, nz, ny], origin=[round(float(q), 3) for q in (o[0], o[2], -(o[1] + (ny - 1) * s))], step=s))
        out[h] = L
    return out
if __name__ == '__main__':
    for a in sys.argv[1:] or ['reduce', 'textures', 'halls', 'duck', 'solid']: globals()[a]()
