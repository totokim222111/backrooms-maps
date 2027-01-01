"""python export.py [look|rooms|far|things|scene] : the snack bar that doubles -> the files of this map
One cell = one room: x -2.37..2.37, y 0..4.40, z 0..2.80, one storey 3.10. The pictures hold the light of the lamps already, so every surface shines by itself."""
import sys, json, math, pathlib, types, numpy as np, cv2
K_ = pathlib.Path(__file__).resolve().parent; OUT = K_.parent; sys.path[:0] = [str(K_)]
from pack import *; import kit as K, bottle as B
L_ = Look(OUT); OUT.mkdir(parents=True, exist_ok=True); RAW = K.M / 'raw'; TEX = K.TEX
PIC = {f'{s}_{k}': (TEX / f'{s}-{k}-lit.png') for s in 'AC' for k in ('floor', 'ceil', 'left', 'right')} | {f'{s}_back': TEX / f'{s}-back-raw.png' for s in 'ABC'} | {'top': TEX / 'top-lit.png', 'lamp': TEX / 'C-ceil-raw.png'}; NAME = dict(A='shop', B='empty', C='yellow')
file = lambda k: k if k in ('top', 'lamp') else f'{NAME[k[0]]}_{k[2:]}'
def frost(a, box, s):
    """what stands behind the glass of the fridge, without labels"""
    x0, y0, x1, y1 = box; r = a[y0:y1, x0:x1]; b = cv2.GaussianBlur(r, (0, 0), s); m = np.zeros(r.shape[:2], 'f4'); e = max(2, int(s * .6)); m[e:-e, e:-e] = 1; m = cv2.GaussianBlur(m, (0, 0), e / 2)[..., None]; a[y0:y1, x0:x1] = (r * (1 - m) + b * m).astype('u1'); return a
def look(draw):
    if draw:
        for k, f in PIC.items():
            a = cv2.imread(str(f))[..., ::-1].copy()
            if k == 'A_back': h, w = a.shape[:2]; a = frost(a, (int(.978 * w), int(.33 * h), w, int(.94 * h)), 11)
            if k == 'lamp': h, w = a.shape[:2]; a = a[int(.30 * h):int(.74 * h), int(.24 * w):int(.345 * w)]
            L_.picture(file(k), a, 1024, 88)
        for s, n in (('A', 'W1e'), ('B', 'W2e')):
            a = cv2.imread(str(RAW / f'{n}.png'))[..., ::-1].copy()
            if s == 'A': k = a.shape[1] / 1600; a = frost(a, (int(1086 * k), int(364 * k), int(1186 * k), int(604 * k)), 15)
            L_.picture(f'{NAME[s]}_front', a[int(.18 * a.shape[0]):int(.80 * a.shape[0]), int(.28 * a.shape[1]):int(.78 * a.shape[1])], 1400, 90)
    for k in PIC: L_.add(file(k), glow=(1, 1, 1) if k != 'lamp' else (11, 11, 11), colour=(0, 0, 0), rough=.9, tex=file(k), repeat=None, kind='light', more=dict(instance_light=True))
    for s in 'AB': L_.add(f'{NAME[s]}_front', glow=(1, 1, 1), colour=(0, 0, 0), rough=.9, tex=f'{NAME[s]}_front', repeat=None, kind='light', more=dict(instance_light=True))
    L_.add('paint', glow=(1, 1, 1), colour=(0, 0, 0), rough=.8, repeat=None, kind='light', more=dict(instance_light=True)); L_.add('bottle', (.9, .95, .93), .05, 0., kind='glass', f0=.05, see=.10, repeat=None); L_.add('water', (.80, .88, .87), .05, 0., kind='glass', f0=.03, see=.16, repeat=None); L_.add('cap', (.22, .50, .80), .35, repeat=None); L_.add('shade', (0, 0, 0), 1., kind='shade', repeat=None)
