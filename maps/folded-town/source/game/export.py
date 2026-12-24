"""export.py: the pieces of the town as glTF (Y up, metres) -> game/out
piece_<name>.glb    one piece as it is seen from near, with its baked light
far.glb             all pieces as they are seen from more than 45 m, one node each
things.glb          the seven street signs, and what stands in the street
light, cube root coded: value^3 * 8.  _LIGHT rgb = windows and rooms, a = lamps, straight;  _LIGHT2 rgb = lamps, second-hand, a = how open the place is (0..1, plain)
   python game/export.py open | textures | pieces [names] | things"""
import sys, os, json, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / 'tools')]; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]; os.chdir(ROOT); (OUT / 'textures').mkdir(parents=True, exist_ok=True)
import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from glb import Glb; from mats import M as MT, NAMES, TEX; import bake
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); C4 = np.eye(4); C4[:3, :3] = C3; WHO = 'The Folded Town'; LMAX = 8.; LUM = np.array([.3, .59, .11], 'f4'); PIECES = ['block1', 'block2', 'block3', 'block4', 'low', 'high', 'cube', 'arcade', 'morph']
un9 = lambda c: np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1).astype('f4') * np.exp2((c >> 27).astype('f4') - 24)[..., None]
u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1'); enc = lambda a: u8(np.cbrt(np.clip(np.asarray(a) / LMAX, 0, 1))); mid = NAMES.index
def boards(d, L, a):
    """the lower edge of a clapboard lies in the shade of a gap that is much smaller than the board: its corners take most of their light from the corner across the board, or the shade would run over all of it"""
    t = d['i'][d['m'] == mid('clap')]
    if not len(t): return L, a
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); q = np.abs(d['v'][e[:, 0]] - d['v'][e[:, 1]]); e = e[(q[:, 2] > .03) & (q[:, 2] < .30) & (np.hypot(q[:, 0], q[:, 1]) < .05)]; e = np.r_[e, e[:, ::-1]]; M, A = L.copy(), a.copy(); np.maximum.at(M, e[:, 0], L[e[:, 1]]); np.maximum.at(A, e[:, 0], a[e[:, 1]]); print('  boards', len(e) // 2, flush=True); return L + (M - L) * .8, a + (A - a) * .8
def load(n):
    """mesh, light in two sets of four"""
    d = dict(np.load(f'data/{n}.npz')); f = f'data/{n}.light.npy'
    if os.path.exists(f): L = un9(np.load(f)); a = np.load(f'data/{n}.open.npy') if os.path.exists(f'data/{n}.open.npy') else np.full(len(L), .7); L, a = boards(d, L, a); l1, l2 = np.c_[enc(L[:, 0]), enc(L[:, 2] @ LUM)], np.c_[enc(L[:, 1]), u8(a)]
    else: l1 = np.zeros((len(d['v']), 4), 'u1'); l2 = l1.copy(); l2[:, 3] = 220
    return d, l1, l2
def openness(names=PIECES):
    import numba as nb; from cpu import World, trace, cosw
    @nb.njit(parallel=True, fastmath=True)
    def run(W, P, N, R, out):
        for c in nb.prange((len(P) + 255) // 256):
            B = (np.empty(96, np.int32), np.empty(3), np.empty(2), np.empty(2), np.empty(3), np.empty(3)); o = np.empty(3); d = np.empty(3)
            for v in range(c * 256, min(len(P), c * 256 + 256)):
                s = 0.
                for r in range(R):
                    for e in range(3): o[e] = P[v, e] + N[v, e] * .004
                    cosw(N[v, 0], N[v, 1], N[v, 2], d); t, i, k = trace(W, o, d, 60., True, 0, False, B); s += 1. if i < 0 else 1. - np.exp(-t * .22)
                out[v] = s / R
    for n in names:
        w = World([n]); z = np.load(bake.pack_file(n)); lo, hi = z['lo'] - .01, z['hi'] + .01; I = np.eye(4)[None, :3]; o = np.zeros(len(z['pos'])); run((w.ND, w.NI, w.TR, I.copy(), np.array([0]), lo[None].astype('f8'), hi[None].astype('f8'), np.array([0])), z['pos'].astype('f8'), z['nrm'].astype('f8'), 40, o); np.save(f'data/{n}.open.npy', o.astype('f4')); print(n, 'openness', o.mean().round(3), flush=True)
def textures():
    import cv2; c, n = np.load('tex/color.npy', mmap_mode='r'), np.load('tex/normal.npy', mmap_mode='r'); used = {q['tex'] for k, q in MT.items() if k[:2] != 'a_'} | {q['nrm'] for q in MT.values()}
    for i, t in enumerate(TEX):
        if i not in used or i >= len(c): continue
        S = 2048 if t in ('rooms1', 'rooms2', 'town', 'doors', 'curtains') else 1024; a = np.asarray(c[i]); cut = a.shape[-1] == 4 and a[..., 3].min() < 250 and any(q['tex'] == i and q['kind'] == 3 for q in MT.values()); a = cv2.resize(a[..., [2, 1, 0, 3]] if cut else a[..., 2::-1], (S, S), interpolation=cv2.INTER_AREA); cv2.imwrite(str(OUT / f'textures/{t}.{"png" if cut else "jpg"}'), a, [] if cut else [cv2.IMWRITE_JPEG_QUALITY, 88])
        if any(q['nrm'] == i for q in MT.values()): m = cv2.resize(np.asarray(n[i])[..., :3], (1024, 1024), interpolation=cv2.INTER_AREA); m[..., 1] = 255 - m[..., 1]; cv2.imwrite(str(OUT / f'textures/{t}_normal.jpg'), m[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('textures', sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) >> 20, 'MB', sorted(f.name for f in (OUT / 'textures').iterdir()))
PIC = lambda t: next((t + x for x in ('.png', '.jpg') if (OUT / f'textures/{t}{x}').exists()), t + '.jpg')
class File(Glb):
    def __init__(s): super().__init__(WHO); s.mt, s.im = {}, {}; s.count = s.vc = 0
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f[:-4])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n):
        if n in s.mt: return s.mt[n]
        q = MT[n]; p = dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=float(q['metal']), roughnessFactor=float(max(q['rough'], .04))); m = dict(name=n, pbrMetallicRoughness=p); t = TEX[q['tex']] if q['tex'] >= 0 else None
        if t: p['baseColorTexture'] = s.tex(PIC(t))
        if q['nrm'] >= 0: m['normalTexture'] = s.tex(TEX[q['nrm']] + '_normal.jpg')
        e = np.array(q['emis'], float)
        if e.sum() > 0:
            m['emissiveFactor'] = e.tolist(); m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=float(q['gain']))); s.ext.add('KHR_materials_emissive_strength')
            if t: m['emissiveTexture'] = s.tex(PIC(t))
        if q['kind'] == 1: m.update(alphaMode='BLEND', doubleSided=True); p['baseColorFactor'] = [.95, .97, .97, .12]
        if q['kind'] == 3: m.update(alphaMode='MASK', doubleSided=True)
        if q['two']: m['doubleSided'] = True
        s.J['materials'].append(m); s.mt[n] = len(s.J['materials']) - 1; return s.mt[n]
    def prim(s, n, d, i, l1, l2):
        """corners that no triangle uses are left out, equal ones are joined"""
        k, j = np.unique(i, return_inverse=True); q = MT[n]; sc = q['s'] if q['s'] > 0 else 1.; col = np.array(q['c']) * d['c'][k]; f = [(d['v'][k] @ C3.T).astype('f4'), (d['n'][k] @ C3.T).astype('f4'), (d['u'][k] / sc).astype('f4'), np.c_[u8(np.clip(col / 2.3, 0, 1) ** .5), np.full(len(k), 255, 'u1')], l1[k], l2[k]]
        b = np.concatenate([(np.round(f[0], 4) + 0.).view('u1').reshape(len(k), -1), (np.round(f[1], 2) + 0.).astype('f4').view('u1').reshape(len(k), -1), (np.round(f[2], 3) + 0.).view('u1').reshape(len(k), -1), f[3]], 1); _, a, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); w = w.ravel(); j = w[j.ravel()].reshape(-1, 3); c = np.bincount(w); f[4:] = [np.stack([np.bincount(w, q[:, e]) / c for e in range(4)], 1).round().astype('u1') for q in f[4:]]      # corners of equal shape are one corner, with the mean of their light
        j = j[(j[:, 0] != j[:, 1]) & (j[:, 1] != j[:, 2]) & (j[:, 0] != j[:, 2])]; o = np.argsort(a); r = np.empty(len(a), int); r[o] = np.arange(len(a)); a = a[o]; j = r[j]; N = f[1][a]; l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l < .5, [[0, 1, 0]], N / np.maximum(l, 1e-6)).astype('<f4')
        A = dict(POSITION=s.acc(f[0][a], 'VEC3', mm=True), NORMAL=s.normals(N), TEXCOORD_0=s.acc(f[2][a], 'VEC2'), COLOR_0=s.acc(f[3][a], 'VEC4', norm=True), _LIGHT=s.acc(f[4][o], 'VEC4', norm=True), _LIGHT2=s.acc(f[5][o], 'VEC4', norm=True)); s.count += len(j); s.vc += len(a); return dict(attributes=A, indices=s.index(j, len(a)), material=s.material(n))
    def solid(s, name, d, l1, l2, tri): return s.mesh(name, [s.prim(NAMES[m], d, d['i'][tri & (d['m'] == m)], l1, l2) for m in np.unique(d['m'][tri])])
