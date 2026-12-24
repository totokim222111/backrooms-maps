"""base.py: what all scripts of this folder share: paths, axes, the finished corners with their light, a glTF file with the materials of the film, and lighter versions of the building kit"""
import sys, os, pathlib, contextlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT); (OUT / 'textures').mkdir(parents=True, exist_ok=True)
import kit; from kit import Mesh, mat, rot, unit, X, Y, Z; from mats import M as MT, NAMES, TEX, ASSET, EMK; from glb import Glb
TITLE = 'The Hollow Earth'
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); C4 = np.eye(4); C4[:3, :3] = C3                       # film axes (spin axis z) -> glTF (spin axis y)
u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1')
GRP = dict(town=(1.45, 10.5, 4.6, 1.45), pool=(.36, 14., 1., .36), level0=(1.7, 1.7, 1.7, 1.7)); LMAX = dict(town=(1., 4.), pool=(1., 4.), level0=(4., 1.))      # strength of the four light groups in the film | value 1 of _LIGHT and _GLOW
def shell(n): return 'town' if n[:4] in ('vall', 'terr', 'prob') else 'pool' if n[:4] == 'pool' else 'level0'
def un9(c): return np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1) * np.exp2((c >> 27).astype('f8') - 24.)[..., None]
def groups(n):
    """light of every corner of a baked mesh: (of the ball in the middle or the ceiling lamps, of street lamps, porches, windows)"""
    L = un9(np.load(f'data/lit_{n}.npy').reshape(-1, 4)); g = GRP[shell(n)]
    return (L[:, 0] * g[0] + L[:, 1] * g[1] + L[:, 2] * g[2], L[:, 3] * g[3]) if shell(n) == 'level0' else (L[:, 0] * g[0] + L[:, 3] * g[3], L[:, 1] * g[1] + L[:, 2] * g[2])
def enc(e, top): return u8(np.sqrt(np.clip(e / top, 0, 1)))
def part(n):
    """finished mesh of the film: corners, normals, uv, colour, triangles, material"""
    d = np.load(f'data/parts/{n}.npz', allow_pickle=True); v = d['v']; c = v[:, 1]; col = np.stack([c & 1023, (c >> 10) & 1023, (c >> 20) & 1023], 1) / 1023. * 4.
    return dict(v=d['p'], n=d['n'], u=np.ascontiguousarray(v[:, 2:4]).view('f4').copy(), c=col, i=d['ix'][:, :3].astype('i8'), m=(d['ix'][:, 3] & 0xffff).astype('i4'))
def near(d, n, w=.35):
    """light for a rebuilt mesh: from the closest corner of the baked one that faces the same way"""
    from scipy.spatial import cKDTree; o = np.load(f'data/parts/{n}.npz', allow_pickle=True); a, b = groups(n); q = cKDTree(np.c_[o['p'], o['n'] * w]).query(np.c_[d['v'], d['n'] * w], workers=4); return a[q[1]], b[q[1]], q[0]
def fix(n): n = np.asarray(n, 'f4').copy(); l = np.linalg.norm(n, axis=1); n[l < .5] = (0, 1, 0); return (n / np.linalg.norm(n, axis=1, keepdims=True)).astype('<f4')
def headroom(v, m=None):
    """the boards of the diving tower reach into its winding stair: cut back, so that one can walk up"""
    from dim import stand, RB, RD; from pool import TW; T = np.linalg.inv(stand(TW['x'] / RB, TW['y'], RD, 0.)); q = v @ T[:3, :3].T + T[:3, 3]; k = (np.abs(q[:, 0]) < 1.01) & (q[:, 1] > .28) & (q[:, 1] < 1.6) & (m if m is not None else (np.abs(np.abs(q[:, 0]) - 1.) < .004) & (np.abs(q[:, 1] - .3) < .004))
    k &= np.any([(q[:, 2] > z - .13) & (q[:, 2] < z + .005) for z in (7., 14.)], 0); q[k, 1] = 1.64; e = (np.abs(q[:, 2] - 26.92) < .085) & (np.abs(q[:, 1] - .3) < .004) & (np.abs(q[:, 0]) < 1.61); q[e, 1] = .75; k = k | e; B = np.linalg.inv(T); o = v.copy(); o[k] = q[k] @ B[:3, :3].T + B[:3, 3]; print('boards of the tower cut back:', int(k.sum()), 'corners'); return o
