"""export.py: the store for games, glTF 2.0, Y up, metres -> game/out
store_cell.glb    24 x 24 m that repeat for ever (floor, ceiling, shelves, signs). COLOR_0 tint, _LIGHT light of the ceiling lamps, _GLOW light of the strings and the village (both: value * value * 4)
display_cell.glb  the one with the round window and the snow village
toys.glb          every product once, simplified; toys.json: where each one stands in the two cells, with its light
train.glb, visitor.glb, bulbs.json, scene.json"""
import sys, os, json, time, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT); (OUT / 'textures').mkdir(parents=True, exist_ok=True)
import cv2, store, toys, kit; from kit import Mesh, mat, rot; from mats import M as MT, NAMES, TEX; from rt import EMK; from smooth import dec; from glb import Glb
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); C4 = np.eye(4); C4[:3, :3] = C3; LMAX = 4.; u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1'); lsq = lambda a: u8(np.sqrt(np.clip(a / LMAX, 0, 1)))
def fix(n): n = np.asarray(n, 'f4').copy(); l = np.linalg.norm(n, axis=1); n[l < .5] = (0, 1, 0); return (n / np.linalg.norm(n, axis=1, keepdims=True)).astype('<f4')
ASSET = {}
class File(Glb):
    def __init__(s): super().__init__('The Infinite Toy Store'); s.mt, s.im = {}, {}; s.J['samplers'] = [dict(magFilter=9729, minFilter=9987)]; s.count = s.vc = 0
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f[:-4])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n):
        if n in s.mt: return s.mt[n]
        q = MT[n]; p = dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=float(q['metal']), roughnessFactor=float(max(q['rough'], .05))); m = dict(name=n, pbrMetallicRoughness=p); a = int(q['asset']); t = ('asset%d.jpg' % a) if a >= 0 and n in ASSETS else TEX[int(q['tex'])] + '.jpg' if q['tex'] >= 0 else None
        if t: p['baseColorTexture'] = s.tex(t); USED.add(t)
        if q['nrm'] >= 0 and not (a >= 0 and n in ASSETS): f = TEX[int(q['nrm'])] + '_normal.jpg'; m['normalTexture'] = s.tex(f); USED.add(f)
        e = np.array(q['emis'], float)
        if e.sum() > 0: m['emissiveFactor'] = (e / max(e.max(), 1)).tolist(); m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=float(EMK.get(n, 1.) * max(e.max(), 1)))); s.ext.add('KHR_materials_emissive_strength')
        if n in ('mesh', 'fur'): m['doubleSided'] = True
        s.J['materials'].append(m); s.mt[n] = len(s.J['materials']) - 1; return s.mt[n]
    def prim(s, n, d, i, la=None, gl=None):
        k, j = np.unique(i, return_inverse=True); j = j.reshape(-1, 3); q = MT[n]; sc = q['s'] if q['s'] > 0 else 1.; col = np.clip(np.array(q['c']) * d['c'][k], 0, 1); f = dict(p=(d['v'][k] @ C3.T).astype('f4'), n=(d['n'][k] @ C3.T).astype('f4'), u=(d['u'][k] / sc).astype('f4'), c=np.c_[u8(col), np.full(len(k), 255, 'u1')])
        if la is not None: f['l'] = np.c_[la[k], np.full(len(k), 255, 'u1')]; f['g'] = np.c_[gl[k], np.full(len(k), 255, 'u1')]
        b = np.concatenate([np.round(f['p'], 4).astype('f4').view('u1').reshape(len(k), -1), np.round(f['n'], 2).astype('f4').view('u1').reshape(len(k), -1), np.round(f['u'], 4).astype('f4').view('u1').reshape(len(k), -1)] + [f[x] for x in 'clg' if x in f], 1); _, a, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); j = w.ravel()[j.ravel()].reshape(-1, 3); j = j[(j[:, 0] != j[:, 1]) & (j[:, 1] != j[:, 2]) & (j[:, 0] != j[:, 2])]
        A = dict(POSITION=s.acc(f['p'][a], 'VEC3', mm=True), NORMAL=s.acc(fix(f['n'][a]), 'VEC3'), TEXCOORD_0=s.acc(f['u'][a], 'VEC2'), COLOR_0=s.acc(f['c'][a], 'VEC4', norm=True))
        if la is not None: A['_LIGHT'] = s.acc(f['l'][a], 'VEC4', norm=True); A['_GLOW'] = s.acc(f['g'][a], 'VEC4', norm=True)
        s.count += len(j); s.vc += len(a); return dict(attributes=A, indices=s.index(j, len(a)), material=s.material(n))
    def whole(s, name, d, la=None, gl=None): return s.mesh(name, [s.prim(NAMES[m], d, d['i'][d['m'] == m], la, gl) for m in np.unique(d['m'])])
