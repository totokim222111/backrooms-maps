"""light.py: light that falls on every corner of a mesh, worked out on the processor (numba). Metres, z up.
bake(v, i, alb, emi, p, n, ...) -> light at the places p with normals n; a surface of colour c then sends out c*light. Rays that leave the mesh see the sky, rays that go down meet the ground (z = 0)"""
import numpy as np, numba as nb, time
from math import sqrt
@nb.njit(cache=True)
def _build(lo, hi, ce, L, C, idx):
    """boxes of a tree: L (k, 8) = low, high, first or left, count (0 = branch)"""
    n = len(idx); st = np.empty((128, 3), np.int64); sp = 1; st[0] = (0, 0, n); top = 1; B = 16; bl = np.empty((B, 3)); bh = np.empty((B, 3)); bn = np.empty(B, np.int64); rA = np.empty(B); rn = np.empty(B, np.int64)
    while sp > 0:
        sp -= 1; k, a, b = st[sp]; l = np.full(3, 1e30); h = np.full(3, -1e30); cl = np.full(3, 1e30); ch = np.full(3, -1e30)
        for j in range(a, b):
            q = idx[j]
            for e in range(3): l[e] = min(l[e], lo[q, e]); h[e] = max(h[e], hi[q, e]); cl[e] = min(cl[e], ce[q, e]); ch[e] = max(ch[e], ce[q, e])
        for e in range(3): L[k, e] = l[e]; L[k, 3 + e] = h[e]
        m = b - a; C[k, 0] = a; C[k, 1] = m
        if m <= 4: continue
        best = 1e30; ax = -1; cut = 0
        for e in range(3):
            w = ch[e] - cl[e]
            if w < 1e-9: continue
            bl[:] = 1e30; bh[:] = -1e30; bn[:] = 0
            for j in range(a, b):
                q = idx[j]; s = min(int((ce[q, e] - cl[e]) / w * B), B - 1); bn[s] += 1
                for f in range(3): bl[s, f] = min(bl[s, f], lo[q, f]); bh[s, f] = max(bh[s, f], hi[q, f])
            l[:] = 1e30; h[:] = -1e30; c = 0
            for s in range(B - 1, 0, -1):
                for f in range(3): l[f] = min(l[f], bl[s, f]); h[f] = max(h[f], bh[s, f])
                c += bn[s]; x, y, z = h[0] - l[0], h[1] - l[1], h[2] - l[2]; rA[s] = (x * y + y * z + z * x) if c else 0; rn[s] = c
            l[:] = 1e30; h[:] = -1e30; c = 0
            for s in range(B - 1):
                for f in range(3): l[f] = min(l[f], bl[s, f]); h[f] = max(h[f], bh[s, f])
                c += bn[s]
                if c == 0 or rn[s + 1] == 0: continue
                x, y, z = h[0] - l[0], h[1] - l[1], h[2] - l[2]; v = (x * y + y * z + z * x) * c + rA[s + 1] * rn[s + 1]
                if v < best: best = v; ax = e; cut = s
        if ax < 0: mid = (a + b) // 2
        else:
            w = ch[ax] - cl[ax]; i = a; j = b - 1
            while i <= j:
                if min(int((ce[idx[i], ax] - cl[ax]) / w * B), B - 1) <= cut: i += 1
                else: t = idx[i]; idx[i] = idx[j]; idx[j] = t; j -= 1
            mid = i
            if mid == a or mid == b: mid = (a + b) // 2
        C[k, 0] = top; C[k, 1] = 0; st[sp] = (top, a, mid); st[sp + 1] = (top + 1, mid, b); sp += 2; top += 2
    return top
class World:
    def __init__(s, v, i):
        v = np.asarray(v, 'f8'); i = np.asarray(i, 'i8'); T = v[i]; lo, hi = T.min(1), T.max(1); idx = np.arange(len(i)); L = np.empty((2 * len(i) + 1, 6), 'f4'); C = np.empty((2 * len(i) + 1, 2), 'i4'); k = _build(lo, hi, (lo + hi) / 2, L, C, idx); T = T[idx]; L[:k, :3] -= 1e-5; L[:k, 3:] += 1e-5
        s.L, s.C, s.o = L[:k].copy(), C[:k].copy(), idx.astype('i4'); s.T = np.concatenate([T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]], 1).astype('f4')
    def t(s): return s.L, s.C, s.o, s.T
