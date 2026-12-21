"""what has to happen to a scene before it becomes a room of the map: rooms that grow are taken at their last size, things without baked light get some,
drops become simple, places that are seen more than once become nodes that share one mesh. film axes, z up"""
import re, numpy as np; from packs import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
mat = lambda k, t: np.array([[k, 0, 0, t[0]], [0, k, 0, t[1]], [0, 0, k, t[2]], [0, 0, 0, 1.]])
def arrays(p, o):
    """the points of a thing, taken out of the scene so that they can be changed"""
    a, n = o['v']; return dict(P=p.P[a:a + n].astype(float), N=p.N[a:a + n], U=p.U[a:a + n].copy(), C=p.C[a:a + n].copy(), M=p.M[a:a + n].copy(), L=p.L[a:a + n].copy(), F=p.F[o['i'][0] // 3:sum(o['i']) // 3].astype(np.int64) - a)
def only(q, keep):
    """the triangles that are kept, and their points"""
    F = q['F'][keep]; u, i = np.unique(F, return_inverse=True); return {**{k: q[k][u] for k in 'PNUCML'}, 'F': i.reshape(-1, 3)}
def ball(k):
    if k == 2:      # 80 triangles
        v, f = ball(1); m = unit(np.concatenate([v[f[:, i]] + v[f[:, (i + 1) % 3]] for i in range(3)])); n = len(f); a = np.arange(n) + len(v); return np.r_[v, m], np.concatenate([np.stack([f[:, 0], a, a + 2 * n], 1), np.stack([f[:, 1], a + n, a], 1), np.stack([f[:, 2], a + 2 * n, a + n], 1), np.stack([a, a + n, a + 2 * n], 1)])
    if k == 0: return np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]), np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    f = (1 + 5 ** .5) / 2; v = unit(np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)])); return v, np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def drops(q, share=1., fine=100, to=None, seed=3):
    """round drops with hundreds of triangles become balls with 8, 20 or 80. the surface shader and the smooth normals make them round again"""
    n = len(q['P']); f = q['F']; k, l = cc(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), directed=False); cnt = np.bincount(l); c = np.stack([np.bincount(l, q['P'][:, i]) for i in range(3)], 1) / cnt[:, None]; r = np.zeros((k, 3))
    for i in range(3): np.maximum.at(r[:, i], l, np.abs(q['P'][:, i] - c[l, i]))
    if to: c[:, 2] = to(c[:, 2])
    first = np.zeros(k, int); first[l[::-1]] = np.arange(n)[::-1]; g = np.random.default_rng(seed); near = cnt > fine; keep = near | (g.random(k) < share); out = []
    for b, s in ((0, keep & ~near), (1, keep & near & (cnt < 500)), (2, keep & near & (cnt >= 500))):
        v, t = ball(b); i = np.flatnonzero(s); m = len(i)
        if m: j = first[i].repeat(len(v)); out.append(dict(P=(c[i][:, None] + v[None] * r[i][:, None] * (1.12, 1.05, 1.01)[b]).reshape(-1, 3), N=unit(v[None] / r[i][:, None]).reshape(-1, 3), U=q['U'][j], C=q['C'][j], M=q['M'][j], L=q['L'][j], F=(t[None] + np.arange(m)[:, None, None] * len(v)).reshape(-1, 3)))
    at = np.cumsum([0] + [len(o['P']) for o in out]); return {**{k: np.concatenate([o[k] for o in out]) for k in 'PNUCML'}, 'F': np.concatenate([o['F'] + a for o, a in zip(out, at)])}
class Air:
    """light in the air of the scene: six directions, straight between the points of its grid"""
    def __init__(s, p): a = p.J['air']; n = a['n']; s.n = np.array(n); s.o = np.array(a['o'], float); s.st = np.array(a['step'], float); s.D = np.fromfile(p.air, '<f2').reshape(n[2], n[1], 7, n[0], 4)[..., :3].transpose(3, 1, 0, 2, 4).astype(np.float32)
    def at(s, P):
        q = np.clip((P - s.o) / s.st, 0, s.n - 1.001); i = q.astype(int); f = q - i; r = 0
        for c in range(8): e = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); w = np.prod(np.where(e, f, 1 - f), 1); j = i + e; r = r + s.D[j[:, 0], j[:, 1], j[:, 2]] * w[:, None, None]
        return r
    def on(s, P, N): c = s.at(P); w = N * N; i = np.arange(len(P)); return sum(w[:, k, None] * c[i, np.where(N[:, k] > 0, 2 * k, 2 * k + 1)] for k in range(3))