GAIN = {}
def gain(n):
    if not GAIN:
        import json; f = HERE / 'gains.json'
        if not f.exists():
            G = {}
            for q in sorted(pathlib.Path('data/parts').glob('*.npz')):
                if q.stem[:4] in ('lawn', 'walk'): continue
                d = part(q.stem); m = np.repeat(d['m'], 3); c = d['c'][d['i'].ravel()].max(1); [G.__setitem__(NAMES[k], round(max(1., G.get(NAMES[k], 1.), float(np.percentile(c[m == k], 99.5))), 3)) for k in np.unique(m)]
            json.dump({**G, 'window': 1.25}, open(f, 'w'), indent=0)
        GAIN.update(json.load(open(f)))
    return GAIN.get(n, 1.)
#                                                                                              # colours brighter than 1 are divided by this
FLAT = {'line': (.62, .60, .52), 'liney': (.62, .40, .09)}                                               # paint on the road: plain colour for engines without the shader of the viewer
class File(Glb):
    def __init__(s): super().__init__(TITLE); s.mt, s.im = {}, {}; s.J['samplers'] = [dict(magFilter=9729, minFilter=9987)]; s.count = s.vc = 0
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f[:-4])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n):
        if n in s.mt: return s.mt[n]
        q = MT[n]; p = dict(baseColorFactor=[*[float(v) for v in FLAT.get(n, np.clip(np.array(q['c'], float), 0, 1))], 1.], metallicFactor=float(q['metal']), roughnessFactor=float(max(q['rough'], .05))); m = dict(name=n, pbrMetallicRoughness=p); a = int(q['asset']); t = ASSET[a] + '.jpg' if a >= 0 else TEX[q['tex']] + '.jpg' if q['tex'] >= 0 and n not in FLAT and TEX[q['tex']] != 'plain' else None
        if t and n != 'window': p['baseColorTexture'] = s.tex(t)
        if q['nrm'] >= 0: m['normalTexture'] = s.tex(TEX[q['nrm']] + '_normal.jpg')
        e = np.array(q['emis'], float)
        if n == 'window': p['baseColorFactor'] = [.02, .02, .02, 1.]; m['emissiveTexture'] = s.tex(t); m['emissiveFactor'] = [1., 1., 1.]
        elif e.sum() > 0:
            f = float(EMK.get(n, 1.) * e.max()); m['emissiveFactor'] = [float(v) for v in e / e.max() * min(f, 1.)]
            if t: m['emissiveTexture'] = s.tex(t)
            if f > 1: m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=round(f, 3))); s.ext.add('KHR_materials_emissive_strength')
        if q['kind'] == 1: m['alphaMode'] = 'BLEND'; p['baseColorFactor'] = [.75, .92, .90, .18]
        if q['kind'] == 7: m['alphaMode'] = 'BLEND'; p['baseColorFactor'] = [.8, .95, 1., .25]
        if n in ('leaf', 'steel', 'coat', 'jeans', 'skin'): m['doubleSided'] = True
        s.J['materials'].append(m); s.mt[n] = len(s.J['materials']) - 1; return s.mt[n]
    def prim(s, n, d, i, la=None, gl=None, uv=True):
        k, j = np.unique(i, return_inverse=True); j = j.reshape(-1, 3); q = MT[n]; sc = q['s'] if q['s'] > 0 else 1.; c = d['c'][k]; g = gain(n); u = d['u'][k] / sc
        if n == 'window': rm = (c[:, 0] * 8).astype(int) % 6; u = np.stack([(rm % 3 + .03 + u[:, 0] * .94) / 3, 1 - (rm // 3 + 1 - .03 - u[:, 1] * .94) / 2], 1); c = np.repeat(c[:, 1:2], 3, 1)          # the room behind it: one of six pictures; colour = how bright it is lit
        u = np.stack([u[:, 0], 1. - u[:, 1]], 1); f = dict(p=(d['v'][k] @ C3.T).astype('f4'), n=(d['n'][k] @ C3.T).astype('f4'), c=np.c_[u8(c / g), np.full(len(k), 255, 'u1')]); has = uv and (q['tex'] >= 0 and TEX[q['tex']] != 'plain' or q['asset'] >= 0 or q['nrm'] >= 0)
        if has: f['u'] = u.astype('f4')
        if la is not None: f['l'] = np.c_[la[k], np.full(len(k), 255, 'u1')]; f['g'] = np.c_[gl[k], np.full(len(k), 255, 'u1')]
        raw = lambda a, r: np.round(a, r).astype('f4').view('u1').reshape(len(k), -1); b = np.concatenate([raw(f['p'], 4), raw(f['n'], 2)] + ([raw(f['u'], 4)] if has else []) + [f[x] for x in 'clg' if x in f], 1); _, a, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); j = w.ravel()[j.ravel()].reshape(-1, 3); j = j[(j[:, 0] != j[:, 1]) & (j[:, 1] != j[:, 2]) & (j[:, 0] != j[:, 2])]
        if not len(j): return None
        o = np.full(len(a), -1); flat = j.ravel(); first = np.unique(flat, return_index=True); order = first[0][np.argsort(first[1])]; o[order] = np.arange(len(order)); j = o[j]; a = a[order]                   # corners in the order of use
        A = dict(POSITION=s.acc(f['p'][a], 'VEC3', mm=True), NORMAL=s.acc(fix(f['n'][a]), 'VEC3'))
        if has: A['TEXCOORD_0'] = s.acc(f['u'][a], 'VEC2')
        A['COLOR_0'] = s.acc(f['c'][a], 'VEC4', norm=True)
        if la is not None: A['_LIGHT'] = s.acc(f['l'][a], 'VEC4', norm=True); A['_GLOW'] = s.acc(f['g'][a], 'VEC4', norm=True)
        s.count += len(j); s.vc += len(a); return dict(attributes=A, indices=s.index(j, len(a)), material=s.material(n))
    def whole(s, name, d, la=None, gl=None): c0 = s.count; m = s.mesh(name, [p for p in (s.prim(NAMES[m], d, d['i'][d['m'] == m], la, gl) for m in np.unique(d['m'])) if p]); TRIS[name] = s.count - c0; return m
    def put(s, name, d, la=None, gl=None, **k): return s.node(True, name=name, mesh=s.whole(name, d, la, gl), **k)
    def done(s, f): s.save(OUT / f); print(f, s.count, 'triangles', s.vc, 'corners', round((OUT / f).stat().st_size / 1e6, 2), 'MB', flush=True)
TRIS = {}
def used():
    """materials that the finished files name, and the pictures they point to"""
    import json, struct; m, t = set(), set()
    for f in sorted(OUT.glob('*.glb')):
        if 'collision' in f.name: continue
        b = f.read_bytes(); J = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); m |= {q['name'] for q in J['materials']}; t |= {q['uri'] for q in J.get('images', [])}
    return m, t
def simpler(m, want):
    """fewer triangles; colour, uv and normals from the nearest corner of the full one"""
    import fast_simplification as fs; from scipy.spatial import cKDTree; d = m.done() if hasattr(m, 'done') else m
    if len(d['i']) <= want: return d
    out = dict(v=[], n=[], u=[], c=[], i=[], m=[]); k = 0
    for x in np.unique(d['m']):
        I = d['i'][d['m'] == x]; share = max(8, int(want * len(I) / len(d['i']))); q, J = np.unique(I, return_inverse=True); J = J.reshape(-1, 3); v, n, u, c = (d[a][q] for a in 'vnuc'); _, a, w = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); V, K = v[a], w.ravel()[J]; K = K[(K[:, 0] != K[:, 1]) & (K[:, 1] != K[:, 2]) & (K[:, 0] != K[:, 2])]
        if len(K) > share * 1.25 and len(K) > 40: p, t = fs.simplify(V.astype('f4'), K.astype('i4'), float(np.clip(1 - share / len(K), 0, .995)), agg=5)
        else: p, t = V, K
        if not len(t): continue
        g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); g = g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; P = p[t].reshape(-1, 3); G = np.repeat(g, 3, 0); L = np.ptp(v, axis=0).max() + 1e-6; T = cKDTree(np.c_[v, n * L * .10]); j = T.query(np.c_[P, G * L * .10])[1]
        out['v'].append(P); nn = n[j]; bad = (nn * G).sum(1) < .2; nn = np.where(bad[:, None], G, nn); out['n'].append(nn); out['u'].append(u[j]); out['c'].append(c[j]); out['i'].append(np.arange(len(P)).reshape(-1, 3) + k); out['m'].append(np.full(len(t), x)); k += len(P)
    return {a: np.concatenate(b) for a, b in out.items()}