@nb.njit(cache=True, fastmath=True)
def hit(L, C, O, T, ox, oy, oz, dx, dy, dz, tm, anyhit, st):
    """-> distance, triangle (-1: none), u, v"""
    ix = 1 / dx if abs(dx) > 1e-12 else 1e12; iy = 1 / dy if abs(dy) > 1e-12 else 1e12; iz = 1 / dz if abs(dz) > 1e-12 else 1e12; sp = 1; st[0] = 0; best = -1; bu = 0.; bv = 0.
    while sp > 0:
        sp -= 1; k = st[sp]
        while True:
            m = C[k, 1]; a = C[k, 0]
            if m > 0:
                for j in range(a, a + m):
                    e1x, e1y, e1z, e2x, e2y, e2z = T[j, 3], T[j, 4], T[j, 5], T[j, 6], T[j, 7], T[j, 8]; px = dy * e2z - dz * e2y; py = dz * e2x - dx * e2z; pz = dx * e2y - dy * e2x; de = e1x * px + e1y * py + e1z * pz
                    if abs(de) < 1e-14: continue
                    f = 1 / de; sx = ox - T[j, 0]; sy = oy - T[j, 1]; sz = oz - T[j, 2]; u = f * (sx * px + sy * py + sz * pz)
                    if u < -1e-6 or u > 1.000001: continue
                    qx = sy * e1z - sz * e1y; qy = sz * e1x - sx * e1z; qz = sx * e1y - sy * e1x; v = f * (dx * qx + dy * qy + dz * qz)
                    if v < -1e-6 or u + v > 1.000002: continue
                    t = f * (e2x * qx + e2y * qy + e2z * qz)
                    if t > 1e-5 and t < tm:
                        tm = t; best = O[j]; bu = u; bv = v
                        if anyhit: return tm, best, bu, bv
                break
            r = np.empty(0) if False else None; ta = tb = 1e30
            for c in range(2):
                q = a + c; x1 = (L[q, 0] - ox) * ix; x2 = (L[q, 3] - ox) * ix; y1 = (L[q, 1] - oy) * iy; y2 = (L[q, 4] - oy) * iy; z1 = (L[q, 2] - oz) * iz; z2 = (L[q, 5] - oz) * iz
                n = max(min(x1, x2), min(y1, y2), min(z1, z2), 0.); f = min(max(x1, x2), max(y1, y2), max(z1, z2), tm)
                if n <= f:
                    if c == 0: ta = n
                    else: tb = n
            if ta > 1e29 and tb > 1e29: break
            if ta <= tb:
                if tb < 1e29: st[sp] = a + 1; sp += 1
                k = a
            else:
                if ta < 1e29: st[sp] = a; sp += 1
                k = a + 1
    return tm, best, bu, bv
@nb.njit(cache=True, fastmath=True)
def _sky(S, dx, dy, dz, c):
    h, w = S.shape[0], S.shape[1]; x = (np.arctan2(dx, dy) / 6.2831853 + .5) * w; y = np.arcsin(min(max(dz, 0.), 1.)) / 1.5707963 * h; i = int(x) % w; j = min(int(y), h - 1); return S[j, i, c]