import numba as nb; nb.set_num_threads(4)
@nb.njit(parallel=True, fastmath=True)
def _open(P, N, A, E1, E2, D, far):
    n = len(P); o = np.zeros(n, np.float32)
    for i in nb.prange(n):
        s = 0.; w = 0.
        for d in range(len(D)):
            c = N[i, 0] * D[d, 0] + N[i, 1] * D[d, 1] + N[i, 2] * D[d, 2]
            if c <= .02: continue
            w += c; hit = False; dx, dy, dz = D[d, 0], D[d, 1], D[d, 2]; px, py, pz = P[i, 0] + N[i, 0] * 4e-4 * far, P[i, 1] + N[i, 1] * 4e-4 * far, P[i, 2] + N[i, 2] * 4e-4 * far
            for t in range(len(A)):
                hx = dy * E2[t, 2] - dz * E2[t, 1]; hy = dz * E2[t, 0] - dx * E2[t, 2]; hz = dx * E2[t, 1] - dy * E2[t, 0]; a = E1[t, 0] * hx + E1[t, 1] * hy + E1[t, 2] * hz
                if abs(a) < 1e-14: continue
                a = 1 / a; sx, sy, sz = px - A[t, 0], py - A[t, 1], pz - A[t, 2]; u = a * (sx * hx + sy * hy + sz * hz)
                if u < 0 or u > 1: continue
                qx = sy * E1[t, 2] - sz * E1[t, 1]; qy = sz * E1[t, 0] - sx * E1[t, 2]; qz = sx * E1[t, 1] - sy * E1[t, 0]; v = a * (dx * qx + dy * qy + dz * qz)
                if v < 0 or u + v > 1: continue
                h = a * (E2[t, 0] * qx + E2[t, 1] * qy + E2[t, 2] * qz)
                if h > 1e-4 * far: hit = True; break
            if not hit: s += c
        o[i] = s / max(w, 1e-6)
    return o
def openness(P, N, tri, rays=40):
    """how much of the room a point of a thing sees past the thing itself"""
    i = np.arange(rays) + .5; z = 1 - 2 * i / rays; a = i * np.pi * (3 - 5 ** .5); D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); size = np.ptp(tri.reshape(-1, 3), axis=0).max(); return _open(P.astype(np.float64), N.astype(np.float64), tri[:, 0].astype(float), (tri[:, 1] - tri[:, 0]).astype(float), (tri[:, 2] - tri[:, 0]).astype(float), D, float(size))
def full(o): return np.eye(4) if o['m'] is None else np.array(o['m'], float).reshape(4, 4).T
def back(m): return m.T.ravel().tolist()
LIGHT = True      # collide.py needs no light
def light(p, L, air, way=None, most=9000):
    """things without baked light: the light in the air round them, less where they stand in their own way"""
    if not LIGHT: return
    M = [full(o) for o in L]; Q = [o['mesh'] for o in L]; W = [q['P'] @ m[:3, :3].T + m[:3, 3] for q, m in zip(Q, M)]; tri = np.concatenate([w[q['F']] for w, q, o in zip(W, Q, L) if o['look'] != 'glass']) if any(o['look'] != 'glass' for o in L) else None
    if tri is not None and len(tri) > most: tri = tri[np.argsort(-np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1))[:most]]
    for o, q, w, m in zip(L, Q, W, M):
        N = unit(q['N'] @ m[:3, :3].T); see = None if o['look'] == 'glass' else openness(w, N, tri)[:, None]; e = air.at(w)[:, 6] if see is None else air.on(w, N) * (.12 + .88 * see)
        if way is not None and see is not None: d = -w; r = np.linalg.norm(d, axis=1, keepdims=True); e = e + way * np.clip((N * d).sum(1, keepdims=True) / r, 0, 1) * np.clip(-w[:, 2:3] / r, 0, 1) / r ** 2 * (.3 + .7 * see)      # what falls through the way in
        q['L'] = e.astype(np.float32)
