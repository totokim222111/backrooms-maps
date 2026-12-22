"""python pack.py HALL ...    geometry and baked light -> web/pack/<hall>/"""
import json, pathlib, time, sys, numpy as np; from scipy import sparse; from scipy import ndimage as ni
def rgb9e5(c): c = np.clip(c, 0, 60000.); m = c.max(-1); e = np.clip(np.floor(np.log2(np.maximum(m, 1e-10))) + 1, -15, 16); d = 2. ** (e - 9); q = np.minimum(np.round(c / d[..., None]), 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | (e + 15).astype(np.uint32) << 27
def octa(v): v = v / np.maximum(np.abs(v).sum(1, keepdims=True), 1e-9); w = np.where(v[:, 2:] < 0, (1 - np.abs(v[:, 1::-1])) * np.where(v[:, :2] >= 0, 1, -1), v[:, :2]); return np.round(w * 32767).astype(np.int16)
def smoother(P, N, F, size):
    q = np.hstack([np.round(P / (2e-3 * size)), np.round(N * 12)]).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; f = inv[F]; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; pos = np.zeros((m, 3)); pos[inv] = P; w = 1 / (np.linalg.norm(pos[e[:, 0]] - pos[e[:, 1]], axis=1) ** 2 + .01 * size * size)
    A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); d = np.asarray(A.sum(1)).ravel(); k = np.bincount(inv, minlength=m)
    def go(v, it):
        x = np.stack([np.bincount(inv, v[:, c], m) for c in range(3)], 1) / np.maximum(k, 1)[:, None]
        for _ in range(it): x = .4 * x + .6 * np.where(d[:, None] > 0, (A @ x) / np.maximum(d, 1e-12)[:, None], x)
        return np.maximum(x[inv], 0)
    return go
def fix(h, J):
    """small things that need no new light"""
    if h == 'h2':                                                                     # posts that stand in the way or before the duck
        import h2 as K; from scipy.spatial import cKDTree; a, b = cKDTree(K.WAY[:, :2]), cKDTree(K.SEEN[:, :2]); c = lambda o: [(o['lo'][0] + o['hi'][0]) / 2, (o['lo'][1] + o['hi'][1]) / 2]; n = len(J['objects']); J['objects'] = [o for o in J['objects'] if o['name'] != 'posts' or (a.query(c(o))[0] > 2.4 and b.query(c(o))[0] > 2.0)]; print('posts taken away', n - len(J['objects']))
    for o in J['objects']:                                                              # the part of the slide that lies on the duck can be taken away
        if h == 'h5' and o['name'] == 'mine' and o['lo'][1] >= 299: o['move'] = 'over'
    if h in ('h3', 'h6'): J['par']['hole'] = {'h3': [0., 156.5, 0, 0], 'h6': [0., 96., 0, 0]}[h]
    return J
def pack(h):
    t0 = time.time(); D = np.load(f'data/{h}/geo.npz'); J = json.load(open(f'data/{h}/geo.json')); I = np.load(f'data/{h}/bake_in.npz'); O = pathlib.Path(f'web/pack/{h}'); O.mkdir(parents=True, exist_ok=True); n = len(D['P']); L = np.zeros((n, 4, 3), np.float32); go = smoother(I['P'], I['N'], I['F'], J['par']['size']); BK = {k: np.load(p) for k in range(4) if (p := pathlib.Path(f'data/{h}/bk_g{k}.npz')).exists()}
    for k, b in BK.items():
        v = np.nan_to_num(b['mesh'].astype(np.float32))
        if len(v) != len(I['ix']): print('OLD LIGHT', h, k); continue
        L[I['ix'], k] = go(v, 2)
    J = fix(h, J)
    m4 = np.zeros((n, 4), np.uint8); m4[:, 0] = D['M']; m4[:, 1:3] = D['Q']; q = rgb9e5(L)
    with open(O / 'vert.bin', 'wb') as f: [f.write(np.ascontiguousarray(x).tobytes()) for x in (D['P'].astype(np.float32), octa(D['N'].astype(float)), D['U'].astype(np.float32), D['C'], m4, q)]
    D['F'].astype(np.uint32).tofile(O / 'index.bin'); W, H = max(v['n'][0] for v in J['vol']), max(v['n'][1] for v in J['vol']); S, vol = [], []
    for i, v in enumerate(J['vol']):
        c = v['n']; vol.append(dict(o=v['o'], s=v['s'], n=c, z=sum(len(x) for x in S)))
        for g in range(4):
            old = g in BK and BK[g][f'air{i}'].size != np.prod(c) * 54; a = np.nan_to_num(BK[g][f'air{i}'].astype(np.float32).reshape(-1, 6, 3, 3).mean(2).reshape(*c, 6, 3)) if g in BK and not old else np.zeros((*c, 6, 3), np.float32); bad = a.max((-1, -2)) < 1e-6
            if bad.any() and not bad.all(): a = a[tuple(ni.distance_transform_edt(bad, return_indices=True)[1])]
            a = ni.gaussian_filter(a, (.6, .6, .6, 0, 0)); a = np.concatenate([a, a.mean(3, keepdims=True)], 3)
            for s in range(7): z = np.zeros((c[2], H, W, 4), np.float16); z[:, :c[1], :c[0], :3] = a[..., s, :].transpose(2, 1, 0, 3); z[:, c[1]:] = z[:, c[1] - 1:c[1]]; z[:, :, c[0]:] = z[:, :, c[0] - 1:c[0]]; S.append(z)
    A = np.concatenate(S); A.tofile(O / 'air.bin'); json.dump(dict(nv=n, objects=J['objects'], mats=J['mats'], par=J['par'], vol=vol, air=[W, H, len(A)]), open(O / 'pack.json', 'w')); print(h, 'packed', round(time.time() - t0), 's', f"{(O / 'vert.bin').stat().st_size / 1e6:.0f} MB", A.shape, flush=True)
if __name__ == '__main__': [pack(h) for h in sys.argv[1:]]
