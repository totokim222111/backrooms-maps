"""python collide.py <room>...    simple bodies to stand on and to bump into: <room>_collision.glb
every connected piece that looks like a box becomes a box, rows of books become one box, the rest is thinned out hard. things smaller than 30 cm (times their scale, at most) are left out"""
import json, subprocess, sys, numpy as np; from export import *; import stage; stage.LIGHT = False; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
SKIP = {'jarfill', 'lamp', 'bulbglass', 'tube', 'pages', 'velvet', 'paper', 'leaf', 'map', 'gilt', 'leather', 'black'}; BIG = {('gilt', 'room')}      # the large key in the flooded hall
BOX = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]) * 2. - 1; BF = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
def rect(p):
    """smallest upright box round the points: centre, half size, turn"""
    from scipy.spatial import ConvexHull
    try: h = p[ConvexHull(p[:, :2]).vertices, :2]
    except Exception: h = p[:, :2]
    e = np.roll(h, -1, 0) - h; an = np.unique(np.round(np.arctan2(e[:, 1], e[:, 0]) % (np.pi / 2), 3)); an = np.r_[0, an][:64]; c, s = np.cos(an), np.sin(an); u = h[:, 0, None] * c + h[:, 1, None] * s; v = -h[:, 0, None] * s + h[:, 1, None] * c; w, d = np.ptp(u, 0), np.ptp(v, 0); A = w * d; k = int(A.argmin()); k = 0 if A[0] <= A[k] * 1.02 else k; m = np.array([(u[:, k].max() + u[:, k].min()) / 2, (v[:, k].max() + v[:, k].min()) / 2]); z0, z1 = p[:, 2].min(), p[:, 2].max()
    return np.array([m[0] * c[k] - m[1] * s[k], m[0] * s[k] + m[1] * c[k], (z0 + z1) / 2]), np.array([w[k] / 2, d[k] / 2, (z1 - z0) / 2]), an[k]
def hull(p, k=40):
    """a closed body with few corners round the points"""
    from scipy.spatial import ConvexHull
    i = np.arange(k * 3) + .5; z = 1 - 2 * i / len(i); a = i * np.pi * (3 - 5 ** .5); D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); D = np.r_[D, np.eye(3), -np.eye(3)]; q = p[np.unique((p @ D.T).argmax(0))]; h = ConvexHull(q); f = h.simplices.copy(); m = q.mean(0); s = np.einsum('ij,ij->i', np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]), q[f[:, 0]] - m) < 0; f[s] = f[s][:, ::-1]; u, j = np.unique(f, return_inverse=True); return q[u], j.reshape(-1, 3)
def big_ok(size, small): return size.max() < 2.5 * small
def boxmesh(c, h, a): R = rz(np.degrees(a)); return (BOX * h) @ R.T + c
def simplify(P, F, keep, err, w):
    w.mkdir(parents=True, exist_ok=True); P.astype('<f4').tofile(w / 'p.bin'); np.zeros((len(P), 1), '<f4').tofile(w / 'a.bin'); np.concatenate(F).astype('<u4').tofile(w / 'i.bin'); at = 0; J = []
    for f, k, e in zip(F, keep, err): J.append(dict(i=[at, f.size], keep=k, err=e, w=[0])); at += f.size
    json.dump(dict(na=1, groups=J), open(w / 'in.json', 'w')); subprocess.run(['node', str(TOOLS / 'reduce.mjs'), str(w)], check=True, stdout=subprocess.DEVNULL); I = np.fromfile(w / 'o.bin', '<u4').astype(np.int64); return [I[a:a + n].reshape(-1, 3) for a, n, _ in json.load(open(w / 'o.json'))]