@nb.njit(parallel=True, cache=True, fastmath=True)
def _gather(L, C, O, T, I, NG, alb, emi, thin, P, N, E, per, R, EM, cdf, sky, sun, suc, gz, ga, gE, first, seed, far):
    """one round: light at P from lamps, sky, sun and from what the surfaces already send back (E)"""
    out = np.zeros((len(P), 3), np.float32); bad = np.zeros(len(P), np.float32); ne = len(EM); lit = suc[0] + suc[1] + suc[2] > 0
    for c in nb.prange((len(P) + 63) // 64):
        np.random.seed(seed + c); st = np.empty(128, np.int64); X = np.zeros(3); A = np.zeros(3)
        for p in range(c * 64, min(len(P), c * 64 + 64)):
            nx, ny, nz = N[p]; s = 1. if nz >= 0 else -1.; a = -1. / (s + nz); b = nx * ny * a; t1x, t1y, t1z = 1 + s * nx * nx * a, s * b, -s * nx; t2x, t2y, t2z = b, s + ny * ny * a, -ny; X[:] = 0; nb_ = 0; o0, o1, o2 = P[p, 0] + nx * 3e-3, P[p, 1] + ny * 3e-3, P[p, 2] + nz * 3e-3; j0 = np.random.random()
            for r in range(R):
                u = (r + np.random.random()) / R; f = 6.2831853 * ((r * .61803399 + j0) % 1.); q = sqrt(u); x, y, z = q * np.cos(f), q * np.sin(f), sqrt(max(1 - u, 0.)); dx, dy, dz = t1x * x + t2x * y + nx * z, t1y * x + t2y * y + ny * z, t1z * x + t2z * y + nz * z; ox, oy, oz = o0, o1, o2; A[:] = 1.; go = 0
                while go < 8:
                    go += 1; t, k, bu, bv = hit(L, C, O, T, ox, oy, oz, dx, dy, dz, far, False, st); tg = (gz - oz) / dz if dz < -1e-6 and gz > -1e8 else 1e30
                    if k < 0 and tg > 1e29:
                        for e in range(3): X[e] += A[e] * _sky(sky, dx, dy, dz, e)
                        break
                    if tg < t and tg < 1e29 or k < 0:
                        for e in range(3): X[e] += A[e] * ga[e] * gE[e]
                        break
                    if thin[k] > 0: 
                        for e in range(3): A[e] *= alb[k, e] * thin[k]
                        ox += dx * (t + 1e-3); oy += dy * (t + 1e-3); oz += dz * (t + 1e-3); continue
                    em = emi[k, 0] + emi[k, 1] + emi[k, 2]; w = NG[k, 0] * dx + NG[k, 1] * dy + NG[k, 2] * dz
                    if em > 0:
                        if ne == 0 or go > 1:
                            for e in range(3): X[e] += A[e] * emi[k, e]
                        break
                    if w > 0: nb_ += 1; break
                    i0, i1, i2 = I[k, 0] % per, I[k, 1] % per, I[k, 2] % per; g = 1 - bu - bv
                    for e in range(3): X[e] += A[e] * alb[k, e] * (E[i0, e] * g + E[i1, e] * bu + E[i2, e] * bv)
                    if lit and -(w) >= 0:
                        h = NG[k, 0] * sun[0] + NG[k, 1] * sun[1] + NG[k, 2] * sun[2]
                        if h > 0 and hit(L, C, O, T, ox + dx * t + NG[k, 0] * 3e-3, oy + dy * t + NG[k, 1] * 3e-3, oz + dz * t + NG[k, 2] * 3e-3, sun[0], sun[1], sun[2], far, True, st)[1] < 0:
                            for e in range(3): X[e] += A[e] * alb[k, e] * suc[e] * h
                    break
                if ne > 0:
                    k = EM[min(np.searchsorted(cdf, np.random.random() * cdf[-1]), ne - 1)]; u = np.random.random(); v = np.random.random()
                    if u + v > 1: u, v = 1 - u, 1 - v
                    x = T_at(T, O, k, u, v, 0) - o0; y = T_at(T, O, k, u, v, 1) - o1; z = T_at(T, O, k, u, v, 2) - o2; l = sqrt(x * x + y * y + z * z); x /= l; y /= l; z /= l; co = nx * x + ny * y + nz * z; cl = -(NG[k, 0] * x + NG[k, 1] * y + NG[k, 2] * z)
                    if co > 0 and cl > 0 and l > 1e-3 and hit(L, C, O, T, o0, o1, o2, x, y, z, l - 4e-3, True, st)[1] < 0:
                        le = emi[k, 0] + emi[k, 1] + emi[k, 2]; g = min(co * cl * cdf[-1] / (3.14159265 * max(l * l, 1e-4) * le), 60.)
                        for e in range(3): X[e] += emi[k, e] * g
            for e in range(3): out[p, e] = X[e] / R * (1. / max(1. - nb_ / R, .15))
            bad[p] = nb_ / R
    return out, bad
TRI = [None]
@nb.njit(cache=True, fastmath=True)
def T_at(T, O, k, u, v, e): return T[O_inv(O, k), e] + u * T[O_inv(O, k), 3 + e] + v * T[O_inv(O, k), 6 + e]
@nb.njit(cache=True)
def O_inv(O, k): return O[len(O) // 2 + k]
def bake(v, i, alb, emi, n=None, at=None, rays=256, rounds=4, sky=None, sun=None, ground=None, thin=None, copies=(), far=400., say=True):
    """n: normals of v. at: (places, normals) besides the corners themselves. copies: shifts of the whole piece that stand next to it and are lit like it. ground: (height, colour, light on it). sun: (towards it, light). -> light at the corners [, light at the places]"""
    t0 = time.time(); v = np.asarray(v, 'f8'); i = np.asarray(i, 'i8'); nv = len(v); alb = np.asarray(alb, 'f8'); emi = np.asarray(emi, 'f8'); thin = np.zeros(len(i)) if thin is None else np.asarray(thin, 'f8'); V, I = [v], [i]
    for k, c in enumerate(copies): V.append(v + np.asarray(c, float)); I.append(i + nv * (k + 1))
    m = 1 + len(copies); V, I = np.concatenate(V), np.concatenate(I); alb, emi, thin = np.tile(alb, (m, 1)), np.tile(emi, (m, 1)), np.tile(thin, m); W = World(V, I); L, C, O, T = W.t(); inv = np.empty(len(O), 'i4'); inv[O] = np.arange(len(O)); O2 = np.concatenate([O, inv]); g = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); A = np.linalg.norm(g, axis=1); NG = g / np.maximum(A, 1e-15)[:, None]; le = emi.sum(1) * A * .5; EM = np.flatnonzero(le > 0); w = le[EM]; cdf = np.cumsum(w) if len(EM) else np.zeros(1)
    sky = np.zeros((2, 2, 3)) if sky is None else np.asarray(sky, 'f8'); sd, sc = (np.array([0, 0, 1.]), np.zeros(3)) if sun is None else map(lambda q: np.asarray(q, 'f8'), sun); gz, ga, gE = (-1e9, np.zeros(3), np.zeros(3)) if ground is None else (float(ground[0]), np.asarray(ground[1], 'f8'), np.asarray(ground[2], 'f8'))
    n = np.asarray(n, 'f8'); E = np.zeros((nv, 3), 'f4'); E0 = E
    for r in range(rounds): E, bad = _gather(L, C, O2, T, I, NG, alb, emi, thin, v, n, E, nv, rays, EM, cdf, sky, sd, sc, gz, ga, gE, r == 0, 1000 * r + 1, far); E = mend(E, bad, i, v)
    if say: print(f'   light: {nv:,} corners, {len(I):,} triangles, {rounds} rounds of {rays} rays, {time.time() - t0:.1f} s, mean {E.mean(0).round(3)}', flush=True)
    if at is None: return E
    return E, _gather(L, C, O2, T, I, NG, alb, emi, thin, np.asarray(at[0], 'f8'), np.asarray(at[1], 'f8'), E, nv, rays, EM, cdf, sky, sd, sc, gz, ga, gE, False, 77, far)[0]
def mend(E, bad, i, v, limit=.55):
    """corners that lie inside something take the light of their neighbours"""
    b = bad > limit
    if not b.any(): return E
    k = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel(); E = E.copy(); e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    for _ in range(12):
        q = b[e[:, 0]] & ~b[e[:, 1]]
        if not q.any(): break
        s = np.zeros((len(E), 4)); np.add.at(s, e[q, 0], np.c_[E[e[q, 1]], np.ones(q.sum())]); f = s[:, 3] > 0; E[f] = (s[f, :3] / s[f, 3:]).astype('f4'); b = b & ~f
    return E
if __name__ == '__main__':                                                          # a white ball of half a metre in an even sky of 1: light 1 above, and a closed box with a lamp
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, 33), np.linspace(-np.pi / 2, np.pi / 2, 17)); P = np.stack([np.cos(w) * np.cos(u), np.cos(w) * np.sin(u), np.sin(w)], -1).reshape(-1, 3); k = (np.arange(16)[:, None] * 33 + np.arange(32)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 34], 1), np.stack([k, k + 34, k + 33], 1)]); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = I[np.linalg.norm(g, axis=1) > 1e-9]
    E = bake(P * .5 + [0, 0, 2], I, np.full((len(I), 3), .5), np.zeros((len(I), 3)), P, sky=np.ones((4, 8, 3)), ground=(0., [.5] * 3, [1.] * 3)); print('top', E[P[:, 2] > .99].mean().round(3), 'middle', E[abs(P[:, 2]) < .01].mean().round(3), 'below', E[P[:, 2] < -.99].mean().round(3), '(expected 1, .75, about .5)')
