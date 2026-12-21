"""python game/export.py [reduce] [textures] [ship] [dry] [far] [people]      the ship as glTF files for games, Y up, metres -> game/out
ship.glb       the hall with the pool, the passages, the cabin, everything that slides or swings as its own node
dry_ship.glb   the second ship: the same hall in yellow under office lamps, the lounge, the terrace
hull.glb       the liner from outside
passengers.glb the two figures
Blender x, y, z -> glTF x, z, -y"""
import json, pathlib, struct, subprocess, sys, numpy as np, cv2
RT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(RT), str(RT / 'game')]; DST = RT / 'game/out'; WK = RT / 'game/work'; [d.mkdir(parents=True, exist_ok=True) for d in (DST / 'textures', DST / 'light', WK)]
import mats; from kit import MATS; from dim import *
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); LAY = mats.LAYERS; NAMES = list(MATS); OUTN = 1024
GEO = lambda: (json.load(open(RT / 'data/geo.json')), np.load(RT / 'data/geo.npz'))
# how much of its triangles a thing may keep
KEEP = dict(hall=.26, vault=.42, cor=.24, corends=.10, cabin=.4, troffer=.14, lounge=.20, terrace=.30, ext=.42, extlamp=.30, chand=.5, chandglass=.8, chandlamp=.35, lampwall=.30, lamppool=.5, needle=1, leaf=1, man=.42, lady=.42, lounger=.4, piano=.5, door=.8, hatches=.8, ring=.7, outwall=.2, glass=.12, lounglass=1, corSlamp=.6, corXlamp=.6, corPlamp=.6)
def keep(n): return max(((len(k), v) for k, v in KEEP.items() if n.startswith(k)), default=(0, 1.))[1]
def reduce():
    J, D = GEO(); P, N, C, F = D['P'], D['N'], D['C'], D['F']; L = np.load(RT / 'data/light.npy', mmap_mode='r'); lg = np.log2(np.asarray(L[:, :6]).astype(np.float32).mean(-1) + .02) / 8; A = np.hstack([N, C[:, :3] / 255., lg]).astype(np.float32); O = []; I = np.zeros(len(F) * 3, np.uint32)
    for o in J['objects']: a, n = o['i']; I[a:a + n] = F[a // 3:(a + n) // 3].ravel(); small = o['look'] in ('emit', 'crystal') or o['name'] in ('man', 'lady'); O.append(dict(name=o['name'], look=o['look'], v=o['v'], i=o['i'], target=int(n * keep(o['name']) / 3) * 3, err=1., sloppy=True, flags=[], w=[*[.30] * 3, *[.25] * 3, *[0. if small else .9] * 6]))
    P.astype('<f4').tofile(WK / 'p.bin'); A.tofile(WK / 'a.bin'); I.tofile(WK / 'i.bin'); json.dump(dict(na=A.shape[1], objects=O), open(WK / 'in.json', 'w')); subprocess.run(['node', str(RT / 'game/reduce.mjs')], check=True, stdout=open(WK / 'reduce.txt', 'w')); print(open(WK / 'reduce.txt').read().splitlines()[-1])
def textures():
    c, r = (np.memmap(RT / f'tex/{k}.bin', np.uint8, 'r').reshape(len(LAY), 2048, 2048, 4) for k in ('color', 'normal')); T = DST / 'textures'; J = lambda n, a, q=88: cv2.imwrite(str(T / n), a, [cv2.IMWRITE_JPEG_QUALITY, q]); sm = lambda a: cv2.resize(a, (OUTN, OUTN), interpolation=cv2.INTER_AREA)
    for i, n in enumerate(LAY):
        a, b = sm(np.array(c[i])), sm(np.array(r[i])); J(f'{n}_color.jpg', a[..., 2::-1]); xy = b[..., :2] / 127.5 - 1; z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1), .05, 1)); J(f'{n}_normal.jpg', np.round((np.dstack([z, xy[..., 1], xy[..., 0]]) * .5 + .5) * 255).astype(np.uint8), 90); J(f'{n}_orm.jpg', np.dstack([np.full_like(a[..., 3], 255), a[..., 3], b[..., 3]])); J(f'{n}_height.jpg', b[..., 2])
    print('textures', len(list(T.iterdir())), round(sum(f.stat().st_size for f in T.iterdir()) / 1e6, 1), 'MB')
