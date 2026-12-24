"""export.py [steps]: the three shells for games, glTF 2.0, Y up, metres -> game/out
Every shell has its own frame: it turns about its Y axis, the ground is the inside of a drum round that axis. COLOR_0 tint, _LIGHT light of the ball in the middle (Level 0: of the ceiling lamps), _GLOW lamps and windows; both: value * value * scale (scene.json)"""
import json, time; from base import *; from dim import *; import cv2
def textures():
    c, n, a = (np.load(f'tex/{q}.npy', mmap_mode='r') for q in ('color', 'normal', 'asset')); use = used()[0]; [f.unlink() for f in (OUT / 'textures').iterdir()]
    for k in use:
        q = MT[k]
        for i, src, suf, ql in ((q['tex'], c, '', 83), (q['nrm'], n, '_normal', 82)):
            f = OUT / f'textures/{TEX[i]}{suf}.jpg'
            if i >= 0 and TEX[i] != 'plain' and not f.exists(): cv2.imwrite(str(f), src[i][::-1, :, 2::-1], [cv2.IMWRITE_JPEG_QUALITY, ql])
        if q['asset'] >= 0: cv2.imwrite(str(OUT / f"textures/{ASSET[q['asset']]}.jpg"), a[q['asset']][::-1, :, 2::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('textures', round(sum(f.stat().st_size for f in (OUT / 'textures').iterdir()) / 1e6, 1), 'MB', len(list((OUT / 'textures').iterdir())))
def baked(n, name, f):
    d = real(part(n)); w = np.zeros(len(d['v']), bool); w[d['i'][d['m'] == NAMES.index('tilew')].ravel()] = True; d['v'] = headroom(d['v'], w) if n == 'pool0' else d['v']; a, b = groups(n); t, u = LMAX[shell(n)]; g = File(); g.put(name, d, enc(a, t), enc(b, u)); g.done(f)
def rebuilt(n, name, f, mode):
    with light_kit(mode) as S: d = real((S.terraces(int(n[4:])) if n[0] == 't' else S.valley(int(n[6:]), n == 'valley0'))[0].done())
    a, b, e = near(d, n); t, u = LMAX['town']; print(n, mode, 'light found within', np.round(np.percentile(e, [50, 95, 99.9]), 3), 'm'); g = File(); g.put(name, d, enc(a, t), enc(b, u)); g.done(f)
def town(): [baked(f'valley{k}', f'town_cell_{k}', f'town_cell_{k}.glb') for k in range(3)]
def terraces(): [rebuilt(f'terr{k}', f'terraces_{k}', f'terraces_{k}.glb', 'near') for k in range(2)]
def far():
    g = File()
    for n in ('valley0', 'valley1', 'valley2', 'terr0', 'terr1'):
        with light_kit('far') as S: d = real((S.terraces(int(n[4:])) if n[0] == 't' else S.valley(int(n[6:]), n == 'valley0'))[0].done())
        a, b, e = near(d, n); g.put(('terraces_' + n[4:] if n[0] == 't' else 'town_cell_' + n[6:]), d, enc(a, LMAX['town'][0]), enc(b, LMAX['town'][1]))
    g.done('town_far.glb')
def pools(): [baked(f'pool{k}', f'pool_cell_{k}', f'pool_cell_{k}.glb') for k in range(3)]
def level0(): baked('drum', 'drum', 'level0_drum.glb')
def balls():
    """what one sees of a shell from the outside: office ceiling round the pool, glass bricks round Level 0"""
    from pool import grid, WIN; M = Mesh(); g = np.random.default_rng(9); n = 40; ph = WIN['x'] / RB
    def hidden(q): m = q.mean(0); f = np.arctan2(m[1], m[0]) - ph; return m[0] > 0 and abs(f * RB) < WIN['b'] + .6 and abs(m[2] - WIN['y']) < WIN['b'] + .6
    def f(P, a, sg):
        for i in range(n):
            for j in range(n):
                q = np.array([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]); mid_ = a == 2 and i in (n // 2 - 1, n // 2) and j in (n // 2 - 1, n // 2); c = np.ones(3) * g.uniform(.93, 1.04); S = lambda u, v, k=0.: ((q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v) * (1 + k / RB_OUT)
                if a == 0 and hidden(q): continue
                for u, v, w in (((0, 0, .5), (.5, 0, .5), (0, .5, .5), (.5, .5, .5)) if mid_ else ((0, 0, 1.),)):
                    if mid_ and np.linalg.norm(S(u + .25, v + .25)[:2]) < 1.3: continue
                    p = [S(u, v), S(u + w, v), S(u + w, v + w), S(u, v + w)]; M.raw(p, unit(p), [((u + x) * 2.4, (v + y) * 2.4) for x, y in ((0, 0), (w, 0), (w, w), (0, w))], [[0, 1, 2], [0, 2, 3]], 'skytile', c)
                if not mid_ and (i + j) % 2 == 0 and g.random() > .04: p = [S(*q_, .05) for q_ in ((.252, .502), (.748, .502), (.748, .748), (.252, .748))]; M.raw(p, unit(p), [(0, 0), (1.2, 0), (1.2, .6), (0, .6)], [[0, 1, 2], [0, 2, 3]], 'skylens', np.ones(3) * g.uniform(.85, 1.1))
    grid(RB_OUT, n, f)
    for s in (-1, 1): M.tube([(np.cos(q) * 9.5, np.sin(q) * 9.5, s * 59.42) for q in np.linspace(0, 2 * np.pi, 49)[:-1]], .07, 'steel', 6, closed=True); C = Mesh(); C.disc((0, 0, 0), 3.2, 'tilew', 32, up=1, r0=1.6); M.add(C, mat(p=(0, 0, 59.55)) if s > 0 else mat(np.diag([1, -1, -1.]), (0, 0, -59.55)))
    F = File(); F.put('ball_of_ceiling_tiles', real(M.done())); F.done('ball_ceiling.glb'); B = Mesh(); g = np.random.default_rng(4); n = 56
    def f2(P, a, sg):
        for i in range(n):
            for j in range(n):
                q = np.array([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]); m = q.mean(0); N = unit(q)
                if a == 2 and np.linalg.norm(m[:2]) < 1.84: continue
                p = (m + (q - m) * .90) * (1 + .035 / RC_OUT); c = np.ones(3) * g.uniform(.72, 1.12) * np.array((g.uniform(.94, 1.), 1., g.uniform(.97, 1.03))); I = [[0, 1, 2], [0, 2, 3]]; B.raw(p, N, [(0, 0), (1, 0), (1, 1), (0, 1)], I, 'gbrick', c); B.raw(q, N, 0, I, 'gmortar')
    grid(RC_OUT, n, f2)
    for s in (-1, 1): C = Mesh(); C.lathe([(1.36, .10), (1.36, .16), (2.2, .10), (2.25, -.12)][::-1], 'chrome', 72); B.add(C, mat(p=(0, 0, 17.95)) if s > 0 else mat(np.diag([1, -1, -1.]), (0, 0, -17.95)))
    F = File(); F.put('ball_of_glass_bricks', real(B.done())); F.done('ball_glass_bricks.glb')
def room():
    """the yellow room. Its lamps are baked; daylight from the ball overhead is laid on by hand, because the room moves"""
    d = real(part('room')); a, b = groups('room'); a, b = b + a, a * 0; L = part_light(); up = .5 + .5 * d['n'][:, 2]; p = d['v']; out = np.maximum.reduce([np.abs(p[:, 0]) - 3.0, np.abs(p[:, 1]) - 2.4, p[:, 2] - 2.76, .098 - p[:, 2]]) > -.004; s = np.where(out, .06 + .30 * up ** 2, .035 * np.clip((1.5 - p[:, 0]) / 4.5, 0, 1)); g = File(); g.put('yellow_room', d, enc(np.outer(s, (1., .95, .86)), 1.), enc(L * 2.1, 4.)); g.done('yellow_room.glb')
def part_light(): L = un9(np.load('data/lit_room.npy').reshape(-1, 4)); return L.sum(1) * 1.
def globe():
    M = Mesh(); a0 = np.arcsin(HA / K / RG); th = np.linspace(a0, np.pi - a0, 41); ph = np.linspace(-np.pi, np.pi, 65); T, F_ = np.meshgrid(th, ph, indexing='ij'); N = np.stack([np.sin(T) * np.cos(F_), np.sin(T) * np.sin(F_), np.cos(T)], -1).reshape(-1, 3); U = np.stack([F_ / (2 * np.pi) + .5, 1 - T / np.pi], -1).reshape(-1, 2); q = (np.arange(40)[:, None] * 65 + np.arange(64)).ravel(); I = np.concatenate([np.stack([q, q + 65, q + 66], 1), np.stack([q, q + 66, q + 1], 1)]); M.raw(N * RG, N, U, I, 'globe')
    for s in (-1, 1): r = HA / K; M.tube([(np.cos(q) * r, np.sin(q) * r, s * RG * np.cos(a0)) for q in np.linspace(0, 2 * np.pi, 65)[:-1]], .0016, 'brass', 6, closed=True)
    return M
def props():
    import things as Th; g = File()
    for n, w in dict(redcar=9e9, desk=900, chair=1200, crt=700, phone=1400, handset=400, paper0=9e9, paper1=9e9, paper2=9e9, mug=300, clock=9e9, hand_h=9e9, hand_m=9e9, hand_s=9e9, sprinkler=9e9, ball=900, cable=9e9, torch=9e9).items(): g.put(n, simpler(real(part(n)), int(w)))
    g.put('globe', real(globe().done())); g.put('visitor', simpler(real(part('person')), 9000)); [g.put(f'visitor_step_{k}', simpler(real(part(f'walk{k}')), 2600)) for k in range(8)]; g.done('props.glb')
LOD = [(7000, .19, 2), (2600, .34, 1), (520, .74, 1)]; TREE = [(9., 3.3, .19), (10.5, 3.7, .22), (7.4, 2.9, .15), (11., 2.6, .18)]
def plants():
    """trees and bushes, three versions each, with far fewer and larger leaves than in the film -> plants.glb, and where they stand with their light -> plants.json"""
    import plants as Pl; leaves0 = Pl.leaves; g = File()
    def one(M, P, D, size, g_, m='leaf', bright=1.):
        o = Mesh(); leaves0(o, P, D, size, g_, m, bright); V, N, C = (o.v[0].reshape(-1, 4, 3), o.n[0].reshape(-1, 4, 3), o.c[0].reshape(-1, 4, 3)); n = len(V); M.raw(V[:, [1, 2, 3]].reshape(-1, 3), N[:, :3].reshape(-1, 3), 0, np.arange(n * 3).reshape(-1, 3), m, np.repeat(C[:, 0], 3, 0)); s = M.c[-1]; return M
    for l, (nl, sz, two) in enumerate(LOD):
        Pl.leaves = leaves0 if two == 2 else one
        for k, (h, cr, tr) in enumerate(TREE):
            class Tr(Mesh):                                                                              # the crown gets darker inside: plants.tree() expects four corners for each leaf
                pass
            if two == 1: M = tree1(Pl, k, h, cr, tr, nl, sz, one, l)
            else: M = Pl.tree(k + 1, h, cr, tr, nleaf=nl, size=sz, tall=k == 3, detail=False)
            g.put(f'tree_{k}_lod{l}', real(M.done()))
        for k in range(3): g.put(f'bush_{k}_lod{l}', real(Pl.bush(k + 2, n=(2200, 700, 130)[l], size=(.085, .15, .34)[l], box=k == 2).done()))
    Pl.leaves = leaves0; g.done('plants.glb'); places()
def tree1(Pl, k, h, cr, tr, nl, sz, one, l):
    def four(M, P, D, size, g_, m='leaf', bright=1.): Pl_ = LEAF(M, P, D, size, g_, m, bright); return Pl_
    Pl.leaves = LEAF; M = Pl.tree(k + 1, h, cr, tr, nleaf=nl, size=sz, tall=k == 3, detail=False); Pl.leaves = one; V, N, C = (M.v[-1].reshape(-1, 4, 3), M.n[-1].reshape(-1, 4, 3), M.c[-1].reshape(-1, 4, 3)); M.k -= V.shape[0] * 4; [getattr(M, a).pop() for a in 'vnucimf']; n = len(V); O = Mesh()
    if l == 2:                                                                                         # far away only the trunk is left
        O.lathe([(tr * 1.7, -.1), (tr, h * .5)], 'bark', 4)
    else: O = M
    return O.raw(V[:, [1, 2, 3]].reshape(-1, 3), N[:, :3].reshape(-1, 3), 0, np.arange(n * 3).reshape(-1, 3), 'leaf', C[:, [1, 2, 3]].reshape(-1, 3))
import plants as _P; LEAF = _P.leaves
def rz(a): c, s = np.cos(a), np.sin(a); M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M
def clear(M, n):
    """nothing grows where one leaps down, nor over the lift"""
    p = M[:3, 3]; r = np.hypot(p[0], p[1]); x = np.arctan2(p[1], p[0]); d = (x + .2618) * r; return not (p[2] > 30 and abs(d) < (5.2 if n.startswith('tree') else 2.5)) and not (n.startswith('tree') and abs(x * r - 14.) < 8.5 and abs(p[2]) < 9.)
def places():
    from scipy.spatial.transform import Rotation as Ro; g = np.random.default_rng(1); L = un9(np.load('data/lit_probe.npy').reshape(-1, 4)); s = GRP['town']; A, B = L[:, 0] * s[0] + L[:, 3] * s[3], L[:, 1] * s[1] + L[:, 2] * s[2]; T = {}; k = 0
    for i in range(NA):
        W = rz(2 * np.pi * i / NA)
        for n in ('valley0' if i == 0 else f'valley{1 + i % 2}', f'terr{i % 2}'):
            for q in np.load(f'data/parts/{n}.npz', allow_pickle=True)['plants']:
                M = W @ np.array(q[1:17], float).reshape(4, 4)
                if not clear(M, q[0]): continue
                tint = g.uniform(.8, 1.2) * np.array((g.uniform(.9, 1.25), 1., g.uniform(.8, 1.1)))
                if np.linalg.det(M[:3, :3]) < 0: M = M @ np.diag([1., -1, 1, 1])
                G = C4 @ M @ C4.T; sc = np.linalg.norm(G[:3, 0]); name = q[0][:4] + '_' + q[0][4:]; T.setdefault(name, []).append([round(float(v), 4) for v in (*G[:3, 3], *Ro.from_matrix(G[:3, :3] / sc).as_quat(), sc)] + [round(float(v), 3) for v in (*tint, *A[k], *A[k + 1], *B[k], *B[k + 1])]); k += 2
    print('plants', k // 2, {a: len(b) for a, b in T.items()}, 'probes', len(L) // 2); json.dump(dict(frame='town', columns='x y z, quaternion x y z w, scale, tint r g b, light above r g b, light below r g b, lamps above r g b, lamps below r g b'.split(', '), plants=T), open(OUT / 'plants.json', 'w'), separators=(',', ':'))
if __name__ == '__main__':
    gain('x')
    for k in sys.argv[1:] or ['town', 'terraces', 'far', 'pools', 'level0', 'balls', 'room', 'props', 'plants', 'textures']: t = time.time(); globals()[k](); print(k, round(time.time() - t, 1), 's', flush=True)
    f = HERE / 'tris.json'; T = json.load(open(f)) if f.exists() else {}; json.dump({**T, **TRIS}, open(f, 'w'), indent=0)