# ------------------------------------------------------------------ straight light from lamps, fine where it changes
PAT = np.array([(0, 0), (.62, .2), (-.2, .62), (-.62, -.2), (.2, -.62), (.45, -.8), (.8, .45), (-.45, .8), (-.8, -.45)])
@nb.njit(parallel=True, cache=True, fastmath=True)
def _straight(L, C, O, T, P, N, at, col, size, flat, U, V, near, more, pat):
    n = len(P); m = len(at); E = np.zeros((n, 3), 'f4')
    for a in nb.prange(n):
        st = np.zeros(96, 'i4'); w = np.zeros(m); px, py, pz = P[a]; nx, ny, nz = N[a]; tot = 0.
        for j in range(m):
            qx, qy, qz = at[j, 0] - px, at[j, 1] - py, at[j, 2] - pz; d2 = qx * qx + qy * qy + qz * qz + .01; d = np.sqrt(d2); nl = (nx * qx + ny * qy + nz * qz) / d; s = size[j]; g = nl + s / d * .5
            if g <= 0: continue
            if flat[j]:
                zx = U[j, 1] * V[j, 2] - U[j, 2] * V[j, 1]; zy = U[j, 2] * V[j, 0] - U[j, 0] * V[j, 2]; zz = U[j, 0] * V[j, 1] - U[j, 1] * V[j, 0]; k = -(zx * qx + zy * qy + zz * qz) / d
                if k <= 0: continue
                e = 4. * k / (3.14159265 * d2 + .02)
            else: e = s * s / max(d2, s * s * 1.1)
            w[j] = e * min(g, 1.) * (.3 * col[j, 0] + .6 * col[j, 1] + .1 * col[j, 2]); tot += w[j]
        if tot <= 1e-9: continue
        idx = np.argsort(-w); acc = 0.; vis = 0.; vw = 0.; rx = ry = rz = 0.
        for c in range(min(m, near + more)):
            j = idx[c]
            if w[j] <= 0 or acc > .995 * tot: break
            acc += w[j]; ns = len(pat) if c < near else 1; sr = 0.
            for s_ in range(ns):
                qx, qy, qz = at[j, 0] - px, at[j, 1] - py, at[j, 2] - pz
                if flat[j]: qx += U[j, 0] * pat[s_, 0] + V[j, 0] * pat[s_, 1]; qy += U[j, 1] * pat[s_, 0] + V[j, 1] * pat[s_, 1]; qz += U[j, 2] * pat[s_, 0] + V[j, 2] * pat[s_, 1]
                l = np.sqrt(qx * qx + qy * qy + qz * qz)
                if not flat[j] and ns > 1:
                    ax, ay, az = qx / l, qy / l, qz / l
                    if abs(az) < .9: bx, by, bz = -ay, ax, 0.
                    else: bx, by, bz = 0., -az, ay
                    h = 1. / np.sqrt(bx * bx + by * by + bz * bz); bx *= h; by *= h; bz *= h; cx, cy, cz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx; u, v = pat[s_, 0] * size[j], pat[s_, 1] * size[j]; qx += bx * u + cx * v; qy += by * u + cy * v; qz += bz * u + cz * v; l = np.sqrt(qx * qx + qy * qy + qz * qz)
                qx /= l; qy /= l; qz /= l; nl = nx * qx + ny * qy + nz * qz
                if nl <= 0: continue
                if flat[j]:
                    zx = U[j, 1] * V[j, 2] - U[j, 2] * V[j, 1]; zy = U[j, 2] * V[j, 0] - U[j, 0] * V[j, 2]; zz = U[j, 0] * V[j, 1] - U[j, 1] * V[j, 0]; hf = 4. * max(-(zx * qx + zy * qy + zz * qz), 0.) / (3.14159265 * l * l + .02); far = l - .03
                else: lm = max(l, size[j] * 1.05); hf = size[j] * size[j] / (lm * lm); far = l - size[j] - .05
                if hf <= 0: continue
                if far > .02 and hit(L, C, O, T, px, py, pz, qx, qy, qz, far, True, st)[1] >= 0: continue
                sr += hf * nl
            sr /= ns; rx += col[j, 0] * sr; ry += col[j, 1] * sr; rz += col[j, 2] * sr
            if c >= near // 2: vw += w[j]; vis += .3 * col[j, 0] * sr + .6 * col[j, 1] * sr + .1 * col[j, 2] * sr
        k = 1.
        if vw > 0 and acc < tot: k = 1. + min(vis / vw, 1.) * (tot - acc) / max(.3 * rx + .6 * ry + .1 * rz, 1e-9)
        E[a, 0] = rx * k; E[a, 1] = ry * k; E[a, 2] = rz * k
    return E
