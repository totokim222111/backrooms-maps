"""python pack.py    geometry, baked light, pictures -> web/pack/"""
import json, pathlib, shutil, time, numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy import sparse
import mats; from dim import *; OUTD = pathlib.Path('web/pack'); OUTD.mkdir(exist_ok=True); t0 = time.time()
D = np.load('data/geo.npz'); J = json.load(open('data/geo.json')); G = json.load(open('data/groups.json')); P, N, U, F, M, C = (D[k] for k in 'PNUFMC'); n = len(P); L = np.zeros((n, 4, 3), np.float32); lit = np.zeros(n, bool); OB = J['objects']; idx = {g: np.concatenate([np.arange(OB[i]['v'][0], sum(OB[i]['v'])) for i in G[g]]) for g in G}
def smooth(ix, v, it=3):
    """rub out the grain of the light, along the surface only"""
    back = np.full(n, -1, np.int64); back[ix] = np.arange(len(ix)); f = back[F]; f = f[(f >= 0).all(1)]; q = np.hstack([np.round(P[ix] / 2e-3), np.round(N[ix] * 12)]).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; f = inv[f]; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; pos = np.zeros((m, 3)); pos[inv] = P[ix]; w = 1 / (np.linalg.norm(pos[e[:, 0]] - pos[e[:, 1]], axis=1) ** 2 + .04); A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); d = np.asarray(A.sum(1)).ravel(); k = np.bincount(inv, minlength=m)
    x = np.stack([np.bincount(inv, v[:, c], m) for c in range(3)], 1) / np.maximum(k, 1)[:, None]
    for _ in range(it): x = .4 * x + .6 * np.where(d[:, None] > 0, (A @ x) / np.maximum(d, 1e-9)[:, None], x)
    return x[inv]
B = lambda t: np.load(f'data/bk_{t}.npz'); has = lambda t: pathlib.Path(f'data/bk_{t}.npz').exists()
for g, tags in dict(**{'in': ('in0', 'in1', 'in2', 'in3')}, out=('out0', 'out1', 'out2'), door=('out0', 'out1', 'out2')).items():
    for k, t in enumerate(tags): L[idx[g], k] = np.maximum(smooth(idx[g], np.nan_to_num(B(t)[g].astype(np.float32))), 0)
    lit[idx[g]] = True
for o in OB:                                                                            # small things take the light of what they sit on
    if o['look'] in ('drop', 'feather', 'bulb', 'room'): s = np.arange(o['v'][0], sum(o['v'])); src = idx['in'][::2]; _, j = (KD := globals().get('KD') or cKDTree(P[src])).query(P[s] + N[s] * .02, k=3, workers=10); L[s] = L[src[j]].mean(1)
print('light', round(time.time() - t0), 's', flush=True)
def rgb9e5(c): c = np.clip(c, 0, 60000.); m = c.max(-1); e = np.clip(np.floor(np.log2(np.maximum(m, 1e-10))) + 1, -15, 16); d = 2. ** (e - 9); q = np.minimum(np.round(c / d[..., None]), 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | (e + 15).astype(np.uint32) << 27
def octa(v): v = np.where(np.isfinite(v).all(1, keepdims=True) & (np.abs(v).sum(1, keepdims=True) > 1e-6), v, [0, 0, 1.]); v = v / np.abs(v).sum(1, keepdims=True); w = np.where(v[:, 2:] < 0, (1 - np.abs(v[:, 1::-1])) * np.where(v[:, :2] >= 0, 1, -1), v[:, :2]); return np.round(w * 32767).astype(np.int16)
def soa(v, name):
    with open(OUTD / name, 'wb') as f: [f.write(v[k].tobytes()) for k in 'pnucml']
V = np.zeros(n, np.dtype([('p', '<f4', 3), ('n', '<i2', 2), ('u', '<f4', 2), ('c', 'u1', 4), ('m', 'u1', 4), ('l', '<u4', 4)])); V['p'] = P; V['n'] = octa(N.astype(float)); V['u'] = U; V['c'] = C; V['m'][:, 0] = M; V['l'] = rgb9e5(L); soa(V, 'vert.bin'); F.astype(np.uint32).tofile(OUTD / 'index.bin')
# light in the air: every volume, group and direction stacked along z. the seventh is the mean
air = json.load(open('data/air.json')); Vv = dict(inside=('in0', 'in1', 'in2', 'in3'), kitchen=('out0', 'out1', 'out2'), hall=('out0', 'out1')); W, H = max(a[2][0] for a in air.values()), max(a[2][1] for a in air.values()); S = []; vol = []
from scipy import ndimage as ni
for v, tags in Vv.items():
    o, st, c = air[v]; vol.append(dict(o=o, s=st, n=c, z=sum(len(x) for x in S)))
    for t in tags:
        a = B(t)[f'air__{v}'].astype(np.float32).reshape(-1, 6, 3, 3).mean(2).reshape(*c, 6, 3); a = np.nan_to_num(a); bad = a.max((-1, -2)) < 1e-7
        if bad.any() and not bad.all(): i = ni.distance_transform_edt(bad, return_indices=True)[1]; a = a[tuple(i)]
        a = ni.gaussian_filter(a, (.6, .6, .6, 0, 0)); a = np.concatenate([a, a.mean(3, keepdims=True)], 3)
        for s in range(7): q = np.zeros((c[2], H, W, 4), np.float16); q[:, :c[1], :c[0], :3] = a[..., s, :].transpose(2, 1, 0, 3); q[:, c[1]:] = q[:, c[1] - 1:c[1]]; q[:, :, c[0]:] = q[:, :, c[0] - 1:c[0]]; S.append(q)
A = np.concatenate(S); A.tofile(OUTD / 'air.bin')
# pictures
for k in ('color', 'normal'): shutil.copy(f'tex/{k}.bin', OUTD / f'{k}.bin')
pr = json.load(open('tex/tex.json')); props = {}
for k in pr['prints']: shutil.copy(f'tex/{k}.jpg', OUTD / f'{k}.jpg')
shutil.copy('tex/feather.png', OUTD / 'feather.png'); from kit import glb
for o in {o['look'][5:] for o in OB if o['look'].startswith('prop_')}:
    if not pathlib.Path(f'ref/{o}.glb').exists(): continue
    if pathlib.Path(f'data/skin_{o}.npz').exists(): Image.new('RGBA', (4, 4), (*dict(tomatoes=(214, 150, 120)).get(o, (255, 255, 255)), dict(pickle=70, tomatoes=60).get(o, 150))).save(OUTD / f'prop_{o}.png'); props[o] = 4; continue
    m, c, r = glb(f'ref/{o}.glb'); c = c.convert('RGB'); ro = r.convert('RGB').split()[1] if r else Image.new('L', c.size, 128); im = Image.merge('RGBA', (*c.split(), ro.resize(c.size))); im.save(OUTD / f'prop_{o}.png', compress_level=1); props[o] = c.size[0]
json.dump(dict(nv=n, objects=OB, mats=mats.table(), vol=vol, air=[W, H, len(A)], layers=len(pr['layers']), size=pr['size'], prints=pr['prints'], props=props, lamps=J['lamps'], hall=J['hall']), open(OUTD / 'pack.json', 'w')); print('done', round(time.time() - t0), 's', f"{(OUTD / 'vert.bin').stat().st_size / 1e6:.0f} MB", A.shape)
