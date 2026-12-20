"""python game/collision.py    simple shapes for walking -> game/out/sixth_floor_collision.glb
ground: the zones of the street plan merged into as few rectangles as possible.  buildings, cars, trunks, posts: boxes over what stands between knee and head height, one mesh per kind, shared by its copies.
the stairs are smooth ramps, balustrades and panes are thin walls.  node names end in -colonly (Godot makes bodies of them by itself)"""
import json, struct, sys, numpy as np
from scipy.ndimage import binary_fill_holes
from export import *
import kitn, hall as H_, ground as gr
def rects(G, ok=lambda g: g >= 0, stepx=None):
    """grid of numbers -> maximal rectangles (i0, j0, i1, j1, value); stepx: rows that must not be joined with the one before"""
    done = np.zeros(G.shape, bool); o = []
    for i in range(G.shape[0]):
        j = 0
        while j < G.shape[1]:
            g = G[i, j]
            if done[i, j] or not ok(g): j += 1; continue
            e = j
            while e < G.shape[1] and G[i, e] == g and not done[i, e]: e += 1
            k = i + 1
            while k < G.shape[0] and not (stepx is not None and stepx[k]) and (G[k, j:e] == g).all() and not done[k, j:e].any(): k += 1
            done[i:k, j:e] = True; o.append((i, j, k, e, g)); j = e
    return o
def ground_shapes():
    """{name: list of quads} world coordinates.  water is its own shape, a metre under the surface"""
    _, C = gr.build(); out = {}; Z_ = gr.ZONE; names = gr.NAMES; wet = {names.index('water'), names.index('sea')}
    for cn, c in C.items():
        A, B, G = c.grid(); h = np.array([Z_[n][0] if Z_[n][0] is not None else -99. for n in names])[G]; W = np.isin(G, list(wet)); lev = np.where(h < -50, -1, np.round((h + 5) * 1000).astype(int)); lev[W] = 1
        # curved parts may only be joined along the bend's own axis
        am, bm = (A[1:] + A[:-1]) / 2, (B[1:] + B[:-1]) / 2; ring = cn == 'ring'; ca = np.zeros(len(am), bool); cb = np.zeros(len(bm), bool)
        if ring: r = (am + F) % SIDE; ca = r > 2 * F; cb = np.abs(bm) > F
        far = np.zeros(len(am), bool); far[:] = [ca[i] or (i and ca[i - 1]) for i in range(len(am))]
        parts = []; idx = np.flatnonzero(~cb); runs = [(idx[0], idx[-1] + 1)] + [(j, j + 1) for j in np.flatnonzero(cb)]
        for j0, j1 in runs: parts += [(i0, j0 + a, i1, j0 + b, g) for i0, a, i1, b, g in rects(lev[:, j0:j1], stepx=far)]
        for i0, j0, i1, j1, g in parts:
            if ring and ca[i0] and cb[j0]: continue                                  # the corners of the cube are their own shape
            z = g / 1000 - 5 if g != 1 else WATER - .95; q = [c.at(a, b, z) for a, b in ((A[i0], B[j0]), (A[i1], B[j0]), (A[i1], B[j1]), (A[i0], B[j1]))]; out.setdefault('water' if g == 1 else 'ground_' + cn, []).append(q)
        hh = np.where(W, WATER - .95, np.where(h < -50, -1.5, h))                                     # kerbs and quay walls
        for ax in (0, 1):
            n0, n1 = hh.shape; a = hh if ax == 0 else hh.T; U, V = (A, B) if ax == 0 else (B, A); cu, cv = (ca, cb) if ax == 0 else (cb, ca)
            for i in range(a.shape[0]):
                k = i + 1
                if k == a.shape[0]:
                    if ring and ax == 0: k = 0
                    else: continue
                d = a[i] - a[k]; j = 0
                while j < a.shape[1]:
                    if abs(d[j]) < .30: j += 1; continue                              # kerbs of a hand's width: no edge, the capsule rolls over them
                    e = j + 1
                    while e < a.shape[1] and a[i, e] == a[i, j] and a[k, e] == a[k, j] and not cv[e] and not cv[e - 1]: e += 1
                    lo, hi = sorted((a[i, j], a[k, j])); p, r = (U[i + 1], V[j]), (U[i + 1], V[e]); p, r = (p, r) if ax == 0 else (p[::-1], r[::-1]); q = [c.at(*p, lo), c.at(*r, lo), c.at(*r, hi), c.at(*p, hi)]; q = q if (d[j] > 0) == (ax == 0) else q[::-1]
                    if not (ring and ca[min(i, len(ca) - 1) if ax == 0 else j] and (cb[j] if ax == 0 else cb[i])): out.setdefault('ground_' + cn, []).append(q)
                    j = e
    o = gr.corners(); out['ground_corner'] = [list(p) for p in o.P]; w = WIN; y = H + 1.62; out['window_glass'] = [[np.array(p, float) for p in ((w['x0'], y, w['z0']), (w['x1'], y, w['z0']), (w['x1'], y, w['z1']), (w['x0'], y, w['z1']))]]; return out