def twigs(d, share, thick):
    """which triangles of the finest twigs stay: whole twigs, picked at random; the thicker ones always"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = np.nonzero(d['m'] == mid('twig'))[0]; keep = np.ones(len(d['i']), bool)
    if not len(k): return keep
    u, j = np.unique(d['i'][k], return_inverse=True); j = j.reshape(-1, 3); n = len(u); c, l = connected_components(coo_matrix((np.ones(len(j) * 2), (np.r_[j[:, 0], j[:, 1]], np.r_[j[:, 1], j[:, 2]])), (n, n)), False); t = l[j[:, 0]]; big = np.bincount(t, minlength=c) > 14; r = np.random.default_rng(5).random(c); keep[k] = np.where(big[t], r[t] < thick, r[t] < share); return keep
def leaves(d, share, grow, blades=0.):
    """a part of the leaves and of the blades of grass, each a little larger"""
    k = np.nonzero(np.isin(d['m'], [mid('leaf'), mid('grass')]))[0]; keep = np.ones(len(d['i']), bool); d = dict(d, v=d['v'].copy())
    if not len(k): return d, keep
    i = d['i'][k]; share = np.where(d['m'][k] == mid('grass'), blades, share); small = np.linalg.norm(d['v'][i[:, 1]] - d['v'][i[:, 0]], axis=1) < .2; g = np.random.default_rng(3).random(len(d['v'])); keep[k] = ~small | (g[i[:, 0]] < share)
    # both halves of a leaf share their first corner
    q = np.unique(i[small & keep[k]]); own = np.full(len(d['v']), -1); own[i[small]] = np.repeat(i[small][:, :1], 3, 1); s = np.zeros((len(d['v']), 3)); c = np.zeros(len(d['v'])); np.add.at(s, own[q], d['v'][q]); np.add.at(c, own[q], 1); m = s[own[q]] / c[own[q]][:, None]; d['v'][q] = m + (d['v'][q] - m) * grow; return d, keep
FAR_ = dict(tile=.34, twig=.45, clap=.5, brick=.5, trim=.20, lawn=.10, paint=.25, snow=.22, road=.16, slab=.22, curb=.3, deck=.3, bark=.35, galv=.3, shingle=.25)
def far(d, l1, l2):
    """fewer triangles, every material on its own; corners take colour, light and pattern from the nearest corner of the full shape that looks the same way"""
    import fast_simplification as fs; from scipy.spatial import cKDTree; d, kl = leaves(d, .10, 2.9); k = twigs(d, 0., .5) & kl & (d['m'] != mid('wire')) & ~slim(d); d = dict(d, l=np.c_[l1, l2]); d['i'], d['m'] = d['i'][k], d['m'][k]; O = {q: [] for q in 'vnuclim'}; b = 0
    for m in np.unique(d['m']):
        t = d['i'][d['m'] == m]; r = FAR_.get(NAMES[m], 1.)
        if r == 1. or len(t) < 300: j, f = np.unique(t, return_inverse=True); V, f = d['v'][j], f.reshape(-1, 3)
        else:
            c, w = np.unique(t, return_inverse=True); w = w.reshape(-1, 3); q, z = np.unique(np.round(d['v'][c], 4), axis=0, return_inverse=True); f = z.ravel()[w]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; v, f = fs.simplify(q.astype('f4'), f.astype('i4'), target_reduction=1 - r); g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.linalg.norm(g, axis=1); f, g = f[a > 1e-9], (g / np.maximum(a, 1e-12)[:, None])[a > 1e-9]
            V = v[f].reshape(-1, 3); G = np.repeat(g, 3, 0); _, j = cKDTree(d['v'][c]).query(V, k=10); j = c[np.minimum(j, len(c) - 1)]; j = np.take_along_axis(j, np.argmax((d['n'][j] * G[:, None]).sum(2) - .03 * np.arange(10), 1)[:, None], 1)[:, 0]; f = np.arange(len(V)).reshape(-1, 3)
        for q, a in dict(v=V, n=d['n'][j], u=d['u'][j], c=d['c'][j], l=d['l'][j], i=f + b, m=np.full(len(f), m)).items(): O[q].append(a)
        b += len(V)
    O = {q: np.concatenate(a) for q, a in O.items()}; return O, O['l'][:, :4], O['l'][:, 4:]
def lite(n):
    """the piece built once more with flat walls; its light comes from the nearest corner of the baked one"""
    d, l1, l2 = load(n)
    if n not in LITE: return d, l1, l2
    import town; from scipy.spatial import cKDTree; town.BOARD = .5; e = town.JOBS[n]()[0].done(); town.BOARD = .125; T = cKDTree(d['v'] + d['n'] * .05); _, j = T.query(e['v'] + e['n'] * .05); return e, l1[j], l2[j]
LITE = ('block1', 'block2', 'block3', 'block4', 'low', 'high')
def slim(d, least=.055):
    """triangles of loose parts that are thinner than this in two directions: balusters, glazing bars"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = np.nonzero(np.isin(d['m'], [mid('trim'), mid('paint'), mid('galv'), mid('gloss')]))[0]; q, w = np.unique(np.round(d['v'], 3), axis=0, return_inverse=True); j = w.ravel()[d['i'][k]]; n = len(q); c, l = connected_components(coo_matrix((np.ones(len(j) * 2), (np.r_[j[:, 0], j[:, 1]], np.r_[j[:, 1], j[:, 2]])), (n, n)), False); lo = np.full((c, 3), 9e9); hi = -lo; t = l[j[:, 0]]
    for e in range(3): np.minimum.at(lo, t, q[j[:, e]]); np.maximum.at(hi, t, q[j[:, e]])
    s = np.sort(hi - lo, 1); out = np.zeros(len(d['i']), bool); out[k] = s[t, 1] < least; return out
