"""vkbake.py passes [meshes]: light of every corner on the ray tracing cores -> data/lit_<mesh>.npy. 8 looks around for each pass, three bounces, short dispatches"""
import numpy as np, sys, time, vkrt; from vkrt import ffi
from prep import SHELL
if __name__ == '__main__':
    PASS = int(sys.argv[1]) if len(sys.argv) > 1 else 8; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; RAYS, BN, CH = 8, 3, 65536; S = vkrt.Scene(64, 64); v = S.v; b = np.load('data/bake.npz'); pts, lam = b['pts'], b['lamps']; nl = S.nl; t0 = time.time()
    B = {11: v.buffer(pts.nbytes, pts), 12: v.buffer(CH * 52), 13: v.buffer(nl * 16), 14: v.buffer(max(len(lam), 500) * 32, host=True), 15: v.buffer(nl * 16)}; v.write(B[13], v.read(S.b[9])); q = S.program('bake', {**{k: 's' for k in (1, 2, 3, 5, 7, 8, 9, 11, 12, 13, 14, 15, 18)}, 17: 'a', 30: 't', 31: 't', 32: 't'}); [v.bind(q, k, x) for k, x in B.items()]; v.bind(q, 9, B[13]); I = np.stack([np.eye(3)] * 4); v.set(q, R=I, rays=RAYS, time=0.); cur = None
    def clear(): vkrt.L.vkCmdFillBuffer(v.cb, B[12].b, 0, 0xffffffffffffffff, 0); v.barrier()
    for bn in range(BN):
        P = max(3, PASS // 2) if bn < BN - 1 else PASS; v.set(q, bounce=bn, total=P * RAYS)
        for n, (_, a, k) in S.off.items():
            if ONLY and n not in ONLY: continue
            sh = SHELL[n.rstrip('0123456789')]; first = {'valley1': 2, 'valley2': 1, 'terr1': 1}.get(n, 0) if sh == 0 else 0
            if cur != sh:
                m = S.world(I, (None,) * 5, shells=[sh])
                if S.top is None: S.toptree(m, False); v.bind(q, 17, S.top)
                else: S.toptree(m, False)
                cur = sh
            if sh == 0: X = lam[:, :8] if n == 'probe' else lam[np.isin(lam[:, 8], [first, (first + 1) % 12, (first - 1) % 12])][:, :8]
            else: X = b[f'lens_{n}'] if f'lens_{n}' in b.files else np.zeros((0, 8), 'f4')
            th = -2 * np.pi * first / 12; R = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]]); X = X.copy(); X[:, :3] = X[:, :3] @ R.T; X[:, 4:7] = X[:, 4:7] @ R.T; v.write(B[14], (X if len(X) else np.zeros((1, 8))).astype('f4')); v.set(q, shell=min(sh, 2), nlamp=len(X), total_c=int(n == 'drum'), lampc=(1., .74, .44) if sh < 2 else (1., .95, .80)); step = 16384 if len(X) > 200 else CH
            for f in range(a, a + k, step):
                m = min(step, a + k - f); v.set(q, first=f, count=m, mode=0)
                for p in range(P): v.set(q, pass_=p); v.run(q, (m + 63) // 64, 1, clear if p == 0 else None)
                v.set(q, mode=2); v.run(q, (m + 63) // 64)
            print(bn, n, k, len(X), round(time.time() - t0, 1), 's', flush=True)
        for n, (_, a, k) in S.off.items():
            if not ONLY or n in ONLY: v.write(B[13], v.read(B[15], a * 16, k * 16), a * 16)
    for n, (_, a, k) in S.off.items():
        if not ONLY or n in ONLY: np.save(f'data/lit_{n}.npy', v.read(B[15], a * 16, k * 16).view('u4'))
    if not ONLY or any(n.startswith('valley') for n in ONLY): import seam; seam.go()
    print('light', round(time.time() - t0, 1), 's')