# ---------------------------------------------------------------- the town again with a lighter kit: near (galleries one can walk on), far (seen from across the world), solid (for walking)
_box, _tube, _lathe, _panel, _bev, _bend, _raw = Mesh.box, Mesh.tube, Mesh.lathe, Mesh.panel, Mesh.bev, kit.bend, Mesh.raw
@contextlib.contextmanager
def light_kit(mode):
    import house as H, suburb as S; keep = {(m, a): getattr(m, a) for m, L in ((H, 'window door lantern holes'), (S, 'bend holes window door lantern DOORS WINS WIND LANT LAMP POLE MB HYD BIN FB FY PKT CAR SIGN_STOP SIGN_UP SIGN_3 SIGN_25 SIGN_FLAT SIGN_ST')) for a in L.split()}; cache = dict(S.H_); S.H_.clear(); bars = [0]
    Q = lambda M, x0, x1, z0, z1, y, m, c: _panel(M, (x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), m, c)
    def box(s, lo, hi, m, c=(1, 1, 1), step=None, drop='', uv=None):
        e = np.sort(np.subtract(hi, lo)); a = e[2]
        if mode == 'near':
            if m == 'steel' and e[1] < .03 and a > .8:                                                    # bars of the railings: every other one, one sheet each (steel is drawn from both sides)
                bars[0] += 1
                if bars[0] % 2: return s
                x = (lo[0] + hi[0]) / 2; y = (lo[1] + hi[1]) / 2; return _panel(s, (x - .013, y, lo[2]), (.026, 0, 0), (0, 0, hi[2] - lo[2]), m, c)
            return _box(s, lo, hi, m, c, step, drop, uv)
        if mode == 'far':
            if e[1] < .20 and m not in ('trim', 'concrete') or e[1] < .10: return s
            return _box(s, lo, hi, m, c, None if step is None else max(step, 2.8), drop + ('z-' if m in ('concrete',) else ''), uv)
        if e[1] < .17 or a < .3 or m == 'liney': return s
        return _box(s, lo, hi, m, c, None, drop + ('x+x-y+' if hi[0] - lo[0] > 20 else ''), uv)
    def tube(s, P, r, m, n=8, *a, **k): return s if mode in ('far', 'solid') else _tube(s, P if len(P) < 9 else P, r, m, 5 if m == 'steel' else n, *a, **k)
    def lathe(s, prof, m, n=24, *a, **k):
        r = max(q[0] for q in prof)
        if mode == 'far': return _lathe(s, prof, m, 4, *a, **k) if m in ('lamp', 'porch') or r > .14 else s
        if mode == 'solid': return _lathe(s, prof, m, 6, *a, **k) if r > .13 and m not in ('lamp', 'porch', 'chrome', 'poollamp') else s
        return _lathe(s, prof, m, min(n, 10), *a, **k)
    def panel(s, o, a, b, m, c=(1, 1, 1), step=None, uv=None, two=False):
        if mode == 'solid':                                                                            # only cut along the street
            o, a, b = (np.asarray(q, float) for q in (o, a, b)); g = a if abs(a[0]) > abs(b[0]) else b; L = abs(g[0]); n = int(np.ceil(L / (6.5 if L > 60 else 5. if L > 40 else 3.4))) if L > 5 else 1
            for i in range(n): _panel(s, o + g * i / n, *((g / n, b) if g is a else (a, g / n)), m, c)
            return s
        return _panel(s, o, a, b, m, c, (None if mode == 'solid' else max(step, 2.4) if step and mode == 'far' else step), uv, two)
    def bent(o, R, phi0=0., z0=0.): return _bend(cutx(o, 7.) if o.v else o, R, phi0, z0) if mode == 'solid' else _bend(o, R, phi0, z0)
    def window(w, h, room, lit, muntin=(2, 2), shut=None):
        M = Mesh(); f = .07
        if mode == 'solid': return M
        T = (1, 1, 1)
        if mode == 'near': [_box(M, a, b, 'trim', drop='y+' + q) for a, b, q in (((-f, -.045, -f), (0, .06, h + f), 'z-z+x-'), ((w, -.045, -f), (w + f, .06, h + f), 'z-z+x+'), ((0, -.045, h), (w, .06, h + f), 'x-x+z-'), ((0, -.10, -f - .05), (w, .06, -f + .02), 'x-x+z-'))]; [Q(M, w * i / muntin[0] - .013, w * i / muntin[0] + .013, 0, h, .05, 'trim', T) for i in range(1, muntin[0])]; [Q(M, 0, w, h * i / muntin[1] - .018, h * i / muntin[1] + .018, .045, 'trim', T) for i in range(1, muntin[1])]
        else: Q(M, -f, w + f, -f, h + f, -.03, 'trim', T)
        y = .07 if mode == 'near' else -.09; M.quad(((0, y, 0), (w, y, 0), (w, y, h), (0, y, h)), 'window' if lit > 0 else 'windark', c=((room + .5) / 8, lit, w / max(h, .1) / 4) if lit > 0 else T, uv=((0, 0), (1, 0), (1, 1), (0, 1)))
        if shut is not None: [_box(M, (x, -.045, -.02), (x + .34, .0, h + .02), 'paint', shut, drop='y+') for x in (-f - .36, w + f + .02)] if mode == 'near' else [Q(M, x, x + .34, -.02, h + .02, -.03, 'paint', shut) for x in (-f - .36, w + f + .02)]
        return M
    def door(w=.95, h=2.08, col=(.30, .05, .04)):
        M = Mesh()
        if mode == 'solid': return M
        Q(M, 0, w, 0, h, .03 if mode == 'near' else -.09, 'paint', col); mode == 'far' and Q(M, -.09, w + .09, 0, h + .09, -.03, 'trim', (1, 1, 1)); mode == 'near' and [Q(M, *q, -.04, 'trim', (1, 1, 1)) for q in ((-.09, 0, 0, h + .09), (w, w + .09, 0, h + .09), (0, w, h, h + .09))]
        if mode == 'near': [Q(M, x, x + w / 2 - .17, z0, z1, .018, 'paint', np.array(col) * 1.16) for x in (.12, w / 2 + .05) for z0, z1 in ((.18, .80), (.92, 1.38), (1.50, h - .14))]; Q(M, w - .11, w - .06, .97, 1.03, -.01, 'brass', (1, 1, 1)); _box(M, (-.2, -.32, -.03), (w + .2, .02, .0), 'wood', (.6, .55, .5), drop='z-y+')
        return M
    def lantern():
        M = Mesh()
        if mode == 'solid': return M
        _lathe(M, [(.035, -.10), (.06, .06)], 'porch', 4, (0, -.10, 0)); _lathe(M, [(.075, .06), (.0, .13)], 'dark', 4, (0, -.10, 0)); mode == 'near' and _box(M, (-.05, -.03, -.06), (.05, 0, .10), 'dark', drop='y+'); return M
    def holes(M, o, a, L, Hh, hs, m, c=(1, 1, 1), step=.8, dep=.10, jamb='trim', top=None): return _panel(M, np.asarray(o, float), np.asarray(a, float) * L, Z * Hh, m, c) if mode == 'solid' else keep[H, 'holes'](M, o, a, L, Hh, hs, m, c, step if mode == 'near' else max(step, 2.2), dep, jamb, top)
    def blk(*L): M = Mesh(); [_box(M, *q) for q in L]; return M.one()
    Mesh.box, Mesh.tube, Mesh.lathe, Mesh.panel, S.bend, H.window, H.door, H.lantern, H.holes, S.holes = box, tube, lathe, panel, bent, window, door, lantern, holes, holes; none = Mesh().raw(np.zeros((3, 3)), Z, 0, [[0, 1, 2]], 'steel').one()
    try:
        S.DOORS = [door(.95, 2.08, c).one() if mode != 'solid' else none for c in ((.30, .05, .04), (.10, .16, .13), (.42, .30, .14))]; S.WINS = [window(1.6, 1.3, i % 6, .75 + .1 * i, (2, 2)).one() if mode != 'solid' else none for i in range(6)]; S.WIND = window(1.6, 1.3, 0, 0., (2, 2)).one() if mode != 'solid' else none; S.LANT = lantern().one() if mode != 'solid' else none; S.LAMP = S.lamp().one()
        if mode == 'far':
            M = Mesh(); _lathe(M, [(.10, 0), (.07, 7.3)], 'steel', 3); _box(M, (-.05, -2.1, 7.25), (.05, 0, 7.33), 'steel', drop='x+x-'); _lathe(M, [(0, -.12), (.15, .0)], 'lamp', 4, (0, -2.12, 7.24)); S.LAMP = M.one(); M = Mesh(); _lathe(M, [(.15, 0), (.12, 9.2)], 'bark', 3, c=(.75, .7, .66)); S.POLE = M.one(); L2 = kit
            S.FB = blk(((0, 0, .03), (S.LC / 2 - 4., .06, 1.8), 'wood', (.48, .44, .39), 3.)); S.FY = blk(((0, 0, .03), (10., .06, 1.8), 'wood', (.48, .44, .39), 3.)); S.PKT = none; S.MB = S.HYD = S.BIN = none
            for a in 'SIGN_STOP SIGN_UP SIGN_3 SIGN_25 SIGN_FLAT SIGN_ST'.split(): setattr(S, a, none)
            S.CAR = [blk(((-2.2, -.8, .3), (2.2, .8, .85), 'carpaint'), ((-1.2, -.7, .85), (1.3, .7, 1.4), 'carglass'))] * 2
        if mode == 'solid':
            S.FB = blk(((0, 0, 0), (S.LC / 2 - 4., .07, 1.8), 'wood')); S.FY = blk(((0, 0, 0), (10., .07, 1.8), 'wood')); S.PKT = blk(((0, -.02, 0), (16., .05, .92), 'trim')); S.MB = blk(((-.1, -.26, 0), (.1, .26, 1.3), 'wood')); S.HYD = blk(((-.13, -.13, 0), (.13, .13, .78), 'paint')); S.BIN = blk(((-.25, -.25, 0), (.25, .25, .97), 'plastic')); S.LAMP = blk(((-.12, -.12, 0), (.12, .12, 7.), 'steel')); S.POLE = blk(((-.14, -.14, 0), (.14, .14, 9.2), 'bark')); S.CAR = [blk(((-2.2, -.8, .1), (2.2, .8, .85), 'carpaint'), ((-1.2, -.7, .85), (1.3, .7, 1.4), 'carglass'))] * 2
            for a in 'SIGN_STOP SIGN_UP SIGN_3 SIGN_25 SIGN_ST'.split(): setattr(S, a, blk(((-.04, .0, 0), (.04, .06, 2.4), 'steel')))
            S.SIGN_FLAT = blk(((-.42, .0, .1), (.42, .06, 1.15), 'steel'))
        yield S
    finally:
        Mesh.box, Mesh.tube, Mesh.lathe, Mesh.panel = _box, _tube, _lathe, _panel; [setattr(m, a, v) for (m, a), v in keep.items()]; S.H_.clear(); S.H_.update(cache)