# where the things hang. in the film they are left behind one by one while the room grows; here all of them hang in the room at once, so the gaps between them are shorter
SHIFT = dict(chair=.6, umbrella=1.5, case=2.7, book=2.7, watch=4.6, **{f'leaf{i}': 2.7 for i in range(6)}, **{f'fall{i}': 4.6 for i in range(11)}); PATH = [(9., 9.), (0., 0.), (-3., -3.), (-5.2, -4.6), (-6.25, -5.65), (-8.5, -7.), (-9.35, -7.85), (-11.2, -8.5), (-12.4, -9.7), (-15.2, -10.6), (-17., -12.4), (-30., -15.), (-39., -24.)]
def grown(r):
    """a room that has grown to its last size: walls, lamps and light five times as large, the ceiling 15 m above the floor. what hangs in its air is as large as before"""
    from scipy.interpolate import PchipInterpolator as Smooth
    p = r.p; J = r.J; k = 5.; o = np.array(r.X['grow']['o'], float); top = -15.; t = np.r_[o[:2] * (1 - k), top - o[2] * k]; G = mat(k, t); ride = r.X['grow']['ride']; a = J['air']; a['o'] = (np.array(a['o']) * k + t).tolist(); a['step'] = (np.array(a['step']) * k).tolist(); shaded(r, G); air = Air(p); L = []; own = {}
    q = np.array(PATH[::-1]); r.path = Smooth(q[:, 0], q[:, 1])
    for l in J['lights']: l['p'] = (np.array(l['p']) * k + t).tolist(); l['S'] *= k; l['sz'] = [x * k for x in l['sz']] if l.get('sz') else l.get('sz')
    J['throats'][1] = [0, 0, top, J['throats'][1][3]]; r.X['shade'] = [[q[0] + q[12] * (k - 1), q[1] + q[13] * (k - 1), q[2] + top - o[2], *q[3:12]] for q in r.X['shade'] if q[14]]; r.X['floor'] = top
    for q in J['objects']:
        z = q['zone']
        if z in ('thin', 'thout'): continue
        q = dict(q); m = full(q)
        if z == 'hang':
            if q['name'] in ride: m[:3, 3] += [ride[q['name']][0] * (k - 1), ride[q['name']][1] * (k - 1), top - o[2]]
        elif z == 'own':
            q['mesh'] = arrays(p, q); m[2, 3] += SHIFT.get(q['name'], 0.)
            if q['name'] == 'rain': q['mesh'] = drops(q['mesh'], .62, 100, lambda h: h * .49)
            elif q['look'] == 'glass' and q['name'] != 'tea': q['mesh'] = drops(q['mesh'], 1., 200)
            own.setdefault(q['name'], []).append(q)
        else:
            if q['name'] == 'hall' and q['look'] == 'std':      # the hole of the way in stays 2.2 m wide: its rim keeps its size, new plaster fills the rest
                g = arrays(p, q); c = g['P'][g['F']].mean(1) @ m[:3, :3].T + m[:3, 3]; f = MATS_OF(g); rim = np.isin(f, [MID['paint'], MID['concrete']]) & (np.abs(c[:, :2]).max(1) < 1.6) & (c[:, 2] > -.06); L.append(dict(q, name='rim', zone='rim', size=1., m=back(m), mesh=only(g, rim))); q['mesh'] = only(g, ~rim); L.append(dict(q, name='ceiling_new', zone='rim', m=back(G @ m), size=k, mesh=plaster(g, m)))
            m = G @ m; q['size'] *= k
        q['m'] = back(m); L.append(q)
    c = [q for q in J['objects'] if q['name'] == 'table' and q['look'] == 'sheet'][0]; g = arrays(p, c); w = g['P'] @ full(c)[:3, :3].T + full(c)[:3, 3]; s = (g['N'][:, 2] > .97) & (w[:, 2] > w[:, 2].max() - .02); d = np.linalg.norm(w[s], axis=1, keepdims=True); way = np.median(g['L'][s] * d ** 4 / w[s][:, 2:3] ** 2, 0); print('light of the way in', way)      # measured on the cloth of the table
    for v in own.values(): light(p, v, air, way)
    return L
