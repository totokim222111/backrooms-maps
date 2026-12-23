"""export.py: the hall, the living room, the tree and the things as glTF (Y up, metres) -> game/out
hall.glb, room.glb, tree.glb   the place, with two sets of baked light at every corner
things.glb                     what can be taken, worn, opened or left behind: one node for each place where it stands
light, cube root coded: value^3 * 16.  _LIGHT rgb = string of lights + tree + window + lamps, a = television;  _LIGHT2 = fire, tubes far, tubes middle, tubes near"""
import sys, os, json, numpy as np, pathlib, cv2
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT); (OUT / 'textures').mkdir(parents=True, exist_ok=True)
import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from glb import Glb; from mats import M as MT, NAMES, TEX; from kit import *
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); C4 = np.eye(4); C4[:3, :3] = C3; WHO = 'Merry Christmas, Level 0'; LMAX = 16.; LUM = np.array([.3, .59, .11], 'f4')
un9 = lambda c: np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1).astype('f4') * np.exp2((c >> 27).astype('f4') - 24)[..., None]
u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1'); enc = lambda a: u8(np.cbrt(np.clip(np.asarray(a) / LMAX, 0, 1)))
def fold(L):
    """12 lamps x rgb -> steady rgb, television, fire, three rows of tubes (as light of the mean colour below)"""
    st = L[:, 4] + .82 * (L[:, 6] + L[:, 7]) + L[:, 9] + L[:, 10]; return np.c_[enc(st), enc(L[:, 8] @ LUM)], enc(np.stack([(L[:, 5] + .9 * L[:, 11]) @ LUM, L[:, 0] @ LUM, L[:, 1] @ LUM, (L[:, 2] + L[:, 3]) @ LUM], -1))
z = np.load('data/probes.npz'); PN, PS, P0 = z['n'], float(z['s']), z['p0']; PL = un9(z['lit']).reshape(*PN[::-1], 6, 12, 3); OK = z['ok'].reshape(*PN[::-1]) > .5                  # z y x
def probe(p, n):
    """light of the grid at places p with normals n: like probe() in gl/render.glsl"""
    q = np.clip((p + n * .06 - P0) / PS, 0, PN - 1.001); i = q.astype(int); f = q - i; s = np.zeros((len(p), 12, 3), 'f4'); W = np.full(len(p), 1e-5); n2 = n * n; side = np.where(n > 0, 0, 1) + np.array([0, 2, 4])
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); j = np.minimum(i + o, PN - 1); w = np.prod(np.where(o, f, 1 - f), 1) * (OK[tuple(j[:, ::-1].T)] * .999 + .001); W += w; A = PL[tuple(j[:, ::-1].T)]
        for a in range(3): s += (w * n2[:, a])[:, None, None] * A[np.arange(len(p)), side[:, a]]
    return s / W[:, None, None]
def unit_n(n, p, j):
    n = np.asarray(n, 'f4').copy(); l = np.linalg.norm(n, axis=1); bad = l < .5
    if bad.any(): n[bad] = (0, 0, 1)
    return (n / np.linalg.norm(n, axis=1, keepdims=True)).astype('<f4')
