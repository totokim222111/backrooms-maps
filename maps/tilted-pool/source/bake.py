"""bake.py [passes]: light of every corner -> data/lit.npy; 8 looks a pass, four bounces, short dispatches"""
import numpy as np, sys, time, eng; from vkcore import L
from dim import *
PASS = int(sys.argv[1]) if len(sys.argv) > 1 else 24; RAYS, BN, CH = 8, 5, 65536; S = eng.Scene(64, 64, light=False); v = S.v; pts = S.pts; n = len(pts); t0 = time.time()
B = {11: v.buffer(pts.nbytes, pts), 12: v.buffer(CH * 36), 13: v.buffer(n * 16, np.zeros(n * 4, 'u4')), 15: v.buffer(n * 16)}; q = S.program('bake', {**S.BINDS, 11: 's', 12: 's', 13: 's', 15: 's'}); [v.bind(q, k, x) for k, x in B.items()]; v.bind(q, 9, B[13]); ib = v.buffer(S.MAXI * 64, host=True); m = S.world(None, ib); top = S.toptree(m, ib); v.bind(q, 17, top)
lr = np.zeros((N, 4), 'i4'); lr[:, :2] = S.lr; rw = np.zeros((N, 4), 'f4'); rw[:, 0] = LEV; rw[:, 2] = 1; v.set(q, rc=np.stack([C, globals()['S'] if False else np.sin(np.radians(TH)), Y0, Y1], 1), rw=rw, lr=lr, rays=RAYS, time=0.)
def clear(): L.vkCmdFillBuffer(v.cb, B[12].b, 0, 0xffffffffffffffff, 0); v.barrier()
for bn in range(BN):
    P = max(4, PASS // 3) if bn < BN - 1 else PASS; v.set(q, bounce=bn, total=P * RAYS)
    for f in range(0, n, CH):
        c = min(CH, n - f); v.set(q, first=f, count=c, mode=0)
        for p in range(P): v.set(q, pass_=p); v.run(q, (c + 63) // 64, 1, clear if p == 0 else None)
        v.set(q, mode=2); v.run(q, (c + 63) // 64)
    v.write(B[13], v.read(B[15])); print('bounce', bn, round(time.time() - t0, 1), 's', flush=True)
v.set(q, mode=3)
for f in range(0, n, CH): c = min(CH, n - f); v.set(q, first=f, count=c); v.run(q, (c + 63) // 64)
o = v.read(B[15]).view('u4').reshape(-1, 4).copy(); bad = o[:, 3] >= 9; o[:, 3] = 0                       # corners under strips and plates take their light from the open ones next to them
un = lambda e: np.stack([(e & 511), (e >> 9) & 511, (e >> 18) & 511], -1) * np.exp2((e >> 27).astype(float) - 24.)[..., None]
def pk(x): m = np.maximum(x.max(-1), 1e-9); e = np.clip(np.floor(np.log2(m)) + 1 + 15, 0, 31); s = np.exp2(e - 24.); hi = np.round(m / s) > 511; e = np.where(hi, np.minimum(e + 1, 31), e); q_ = np.clip(np.round(x / np.exp2(e - 24.)[..., None]), 0, 511).astype('u4'); return q_[..., 0] | (q_[..., 1] << 9) | (q_[..., 2] << 18) | (e.astype('u4') << 27)
X = un(o[:, :3]); z = np.load('data/scene.npz', allow_pickle=True); me, of = z['me'].item(), z['off'].item(); T = np.concatenate([z['ix'][me[k][0]:me[k][0] + me[k][2], :3].astype(np.int64) + of[k] for k in of]); ed = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]], T[:, [1, 0]], T[:, [2, 1]], T[:, [0, 2]]]); P3 = pts[:, :3]; left = bad.copy()
for k in range(12):
    e = ed[left[ed[:, 0]] & ~left[ed[:, 1]]]
    if not len(e): break
    w_ = 1. / (np.linalg.norm(P3[e[:, 0]] - P3[e[:, 1]], axis=1) + .02); a = np.zeros((n, 3, 3)); s_ = np.zeros(n); np.add.at(a, e[:, 0], X[e[:, 1]] * w_[:, None, None]); np.add.at(s_, e[:, 0], w_); g = s_ > 0; X[g] = a[g] / s_[g][:, None, None]; left &= ~g
o[bad, :3] = pk(X[bad]); print('covered corners', int(bad.sum()), 'left', int(left.sum()), 'packing error', float(np.abs(un(pk(un(o[:2000, :3]))) - un(o[:2000, :3])).max()))
np.save('data/lit.npy', o.ravel() if v.read(B[15]).view('u4').ndim == 1 else o); print('light', n, round(time.time() - t0, 1), 's')