USED = set(); ASSETS = [n for n in NAMES if n[:2] == 'a_' or MT[n]['asset'] >= 0]
# ---- the cells again, but this time every ready made toy is written down instead of copied
class Rec:
    def __init__(s): s.toys, s.bulbs, s.keep, s.k = [], [], [], 0
def record(c):
    R = Rec(); add0, sph0 = Mesh.add, store.sph; top = {}
    def add(s, o, M=None, c=None, face=None):
        if s is top.get('m') and id(o) in KNOWN: R.toys.append((KNOWN[id(o)], np.array(M), s.k + R.k, o.k)); R.keep.append((s.k, o.k)); R.k += o.k; return s
        return add0(s, o, M, c, face)
    def sph(m, p, r, mt, c, *a):
        if m is top.get('m') and mt[:4] == 'bulb': k0 = m.k; q = Mesh(); sph0(q, p, r, mt, c, *a); R.bulbs.append((np.array(p, float), r, mt[4], np.array(c, float))); R.keep.append((m.k, q.k)); R.k += q.k; return
        return sph0(m, p, r, mt, c, *a)
    KNOWN = {}; toy0, box0 = store.toy, store.unitbox
    def toy(kind, g, i): o = toy0(kind, g, i); key = [k for k, v in store._T.items() if v is o][0]; KNOWN[id(o[0])] = f'{key[0]}_{key[1]:02d}'; return o
    def ubox(i): o = box0(i); KNOWN[id(o)] = f'box_{i:02d}'; return o
    class M_(Mesh):
        def __init__(s): super().__init__(); (top.update(m=s) if 'm' not in top else None)
    Mesh.add, store.sph, store.toy, store.unitbox, store.Mesh = add, sph, toy, ubox, M_
    try: m = store.cell(c, 3 + c)
    finally: Mesh.add, store.sph, store.toy, store.unitbox, store.Mesh = add0, sph0, toy0, box0, Mesh
    return m, R

def simpler(m, want, uv=True):
    """fewer triangles; colours, uv and normals from the nearest corner of the full one"""
    import fast_simplification as fs; from scipy.spatial import cKDTree; d = m.done() if hasattr(m, 'done') else m
    if len(d['i']) <= want: return d
    out = dict(v=[], n=[], u=[], c=[], i=[], m=[]); k = 0
    for x in np.unique(d['m']):
        I = d['i'][d['m'] == x]; share = max(8, int(want * len(I) / len(d['i']))); q, J = np.unique(I, return_inverse=True); J = J.reshape(-1, 3); v, n, u, c = (d[a][q] for a in 'vnuc'); _, a, w = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); V, K = v[a], w.ravel()[J]; K = K[(K[:, 0] != K[:, 1]) & (K[:, 1] != K[:, 2]) & (K[:, 0] != K[:, 2])]
        if len(K) > share * 1.25 and len(K) > 40: p, t = fs.simplify(V.astype('f4'), K.astype('i4'), float(np.clip(1 - share / len(K), 0, .97)), agg=5)
        else: p, t = V, K
        if not len(t): continue
        g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); g = g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; P = p[t].reshape(-1, 3); G = np.repeat(g, 3, 0); L = np.ptp(v, axis=0).max() + 1e-6; T = cKDTree(np.c_[v, n * L * .10]); j = T.query(np.c_[P, G * L * .10])[1]
        out['v'].append(P); nn = n[j]; bad = (nn * G).sum(1) < .2; nn = np.where(bad[:, None], G, nn); out['n'].append(nn); out['u'].append(u[j]); out['c'].append(c[j]); out['i'].append(np.arange(len(P)).reshape(-1, 3) + k); out['m'].append(np.full(len(t), x)); k += len(P)
    return {a: np.concatenate(b) for a, b in out.items()}
def light():
    z = np.load('data/scene.npz'); l = np.load('data/light.npz')['lit']; N = len(z['pos']); L = l[:N * 12].reshape(N, 12); cell = z['cell']; return [(z['pos'][cell == c], dec(L[cell == c])) for c in (0, 1)]
seen = lambda e: e[e.sum(1) >= np.quantile(e.sum(1), .55)].mean(0)                          # light on the side that one sees, not on the bottom
LAMPS = [0, 1, 2, 3, 4, 5]
def split(D):                                                                               # groups as in gl/render.glsl: 0-5 lamps, 6 7 strings, 8 window in the ceiling, 9 village, 10 hole, 11 always
    return D[:, LAMPS].sum(1) + D[:, 8] * 1.55, (D[:, 6] + D[:, 7]) * np.array([1.25, 1.55, 1.75]) * .86 + D[:, 9] * .8 + D[:, 11] + D[:, 8] * .035
