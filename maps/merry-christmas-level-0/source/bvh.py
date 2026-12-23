"""bvh.py: binned-SAH bounding volume trees for triangles and for boxes (instances), numba, flat arrays for the GPU"""
import numpy as np, numba as nb
@nb.njit(cache=True)
def _build(lo, hi, leaf):
    n = lo.shape[0]; idx = np.arange(n, dtype=np.int32); c = (lo + hi) * .5
    N = np.zeros((2 * n + 1, 8), np.float32); I = np.zeros((2 * n + 1, 2), np.int32)   # box lo hi | left/first, count
    st = [(0, 0, n)]; used = 1; B = 16
    while len(st):
        k, a, b = st.pop(); bl = np.full(3, 1e30, np.float32); bh = -bl; cl = bl.copy(); ch = bh.copy()
        for i in range(a, b):
            j = idx[i]
            for d in range(3):
                bl[d] = min(bl[d], lo[j, d]); bh[d] = max(bh[d], hi[j, d]); cl[d] = min(cl[d], c[j, d]); ch[d] = max(ch[d], c[j, d])
        N[k, 0:3] = bl; N[k, 3:6] = bh; m = b - a
        if m <= leaf: I[k, 0] = a; I[k, 1] = m; continue
        best = 1e30; bd = -1; bs = 0
        for d in range(3):
            w = ch[d] - cl[d]
            if w < 1e-7: continue
            s = B * .9999 / w; Bl = np.full((B, 3), 1e30, np.float32); Bh = np.full((B, 3), -1e30, np.float32); Bn = np.zeros(B, np.int64)
            for i in range(a, b):
                j = idx[i]; q = int((c[j, d] - cl[d]) * s); Bn[q] += 1
                for e in range(3): Bl[q, e] = min(Bl[q, e], lo[j, e]); Bh[q, e] = max(Bh[q, e], hi[j, e])
            R = np.zeros(B, np.float64); l = np.full(3, 1e30, np.float32); h = np.full(3, -1e30, np.float32); cnt = 0
            for q in range(B - 1, 0, -1):
                cnt += Bn[q]
                for e in range(3): l[e] = min(l[e], Bl[q, e]); h[e] = max(h[e], Bh[q, e])
                t = h - l; R[q] = cnt * (t[0] * t[1] + t[1] * t[2] + t[2] * t[0]) if cnt else 0.
            l = np.full(3, 1e30, np.float32); h = np.full(3, -1e30, np.float32); cnt = 0
            for q in range(B - 1):
                cnt += Bn[q]
                for e in range(3): l[e] = min(l[e], Bl[q, e]); h[e] = max(h[e], Bh[q, e])
                if cnt == 0 or cnt == m: continue
                t = h - l; co = cnt * (t[0] * t[1] + t[1] * t[2] + t[2] * t[0]) + R[q + 1]
                if co < best: best = co; bd = d; bs = q
        if bd < 0: mid = (a + b) // 2
        else:
            s = B * .9999 / (ch[bd] - cl[bd]); i = a; j = b - 1
            while i <= j:
                if int((c[idx[i], bd] - cl[bd]) * s) <= bs: i += 1
                else: t2 = idx[i]; idx[i] = idx[j]; idx[j] = t2; j -= 1
            mid = i
            if mid == a or mid == b: mid = (a + b) // 2
        l_ = used; used += 2; I[k, 0] = l_; I[k, 1] = 0; st.append((l_, a, mid)); st.append((l_ + 1, mid, b))
    return N[:used], I[:used], idx
def build(lo, hi, leaf=2):
    """-> nodes (m, 8) float32 with two child boxes folded in: see pack"""
    N, I, idx = _build(np.ascontiguousarray(lo, np.float32), np.ascontiguousarray(hi, np.float32), leaf); return pack(N, I), idx
def pack(N, I):
    """one 64-byte record per inner node holding both children's boxes: lo0 c0 | hi0 n0 | lo1 c1 | hi1 n1 (n>0: leaf with c = first)"""
    inner = np.flatnonzero(I[:, 1] == 0); new = np.full(len(N), -1, np.int32); new[inner] = np.arange(len(inner))
    if len(inner) == 0:                                            # a single leaf
        o = np.zeros((1, 16), np.float32); oi = o.view(np.int32); o[0, 0:3] = N[0, 0:3]; o[0, 4:7] = N[0, 3:6]; oi[0, 3] = I[0, 0]; oi[0, 7] = I[0, 1]; o[0, 8:11] = 1e30; o[0, 12:15] = -1e30; oi[0, 11] = 0; oi[0, 15] = 1; return o
    o = np.zeros((len(inner), 16), np.float32); oi = o.view(np.int32)
    for s in (0, 1):
        ch = I[inner, 0] + s; lf = I[ch, 1] > 0
        o[:, 8 * s:8 * s + 3] = N[ch, 0:3]; o[:, 8 * s + 4:8 * s + 7] = N[ch, 3:6]
        oi[:, 8 * s + 3] = np.where(lf, I[ch, 0], new[ch]); oi[:, 8 * s + 7] = np.where(lf, I[ch, 1], 0)
    return o
