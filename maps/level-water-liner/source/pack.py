"""python pack.py    geometry, baked light, pictures -> web/pack/"""
import json, pathlib, shutil, time, sys, numpy as np; from scipy import sparse; from scipy import ndimage as ni; import concurrent.futures as cf
import mats; from dim import *; OUTD = pathlib.Path('web/pack'); OUTD.mkdir(exist_ok=True); t0 = time.time()
D = np.load('data/geo.npz'); J = json.load(open('data/geo.json')); G = json.load(open('data/groups.json')); P, N, U, F, M, C = (D[k] for k in 'PNUFMC'); n = len(P); OB = J['objects']; idx = {g: np.concatenate([np.arange(OB[i]['v'][0], sum(OB[i]['v'])) for i in G[g]]) for g in G}
B = lambda t: np.load(f'data/bk_{t}.npz'); has = lambda t: pathlib.Path(f'data/bk_{t}.npz').exists()
def smoother(ix):
    back = np.full(n, -1, np.int64); back[ix] = np.arange(len(ix)); f = back[F]; f = f[(f >= 0).all(1)]; q = np.hstack([np.round(P[ix] / 2e-3), np.round(N[ix] * 12)]).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; f = inv[f]; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; pos = np.zeros((m, 3)); pos[inv] = P[ix]; w = 1 / (np.linalg.norm(pos[e[:, 0]] - pos[e[:, 1]], axis=1) ** 2 + .01); A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); d = np.asarray(A.sum(1)).ravel(); k = np.bincount(inv, minlength=m)
    def go(v, it):
        x = np.stack([np.bincount(inv, v[:, c], m) for c in range(3)], 1) / np.maximum(k, 1)[:, None]
        for _ in range(it): x = .4 * x + .6 * np.where(d[:, None] > 0, (A @ x) / np.maximum(d, 1e-9)[:, None], x)
        return np.maximum(x[inv], 0)
    return go
L = np.zeros((n, 8, 3), np.float32); SL = dict(hall=[('h0', 0), ('h1', 1), ('h2', 2), ('h3', 3), ('h4', 4), ('h5', 5)], troffer=[('h5', 5)], cor=[('c0', 0)], stern=[('s0', 0), ('s1', 2)], ext=[('e0', 0)])
for g, tags in SL.items():
    tg = [(t, k) for t, k in tags if has(t) and g in B(t).files]
    if g in idx: [print('OLD LIGHT, left out:', g, t) for t, _ in tg if len(B(t)[g]) != len(idx[g])]; tg = [q for q in tg if len(B(q[0])[g]) == len(idx[g])]
    if g not in idx or not tg: continue
    go = smoother(idx[g])
    with cf.ThreadPoolExecutor(6) as ex:
        for (t, k), v in zip(tg, ex.map(lambda a: go(np.nan_to_num(B(a[0])[g].astype(np.float32)), 3), tg)): L[idx[g], k] = v
for o in OB:
    if o['name'] == 'outwall': s = slice(o['v'][0], sum(o['v'])); y = P[s][:, 1]; L[s, 0] = (.10 + .16 * np.exp(-((y + 2.5) % 5 - 2.5) ** 2 / 1.6))[:, None] * np.array([1., .9, .6]) * np.clip(1.2 - .16 * abs(P[s][:, 2:3] - 7.5), .15, 1.2)
print('light', round(time.time() - t0), 's', flush=True)
if 'light' in sys.argv: np.save('data/light.npy', L.astype(np.float16))                    # for the game map
def rgb9e5(c): c = np.clip(c, 0, 60000.); m = c.max(-1); e = np.clip(np.floor(np.log2(np.maximum(m, 1e-10))) + 1, -15, 16); d = 2. ** (e - 9); q = np.minimum(np.round(c / d[..., None]), 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | (e + 15).astype(np.uint32) << 27
def octa(v): v = np.where(np.isfinite(v).all(1, keepdims=True) & (np.abs(v).sum(1, keepdims=True) > 1e-6), v, [0, 0, 1.]); v = v / np.abs(v).sum(1, keepdims=True); w = np.where(v[:, 2:] < 0, (1 - np.abs(v[:, 1::-1])) * np.where(v[:, :2] >= 0, 1, -1), v[:, :2]); return np.round(w * 32767).astype(np.int16)
q = rgb9e5(L); m4 = np.zeros((n, 4), np.uint8); m4[:, 0] = M
with open(OUTD / 'vert.bin', 'wb') as f: [f.write(np.ascontiguousarray(x).tobytes()) for x in (P.astype(np.float32), octa(N.astype(float)), U.astype(np.float32), C, m4, q[:, :4], q[:, 4:])]
F.astype(np.uint32).tofile(OUTD / 'index.bin')
air = json.load(open('data/air.json')); VT = dict(hall=['h0', 'h1', 'h2', 'h3', 'h4', 'h5'], corS=['c0'], corX=['c0'], corP=['c0'], cabin=['c0'], stern=['s0', 's1']); W, H = max(a[2][0] for a in air.values()), max(a[2][1] for a in air.values()); S = []; vol = []
def grid(v, t):
    o, st, c = air[v]; k = f'air__{v}'
    if not pathlib.Path(f'data/ba_{t}.npz').exists(): a = np.full((*c, 6, 3), .02, np.float32); print('no air light', v, t)
    else: a = np.nan_to_num(np.load(f'data/ba_{t}.npz')[k].astype(np.float32).reshape(-1, 6, 3, 3).mean(2).reshape(*c, 6, 3))
    bad = a.max((-1, -2)) < 1e-6
    if bad.any() and not bad.all(): i = ni.distance_transform_edt(bad, return_indices=True)[1]; a = a[tuple(i)]
    a = ni.gaussian_filter(a, (.6, .6, .6, 0, 0)); return np.concatenate([a, a.mean(3, keepdims=True)], 3)
for v, tags in VT.items():
    o, st, c = air[v]; vol.append(dict(o=o, s=st, n=c, z=sum(len(x) for x in S)))
    for t in tags:
        a = grid(v, t)
        for s in range(7): q = np.zeros((c[2], H, W, 4), np.float16); q[:, :c[1], :c[0], :3] = a[..., s, :].transpose(2, 1, 0, 3); q[:, c[1]:] = q[:, c[1] - 1:c[1]]; q[:, :, c[0]:] = q[:, :, c[0] - 1:c[0]]; S.append(q)
A = np.concatenate(S); A.tofile(OUTD / 'air.bin')
for k in ('color', 'normal'): shutil.copy(f'tex/{k}.bin', OUTD / f'{k}.bin')
pr = json.load(open('tex/tex.json')); json.dump(dict(nv=n, objects=OB, mats=mats.table(0), mats2=mats.table(1), vol=vol, air=[W, H, len(A)], layers=len(pr['layers']), size=pr['size']), open(OUTD / 'pack.json', 'w')); print('done', round(time.time() - t0), 's', f"{(OUTD / 'vert.bin').stat().st_size / 1e6:.0f} MB", A.shape)
