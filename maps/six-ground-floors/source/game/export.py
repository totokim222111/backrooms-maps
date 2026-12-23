"""export.py (after lite.sh and bake.py in game/work): the mall and its things as glTF, Y up, metres -> game/out
floor_1..6.glb + shell.glb  the place. COLOR_0 tint, _LIGHT baked light (square root, 2.5 = 1), _STATE lamp seen / light left when the floor is closed / floor / quarter
things.glb                  every figure and machine once, and a node for each place where one stands"""
import sys, os, json, numpy as np, pathlib
HERE = pathlib.Path(__file__).resolve().parent; W = HERE / 'work'; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(W), str(ROOT)]; os.chdir(ROOT); (OUT / 'textures').mkdir(parents=True, exist_ok=True)
from glb import Glb; import cv2, mats; from mats import M as MT, NAMES, TEX
from rt import EMK, TEM
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); C4 = np.eye(4); C4[:3, :3] = C3; WHO = 'Six Ground Floors'; LMAX = 6.25
un9 = lambda c: np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1).astype('f4') * np.exp2((c >> 27).astype('f4') - 24)[..., None]
u8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1')
def unit(n, p, j):
    """normals of length one; a corner that got none takes that of its triangles"""
    n = np.asarray(n, 'f4').copy(); l = np.linalg.norm(n, axis=1); bad = l < .5
    if bad.any(): q = np.zeros_like(p, 'f8'); w = np.cross(p[j[:, 1]] - p[j[:, 0]], p[j[:, 2]] - p[j[:, 0]]).astype('f8'); [np.add.at(q, j[:, k], w) for k in range(3)]; q /= np.maximum(np.linalg.norm(q, axis=1), 1e-30)[:, None]; q[np.linalg.norm(q, axis=1) < .5] = (0, 1, 0); n[bad] = q[bad]; print('normals mended', int(bad.sum()))
    return (n / np.linalg.norm(n, axis=1, keepdims=True)).astype('<f4')
def textures():
    c, n = np.load(ROOT / 'tex/color.npy', mmap_mode='r'), np.load(ROOT / 'tex/normal.npy', mmap_mode='r'); used = {q['tex'] for q in MT.values()} | {q['nrm'] for q in MT.values()}
    for i, t in enumerate(TEX):
        if i not in used or i >= len(c): continue
        cv2.imwrite(str(OUT / f'textures/{t}.jpg'), c[i][..., 2::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
        if any(q['nrm'] == i for q in MT.values()): m = n[i][..., :3].copy(); m[..., 1] = 255 - m[..., 1]; cv2.imwrite(str(OUT / f'textures/{t}_normal.jpg'), m[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('textures', sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) >> 20, 'MB', len(list((OUT / 'textures').iterdir())))
class File(Glb):
    def __init__(s): super().__init__(WHO); s.mt, s.im = {}, {}
    def tex(s, f):
        if f not in s.im: s.J['images'].append(dict(uri='textures/' + f, name=f[:-4])); s.J['textures'].append(dict(source=len(s.J['images']) - 1, sampler=0)); s.im[f] = len(s.J['textures']) - 1
        return dict(index=s.im[f])
    def material(s, n):
        if n in s.mt: return s.mt[n]
        q = MT[n]; p = dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=float(q['metal']), roughnessFactor=float(max(q['rough'], .04))); m = dict(name=n, pbrMetallicRoughness=p); t = TEX[q['tex']] if q['tex'] >= 0 else None
        if n[:2] == 'a_': t = n[2:]
        if t: p['baseColorTexture'] = s.tex(t + '.jpg')
        if q['nrm'] >= 0: m['normalTexture'] = s.tex(TEX[q['nrm']] + '_normal.jpg')
        e = np.array(q['emis'], float); k = EMK.get(n, 1.); g = TEM.get(n, 0)
        if e.sum() > 0 or g:
            m['emissiveFactor'] = [1, 1, 1] if g and e.sum() == 0 else e.tolist(); k = g if g and e.sum() == 0 else k
            if t: m['emissiveTexture'] = s.tex(t + '.jpg')
            m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=float(k))); s.ext.add('KHR_materials_emissive_strength')
        if n in ('glass', 'water', 'jet', 'steam'): m.update(alphaMode='BLEND', doubleSided=True); p['baseColorFactor'] = dict(glass=[.9, .95, .92, .10], water=[.35, .62, .60, .35]).get(n, [.85, .93, .95, .35]); p['roughnessFactor'] = .04
        if n in ('leaf', 'awning', 'grille'): m['doubleSided'] = True
        s.J['materials'].append(m); s.mt[n] = len(s.J['materials']) - 1; return s.mt[n]
    def prim(s, n, v, nn, u, i, c=None, light=None, state=None):
        """corners that no triangle uses are left out, equal ones are joined"""
        k, j = np.unique(i, return_inverse=True); q = MT[n]; sc = q['s'] if q['s'] > 0 else 1.; col = np.array(q['c']) * (1 if c is None else c[k]); f = dict(p=(v[k] @ C3.T).astype('f4'), n=(nn[k] @ C3.T).astype('f4'), u=(u[k] / sc).astype('f4'))
        f['c'] = np.c_[u8(np.broadcast_to(np.clip(col, 0, 1), (len(k), 3))), np.full(len(k), 255, 'u1')]
        if light is not None: f['l'] = light[k]; f['s'] = state[k]
        b = np.concatenate([np.round(f['p'], 4).view('u1').reshape(len(k), -1), np.round(f['n'], 3).astype('f4').view('u1').reshape(len(k), -1), np.round(f['u'], 4).view('u1').reshape(len(k), -1)] + [f[x] for x in 'cls' if x in f], 1); _, a, w = np.unique(np.ascontiguousarray(b).view(f'V{b.shape[1]}').ravel(), return_index=True, return_inverse=True); j = w.ravel()[j.ravel()].reshape(-1, 3)
        o = np.argsort(j.min(1), kind='stable'); j = j[o]; A = dict(POSITION=s.acc(f['p'][a], 'VEC3', mm=True), NORMAL=s.acc(unit(f['n'][a], f['p'][a], j), 'VEC3'), TEXCOORD_0=s.acc(f['u'][a], 'VEC2'), COLOR_0=s.acc(f['c'][a], 'VEC4', norm=True))
        if light is not None: A['_LIGHT'] = s.acc(f['l'][a], 'VEC4', norm=True); A['_STATE'] = s.acc(f['s'][a], 'VEC4', norm=True)
        s.count = getattr(s, 'count', 0) + len(j); s.vc = getattr(s, 'vc', 0) + len(a); return dict(attributes=A, indices=s.index(j, len(a)), material=s.material(n))
