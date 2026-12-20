"""python game/export.py [tex] [light] [glb] [people] [scene]     -> ../backrooms-maps/maps/the-hum
Blender/film axes (z up) become glTF axes: x, y, z -> x, z, -y.  Every surface carries two materials: 'heard' (photographed) and 'drawn' (painted), as KHR_materials_variants."""
import sys, json, gzip, struct, pathlib, shutil, os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np, cv2
H = pathlib.Path(__file__).resolve().parents[1]; OUT = pathlib.Path(os.environ.get('OUT', H / 'out')); A = sys.argv[1:]; do = lambda k: not A or k in A; sys.path.insert(0, str(H)); J = json.load(open(H / 'data/geo.json')); MAT = J['mat']
for d in ('textures', 'light', 'props', 'film', 'preview', 'source', 'waves'): (OUT / d).mkdir(parents=True, exist_ok=True)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); LUM = np.array([.0722, .7152, .2126])
rd = lambda n: cv2.imread(str(H / 'tex' / n), cv2.IMREAD_UNCHANGED)
def webp(name, im, q): ok, b = cv2.imencode('.webp', im, [cv2.IMWRITE_WEBP_QUALITY, q]); (OUT / f'textures/{name}.webp').write_bytes(b.tobytes()); print(name, im.shape, len(b) // 1024, 'KB')
if do('tex'):
    for k in ('wall', 'carpet', 'ceil'): webp(k + '_real', rd(k + '_real.png'), 92); webp(k + '_paint', rd(k + '_paint.png'), 92); webp(k + '_nrm', rd(k + '_nrm.png'), 96)
    for k in ('fig', 'hand', 'leg'): webp(k + '_real', rd(k + '_real.png'), 93); webp(k + '_paint', rd(k + '_paint.png'), 93)
    for k in ('motif', 'grunge'): webp(k, rd(k + '.png'), 101)
if do('light'):
    for g in J['groups']:
        q = np.fromfile(H / f'web/pack/light_{g}.bin', np.float16).reshape(-1, 4).astype(np.float32); n = int(round(len(q) ** .5)); x, ao = q[:, :3], q[:, 3]; m = np.maximum(x.max(1), 1e-6); e = np.ceil(np.log2(m * 256 / 255.)).astype(int); e = np.clip(e, -20, 20); k = 2. ** (8 - e); rng = np.random.default_rng(1)
        rgb = np.clip(np.floor(x * k[:, None] + rng.random(x.shape)), 0, 255).astype(np.uint8); pl = [rgb[:, 0], rgb[:, 1], rgb[:, 2], (e + 128).astype(np.uint8), np.clip(np.round(ao * 255), 0, 255).astype(np.uint8)]; raw = b''
        # value = byte * 2^(e - 8), stored exponent e + 128, so 2^(E - 136) as in main.js
        for p in pl: p = p.reshape(n, n); d = p.copy(); d[:, 1:] = p[:, 1:] - p[:, :-1]; raw += d.tobytes()
        b = gzip.compress(raw, 9, mtime=0); (OUT / f'light/{g}.gz').write_bytes(b); im = np.dstack([x.reshape(n, n, 3)[..., ::-1]]).astype(np.float32)[::-1]
        ok = cv2.imwrite(str(OUT / f'light/{g}.exr'), im, [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_ZIP]); print(g, n, len(b) >> 20, 'MB gz', ok, (OUT / f'light/{g}.exr').stat().st_size >> 20, 'MB exr')
class Glb:
    def __init__(s): s.b, s.n = [], 0; s.J = dict(asset=dict(version='2.0', generator='the-hum export.py', copyright='CC BY 4.0 totokim222111'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); s.ext = set()
    def view(s, raw, target=None): raw += b'\0' * (-len(raw) % 4); v = dict(buffer=0, byteOffset=s.n, byteLength=len(raw)); (v.update(target=target) if target else None); s.b.append(raw); s.n += len(raw); s.J['bufferViews'].append(v); return len(s.J['bufferViews']) - 1
    def acc(s, a, typ, target=34962, mm=False, norm=False):
        a = np.ascontiguousarray(a); ct = {'f4': 5126, 'u4': 5125, 'u2': 5123, 'u1': 5121}[a.dtype.str[1:]]; d = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if mm: d.update(min=a.reshape(len(a), -1).min(0).tolist(), max=a.reshape(len(a), -1).max(0).tolist())
        if norm: d['normalized'] = True
        s.J['accessors'].append(d); return len(s.J['accessors']) - 1
    def tex(s, im, kind='.jpg', q=90, name='', clamp=False):
        ok, b = cv2.imencode(kind, im, [cv2.IMWRITE_JPEG_QUALITY, q] if kind == '.jpg' else []); s.J['images'].append(dict(bufferView=s.view(b.tobytes()), mimeType='image/jpeg' if kind == '.jpg' else 'image/png', name=name)); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); return len(s.J['textures']) - 1
    def mat(s, **k): s.J['materials'].append(k); return len(s.J['materials']) - 1
    def node(s, **k): s.J['nodes'].append(k); return len(s.J['nodes']) - 1
    def save(s, f):
        if s.ext: s.J['extensionsUsed'] = sorted(s.ext)
        J = {k: v for k, v in s.J.items() if v != []}; J['buffers'] = [dict(byteLength=s.n)]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); body = b''.join(s.b); f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(body)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(body), 0x004E4942) + body); print(f.name, round(f.stat().st_size / 1e6, 1), 'MB', len(J['nodes']), 'nodes')