@nb.njit(parallel=True, cache=True, fastmath=True)
def _round(L, C, O, T, I, X, P, N, D, air):
    """light that comes from the surfaces around: X = what every corner of the surfaces sends back. D: directions around the normal, the same for every place, so that neighbours agree"""
    n = len(P); E = np.zeros((n, 3), 'f4'); m = len(D)
    for a in nb.prange(n):
        st = np.zeros(96, 'i4'); px, py, pz = P[a]; nx, ny, nz = N[a]
        if abs(nz) < .9: bx, by, bz = -ny, nx, 0.
        else: bx, by, bz = 0., -nz, ny
        h = 1. / np.sqrt(bx * bx + by * by + bz * bz); bx *= h; by *= h; bz *= h; cx, cy, cz = ny * bz - nz * by, nz * bx - nx * bz, nx * by - ny * bx; r = g = b = 0.
        for k in range(m):
            x, y, z = D[k]; dx, dy, dz = bx * x + cx * y + nx * z, by * x + cy * y + ny * z, bz * x + cz * y + nz * z; t, j, u, v = hit(L, C, O, T, px, py, pz, dx, dy, dz, 1e4, False, st)
            if j < 0: r += air[0]; g += air[1]; b += air[2]; continue
            i0, i1, i2 = I[j]; w = 1. - u - v; r += X[i0, 0] * w + X[i1, 0] * u + X[i2, 0] * v; g += X[i0, 1] * w + X[i1, 1] * u + X[i2, 1] * v; b += X[i0, 2] * w + X[i1, 2] * u + X[i2, 2] * v
        E[a, 0] = r / m; E[a, 1] = g / m; E[a, 2] = b / m
    return E