def pieces(names):
    for n in names:
        d, l1, l2 = load(n); e, k = leaves(d, .55, 1.3, .5); k &= twigs(d, .34, 1.) & ~((d['m'] == mid('clap')) & (d['n'][d['i'][:, 0], 2] < -.9)); g = File();                # the under side of every clapboard is a line in the shader
        g.node(True, name=n, mesh=g.solid(n, e, l1, l2, k)); g.save(OUT / f'piece_{n}.glb'); print('  ', n, g.count, 'triangles', g.vc, 'corners', flush=True)
    g = File()
    for n in PIECES: a = g.count; d, l1, l2 = far(*lite(n)); g.node(True, name=n, mesh=g.solid(n, d, l1, l2, np.ones(len(d['i']), bool))); print('   far', n, g.count - a, 'triangles', flush=True)
    g.save(OUT / 'far.glb'); print('   far', g.vc, 'corners')
PROPS = ('car_sedan', 'car_wagon', 'car_red', 'hydrant', 'mailbox', 'armchair', 'sofa', 'umbrella'); WHITE = int(round((1 / 2.3) ** .5 * 255))
def prop(g, n):
    """prop_<n> (three pictures), shade_<n>: its shade on the ground, far_<n>: a car as it is seen from afar"""
    import cv2, fast_simplification as fs; from scipy.spatial import cKDTree; W = HERE / 'work/props'; z = np.load(W / f'{n}.npz'); T = OUT / 'textures'
    for s, q in (('', 90), ('_normal', 90), ('_rough', 88)): im = cv2.imread(str(W / f'{n}{s}.png')); cv2.imwrite(str(T / f'{n}{s}.jpg'), im if s != '_rough' else cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, q])
    def put(name, v, nr, u, c, a, i, mat):
        f = [(v @ C3.T).astype('<f4'), (nr @ C3.T).astype('<f4'), np.asarray(u, '<f4'), np.c_[c, np.full(len(v), 255)].astype('u1') if c.shape[1] == 3 else c.astype('u1'), np.zeros((len(v), 4), 'u1'), np.c_[np.zeros((len(v), 3)), u8(a)].astype('u1')]; b = np.concatenate([np.round(f[0], 4).view('u1').reshape(len(v), -1), np.round(f[1], 2).view('u1').reshape(len(v), -1), np.round(f[2], 4).view('u1').reshape(len(v), -1), f[3], f[5]], 1); _, k, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); o = np.argsort(k); r = np.empty(len(k), int); r[o] = np.arange(len(k)); k = k[o]; j = r[w.ravel()][i]
        g.count += len(j); g.vc += len(k); g.node(True, name=name, mesh=g.mesh(name, [dict(attributes=dict(POSITION=g.acc(f[0][k], 'VEC3', mm=True), NORMAL=g.normals(f[1][k]), TEXCOORD_0=g.acc(f[2][k], 'VEC2'), COLOR_0=g.acc(f[3][k], 'VEC4', norm=True), _LIGHT=g.acc(f[4][k], 'VEC4', norm=True), _LIGHT2=g.acc(f[5][k], 'VEC4', norm=True)), indices=g.index(j, len(k)), material=mat)])); print('  ', name, len(j), 'triangles', len(k), 'corners')
    see = np.repeat(z['a'].reshape(-1, 3).max(1) > .012, 3); z = dict(z); z.update({q: z[q][see] for q in 'vnua'})                                                      # what nobody can see from outside is left out
    M = lambda **k: (g.J['materials'].append(k), len(g.J['materials']) - 1)[1]; F = lambda m: np.arange(m).reshape(-1, 3); uv = np.c_[z['u'][:, 0], 1 - z['u'][:, 1]]
    put(f'prop_{n}', z['v'], z['n'], uv, np.full((len(z['v']), 3), WHITE), z['a'], F(len(z['v'])), M(name=f'prop_{n}', pbrMetallicRoughness=dict(baseColorTexture=g.tex(f'{n}.jpg'), metallicRoughnessTexture=g.tex(f'{n}_rough.jpg'), metallicFactor=0., roughnessFactor=1.), normalTexture=g.tex(f'{n}_normal.jpg')))
    if 'shade' not in g.mt: g.mt['shade'] = M(name='prop_shade', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorFactor=[0, 0, 0, 1], metallicFactor=0., roughnessFactor=1.))
    gv = z['gv'].astype('f4') + [0, 0, .012]; ga = np.clip(z['ga'], 0, 1); put(f'shade_{n}', gv, np.tile([0., 0, 1], (len(gv), 1)), gv[:, :2], np.c_[np.zeros((len(gv), 3)), u8(ga)], 1 - ga, z['gi'][(ga[z['gi']] > .004).any(1)], g.mt['shade'])
    if not n.startswith('car'): return
    q = np.load(W / f'{n}_lite.npz'); v, i = fs.simplify(q['v'].astype('f4'), q['i'].astype('i4'), target_reduction=1 - 900 / len(q['i']), agg=5); nr = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); l = np.linalg.norm(nr, axis=1); i, nr = i[l > 1e-9], (nr / np.maximum(l, 1e-12)[:, None])[l > 1e-9]; V = v[i].reshape(-1, 3); N = np.repeat(nr, 3, 0); c = V.reshape(-1, 3, 3).mean(1, keepdims=True); A = np.load(ROOT / f'assets/{n}.npz'); t = cKDTree(A['v']); _, k = t.query((V * .85 + np.repeat(c[:, 0], 3, 0) * .15), k=24); col = A['col']; S = col.shape[0]; px = (A['u'] % 1 * (S - 1)).astype(int); C = (col[px[k][..., 1], px[k][..., 0], :3] / 255.) ** 2.2; w = np.maximum((A['n'][k] * N[:, None]).sum(2), .02) ** 2; C = (C * w[..., None]).sum(1) / w.sum(1)[:, None]; C = C.reshape(-1, 3, 3); C[:] = C.mean(1, keepdims=True); _, h = cKDTree(z['v']).query(V)
    if 'far' not in g.mt: g.mt['far'] = M(name='prop_far', pbrMetallicRoughness=dict(metallicFactor=0., roughnessFactor=.45))
    put(f'far_{n}', V, N, np.zeros((len(V), 2)), np.clip(C.reshape(-1, 3) / 2.3, 0, 1) ** .5 * 255, z['a'][h], F(len(V)), g.mt['far'])
def things():
    g = File()
    for k in range(7): d, l1, l2 = load(f'sign{k + 1}'); g.node(True, name=f'sign_{k + 1}', mesh=g.solid(f'sign_{k + 1}', d, l1, l2, np.ones(len(d['i']), bool)))
    for n in PROPS: prop(g, n)
    g.save(OUT / 'things.glb'); print('things', g.count, 'triangles')
if __name__ == '__main__':
    a = ARGS or ['open', 'textures', 'pieces', 'things']
    if 'open' in a: openness([q for q in a if q in PIECES] or PIECES)
    if 'textures' in a: textures()
    if 'pieces' in a: pieces([q for q in a if q in PIECES] or PIECES)
    if 'things' in a: things()