def shaded(r, G):
    """the air below the large hole was red from the boards above it. with the small hole the light there is that of the air further out"""
    a = r.J['air']; n = a['n']; D = np.fromfile(r.p.air, '<f2').reshape(n[2], n[1], 7, n[0], 4).copy(); x, y, z = (np.array(a['o'][i]) + np.arange(n[i]) * a['step'][i] for i in range(3)); X, Y = np.meshgrid(x, y); d = np.maximum(np.abs(X), np.abs(Y)); far = np.flatnonzero(((d > 7.) & (d < 11.)).ravel()); V = D.transpose(0, 1, 3, 2, 4).reshape(n[2], -1, 7, 4); q = np.stack([X.ravel(), Y.ravel()], 1); w = 1 / ((q[:, None] - q[far][None]) ** 2).sum(2).clip(.5); w /= w.sum(1, keepdims=True); k = np.clip((9. - d.ravel()) / 3., 0, 1)
    for i in range(n[2]): s = (k * np.clip((z[i] + 11.) / 5., 0, 1))[:, None, None]; V[i] = V[i] * (1 - s) + np.einsum('ij,jkl->ikl', w, V[i][far].astype(np.float32)) * s
    f = WORK / 'still-room'; f.mkdir(parents=True, exist_ok=True); V.reshape(n[2], n[1], n[0], 7, 4).transpose(0, 1, 3, 2, 4).astype('<f2').tofile(f / 'air.bin'); r.p.air = f / 'air.bin'
MATS_OF = lambda g: g['M'][g['F'][:, 0], 0].astype(int)
def plaster(g, m):
    """the ceiling between the small hole and the large one, lit like the plaster round it"""
    from scipy.spatial import cKDTree
    i = np.unique(g['F'][MATS_OF(g) == MID['plaster']]); i = i[np.abs(g['P'][i] @ m[2, :3] + m[2, 3]) < 1e-3]; P = g['P'][i]; d = np.abs(P[:, :2]).max(1); b = d.min(); near = i[d < b + .5]; print('hole in the ceiling', round(b * 5, 2)); x = np.unique(np.r_[np.linspace(-b, b, 29), -.225, .225]); X, Y = np.meshgrid(x, x, indexing='ij'); n = len(x); Q = np.stack([X, Y, np.full_like(X, P[0, 2])], -1).reshape(-1, 3); a, e = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); v = (a * n + e).ravel(); F = np.concatenate([np.stack([v, v + 1, v + n], 1), np.stack([v + n, v + 1, v + n + 1], 1)]); F = F[np.abs(Q[F].mean(1)[:, :2]).max(1) > .2251]
    D, j = cKDTree(g['P'][near, :2]).query(Q[:, :2], 60); w = 1 / (D + .03); L = (g['L'][near][j] * w[..., None]).sum(1) / w.sum(1)[:, None]; k = near[0]; N = len(Q); N3 = np.tile([0, 0, -1.], (N, 1)).astype(np.float32); return dict(P=Q, N=N3, U=np.zeros((N, 2), np.float32), C=np.tile(g['C'][k], (N, 1)), M=np.tile(g['M'][k], (N, 1)), L=L.astype(np.float32), F=F)
def frames(r):
    """a shaft hung with frames. what lies behind them is built once and may hang in several places"""
    p = r.p; J = r.J; W = json.load(open(TOOLS / 'frames.json')); L = []; r.window = {}; r.more = []
    for q in J['objects']:
        if q['zone'] in ('thin', 'thout'): continue
        q = dict(q)
        if q['look'] == 'glass' and q['name'] == 'umbrella': q['mesh'] = drops(arrays(p, q), 1., 200)
        L.append(q)
    r.window = W['home']; I = r.X['inst']
    for (n, lo, hi), i in zip(W['copy'], I): r.more.append(dict(names=[n], m=np.array(i['m']).reshape(4, 4).T, window=[lo, hi]))
    r.more.append(dict(names=['wall0', 'wall1', 'wall2', 'wall3', 'ends', 'giant', 'soak', 'under'], m=np.array(I[len(W['copy'])]['m']).reshape(4, 4).T, window=W['again'], group='shaft_again')); r.X.pop('strips', None); return L
