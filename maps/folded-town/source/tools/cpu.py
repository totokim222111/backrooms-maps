"""cpu.py out.jpg cols WxHxSPP t...: the light of the film worked out on the processor, same formulas as gl/render.glsl without the fine normal maps. for exposure and colour while the graphics card is taken"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(sys.path[0]); sys.argv, A = sys.argv[:1], sys.argv[1:]
import numpy as np, numba as nb; from PIL import Image, ImageDraw; from math import sqrt, exp, atan, cos, sin, log2, floor; import story as St, bake; from mats import NAMES, M as MT
J = nb.njit(cache=True, fastmath=True)
@J
def hit(ND, NI, TR, root, o, d, best, clear, anyh, st, iv, uv):
    sp = 1; st[0] = root; bi = -1
    for k in range(3): iv[k] = 1. / d[k] if abs(d[k]) > 1e-9 else 1e9
    while sp:
        sp -= 1; n = st[sp]
        for s in (0, 1):
            t0 = 0.; t1 = best
            for k in range(3):
                a = (ND[n, 8 * s + k] - o[k]) * iv[k]; b = (ND[n, 8 * s + 4 + k] - o[k]) * iv[k]
                if a > b: a, b = b, a
                if a > t0: t0 = a
                if b < t1: t1 = b
            if t0 > t1: continue
            c = NI[n, 8 * s + 3]; q = NI[n, 8 * s + 7]
            if q == 0: st[sp] = c; sp += 1; continue
            for i in range(c, c + q):
                if clear and TR[i, 3] > .5: continue
                ax = TR[i, 4]; ay = TR[i, 5]; az = TR[i, 6]; bx = TR[i, 8]; by = TR[i, 9]; bz = TR[i, 10]; px = d[1] * bz - d[2] * by; py = d[2] * bx - d[0] * bz; pz = d[0] * by - d[1] * bx; de = ax * px + ay * py + az * pz
                if abs(de) < 1e-12: continue
                f = 1. / de; sx = o[0] - TR[i, 0]; sy = o[1] - TR[i, 1]; sz = o[2] - TR[i, 2]; a = f * (sx * px + sy * py + sz * pz)
                if a < 0 or a > 1: continue
                qx = sy * az - sz * ay; qy = sz * ax - sx * az; qz = sx * ay - sy * ax; b = f * (d[0] * qx + d[1] * qy + d[2] * qz)
                if b < 0 or a + b > 1: continue
                t = f * (bx * qx + by * qy + bz * qz)
                if 1e-4 < t < best:
                    best = t; bi = i; uv[0] = a; uv[1] = b
                    if anyh: return best, bi
    return best, bi
@J
def trace(W, o, d, best, clear, skip, anyh, B):
    ND, NI, TR, IV, RO, LO, HI, FL = W; st, iv, uv, u2, lo, ld = B; bi = -1; bk = -1
    for k in range(len(RO)):
        if FL[k] & skip: continue
        t0 = 0.; t1 = best
        for e in range(3):
            if abs(d[e]) < 1e-9:
                if o[e] < LO[k, e] or o[e] > HI[k, e]: t1 = -1.
                continue
            u = (LO[k, e] - o[e]) / d[e]; v = (HI[k, e] - o[e]) / d[e]
            if u > v: u, v = v, u
            if u > t0: t0 = u
            if v < t1: t1 = v
        if t0 > t1: continue
        for e in range(3): lo[e] = IV[k, e, 0] * o[0] + IV[k, e, 1] * o[1] + IV[k, e, 2] * o[2] + IV[k, e, 3]; ld[e] = IV[k, e, 0] * d[0] + IV[k, e, 1] * d[1] + IV[k, e, 2] * d[2]
        t, r = hit(ND, NI, TR, RO[k], lo, ld, best, clear, anyh, st, iv, u2)
        if r >= 0:
            best = t; bi = r; bk = k; uv[0] = u2[0]; uv[1] = u2[1]
            if anyh: return best, bi, bk
    return best, bi, bk
@J
def texel(TX, lay, u, v, lod, out):
    l = int(min(max(lod - 2., 0.), 6.) + .5); N = 512 >> l; off = 0
    for i in range(l): off += (512 >> i) ** 2
    x = (u - floor(u)) * N - .5; y = (v - floor(v)) * N - .5; x0 = int(floor(x)); y0 = int(floor(y)); fx = x - x0; fy = y - y0
    for c in range(4):
        a = TX[lay, off + (y0 % N) * N + x0 % N, c]; b = TX[lay, off + (y0 % N) * N + (x0 + 1) % N, c]; e = TX[lay, off + ((y0 + 1) % N) * N + x0 % N, c]; g = TX[lay, off + ((y0 + 1) % N) * N + (x0 + 1) % N, c]; out[c] = ((a * (1 - fx) + b * fx) * (1 - fy) + (e * (1 - fx) + g * fx) * fy) / 255.
@J
def lin(c): return c * (c * (c * .305306011 + .682171111) + .012522878)
@J
def surf(W, G, o, d, t, tri, k, uv, lodk, S, tm):
    TR = W[2]; IV = W[3]; IX, VN, VC, VU, BK, MAT, EMK, TX, FW, EM, TI, PW = G; b0 = 1 - uv[0] - uv[1]; b1 = uv[0]; b2 = uv[1]; i, j, l = IX[tri, 0], IX[tri, 1], IX[tri, 2]; m = IX[tri, 3]; gx = TR[tri, 5] * TR[tri, 10] - TR[tri, 6] * TR[tri, 9]; gy = TR[tri, 6] * TR[tri, 8] - TR[tri, 4] * TR[tri, 10]; gz = TR[tri, 4] * TR[tri, 9] - TR[tri, 5] * TR[tri, 8]; ar = sqrt(gx * gx + gy * gy + gz * gz) + 1e-20
    na = 0.; ga = 0.
    for e in range(3):
        S[e] = o[e] + d[e] * t; nx = 0.
        for q in range(3): nx += IV[k, q, e] * (VN[i, q] * b0 + VN[j, q] * b1 + VN[l, q] * b2)
        S[3 + e] = nx; na += nx * nx; S[6 + e] = IV[k, 0, e] * gx + IV[k, 1, e] * gy + IV[k, 2, e] * gz; ga += S[6 + e] ** 2
    na = 1 / sqrt(na + 1e-20); ga = 1 / sqrt(ga + 1e-20); dn = 0.; dr = 0.
    for e in range(3): S[3 + e] *= na; S[6 + e] *= ga; dn += S[3 + e] * S[6 + e]; dr += S[6 + e] * d[e]
    if dn < 0:
        dr = -dr
        for e in range(3): S[6 + e] = -S[6 + e]
    if dr > 0:
        for e in range(3): S[6 + e] = -S[6 + e]; S[3 + e] = -S[3 + e]
    u = VU[i, 0] * b0 + VU[j, 0] * b1 + VU[l, 0] * b2; v = VU[i, 1] * b0 + VU[j, 1] * b1 + VU[l, 1] * b2; de = (VU[j, 0] - VU[i, 0]) * (VU[l, 1] - VU[i, 1]) - (VU[j, 1] - VU[i, 1]) * (VU[l, 0] - VU[i, 0]); Q = MAT[m]; ti = 1. if .2 < Q[3] < .8 else 0.
    ems = Q[12] + Q[13] + Q[14]
    for e in range(3): col = VC[i, e] * b0 + VC[j, e] * b1 + VC[l, e] * b2; S[9 + e] = Q[8 + e] * col * (1. if ti > 0 else TI[k, e]); S[12 + e] = Q[12 + e]; S[26 + e] = col
    S[15] = Q[3]; S[16] = Q[4]; S[17] = Q[5]; S[18] = Q[6]; S[19] = Q[7]; S[20] = 1.; S[24] = EM[k]; S[21] = b0; S[22] = b1; S[23] = b2; S[29] = u; S[30] = v
    if Q[0] >= 0:
        s = Q[2]; tx = 2048. / s if s > 0 else 2048. * sqrt(abs(de) / ar); lod = log2(max(lodk * t * tx / max(.12, sqrt(abs(dr))), 1e-3)); texel(TX, int(Q[0]), u / s if s > 0 else u, v / s if s > 0 else v, lod, tm); S[20] = tm[3]
        for e in range(3): c = lin(tm[e]); S[9 + e] *= c; S[12 + e] *= c if ems > 0 else 1.
    elif ems > 0:
        for e in range(3): S[12 + e] *= S[26 + e]; S[9 + e] = .1
    return m
@J
def sky(x, y, z, P, out):
    h = min(max(z, -1.), 1.); a = min(max(h * 1.15 + .05, 0.), 1.) ** .55; q = min(max(-h / .35, 0.), 1.); q = q * q * (3 - 2 * q); l = sqrt(x * x + y * y + 1e-6); w = max((x * P[6] + y * P[7] + .001 * P[8]) / l, 0.); w = .30 * w * w * exp(-abs(h - .02) * 9.); g = (.95, .42, .20)
    for e in range(3): c = P[3 + e] * (1 - a) + P[e] * a; c = c * (1 - q) + P[3 + e] * .55 * q; out[e] = (c + g[e] * w) * P[9]
@J
def mist(d, P, out):
    sky(d[0], d[1], abs(d[2]), P, out)
    for e in range(3): out[e] = out[e] * .8 * P[10] + P[11 + e]
@J
def shape(L, i, x, y, z):
    k = L[i, 7]
    if k < .5: return 1.
    c = -(x * L[i, 8] + y * L[i, 9] + z * L[i, 10]); return min(max(c * 1.1 + .06, 0.), 1.) if k < 1.5 else max(c, 0.) ** 26 + .02 * max(c, 0.)
@J
def halo(L, o, d, tm, fog, hk, out):
    out[:] = 0
    for i in range(len(L)):
        x = L[i, 0] - o[0]; y = L[i, 1] - o[1]; z = L[i, 2] - o[2]; b = x * d[0] + y * d[1] + z * d[2]; h2 = max(x * x + y * y + z * z - b * b, .012)
        if h2 > L[i, 3] or b < -20: continue
        h = sqrt(h2); A = (atan((tm - b) / h) + atan(b / h)) / h; c = min(max(b, 0.), tm); x -= d[0] * c; y -= d[1] * c; z -= d[2] * c; l = 1 / sqrt(x * x + y * y + z * z + 1e-12); s = 1. if L[i, 7] < .5 else .22 + .78 * shape(L, i, x * l, y * l, z * l); A *= s * exp(-max(b, 0.) * fog) * max(1 - h2 / L[i, 3], 0.) * fog * .055 * hk
        for e in range(3): out[e] += L[i, 4 + e] * A
@J
def lamps(W, L, S, d, shadow, B, D, SP, o, w):
    D[:] = 0; SP[:] = 0; T = 0.; k = -1; a = max(S[15] ** 2, .02); a2 = a * a; ci = max(-(S[3] * d[0] + S[4] * d[1] + S[5] * d[2]), .05); wk = 0.; b0 = b1 = b2 = s0 = s1 = s2 = 0.; u = np.random.random()
    for i in range(len(L)):
        x = L[i, 0] - S[0]; y = L[i, 1] - S[1]; z = L[i, 2] - S[2]; l2 = x * x + y * y + z * z
        if l2 > L[i, 3]: continue
        l = 1 / sqrt(l2); x *= l; y *= l; z *= l; n = S[3] * x + S[4] * y + S[5] * z
        if n <= 0 or S[6] * x + S[7] * y + S[8] * z <= 0: continue
        cut = 1 - l2 / L[i, 3]; I = shape(L, i, x, y, z) * cut * cut / max(l2, .03) * n; hx = x - d[0]; hy = y - d[1]; hz = z - d[2]; l = 1 / sqrt(hx * hx + hy * hy + hz * hz + 1e-12); nh = max((S[3] * hx + S[4] * hy + S[5] * hz) * l, 0.); q = nh * nh * (a2 - 1) + 1; f = S[16] + (1 - S[16]) * (1 - max((hx * x + hy * y + hz * z) * l, 0.)) ** 5; g = min(a2 / (3.14159265 * q * q) * .25 / max(ci * max(n, .15), .06), 60.) * f; p = I * (L[i, 4] * (S[9] * .32 + .02 + g) * .3 + L[i, 5] * (S[10] * .32 + .02 + g) * .6 + L[i, 6] * (S[11] * .32 + .02 + g) * .1)
        if p <= 0: continue
        T += p
        if u * T < p: k = i; wk = p; b0 = L[i, 4] * I; b1 = L[i, 5] * I; b2 = L[i, 6] * I; s0 = b0 * g; s1 = b1 * g; s2 = b2 * g; u = u * T / p
        else: u = (u * T - p) / max(T - p, 1e-9)
        u = min(max(u, 0.), .99999)
    if k < 0: return
    if shadow:
        l = 0.
        for e in range(3): o[e] = S[e] + S[6 + e] * .004; w[e] = L[k, e] + (np.random.random() * 2 - 1) * L[k, 11] - o[e]; l += w[e] * w[e]
        l = sqrt(l)
        for e in range(3): w[e] /= l
        if trace(W, o, w, l - .30, True, 2, True, B)[1] >= 0: return
    f = T / wk; D[0] = b0 * f; D[1] = b1 * f; D[2] = b2 * f; SP[0] = s0 * f; SP[1] = s1 * f; SP[2] = s2 * f
@J
def baked(W, G, S, tri, k, full, out):
    out[:] = 0
    if not W[7][k] & 16: return
    IX = G[0]; BK = G[4]; em = G[9][k]; pw = G[11][k]
    for e in range(3):
        a = 0.; b = 0.; c = 0.
        for q in range(3): v = IX[tri, q]; a += BK[v, 0, e] * S[21 + q]; b += BK[v, 1, e] * S[21 + q]; c += BK[v, 2, e] * S[21 + q]
        cl = (.5 if e == 0 else 1.32 if e == 1 else 4.) if W[7][k] & 32 else 1.; out[e] = a * em + (b + (c if full else 0.)) * pw * cl
@J
def find(W, G, o, d, skip, lod, S, B, tm):
    for _ in range(6):
        t, i, k = trace(W, o, d, 400., True, skip, False, B)
        if i < 0: return 0., -1, -1, 0
        m = surf(W, G, o, d, t, i, k, B[2], lod, S, tm)
        if S[20] < .5:
            for e in range(3): o[e] = S[e] + d[e] * .002
            continue
        return t, i, k, m
    return 0., -1, -1, 0
@J
def cosw(n0, n1, n2, d):
    s = 1. if n2 >= 0 else -1.; a = -1. / (s + n2); b = n0 * n1 * a; p = 6.2831853 * np.random.random(); r = np.random.random(); x = sqrt(r) * cos(p); y = sqrt(r) * sin(p); z = sqrt(1 - r); d[0] = (1 + s * n0 * n0 * a) * x + b * y + n0 * z; d[1] = s * b * x + (s + n1 * n1 * a) * y + n1 * z; d[2] = -s * n0 * x - n1 * y + n2 * z
@J
def second(W, G, L, P, o, d, S, B, tm, X, out):
    fog = P[14]; ox, oy, oz = o[0], o[1], o[2]; t, i, k, m = find(W, G, o, d, 8, .006, S, B, tm)
    if i < 0: sky(d[0], d[1], d[2], P, out); return
    X[7][0] = ox; X[7][1] = oy; X[7][2] = oz; t = sqrt((S[0] - ox) ** 2 + (S[1] - oy) ** 2 + (S[2] - oz) ** 2); baked(W, G, S, i, k, True, X[0]); sky(S[3], S[4], S[5], P, X[1]); mist(d, P, X[2]); halo(L, X[7], d, t, fog, P[18], X[3]); a = exp(-t * fog); g = G[6][m]; em = S[12] + S[13] + S[14] > .01; X[4][:] = 0
    if not W[7][k] & 16: lamps(W, L, S, d, False, B, X[4], X[5], X[6], X[8])
    for e in range(3):
        c = (X[0][e] + X[4][e] + X[1][e] * .5 * P[10] + P[15 + e] * 1.9) * S[9 + e] / 3.14159265; gl = S[12 + e] * g[0] * S[24]; c += gl if g[1] > .5 else min(gl, 2.) if em else 0.; out[e] = min(c * a + X[2][e] * (1 - a) + X[3][e], 8.)
@J
def wet(S, g):
    if .5 < g[3] < 1.5:
        w = noise(S[29] * 3 + 31.7, S[30] * 3 + 12.9) * .8; a = noise(S[29] * .55, S[30] * .55) * .46 + noise(S[29] * 1.4 + 9.3 + w, S[30] * 1.4 + 4.1 + w) * .32 + noise(S[29] * 5.1 + 3.3, S[30] * 5.1 + 7.7) * .22; k = min(max((a - .40) / .34, 0.), 1.); k = k * k * (3 - 2 * k); q = sqrt(k); S[15] = .36 * (1 - q) + .05 * q; f = .92 - .32 * k
        for e in range(3): S[9 + e] *= f
@J
def h2(x, y): n = (x * 374761393 + y * 668265263) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
@J
def noise(x, y): i = int(floor(x)); j = int(floor(y)); fx = x - i; fy = y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); return (h2(i, j) * (1 - fx) + h2(i + 1, j) * fx) * (1 - fy) + (h2(i, j + 1) * (1 - fx) + h2(i + 1, j + 1) * fx) * fy
@nb.njit(parallel=True, cache=True, fastmath=True)
def render(W, G, L, P, w, h, spp, cp, cx, cy, cz, tx, out):
    fog = P[14]
    for j in nb.prange(h):
        B = (np.empty(96, np.int32), np.empty(3), np.empty(2), np.empty(2), np.empty(3), np.empty(3)); S = np.zeros(32); Z = np.zeros(32); tm = np.empty(4); X = np.zeros((9, 3)); o = np.empty(3); d = np.empty(3); D = np.empty(3); SP = np.empty(3); q = np.empty(3); r = np.empty(3); V = np.empty(3); U = np.empty(3); Y = np.empty(3); lit = np.empty(3); ro = np.zeros((2, 3)); rd = np.zeros((2, 3)); rw = np.zeros((2, 3))
        for i in range(w):
            for _ in range(spp):
                a = ((i + np.random.random()) / w * 2 - 1) * tx; b = (1 - (j + np.random.random()) / h * 2) * tx * h / w; l = 0.
                for e in range(3): o[e] = cp[e]; d[e] = cz[e] + cx[e] * a + cy[e] * b; l += d[e] * d[e]
                l = 1 / sqrt(l); C0 = C1 = C2 = 0.; T0 = T1 = T2 = 1.; mir = False; rw[:] = 0; dist = 0.
                for e in range(3): d[e] *= l
                for _b in range(14):
                    t, tri, k = trace(W, o, d, 400., False, 4, False, B); mist(d, P, U); halo(L, o, d, t, fog, P[18], V); a = exp(-t * fog); C0 += T0 * (U[0] * (1 - a) + V[0]); C1 += T1 * (U[1] * (1 - a) + V[1]); C2 += T2 * (U[2] * (1 - a) + V[2]); T0 *= a; T1 *= a; T2 *= a; dist += t
                    if tri < 0: sky(d[0], d[1], d[2], P, U); C0 += T0 * U[0]; C1 += T1 * U[1]; C2 += T2 * U[2]; break
                    m = surf(W, G, o, d, t, tri, k, B[2], 2 * tx / w * .62, S, tm); g = G[6][m]
                    if S[20] < .98 and (np.random.random() > S[20] if S[19] > 2.5 else S[20] < .5):
                        for e in range(3): o[e] = S[e] + d[e] * .0015
                        continue
                    if .5 < S[19] < 1.5:
                        dn = d[0] * S[6] + d[1] * S[7] + d[2] * S[8]; F = .04 + .96 * (1 - max(-dn, 0.)) ** 5
                        if not mir:
                            mir = True; rw[0, 0] = T0 * F * 1.5; rw[0, 1] = T1 * F * 1.5; rw[0, 2] = T2 * F * 1.5
                            for e in range(3): ro[0, e] = S[e] + S[6 + e] * .003; rd[0, e] = d[e] - 2 * dn * S[6 + e]
                        F = 1 - min(F * 1.5, .9); T0 *= F * S[9]; T1 *= F * S[10]; T2 *= F * S[11]
                        for e in range(3): o[e] = S[e] + d[e] * .002
                        continue
                    wet(S, g); em = S[12] + S[13] + S[14] > .01; ci = max(-(S[3] * d[0] + S[4] * d[1] + S[5] * d[2]), .02); metal = S[18] > .5; c5 = (1 - ci) ** 5
                    for e in range(3): Y[e] = S[12 + e] * g[0] * S[24] * ((.5 if e == 0 else 1.32 if e == 1 else 4.) if g[1] < .5 and W[7][k] & 32 else 1.)
                    if not em or g[1] > .5:
                        lamps(W, L, S, d, True, B, D, SP, q, r); baked(W, G, S, tri, k, False, lit)
                        for e in range(3): q[e] = S[e] + S[6 + e] * .004
                        cosw(S[3], S[4], S[5], r); dn = r[0] * S[6] + r[1] * S[7] + r[2] * S[8]
                        if dn < 0:
                            for e in range(3): r[e] -= 2 * dn * S[6 + e]
                        t2, t_, k2, m2 = find(W, G, q, r, 2, .02, Z, B, tm)
                        if t_ < 0:
                            sky(r[0], r[1], r[2], P, U)
                            for e in range(3): lit[e] += U[e] * 3.14159265
                        else:
                            a = sqrt((Z[0] - S[0]) ** 2 + (Z[1] - S[1]) ** 2 + (Z[2] - S[2]) ** 2); af = 1 - exp(-a * .22); a = exp(-a * fog); sky(Z[3], Z[4], Z[5], P, U); mist(r, P, X[1]); own = not (k2 != k or not W[7][k] & 16); baked(W, G, Z, t_, k2, True, X[0]); ge = G[6][m2]
                            for e in range(3):
                                c = U[e] * .30 * P[10] * Z[9 + e] + P[15 + e] * af
                                if not own: c += X[0][e] * Z[9 + e] / 3.14159265 + (min(Z[12 + e] * ge[0] * Z[24], 12.) if ge[1] > .5 else 0.)
                                lit[e] += (c * a + X[1][e] * (1 - a)) * 3.14159265
                        refl = S[17] > .5 and not (mir and not metal and dist > 25.)
                        for e in range(3):
                            F0 = min(S[9 + e] * 1.05, 1.) if metal else S[16]; F = F0 + (max(1 - S[15], F0) - F0) * c5; Y[e] += S[9 + e] * (lit[e] + D[e]) / 3.14159265 * (.15 if metal else 1 - F) + SP[e] * (S[9 + e] if metal else 1.)
                            if refl: rw[1, e] = F
                            else: Y[e] += F * lit[e] / 3.14159265 * .6
                        if refl:
                            rw[1, 0] *= T0; rw[1, 1] *= T1; rw[1, 2] *= T2; a = S[15] ** 2; ph = 6.2831853 * np.random.random(); u = np.random.random(); ct = sqrt((1 - u) / (1 + (a * a - 1) * u)); sn = sqrt(max(0., 1 - ct * ct)); n0, n1, n2 = S[3], S[4], S[5]; s = 1. if n2 >= 0 else -1.; aa = -1. / (s + n2); bb = n0 * n1 * aa; x = sn * cos(ph); y = sn * sin(ph); hx = (1 + s * n0 * n0 * aa) * x + bb * y + n0 * ct; hy = s * bb * x + (s + n1 * n1 * aa) * y + n1 * ct; hz = -s * n0 * x - n1 * y + n2 * ct; dn = d[0] * hx + d[1] * hy + d[2] * hz; x = d[0] - 2 * dn * hx; y = d[1] - 2 * dn * hy; z = d[2] - 2 * dn * hz; dn = x * S[6] + y * S[7] + z * S[8]
                            if dn < 0: x -= 2 * dn * S[6]; y -= 2 * dn * S[7]; z -= 2 * dn * S[8]
                            rd[1, 0] = x; rd[1, 1] = y; rd[1, 2] = z
                            for e in range(3): ro[1, e] = S[e] + S[6 + e] * .004
                    C0 += T0 * Y[0]; C1 += T1 * Y[1]; C2 += T2 * Y[2]; break
                for z_ in range(2):
                    if rw[z_, 0] + rw[z_, 1] + rw[z_, 2] > 1e-3:
                        for e in range(3): q[e] = ro[z_, e]; r[e] = rd[z_, e]
                        second(W, G, L, P, q, r, Z, B, tm, X, V); C0 += rw[z_, 0] * V[0]; C1 += rw[z_, 1] * V[1]; C2 += rw[z_, 2] * V[2]
                out[j, i, 0] += min(C0, 60.) / spp; out[j, i, 1] += min(C1, 60.) / spp; out[j, i, 2] += min(C2, 60.) / spp
def un9(c): return np.stack([c & 511, (c >> 9) & 511, (c >> 18) & 511], -1).astype('f4') * np.exp2((c >> 27).astype('f4') - 24)[..., None]
def octd(e): q = np.ascontiguousarray(e).view('i2').reshape(-1, 2).astype('f4') / 32767; n = np.concatenate([q, 1 - np.abs(q).sum(1, keepdims=True)], 1); t = np.maximum(-n[:, 2], 0)[:, None]; n[:, :2] += np.where(n[:, :2] >= 0, -t, t); return n / np.linalg.norm(n, axis=1, keepdims=True)
def pyramid():
    f = 'data/tex512.npy'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime('tex/color.npy'): return np.load(f)
    A = np.load('tex/color.npy', mmap_mode='r'); O = []
    for a in A:
        a = np.asarray(a).reshape(512, 4, 512, 4, 4).mean((1, 3)).astype('f4'); L = []
        for _ in range(7): L.append(a.reshape(-1, 4)); n = len(a) // 2; a = a.reshape(n, 2, n, 2, 4).mean((1, 3))
        O.append(np.concatenate(L))
    O = np.round(np.stack(O)).astype('u1'); np.save(f, O); return O
class World:
    def __init__(s, names):
        s.R = {}; nd, tr, ix, vn, vc, vu, bk = ([] for _ in range(7)); a = b = v0 = 0; s.lit = {}
        for n in names:
            z = np.load(bake.pack_file(n)); N = z['nodes'].copy(); O = N.view('i4'); v = z['v']; x = z['ix'].astype('i8')
            for q in (0, 8): lf = O[:, q + 7] > 0; O[:, q + 3] += np.where(lf, b, a).astype('i4')
            s.R[n] = (a, z['lo'], z['hi']); x[:, :3] += v0; x[:, 3] &= 0xffff; l = f'data/{n}.light.npy'; l = np.load(l) if os.path.exists(l) else np.zeros((0, 3), 'u4'); s.lit[n] = len(l) == len(v); bk.append(un9(l) if s.lit[n] else np.zeros((len(v), 3, 3), 'f4')); nd.append(N); tr.append(z['tris']); ix.append(x.astype('i4')); vn.append(octd(v[:, 0])); c = v[:, 1]; vc.append(np.stack([c & 1023, (c >> 10) & 1023, (c >> 20) & 1023], -1).astype('f4') / 1023 * 4); vu.append(np.ascontiguousarray(v[:, 2:]).view('f4').reshape(-1, 2)); a += len(N); b += len(z['tris']); v0 += len(v)
        s.ND = np.concatenate(nd); s.NI = s.ND.view('i4').copy(); s.TR = np.concatenate(tr); K = np.concatenate; mb = np.zeros((len(NAMES), 16), 'f4'); ek = np.zeros((len(NAMES), 4), 'f4')
        for i, n in enumerate(NAMES): q = MT[n]; mb[i] = [q['tex'], q['nrm'], q['s'], q['rough'], q['f0'], q['refl'], q['metal'], q['kind'], *q['c'], -1, *q['emis'], 0]; ek[i] = [q['gain'], q['area'], q['two'], q['sp']]
        s.G = (K(ix), K(vn), K(vc), K(vu), K(bk), mb, ek, pyramid())
    def raw(s, t, w=480, h=270, spp=4):
        I, LP = St.things(t); I = [i for i in I if i[0] in s.R]; k = St.look(t); X = dict(q.split('=') for q in os.environ.get('TRY', '').split()); f_ = lambda n: float(X.get(n, 1)); k['fog'] *= f_('fog'); k['fov'] = float(np.degrees(2 * np.arctan(np.tan(np.radians(k['fov'] / 2)) * f_('nar')))); k['expo'] *= f_('expo'); k['skyK'] *= f_('sky'); k['amb'] = tuple(np.array(k['amb']) * f_('amb')); LP = np.array(LP, 'f8').reshape(-1, 12); LP[:, 4:7] *= f_('lamp'); F = np.array([i[1][:3] for i in I]); IV = np.array([np.linalg.inv(i[1])[:3] for i in I]); lo, hi = [], []
        for i in I: r = s.R[i[0]]; c = (r[1] + r[2]) / 2; e = (r[2] - r[1]) / 2; c = i[1][:3, :3] @ c + i[1][:3, 3]; e = np.abs(i[1][:3, :3]) @ e + .01; lo.append(c - e); hi.append(c + e)
        W = (s.ND, s.NI, s.TR, IV, np.array([s.R[i[0]][0] for i in I]), np.array(lo), np.array(hi), np.array([i[2] for i in I], 'i8')); G = s.G + (F, np.array([i[3] for i in I], 'f8') * f_('win'), np.array([i[4] if len(i) > 4 else (1, 1, 1) for i in I], 'f8'), np.array([i[5] if len(i) > 5 else 1. for i in I], 'f8') * f_('lamp')); sun = np.array((-.9, .43, 0.)); sun /= np.linalg.norm(sun)
        P = np.array([*k.get('sk0', (.030, .055, .135)), *k.get('sk1', (.105, .130, .200)), *sun, k['skyK'], k['skA'], *k['amb'], k['fog'], *(np.array(k['fill']) * f_('fill')), k['halk'] * f_('halk')], 'f8'); p, x, y, z = St.cam(t); o = np.zeros((h, w, 3)); render(W, G, np.asarray(LP, 'f8').reshape(-1, 12), P, w, h, spp, *(np.asarray(q, 'f8') for q in (p, x, y, z)), np.tan(np.radians(k['fov'] / 2)), o); return o, k
def post(o, expo, clean=True):
    import cv2; h, w = o.shape[:2]; o = o.astype('f4'); b = np.zeros_like(o); a = o
    for i in range(1, 6): a = cv2.resize(a, (max(w >> i, 1), max(h >> i, 1)), interpolation=cv2.INTER_AREA); b += cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR) / 5
    o = o * .9 + b * .1; y, x = np.mgrid[:h, :w]; r2 = ((x + .5) / w - .5) ** 2 + ((y + .5) / h - .5) ** 2; o = o * expo * (1 - r2 * .62)[..., None]; A1 = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]]); B1 = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]]); q = o @ A1.T; q = q * (q + .0245786) - .000090537, q * (.983729 * q + .4329510) + .238081; o = np.clip((q[0] / q[1]) @ B1.T, 0, 1) ** (1 / 2.2); y = o @ np.array([.3, .59, .11]); o = y[..., None] + (o - y[..., None]) * 1.06; o = (np.clip(o, 0, 1) * 255).astype('u1'); return cv2.fastNlMeansDenoisingColored(o, None, 4, 6, 5, 11) if clean else o
if __name__ == '__main__':
    t0 = time.time(); T = [float(q) for q in A[3:]]; w, h, spp = (int(q) for q in A[2].split('x')); W = World(sorted({n for t in T for n in St.names(t) if n not in St.HAVE})); print('loaded', round(time.time() - t0, 1), 's; no light yet:', [n for n, v in W.lit.items() if not v], flush=True); c = int(A[1]); s = Image.new('RGB', (w * c, h * -(-len(T) // c)))
    for i, t in enumerate(T): t1 = time.time(); o, k = W.raw(t, w, h, spp); np.save(f'log/raw_{t:g}.npy', o.astype('f4')); im = Image.fromarray(post(o, k['expo'])); ImageDraw.Draw(im).text((6, 4), f'{t:g}s expo {k["expo"]:.2f}', fill=(255, 255, 0)); s.paste(im, (w * (i % c), h * (i // c))); y = o @ np.array([.3, .59, .11]); print(f'{t:g}s light: middle {np.median(y):.4f} mean {y.mean():.4f} top {np.percentile(y, 99):.3f}', round(time.time() - t1, 1), 's', flush=True); s.save(A[0], quality=90)