def place():
    d = dict(np.load(W / 'data/static.npz')); L = un9(np.load(W / 'data/light.npy')); vis = np.load(W / 'data/vis.npy'); N = len(d['v']); own = np.zeros(N, int); own[d['i'].ravel()] = np.repeat(d['f'], 3); F, Q = own // 4, own % 4
    allon = L.sum(1); rest = L[:, 11] + L[:, 10] * .5; oth = np.zeros(N, 'f4'); lum = lambda a: a @ np.array([.3, .59, .11], 'f4')
    rest = rest + L[:, 4:10].sum(1) * 1.; ratio = np.clip(lum(rest) / np.maximum(lum(allon), 1e-4), 0, 1); light = np.c_[u8(np.sqrt(np.clip(allon / LMAX, 0, 1))), np.full(N, 255, 'u1')]; state = np.c_[u8(vis), u8(ratio), (F * 32).astype('u1'), (Q * 64).astype('u1')]
    print('light max', allon.max().round(1), 'clipped', float((allon > LMAX).any(1).mean()).__round__(4), 'left when closed', ratio.mean().round(3), 'lamp', vis.min(), vis.max(), vis.mean().round(3)); fm = d['f']; tot = 0
    for k in range(7):
        g = File(); g.J['samplers'] = [dict(magFilter=9729, minFilter=9987)]
        for q in range(4):
            t = fm == k * 4 + q
            if not t.any(): continue
            P = [g.prim(NAMES[m], d['v'], d['n'], d['u'], d['i'][t & (d['m'] == m)], d['c'], light, state) for m in np.unique(d['m'][t])]; name = (f'floor_{k}' if k else 'shell') + f'_{q}'; g.node(True, name=name, mesh=g.mesh(name, P), extras=dict(floor=k, quarter=q))
        f = OUT / (f'floor_{k}.glb' if k else 'shell.glb'); g.save(f); tot += f.stat().st_size; print(f.name, g.count, 'triangles', g.vc, 'corners', round(f.stat().st_size / 1e6, 1), 'MB', flush=True)
    print('place', round(tot / 1e6, 1), 'MB')
