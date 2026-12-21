"""python game/collision.py    simple shapes for walking, drawn from the measures of the ship -> game/out/ship_collision.glb, dry_ship_collision.glb.  node names end in -colonly (Godot makes bodies of them by itself)
all of it is in the axes of the ship: x starboard, y aft, z up"""
import json, sys, numpy as np; from scipy.spatial import ConvexHull
from export import *; from dim import *
Q = lambda a, b, c, d: (np.array([a, b, c, d], float), np.array([[0, 1, 2], [0, 2, 3]]))
def join(L): n = np.cumsum([0] + [len(p) for p, _ in L]); return np.concatenate([p for p, _ in L]), np.concatenate([f + k for (_, f), k in zip(L, n)])
def box(a, b):
    x0, y0, z0 = a; x1, y1, z1 = b; P = np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], float); return P, np.array([[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]])
def hull(P): h = ConvexHull(P); u, i = np.unique(h.simplices, return_inverse=True); F = i.reshape(-1, 3); P = P[u]; n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s = (n * (P[F].mean(1) - P.mean(0))).sum(1) < 0; return P, np.where(s[:, None], F[:, ::-1], F)
def cyl(x, y, z0, z1, r, n=12): a = np.arange(n) * 2 * np.pi / n + np.pi / n; c = np.c_[x + np.cos(a) * r, y + np.sin(a) * r]; return hull(np.r_[np.c_[c, np.full(n, z0)], np.c_[c, np.full(n, z1)]])
def sheet(A, B): n = len(A); a = np.arange(n - 1); return np.r_[A, B], np.r_[np.c_[a, a + 1, a + n + 1], np.c_[a, a + n + 1, a + n]]
def wall_x(x, y0, y1, z0, z1, holes=()):
    """an upright plane at x with openings (y0, y1, z0, z1)"""
    o = []; y = y0
    for a, b, c, d in sorted(holes): o += [Q((x, y, z0), (x, a, z0), (x, a, z1), (x, y, z1))]; o += [Q((x, a, z0), (x, b, z0), (x, b, c), (x, a, c))] if c > z0 else []; o += [Q((x, a, d), (x, b, d), (x, b, z1), (x, a, z1))] if d < z1 else []; y = b
    return join(o + [Q((x, y, z0), (x, y1, z0), (x, y1, z1), (x, y, z1))])