class Gltf:
    def __init__(s, name, yel=False): s.b = bytearray(); s.yel = yel; s.j = dict(asset=dict(version='2.0', generator='Level Water', copyright='CC BY 4.0, totokim222111, github.com/totokim222111/backrooms-maps'), scene=0, scenes=[dict(name=name, nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=[], textures=[]); s.mat, s.tex, s.ext = {}, {}, set(); s.tri = s.ver = 0
    def view(s, d, target=None): s.b += b'\0' * (-len(s.b) % 4); v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); v.update(dict(target=target) if target else {}); s.b += d; s.j['bufferViews'].append(v); return len(s.j['bufferViews']) - 1
    def acc(s, a, t, idx=False, norm=False):
        ct = {'float32': 5126, 'uint32': 5125, 'uint16': 5123, 'uint8': 5121}[a.dtype.name]; q = dict(bufferView=s.view(a.tobytes(), 34963 if idx else 34962), componentType=ct, count=len(a), type=t); q.update(dict(normalized=True) if norm else {})
        if t == 'VEC3' and ct == 5126: q['min'], q['max'] = a.min(0).astype(float).tolist(), a.max(0).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def texture(s, f):
        if f not in s.tex: p = DST / 'textures' / f; s.j['images'].append(dict(name=p.stem, mimeType='image/jpeg', bufferView=s.view(p.read_bytes()))); s.j['textures'].append(dict(sampler=0, source=len(s.j['images']) - 1, name=p.stem)); s.tex[f] = len(s.j['textures']) - 1
        return dict(index=s.tex[f])
    def material(s, k, look):
        if k in s.mat: return s.mat[k]
        pbr = dict(baseColorFactor=[1., 1, 1, 1], metallicFactor=0., roughnessFactor=.5); M = dict(name=k, pbrMetallicRoughness=pbr, extras=dict(look=look)); T = {**mats.T, **(mats.YEL if s.yel else {})}
        def glow(c, e): M.update(emissiveFactor=list(c), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=e))); s.ext.add('KHR_materials_emissive_strength')
        if look == 'std':
            lay, tile, col, ro, me, bump = T[k]; M['extras'].update(layer=lay, tile=tile, color=list(col), bump=bump, **({} if ro is None else dict(roughness=ro))); pbr.update(baseColorFactor=[*(min(1., c) for c in col), 1.], metallicFactor=float(me), roughnessFactor=1. if ro is None else float(min(1, ro * 1.1)), baseColorTexture=s.texture(lay + '_color.jpg')); M['normalTexture'] = dict(**s.texture(lay + '_normal.jpg'), scale=float(min(bump, 1.5)))
            if ro is None: pbr['metallicRoughnessTexture'] = s.texture(lay + '_orm.jpg'); M['occlusionTexture'] = s.texture(lay + '_orm.jpg')
        elif look == 'pane': pbr.update(baseColorFactor=[.80, .92, .86, .16], roughnessFactor=.06); M.update(alphaMode='BLEND', doubleSided=True)
        elif look == 'roofglass': pbr.update(baseColorFactor=[.02, .022, .025, 1.], roughnessFactor=.07); M.update(doubleSided=True)
        elif look == 'crystal': pbr.update(baseColorFactor=[.95, .95, .93, .55], roughnessFactor=.03); M.update(alphaMode='BLEND'); glow((1., .84, .60), .9) if k == 'chandelier_crystal' else None
        elif look == 'wine': pbr.update(baseColorFactor=[.62, .34, .07, .85], roughnessFactor=.06); M.update(alphaMode='BLEND', doubleSided=True)
        elif look == 'emit': pbr.update(baseColorFactor=[.05, .05, .05, 1]); glow(*LAMP[k])
        s.j['materials'].append(M); s.mat[k] = len(s.j['materials']) - 1; return s.mat[k]
    def node(s, name, up=None, **k): s.j['nodes'].append(dict(name=name, **k)); i = len(s.j['nodes']) - 1; (s.j['scenes'][0]['nodes'] if up is None else s.j['nodes'][up].setdefault('children', [])).append(i); return i
    def prim(s, P, N, C, M, L, F, mat, look, slots, picture=True):
        f, a = F.ravel(), np.zeros(F.size, int)
        if look == 'std': t = ({**mats.T, **(mats.YEL if s.yel else {})})[mat][1]; fn = np.abs(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); a = np.repeat(fn.argmax(1), 3)       # laid on from three sides, each triangle from the side it faces
        u, i = np.unique(f.astype(np.int64) * 3 + a, return_inverse=True); i = i.reshape(-1); f, a = u // 3, u % 3; p = P[f]; n = N[f] @ C3.T; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; n[np.linalg.norm(n, axis=1) < .5] = [0, 1, 0]
        at = dict(POSITION=s.acc((p @ C3.T).astype(np.float32), 'VEC3'), NORMAL=s.acc(n.astype(np.float32), 'VEC3'))
        if look == 'std': q = p / t; uv = np.where((a == 0)[:, None], q[:, [1, 2]], np.where((a == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); at['TEXCOORD_0'] = s.acc(np.c_[uv[:, 0], -uv[:, 1]].astype(np.float32), 'VEC2'); at['COLOR_0'] = s.acc(np.c_[C[f][:, :3], np.full(len(f), 255, np.uint8)].astype(np.uint8), 'VEC4', norm=True)
        for g, k in enumerate(slots): l = np.asarray(L[f, k]).astype(np.float64); m = l.max(1); e = np.clip(np.ceil(np.log2(np.maximum(m, 1e-9))), -120, 120); at[f'_LIGHT{g}'] = s.acc(np.c_[np.clip(np.round(l / (2. ** e)[:, None] * 255), 0, 255), np.where(m < 1e-9, 0, e + 128)].astype(np.uint8), 'VEC4')
        s.tri += len(i) // 3; s.ver += len(u); return dict(attributes=at, indices=s.acc(i.astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True), material=s.material(mat, look))
    def mesh(s, name, pr, **ex): s.j['meshes'].append(dict(name=name, primitives=pr, **(dict(extras=ex) if ex else {}))); return len(s.j['meshes']) - 1
    def write(s, f):
        s.b += b'\0' * (-len(s.b) % 4); s.j['buffers'][0] = dict(byteLength=len(s.b)); s.j.update(dict(extensionsUsed=sorted(s.ext)) if s.ext else {}); [s.j.pop(k) for k in ('images', 'textures', 'samplers', 'materials') if k in s.j and not s.j[k]]
        j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b)); print(f'{f.name:18} {f.stat().st_size / 1e6:6.1f} MB  nodes {len(s.j["nodes"])} materials {len(s.j.get("materials", []))} points {s.ver} triangles {s.tri}')