def lighter(n, want):
    """a figure with fewer triangles: shape simplified, colours and materials taken from the nearest place of the full one"""
    import fast_simplification as fs; from scipy.spatial import cKDTree; f = ROOT / f'assets/m_{n}.npz'; tx = not f.exists(); z = np.load(ROOT / f'assets/{n}.npz' if tx else f); v, i = z['v'].astype('f4'), z['i']; _, a, w = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); V, I = v[a], w.ravel()[i]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    p, t = fs.simplify(V, I.astype('i4'), 1 - want / len(I), agg=4); T = cKDTree(v); k = T.query(p)[1]; nn = z['n'][k]
    if tx: return dict(v=p, n=nn, u=z['u'][k], c=np.ones((len(p), 3), 'f4'), i=t, m=np.full(len(t), 'a_' + n))
    fc = cKDTree(v[i].mean(1)).query(p[t].mean(1))[1]; m = z['m'][fc]; g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); ax = np.abs(g).argmax(1); P = p[t].reshape(-1, 3); X = np.repeat(ax, 3); u = np.where((X == 0)[:, None], P[:, [1, 2]], np.where((X == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]]))
    return dict(v=P, n=nn[t].reshape(-1, 3), u=u, c=z['c'][k][t].reshape(-1, 3), i=np.arange(len(P)).reshape(-1, 3), m=m)
