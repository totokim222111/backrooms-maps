"""python game/collision.py    simple shapes for walking -> game/out/shelf_collision.glb, kitchen_collision.glb.  node names end in -colonly (Godot makes bodies of them by itself)"""
import json, sys, numpy as np; from scipy.spatial import ConvexHull; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from export import *; from export import packed; import dim
def weld(P, F, d=.02): q = np.round(P / d).astype(np.int64); _, k, i = np.unique(q, axis=0, return_index=True, return_inverse=True); i = i.reshape(-1); F = i[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; return P[k].astype(np.float32), F
def hull(P): h = ConvexHull(P); u, i = np.unique(h.simplices, return_inverse=True); F = i.reshape(-1, 3); Q = P[u]; n = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); s = (n * (Q[F].mean(1) - Q.mean(0))).sum(1) < 0; F = np.where(s[:, None], F[:, ::-1], F); return Q, F
def less(P, F, n, d=.02):
    """meshoptimizer, loose pieces smaller than the error fall away"""
    import os, subprocess, tempfile; P, F = weld(P, F, d)
    if len(F) <= n: return P, F
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t); P.astype('<f4').tofile(p / 'p.bin'); F.astype('<u4').tofile(p / 'i.bin'); subprocess.run(['node', str(RT / 'game/less.mjs'), str(p), str(n)], check=True); F = np.fromfile(p / 'o.bin', '<u4').reshape(-1, 3).astype(np.int64)
    u, i = np.unique(F, return_inverse=True); return P[u], i.reshape(-1, 3)
def pieces(P, F):
    P, F = weld(P, F); g = coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(P),) * 2); _, l = connected_components(g, False); return [P[l == k] for k in np.unique(l)]
def hulls(P, F, n=60, big=.5):
    """one lump for every loose piece; pieces inside a bigger one fall away"""
    H = sorted((q for q in pieces(P, F) if len(q) > 3 and np.ptp(q, axis=0).min() > .02 and np.ptp(q, axis=0).max() > big), key=lambda q: -np.prod(np.ptp(q, axis=0))); out = []; box = []
    for q in H:
        lo, hi = q.min(0), q.max(0)
        if any((lo > a - .1).all() and (hi < b + .1).all() for a, b in box): continue
        box.append((lo, hi)); out.append(less(*hull(q), n))
    return join(out)
def join(L): n = np.cumsum([0] + [len(p) for p, _ in L]); return np.concatenate([p for p, _ in L]), np.concatenate([f + k for (_, f), k in zip(L, n)])
def grid(x, y, z): X, Y = np.meshgrid(x, y); P = np.stack([X, Y, z(X, Y)], -1).reshape(-1, 3); a = (np.arange(len(y) - 1)[:, None] * len(x) + np.arange(len(x) - 1)).ravel(); n = len(x); return P, np.concatenate([np.c_[a, a + 1, a + n + 1], np.c_[a, a + n + 1, a + n]])
def build():
    J, V, I = packed(); O = {}
    for o in J['objects']: O.setdefault(o['name'], {})[o['look']] = (V['P'], I[o['i'][0]:sum(o['i'])].reshape(-1, 3), o)
    def take(n, looks=None): L = []; [L.append((V['P'][o['v'][0]:sum(o['v'])], F.astype(np.int64) - o['v'][0])) for k, (P, F, o) in O[n].items() if looks is None or any(k.startswith(x) for x in looks)]; return join(L)
    S, K = {}, {}; r = np.r_[np.arange(0, 180, 12), np.arange(180, 300, 5), np.arange(300, 361, 1.5), np.arange(365, 401, 5)]; x = np.r_[np.arange(-43, -18, 5), np.arange(-18, 18.1, 1.5), np.arange(23, 43.1, 5)]; S['glass_shelf'] = grid(x, r, lambda a, b: dim.sag(a, b)); S['walls'] = less(*take('tunnel'), 5000)
    for n in O:
        if n.startswith('carton'): S[n.replace('carton', 'carton_')] = less(*hull(take(n, ['carton_'])[0]), 90)
    for n, k in dict(eggs=80, berries=70, prop_tomatoes=120, prop_pickle=160, prop_cheese=90, jar_jam=80, jar_jam2=80, jar_pickles=80, milkbottle=90, butter=24, cans=70, plates=70, yolk=60).items(): S[TITLE.get(n, n.replace('prop_', ''))] = hulls(*take(n), n=k, big=1.)
    for n, k in dict(prop_lettuce=900, pot=900, rack=5200, shell=160, spill=700, trims=1800).items(): S[TITLE.get(n, n)] = less(*take(n), k)
    K['kitchen'] = less(*take('room'), 15000); K['refrigerator'] = less(*take('fridge', ['std']), 1500); K['door'] = less(*take('door', ['std']), 1800); return S, K
def glb(parts, f):
    G = Gltf(f.stem); tri = 0
    for n, (P, F) in parts.items():
        org = np.array([*HINGE, 0.]) if n == 'door' else np.zeros(3); P = np.round((np.asarray(P, float) - org) @ C3.T, 3).astype(np.float32); u, i = np.unique(P, axis=0, return_inverse=True); F = i.reshape(-1)[F]; a = u[F]; F = F[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-6]; tri += len(F); G.j['meshes'].append(dict(name=n, primitives=[dict(attributes=dict(POSITION=G.acc(u, 'VEC3')), indices=G.acc(F.ravel().astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True))])); G.node(n + '-colonly', mesh=len(G.j['meshes']) - 1, translation=(C3 @ org).tolist())
    G.tri = tri; G.write(f); print({n: len(q[1]) for n, q in parts.items()})
if __name__ == '__main__': S, K = build(); glb(S, DST / 'shelf_collision.glb'); glb(K, DST / 'kitchen_collision.glb')