def cutx(o, step):
    """splits what is long along the street, so that it can be bent"""
    o = o.one(); P, N, U, C, I, m, f = o.v[0], o.n[0], o.u[0], o.c[0], o.i[0], o.m[0], o.f[0]
    for _ in range(12):
        E = np.stack([np.abs(P[I[:, (k + 1) % 3], 0] - P[I[:, k], 0]) for k in range(3)], 1); j = E.argmax(1); w = E.max(1) > step
        if not w.any(): break
        T = I[w]; jw = j[w]; q = np.arange(len(T)); a, b, c = T[q, jw], T[q, (jw + 1) % 3], T[q, (jw + 2) % 3]; lo, hi = np.minimum(a, b), np.maximum(a, b); _, first, inv = np.unique(lo * len(P) + hi, return_index=True, return_inverse=True); A, B = lo[first], hi[first]; k = len(P) + inv.ravel()
        P, N, U, C = (np.concatenate([v, (v[A] + v[B]) / 2]) for v in (P, N, U, C)); I = np.concatenate([I[~w], np.stack([a, k, c], 1), np.stack([k, b, c], 1)]); m = np.concatenate([m[~w], m[w], m[w]]); f = np.concatenate([f[~w], f[w], f[w]])
    M = Mesh(); M.v, M.n, M.u, M.c, M.i, M.m, M.f, M.k = [P], [N], [U], [C], [I], [m], [f], len(P); return M
def real(d):
    """without triangles of no size"""
    a = d['v'][d['i']]; k = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-7; return dict(d, i=d['i'][k], m=d['m'][k])