yup = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype('<f4')
def photo(k):
    """the colours the film's shader makes of the photograph"""
    c = lin(rd(k + '_real.png')[..., :3] / 255.); l = (c @ LUM)[..., None]; s, t = dict(wall=(.74, (1.25, 1.06, .98)), carpet=(.62, (1.50, 1.66, 1.75)), ceil=(1., (.96, 1.08, 1.12)))[k]; c = (l + (c - l) * s) * np.array(t)
    if k == 'ceil': c = c.mean((0, 1)) * .74 + c * .26
    return c
def tiles(c, bar, line=None):
    """four by four ceiling tiles with their T-bars, each turned another way. 2.4 m"""
    n = 512; t = cv2.resize(c.astype(np.float32), (n, n), interpolation=cv2.INTER_AREA); q = np.random.default_rng(3); o = np.vstack([np.hstack([np.rot90(t, int(q.integers(4))) * q.uniform(.90, 1.1) for _ in range(4)]) for _ in range(4)]); u = np.minimum(np.arange(4 * n) % n, n - 1 - np.arange(4 * n) % n) / n * .6; d = np.minimum(u[None], u[:, None]); m = (d < .012)[..., None]; o = np.where(m, np.array(bar), o * (1 - .6 * np.exp(-np.maximum(d - .012, 0) / .006))[..., None]); return o if line is None else np.where((abs(d - .012) < .0022)[..., None], np.array(line), o)
def wood(c0, seed, n=1024):
    q = np.random.default_rng(seed); g = np.zeros((n, n), np.float32)
    for w, a in ((9, .35), (40, .55), (140, .45), (420, .3)): x = q.standard_normal((6, w)).astype(np.float32); x = np.hstack([x, x[:, :4]]); g += a * cv2.resize(x, (int(n * (w + 4) / w), n), interpolation=cv2.INTER_CUBIC)[:, :n]
    g = np.clip(.5 + g * .22, 0, 1); return np.array(c0)[::-1] * 1.45 * (.5 + g)[..., None]
