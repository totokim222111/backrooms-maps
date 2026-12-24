"""prep.py: python prep.py part <name> ... builds single meshes (data/parts), python prep.py join puts the scene together (data/scene.npz)"""
import numpy as np, sys, time, os
from dim import NA, NB, RA, frames, stand
BAKED = ['valley0', 'valley1', 'valley2', 'terr0', 'terr1', 'pool0', 'pool1', 'pool2', 'drum', 'room']; LOOSE = ['bskin', 'cskin'] + [f'tree{i}' for i in range(4)] + [f'bush{i}' for i in range(3)] + ['lawn0', 'lawn1'] + ['cable', 'ball', 'drop', 'bead', 'chair', 'desk', 'crt', 'phone', 'handset', 'paper0', 'paper1', 'paper2', 'mug', 'clock', 'hand_h', 'hand_m', 'hand_s', 'sprinkler', 'torch', 'redcar', 'person'] + [f'walk{i}' for i in range(8)]
SHELL = dict(valley=0, terr=0, pool=1, drum=2, room=3, probe=0)
def build(n):
    import suburb, plants, pool, level0
    if n.startswith('valley'): return suburb.valley(int(n[6:]), n == 'valley0')
    if n.startswith('terr'): return suburb.terraces(int(n[4:]))
    if n.startswith('pool'): return pool.cell(int(n[4:])), [], []
    if n == 'drum': return level0.drum(), [], []
    if n == 'bskin': return pool.skin(), [], []
    if n == 'cskin': return level0.skin(), [], []
    if n[:-1] not in ('tree', 'bush', 'lawn'): import things; return things.mesh(n), [], []
    k = int(n[4:]); return (plants.tree(k + 1, *[(9., 3.3, .19), (10.5, 3.7, .22), (7.4, 2.9, .15), (11., 2.6, .18)][k], tall=k == 3) if n.startswith('tree') else plants.bush(k + 2, box=k == 2) if n.startswith('bush') else plants.lawn(k + 1)), [], []
def part(n):
    import rt; t = time.time(); M, P, L = build(n); d = M.done(); nd, tr, ix, v = rt.pack(d); a = np.array([(p[0], *np.asarray(p[1]).ravel(), *p[2]) for p in P], object); lm = np.array([(*p, w, *((0, 0, 0) if q is None else q), c) for p, w, q, c in L], 'f4').reshape(-1, 8); np.savez(f'data/parts/{n}.npz', nd=nd, tr=tr, ix=ix, v=v, p=d['v'], n=d['n'], plants=a, lamps=lm); print(n, len(tr), len(v), len(nd), round(time.time() - t, 1), 's', flush=True)
def rz(a): c, s = np.cos(a), np.sin(a); M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M
def lens(d):
    """every plate of a strip light as a lamp: place, power, way it faces"""
    from mats import NAMES, TEX, EMK; id_ = [NAMES.index('lens'), NAMES.index('roomlens')]; ix, tr = d['ix'], d['tr']; k = np.isin(ix[:, 3], id_); a, e1, e2 = tr[k, :3], tr[k, 4:7], tr[k, 8:11]; n = np.cross(e1, e2); ar = np.linalg.norm(n, axis=1) / 2; c = a + (e1 + e2) / 3; key = np.round(np.c_[c, n / (2 * ar[:, None])] / .5).astype(int); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); A = np.bincount(inv, ar); C = np.stack([np.bincount(inv, ar * c[:, i]) for i in range(3)], 1) / A[:, None]; T = np.load('tex/color.npy', mmap_mode='r')[TEX.index('lens'), ::4, ::4, :3] / 255.; L = EMK['lens'] * 2 * (T ** 2.2).mean(); print('strip lights', len(A), 'area', round(A.sum(), 1), 'light', round(L, 2)); return np.c_[C, A * L / np.pi, n[f] / (2 * ar[f][:, None]), np.full(len(A), 3.)].astype('f4')
def plamps(d):
    """small lamps of a pool cell and of the cells beside it: place, power, way they face"""
    from mats import NAMES; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; ix, p = d['ix'], d['p']; k = ix[:, 3] == NAMES.index('poollamp'); q = p[ix[k][:, :3]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a = np.linalg.norm(n, axis=1) / 2; c = q.mean(1); e = cKDTree(c).query_pairs(.3, output_type='ndarray'); m, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(c), len(c))), False)
    A = np.bincount(l, a, m); C = np.stack([np.bincount(l, a * c[:, i], m) for i in range(3)], 1) / A[:, None]; W = np.stack([np.bincount(l, n[:, i], m) for i in range(3)], 1); W /= np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-9); o = np.c_[C + W * .10, np.clip(A / .12, .4, 1.3) * .8 * np.where((np.hypot(C[:, 0], C[:, 1]) < 8) & (np.abs(C[:, 2]) > 50), .06, 1.), W, np.full(m, -.25)]; print('pool lamps', m, np.round(np.percentile(A, [5, 50, 95]), 3))
    def turn(f): R = rz(f)[:3, :3]; return np.c_[o[:, :3] @ R.T, o[:, 3], o[:, 4:7] @ R.T, o[:, 7]]
    f = 2 * np.pi / NB; return np.concatenate([o, turn(f), turn(-f)]).astype('f4')
def clear(M, n):
    """nothing grows where I leap down, none over the way of the camera"""
    p = M[:3, 3]; r = np.hypot(p[0], p[1]); x = np.arctan2(p[1], p[0]); d = (x + .2618) * r; return not (p[2] > 30 and abs(d) < (5.2 if n.startswith('tree') else 2.5)) and not (n.startswith('tree') and abs(x * r - 14.) < 8.5 and abs(p[2]) < 9.)
