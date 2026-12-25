"""bake.py passes [rooms]: light of every corner of everything that stands still -> data/lit.npy (bounced, straight). Short dispatches"""
import numpy as np, sys, time, vkrt
from vkrt import ffi
def points(S, z, i):
    """corners of thing i in the world"""
    st = S.st; n = S.names[st['mesh'][i]]; t0, nt, ns, v0, nv = S.mesh[n][:5]; M = st['M'][i]; P = z['pos'][v0:v0 + nv] @ M[:3, :3].T + M[:3, 3]; N = z['nor'][v0:v0 + nv] @ np.linalg.inv(M[:3, :3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); return np.c_[P, np.full(nv, st['room'][i]), N, np.zeros(nv)].astype('f4')
def go(PASS=8, only=None, S=None, BN=4):
    t0 = time.time(); S = S or vkrt.Scene(64, 64, light=only is not None, picture=False); v = S.v; z0 = np.load('data/scene.npz', allow_pickle=True); z = {k: z0[k] for k in ('pos', 'nor')}; CH, RAYS = 65536, 8; ib = v.buffer(S.MAXI * 64, host=True); ib.np[:S.inst.nbytes] = S.inst.view('u1').ravel(); top = S.toptree(S.nstat, ib)
    B = {11: v.buffer(CH * 32, host=True), 12: v.buffer(CH * 12), 15: v.buffer(S.nl * 8)}; v.write(B[15], v.read(S.b[9])); q = S.program('bake', {**S.BIND, 11: 's', 12: 's', 15: 's'}); [v.bind(q, k, x) for k, x in B.items()]; v.bind(q, 17, top); v.set(q, rays=RAYS, time=0.); st = S.st; todo = [i for i in range(S.nstat) if st['off'][i] >= 0 and (only is None or st['room'][i] in only)]
    # corners in one long row, cut into pieces
    jobs = []; cur = []; cnt = 0; row = []
    for i in todo:
        P = points(S, z, i); base = S.mesh[S.names[st['mesh'][i]]][3] + int(st['off'][i]); row.append((base, len(P), P))
    print('things', len(todo), 'corners', sum(r[1] for r in row), round(time.time() - t0, 1), 's', flush=True)
    for bn in range(BN):
        np_ = PASS * 2 if bn == 0 else PASS if bn == BN - 1 else max(PASS // 2, 2); v.set(q, bounce=bn, total=np_ * RAYS); assert True
        k = 0
        while k < len(row):                                                       # neighbours in the row of light go together
            base, n, P = row[k]; L_ = [P]; k += 1
            while k < len(row) and row[k][0] == base + n and n + row[k][1] <= CH: L_.append(row[k][2]); n += row[k][1]; k += 1
            A = np.concatenate(L_)
            for f in range(0, n, CH):
                m = min(CH, n - f); B[11].np[:m * 32] = A[f:f + m].view('u1').ravel(); v.set(q, first=base + f, count=m, mode=0)
                for p in range(np_): v.set(q, pass_=p); v.run(q, (m + 63) // 64)
                v.set(q, mode=2); v.run(q, (m + 63) // 64)
        new = v.read(B[15]); v.write(S.b[9], new); print('bounce', bn, round(time.time() - t0, 1), 's', flush=True)
    np.save('data/lit.npy', new.view('u4')[:S.nl * 2]); print('light', round(time.time() - t0, 1), 's'); return S
if __name__ == '__main__': go(int(sys.argv[1]) if len(sys.argv) > 1 else 8, [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None)