def spread(m): k = np.arange(m) + .5; r = np.sqrt(k / m); a = np.pi * (3 - 5 ** .5) * k; return np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)]
class Around:
    """i, x: surfaces and what each of their own corners (3 for every triangle) sends back"""
    def __init__(s, v, i, x, rays=192, air=(0, 0, 0)): s.w = World(v, i); s.I = np.arange(3 * len(i)).reshape(-1, 3); s.x = np.asarray(x, 'f4'); s.d = spread(rays); s.air = np.asarray(air, 'f8')
    def __call__(s, p, n): L, C, O, T = s.w.t(); return _round(L, C, O, T, s.I, s.x, np.asarray(p, 'f8'), np.asarray(n, 'f8'), s.d, s.air)
class Lamps:
    """lamps (row: place, flat or round | colour, size | half side, - | other half side, -) in a hall with things that stand in the way"""
    def __init__(s, rows, v, i, near=12, more=60): r = np.asarray(rows, 'f8'); s.w = World(v, i); s.r = (r[:, :3], r[:, 4:7], r[:, 7], r[:, 3] > .5, r[:, 8:11], r[:, 12:15]); s.k = (near, more)
    def __call__(s, p, n): L, C, O, T = s.w.t(); return _straight(L, C, O, T, np.asarray(p, 'f8'), np.asarray(n, 'f8'), *s.r, *s.k, PAT)
