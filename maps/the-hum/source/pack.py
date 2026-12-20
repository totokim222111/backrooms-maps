"""python pack.py [geo] [light] [group...]      data/ -> web/pack: map.bin + map.json (triangles and ink), light_<group>.bin (half float, rgb irradiance, a contact)"""
import sys, json, pathlib, importlib.util, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parent; D, P = R / 'data', R / 'web/pack'; A = sys.argv[1:]; J = json.load(open(D / 'geo.json')); GR = list(J['groups'])
def denoiser():
    src = (R.parent / 'fifth/packlight.py').read_text(encoding='utf8'); ns = {}; a = src.index('def oidn'); b = src.index('dn = oidn()'); exec('import sys, json, ctypes, pathlib, os, numpy as np, cv2\n' + src[a:b], ns); return ns['oidn'](), ns['fill']
if not A or 'geo' in A:
    Z = np.load(D / 'geo.npz'); out, off, man = [], 0, dict(mat=J['mat'], groups={}, lamps=J['lamps'], coll=J['coll'])
    def put(a):
        global off
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); o = off; out.append(b); off += len(b); return o
    for g in GR:
        Pp, N, U, W, F, M, C, I = (Z[f'{g}_{k}'] for k in 'PNUWFMCI'); pcs = J['groups'][g]['pieces']; v = np.zeros(len(Pp), np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('u', '<f4', 2), ('w', '<u2', 2)])); v['p'] = Pp; v['n'][:, :3] = np.clip(np.round(N * 127), -127, 127); v['u'] = U; v['w'] = np.clip(np.round(W * 65535), 0, 65535)
        fc = C[F[:, 0]] if len(C) == len(Pp) else C; k = np.lexsort((M, fc)); F, M, fc = F[k], M[k], fc[k]; d = []; cut = np.flatnonzero(np.r_[True, (np.diff(M) != 0) | (np.diff(fc) != 0), True])
        for a, b in zip(cut[:-1], cut[1:]): d.append(dict(mat=J['mat'][M[a]], piece=pcs[int(fc[a])], at=int(a * 3), n=int((b - a) * 3)))
        I = I[np.argsort(I[:, 7], kind='stable')]; ip = [dict(piece=pcs[int(c)], at=int(np.searchsorted(I[:, 7], c)), n=int((I[:, 7] == c).sum())) for c in np.unique(I[:, 7])]
        man['groups'][g] = dict(v=put(v), nv=len(v), i=put(F.astype('<u4').ravel()), ni=int(F.size), draws=d, ink=put(I[:, :7].astype('<f4')), nink=len(I), inks=ip, sheet=J['sheet'][g]); print(g, len(v), 'verts', len(d), 'draws', len(I), 'lines')
    (P / 'map.bin').write_bytes(b''.join(out)); json.dump(man, open(P / 'map.json', 'w')); print(off / 1e6, 'MB')
if not A or 'light' in A:
    dn, fill = denoiser()
    for g in [a for a in A if a in GR] or GR:
        f = D / f'light_{g}.npy'
        if not f.exists(): print('not baked yet', g); continue
        a = np.load(f).astype(np.float32); ao = np.load(D / f'ao_{g}.npy').astype(np.float32)[..., 0]; m = a[..., 3] > 0; x = fill(np.clip(np.nan_to_num(a[..., :3], posinf=0, neginf=0), 0, 80), m); x = fill(dn(x.astype(np.float32)), m); o = fill(np.repeat(ao[..., None], 3, 2).astype(np.float32), m); o = fill(dn(o.astype(np.float32)), m)[..., 0]; q = np.empty((*x.shape[:2], 4), np.float16); q[..., :3] = np.clip(x, 0, 80); q[..., 3] = np.clip(o, 0, 1); (P / f'light_{g}.bin').write_bytes(q.tobytes()); print('light', g, x.shape, x[m].mean(0).round(3), 'contact', o[m].mean().round(3), flush=True)