def join():
    import rt; names = [n for n in BAKED + LOOSE if os.path.exists(f'data/parts/{n}.npz')]; D = {n: np.load(f'data/parts/{n}.npz', allow_pickle=True) for n in names}; N, T, I, V, blas, off = [], [], [], [], {}, {}; no = to = vo = nl = 0; pts = []
    for n in names:
        d = D[n]; nd, tr, ix, v = d['nd'], d['tr'], d['ix'].copy(), d['v']; ix[:, :3] += vo; blas[n] = (no, d['p'].min(0), d['p'].max(0)); N.append(rt.shift(nd, to, no)); T.append(tr); I.append(ix); V.append(v)
        if n in BAKED: off[n] = (nl - vo, nl, len(v)); nl += len(v); pts.append(np.concatenate([d['p'], np.zeros((len(v), 1)), d['n'], np.zeros((len(v), 1))], 1).astype('f4'))
        no += len(nd); to += len(tr); vo += len(v)
    S = [[], [], [], []]; lamps = []; g = np.random.default_rng(1)
    for i in range(NA):
        W = rz(2 * np.pi * i / NA)
        for n in ('valley0' if i == 0 else f'valley{1 + i % 2}', f'terr{i % 2}'):
            if n not in D: continue
            S[0].append((n, W, 0, 1., (1, 1, 1), off[n][0])); lm = D[n]['lamps'].copy(); lm[:, :3] = lm[:, :3] @ W[:3, :3].T; lm[:, 4:7] = lm[:, 4:7] @ W[:3, :3].T; lamps.append(np.c_[lm, np.full(len(lm), i)])
            for q in D[n]['plants']:
                if q[0] in D and clear(W @ np.array(q[1:17], float).reshape(4, 4), q[0]): S[0].append((q[0], W @ np.array(q[1:17], float).reshape(4, 4), 0, 1., tuple(g.uniform(.8, 1.2) * np.array((g.uniform(.9, 1.25), 1., g.uniform(.8, 1.1)))), None))
    if 'lawn0' in D:
        import lawnmap; from mats import NAMES; LW = [NAMES.index('lawn')]
        for i, n in ((0, 'valley0'), (NA - 1, f'valley{1 + (NA - 1) % 2}')):
            for x, z, h in lawnmap.patches(D[n], LW)[0]:
                x_ = x + (0 if i == 0 else -2 * np.pi * RA / NA)
                if (abs(x_ + 52.36) < 24 and z > 0) or (abs(z) < 21 and -66 < x_ < 46): S[0].append((f'lawn{g.integers(2)}', stand(x_ / RA, z, RA - h, np.pi / 2 * g.integers(4)), 2, 1., tuple(np.ones(3) * g.uniform(.85, 1.1) * np.array((g.uniform(.92, 1.15), 1., 1.))), None))
    PR = []; pv = nl                                                          # two light probes for everything that grows: above it, and near the ground looking down
    for j, it in enumerate(S[0]):
        if it[5] is None and it[0][:4] in ('tree', 'bush', 'lawn'):
            M_ = np.asarray(it[1]); k_ = np.linalg.norm(M_[:3, 0]); u = M_[:3, 2] / k_; top = blas[it[0]][2][2] + .25 / k_; a_ = (M_ @ np.r_[0, 0, top, 1.])[:3]; b_ = (M_ @ np.r_[.6, .3, (1.4 if it[0][0] == 't' else top), 1.])[:3]; S[0][j] = it + (pv + len(PR) + 1,); PR += [np.r_[a_, 0, u, 0], np.r_[b_, 0, -u, 0]]
    if PR: off['probe'] = (0, pv, len(PR)); nl += len(PR); pts.append(np.array(PR, 'f4'))
    for i in range(NB):
        n = 'pool0' if i == 0 else f'pool{1 + i % 2}'
        if n in D: S[1].append((n, rz(2 * np.pi * i / NB), 0, 1., (1, 1, 1), off[n][0]))
    for n, s in (('bskin', 1), ('cskin', 2)): S[s].append((n, np.eye(4), 0, 1., (1, 1, 1), None)) if n in D else None
    if 'drum' in D: S[2].append(('drum', np.eye(4), 0, 1., (1, 1, 1), off['drum'][0]))
    if 'room' in D: S[3].append(('room', np.eye(4), 0, 1., (1, 1, 1), off['room'][0]))
    sn, si, sr = rt.packl(S, blas); tri0 = {}; a_ = 0
    for n, t_ in zip(names, T): tri0[n] = a_; a_ += len(t_)
    np.savez('data/scene.npz', tri0=np.array(tri0, object), nshell=np.array([len(q) for q in S]), nodes=np.concatenate(N), tris=np.concatenate(T), ix=np.concatenate(I), v=np.concatenate(V), sn=sn, si=si, sroot=np.array(sr), blas=np.array(blas, object), nl=nl, off=np.array(off, object)); np.savez('data/bake.npz', pts=np.concatenate(pts), lamps=np.concatenate(lamps), lens_drum=lens(D['drum']), lens_room=lens(D['room']) * np.array((1, 1, 1, .50, 1, 1, 1, 1), 'f4'), **{f'lens_{n}': plamps(D[n]) for n in ('pool0', 'pool1', 'pool2')}); print('tris', to, 'verts', vo, 'nodes', no, 'things', list(map(len, S)), 'baked', nl, 'lamps', sum(map(len, lamps)))
if __name__ == '__main__': [part(n) for n in sys.argv[2:]] if sys.argv[1] == 'part' else join()