def textures():
    c, n = np.load(ROOT / 'tex/color.npy', mmap_mode='r'), np.load(ROOT / 'tex/normal.npy', mmap_mode='r'); used = {q['tex'] for q in MT.values()} | {q['nrm'] for q in MT.values()}; tot = 0
    for i, t in enumerate(TEX):
        if i not in used or i >= len(c): continue
        S = 2048 if t in ('wall', 'carpet', 'signs', 'night', 'rug', 'photo', 'brick') else 1024; a = np.asarray(c[i]); alpha = a.shape[-1] == 4 and a[..., 3].min() < 250 and t in ('flake', 'prints'); a = cv2.resize(a[..., [2, 1, 0, 3]] if alpha else a[..., 2::-1], (S, S), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(OUT / f'textures/{t}.{"png" if alpha else "jpg"}'), a, [] if alpha else [cv2.IMWRITE_JPEG_QUALITY, 88])
        if any(q['nrm'] == i for q in MT.values()): m = cv2.resize(np.asarray(n[i])[..., :3], (S, S), interpolation=cv2.INTER_AREA); m[..., 1] = 255 - m[..., 1]; cv2.imwrite(str(OUT / f'textures/{t}_normal.jpg'), m[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('textures', sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) >> 20, 'MB', len(list((OUT / 'textures').iterdir())))
class File(Glb):
    def __init__(s): super().__init__(WHO); s.mt, s.im = {}, {}; s.count = s.vc = 0
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f[:-4])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n):
        if n in s.mt: return s.mt[n]
        q = MT[n]; p = dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=float(q['metal']), roughnessFactor=float(max(q['rough'], .04))); m = dict(name=n, pbrMetallicRoughness=p); t = TEX[q['tex']] if q['tex'] >= 0 else None; x = '.png' if t in ('flake', 'prints') else '.jpg'
        if t: p['baseColorTexture'] = s.tex(t + x)
        if q['nrm'] >= 0: m['normalTexture'] = s.tex(TEX[q['nrm']] + '_normal.jpg')
        e = np.array(q['emis'], float)
        if e.sum() > 0 and n != 'screen':
            m['emissiveFactor'] = e.tolist(); m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=float(q['gain']))); s.ext.add('KHR_materials_emissive_strength')
            if t: m['emissiveTexture'] = s.tex(t + x)
        if q['kind'] == 1: m.update(alphaMode='BLEND', doubleSided=True); p['baseColorFactor'] = [.95, .97, .97, .12]
        if q['kind'] == 3: m.update(alphaMode='MASK' if n == 'flake' else 'BLEND', doubleSided=True)
        if q['two']: m['doubleSided'] = True
        s.J['materials'].append(m); s.mt[n] = len(s.J['materials']) - 1; return s.mt[n]
    def prim(s, n, v, nn, u, i, c, l1, l2):
        """corners that no triangle uses are left out, equal ones are joined"""
        k, j = np.unique(i, return_inverse=True); q = MT[n]; sc = q['s'] if q['s'] > 0 else 1.; col = np.array(q['c']) * c[k]; f = dict(p=(v[k] @ C3.T).astype('f4'), n=(nn[k] @ C3.T).astype('f4'), u=(u[k] / sc).astype('f4')); f['c'] = np.c_[u8(np.clip(col / 2.3, 0, 1) ** .5), np.full(len(k), 255, 'u1')]; f['l'] = l1[k]; f['m'] = l2[k]
        b = np.concatenate([np.round(f['p'], 4).view('u1').reshape(len(k), -1), np.round(f['n'], 2).astype('f4').view('u1').reshape(len(k), -1), np.round(f['u'], 4).view('u1').reshape(len(k), -1), f['c'], f['l'], f['m']], 1); _, a, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); j = w.ravel()[j.ravel()].reshape(-1, 3)
        j = j[(j[:, 0] != j[:, 1]) & (j[:, 1] != j[:, 2]) & (j[:, 0] != j[:, 2])]; j = j[np.argsort(j.min(1), kind='stable')]; A = dict(POSITION=s.acc(f['p'][a], 'VEC3', mm=True), NORMAL=s.acc(unit_n(f['n'][a], f['p'][a], j), 'VEC3'), TEXCOORD_0=s.acc(f['u'][a], 'VEC2'), COLOR_0=s.acc(f['c'][a], 'VEC4', norm=True), _LIGHT=s.acc(f['l'][a], 'VEC4', norm=True), _LIGHT2=s.acc(f['m'][a], 'VEC4', norm=True))
        s.count += len(j); s.vc += len(a); return dict(attributes=A, indices=s.index(j, len(a)), material=s.material(n))
    def solid(s, name, d, l1, l2, keep=None): k = np.ones(len(d['i']), bool) if keep is None else keep; return s.mesh(name, [s.prim(NAMES[m], d['v'], d['n'], d['u'], d['i'][k & (d['m'] == m)], d['c'], l1, l2) for m in np.unique(d['m'][k])])
def tints():
    """mean colour of each lamp's light, weighted by how much of it there is"""
    L = un9(np.load('data/light.npy', mmap_mode='r')[::7]); f = lambda q: (q.sum(0) / (q @ LUM).sum()).round(3).tolist(); return dict(television=[.80, .98, 1.32], fire=f(L[:, 5] + .9 * L[:, 11]), tubes=[f(L[:, 0]), f(L[:, 1]), f(L[:, 2] + L[:, 3])])
def place():
    d = dict(np.load('data/static.npz')); l1, l2 = fold(un9(np.load('data/light.npy'))); c = d['v'][d['i']].mean(1); SP = json.load(open('data/spots.json')); T = np.array(SP['tree']); nm = np.array(NAMES)[d['m']]; tree = (np.hypot(c[:, 0] - T[0], c[:, 1] - T[1]) < 1.02) & (c[:, 1] < 5.44) & (c[:, 2] > .02) & (c[:, 2] < 2.62) & ~np.isin(nm, ['wall', 'carpet', 'ceil', 'trim', 'brick', 'stone', 'photo', 'curtain']) & (c[:, 0] < -.88) & (c[:, 0] > -2.93); room = (np.abs(c[:, 0]) < 3.05) & (c[:, 1] > -.02) & (c[:, 1] < 9) & ~tree
    for name, k in (('hall', ~room & ~tree), ('room', room), ('tree', tree)): g = File(); g.node(True, name=name, mesh=g.solid(name, d, l1, l2, k)); g.save(OUT / f'{name}.glb'); print(name, g.count, 'triangles', g.vc, 'corners', flush=True)
