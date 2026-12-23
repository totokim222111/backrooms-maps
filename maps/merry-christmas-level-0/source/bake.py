"""bake.py [rays_last] [bounces]: light of 12 groups for every corner of the mesh and for a grid of probes"""
import sys, time, json, numpy as np, rt, light
last = int(sys.argv[1]) if len(sys.argv) > 1 else 512; B = int(sys.argv[2]) if len(sys.argv) > 2 else 4; S = rt.Scene(64, 64, light=None); S.place([]); z = np.load('data/scene.npz'); N = len(z['pos']); c = S.c; p = S.prog('bake'); t = time.time(); F = light.FIRE
PN = np.array([25, 85, 6]); PS = .5; P0 = np.array([-6., -36., .12]); gz, gy, gx = np.meshgrid(*(np.arange(n) * PS for n in PN[::-1]), indexing='ij'); G = np.stack([gx, gy, gz], -1).reshape(-1, 3) + P0; D = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
pts = np.zeros((N + len(G) * 6, 8), 'f4'); pts[:N, :3] = z['pos']; pts[:N, 4:7] = z['nrm']; pts[N:, :3] = np.repeat(G, 6, 0); pts[N:, 4:7] = np.tile(D, (len(G), 1)); T = len(pts); L = np.load('data/lamps.npy'); L = np.concatenate([L, np.load('data/tubes.npy')]); LP = np.zeros((700, 8), 'f4'); LP[:len(L)] = L
b = lambda n=None, a=None: c.buffer(reserve=n) if a is None else c.buffer(a.tobytes())
CH = 16384; pt = b(a=pts); acc = b(CH * 37 * 4); lit = b(T * 48); vis = b(T * 4); res = b(T * 48); lit.clear(); vis.clear(); pt.bind_to_storage_buffer(11); acc.bind_to_storage_buffer(12); vis.bind_to_storage_buffer(14); [x.use(i) for i, x in enumerate((S.texc, S.texn, S.texa, S.texm))]; S.set(p, texc=0, texn=1, texa=2, texm=3, ninst=0, nlamp=len(L), fireP=tuple(F['P']), fireS=tuple(F['S']), fireC=tuple(F['C']))
ub = b(a=np.concatenate([LP[:, :4], LP[:, 4:]])); ub.bind_to_uniform_block(2); bad = np.zeros(T, 'f4')
def run(mode, first, n): S.set(p, mode=mode, first=first, count=n); p.run((n + 63) // 64); c.memory_barrier()
for f in range(0, T, CH): run(0, f, min(CH, T - f)); c.finish()
print(T, 'points,', len(L), 'lamps, fire seen', round(time.time() - t, 1), 's', flush=True); V = np.frombuffer(vis.read(), 'f4')
for k in range(B):
    R = last if k == B - 1 else min(last, 128); rp = 16; S.set(p, bounce=k, rays=rp, total=R); lit.bind_to_storage_buffer(13); res.bind_to_storage_buffer(15)
    for f in range(0, T, CH):
        n = min(CH, T - f); acc.clear()
        for q in range(R // rp): S.set(p, pass_=q); run(1, f, n); c.finish()
        run(2, f, n); c.finish()
        if k == B - 1: bad[f:f + n] = np.frombuffer(acc.read(), 'f4').reshape(-1, 37)[:n, 36] / R
    lit, res = res, lit; print('bounce', k, round(time.time() - t, 1), 's', flush=True)
A = np.frombuffer(lit.read(), 'u4').reshape(T, 12); np.save('data/light.npy', A[:N]); np.save('data/vis.npy', V[:N]); pb = bad[N:].reshape(-1, 6).mean(1); np.savez('data/probes.npz', n=PN, s=PS, p0=P0, lit=A[N:], ok=(pb < .12).astype('f4')); print('probes good', (pb < .12).mean().round(3), 'corners with bad view', (bad[:N] > .3).mean().round(3))