def moves(r):
    """the ways of the moving things: {name: (frames, 3, 4)}, 24 a second"""
    d = r.p.dir / 'data' / r.D['piece']; S = json.load(open(d / 'story.json')); M = np.fromfile(d / 'movers.bin', '<f4').reshape(len(S['movers']), S['n'], 3, 4).astype(float); return {m['n']: M[i] for i, m in enumerate(S['movers'])}
def key(A):
    """a matrix 3 x 4 as place, turn (quaternion) and scale"""
    from scipy.spatial.transform import Rotation as Ro
    s = np.linalg.norm(A[:, :3], axis=0); return A[:, 3], Ro.from_matrix(A[:, :3] / np.maximum(s, 1e-9)).as_quat(), s
def way(W, f):
    """keys at the frames f. a thing that is not there yet, or no longer, is a hundred thousandth of its size"""
    on = np.flatnonzero(np.abs(W[:, :, :3]).sum((1, 2)) > 0); T, Q, S = [], [], []
    for i in f:
        j = on[np.abs(on - i).argmin()]; t, q, s = key(W[j]); s = s if i == j else s * 1e-3; q = -q if Q and np.dot(q, Q[-1]) < 0 else q; T.append(t); Q.append(q); S.append(np.maximum(s, 1e-5))
    return np.array(T), np.array(Q), np.array(S)
def stand(m): M = np.eye(4); M[:3] = m; return M
# four things that happened, and how they look when they are undone: (name, group before, group after, first and last frame, things, wall)
BACK = [('cup', 'cup_broken', 'cup_whole', 128, 374, ('shard',)), ('ink', 'ink_spilled', 'ink_back', 312, 626, ('bottle', 'inkin', 'spill', 'inkdrop')), ('books', 'books_fallen', 'books_back', 668, 850, ('bk',)), ('candle', 'candle_short', 'candle_tall', 984, 1136, ('wax', 'wick', 'flame', 'drip'))]
SAY = dict(bottle='ink_bottle', inkin='ink_in_the_bottle', spill='ink_puddle', wax='candle_wax', wick='candle_wick', flame='candle_flame', minute='clock_minute_hand', hour='clock_hour_hand')
def said(n): m = re.match(r'^(shard|inkdrop|bk|drip)(\d+)$', n); return f"{dict(shard='cup_piece', inkdrop='ink_drop', bk='book', drip='candle_drip')[m[1]]}_{int(m[2]) + 1:02d}" if m else SAY.get(n, n)
def undone(r):
    """a shaft in which four things can be undone. every loose thing is one mesh with its own origin; it stands in the file twice, as it was found and as it ends, and an animation leads from one to the other"""
    p, J = r.p, r.J; air = Air(p); W = moves(r); W['wick'] = W['flame']; L = []; own = {}; r.put = []; r.anim = {}; r.X['events'] = []
    for q in J['objects']:
        if q['zone'] in ('thin', 'thout') or q['name'].startswith('up'): continue      # the drifting papers stay in the film
        q = dict(q); n = q['name']
        if n == 'wwindow' and q['look'] == 'lamp': L.append(dict(q, name='evening', mesh=evening(arrays(p, q), r.X['plate']), m=None)); continue
        if q['zone'] == 'own': q['mesh'] = arrays(p, q); own.setdefault(n, []).append(q)
        if n == 'ends':      # beside the hole two boards met 8 cm outside its frame and left a slit; now they meet below the frame
            P = (q := dict(q, mesh=arrays(p, q)))['mesh']['P']; k = (P[:, 2] < -19) & (np.abs(P[:, 1] + 1.2715) < .008); print('boards moved', k.sum(), np.unique(P[k, 1].round(3))); P[k, 1] = -1.183
        L.append(q)
    for q in own['flame']: q['mesh']['U'] = np.c_[q['mesh']['U'][:, 0], q['mesh']['P'][:, 2] / .036].astype(np.float32)
    for name, a, b, f0, f1, kinds in BACK:
        f = np.unique(np.r_[np.arange(f0, f1, 3), f1]); names = [n for n in own if n.startswith(kinds)]; ch = []; at = []
        for n in names:
            w = W[n]; there = np.abs(w[f1, :, :3]).sum() > 0; T, Q, S = way(w, f); g = f1 if there else next(i for i in range(f0, f1) if np.abs(w[i, :, :3]).sum() > 0); at += [w[g, :, 3]] * (not n.startswith('inkdrop'))
            for o in own[n]: o['m'] = back(stand(w[g]))
            r.put.append(dict(node=said(n), group=a, of=n, t=T[0], q=Q[0], s=S[0])); ch.append((said(n), T, Q, S))
            if there: r.put.append(dict(node=said(n) + '_after', group=b, of=n, t=T[-1], q=Q[-1], s=S[-1]))
        r.anim[name] = dict(times=(f - f0) / 24., ways=ch); r.X['events'].append(dict(name=name, before=a, after=b, animation=name, seconds=round((f1 - f0) / 24., 2), at=np.mean(at, 0)))
    t = np.arange(49) * 1.3; k = []; H = {}
    for n, per in (('minute', 5.2), ('hour', 62.4)):      # the hands run against the clock
        M = stand(W[n][0]); ax = M[:3, :3] @ np.array([0, 1., 0]); ax = D_AX; Rm = [stand(np.c_[turned(ax, 2 * np.pi * x / per) @ M[:3, :3], M[:3, 3]])[:3] for x in t]; T, Q, S = zip(*[key(m) for m in Rm]); Q = list(Q); [Q.__setitem__(i, -Q[i]) for i in range(1, len(Q)) if np.dot(Q[i], Q[i - 1]) < 0]; r.put.append(dict(node=said(n), group='clock_hands', of=n, t=T[0], q=Q[0], s=S[0])); k.append((said(n), np.array(T), np.array(Q), np.array(S))); own[n][0]['m'] = back(M)
    r.anim['clock'] = dict(times=t, ways=k)
    for v in own.values(): light(p, v, air, most=2500)
    for d in r.put:
        for o in own[d['of']]: o['m'] = None
    return L