def product(n):
    kind, i = n.rsplit('_', 1)
    if kind == 'box': return store.unitbox(int(i))
    return store.make(kind, np.random.default_rng(int(i) * 31 + len(kind) * 7 + ord(kind[0])), int(i))[0].one()
def far(L):
    """all toys of a cell as one coarse mesh for the distance"""
    C, tot = {}, 0; g = File()
    for c in (0, 1):
        P = {}
        for n, cc, M, a, b in L:
            if cc != c: continue
            if n not in C: C[n] = simpler(product(n), 30)
            d = C[n]; M = C4.T @ np.array(M).reshape(4, 4).T @ C4; k = len(d['v']); N = d['n'] @ np.linalg.inv(M[:3, :3]); x, y = M[0, 3], M[1, 3]; P.setdefault(0, []).append((d['v'] @ M[:3, :3].T + M[:3, 3], N / np.linalg.norm(N, axis=1, keepdims=True), d['u'], d['c'], d['i'], d['m'], np.tile(a, (k, 1)), np.tile(b, (k, 1))))
        for _, Q in P.items():
            off = np.r_[0, np.cumsum([len(q[0]) for q in Q])[:-1]]; e = dict(zip('vnuc', (np.concatenate([q[j] for q in Q]) for j in range(4))), i=np.concatenate([q[4] + o for q, o in zip(Q, off)]), m=np.concatenate([q[5] for q in Q])); name = ('store_cell', 'display_cell')[c]; g.node(True, name=name, mesh=g.whole(name, e, lsq(np.concatenate([q[6] for q in Q])), lsq(np.concatenate([q[7] for q in Q]))))
    f = OUT / 'toys_far.glb'; g.save(f); print('far toys', g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB')
def cells():
    B = light(); toylist, bulbs = [], []; tot = 0
    for c in (0, 1):
        m, R = record(c); d = m.done(); N = len(d['v']); gap = np.zeros(N + 1, 'i8')
        for k, n in R.keep: gap[k] += n
        full = np.arange(N) + np.cumsum(gap)[:N]; P, D = B[c]; err = np.abs(P[full] - d['v']).max(); print('cell', c, 'static', len(d['i']), 'triangles', len(R.toys), 'toys', len(R.bulbs), 'bulbs; corners agree to', err); assert err < 1e-3
        la, gl = split(D); g = File(); name = ('store_cell', 'display_cell')[c]; M_ = np.array(NAMES)[d['m']]; part = np.where(np.isin(M_, ['needle', 'bulbA', 'bulbB', 'brass', 'mesh']), 2, np.where(np.isin(M_, ['floor', 'ceil']), 0, 1))
        if c: q = d['v'][d['i']].mean(1); near = (np.hypot(q[:, 0], q[:, 1] + 1.9) < 1.35) & (q[:, 2] < 1.) & (part > 0); part[near] = 3; part[(np.hypot(q[:, 0], q[:, 1] + 4.2) < 3.2) & (q[:, 2] > 3.4) & (part > 0)] = np.where(M_[(np.hypot(q[:, 0], q[:, 1] + 4.2) < 3.2) & (q[:, 2] > 3.4) & (part > 0)] == 'sky', 5, 4)
        part[np.isin(M_, ['stripA', 'stripB'])] = 9; L1, L2 = lsq(la[full]), lsq(gl[full])
        for k, n in enumerate(('shell', 'fittings', 'tinsel', 'stand', 'window', 'sky')):
            t = part == k
            if t.any(): e = dict(d, i=d['i'][t], m=d['m'][t]); g.node(True, name=n, mesh=g.whole(n, e, L1, L2))
        f = OUT / f'{name}.glb'; g.save(f); print(name, g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB')
        for n, M, a, k in R.toys: q = slice(a, a + k); G = C4 @ M @ C4.T; toylist.append((n, c, [round(float(x), 4) for x in G.T.ravel()], [round(float(x), 3) for x in seen(la[q])], [round(float(x), 3) for x in seen(gl[q])]))
        bulbs += [[c, *[round(float(x), 3) for x in C3 @ p], round(r, 4), t, *[round(float(x), 2) for x in q]] for p, r, t, q in R.bulbs]
    far(toylist)
    T = {}
    for n, c, M, a, b in toylist: T.setdefault(n, []).append(dict(cell=c, matrix=M, light=a, glow=b))
    json.dump(T, open(OUT / 'toys.json', 'w'), separators=(',', ':')); json.dump(dict(columns=['cell', 'x', 'y', 'z', 'radius', 'string', 'r', 'g', 'b'], bulbs=bulbs), open(OUT / 'bulbs.json', 'w'), separators=(',', ':')); print(len(toylist), 'toys of', len(T), 'kinds', len(bulbs), 'bulbs')
def things():
    import things as Th, body; T = json.load(open(OUT / 'toys.json')); [store.unitbox(int(n[4:])) for n in T if n[:4] == 'box_']; g = File(); BIG = dict(bear=900, soldier=420, robot=420, duck=420, jack=500, car=600)
    for n in sorted(T):
        kind, i = n.rsplit('_', 1); o = store.unitbox(int(i)) if kind == 'box' else None
        if o is None: q, w, t = store.make(kind, np.random.default_rng(int(i) * 31 + len(kind) * 7 + ord(kind[0])), int(i)); o = q.one()
        g.node(True, name=n, mesh=g.whole(n, simpler(o, BIG.get(kind, 360))))
    f = OUT / 'toys.glb'; g.save(f); print('toys', g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB')
    g = File(); g.node(True, name='track', mesh=g.whole('track', Th.track().done())); [g.node(True, name=n, mesh=g.whole(n, simpler(m, w))) for n, m, w in [('engine', Th.engine(), 9000)] + [(f'wagon_{k}', Th.wagon(k), 4000) for k in range(5)]]; f = OUT / 'train.glb'; g.save(f); print('train', g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB')
def eye_and_visitor():
    import eye, body, things as Th
    class S_:
        def __init__(s): s.d, s.dyn = {}, {}
        def add(s, n, d): s.d[n] = d.done() if hasattr(d, 'done') else d; s.dyn[n] = 0
    S = S_(); eye.load(S); body.load(S); g = File(); g.node(True, name='ball', mesh=g.whole('ball', simpler(S.d['eyeball'], 9000)))
    for k, i in enumerate((0, 4, 9, 14)):                                              # no brow (it is outside the window); skin as it was made, one row and column in two would tear the rim
        d = S.d[f'lids{i}']; q = d['v'][d['i']].mean(1); keep = (q[:, 1] < np.where(np.array(NAMES)[d['m']] == 'hair', .0225, .044)) & (q[:, 1] > -.036) & (np.abs(q[:, 0]) < .042); g.node(True, name=f'lids_{k}', mesh=g.whole(f'lids_{k}', dict(d, i=d['i'][keep], m=d['m'][keep])), extras=dict(open=round(i / 14, 2)))
    f = OUT / 'eye.glb'; g.save(f); print('eye', g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB'); W = dict(b_torso=2600, b_uarm=900, b_farm=700, b_head=3600, b_face=2600, b_mitR=700, b_mitL=700, b_thigh=700, b_shin=600, b_boot=500); B = {n: simpler(S.d[n], w) for n, w in W.items()}; g = File()
    for name, O in (('kneeling', body.kneel(74, -86)), ('looking_up', Th.turned([q[:2] for q in body.kneel(6, 80, reach=0.)], 180.)), ('lying', body.lying())):
        m = Mesh(); [m.raw(B[n]['v'] @ M[:3, :3].T + M[:3, 3], B[n]['n'] @ M[:3, :3].T, B[n]['u'], B[n]['i'][B[n]['m'] == k], NAMES[k], B[n]['c']) for n, M in O for k in np.unique(B[n]['m'])]; g.node(True, name=name, mesh=g.whole(name, m.done()))
    f = OUT / 'visitor.glb'; g.save(f); print('visitor', g.count, 'triangles', round(f.stat().st_size / 1e6, 1), 'MB')
def textures():
    c, n = np.load('tex/color.npy', mmap_mode='r'), np.load('tex/normal.npy', mmap_mode='r'); a = np.load('tex/asset.npy', mmap_mode='r')
    for q in MT.values():
        for k, src, suf in ((int(q['tex']), c, ''), (int(q['nrm']), n, '_normal')):
            if k < 0 or k >= len(src) : continue
            f = OUT / f'textures/{TEX[k]}{suf}.jpg'
            if f.exists(): continue
            m = src[k][..., :3].copy(); (m.__setitem__((..., 1), 255 - m[..., 1]) if suf else None); cv2.imwrite(str(f), m[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    for k in range(len(a)): cv2.imwrite(str(OUT / f'textures/asset{k}.jpg'), a[k][..., 2::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('textures', sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) >> 20, 'MB', len(list((OUT / 'textures').iterdir())))
if __name__ == '__main__':
    for k in sys.argv[1:] or ['textures', 'cells', 'things', 'eye_and_visitor']: t = time.time(); globals()[k](); print(k, round(time.time() - t, 1), 's', flush=True)