TINT = {'A-edge': K.PLAIN['edge'], 'C-edge': K.PLAIN['edge'], 'A-under': K.PLAIN['under'], 'C-under': K.PLAIN['under'], 'A-beam': K.PLAIN['beam'], 'C-beam': K.PLAIN['beam'], 'O-slab': tuple(.10 * v for v in K.PLAIN['slab']), **{k: K.PLAIN[k] for k in ('steel', 'rubber', 'stool', 'wood', 'white')}}
def parts(g):
    """a Geo of the film -> parts for the packer: pictures as they are, plain colours with the light of a room on them"""
    P = {}; V = np.array(g.v, float)
    for f, uv, m in zip(g.f, g.uv, g.m):
        p = V[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else np.cross(p[2] - p[0], p[3] - p[1]); n = n / max(np.linalg.norm(n), 1e-9); uv = np.array(uv, float)
        if m in TINT: w = float(np.clip((n @ (-.25, -.15, .9) + 1) / 2, 0, 1)); c = np.array(TINT[m]) * (.22 + .88 * w) * (1. if m == 'O-slab' else .8); mat = 'paint'
        elif m == 'shadow': c, mat = np.ones(3), 'shade'
        elif m.startswith('b-'): c, mat = np.ones(3), {'b-shell': 'bottle', 'b-water': 'water', 'b-cap': 'cap'}[m]
        else:
            s, _, k = m.partition('-'); c = np.ones(3)
            if k == 'lamp': mat = 'lamp'; uv = np.array([[(u - .24) / .105, (v - .26) / .44] for u, v in uv]); uv[:, 0] = np.where(uv[:, 0] > 2, uv[:, 0] - (uv[:, 0].min() if 0 else 0), uv[:, 0]); a = uv.min(0); b = uv.max(0); uv = .05 + .9 * (uv - a) / np.maximum(b - a, 1e-6)
            elif k == 'photo': mat = f'{NAME[s]}_front'; uv = np.stack([(uv[:, 0] - .28) / .50, (uv[:, 1] - .20) / .62], 1)
            elif k == 'top': mat = 'top'
            elif k == 'frame': mat = f'{NAME[s]}_right'; c = c * .92
            else: mat = file(f'{s}_{k}')
        q = P.setdefault(mat, dict(v=[], n=[], u=[], c=[], i=[])); a = len(q['v']); q['v'] += p.tolist(); q['n'] += [n] * len(p); q['u'] += uv.tolist(); q['c'] += [c] * len(p); q['i'] += [(a, a + j, a + j + 1) for j in range(1, len(p) - 1)]
    return [dict(mat=k, **{a: np.array(b, float if a != 'i' else int) for a, b in q.items()}) for k, q in P.items()]
def smooth(name, V, F, mat):
    """a turned thing with round normals"""
    g = K.Geo(); g.mesh(V, F, mat); P = parts(g)[0]; V = np.asarray(V, float); N = np.zeros_like(V)
    for f in F: a = V[list(f)]; n = np.cross(a[1] - a[0], a[2] - a[0]); N[list(f)] += n
    N = unit(N); P['n'] = np.concatenate([N[list(f)] for f in F]); return weld(P)
def join(*G):
    o = K.Geo(); [o.add(g) for g in G]; return o
def body(s, left):
    st = 'A' if s == 'A' else 'C'; S = K.shell(st, left=left, split=True)
    if s == 'D': S['floor'] = K.shell('A', split=True)['floor']
    o = join(*S.values(), K.table(st), K.lamps(st), K.frame(st, left=left))
    if not left: o.add(K.slab())
    if s == 'A': o.add(K.stool(-.98, 1.12)); o.add(K.stool(.86, 1.12))
    return o
def rooms():
    G = Map(L_)
    for s, n in (('A', 'shop'), ('D', 'between'), ('C', 'yellow')):
        for left in (True, False): nm = f'room_{n}' + ('' if left else '_open'); P = [weld(p) for p in parts(body(s, left))]; G.node(name=nm, mesh=G.solid(nm, P)); print(nm, sum(len(p['i']) for p in P))
    for s in 'ABC': nm = f'end_{NAME[s]}'; G.node(name=nm, mesh=G.solid(nm, parts(K.end(s))))      # stands inside the last room
    for s in 'AC': g = K.Geo(); g.quad([(K.XR, 0, 0), (K.XL, 0, 0), (K.XL, 0, K.ZC), (K.XR, 0, K.ZC)], K.Q, f'{s}-back' if s == 'C' else 'A-right'); nm = f'start_{NAME[s]}'; G.node(name=nm, mesh=G.solid(nm, parts(g)))
    G.save(OUT / 'rooms.glb')
    # simple shapes for walking: the surfaces, the table with its legs as one block, the stools, shelf and fridge
    C = Glb()
    def solid(nm, boxes):
        v, f, a = [], [], 0
        for b in boxes: p, i = box(*b); v.append(p); f.append(i + a); a += 8
        v, f = np.concatenate(v), np.concatenate(f); C.node(name=nm + '-colonly', mesh=C.mesh(nm, [dict(attributes=dict(POSITION=C.acc((v @ C3.T).astype('f4'), 'VEC3', mm=True)), indices=C.index(f, len(v)))]))
    X0, X1, Y, Z, t = K.XL, K.XR, K.L, K.ZC, .1; T = ((K.TX - .56, K.TY + .02 - .40, 0), (K.TX + .56, K.TY + .02 + .40, K.TZ)); st = [((x - .17, .95, 0), (x + .17, 1.29, .42)) for x in (-.98, .86)]
    for left in (True, False): solid('room' + ('' if left else '_open'), [((X0 - (t if left else .0), 0, -t), (X1 + t, Y, 0)), ((X0 - t, 0, Z), (X1 + t, Y, K.ST - t - .001)), ((X1, 0, 0), (X1 + t, Y, Z)), *([((X0 - t, 0, 0), (X0, Y, Z))] if left else [((X0 - .1, -.13, 0), (X0 + .16, .13, Z))]), ((X1 - .13, -.1, 0), (X1, .1, Z)), *([((X0, -.1, 0), (X0 + .13, .1, Z))] if left else []), T])
    solid('stools', st); q = [((K.XL + .05, Y - .36, 0), (1.03, Y, 2.)), ((1.05, Y - .62, 0), (1.56, Y, 1.85))]; solid('end_shop', q); solid('end_empty', [((-1.2, Y - .36, 0), (.2, Y, 2.))]); C.save(OUT / 'rooms_collision.glb')
def things():
    G = Map(L_)
    for nm, n, lo in (('', 40, False), ('_far', 8, True)):
        Pf = B.profile(lo); G.node(name='bottle' + nm, mesh=G.solid('bottle' + nm, [smooth('s', *B.lathe(Pf, n), 'b-shell'), smooth('c', *B.lathe(B.CAP if not lo else np.array([(0, .205), (.0145, .204), (.0150, .184)]), max(8, n // 2)), 'b-cap')])); G.node(name='water' + nm, mesh=G.solid('water' + nm, [smooth('w', *B.water(0., max(8, n), True), 'b-water')]))
    for i, w in enumerate((-.8, -.4, 0., .4, .8, -1.1)): G.node(name=f'water_{i}' if i < 5 else 'water_lying', mesh=G.solid(f'water_{i}', [smooth('w', *B.water(w, 24, True), 'b-water')]))
    g = K.Geo(); R, N = [.0, .030, .045, .060, .078, .095], 28; A = [.62 * (1 - min(1, max(0, (r - .024) / .061)) ** 2 * (3 - 2 * min(1, max(0, (r - .024) / .061)))) for r in R]; V, F = B.lathe(np.array([(r, 0.) for r in R]), N); d = smooth('s', V, F, 'shadow'); d['n'][:] = (0, 0, 1); q = np.linalg.norm(d['v'][:, :2], axis=1); d['c'] = np.repeat(np.interp(q, R, A)[:, None], 3, 1); d['u'][:] = 0; G.node(name='shade', mesh=G.solid('shade', [d])); G.save(OUT / 'bottle.glb'); z = np.load(K_ / 'suitcase_low.npz'); P = []; a = math.radians(84); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for p, (n, r, m) in enumerate((('case', .46, 0), ('case_metal', .30, .75), ('case_handle', .45, 0), ('case_lining', .85, 0))): L_.add(n, rough=r, f0=.04 if not m else m, tex='suitcase', repeat=None); k, j = np.unique(z['i'][z['part'] == p], return_inverse=True); (P.append(dict(mat=n, v=z['v'][k].astype(float) @ R.T, n=z['n'][k].astype(float) @ R.T, u=z['u'][k].astype(float), c=np.ones((len(k), 3)) * (1.25, 1.35, 1.75) if p in (0, 3) else np.ones((len(k), 3)), i=j.reshape(-1, 3))) if len(k) else None)
    G = Map(L_); G.node(name='suitcase', mesh=G.solid('suitcase', P)); G.save(OUT / 'suitcase.glb')
def far():
    """a room seen from far away: eleven faces and one small picture. Shadows a little deeper, as in the film"""
    N = 512; A = np.zeros((N, N, 3), 'u1'); R = dict(floor=(0, 0, 170, 160), ceil=(170, 0, 340, 160), right=(0, 170, 250, 330), back=(260, 170, 510, 330), top=(350, 0, 510, 110), slab=(350, 120, 380, 150), edge=(400, 120, 430, 150), cap=(440, 120, 470, 150), wat=(480, 120, 510, 150)); rd = lambda k: cv2.imread(str(PIC[k] if PIC[k].exists() else OUT / 'textures' / f'{file(k)}.jpg'))[..., ::-1]
    src = dict(floor=rd('C_floor'), ceil=rd('C_ceil'), right=rd('C_right'), back=rd('C_back'), top=rd('top'))
    for k, (x0, y0, x1, y1) in R.items():
        a = lin(cv2.resize(src[k], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / 255.) ** 1.25 * 1.12 if k in src else np.ones((y1 - y0, x1 - x0, 3)) * np.array(dict(slab=[.1 * v for v in K.PLAIN['slab']], edge=[.6 * v for v in K.PLAIN['edge']], cap=(.13, .31, .5), wat=(.40, .42, .36))[k]); A[y0:y1, x0:x1] = u8(srgb(np.clip(a, 0, 1)))
    L_.picture('far', A, N, 92); L_.add('far', glow=(1, 1, 1), colour=(0, 0, 0), rough=.9, tex='far', repeat=None, kind='light', more=dict(instance_light=True)); m = .004
    def uv(k, q): x0, y0, x1, y1 = R[k]; return [((x0 + 1.5 + u * (x1 - x0 - 3)) / N, 1 - (y1 - 1.5 - v * (y1 - y0 - 3)) / N) for u, v in q]
    S = K.shell('C', left=False, split=True); P = dict(v=[], n=[], u=[], c=[], i=[])
    def quad(p, t, k):
        p = np.array(p, float); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); a = len(P['v']); P['v'] += p.tolist(); P['n'] += [n] * 4; P['u'] += uv(k, t); P['c'] += [np.ones(3)] * 4; P['i'] += [(a, a + 1, a + 2), (a, a + 2, a + 3)]
    for k in ('floor', 'ceil', 'right'): quad(S[k].v, S[k].uv[0], k)
    x0, x1, y0, y1, z = K.TX - .56, K.TX + .56, K.TY - .38, K.TY + .42, K.TZ; Q = K.Q; quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], Q, 'top'); quad([(x0, y1, z - .05), (x0, y0, z - .05), (x0, y0, z), (x0, y1, z)], Q, 'edge')
    X = K.XL - .1; quad([(X, K.L, K.ZC - .02), (X, 0, K.ZC - .02), (X, 0, K.ST), (X, K.L, K.ST)], Q, 'slab'); quad([(X, .13, 0), (X, -.13, 0), (X, -.13, K.ZC), (X, .13, K.ZC)], [(.03, 0), (.07, 0), (.07, 1), (.03, 1)], 'right'); quad([(X, 0, K.ST - .02), (K.XR, 0, K.ST - .02), (K.XR, K.L, K.ST - .02), (X, K.L, K.ST - .02)], Q, 'slab')
    b = lambda w, a, c, k: [quad([(K.TX - w * dx, K.TY - w * dy, z + a), (K.TX + w * dx, K.TY + w * dy, z + a), (K.TX + w * dx, K.TY + w * dy, z + c), (K.TX - w * dx, K.TY - w * dy, z + c)], Q, k) for dx, dy in ((1, 0), (0, 1))]; b(.031, 0, .15, 'wat'); b(.0145, .184, .205, 'cap')
    G = Map(L_); G.node(name='far_room', mesh=G.solid('far_room', [dict(mat='far', **{a: np.array(q, float if a != 'i' else int) for a, q in P.items()})])); G.node(name='far_lamps', mesh=G.solid('far_lamps', parts(K.lamps('C')))); G.node(name='far_end', mesh=G.solid('far_end', [dict(mat='far', v=np.array([(K.XL, 0, 0), (K.XR, 0, 0), (K.XR, 0, K.ZC), (K.XL, 0, K.ZC)], float), n=np.tile((0., -1, 0), (4, 1)), u=np.array(uv('back', Q)), c=np.ones((4, 3)), i=np.array([(0, 1, 2), (0, 2, 3)]))])); G.save(OUT / 'far.glb')
def scene():
    f = lambda p: r3(up(p)); L, ST = K.L, K.ST; T = (K.TX, K.TY, K.TZ); AMB = [.42, .35, .22]
    v = lambda name, n, at, to, fly=False, **k: dict(name=name, zone=0, rooms=n, at=f(at), look=r3(up(np.array(to, float) - np.array(at, float) - (0, 0, 1.62))), **(dict(fly=True) if fly else {}), **k)
    V = [v('One room', 1, (.55, .35, 0), (-.2, 2.2, 1.05)), v('8 rooms', 8, (.9, 1.2, 0), (.1, 9, 1.0)), v('16 rooms: the shop runs out', 16, (.9, 6 * L + 1, 0), (.1, 6 * L + 9, 1.1)), v('64 rooms', 64, (.9, 20 * L, 0), (.3, 20 * L + 9, 1.1)), v('512 rooms: out over the edge', 512, (1.2, 20 * L - 1.9, 6 * ST), (-2.4, 20 * L + 4.5, 6 * ST + 1.3)), v('1,024 rooms, from outside', 1024, (-48., 26 * L, 7 * ST), (0, 33 * L, 9 * ST), True), v('4,096 rooms', 4096, (-150., 20 * L, 22 * ST), (0, 33 * L, 31 * ST), True), v('4,096 rooms, from the other side', 4096, (-191.2, 31 * L + .4, 23 * ST), (0, 32 * L, 30 * ST)), v('The one that fell', 4096, (-6.4, 25 * L - 1.2, 36 * ST + .1), (0, 25 * L + 2.0, 36 * ST + 1.0), True, fell=[25, 36])]
    Z = [dict(name='Snack bar', box=[f((K.XL, K.L, 0)), f((K.XR, 0, K.ZC))], inside=[[[-900, -60, -900], [900, 400, 900]]], exposure=1., sat=1., ambient=AMB, fog=dict(colour=[.0035, .003, .002], density=.0095), probes=[f((.4, 2.4, 1.3))], lamps=[])]; a, b = np.array(Z[0]['box'][0]), np.array(Z[0]['box'][1]); Z[0]['box'] = [np.minimum(a, b).tolist(), np.maximum(a, b).tolist()]
    J = dict(name='the-doubling-room', title='The Doubling Room', walker='rooms', units='metres, Y up', light=dict(power=POWER, scale=SCALE), law='doubling', rules=dict(length=L, storey=ST, width=[K.XL, K.XR], bottle=r3(up(T), 4), row=64, most=4096, opposite=190., files=dict(rooms='rooms.glb', collision='rooms_collision.glb', bottle='bottle.glb', far='far.glb', suitcase='suitcase.glb'), case=dict(room=11, at=f((2.13, 2.9, .004))), flight=B.T_FLY, centre=B.COM, shop=8, between=14), look=dict(tone='plain', bloom=.10), near=.03, far=900, bottom=-2000, grid=1.5, sound=dict(tone='hum', step='tile', level=.35, shots=['bottle_throw', 'bottle_land', 'bottle_fall']), keys=[['E', 'throw the bottle on the table in front of you'], ['G', 'half as many rooms']], zones=Z, views=V)
    (OUT / 'scene.json').write_text(json.dumps(J, separators=(',', ':'))); print('MB', round(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6, 1))
if __name__ == '__main__':
    a = sys.argv[1:] or ['rooms', 'far', 'things', 'scene']; look('look' in a); [globals()[q]() for q in ('rooms', 'far', 'things', 'scene') if q in a]