def samples(p, skip, z0, z1, d):
    """points on everything of a part that lies between two heights"""
    o = []
    for q, m in zip(p.P, p.M):
        if kitn.MAT[m] in skip: continue
        q = np.asarray(q, float)
        if q[:, 2].min() > z1 or q[:, 2].max() < z0: continue
        a, b = np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3]), np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1]); u, v = (np.linspace(0, 1, int(min(400, np.ceil(l / 2 / d) + 1))) for l in (a, b)); u, v = (x.ravel()[:, None] for x in np.meshgrid(u, v)); P = (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v; P = P[(P[:, 2] >= z0) & (P[:, 2] <= z1)]; o.append(P)
    return np.concatenate(o) if o else np.zeros((0, 3))
def boxes(p, d=.25, z0=.35, z1=2.1, skip=('leaf',), top=None, base=0., fill=True, least=1):
    """part -> boxes [(lo, hi)]: footprint between knee and head on a grid, in rectangles"""
    P = samples(p, skip, z0, z1, d * .6)
    if not len(P): return []
    lo = np.floor(P[:, :2].min(0) / d) * d; ij = np.floor((P[:, :2] - lo) / d + 1e-6).astype(int); n = ij.max(0) + 1; g = np.zeros(n + 2, int); np.add.at(g, (ij[:, 0] + 1, ij[:, 1] + 1), 1); k = g >= least; k = binary_fill_holes(k) if fill else k; o = []
    for i0, j0, i1, j1, _ in rects(np.where(k, 1, -1)):
        a, b = lo + (np.array([i0, j0]) - 1) * d, lo + (np.array([i1, j1]) - 1) * d; s = (P[:, 0] >= a[0] - 1e-6) & (P[:, 0] <= b[0] + 1e-6) & (P[:, 1] >= a[1] - 1e-6) & (P[:, 1] <= b[1] + 1e-6); Q_ = P[s]
        if len(Q_): e = Q_[:, :2].min(0), Q_[:, :2].max(0); a = np.where(a == lo, np.maximum(a, e[0]), a) if i0 == 1 or j0 == 1 else a
        o.append(((a[0], a[1], base), (b[0], b[1], top if top is not None else (float(Q_[:, 2].max()) if len(Q_) else z1))))
    return o
def box(lo, hi, M=None):
    (x0, y0, z0), (x1, y1, z1) = lo, hi; c = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float); c = c if M is None else c @ M[:3, :3].T + M[:3, 3]; return [[c[i] for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
def thin(p, q, up, t=.05):
    """a wall without a thick side: both faces"""
    p, q, up = (np.asarray(x, float) for x in (p, q, up)); n = np.cross(q - p, up); n = n / np.linalg.norm(n) * t / 2; a = [p, q, q + up, p + up]; return [[x + n for x in a], [x - n for x in a][::-1], [p + up + n, q + up + n, q + up - n, p + up - n]]
POST = {'lamp': (.12, 7.), 'lamp_old': (.14, 4.), 'pole': (.14, 8.), 'bollard': (.12, .9), 'bin': None, 'bush': (), 'tree_a': (.24, 4.), 'tree_b': (.28, 5.), 'tree_c': (.18, 3.), 'poplar': (.22, 5.)}
BUILT = ('flats_a', 'flats_b', 'flats_c', 'flats_d', 'tower_a', 'tower_b', 'office_a', 'office_b', 'old_a', 'old_b', 'old_c', 'access', 'terraces', 'garages', 'house_a', 'house_b', 'house_c')
def asset(n):
    if n in POST and POST[n] is not None: return [] if not POST[n] else box((-POST[n][0],) * 2 + (0,), (POST[n][0], POST[n][0], POST[n][1]))[1:]
    p = layout.make(n, 0); tall = n in BUILT; hi = float(max(np.asarray(q)[:, 2].max() for q in p.P)); B = boxes(p, .5 if tall else .2, .5 if tall else .12, 2.1, top=hi - (.4 if n.startswith('house') else .05) if tall else None, fill=n not in ('swings',), least=2 if tall else 1); return [f for b in B for f in box(*b)[1:]]
def house_shapes():
    """ring coordinates"""
    x0, x1, y0, y1, fh = HOUSE['x0'], HOUSE['x1'], HOUSE['y0'], HOUSE['y1'], HOUSE['fh']; h, base = CORR['h'], .16; cx = CORR['x']; cols = [x0 + .25, 74.6, cx - 1.5, cx + 1.5, 85.4, x1 - .25]; q = []; top = base + HOUSE['floors'] * fh; p, _ = works.house()
    q += [f for f in box((x0, y0, 0), (x0 + .17, y1, top)) + box((x1 - .17, y0, 0), (x1, y1, top)) + box((x0, y0, top - .3), (x1, y1, top + .05))]
    for f in range(HOUSE['floors']):
        z = base + f * fh; q += box((x0, y0, z - (.5 if f else .16)), (x1, y1, z))
        for i, (a, c) in enumerate(zip(cols, cols[1:])):
            yb = y1 - (17. if i == 2 else [5.2, 4.4, 0, 5.6, 4.6][i] + (f % 2) * .8); q += box((a - .08, y0, z), (a + .08, y1, z + h)); q += box((a, yb - .2, z), (c, yb, z + h))
        P = Part(); [getattr(P, k).append(getattr(p, k)[i]) for i in range(len(p.P)) if kitn.MAT[p.M[i]] not in ('carpet', 'wallpaper', 'ctile', 'drywall', 'concrete', 'render', 'roof', 'lens', 'glass') and z - .01 < np.asarray(p.P[i])[:, 2].min() < z + 1. and np.asarray(p.P[i])[:, 1].max() < y1 - .1 and np.ptp(np.asarray(p.P[i])[:, 1]) < 4 for k in 'PUCMS']
        q += [g for b in boxes(P, .2, z + .12, z + 1.2, skip=('leaf',), base=z) for g in box(*b)[1:] if b[1][0] - b[0][0] > .15]
    q.append([np.array(v, float) for v in ((cx - 1.42, y1, base), (cx + 1.42, y1, base), (cx + 1.42, y1 + 1.1, .15), (cx - 1.42, y1 + 1.1, .15))]); return q
RAILS = []
def watch(b, p, q, h=.95, gap=1.5, up=kitn.Z): RAILS.append((np.array(p, float), np.array(q, float), np.array(up, float) * h))
def hall_shapes():
    """own coordinates.  one third, then turned twice"""
    keep = H_.rail; H_.rail = watch; RAILS.clear(); t = H_.third(); H_.rail = keep; q = []; L, Q_, G, S0, S2, ST = H_.L, H_.Q, H_.G, H_.S0, H_.S2, H_.ST; furn = Part()
    for p, m, *r in zip(t.P, t.M, t.U, t.C, t.S):
        n = kitn.MAT[m]; a = np.asarray(p, float); e = np.ptp(a, axis=0); c = a.mean(0); area = np.linalg.norm(np.cross(a[1] - a[0], a[2] - a[0]))
        stair = S0 - .02 <= a[:, 1].min() and a[:, 1].max() <= S2 + .02 and Q_ - .7 < a[:, 2].min() and a[:, 2].max() < G + .3 and a[:, 0].min() > Q_ - .7 and a[:, 0].max() < G + .1
        if n in ('carpet', 'plaster', 'ctile', 'wood') and area > .15 or n == 'terrazzo' and area > 3: q.append(list(a))
        elif not stair and n in ('velour', 'walnut', 'shade', 'terrazzo', 'plain') and area < 3: [getattr(furn, k).append(v) for k, v in zip('PMUCS', (p, m, *r))]
    for z, test in ((Q_, lambda a: a[0] > G and a[1] > G), (G, lambda a: a[0] < Q_ or a[1] < Q_), (H_.BR[2], lambda a: H_.BR[0] < a[1] < H_.BR[1])):
        P = Part(); [getattr(P, k).append(getattr(furn, k)[i]) for i in range(len(furn.P)) if test(np.asarray(furn.P[i]).mean(0)) and z - .02 <= np.asarray(furn.P[i])[:, 2].min() < z + 1.2 for k in 'PUCMS']; q += [f for b in boxes(P, .2, z + .12, z + 1.2, base=z) for f in box(*b)[1:] if min(b[0][0], b[0][1]) > .25 or b[1][2] - z < 1.1]
    for p, r, up in RAILS: q += thin(p, r, up)
    e = ST; q.append([np.array(v, float) for v in ((G + e, S0, Q_), (G + e, S2, Q_), (Q_, S2, G + e), (Q_, S0, G + e))]); d = .65; q.append([np.array(v, float) for v in ((G, S0, Q_ - d), (G, S2, Q_ - d), (Q_, S2, G - d), (Q_, S0, G - d))][::-1])
    for y, s in ((S0, 1), (S2, -1)): w = [np.array(v, float) for v in ((G + e, y, Q_), (Q_, y, G + e), (Q_, y, G - d), (G, y, Q_ - d))]; q.append(w if s > 0 else w[::-1])
    for x0, y0, x1, y1 in [(8., 18. + i * 3.5, 28., 21. + i * 3.5) for i in range(3)]: z = L + .3; q.append([np.array(v, float) for v in ((x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z))])
    o = []; M = np.eye(4)
    for k in range(3): o += [[v @ M[:3, :3].T for v in f] for f in q]; M = H_.CYC @ M
    D, E = H_.DOOR, H_.LIFTDOOR; return [f for f in o if not any(min(v[1] for v in f) > L - .3 and x0 < np.mean([v[0] for v in f]) < x1 and z0 < np.mean([v[2] for v in f]) < z1 for x0, z0, x1, z1 in (D, E))]
def holes(q):
    """the plane y = 30 of the hall has the street door and the lift door cut out of it"""
    L = H_.L; keep = [f for f in q if not all(abs(v[1] - L) < .02 for v in f)]; B = Part(); win = [(18. + i * 3.5, 8., 21. + i * 3.5, 28.) for i in range(3)]; H_.sheet(B, (0, L, 0), kitn.X, kitn.Z, L, L, 'ctile', holes=win + [H_.DOOR, H_.LIFTDOOR], step=30.); return keep + [list(p) for p in B.P]
def glb(parts, inst):
    """parts {node: quads in world z up}; inst {asset: (quads, rows)}"""
    G = Gltf(False); G.j['asset']['generator'] = 'The Sixth Floor, collision'; tri = 0; mesh = {}
    def add(name, Q):
        nonlocal tri
        P = np.concatenate([np.asarray(f, float)[[0, 1, 2, 0, 2, 3]] if len(f) == 4 else np.asarray(f, float) for f in Q]) @ C3.T; a = P.reshape(-1, 3, 3); k = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-7; P = np.round(a[k].reshape(-1, 3), 4).astype(np.float32); u, i = np.unique(P, axis=0, return_inverse=True); i = i.reshape(-1)
        G.j['meshes'].append(dict(name=name, primitives=[dict(attributes=dict(POSITION=G.acc(u, 'VEC3')), indices=G.acc(i.astype(np.uint16 if len(u) < 65536 else np.uint32), 'SCALAR', idx=True))])); return len(G.j['meshes']) - 1, len(i) // 3
    for n, Q in parts.items(): m, k = add(n, Q); tri += k; G.node(n + '-colonly', mesh=m)
    for n, (Q, rows) in inst.items():
        if not Q: continue
        m, k = add(n, Q); tri += k * len(rows)
        for i, r in enumerate(rows): M = np.eye(4); M[:3] = r[:12].reshape(3, 4); G.node(f'{n}_{i + 1:03d}-colonly', mesh=m, **trs(M))
    z = G.write(OUT / 'sixth_floor_collision.glb'); print('collision', round(z / 1e6, 2), 'MB', len(G.j['nodes']), 'nodes', tri, 'triangles'); return tri
if __name__ == '__main__':
    W = ground_shapes(); flat = lambda Q, f: [[f(*v) for v in q] for q in Q]; R_ = lambda x, y, z: ring_xyz(x, y, z)[0]; W['house'] = flat(house_shapes(), R_); Mh = works.hall_world(Part())[1]
    W['hall'] = [[v @ Mh[:3, :3].T + Mh[:3, 3] for v in f] for f in holes(hall_shapes())]; s = H_.build()[1]; W['hall_shell'] = [[np.asarray(v) @ Mh[:3, :3].T + Mh[:3, 3] for v in f] for f in s.P if np.linalg.norm(np.cross(np.asarray(f[1]) - f[0], np.asarray(f[2]) - f[0])) > .2]
    W['window_frame'] = [list(p) for p, m in zip(works.giant_window().P, works.giant_window().M) if kitn.MAT[m] == 'plain']
    x, y = LIFT['x'], TOWER['y']; t = box((x - 4.2, y - 4.2, -H + .1), (x + 4.2, y + 3.2, -H + .6)) + box((x - 4.2, y - 4.2, H - .6), (x + 4.2, y + 3.2, H - .1))
    for a in (-3, 3):
        for b in (-3, 3): t += box((x + a - .2, y + b - .2, -H), (x + a + .2, y + b + .2, H))
    t += box((x + 3., y + .6 - 1.9, LIFT['z'] - 1.9), (H - 24.5, y + .6 + 1.9, LIFT['z'] + 1.9)); W['lift_tower'] = t
    keep = works.rail if hasattr(works, 'rail') else None; RAILS.clear(); works.rail = watch; j = works.jetty(); works.rail = keep; W['landing'] = flat([list(p) for p, m in zip(j.P, j.M) if kitn.MAT[m] in ('concrete', 'wood')] + [f for p, r, up in RAILS for f in thin(p, r, up)], R_)
    I = layout.build(); A = {n: (asset(n), a) for n, a in I.items()}; print({n: len(q[0]) for n, q in A.items()}); print({n: len(q) for n, q in W.items()}); glb(W, A)