im8 = lambda c: np.clip(srgb(np.clip(c, 0, 1)) * 255 + .5, 0, 255).astype(np.uint8)
if do('glb'):
    G = Glb(); Z = np.load(H / 'data/geo.npz'); G.ext |= {'KHR_materials_variants', 'KHR_materials_unlit', 'KHR_materials_emissive_strength'}; G.J['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name='heard'), dict(name='drawn')])); T, real, drawn = {}, {}, {}
    half = lambda im: cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); UN = dict(KHR_materials_unlit={})
    for k in ('wall', 'carpet'):
        n = rd(k + '_nrm.png'); orm = np.dstack([np.zeros_like(n[..., 3]), n[..., 3], np.full_like(n[..., 3], 255)]); c, m, o, p = G.tex(im8(photo(k)), q=90, name=k), G.tex(half(n[..., :3]), '.png', name=k + '_normal'), G.tex(half(orm), q=88, name=k + '_orm'), G.tex(rd(k + '_paint.png')[..., :3], q=92, name=k + '_drawn')
        real[k] = G.mat(name=k, pbrMetallicRoughness=dict(baseColorTexture=dict(index=c), metallicRoughnessTexture=dict(index=o), metallicFactor=0.), normalTexture=dict(index=m)); drawn[k] = G.mat(name=k + '_drawn', pbrMetallicRoughness=dict(baseColorTexture=dict(index=p), metallicFactor=0., roughnessFactor=1.), extensions=UN)
    real['peel'], drawn['peel'] = real['wall'], drawn['wall']; c, p = G.tex(im8(tiles(photo('ceil'), (.40, .54, .60))), q=90, name='ceiling'), G.tex(im8(tiles(lin(rd('ceil_paint.png')[..., :3] / 255.) ** 1. * np.array([.25, .46, .62]), (.33, .56, .72), (.02, .06, .13))), q=92, name='ceiling_drawn'); real['ceil'] = G.mat(name='ceiling', pbrMetallicRoughness=dict(baseColorTexture=dict(index=c), metallicFactor=0., roughnessFactor=.9)); drawn['ceil'] = G.mat(name='ceiling_drawn', pbrMetallicRoughness=dict(baseColorTexture=dict(index=p), metallicFactor=0., roughnessFactor=1.), extensions=UN)
    for k, c0, pc, s in (('door', (.235, .118, .046), (.60, .345, .13), 1), ('frame', (.165, .082, .030), (.47, .26, .10), 2), ('base', (.130, .062, .022), (.42, .21, .085), 3)): w = G.tex(im8(wood(c0, s)), q=90, name='wood_' + k); real[k] = G.mat(name='wood_' + k, pbrMetallicRoughness=dict(baseColorTexture=dict(index=w), metallicFactor=0., roughnessFactor=.5)); drawn[k] = G.mat(name=f'wood_{k}_drawn', pbrMetallicRoughness=dict(baseColorFactor=[*lin(np.array(pc)).tolist(), 1], metallicFactor=0., roughnessFactor=1.), extensions=UN)
    for k, c0, pc, me, ro in (('metal', (.50, .45, .33), (.80, .70, .48), .6, .35), ('plate', (.52, .44, .28), (.90, .80, .55), 0., .4), ('paper', (.56, .48, .34), (.93, .86, .72), 0., .9), ('dark', (.02, .02, .02), (.1, .06, .03), 0., .9)): real[k] = G.mat(name=k, pbrMetallicRoughness=dict(baseColorFactor=[*c0, 1], metallicFactor=me, roughnessFactor=ro)); drawn[k] = G.mat(name=k + '_drawn', pbrMetallicRoughness=dict(baseColorFactor=[*lin(np.array(pc)).tolist(), 1], metallicFactor=0., roughnessFactor=1.), extensions=UN)
    real['lens'] = G.mat(name='lamp', pbrMetallicRoughness=dict(baseColorFactor=[.8, .75, .6, 1], metallicFactor=0., roughnessFactor=.4), emissiveFactor=[1., .92, .72], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=6.))); drawn['lens'] = G.mat(name='lamp_drawn', pbrMetallicRoughness=dict(baseColorFactor=[1., .92, .57, 1], metallicFactor=0., roughnessFactor=1.), extensions=UN)
    from dim import ROOM_Y
    DX = 2.4; HY = 15.6; HINGE = dict(north=(0, 6.06, -.14), east=(3.06, 0, -.14), west=(-3.06, 0, -.14), ceil=(0, -.06, 3.05)); lines = Glb(); lm = lines.mat(name='pencil', pbrMetallicRoughness=dict(baseColorFactor=[.02, .007, .002, 1], metallicFactor=0., roughnessFactor=1.), extensions=UN); lines.ext.add('KHR_materials_unlit'); tri = 0
    for g in J['groups']:
        P, N, U, W, F, M, C, I = (Z[f'{g}_{k}'] for k in 'PNUWFMCI'); pcs = J['groups'][g]['pieces']; fc = C[F[:, 0]] if len(C) == len(P) else C; kids = []
        at = dict(hall=(0, 0, 0), corr=(0, 0, 0), room=(DX, ROOM_Y, 0), slab=(0, 0, 0), door=(DX - .454, 15.7, 0))[g]; lkids = []
        for c in np.unique(fc):
            name = pcs[int(c)]; o = np.array(HINGE.get(name, (0, 0, 0)), float) if g == 'room' else np.zeros(3); prim = []
            for mi in np.unique(M[fc == c]):
                f = F[(fc == c) & (M == mi)]; used, inv = np.unique(f, return_inverse=True); m = MAT[int(mi)]; u = U[used].astype(np.float32); sc = dict(wall=1.6, peel=1.6, carpet=1.6, ceil=2.4).get(m, 1.)
                uv = np.stack([u[:, 0] / sc, 1 - u[:, 1] / sc], 1).astype('<f4'); w = np.stack([W[used][:, 0], 1 - W[used][:, 1]], 1).astype('<f4'); n = N[used].astype(np.float64); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; tri += len(f)
                prim.append(dict(attributes=dict(POSITION=G.acc(yup(P[used] - o), 'VEC3', mm=True), NORMAL=G.acc(yup(n), 'VEC3'), TEXCOORD_0=G.acc(uv, 'VEC2'), TEXCOORD_1=G.acc(w, 'VEC2')), indices=G.acc(inv.reshape(-1).astype('<u4'), 'SCALAR', 34963), material=real[m], extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=real[m], variants=[0]), dict(material=drawn[m], variants=[1])]))))
            G.J['meshes'].append(dict(name=f'{g}_{name}' if name else g, primitives=prim)); kids.append(G.node(name=f'{g}_{name}' if name else g + '_mesh', mesh=len(G.J['meshes']) - 1, translation=[float(o[0]), float(o[2]), float(-o[1])]))
            q = I[I[:, 7] == c]
            if len(q): L = np.stack([q[:, :3], q[:, 3:6]], 1).reshape(-1, 3) - o; lines.J['meshes'].append(dict(name=f'{g}_{name}' if name else g, primitives=[dict(attributes=dict(POSITION=lines.acc(yup(L), 'VEC3', mm=True)), mode=1, material=lm)])); lkids.append(lines.node(name=(f'{g}_{name}' if name else g + '_mesh') + '_lines', mesh=len(lines.J['meshes']) - 1, translation=[float(o[0]), float(o[2]), float(-o[1])]))
        nm = dict(hall='hall', corr='corridor', room='room', slab='leaf', door='door')[g]; tr = [float(at[0]), 0., float(-at[1])]
        if g == 'slab': tr = [60., 0., 0.]                                              # the leaf of the hollow lies beside the map, for copying
        for X, k in ((G, kids), (lines, lkids)): X.J['scenes'][0]['nodes'].append(X.node(name=nm, children=k, translation=tr, **({'extras': dict(use='copy this leaf: scene.json, hollow')} if g == 'slab' else {})))
    G.save(OUT / 'the_hum.glb'); lines.save(OUT / 'the_hum_lines.glb'); print(tri, 'triangles')
    # simple shapes to walk on and run into
    K = Glb(); B = [(c[0], c[1], c[2]) for c in J['coll'] if c[0] != 'slab']; from dim import HALL
    def box(name, a, b, par): a, b = np.array(a, float), np.array(b, float); v = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); f = np.array([0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]); K.J['meshes'].append(dict(name=name, primitives=[dict(attributes=dict(POSITION=K.acc(yup(v), 'VEC3', mm=True)), indices=K.acc(f.astype('<u2'), 'SCALAR', 34963))])); K.J['scenes'][0]['nodes'].append(K.node(name=f'{name}-colonly', mesh=len(K.J['meshes']) - 1))
    x0, x1, y0, y1 = (HALL[k] for k in ('x0', 'x1', 'y0', 'y1')); n = 0; box('floor', (x0 - .3, y0 - 8, -.2), (x1 + .3, y1 + 8, 0), 0); box('ceiling', (x0, y0, 2.7), (x1, y1, 2.9), 0)
    for a, b in (((x0 - .3, y0 - .3, 0), (x0, y1 + .3, 2.7)), ((x1, y0 - .3, 0), (x1 + .3, y1 + .3, 2.7)), ((x0, y1, 0), (x1, y1 + .3, 2.7)), ((x0, y0 - .3, 0), (-.6, y0, 2.7)), ((.6, y0 - .3, 0), (x1, y0, 2.7))): box(f'hall_outer_{n}', a, b, 0); n += 1
    for i, (g, a, b) in enumerate(B):
        if g == 'hall' and a[1] == 15.6 and a[0] < DX < b[0]: box('door_wall_left', a, (DX - .46, b[1], b[2]), 0); box('door_wall_right', (DX + .46, a[1], a[2]), b, 0); box('door_wall_top', (DX - .46, a[1], 2.06), (DX + .46, b[1], b[2]), 0); continue
        d = (DX, ROOM_Y, 0) if g == 'room' else (0, 0, 0); box(f'{g}_{i}', [p + q for p, q in zip(a, d)], [p + q for p, q in zip(b, d)], 0)
    K.save(OUT / 'the_hum_collision.glb')