def nudge(v, n, i, more=0.): c = v[i].mean(1); t = np.zeros_like(v); k = np.zeros(len(v)); [(np.add.at(t, i[:, j], c), np.add.at(k, i[:, j], 1)) for j in range(3)]; t = t / np.maximum(k, 1)[:, None] - v; l = np.linalg.norm(t, axis=1); return v + n * .004 + t * (np.minimum(.015, l * .2) / np.maximum(l, 1e-9))[:, None]
def refine(p, f, tol=.07, least=.3, rounds=5, floor=.02, most=None, longest=1e9):
    """p: v n u c i, l = light from other surfaces. Edges are cut in two where the straight light f(places, normals) is not what its ends say. -> p with l = all light"""
    v, n, u, c, l, i = (np.asarray(p[k], 'f8') for k in ('v', 'n', 'u', 'c', 'l')) if False else (*[np.asarray(p[k], 'f8') for k in ('v', 'n', 'u', 'c', 'l')], np.asarray(p['i'], 'i8')); E = f(nudge(v, n, i), n).astype('f8'); done = set(); act = np.ones(len(i), bool)
    for r in range(rounds):
        e = np.sort(np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]), 1); key = e[:, 0] * (len(v) + 1) + e[:, 1]; k, fi, inv_ = np.unique(key, return_index=True, return_inverse=True); e = e[fi]; inv_ = inv_.reshape(3, -1); a, b = e.T; go = np.linalg.norm(v[a] - v[b], axis=1) > least; go &= np.bincount(inv_.ravel(), np.tile(act, 3).astype(float), len(e)) > 0
        if not go.any(): break
        q = np.flatnonzero(go); cen = v[i].mean(1); t = np.zeros((len(e), 3)); kn = np.zeros(len(e)); [(np.add.at(t, inv_[j], cen), np.add.at(kn, inv_[j], 1)) for j in range(3)]; vm = (v[a[q]] + v[b[q]]) / 2; nm = n[a[q]] + n[b[q]]; nm /= np.maximum(np.linalg.norm(nm, axis=1), 1e-9)[:, None]; t = t[q] / kn[q][:, None] - vm; tl = np.linalg.norm(t, axis=1); Em = f(vm + nm * .004 + t * (np.minimum(.015, tl * .2) / np.maximum(tl, 1e-9))[:, None], nm).astype('f8')
        li = (l[a[q]] + l[b[q]]) / 2; A = (E[a[q]] + E[b[q]]) / 2; d = np.abs(Em - A).max(1) / ((Em + A).max(1) / 2 + li.max(1) + floor); cut = (d > tol) | (np.linalg.norm(v[a[q]] - v[b[q]], axis=1) > longest)
        if most and len(i) + 2 * cut.sum() > most: cut &= d >= np.sort(d)[-max(int((most - len(i)) / 2), 1)]
        if not cut.any(): break
        new = np.full(len(e), -1); w = q[cut]; new[w] = len(v) + np.arange(len(w)); v, n, u, c, l, E = (np.concatenate([x, y]) for x, y in ((v, vm[cut]), (n, nm[cut]), (u, (u[a[w]] + u[b[w]]) / 2), (c, (c[a[w]] + c[b[w]]) / 2), (l, li[cut]), (E, Em[cut]))); m = new[inv_]; I = []; ac = []
        k3 = (m >= 0).sum(0); I.append(i[k3 == 0]); ac.append(np.zeros((k3 == 0).sum(), bool))
        s = k3 == 3; x, y, z = i[s].T; ab, bc, ca = m[:, s]; I += [np.c_[x, ab, ca], np.c_[ab, y, bc], np.c_[ca, bc, z], np.c_[ab, bc, ca]]; ac.append(np.ones(4 * s.sum(), bool))
        for j in range(3):   # turn so that the cut (or the uncut) edge is the first
            s = (k3 == 1) & (m[j] >= 0); x, y, z = i[s][:, [j, (j + 1) % 3, (j + 2) % 3]].T; g = m[j, s]; I += [np.c_[x, g, z], np.c_[g, y, z]]; ac.append(np.ones(2 * s.sum(), bool))
            s = (k3 == 2) & (m[j] < 0); x, y, z = i[s][:, [j, (j + 1) % 3, (j + 2) % 3]].T; g, h = m[(j + 1) % 3, s], m[(j + 2) % 3, s]; I += [np.c_[z, h, g], np.c_[x, y, g], np.c_[x, g, h]]; ac.append(np.ones(3 * s.sum(), bool))
        i = np.concatenate(I).astype('i8'); act = np.concatenate(ac)
    return dict(p, v=v, n=n, u=u, c=c, i=i, l=l + E)
