"""collide.py k ... : simple shapes for walking -> game/out/room_k_collision.glb. The room without its ornaments, things as boxes or coarse bodies, and a low ramp on both sides of the glasses that begin a little above the floor (not at the two above a mantelpiece)"""
from export import *; W_ = pathlib.Path('game/work'); BOXES = ('case', 'low', 'seat', 'cupboard', 'sidetable', 'hedge', 'rosebush', 'mantelclock', 'readingtable', 'teatable'); NOT = ('lawn', 'bush', 'panel', 'tulip', 'sheet', 'pendant', 'glasspane', 'dome', 'openbook'); ORN = {'gilt', 'brass', 'steel', 'ember', 'flame', 'page', 'sign', 'signg', 'glass', 'water', 'flow', 'mist', 'mirror', 'leaf', 'petal', 'drop', 'lamp', 'lampx', 'bulb', 'china', 'book', 'velvet', 'milk', 'jarfill'}
BF = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
def box(a, b): return np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for k, j, i in ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0))])
def raw(z, n, drop=()):
    t0, nt, _, v0, nv = z['mesh'].item()[n][:5]; ix = z['ix'][t0:t0 + nt]; m = ix[:, 3] & 0xffff; ok = ~np.isin(np.array(NAMES)[m], list(drop)); f = ix[ok, :3].astype('i8') - v0; P = z['pos'][v0:v0 + nv]; _, w, j = np.unique(np.round(P, 3), axis=0, return_index=True, return_inverse=True); f = j.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; P = P[w]; u, i = np.unique(f, return_inverse=True); return P[u], i.reshape(-1, 3)
def coarse(L, name):
    q = [dict(p=p.astype('f4'), n=np.zeros((len(p), 3)), uv=np.zeros((len(p), 2)), c=np.zeros((len(p), 3)), l=None, f=f, keep=k, err=e) for p, f, k, e in L]; reduce(q, W_ / name); return [(d['p'], d['f']) for d in q]
def ramp(M, sill, wide, run):
    """M: middle of the glass on the floor of whoever comes, y away from the glass; a wedge"""
    a = wide / 2; P = np.array([[-a, 0, 0], [a, 0, 0], [-a, run, 0], [a, run, 0], [-a, 0, sill], [a, 0, sill], [-a, -.12, sill], [a, -.12, sill], [-a, -.12, 0], [a, -.12, 0]]); return (P @ M[:3, :3].T + M[:3, 3], np.array([[2, 3, 5], [2, 5, 4], [4, 5, 7], [4, 7, 6], [0, 2, 4], [1, 5, 3], [0, 4, 6], [0, 6, 8], [1, 7, 5], [1, 9, 7]]))
def build(k, z):
    names = list(z['mesh'].item()); p, f = raw(z, f'r_{k}', ORN)
    for G, a, b in openings(k): f, w = cut(p, f, I4 @ G @ np.array([[1., 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]), a, b, z1=.12); p = np.r_[p, np.array([v @ p[i] for i, v in w]).reshape(-1, 3)]
    u, i = np.unique(np.round(p, 5), axis=0, return_inverse=True); p, f = u, i.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; L = [(p, f, .15, .015)]; T, seen = [], {}
    for i in np.flatnonzero(z['sroom'] == k):
        n = names[z['sm'][i]]; key = ''.join(c for c in n.split('_')[0] if not c.isdigit()); M = z['sM'][i].copy(); M[:3, 3] -= ORG(k); s = np.linalg.norm(M[:3, 0])
        if n[:2] == 'r_' or n == 'glassq' or key in NOT: continue
        P = z['pos'][z['mesh'].item()[n][3]:][:z['mesh'].item()[n][4]]; size = np.ptp(P, 0) * s
        if size.max() < .32: continue
        if n not in seen:
            if key in BOXES or key[:4] == 'book' or size.max() < .7: seen[n] = (box(P.min(0), P.max(0)), BF)
            else: q = raw(z, n, {'leaf', 'petal'}); seen[n] = len(L); L.append((*q, 260 / max(260, len(q[1])), float(np.ptp(q[0], 0).max()) * .03))
        T.append((n, M))
    R = coarse(L, f'c{k}'); V, F, at = [R[0][0]], [R[0][1]], len(R[0][0])
    for n, M in T: v, f = seen[n] if isinstance(seen[n], tuple) else R[seen[n]]; V.append(v @ M[:3, :3].T + M[:3, 3]); F.append(f + at); at += len(v)
    up = -1. if 5 <= k <= 8 else 1.; E = np.load(f'data/parts/r_{k}.npz', allow_pickle=True)['E']; FL = lambda m, y0: np.array([[m[0, 0], m[0, 1], 0, m[0, 3]], [m[1, 0], m[1, 1], 0, m[1, 3]], [0, 0, up, y0], [0, 0, 0, 1]])
    def put(G, w): fl = G[2, 3] + (0. if up > 0 else 3.24); h = MW[w][1]; c = G[2, 3] + MZ[w]; sill = (c - h / 2 - fl) * up if up > 0 else fl - (c + h / 2); r = ramp(FL(G, fl), sill, MW[w][0], max(.9, sill * 1.45)); MW[w][0] == 1.5 or (V.append(r[0]), F.append(r[1] + at_())); return round(float(sill), 2)
    at_ = lambda: sum(map(len, V[:-1])); BACK = np.diag([-1., -1, 1, 1]); sills = [put(E @ BACK, k + 1 if k < 8 else 1)] + ([put(np.eye(4), k)] if k else [])                # the glass ahead (one comes from -y), the glass behind (one comes from +y)
    V, F = np.concatenate(V) @ C4[:3, :3].T, np.concatenate(F); F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-6]; g = Glb('mirrors/game/collide.py'); g.node(True, name=f'room_{k}-colonly', mesh=g.mesh(f'room_{k}_collision', [dict(attributes=dict(POSITION=g.acc(V.astype('f4'), 'VEC3', mm=True)), indices=g.index(F, len(V)))])); g.save(OUT / f'room_{k}_collision.glb'); print(k, 'triangles', len(F), 'room', len(R[0][1]), 'things', len(T), 'sills', sills)
if __name__ == '__main__':
    z = np.load('data/scene.npz', allow_pickle=True); z = {q: z[q] for q in ('mesh', 'ix', 'pos', 'sm', 'sM', 'sroom')}; [build(int(k), z) for k in sys.argv[1:]]