if do('people'):
    M = json.load(open(H / 'web/pack/people.json')); B = (H / 'web/pack/people.bin').read_bytes(); get = lambda t, a, *s: np.frombuffer(B, t, a[1], a[0]).reshape(*s)
    for n, f in (('fig', 'walker'), ('hand', 'hand'), ('leg', 'leg'), ('ink', 'silent_one')):
        m = M[n]; K = Glb(); K.ext |= {'KHR_materials_variants', 'KHR_materials_unlit'} if n != 'ink' else {'KHR_materials_unlit'}; a = dict(POSITION=K.acc(yup(get('<f4', m['p'], -1, 3)), 'VEC3', mm=True)); nn = get('i1', m['n'], -1, 4)[:, :3].astype(float); nn[(nn ** 2).sum(1) < 1] = (0, 0, 1); a['NORMAL'] = K.acc(yup(nn / np.linalg.norm(nn, axis=1, keepdims=True)), 'VEC3'); pr = dict(attributes=a, indices=K.acc(get('<u4', m['f'], -1), 'SCALAR', 34963))
        if n == 'ink': pr['material'] = K.mat(name='ink', pbrMetallicRoughness=dict(baseColorFactor=[.004, .003, .002, 1], metallicFactor=0., roughnessFactor=1.), extensions=dict(KHR_materials_unlit={}))
        else:
            uv = get('<f4', m['uv'], -1, 2); a['TEXCOORD_0'] = K.acc(np.stack([uv[:, 0], 1 - uv[:, 1]], 1).astype('<f4'), 'VEC2'); K.J['extensions'] = dict(KHR_materials_variants=dict(variants=[dict(name='heard'), dict(name='drawn')])); r = K.mat(name=n, pbrMetallicRoughness=dict(baseColorTexture=dict(index=K.tex(rd(n + '_real.png')[..., :3], q=92)), metallicFactor=0., roughnessFactor=.65), doubleSided=True); p = K.mat(name=n + '_drawn', pbrMetallicRoughness=dict(baseColorTexture=dict(index=K.tex(rd(n + '_paint.png')[..., :3], q=92)), metallicFactor=0., roughnessFactor=1.), extensions=dict(KHR_materials_unlit={}), doubleSided=True); pr.update(material=r, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=r, variants=[0]), dict(material=p, variants=[1])])))
        K.J['meshes'].append(dict(name=f, primitives=[pr]))
        if n == 'fig':
            nb = m['nb']; R = get('<f4', m['bones'], -1, nb, 3, 4).astype(np.float64); S = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); Q = S @ R[..., :3] @ S.T; t = (S @ R[..., 3:])[..., 0]
            a['JOINTS_0'] = K.acc(get('u1', m['b'], -1, 4), 'VEC4'); w = get('u1', m['bw'], -1, 4).astype(np.float32); w /= w.sum(1, keepdims=True); j = get('u1', m['b'], -1, 4).copy(); j[w == 0] = 0; K.J['accessors'].pop(); a['JOINTS_0'] = K.acc(j, 'VEC4'); a['WEIGHTS_0'] = K.acc(w.astype('<f4'), 'VEC4')
            def quat(m):
                o = np.zeros((len(m), 4))
                for i, r in enumerate(m): q = np.array([[r[0, 0] - r[1, 1] - r[2, 2], 0, 0, 0], [r[0, 1] + r[1, 0], r[1, 1] - r[0, 0] - r[2, 2], 0, 0], [r[0, 2] + r[2, 0], r[1, 2] + r[2, 1], r[2, 2] - r[0, 0] - r[1, 1], 0], [r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1], r[0, 0] + r[1, 1] + r[2, 2]]]) / 3; v = np.linalg.eigh(q)[1][:, -1]; o[i] = v * (np.sign(v[3]) or 1)
                for i in range(1, len(o)): o[i] *= 1 if o[i] @ o[i - 1] > 0 else -1
                return o.astype('<f4')
            names = 'pelvis spine head uaL faL uaR faR thL shL ftL thR shR ftR'.split() if nb == 13 else [f'bone_{i}' for i in range(nb)]; J0 = [K.node(name=names[i]) for i in range(nb)]; ib = np.repeat(np.eye(4, dtype='<f4')[None], nb, 0).reshape(nb, 16); K.J['skins'] = [dict(joints=J0, inverseBindMatrices=K.acc(ib, 'MAT4', None))]; K.J['animations'] = []
            for nm, rows in (('walk', [*range(64), 0]), ('stand', [64, 64]), ('raise_hand', [*range(65, 97)])):
                tm = K.acc((np.arange(len(rows)) * (1.22 / 64 if nm == 'walk' else 1 / 24)).astype('<f4'), 'SCALAR', None, mm=True); sa, ch = [], []
                for b in range(nb): sa += [dict(input=tm, output=K.acc(t[rows, b].astype('<f4'), 'VEC3', None), interpolation='LINEAR'), dict(input=tm, output=K.acc(quat(Q[rows, b]), 'VEC4', None), interpolation='LINEAR')]; ch += [dict(sampler=2 * b, target=dict(node=J0[b], path='translation')), dict(sampler=2 * b + 1, target=dict(node=J0[b], path='rotation'))]
                K.J['animations'].append(dict(name=nm, samplers=sa, channels=ch))
            for b in range(nb): K.J['nodes'][J0[b]].update(translation=t[64, b].tolist(), rotation=quat(Q[64:65, b])[0].tolist())
            me = K.node(name=f, mesh=0, skin=0); K.J['scenes'][0]['nodes'] = [K.node(name='walker_root', children=J0), me]
        else: K.J['scenes'][0]['nodes'] = [K.node(name=f, mesh=0)]
        K.save(OUT / f'props/{f}.glb')
