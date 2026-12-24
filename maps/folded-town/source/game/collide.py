"""collide.py: walls and raised floors of every piece as rectangles on its flat sheet -> game/out/walls.json. A wall is what stands between 0.35 and 1.85 m above the street"""
import sys, os, json, pathlib, numpy as np; ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT); sys.path.insert(0, str(ROOT)); import dim; from mats import NAMES
Q = .1; OFF = ('twig', 'wire', 'line', 'lined', 'grass', 'glass'); FLAT = ('lawn', 'slab', 'curb', 'carpet', 'deck', 'wood', 'found')
def cloud(v, i, cut=None):
    """points on the triangles, close enough to leave no gap in the grid"""
    t = v[i]; e = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.maximum(np.linalg.norm(t[:, 2] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 1], axis=1))); n = np.clip(np.ceil(e / (Q * .7)).astype(int), 1, 400); O = []
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); s = a + b <= k; a, b = a[s] / k, b[s] / k; w = np.stack([1 - a - b, a, b], 1); T = t[n == k]
        for c in range(0, len(T), 20000): O.append(np.einsum('pk,tkd->tpd', w, T[c:c + 20000]).reshape(-1, 3))
    return np.concatenate(O) if O else np.zeros((0, 3))
def merge(H):
    H = H.copy(); O = []
    for j in range(H.shape[1]):
        i = 0
        while i < H.shape[0]:
            z = H[i, j]
            if not z: i += 1; continue
            a = i
            while i < H.shape[0] and H[i, j] == z: i += 1
            b = j + 1
            while b < H.shape[1] and (H[a:i, b] == z).all(): b += 1
            H[a:i, j:b] = 0; O.append((a, j, i, b, z))
    return O
def piece(n, M=None, clip=None):
    d = np.load(f'data/{n}.npz'); v = d['v'].astype(float); nm = np.array(NAMES)[d['m']]
    if M is not None: v = v @ M[:3, :3].T + M[:3, 3]
    k = ~np.isin(nm, OFF); p = cloud(v, d['i'][k]); p = p[(p[:, 2] > .35) & (p[:, 2] < 1.85)]; f = cloud(v, d['i'][np.isin(nm, FLAT)]); f = f[(f[:, 2] > .03) & (f[:, 2] < .34)]
    if clip: p, f = (q[(q[:, 0] > clip[0]) & (q[:, 1] > clip[1]) & (q[:, 0] < clip[2]) & (q[:, 1] < clip[3])] for q in (p, f))
    lo = np.floor(np.minimum(p.min(0), f.min(0) if len(f) else 9e9)[:2] / Q) * Q; sh = tuple((np.ceil((np.maximum(p.max(0), f.max(0) if len(f) else -9e9)[:2] - lo) / Q) + 1).astype(int)); W = np.zeros(sh, 'i4'); g = np.floor((p[:, :2] - lo) / Q + 1e-6).astype(int); W[g[:, 0], g[:, 1]] = 1; H = np.zeros(sh); g = np.floor((f[:, :2] - lo) / Q + 1e-6).astype(int); np.maximum.at(H, (g[:, 0], g[:, 1]), f[:, 2]); H = np.round(H / .02).astype('i4'); H[(H > 0) & (H < 6)] = 0; H[H >= 6] = 8 if n.startswith('block') or n in ('low', 'high') else 6
    r = lambda O, s: [[round(float(lo[0] + a * Q), 2), round(float(lo[1] + b * Q), 2), round(float(lo[0] + c * Q), 2), round(float(lo[1] + e * Q), 2)] + ([round(z * .02, 2)] if s else []) for a, b, c, e, z in O]
    o = dict(walls=r(merge(W), 0), floors=r(merge(H), 1)); print(n, len(o['walls']), 'walls', len(o['floors']), 'floors', flush=True); return o
PM = np.eye(4)[:, [1, 0, 2, 3]]; F = [M @ PM for M in dim.frames([90., 90., 90., 90., 0.])]; T = np.eye(4); T[1, 3] = dim.L[1]
R = {n: piece(n) for n in ('block1', 'block2', 'block3', 'block4', 'low', 'high')}; R['cube'] = piece('cube', None, (-9, -9, 9, -.36)); R['cube_upper'] = piece('cube', np.linalg.inv(F[2]) @ F[1] @ T, (-9, .36, 9, 9)); R['arcade'] = piece('arcade', None, (-6, -.05, 6, 46.2)); R['morph'] = piece('morph'); 
R['arcade_upper'] = dict(walls=list(R['arcade']['walls']), floors=R['arcade']['floors'])
import story as St; HALF = dict(car_sedan=(.97, 2.55), car_wagon=(.97, 2.6), car_red=(.82, 1.9), hydrant=(.16, .16), mailbox=(.28, .28), armchair=(.45, .45), sofa=(1.05, .45))
def stand(name, M):                                                        # a parked thing as a rectangle on its sheet
    a, b = HALF[name]; q = np.array([[x, y, 0, 1] for x in (-a, a) for y in (-b, b)]) @ np.asarray(M, float).T; return [round(float(v), 2) for v in (*q[:, :2].min(0), *q[:, :2].max(0))]
for n in St.PIECES:
    for c in St.info(n)[1]: R['arcade_upper' if n == 'arcade' and c[1][2, 3] > 3 else n]['walls'].append(stand(c[0], c[1]))
R['morph']['walls'].append(stand('car_red', St.tr(1.5, 14.6, .10) @ St.RZ(28))); json.dump(R, open('game/out/walls.json', 'w'), separators=(',', ':')); print(os.path.getsize('game/out/walls.json') >> 10, 'KB')