D_AX = np.array([1., 0, 0])      # the clock hangs on a wall that looks along x
def turned(ax, a): c, s = np.cos(a), np.sin(a); X = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + s * X + (1 - c) * (X @ X)
def evening(g, plate, far=9.6, eye=-10.):
    """the picture behind the window, eight metres away and laid out as the eye sees it from the middle of the shaft. plate: heading, width, highest point, height in degrees"""
    y = np.r_[-18.5, far * np.tan(np.radians(np.linspace(-59.7, 59.7, 33))), 18.5]; z = np.unique(np.r_[eye + 24, eye + far * np.tan(np.radians(np.linspace(plate[2] - plate[3], plate[2], 25))), eye - 40.]); Y, Z = np.meshgrid(y, z, indexing='ij'); d = np.stack([np.full_like(Y, far), Y, Z - eye], -1); u = .5 - np.degrees(np.arctan2(d[..., 1], d[..., 0])) / plate[1]; v = (plate[2] - np.degrees(np.arctan2(d[..., 2], far))) / plate[3]; n = Y.size; i, j = np.meshgrid(np.arange(len(y) - 1), np.arange(len(z) - 1), indexing='ij'); a = (i * len(z) + j).ravel(); F = np.concatenate([np.stack([a, a + 1, a + len(z)], 1), np.stack([a + len(z), a + 1, a + len(z) + 1], 1)]); return dict(P=np.stack([np.full(n, far), Y.ravel(), Z.ravel()], 1), N=np.tile([-1., 0, 0], (n, 1)).astype(np.float32), U=np.clip(np.stack([u.ravel(), v.ravel()], 1), .002, .998).astype(np.float32), C=np.tile(g['C'][0], (n, 1)), M=np.tile(g['M'][0], (n, 1)), L=np.tile(g['L'].mean(0), (n, 1)).astype(np.float32), F=F)
def on_end(r):
    """a corridor that stands on its end. nothing in it is moved: down is down for whoever falls, so the floor of the corridor is a wall here"""
    p, J = r.p, r.J; air = Air(p); W = moves(r); L = []; own = []; r.put = []; r.anim = {}
    for q in J['objects']:
        n = q['name']
        if q['zone'] in ('thin', 'thout') or n.startswith(('drip', 'crown')) and n[-1].isdigit(): continue
        q = dict(q)
        if q['zone'] == 'own': q['mesh'] = arrays(p, q); own.append(q)
        if n == 'pendulum': q['m'] = back(stand(W[n][0])); pend = q
        L.append(q)
    light(p, own, air); pend['m'] = None; f = np.arange(0, 49, 3); T, Q, S = way(W['pendulum'], f); T[-1], Q[-1] = T[0], Q[0] * np.sign(np.dot(Q[0], Q[-2])); r.put.append(dict(node='clock_pendulum', group='clock_moving', of='pendulum', t=T[0], q=Q[0], s=S[0])); r.anim['pendulum'] = dict(times=f / 24., ways=[('clock_pendulum', T, Q, S)]); return L