LAMP = dict(lamp_wall=((1., .70, .36), 9.), lamp_pool=((.55, 1., .93), 22.), lamp_chandelier=((1., .80, .52), 46.), lamp_passage=((1., .80, .50), 7.), lamp_tube=((1., .93, .70), 5.5), lamp_stern=((1., .88, .60), 5.), lamp_porthole=((1., .72, .38), 6.))
def lampname(o): return {0: 'lamp_passage' if o['zone'] == 'cor' else 'lamp_stern' if o['zone'] == 'stern' else 'lamp_porthole' if o['zone'] == 'ext' else 'lamp_wall', 1: 'lamp_pool', 2: 'lamp_chandelier', 5: 'lamp_tube'}[o['em']]
class Src:
    def __init__(s): s.J, D = GEO(); s.P, s.N, s.C, s.M = (D[k] for k in 'PNCM'); s.L = np.load(RT / 'data/light.npy', mmap_mode='r'); s.I = np.fromfile(WK / 'o.bin', '<u4'); s.rg = json.load(open(WK / 'o.json'))
    def prims(s, g, o, slots):
        k = s.J['objects'].index(o); a, n = s.rg[k]; F = s.I[a:a + n].reshape(-1, 3).astype(np.int64); look = o['look']; A = (s.P, s.N, s.C, s.M, s.L)
        if look == 'std': m = s.M[F[:, 0]]; return [g.prim(*A, F[m == i], NAMES[i], 'std', slots) for i in np.unique(m)]
        return [g.prim(*A, F, {'emit': lampname(o) if look == 'emit' else '', 'pane': 'window', 'roofglass': 'roof_glass', 'crystal': 'chandelier_crystal' if o['name'] == 'chandglass' else 'glass', 'wine': 'wine'}[look], look, [])]
    def get(s, n): return next(o for o in s.J['objects'] if o['name'] == n)
def objs(t, name):
    """where a moving thing stands at a moment of the film: 3 x 4, film axes -> 4 x 4 for glTF, by columns"""
    S = json.load(open(RT / 'data/story.json')); O = np.memmap(RT / 'data/objs.bin', '<f4', 'r').reshape(-1, len(S['objs']), 12); m = np.eye(4); m[:3] = O[int(t * 24), S['objs'].index(name)].reshape(3, 4); G = np.eye(4); G[:3, :3] = C3; m = G @ m @ G.T; return [float(x) for x in m.T.round(5).ravel()]
