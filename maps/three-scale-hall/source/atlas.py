"""pictures that belong to one place: the walls, floors and ceilings of an old storey, and the backs of the books.
the stains, tears and gilding are drawn once by the shader of the film (bake.mjs) and kept as ordinary pictures, so every program shows them.
python atlas.py storeys | books | night"""
import json, subprocess, sys, numpy as np, cv2; from packs import *
OUT = MAP; WIDE = 3072; GUT = 6
FLOORS = ('carpet', 'moss', 'sand')
class Charts:
    """every flat part of a storey gets its place in one picture. the same layout for all storeys of a piece"""
    def __init__(s, name, r=None):
        f = WORK / 'charts.json'
        if not f.exists(): layout()
        J = json.load(open(f)); s.px, s.W, s.H, s.C = J['px'], J['W'], J['H'], J['charts']; s.r = r
    def pick(s, p, fn, mat):
        """chart of every triangle (n, 3, 3)"""
        c = p.mean(1); o = np.zeros(len(p), int)
        if mat in FLOORS or mat == 'ceiling': want = 'floor' if mat in FLOORS else 'ceiling'; part = np.where(c[:, 1] < -17.0, 'end', np.where(c[:, 0] > 1.72, 'side', 'main')); K = [f'{want}_{q}' for q in part]; names = [q['n'] for q in s.C]; return np.array([names.index(k) if k in names else names.index(want + '_main') for k in K])
        a = np.abs(fn[:, :2]).argmax(1); sg = np.sign(np.take_along_axis(fn, a[:, None], 1)[:, 0]); off = np.take_along_axis(c, a[:, None], 1)[:, 0]
        for i in range(len(p)): o[i] = min((k for k, q in enumerate(s.C) if q['n'] == 'wall'), key=lambda k: (s.C[k]['axis'] != a[i]) * 100 + (s.C[k]['sg'] != sg[i]) * 50 + abs(s.C[k]['at'] - off[i]) + (0 if s.C[k]['lo'][0] - .1 <= c[i, 1 - a[i]] <= s.C[k]['hi'][0] + .1 else 9))
        return o
    def place(s, p, k):
        L = np.array([(q['lo'][0], q['lo'][1], q['x'], q['y'], q.get('axis', 2)) for q in s.C])[k]; ax = L[:, 4].astype(int); u = np.where((ax == 1)[:, None], p[..., 0], p[..., 1]); v = np.where((ax == 2)[:, None], p[..., 0], p[..., 2]); hi = np.array([q['hi'][1] for q in s.C])[k]
        x = L[:, 2:3] + (u - L[:, 0:1]) * s.px; y = L[:, 3:4] + (hi[:, None] - v) * s.px; return np.stack([x / s.W, y / s.H], -1)      # top of the wall = top of the picture
    def uv(s, F, mat):
        l = s.r.loc[F.ravel()]; p = l[:, :3].reshape(-1, 3, 3); fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n = l[:, 5:8].reshape(-1, 3, 3).mean(1); fn = fn * np.sign((fn * n).sum(1, keepdims=True) + 1e-20); return s.place(p, s.pick(p, fn, mat)).reshape(-1, 2)