def flooded(r):
    """a hall with water in it. what floats stays where it is at one moment of the film; the small keys swim round in a ring"""
    p, J = r.p, r.J; air = Air(p); W = moves(r); L = []; own = []; r.put = []; r.anim = {}; f0 = 820; level = r.X['wfloor'] + float(np.fromfile(r.p.dir / 'data/E/track.bin', '<f4').reshape(-1, json.load(open(r.p.dir / 'data/E/story.json'))['keys'])[0, 13]); b = r.X['wb2']; r.water = dict(level=level, bottom=r.X['wfloor'], box=[[-b[0], b[1]], [b[0], b[2]]])
    keys = sorted((n for n in W if re.match(r'^kf\d+$', n)), key=lambda n: int(n[2:])); first = None
    for q in J['objects']:
        n = q['name']
        if q['zone'] in ('thin', 'thout') or n == 'kn' or n.startswith('bub') or re.match(r'^kf\d+$', n) and n != keys[0]: continue
        q = dict(q)
        if q['zone'] == 'own':
            q['mesh'] = arrays(p, q); own.append(q); q['m'] = back(stand(W[n][f0])) if n != 'boat' else back(stand(W[n][f0]))
            if n == keys[0]: first = q; q['name'] = 'key'
            elif n[:2] == 'pg' or n == 'cup': r.put.append(dict(node='page_%d' % (int(n[2:]) + 1) if n[:2] == 'pg' else n, group='drifting', of=n, W=W[n]))
        L.append(q)
    light(p, own, air); P = np.array([W[n][f0][:, 3] for n in keys]); c = P.mean(0); t = np.arange(37) / 36 * 48.; ways = []; first['mesh']['L'][:] = air.at(P)[:, 6].mean(0); c = np.array([-.6, -2.6, c[2]])      # the ring goes round beside the way down
    for i, n in enumerate(keys):
        A = W[n][f0]; K = []; h = i * 2.399
        for x in t: a = 2 * np.pi * x / t[-1]; Rz = turned(np.array([0, 0, 1.]), a); K.append(key(np.c_[Rz @ A[:, :3], c + Rz @ (A[:, 3] - c) + [0, 0, .12 * np.sin(2 * a + h) - .12 * np.sin(h)]]))
        T, Q, S = zip(*K); Q = list(Q); [Q.__setitem__(j, -Q[j]) for j in range(1, len(Q)) if np.dot(Q[j], Q[j - 1]) < 0]; r.put.append(dict(node=f'key_{i + 1:02d}', group='shoal', of='key', t=T[0], q=Q[0], s=S[0])); ways.append((f'key_{i + 1:02d}', np.array(T), np.array(Q), np.array(S)))
    r.anim['shoal'] = dict(times=t, ways=ways); t = np.arange(25) / 24 * 16.; ways = []
    for i, d in enumerate([d for d in r.put if 'W' in d]):
        A = d.pop('W')[f0]; K = []; h = i * 1.7
        for x in t: a = 2 * np.pi * x / t[-1]; K.append(key(np.c_[turned(np.array([.6, .8, 0]), .10 * (np.sin(a + h) - np.sin(h))) @ A[:, :3], A[:, 3] + [.03 * (np.cos(a + h) - np.cos(h)), .03 * (np.sin(a + h) - np.sin(h)), .05 * (np.sin(a + 2 * h) - np.sin(2 * h))]]))
        T, Q, S = zip(*K); d.update(t=T[0], q=Q[0], s=S[0]); ways.append((d['node'], np.array(T), np.array(Q), np.array(S)))
    r.anim['drift'] = dict(times=t, ways=ways); loose = {d['of'] for d in r.put}
    for o in own: o['m'] = None if o['name'] in loose else o['m']
    return L
HOW = dict(grown=grown, frames=frames, undone=undone, on_end=on_end, flooded=flooded)