LESS = dict(santa0=70000, slippers=26000, cookies0=32000, cookies1=32000, blanket=40000)
def less(d, want):
    """fewer triangles for the soft things: every material on its own, places welded, the rest taken from the nearest corner of the full shape"""
    import fast_simplification as fs; from scipy.spatial import cKDTree; out = {k: [] for k in d}; b = 0; T = len(d['i'])
    for m in np.unique(d['m']):
        t = d['i'][d['m'] == m]; c, k = np.unique(t, return_inverse=True); k = k.reshape(-1, 3); q, w = np.unique(np.round(d['v'][c], 5), axis=0, return_inverse=True); f = w.ravel()[k]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        v, f = fs.simplify(q.astype('f4'), f.astype('i4'), target_reduction=max(0., 1 - want / T)); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f[np.linalg.norm(fn, axis=1) > 1e-14]
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True); V = v[f].reshape(-1, 3); G = np.repeat(fn, 3, 0)          # corners apart, so a sheet's two sides and hard edges keep their own normals
        _, j = cKDTree(d['v'][c]).query(V, k=12); j = c[j]; j = np.take_along_axis(j, np.argmax((d['n'][j] * G[:, None]).sum(2) - .02 * np.arange(12), 1)[:, None], 1)[:, 0]
        key = np.concatenate([np.round(V, 5), np.round(d['n'][j], 2), np.round(d['u'][j], 4)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); j = j[first]; r = dict(v=V[first], n=d['n'][j], u=d['u'][j], c=d['c'][j], i=(inv.reshape(-1, 3) + b), m=np.full(len(f), m), f=np.full(len(f), d['f'][d['m'] == m][0])); b += len(first)
        for k_ in out: out[k_].append(r[k_])
    return {k: np.concatenate(v).astype(d[k].dtype) for k, v in out.items()}
def things():
    import scene, story as St; SP = St.SP; g = File(); n_ = 0
    class S_: dyn = dict.fromkeys([f[:-4] for f in os.listdir('data/th')])
    before = {n: M for n, M, *_ in scene.at(S_(), 60.)}; D = {}
    def put(node, thing, M, **ex):
        nonlocal n_
        if thing not in D: D[thing] = dict(np.load(f'data/th/{thing}.npz')); D[thing] = less(D[thing], LESS[thing]) if thing in LESS else D[thing]
        d = D[thing]; R = M[:3, :3]; w = d['v'] @ R.T + M[:3, 3]; nn = d['n'] @ np.linalg.inv(R); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); d2 = d
        if np.linalg.det(R) < 0: d2 = dict(d, i=d['i'][:, ::-1])
        l1, l2 = fold(probe(w, nn)); G = C4 @ M @ C4.T; g.node(True, name=node, mesh=g.solid(node, d2, l1, l2), matrix=np.round(G.T.ravel(), 5).tolist(), extras=dict(thing=thing, **ex)); n_ += 1
    A = scene.common(60., False); B = scene.common(190., True); I = np.eye(4); up = mat(p=St.BOX) @ rot(8); C = np.array(SP['clock'])
    for n, M, *_ in A:
        if n in ('hour', 'minute'): continue
        put({'slippers': 'slippers_guest', 'dig1': 'digits_before'}.get(n, n), n, M, when='before')
    put('hour', 'hour', mat(p=C)); put('minute', 'minute', mat(p=C - (0, .001, 0)))
    put('slippers_mine', 'slippers', rot(3, 'z', (-.41, 2.97, .0125)))
    for n, M, *_ in B:
        if n in ('hour', 'minute'): continue
        put({'slippers': 'slippers_moved', 'dig0': 'digits_after'}.get(n, n), n, M, when='after')
    put('blanket', 'blanket', scene.LAPM, when='after'); put('folded', 'folded', mat(p=(-.44, 2.44, .485)) @ rot(12) @ rot(4, 'x'), when='after')
    put('box', 'box', up, when='after'); put('lid', 'lid', up @ mat(p=(0, 0, .110)), when='after'); put('lid_off', 'lid', mat(p=St.BOX + (-.36, -.10, .004)) @ rot(-12), when='after'); put('tag', 'tag', up @ mat(p=(.048, -.121, .118)) @ rot(-9, 'y') @ rot(-7, 'x'), when='after'); put('tape', 'vhs', up @ mat(p=(0, .0, .098)) @ rot(-10), when='after')
    for i, (n, M, f, e) in enumerate(scene.PRINTS): put(f'print_{i:02d}', n, M, when='after', strength=round(e, 2))
    put('visitor', 'santa0', rot(180, 'z', (-1.02, -1.55, 0)), when='behind you'); g.save(OUT / 'things.glb'); print('things', n_, 'nodes', g.count, 'triangles')
if __name__ == '__main__':
    a = sys.argv[1:] or ['textures', 'place', 'things']
    if 'tints' in a: print(tints())
    if 'textures' in a: textures()
    if 'place' in a: place()
    if 'things' in a: things()
