"""cbake.py names [rays] [bounces]: the same light baking as bake.py, on the processor. data/<name>.light.npy"""
import sys, os, time, pickle; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(sys.path[0]); sys.path.insert(0, 'tools'); A = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, numba as nb; import bake; from math import sqrt, floor; from cpu import World, trace, surf, cosw, shape, lin, un9
def pk9(c):
    c = np.clip(c, 0, 6.5e4); m = np.maximum(c.max(1), 1e-6); e = np.clip(np.ceil(np.log2(m)), -15, 16); s = np.exp2(9 - e); b = np.floor(m * s + .5) > 511; e[b] += 1; s[b] *= .5; q = np.minimum(np.floor(c * s[:, None] + .5), 511).astype('u4'); return q[:, 0] | (q[:, 1] << 9) | (q[:, 2] << 18) | ((e + 15).astype('u4') << 27)
@nb.njit(parallel=True, cache=True, fastmath=True)
def direct(W, L, P, N, D):
    for c in nb.prange((len(P) + 255) // 256):
        B = (np.empty(96, np.int32), np.empty(3), np.empty(2), np.empty(2), np.empty(3), np.empty(3)); o = np.empty(3); w = np.empty(3)
        for v in range(c * 256, min(len(P), c * 256 + 256)):
            for e in range(3): o[e] = P[v, e] + N[v, e] * .004
            for k in range(len(L)):
                x = L[k, 0] - o[0]; y = L[k, 1] - o[1]; z = L[k, 2] - o[2]; l2 = x * x + y * y + z * z
                if l2 > L[k, 3]: continue
                l = sqrt(l2); co = (x * N[v, 0] + y * N[v, 1] + z * N[v, 2]) / l
                if co <= 0: continue
                cut = 1 - l2 / L[k, 3]; I = shape(L, k, x / l, y / l, z / l) * cut * cut * co / max(l2, .03)
                if I * (L[k, 4] + L[k, 5] + L[k, 6]) < 1e-4: continue
                f = 0.
                for _ in range(6):
                    q = 0.
                    for e in range(3): w[e] = L[k, e] + (np.random.random() * 2 - 1) * L[k, 11] - o[e]; q += w[e] * w[e]
                    q = sqrt(q)
                    for e in range(3): w[e] /= q
                    if trace(W, o, w, q - .30, True, 0, True, B)[1] < 0: f += 1 / 6
                for e in range(3): D[v, e] += L[k, 4 + e] * I * f
@nb.njit(cache=True)
def one(W, G, P, N, R, first, LI, v, OUT, EM, B, S, tm, o, d, X):
    X[:] = 0; bad = 0
    for _ in range(R):
        for e in range(3): o[e] = P[v, e] + N[v, e] * .004
        cosw(N[v, 0], N[v, 1], N[v, 2], d); ok = False
        for _q in range(6):
            t, i, k = trace(W, o, d, 200., True, 0, False, B)
            if i < 0: break
            m = surf(W, G, o, d, t, i, k, B[2], .02, S, tm)
            if S[20] < .5:
                for e in range(3): o[e] = S[e] + d[e] * .002
                continue
            ok = True; break
        if not ok: continue
        q0, q1, q2 = G[0][i, 0], G[0][i, 1], G[0][i, 2]
        if G[1][q0, 0] * d[0] + G[1][q0, 1] * d[1] + G[1][q0, 2] * d[2] > 0 and EM[m, 2] < .5: bad += 1; continue
        gain = float(EM[m, 0]) if EM[m, 1] > .5 else 0.; me = .6 if S[18] > .5 else 1.
        for e in range(3):
            em = S[12 + e] * gain
            if em > 30.: em = 30.
            X[e] += em
            al = min(S[9 + e], .85) * me / 3.14159265; X[3 + e] += al * (LI[q0, 2, e] * S[21] + LI[q1, 2, e] * S[22] + LI[q2, 2, e] * S[23])
            if not first: X[e] += al * (LI[q0, 0, e] * S[21] + LI[q1, 0, e] * S[22] + LI[q2, 0, e] * S[23]); X[3 + e] += al * (LI[q0, 1, e] * S[21] + LI[q1, 1, e] * S[22] + LI[q2, 1, e] * S[23])
    w = 3.14159265 / R / max(1 - bad / R, .08)
    for e in range(6): OUT[v, e // 3, e % 3] = X[e] * w
@nb.njit(parallel=True, cache=True)
def gather(W, G, P, N, R, first, LI, a0, a1, OUT):
    for c in nb.prange((a1 - a0 + 255) // 256):
        B = (np.empty(96, np.int32), np.empty(3), np.empty(2), np.empty(2), np.empty(3), np.empty(3)); S = np.zeros(32); tm = np.empty(4); o = np.empty(3); d = np.empty(3); X = np.zeros(6)
        for v in range(a0 + c * 256, min(a1, a0 + c * 256 + 256)): one(W, G, P, N, R, first, LI, v, OUT, G[6], B, S, tm, o, d, X)
if __name__ == '__main__':
    R = int(A[1]) if len(A) > 1 else 128; BN = int(A[2]) if len(A) > 2 else 3
    for n in A[0].split(','):
        t0 = time.time(); w = World([n]); z = np.load(bake.pack_file(n)); P = z['pos'].astype('f8'); N = z['nrm'].astype('f8'); L = bake.lamps_of(pickle.load(open(f'data/{n}.pkl', 'rb'))[0]).astype('f8').reshape(-1, 12); lo, hi = z['lo'] - .01, z['hi'] + .01; I = np.eye(4)[None, :3]; W = (w.ND, w.NI, w.TR, I.copy(), np.array([0]), lo[None].astype('f8'), hi[None].astype('f8'), np.array([0])); G = w.G + (I.copy(), np.ones(1), np.ones((1, 3)), np.ones(1)); V = len(P); LI = np.zeros((V, 3, 3)); D = np.zeros((V, 3)); direct(W, L, P, N, D); LI[:, 2] = D; print(n, V, 'corners', len(L), 'lamps, straight light', round(time.time() - t0, 1), 's', flush=True)
        for b in range(BN):
            r = R if b == BN - 1 else min(R, 48); O = np.zeros((V, 2, 3)); C = 65536
            for a in range(0, V, C): gather(W, G, P, N, r, b == 0, LI, a, min(V, a + C), O)
            LI[:, :2] = O; print(n, 'round', b, 'of', r, 'rays', round(time.time() - t0, 1), 's', flush=True)
        f = f'data/{n}.light.npy'; np.save(f'data/_{n}.npy', np.stack([pk9(LI[:, k]) for k in range(3)], 1)); os.replace(f'data/_{n}.npy', f)