def things():
    import things as Th, story as St, models, city; from kit import Mesh, X, Y, Z, mat, rot, aff
    for n in ('koi', 'horse', 'bear'): z = np.load(ROOT / f'assets/{n}.npz'); cv2.imwrite(str(OUT / f'textures/{n}.jpg'), cv2.resize(z['col'][..., 2::-1], (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 91])
    def step(): m = Mesh(); m.panel((0, -.5, 0), X * .4, Y * 1., 'step'); m.u[-1] = np.array([(0., 0.), (0., 1.), (1., 0.), (1., 1.)]); m.panel((0, .5, -.4), -Y * 1., Z * .4, 'step', uv=(0, 0, 1, 1)); return m
    def ball(): m = Mesh(); t = np.linspace(-np.pi / 2, np.pi / 2, 33); m.lathe([(6 * np.cos(q) + 1e-5, 6 * np.sin(q)) for q in t], 'water', 96, hard=180); return m
    D = {n: lighter(n, w) for n, w in dict(dress=7000, suit=7000, red=9000, cam=12000, koi=2400, horse=3600, bear=2600).items()}
    for n, f in dict(loco=models.loco, popcorn=models.pop, wagon=Th.car, lift_cab=Th.cab, lift_door=Th.door, carousel=Th.caro, pole=Th.pole, balloon=Th.balloon, shutter=Th.shutter, step=step, water_ball=ball).items(): d = f().done(); d['m'] = np.array(NAMES)[d['m']]; D[n] = d
    g = File(); g.J['samplers'] = [dict(magFilter=9729, minFilter=9987)]; ID = {}
    for n, d in D.items(): g.count = 0; ID[n] = g.mesh(n, [g.prim(m, d['v'], d['n'], d['u'], d['i'][d['m'] == m], d['c']) for m in np.unique(d['m'])]); print(n, g.count, end='; ')
    class S_: dyn = dict.fromkeys(('red', 'cam', 'dress', 'suit', 'horse', 'loco', 'pop', 'bear')); add = lambda s, n, d: None
    S = S_(); keep = Th.asset, Th.swim, Th.lane_steps, Th.pit_steps; Th.asset = lambda n: None; Th.swim = Th.lane_steps = Th.pit_steps = lambda *a: None; Th.load(S); rows = []
    def put(name, mesh, M, **ex): G = C4 @ M @ C4.T; k = np.linalg.norm(G[:3, 0]); g.node(True, name=name, mesh=ID[mesh], matrix=np.round(G.T.ravel(), 5).tolist(), **(dict(extras=ex) if ex else {}))
    ren = dict(pop='popcorn')
    for i, (w, M, fl, em, ti) in enumerate(S.stat): f, p, a, _ = [s for s in S.spots if s[3] in S.dyn and s[3] != 'cam' and s[0] != 5][len(rows)]; rows.append(0); put(f'{ren.get(w, w)}_{i:03d}', ren.get(w, w), M, floor=f, tint=[round(float(q), 3) for q in ti])
    for w, p, a, i in S.five: put(f'{w}_f5_{i:03d}', w, city.frame(5) @ rot(a, p=p) @ Th.flip(i, w), floor=5, tint=[round(float(q), 3) for q in Th.tint(i, w)])
    F3 = city.frame(3); put('carousel', 'carousel', F3, floor=3)
    for i in range(18): r = (3.35, 2.15)[i % 3 == 2]; a = 2 * np.pi * i / 18; M = F3 @ aff((-np.sin(a), np.cos(a), 0), (-np.cos(a), -np.sin(a), 0), (0, 0, 1), (r * np.cos(a), r * np.sin(a), 0)); put(f'horse_{i:02d}', 'horse', M @ mat(p=(0, 0, .62 + .16 * np.sin(i * 2.1))), floor=3); put(f'pole_{i:02d}', 'pole', M @ mat(p=(0, 0, .36)), floor=3)
    for i, b in enumerate(Th.BAL): u = -b['d']; put(f'balloon_{i:02d}', 'balloon', aff(*Th._yaw(u, np.cross(u, Z) + 1e-3), b['d'] * b['r']), tint=[round(float(q), 3) for q in b['c']])
    for i, (f, q, M) in enumerate(S.shut): put(f'shutter_{i:02d}', 'shutter', M @ mat(k=(6.6, 1, .02)), floor=f, quarter=q, closed=2.93)
    put('water_ball', 'water_ball', np.eye(4)); s0 = float(St.train_s(150.))
    for j, off in enumerate((0, 2.35, 4.35, 6.35)): P, U = St.rail_at(np.array([s0 - off - .25, s0 - off + .25, s0 - off])); from kit import unit; T_ = unit(P[1] - P[0]); up = unit(U[2]); put('loco' if j == 0 else f'wagon_{j}', 'wagon' if j else 'loco', aff(T_, np.cross(up, T_), up, P[2] + up * .05))
    C = St.cab_frame(200.); put('lift_cab', 'lift_cab', C); [put(f'lift_door_{i}', 'lift_door', C @ mat(p=(x, sy * .5, 0))) for i, (x, sy) in enumerate(((1.04, -1), (1.04, 1), (-1.04, -1), (-1.04, 1)))]
    put('shopper', 'red', city.frame(1) @ rot(200, p=(3.4, -5.0, 0)), floor=1); put('visitor', 'cam', city.frame(1) @ rot(180, p=(-11.0, -7.80, .30)), floor=1)
    lanes = [dict(at=np.round((C4 @ M @ C4.T).T.ravel(), 5).tolist(), dir=int(s)) for M, s in Th.LANE]; pit = [dict(at=np.round((C4 @ M @ C4.T).T.ravel(), 5).tolist(), dir=int(s)) for M, s in Th.PL1]; from parts import step_edge
    e = np.array([step_edge(q) for q in np.linspace(0, 35.5, 143)]); P, U = city.railway(); r = np.linspace(0, len(P), 720, endpoint=False).astype(int); f = OUT / 'things.glb'; g.save(f); print('\nthings', len(g.J['nodes']), 'nodes', round(f.stat().st_size / 1e6, 1), 'MB')
    fish = [{k: round(float(v), 4) for k, v in q.items()} for q in Th.FISH]; T = np.arange(0, St.END + .01, .25); cam = [St.cam(t) for t in T]; q3 = lambda p: np.round(np.asarray(p) @ C3.T, 4).tolist()
    json.dump(dict(lanes=lanes, pit=pit, step_path=np.round(e, 4).tolist(), pit_path=[[-18.9, -4.8], [-17.9, -4.8], [-17.2, -4.55], [-12.9, -.25], [-12.2, 0], [-11.9, 0]], steps_per_second=float(St.SPD), rail=dict(points=q3(P[r]), ups=q3(U[r]), length=round(float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 2)), fish=fish), open(OUT / 'moving.json', 'w'), separators=(',', ':'))
    json.dump(dict(step=.25, close={str(k): v for k, v in St.CLOSE.items()}, open=St.OPEN, black=St.BLACK, position=[q3(c[0]) for c in cam], up=[q3(np.cross(c[1], c[3])) for c in cam], ahead=[q3(c[3]) for c in cam], fov=[round(St.fov(t), 2) for t in T]), open(OUT / 'film.json', 'w'), separators=(',', ':'))
if __name__ == '__main__':
    a = sys.argv[1:] or ['textures', 'place', 'things']; [globals()[k]() for k in a]
