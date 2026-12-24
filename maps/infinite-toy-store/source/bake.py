"""bake.py [rays_last] [bounces]: light of 12 groups for every corner of the mesh and for a grid of probes"""
if __name__ != '__main__': raise ImportError('bake.py starts the bake, run it, do not import it')
import sys, time, numpy as np, rt
last = int(sys.argv[1]) if len(sys.argv) > 1 else 256; B = int(sys.argv[2]) if len(sys.argv) > 2 else 4; S = rt.Scene(64, 64, light=None); S.place([[]] * 6); z = np.load('data/scene.npz'); N = len(z['pos']); c = S.c; p = S.prog('bake'); t = time.time()
gc, gk, gy, gx = np.meshgrid(np.arange(2), np.arange(4), np.arange(24), np.arange(24), indexing='ij'); G = np.stack([gx - 11.5, gy - 11.5, gk + .3], -1).reshape(-1, 3); D = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); G[:, 2] = np.where(G[:, 2] > 3.2, 3.5, G[:, 2])
pts = np.zeros((N + len(G) * 6, 8), 'f4'); pts[:N, :3] = z['pos']; pts[:N, 3] = z['cell']; pts[:N, 4:7] = z['nrm']; pts[N:, :3] = np.repeat(G, 6, 0); pts[N:, 3] = np.repeat(gc.ravel(), 6); pts[N:, 4:7] = np.tile(D, (len(G), 1)); T = len(pts); b = lambda n=None, a=None: c.buffer(reserve=n) if a is None else c.buffer(a.tobytes())
CH = 65536 * 4; pt = b(a=pts); acc = b(CH * 37 * 4); lit = b(T * 48); res = b(T * 48); lit.clear(); pt.bind_to_storage_buffer(11); acc.bind_to_storage_buffer(12); S.common(p); bad = np.zeros(T, 'f4'); print(T, 'points', flush=True)
def run(mode, first, n): S.set(p, mode=mode, first=first, count=n); p.run((n + 63) // 64); c.memory_barrier()
for k in range(B):
    R = last if k == B - 1 else max(last // 4, 32) if k else max(last // 2, 32); rp = 16; S.set(p, bounce=k, rays=rp, total=R); lit.bind_to_storage_buffer(13); res.bind_to_storage_buffer(15)
    for f in range(0, T, CH):
        n = min(CH, T - f); acc.clear()
        for q in range(R // rp): S.set(p, pass_=q); run(1, f, n); c.finish()
        run(2, f, n); c.finish()
        if k == B - 1: bad[f:f + n] = np.frombuffer(acc.read(), 'f4').reshape(-1, 37)[:n, 36] / R
    lit, res = res, lit; print('bounce', k, R, 'rays', round(time.time() - t, 1), 's', flush=True)
pb = bad[N:].reshape(-1, 6).mean(1); np.savez('data/light.npz', lit=np.frombuffer(lit.read(), 'u4'), ok=(pb < .12).astype('f4'))
import smooth; smooth.go(bad[:N]); print('probes good', (pb < .12).mean().round(3), 'corners with bad view', (bad[:N] > .3).mean().round(3), round(time.time() - t, 1), 's')