if do('scene'):
    man = json.load(open(H / 'web/pack/map.json')); man['coll'] = []; man['lamps'] = []; json.dump(man, open(OUT / 'light/map.json', 'w'), separators=(',', ':')); shutil.copy(H / 'web/pack/map.bin', OUT / 'light/map.bin'); shutil.copy(H / 'web/pack/people.bin', OUT / 'light/people.bin'); shutil.copy(H / 'web/pack/people.json', OUT / 'light/people.json')
    r3 = lambda v: [round(float(x), 3) + 0. for x in v]; gl = lambda v: r3((v[0], v[2], -v[1]))
    S = dict(title='The Hum', walker='the-hum', files=dict(map='the_hum.glb', collision='the_hum_collision.glb', lines='the_hum_lines.glb', walker='props/walker.glb', hand='props/hand.glb', leg='props/leg.glb', silent_one='props/silent_one.glb'), units='1 unit is 1 metre', up='Y in the glTF files. The numbers under viewer use z up: x, y, z -> glTF x, z, -y', sizes=dict(hall=dict(x=[-31.2, 31.2], z=[-58.8, 13.2], height=2.7), corridor=dict(x=[1.2, 3.6], z=[-59.1, -15.9], height=2.7), room=dict(x=[-.6, 5.4], z=[-65.4, -59.4], height=3.)), spawn=dict(position=[0, -10.5], comment='x, y with z up; looks along +y, glTF -z'),
        door=dict(node='door', origin=gl((2.4 - .454, 15.7, 0)), axis=[0, 1, 0], open=1.815), room=dict(comment='the four leaves have their origin on their hinge. Turn them to fold the room open', leaves=dict(room_north=dict(axis=[1, 0, 0], open=-3.1416), room_east=dict(axis=[0, 0, 1], open=-2.0595), room_west=dict(axis=[0, 0, 1], open=2.0595), room_ceil=dict(axis=[1, 0, 0], open=1.8151))),
        hollow=dict(comment='176 copies of the node leaf: viewer/the-hum/place.js, hollow(). 2 x 4 strips, 22 leaves each, hinged at 28.8 x 14.4 m', leaf=[28.8, 14.4], gap_open=30., gap_shut=.26), loop=dict(comment='going through the last doorway puts you back into the hall: subtract this', offset=[2.4, round(65.52 + .26 + 6.12 + 13.8, 3)]),
        sound=dict(module='waves/waves.js', shader='waves/waves.glsl', speed=3.2), light=dict(comment='TEXCOORD_1 of every mesh. <name>.exr: half float, linear, irradiance / pi. <name>.gz: the same with a contact term, for the viewer', sheets=dict(hall=4096, corr=2048, room=1024, slab=1024, door=512)), film=dict(module='film/story.js', sound='film/the_hum.m4a', seconds=173, fps=24),
        lamps=[gl(l[2:5]) for l in J['lamps'] if l[0] in ('hall', 'corr')], solids=[[c[0], r3(c[1]), r3(c[2])] for c in J['coll'] if c[0] != 'slab'])
    json.dump(S, open(OUT / 'scene.json', 'w'), indent=1); st = (H / 'web/story.js').read_text(encoding='utf8').replace("from './engine.js'", "from '../../../viewer/the-hum/engine.js'"); (OUT / 'film/story.js').write_text(st, encoding='utf8')