HOOK = lambda y: (C3 @ np.array([0, y, 34.])).tolist()
def ship():
    s = Src(); g = Gltf('ship'); H = [0, 1, 2, 3, 4]; top = {}
    for z in ('hall', 'passages', 'moving'): top[z] = g.node(z)
    for o in s.J['objects']:
        n = o['name']
        if o['only'] == 2 or o['zone'] == 'ext' or o['zone'] == 'stern' or n in ('man', 'lady') or o['zone'] == 'dyn' or n in ('needle', 'leafL', 'leafR', 'outwall'): continue
        c = o['zone'] == 'cor'; g.node(n, top['passages' if c else 'hall'], mesh=g.mesh(n, s.prims(g, o, [] if o['look'] != 'std' else [0] if c else H)))
    mv = top['moving']; M = {n: g.mesh(t, s.prims(g, s.get(n), H if n in ('needle', 'leafL', 'leafR') else [])) for n, t in dict(needle='clinometer_needle', leafL='great_door_left', leafR='great_door_right', chand='chandelier', chandglass='chandelier_drops', chandlamp='chandelier_lamps', door='door', doorglass='door_window', hatches='hatch', hatchglass='hatch_window', lounger='deck_bed', table='table', coupe='glass', winebody='wine', piano='piano', ring='life_ring').items()}
    for k, y in enumerate(CHY): i = g.node(f'chandelier_{k}', mv, translation=HOOK(y)); [g.node(f'chandelier_{k}_{b}', i, mesh=M[a]) for a, b in (('chand', 'frame'), ('chandglass', 'drops'), ('chandlamp', 'lamps'))]
    i = g.node('door_starboard', mv, matrix=objs(125, 'door')); g.node('door_starboard_leaf', i, mesh=M['door']); g.node('door_starboard_window', i, mesh=M['doorglass'])
    for k in range(11): i = g.node(f'hatch_{k}', mv, matrix=objs(230, f'hatch{k}')); g.node(f'hatch_{k}_leaf', i, mesh=M['hatches']); g.node(f'hatch_{k}_window', i, mesh=M['hatchglass'])
    for n, a, b, t in [(f'deck_bed_{k}', 'lounger', f'lounger{k}', 4.) for k in range(14)] + [('table', 'table', 'table0', 4.), ('piano', 'piano', 'piano', 4.)] + [(f'life_ring_{k}', 'ring', f'ring{k}', 20.) for k in range(4)]:
        m = objs(t, b)
        if abs(np.array(m[:12])).max() < 1e-6: print('  not there at', t, n); continue
        g.node(n, mv, mesh=M[a], matrix=m)
    i = g.node('glass', mv, matrix=objs(4., 'coupe')); g.node('glass_bowl', i, mesh=M['coupe']); g.node('glass_wine', i, mesh=M['winebody'])
    import atrium; cc = np.asarray(atrium.clino()[2], float).ravel(); print('clinometer', cc); g.node('clinometer_needle', mv, mesh=M['needle'], translation=(C3 @ cc[:3]).tolist() if len(cc) >= 3 else [0, 0, 0])
    for n in ('leafL', 'leafR'): g.node(dict(leafL='great_door_left', leafR='great_door_right')[n], mv, mesh=M[n])
    g.node('outer_wall', mv, mesh=g.mesh('outer_wall', s.prims(g, s.get('outwall'), [0])), translation=(C3 @ np.array([0, 46.9, 0])).tolist())       # goes by outside the window of the cabin, 5 m to the next door
    g.write(DST / 'ship.glb')
def dry():
    s = Src(); g = Gltf('dry_ship', True); top = {z: g.node(z) for z in ('dry_hall', 'stern')}
    for o in s.J['objects']:
        n = o['name']; c = o['zone'] == 'stern'
        if not (c or o['zone'] == 'hall') or n in ('needle', 'leafL', 'leafR'): continue
        g.node('dry_' + n, top['stern' if c else 'dry_hall'], mesh=g.mesh('dry_' + n, s.prims(g, o, [] if o['look'] != 'std' else [0, 2] if c else [5])))
    for n, t in (('leafL', 'dry_great_door_left'), ('leafR', 'dry_great_door_right')): g.node(t, top['dry_hall'], mesh=g.mesh(t, s.prims(g, s.get(n), [5])))
    g.write(DST / 'dry_ship.glb')
def far(): s = Src(); g = Gltf('hull'); [g.node(n, mesh=g.mesh(n, s.prims(g, s.get(o), [0] if o == 'ext' else []))) for o, n in (('ext', 'hull'), ('extlamp', 'portholes'))]; g.write(DST / 'hull.glb')
def people(): s = Src(); g = Gltf('passengers'); [g.node(t, mesh=g.mesh(t, s.prims(g, s.get(n), []))) for n, t in (('man', 'passenger_man'), ('lady', 'passenger_lady'))]; g.write(DST / 'passengers.glb')
if __name__ == '__main__':
    for a in sys.argv[1:] or ['reduce', 'textures', 'ship', 'dry', 'far', 'people']: globals()[a]()
