"""bake.py name [rays] [bounces]: data/<name>.npz + .pkl (mesh, lamps) -> data/<name>.pack.npz (tree) and data/<name>.light.npy (three lights for each corner)"""
import sys, time, pickle, os, numpy as np, rt
def lamps_of(LP):
    """[(place, group, candela)] -> records. group 0 street lamp (looks down), 1 bulb on a porch"""
    L = np.zeros((len(LP), 12), 'f4')
    for i, (p, g, c) in enumerate(LP): L[i, :3] = p; L[i, 3] = (34. if g == 0 else 13.) ** 2; L[i, 4:7] = c; L[i, 7] = 1. if g == 0 else 0.; L[i, 8:11] = (0, 0, -1); L[i, 11] = .09 if g == 0 else .06
    return L
def pack_file(n):
    f = f'data/{n}.pack.npz'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(f'data/{n}.npz'): d = dict(np.load(f'data/{n}.npz')); nodes, tr, ix, v = rt.pack(d); np.savez(f, nodes=nodes, tris=tr, ix=ix, v=v, lo=d['v'].min(0), hi=d['v'].max(0), pos=d['v'].astype('f4'), nrm=d['n'].astype('f4'))
    return f
if __name__ == '__main__':
    R = int(sys.argv[2]) if len(sys.argv) > 2 else 192; B = int(sys.argv[3]) if len(sys.argv) > 3 else 3; t = time.time(); S = rt.Scene(64, 64)
    for name in sys.argv[1].split(','):
        S.parts = [[], [], [], [], []]; S.off = [0, 0, 0]; S.dyn = {}; f = pack_file(name); S.add(name, f); S.dirty = True; z = np.load(f); N = len(z['pos']); LP = pickle.load(open(f'data/{name}.pkl', 'rb'))[0]; L = lamps_of(LP); S.place([(name, np.eye(4), 0, 1.)]); S.light(L); c = S.c; p = S.prog('bake')
        pts = np.zeros((N, 8), 'f4'); pts[:, :3] = z['pos']; pts[:, 4:7] = z['nrm']; pt = c.buffer(pts.tobytes()); CH = 32768; acc = c.buffer(reserve=CH * 28); lit = c.buffer(reserve=N * 12); res = c.buffer(reserve=N * 12); lit.clear(); res.clear(); pt.bind_to_storage_buffer(11); acc.bind_to_storage_buffer(14); [x.use(i) for i, x in enumerate((S.texc, S.texn, S.texa, S.texm))]; S.set(p, texc=0, texn=1, texa=2, texm=3, nl=len(L), base=0)
        def run(mode, first, n): S.set(p, mode=mode, first=first, count=n); p.run((n + 63) // 64); c.memory_barrier()
        for b in (lit, res):
            b.bind_to_storage_buffer(15)
            for q in range(0, N, CH): run(0, q, min(CH, N - q)); c.finish()
        for k in range(B):
            rays = R if k == B - 1 else min(R, 64); rp = 16; S.set(p, bounce=k, rays=rp, total=rays); lit.bind_to_storage_buffer(13); res.bind_to_storage_buffer(15)
            for q in range(0, N, CH):
                n = min(CH, N - q); acc.clear()
                for w in range(rays // rp): S.set(p, pass_=w); run(1, q, n); c.finish()
                run(2, q, n); c.finish()
            lit, res = res, lit
        np.save(f'data/{name}.light.npy', np.frombuffer(lit.read(), 'u4').reshape(N, 3)); print(name, N, 'corners', len(L), 'lamps', round(time.time() - t, 1), 's', flush=True)