def tris(p, o, mats):
    a, n = o['v']; f = p.F[o['i'][0] // 3:sum(o['i']) // 3].astype(np.int64); m, fl = p.M[f[:, 0], 0], p.M[f[:, 0], 3]; return f[(fl == 5) & np.isin(m, [MID[k] for k in mats])]
def layout(X='C'):
    p = Pack(X); N = p.N; B = {}; parts = {}
    for o in p.J['objects']:
        if o['look'] != 'std' or not o['name'].startswith('floor'): continue
        f = tris(p, o, ('wallpaper', *FLOORS, 'ceiling')); P = p.P[f]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn *= np.sign((fn * N[f].mean(1)).sum(1, keepdims=True) + 1e-20); m = p.M[f[:, 0], 0]; c = P.mean(1)
        for i in np.unique(m):
            q = m == i; n = MATS[i]
            if n == 'wallpaper': a = np.abs(fn[q, :2]).argmax(1); sg = np.sign(np.take_along_axis(fn[q], a[:, None], 1)[:, 0]); off = np.take_along_axis(c[q], a[:, None], 1)[:, 0]; key = [('wall', int(x), float(y), round(float(z) * 4) / 4) for x, y, z in zip(a, sg, off)]
            else: w = 'floor' if n in FLOORS else 'ceiling'; key = [(f"{w}_{'end' if y < -17.0 else 'side' if x > 1.72 else 'main'}",) for x, y in c[q, :2]]
            K = sorted(set(key)); kk = np.array([K.index(k) for k in key])
            for j, k in enumerate(K):
                v = P[q][kk == j]; ax = k[1] if len(k) > 1 else 2; uv = np.stack([v[..., 0] if ax == 1 else v[..., 1], v[..., 0] if ax == 2 else v[..., 2]], -1).reshape(-1, 2); lo, hi = B.get(k, (np.full(2, 1e9), np.full(2, -1e9))); B[k] = (np.minimum(lo, uv.min(0)), np.maximum(hi, uv.max(0)))
    long = max(hi[0] - lo[0] for lo, hi in B.values()); px = (WIDE - 2 * GUT) / long; x = y = GUT; row = 0; C = []
    for k, (lo, hi) in sorted(B.items(), key=lambda q: -(q[1][1][0] - q[1][0][0])):
        w, h = (hi - lo) * px
        if x + w > WIDE - GUT + 1: x = GUT; y += row + GUT; row = 0
        C.append(dict(n=k[0], x=x, y=y, lo=lo.tolist(), hi=hi.tolist(), **(dict(axis=k[1], sg=k[2], at=k[3]) if len(k) > 1 else dict(axis=2)))); x += w + GUT; row = max(row, h)
    H = int(np.ceil((y + row + GUT) / 16) * 16); json.dump(dict(px=px, W=WIDE, H=H, charts=C), open(WORK / 'charts.json', 'w')); print('storey picture', WIDE, 'x', H, f'{px:.0f} points per metre', len(C), 'parts')
def draw(jobs): json.dump(jobs, open(WORK / 'bake.json', 'w')); subprocess.run(['node', str(TOOLS / 'bake.mjs')], check=True)
def put(f, P, N, U, C, M, T): n = len(P); f.write_bytes(b''.join(np.ascontiguousarray(a).tobytes() for a in (P.astype('<f4'), N.astype('<f4'), U.astype('<f4'), T.astype('<f4'), C.astype('u1'), M.astype('u1')))); return n
def fill(a, on, n=24):
    """the colours at the edge of a part run on into the gap, so that small mipmaps stay clean"""
    from scipy import ndimage as ni
    i = ni.distance_transform_edt(~on, return_distances=False, return_indices=True); return a[tuple(i)]
def save(f, a, q): f.parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(f), a[..., ::-1] if a.ndim == 3 else a, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x411111 if q > 88 else 0x221111])
def storeys(X='C'):
    layout(X); p = Pack(X); N = p.N; ch = Charts('x'); J = []
    for o in p.J['objects']:
        if o['look'] != 'std' or not o['name'].startswith('floor'): continue
        f = tris(p, o, ('wallpaper', *FLOORS, 'ceiling'))
        if not len(f): continue
        T = np.zeros((len(f), 3, 2)); m = p.M[f[:, 0], 0]; P = p.P[f].astype(float); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn *= np.sign((fn * N[f].mean(1)).sum(1, keepdims=True) + 1e-20)
        for i in np.unique(m): q = m == i; T[q] = ch.place(P[q], ch.pick(P[q], fn[q], MATS[i]))
        v = f.ravel(); k = o['name'][-1]; J.append(dict(name=f'storey_{k}', file=f'storey_{k}.bin', piece='C', w=ch.W, h=ch.H, foot=1 / ch.px, n=put(WORK / f'storey_{k}.bin', p.P[v], N[v], p.U[v], p.C[v], p.M[v], T.reshape(-1, 2))))
    draw(J)
    for j in J:
        a, b = (np.fromfile(WORK / f"{j['name']}_{k}.raw", 'u1').reshape(j['h'], j['w'], 4) for k in 'ab'); on = a[..., 3] > 127; c = fill(a[..., :3], on); m = cv2.resize(fill(b[..., :3], on), (j['w'] // 2, j['h'] // 2), interpolation=cv2.INTER_AREA); k = j['name'][-1]
        d = OUT / 'textures'; save(d / f'storey_{k}_color.jpg', c, 86); save(d / f'storey_{k}_orm.jpg', np.dstack([m[..., 2], m[..., 0], m[..., 1] * 0]), 86)
        print(j['name'], f'{on.mean():.0%} used', c.reshape(-1, 3).mean(0).round())
LOUD = 1.4      # the tint of a book is stored divided by this
SIZE = 4096; NC, ND = 16, 12
def palette():
    f = WORK / 'books.json'
    if f.exists(): return json.load(open(f))
    p = Pack('A'); k = (p.M[:, 0] == MID['book']); c = np.unique(p.C[k][:, :3], axis=0).astype(float) / 255.; from scipy.cluster.vq import kmeans2; q, l = kmeans2(np.sqrt(c), NC, seed=4, minit='++', iter=60); P = np.array([(c[l == i].max(0) if (l == i).any() else [.5, .5, .5]) for i in range(NC)]).clip(.012, 1)
    h = lambda x, y, z: (lambda q: (lambda q: (q[0] + q[1]) * q[2] % 1)(q + (q @ (q[[1, 0, 2]] + 33.33))))(np.array([x, y, z]) * [.1031, .1030, .0973] % 1); T = {}
    for s in range(256): T.setdefault(int(h(s, 7., 1.) * 9.99), []).append(s)
    S = [T[t][0] for t in sorted(T)] + [T[t][1] for t in (0, 3, 5, 9, 1, 2)]; json.dump(dict(colors=P.tolist(), seeds=S[:ND]), open(f, 'w')); print('patterns', sorted(T), S[:ND]); return json.load(open(f))
def cell(kind, c, d):
    """x, y, width, height in the picture of the books"""
    if kind == 0: i = c * ND + d; return i % 32 * 128, i // 32 * 512, 128, 512
    if kind == 1: return d * 512, 3072, 512, 512
    return c * 256, 3584 + (kind - 2) * 256, 256, 256
def _h(x, y, z):
    p = np.stack(np.broadcast_arrays(np.asarray(x, float), y, z), -1) * [.1031, .1030, .0973] % 1; p = p + (p * (p[..., [1, 0, 2]] + 33.33)).sum(-1, keepdims=True); return (p[..., 0] + p[..., 1]) * p[..., 2] % 1
class Books:
    def uv(s, r, F):
        J = palette(); P = np.array(J['colors']); f = F.ravel(); c = r.C[f, :3] / 255.; fl = r.M[f, 3]; sd = r.M[f, 2].astype(int); u = r.U[f].clip(0, 1); d = ((np.sqrt(c)[:, None] - np.sqrt(P)[None] * .93) ** 2).sum(2).argmin(1); kind = np.select([fl == 2, fl < 2, fl == 3], [0, 1, 2], 3); X = np.zeros((len(f), 4)); de = sd * 7 % ND
        for k in range(4):
            q = kind == k
            if q.any(): X[q] = np.stack([np.broadcast_to(v, q.sum()) for v in cell(k, d[q], de[q] if k == 0 else sd[q] % 4)], 1)
        along = u[:, 0]; across = u[:, 1]; x = np.where(kind == 0, across, along); y = np.where(kind == 0, 1 - along, across); e = 3.; uv = np.stack([X[:, 0] + e + x * (X[:, 2] - 2 * e), X[:, 1] + e + y * (X[:, 3] - 2 * e)], 1) / SIZE; t = np.where((kind == 1)[:, None], c, np.clip(c / P[d], .45, 1)); 
        own = np.stack([_h(sd + a, 5. + a, 21. + a) for a in (0., 17.3, 41.9)], 1); return uv, np.c_[np.clip(t * (1 + .55 * (own - .5)) / LOUD, 0, 1), r.C[f, 3] / 255.]
def books():
    J = palette(); Q = []
    def quad(kind, c, d, col, seed, flag, w, h):
        x, y, a, b = cell(kind, c, d); co = np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], float)                                 # (across the picture, down the picture)
        U = np.c_[1 - co[:, 1], co[:, 0]] if kind == 0 else co; p = np.c_[co[:, 0] * w, np.zeros(6), (1 - co[:, 1]) * h]; Q.append((p + [seed * .37, 0, 0], np.tile([0, -1., 0], (6, 1)), U, np.tile(np.r_[np.clip(np.array(col) * 255, 0, 255), 0], (6, 1)), np.tile([MID['book'], 64, seed, flag], (6, 1)), (np.array([x, y]) + co * [a, b]) / SIZE))
    for c in range(NC):
        for d in range(ND): quad(0, c, d, J['colors'][c], J['seeds'][d], 2, .034, .24)
        quad(2, c, 0, J['colors'][c], 11 + c, 3, .16, .034); quad(3, c, 0, J['colors'][c], 40 + c, 4, .034, .24)
    for d in range(4): quad(1, 0, d, (1, 1, 1), 60 + d, 0, .16, .22)
    P, N, U, C, M, T = (np.concatenate([q[i] for q in Q]) for i in range(6)); draw([dict(name='books', file='books.bin', piece='A', w=SIZE, h=SIZE, foot=.24 / 512, n=put(WORK / 'books.bin', P, N, U, C, M, T))])
    a, b = (np.fromfile(WORK / f'books_{k}.raw', 'u1').reshape(SIZE, SIZE, 4) for k in 'ab'); on = a[..., 3] > 127; save(OUT / 'textures/books_color.jpg', fill(a[..., :3], on), 88); m = cv2.resize(fill(b[..., :3], on), (SIZE // 2,) * 2, interpolation=cv2.INTER_AREA); save(OUT / 'textures/books_orm.jpg', np.dstack([m[..., 2], m[..., 0], m[..., 1]]), 86); print('books', f'{on.mean():.0%}')
def night(n=2048, S=2048):
    """black paper, the pattern of the yellow paper printed on it in gold, six times as large. it repeats, so it is one small picture. blue of the orm picture = metal"""
    c = np.fromfile(SHOOT / 'web/pack/color.bin', 'u1', n * n * 4).reshape(n, n, 4)[..., :3] / 255.; lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); g = lin[..., 1]; g = g / g.mean(); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); gd = st(.87, .73, cv2.GaussianBlur(np.tile(g, (2, 2)), (0, 0), .8)[n // 2:n // 2 + n, n // 2:n // 2 + n]); gd = np.roll(gd, (n // 2, n // 2), (0, 1)); gd = cv2.resize(gd.astype(np.float32), (S, S), interpolation=cv2.INTER_AREA)
    a = np.array([.009, .009, .013]) * (1 - gd[..., None]) + np.array([1., .74, .30]) * .92 * gd[..., None]; a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); save(OUT / 'textures/wallpaper_night_color.jpg', np.round(a * 255).astype('u1'), 88); save(OUT / 'textures/wallpaper_night_orm.jpg', np.round(np.dstack([1 + 0 * gd, .42 - .14 * gd, 1 + 0 * gd]) * 255).astype('u1'), 88); print('night', f'{gd.mean():.0%} gold')
if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:] or ('storeys', 'books', 'night')]