def build(name):
    if name == 'connector':
        q = 1.1; z = -TL; B = [((x, y, -TL / 2), (hx, hy, TL / 2)) for x, y, hx, hy in ((q + .1, 0, .1, q + .2), (-q - .1, 0, .1, q + .2), (0, q + .1, q + .2, .1), (0, -q - .1, q + .2, .1))]; V = [boxmesh(np.array(c), np.array(h), 0.) for c, h in B]; return write(np.concatenate(V), np.concatenate([BF + 8 * i for i in range(4)]), OUT / 'connector/throat_collision.glb', 'throat_collision')
    r = Room(name); r.load(); P, V, FF, n = r.P, [], [], 0; K = {}; by = {}; rest, rk, re = [], [], []; count = dict(box=0, rows=0, thin=0); hold = r.D.get('hold', {}); solid = r.D.get('solid'); G = [(g, f) for g, f in zip(r.G, r.F) if (g['mat'] not in SKIP or (g['mat'], g['o']['name']) in BIG) and g['o']['name'] not in hold and g['o']['name'] not in r.loose and (not solid or g['o']['name'] in solid) and g['look'] not in ('lamp', 'lampglass')]; F = np.concatenate([f for g, f in G]); mt = np.concatenate([np.full(len(f), MID[g['mat']]) for g, f in G]); ob = np.concatenate([np.full(len(f), r.objs.index(g['o'])) for g, f in G]); sheet = np.concatenate([np.full(len(f), g['look'] == 'sheet') for g, f in G]); F, mt, ob = F[~sheet], mt[~sheet], ob[~sheet]
    used = np.unique(F); T = r.loc[:, 3] * r.loc[:, 4]; _, inv = np.unique(np.round(P[used] / T[used, None] * 3000).astype(np.int64) if name != 'great-hall' else np.round(P[used] * 2000).astype(np.int64), axis=0, return_inverse=True); W = np.zeros(len(P), np.int64); W[used] = inv.ravel(); f = W[F]; m = inv.max() + 1; k, lab = cc(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)), directed=False); tl = lab[f[:, 0]]; o = np.argsort(tl, kind='stable'); F, tl, mt, ob = F[o], tl[o], mt[o], ob[o]; cut = np.r_[0, np.nonzero(np.diff(tl))[0] + 1, len(tl)]; rows = {}
    for a, b in zip(cut[:-1], cut[1:]):
        f = F[a:b]; v = np.unique(f); p = P[v]; t = float(T[v[0]]); size = np.ptp(p, 0); name_ = MATS[mt[a]]; small = max(.30, min(.12 * t, .6))
        if name_ == 'book' and r.D.get('how') in (None, 'undone'): c, h, an = rect(p); rows.setdefault((int(ob[a]), round(an * 20), round((c[2] - h[2]) / t * 25), int((np.arctan2(c[1], c[0]) + np.pi / 4) // (np.pi / 2) if 'shelves' in name else 0), round(t, 2)), []).append(p); continue
        if size.max() < small or (np.sort(size)[1] < .06 and size.max() < 1.): continue
        c, h, an = rect(p); q = (p - c) @ rz(np.degrees(an)); d = np.abs(np.abs(q) - h).min(1); tol = max(.015, min(.16 * h.min() * 2, .05 * t, .25))
        A = np.linalg.norm(np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]), axis=1).sum() / 2; full = 8 * (h[0] * h[1] + h[1] * h[2] + h[0] * h[2])
        X = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]) @ rz(np.degrees(an)) / 2; face = 4 * np.array([h[1] * h[2], h[0] * h[2], h[0] * h[1]]); j = int(face.argmax()); whole = np.maximum(X[:, j], 0).sum() > .93 * face[j] and (h.min() < .03 or ((P[f[:, 0]] - c) @ rz(np.degrees(an)) * X).sum() / 3 > .6 * 8 * h.prod()) and not any((np.abs((np.array(e[:2]) - c[:2]) @ rz(np.degrees(an))[:2, :2]) < h[:2]).all() for e in ((0, 0), r.exit))      # a board with a hole in it is not a box
        if (whole or big_ok(size, small)) and d.max() < tol and .55 * full < A < 1.7 * full or size.max() < 1.6 * small: V.append(boxmesh(c, np.maximum(h, .004), an)); FF.append(BF + n); n += 8; count['box'] += 1; continue
        big = size.max(); rest.append(f); near = any((np.abs((np.array(e[:2]) - c[:2]) @ rz(np.degrees(an))[:2, :2]) < h[:2] + .1).all() for e in ((0, 0), r.exit)); rk.append(min(1., max(.006, 12 / len(f), 500 / len(f) if near else 0))); re.append(.02 if near else float(np.clip(.012 * big, .015, .35 if t > 4 else .06)))
    for (ob_, an, z, side, t), L in rows.items():
        c = np.concatenate(L); a = an / 20; q = c @ rz(np.degrees(a)); lo = np.array([(p @ rz(np.degrees(a))).min(0) for p in L]); hi = np.array([(p @ rz(np.degrees(a))).max(0) for p in L]); ax = 0 if np.ptp(q[:, 0]) > np.ptp(q[:, 1]) else 1; s = np.argsort(lo[:, ax]); lo, hi = lo[s], hi[s]; cur = [lo[0].copy(), hi[0].copy()]; done = []
        for i in range(1, len(lo)):
            if lo[i, ax] < cur[1][ax] + .30 * t: cur[0] = np.minimum(cur[0], lo[i]); cur[1] = np.maximum(cur[1], hi[i])
            else: done.append(cur); cur = [lo[i].copy(), hi[i].copy()]
        done.append(cur)
        for l, u in done:
            if (u - l).max() < .3: continue
            V.append(boxmesh((l + u) / 2 @ rz(np.degrees(a)).T, (u - l) / 2, a)); FF.append(BF + n); n += 8; count['rows'] += 1
    for g, f in zip(r.G, r.F):      # things that hang in the air: one closed body round each of them, or round each of its parts
        q = hold.get(g['o']['name'])
        if q is None or g['look'] in ('glass', 'lamp') or q and g['mat'] not in q.split() and g['look'] not in q.split(): continue
        by.setdefault((g['o']['name'], g['mat'] if q else ''), []).append(f.ravel())
    for L in by.values(): v, f = hull(P[np.unique(np.concatenate(L))]); V.append(v); FF.append(f + n); n += len(v); count['round'] = count.get('round', 0) + 1
    if r.window:      # one wall on every side, a hand's breadth behind the wallpaper: what is in the frames can be looked at, not walked into. the frame at the bottom is open
        top, bot = .4, r.D['deep']
        for z, hz, ox, oy in ((.2, .2, 1.1, 1.1), (bot - .02, .2, *json.load(open(TOOLS / 'frames.json'))['bottom'][:2])):      # above and below: a slab with a hole
            for x, y, hx, hy in (((3.5 + ox) / 2, 0, (3.5 - ox) / 2, 3.5), (-(3.5 + ox) / 2, 0, (3.5 - ox) / 2, 3.5), (0, (3.5 + oy) / 2, ox, (3.5 - oy) / 2), (0, -(3.5 + oy) / 2, ox, (3.5 - oy) / 2)): V.append(boxmesh(np.array([x, y, z]), np.array([hx, hy, hz]), 0.)); FF.append(BF + n); n += 8; count['walls'] = count.get('walls', 0) + 1
        for x, y, hx, hy in ((3.21, 0, .3, 3.5), (-3.21, 0, .3, 3.5), (0, 3.21, 3.5, .3), (0, -3.21, 3.5, .3)): V.append(boxmesh(np.array([x, y, (top + bot) / 2]), np.array([hx, hy, (top - bot) / 2]), 0.)); FF.append(BF + n); n += 8; count['walls'] = count.get('walls', 0) + 1
    R = simplify(P, rest, rk, re, WORK / (name + '_c')) if rest else []; count['thin'] = sum(map(len, R)); f = np.concatenate(R); u, i = np.unique(f, return_inverse=True); V.append(P[u]); FF.append(i.reshape(-1, 3) + n); print(name, count); write(np.concatenate(V), np.concatenate(FF), OUT / 'rooms' / name / f'{name}_collision.glb', name + '_collision')
def write(P, F, f, name):
    g = Gltf(name); F = F[np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) > 1e-7]; g.tri, g.ver = len(F), len(P); g.node(name + '-colonly', mesh=g.mesh(name, [dict(attributes=dict(POSITION=g.acc((P @ C3.T).astype('<f4'), 'VEC3')), indices=g.acc(F.ravel().astype('<u2' if len(P) < 65536 else '<u4'), 'SCALAR', idx=True))])); g.write(f)
if __name__ == '__main__': [build(n) for n in sys.argv[1:]]