def wall_y(y, x0, x1, z0, z1, holes=()): P, F = wall_x(y, x0, x1, z0, z1, holes); return P[:, [1, 0, 2]], F
def flat(x0, x1, y0, y1, z): return Q((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
HW = .47; TOP = 2.09
def hall():
    O = {}; X, A, B = POOL['x'], POOL['y0'], POOL['y1']; Y = np.arange(0, LY + .1, 2.); K = DECK + .035
    O['deck'] = join([flat(-HX, -X, 0, LY, DECK), flat(X, HX, 0, LY, DECK), flat(-X, X, 0, A, DECK), flat(-X, X, B, LY, DECK)])
    yy = np.r_[A, A + 34, B]; zz = [float(floorz(v)) for v in yy]; L = lambda x: np.c_[np.full(3, x), yy, zz]; T = lambda x: np.c_[np.full(3, x), yy, np.full(3, K)]
    O['pool'] = join([sheet(L(-X), L(X)), sheet(L(-X), T(-X)), sheet(L(X), T(X)), Q((-X, A, zz[0]), (X, A, zz[0]), (X, A, K), (-X, A, K)), Q((-X, B, zz[2]), (X, B, zz[2]), (X, B, K), (-X, B, K))] + [Q((s * X, y, zz[0]), (s * X, y, zz[0]), (s * X, y, zz[0]), (s * X, y, zz[0])) for s in () for y in ()])
    O['walls'] = join([wall_x(HX, 0, LY, DECK, SPR, [(DOORS - HW, DOORS + HW, CZ, CZ + TOP)]), wall_x(-HX, 0, LY, DECK, SPR, [(y - HW, y + HW, CZ, CZ + TOP) for y in HATCH]), wall_y(0, -HX, HX, DECK, SPR + RISE), wall_y(LY, -HX, HX, DECK, SPR + RISE, [(-1.7, 1.7, CZ, 7.32)])])
    a = np.linspace(0, np.pi, 25); arc = lambda y: np.c_[np.cos(a) * HX, np.full(25, y), SPR + np.sin(a) * RISE]; O['glass_roof'] = sheet(arc(0), arc(LY))
    rib = []
    for y in np.arange(0, LY + .1, RIB): i = lambda k, d: np.c_[np.cos(a) * HX * k, np.full(25, np.clip(y + d, 0, LY)), SPR + np.sin(a) * RISE * k]; rib += [sheet(i(.925, -.2), i(.925, .2)), sheet(i(.925, -.2), i(1, -.2)), sheet(i(.925, .2), i(1, .2))]
    O['roof_ribs'] = join(rib); bal = []; rail = []
    for k, z in enumerate(BAL):
        e = lambda d, h: np.c_[edge(Y) + d, Y, np.full(len(Y), z + h)]; w = lambda h: np.c_[np.full(len(Y), HX), Y, np.full(len(Y), z + h)]; one = [sheet(e(-.06, 0), w(0)), sheet(e(-.06, -.47), w(-.47)), sheet(e(-.06, -.47), e(-.06, .10))]; n = Y <= (94.1 if k == 0 else 999); r = [sheet(e(.03, 0)[n], e(.03, 1.13)[n]), sheet(e(.11, 0)[n], e(.11, 1.13)[n]), sheet(e(.03, 1.13)[n], e(.11, 1.13)[n])]
        for P, F in one: bal += [(P, F), (P * [-1, 1, 1], F)]
        for P, F in r: rail += [(P, F), (P * [-1, 1, 1], F)]
    O['balconies'] = join(bal); O['rails'] = join(rail); O['columns'] = join([cyl(s * COLX, y, DECK, SPR, .48, 10) for s in (-1, 1) for y in COLY])
    w = 6.4; O['stair'] = join([Q((-w, 86, DECK), (w, 86, DECK), (w, 94, 4.), (-w, 94, 4.)), *[Q((s * w, 86, DECK), (s * w, 94, 4.), (s * w, 94, DECK), (s * w, 94, DECK)) for s in (-1, 1)], *[sheet(np.array([[s * 6.2, 85.4, DECK + 1.3], [s * 6.2, 86, DECK + 1.1], [s * 6.2, 94, 5.1]]), np.array([[s * 6.2, 85.4, DECK], [s * 6.2, 86, DECK], [s * 6.2, 94, 4.]])) for s in (-1, 1)]])
    E = EDGE + .8; O['landing'] = join([flat(-E, E, 94, LY, 4.), flat(-E, E, 94, LY, 3.55), Q((-E, 94, 3.55), (E, 94, 3.55), (E, 94, 4.), (-E, 94, 4.)), Q((-E, 94.5, DECK), (E, 94.5, DECK), (E, 94.5, 3.55), (-E, 94.5, 3.55)), *[Q((s * 6.4, 94.1, 4.), (s * 15.8, 94.1, 4.), (s * 15.8, 94.1, 5.13), (s * 6.4, 94.1, 5.13)) for s in (-1, 1)]]); return O
def passages():
    z0, z1 = CZ, CZ + CH; hs = [(y - HW, y + HW, CZ, CZ + TOP) for y in HATCH]; hd = [(DOORS - HW, DOORS + HW, CZ, CZ + TOP)]; c = 46.5; hc = [(c - HW, c + HW, CZ, CZ + TOP)]; O = {}
    O['passage_starboard'] = join([flat(CX0, CX1, CY0, CY1, z0), flat(CX0, CX1, CY0, CY1, z1), wall_x(CX0, CY0, CY1, z0, z1, hd), wall_x(CX1, CY0, CY1, z0, z1, hc), wall_y(CY1, CX0, CX1, z0, z1)]); O['passage_port'] = join([flat(-CX1, -CX0, CY0, PY1, z0), flat(-CX1, -CX0, CY0, PY1, z1), wall_x(-CX0, CY0, PY1, z0, z1, hs), wall_x(-CX1, CY0, PY1, z0, z1), wall_y(PY1, -CX1, -CX0, z0, z1)])
    O['passage_across'] = join([flat(-CX1, CX1, XY0, XY1, z0), flat(-CX1, CX1, XY0, XY1, z1), wall_y(XY0, -CX1, CX1, z0, z1), wall_y(XY1, -CX0, CX0, z0, z1), wall_x(-CX1, XY0, XY1, z0, z1), wall_x(CX1, XY0, XY1, z0, z1)])
    jam = lambda x0, x1, y: [flat(x0, x1, y - HW, y + HW, CZ), flat(x0, x1, y - HW, y + HW, CZ + TOP), wall_y(y - HW, x0, x1, CZ, CZ + TOP), wall_y(y + HW, x0, x1, CZ, CZ + TOP)]; b = CAB; O['door_frames'] = join(jam(HX, CX0, DOORS) + sum((jam(-CX0, -HX, y) for y in HATCH), []) + jam(CX1, b['x0'], c))
    O['cabin'] = join([flat(b['x0'], b['x1'], b['y0'], b['y1'], b['z0']), flat(b['x0'], b['x1'], b['y0'], b['y1'], b['z1']), wall_x(b['x0'], b['y0'], b['y1'], b['z0'], b['z1'], hc), wall_x(b['x1'], b['y0'], b['y1'], b['z0'], b['z1']), wall_y(b['y0'], b['x0'], b['x1'], b['z0'], b['z1']), wall_y(b['y1'], b['x0'], b['x1'], b['z0'], b['z1']), box((b['x0'] + .9, b['y0'], b['z0']), (b['x1'] - .25, b['y0'] + 1., b['z0'] + .62)), box((b['x1'] - .62, 47.75, b['z0']), (b['x1'], b['y1'], b['z0'] + .74))]); return O
def moved(t, name, P): J = np.array(objs(t, name)).reshape(4, 4).T; g = P @ C3.T; g = g @ J[:3, :3].T + J[:3, 3]; return g @ C3
def props(S):
    """what stands on the deck at the start. each its own node, so that a game may let it slide"""
    O = {}; s = S.P
    for n, a, b in [(f'deck_bed_{k}', 'lounger', f'lounger{k}') for k in range(14)] + [('table', 'table', 'table0'), ('piano', 'piano', 'piano')]:
        o = S.get(a); p = s[o['v'][0]:sum(o['v'])]; lo, hi = p.min(0), p.max(0); q = np.array(objs(4., b)[:12])
        if abs(q).max() < 1e-6: continue
        P, F = box(lo + [0, 0, .012], [hi[0], hi[1], .42 if a == 'lounger' else hi[2] if a != 'piano' else 1.0]); O[n] = (moved(4., b, P), F)
    return O
def leaves():
    O = {}; P, F = box((-.44, -.08, .02), (.44, .03, 2.06)); O['door_starboard'] = (moved(125, 'door', P), F)
    for k in range(11): O[f'hatch_{k}'] = (moved(230, f'hatch{k}', P), F)
    for n, a, b in (('great_door_left', -1.7, 0), ('great_door_right', 0, 1.7)): O[n] = box((a, 103.92, 4.02), (b, 104.09, 7.3))
    return O
def dry():
    H = hall(); O = {'dry_' + k: v for k, v in H.items()}; x, a, b = 12., LY + .3, 122.; z0, z1 = 4., 8.; bars = np.linspace(-x, x, 9)
    O['lounge'] = join([flat(-x, x, LY, b + .2, z0), flat(-x, x, a, b, z1), wall_x(-x, a, b, z0, z1), wall_x(x, a, b, z0, z1), wall_y(a, -x, x, z0, z1, [(-1.7, 1.7, z0, 7.32)]), wall_y(b, -x, x, z0, z1, [(-1.5, 1.5, z0, z0 + 2.5)]), wall_x(-1.7, LY, a, z0, 7.32), wall_x(1.7, LY, a, z0, 7.32)] + [cyl(p, q, z0, z0 + .5, .42, 8) for p, q in ((-7.4, 109.5), (7.2, 110.2), (-7., 116.2), (7.5, 117.))])
    t = np.linspace(0, np.pi, 33); r = lambda k, z: np.c_[np.cos(t) * (13.4 + k), 122 + np.sin(t) * (14 + k), np.full(33, z)]; O['terrace'] = join([sheet(np.c_[np.cos(t) * 13.4, np.full(33, 122.), np.full(33, 3.96)], r(0, 3.96)), sheet(r(0, 3.9), r(0, 5.16)), sheet(r(.1, 3.9), r(.1, 5.16)), sheet(r(0, 5.16), r(.1, 5.16)), wall_y(122.05, -24, -12, -4, 11), wall_y(122.05, 12, 24, -4, 11)]); return O
def glb(parts, f):
    G = Gltf(f.stem); tri = 0
    for n, (P, F) in parts.items():
        P = np.round(np.asarray(P, float) @ C3.T, 3).astype(np.float32); u, i = np.unique(P, axis=0, return_inverse=True); F = i.reshape(-1)[F]; a = u[F]; F = F[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-6]; tri += len(F); G.j['meshes'].append(dict(name=n, primitives=[dict(attributes=dict(POSITION=G.acc(u, 'VEC3')), indices=G.acc(F.ravel().astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True))])); G.node(n + '-colonly', mesh=len(G.j['meshes']) - 1)
    G.tri = tri; G.write(f)
if __name__ == '__main__':
    class S0:
        def __init__(s): s.J, D = GEO(); s.P = D['P']
        get = Src.get
    s = S0(); glb({**hall(), **passages(), **leaves(), **props(s)}, DST / 'ship_collision.glb'); glb(dry(), DST / 'dry_ship_collision.glb')
