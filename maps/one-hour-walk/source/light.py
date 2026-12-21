"""python light.py 1 [2 ...]     the light of the places, on the processor alone -> work/light_01.npz ...
Lamps are areas. A ray walks over the plan, so walls, desks and pillars throw soft shadows, and the light goes round three more times.
Every texel holds what a white surface would send back there: light x corner shade x stains."""
import sys, time, math, os, numpy as np, numba as nb; from numba import njit, prange; from common import *
N, MARG = 640, 45; NZ = 24; TL = 3.2
AL = np.array([[.42, .27, .09], [.27, .205, .105], [.54, .45, .29], [.50, .37, .18], [.60, .56, .47], [.30, .25, .17], [.15, .13, .07], [.15, .075, .030], [.36, .24, .13], [.30, .28, .22], [.28, .26, .23], [.03, .03, .03]], np.float64)
LUM = np.array([.2126, .7152, .0722]); GROUP = {21: 1, 22: 2, 40: 1, 41: 2, 42: 3, 43: 1, 45: 0, 51: 1, 71: 1, 72: 2, 81: 1}   # lamps that fail together: the red, green and blue part of the second sheet
F64 = dict(cache=True, fastmath=False, nogil=True)
@njit(**F64)
def free(zf, zc):
    """how many cells a ray may jump from here"""
    n = zf.shape[0]; D = np.full((n, n), 40, np.int32)
    for y in range(n):
        for x in range(n):
            if x == 0 or y == 0 or x == n - 1 or y == n - 1 or zf[y, x] >= zc[y, x]: D[y, x] = 0; continue
            for b in range(-1, 2):
                for a in range(-1, 2):
                    if zf[y + b, x + a] != zf[y, x] or zc[y + b, x + a] != zc[y, x]: D[y, x] = 0
    for y in range(1, n - 1):
        for x in range(1, n - 1): D[y, x] = min(D[y, x], D[y, x - 1] + 1, D[y - 1, x] + 1, D[y - 1, x - 1] + 1, D[y - 1, x + 1] + 1)
    for y in range(n - 2, 0, -1):
        for x in range(n - 2, 0, -1): D[y, x] = min(D[y, x], D[y, x + 1] + 1, D[y + 1, x] + 1, D[y + 1, x + 1] + 1, D[y + 1, x - 1] + 1)
    return D
@njit(**F64)
def trace(zf, zc, D, ox, oy, oz, dx, dy, dz, tmax):
    """-> kind (0 nothing, 1 floor, 2 ceiling, 3 side), t, cell x y, cell behind x y, side"""
    n = zf.shape[0]
    if abs(dx) < 1e-9: dx = 1e-9
    if abs(dy) < 1e-9: dy = 1e-9
    px, py = ox / C, oy / C; qx, qy = dx / C, dy / C; ix, iy = 1. / qx, 1. / qy; cx, cy = int(math.floor(px)), int(math.floor(py)); sx = qx > 0; sy = qy > 0
    for _ in range(900):
        r = D[cy, cx]; f, c = zf[cy, cx], zc[cy, cx]; lx, hx, ly, hy = cx - r, cx + r + 1, cy - r, cy + r + 1; tx = ((hx if sx else lx) - px) * ix; ty = ((hy if sy else ly) - py) * iy; e = tx if tx < ty else ty; z = oz + dz * e
        if dz < 0 and z < f:
            s = (f - oz) / dz
            if s > tmax: return 0, tmax, 0, 0, 0, 0, 0
            a = min(max(int(math.floor(px + qx * s)), lx), hx - 1); b = min(max(int(math.floor(py + qy * s)), ly), hy - 1); return 1, s, a, b, a, b, 0
        if dz > 0 and z > c:
            s = (c - oz) / dz
            if s > tmax: return 0, tmax, 0, 0, 0, 0, 0
            a = min(max(int(math.floor(px + qx * s)), lx), hx - 1); b = min(max(int(math.floor(py + qy * s)), ly), hy - 1); return 2, s, a, b, a, b, 0
        if e > tmax: return 0, tmax, 0, 0, 0, 0, 0
        if tx < ty: a = hx if sx else lx - 1; b = min(max(int(math.floor(py + qy * e)), ly), hy - 1); side = 0 if sx else 1
        else: b = hy if sy else ly - 1; a = min(max(int(math.floor(px + qx * e)), lx), hx - 1); side = 2 if sy else 3
        if a < 0 or b < 0 or a >= n or b >= n: return 0, tmax, 0, 0, 0, 0, 0
        if zf[b, a] >= zc[b, a] or z < zf[b, a] or z > zc[b, a]: return 3, e, (a - 1 if side == 0 else a + 1 if side == 1 else a), (b - 1 if side == 2 else b + 1 if side == 3 else b), a, b, side
        cx, cy = a, b
    return 0, tmax, 0, 0, 0, 0, 0
@njit(**F64)
def chair(x, y, z):
    """how far a point is from the armchair (its own axes; it looks to -y)"""
    def rb(x, y, z, a, b, c, r): x, y, z = abs(x) - a + r, abs(y) - b + r, abs(z) - c + r; return math.sqrt(max(x, 0.) ** 2 + max(y, 0.) ** 2 + max(z, 0.) ** 2) + min(max(x, max(y, z)), 0.) - r
    def sm(a, b, k): h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25
    x = abs(x); a = rb(x, y - .02, z - .21, .49, .37, .13, .03); a = sm(a, rb(x, y - .30 + (z - .54) * .10, z - .54, .50, .095, .33, .07), .02); s = rb(x, y + .075, z - .405, .375, .325, .085 + .022 * (1. - (x * x + (y + .075) ** 2) * 6.), .055); zz = z - .64; s = min(s, rb(x, y - .165 + zz * .16, zz, .365, .075 + .02 * (1. - (x * x + zz * zz) * 7.), .20, .06)); a = min(a, s); a = sm(a, rb(x - .49, y + .025, z - .33, .095, .375, .265, .075), .015); fx, fy, fz = x - .49, y - (.28 if y > 0 else -.28), z - .045; return min(a, max(math.sqrt(fx * fx + fy * fy) - .025 - fz * .15, abs(fz) - .06))
@njit(**F64)
def turn(x, y, k):
    k = k % 4
    return (x, y) if k == 0 else (y, -x) if k == 1 else (-x, -y) if k == 2 else (-y, x)
@njit(**F64)
def direct(zf, zc, D, La, Tl, Px, Py, Pz, Nx, Ny, Nz, J, out, ch, chn):
    """light of all lamps at one point; J: shifts over a lamp's area, the first four at the corners. out: rgb, three groups, direction xyz, its sum"""
    out[:] = 0.; nt = Tl.shape[0]; row = Tl[min(int(Py / TL), nt - 1), min(int(Px / TL), nt - 1)]
    for q in range(row.shape[0]):
        i = row[q]
        if i < 0: break
        x, y, z, hx, hy, r_, g_, b_, gr, up, far = La[i]; dx, dy, dz = x - Px, y - Py, z - Pz; d2 = dx * dx + dy * dy + dz * dz; big = hx + hy
        lum = .2126 * r_ + .7152 * g_ + .0722 * b_; d = math.sqrt(d2)
        if d > far: continue
        area = 4. * hx * hy; m = min(1., (abs(dz) + .2) / max(d, .05)); nd = min(1., max(0., (dx * Nx + dy * Ny + dz * Nz + big) / max(d, .05)))
        if lum * area * m * nd / (d2 + .05) < 4e-4: continue
        W = 0.; hit = 0; vx = vy = vz = 0.; k = 0; tot = J.shape[0]
        while k < tot:
            lx, ly, lz = x + J[k, 0] * hx - Px, y + J[k, 1] * hy - Py, dz; r2 = lx * lx + ly * ly + lz * lz; r = math.sqrt(r2); lx, ly, lz = lx / r, ly / r, lz / r; cl = -lz if up > 0 else lz; cn = lx * Nx + ly * Ny + lz * Nz; k += 1
            if cl > 0 and cn > 0:
                kind = trace(zf, zc, D, Px + Nx * .003, Py + Ny * .003, Pz + Nz * .003, lx, ly, lz, r - .025)[0]
                if kind == 0:
                    ok = True
                    if chn >= 0:                                       # a point of an armchair: does it stand in its own light?
                        ax, ay = turn(Px - ch[chn, 0], Py - ch[chn, 1], int(ch[chn, 3])); az = Pz - ch[chn, 2]; bx, by = turn(lx, ly, int(ch[chn, 3])); bz = lz; nx, ny = turn(Nx, Ny, int(ch[chn, 3])); nz = Nz
                        if ch[chn, 4] > 0: az = -az; bz = -bz; nz = -nz
                        ax += nx * .014; ay += ny * .014; az += nz * .014; s = .012
                        for _ in range(48):
                            w = chair(ax + bx * s, ay + by * s, az + bz * s)
                            if w < .001: ok = False; break
                            s += max(w, .012)
                            if s > 3.2: break
                    if ok: w = cn * cl / (r2 + .01) * area; e = r / far; e *= e; e = max(1. - e * e, 0.); w *= e * e; W += w; vx += lx * w; vy += ly * w; vz += lz * w; hit += 1
            if k == 4 and (hit == 4 or hit == 0): break                # all of the lamp is seen, or none of it
        if W <= 0: continue
        W /= k * math.pi; j = 1. / (k * math.pi); g = int(gr)
        if g == 0: out[0] += r_ * W; out[1] += g_ * W; out[2] += b_ * W
        else: out[2 + g] += lum * W
        out[6] += vx * j * lum; out[7] += vy * j * lum; out[8] += vz * j * lum; out[9] += W * lum
@njit(parallel=True, **F64)
def direct_many(zf, zc, D, La, Tl, P, Nn, J, ch, chn):
    n = len(P); O = np.zeros((n, 10), np.float32)
    for b_ in prange((n + 1023) // 1024):
        b = np.int64(b_); o = np.zeros(10)
        for i in range(b * 1024, min(n, b * 1024 + 1024)):
            direct(zf, zc, D, La, Tl, P[i, 0], P[i, 1], P[i, 2], Nn[i, 0], Nn[i, 1], Nn[i, 2], J, o, ch, chn)
            for k in range(10): O[i, k] = o[k]
    return O
@njit(**F64)
def send(k, cx, cy, bx, by, sd, x, y, z, zf, zc, mat, S, Rf, Rc, Rw, al, out, w):
    """what the surface a ray has met gives back"""
    m = mat[cy, cx]
    if k == 1: r = Rf[min(int(y / C * 2), 2 * N - 1), min(int(x / C * 2), 2 * N - 1)]; a = (m >> 5) & 31
    elif k == 2: r = Rc[min(int(y / C * 2), 2 * N - 1), min(int(x / C * 2), 2 * N - 1)]; a = (m >> 10) & 31
    else:
        i = S[cy, cx, sd]
        if i < 0: return
        q = (y / C - cy) if sd < 2 else (x / C - cx); v = (z - zf[cy, cx]) / (zc[cy, cx] - zf[cy, cx]); r = Rw[i, 0 if q < .5 else 1, min(max(int(v * NZ), 0), NZ - 1)]; a = (mat[by, bx] >> 15) & 31
        if a == 0: a = m & 31
    A = al[min(a, 11)]; l = (.2126 * A[0] + .7152 * A[1] + .0722 * A[2]) * 1.1
    for j in range(3): out[j] += r[j] * A[j] * w; out[3 + j] += r[3 + j] * l * w
@njit(parallel=True, **F64)
def gather(zf, zc, D, mat, S, Rf, Rc, Rw, al, P, Nn, rays, seed):
    n = len(P); O = np.zeros((n, 6), np.float32)
    for b_ in prange((n + 1023) // 1024):
        b = np.int64(b_); o = np.zeros(6)
        for i in range(b * 1024, min(n, b * 1024 + 1024)):
            o[:] = 0.; h = (i * 2654435761 + seed * 40503) & 0xffffffff; h ^= h >> 15; h = (h * 2246822519) & 0xffffffff; h ^= h >> 13; a0 = (h & 0xffff) / 65536.; a1 = (h >> 16) / 65536.; Nx, Ny, Nz = Nn[i]
            if abs(Nz) > .5: tx, ty, tz, ux, uy, uz = 1., 0., 0., 0., 1., 0.
            else: tx, ty, tz, ux, uy, uz = -Ny, Nx, 0., 0., 0., 1.
            if abs(Nx) > .01 and abs(Ny) > .01 or (abs(Nz) > .01 and abs(Nz) < .99): l = math.sqrt(max(1e-9, Nx * Nx + Ny * Ny)); tx, ty, tz = -Ny / l, Nx / l, 0.; ux, uy, uz = Ny * tz - Nz * ty, Nz * tx - Nx * tz, Nx * ty - Ny * tx
            for k in range(rays):
                x = (a0 + k * .754877666) % 1.; y = (a1 + k * .569840291) % 1.; r = math.sqrt(x); c, s, z = r * math.cos(6.2831853 * y), r * math.sin(6.2831853 * y), math.sqrt(max(1. - x, 1e-4)); dx, dy, dz = tx * c + ux * s + Nx * z, ty * c + uy * s + Ny * z, tz * c + uz * s + Nz * z; e = .004; ox, oy, oz = P[i, 0] + Nx * e, P[i, 1] + Ny * e, P[i, 2] + Nz * e
                kd, t, cx, cy, bx, by, sd = trace(zf, zc, D, ox, oy, oz, dx, dy, dz, 60.)
                if kd: send(kd, cx, cy, bx, by, sd, ox + dx * t, oy + dy * t, oz + dz * t, zf, zc, mat, S, Rf, Rc, Rw, al, o, 1. / rays)
            for k in range(6): O[i, k] = o[k]
    return O
@njit(parallel=True, **F64)
def smooth_flat(E, h):
    """soften over the same surface only"""
    n = E.shape[0]; O = np.zeros_like(E); g = np.exp(-np.arange(0, 5) ** 2 / 6.)
    for ps in range(2):
        A = E if ps == 0 else O.copy()
        for y_ in prange(n):
            y = np.int64(y_)
            for x in range(n):
                z = h[y >> 1, x >> 1]
                if abs(z) > 90: continue
                w = g[0]; s = A[y, x] * g[0]
                for sg in (-1, 1):
                    for k in range(1, 5):
                        a, b = (x + sg * k, y) if ps == 0 else (x, y + sg * k)
                        if a < 0 or b < 0 or a >= n or b >= n or h[b >> 1, a >> 1] != z: break
                        s += A[b, a] * g[k]; w += g[k]
                O[y, x] = (s / w).astype(np.float32)
    return O
@njit(parallel=True, **F64)
def smooth_wall(E, strip, zlen, hid):
    n = E.shape[0]; F = E.copy(); g = np.exp(-np.arange(0, 5) ** 2 / 6.)
    for i_ in prange(n):
        i = np.int64(i_)
        for u in range(2):
            for v in range(NZ):
                w = g[0]; s = E[i, u, v] * g[0]
                for sg in (-1, 1):
                    for k in range(1, 5):
                        q = i * 2 + u + sg * k; j = q >> 1
                        if j < 0 or j >= n or strip[j] != strip[i] or hid[j, v]: break
                        s += E[j, q & 1, v] * g[k]; w += g[k]
                F[i, u, v] = (s / w).astype(np.float32)
    O = F.copy()
    for i_ in prange(n):
        i = np.int64(i_); st = zlen[i] / NZ
        for u in range(2):
            for v in range(NZ):
                w = 1.; s = F[i, u, v] * 1.
                for sg in (-1, 1):
                    for k in range(1, 5):
                        q = v + sg * k; d = k * st / .1
                        if q < 0 or q >= NZ or d > 4.5 or hid[i, q]: break
                        c = math.exp(-d * d / 6.); s += F[i, u, q] * c; w += c
                O[i, u, v] = (s / w).astype(np.float32)
    return O
@njit(**F64)
def ga(x, w): x /= w; return math.exp(-x * x)
@njit(**F64)
def sst(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3. - 2. * x)
@njit(**F64)
def tex(T, u, v):
    n = T.shape[0]; u = (u % 1.) * n - .5; v = (v % 1.) * n - .5; x, y = int(math.floor(u)), int(math.floor(v)); a, b = u - x, v - y; return (T[y % n, x % n] * (1 - a) + T[y % n, (x + 1) % n] * a) * (1 - b) + (T[(y + 1) % n, x % n] * (1 - a) + T[(y + 1) % n, (x + 1) % n] * a) * b
@njit(parallel=True, **F64)
def finish(ch, A, zf, zc, D, mat, flag, S, Ff, Fc, Fw, La, Tl, J, G3, G4, chairs, X0, Y0, damp, uv, oxw, oyw):
    """the light sheet: texels of 0.05 m"""
    n = A * 2; O = np.zeros((n, n, 3), np.float32); Q = np.zeros((n, n, 3), np.float32); V = np.zeros((n, n, 4), np.float32); ok = np.zeros((n, n), np.uint8)
    for c0 in range(len(ch)):
        kd, u, v, w, h, b0, b1, b2, b3, z0, z1, mt = ch[c0]; kd = int(kd); w = int(w * 2); h = int(h * 2); u0, v0 = int(u * 2), int(v * 2); mt = int(mt)
        for j_ in prange(h + 4):
            j0 = np.int64(j_) - 2; o = np.zeros(10); g = np.zeros(6); j = min(max(j0, 0), h - 1); last = -99
            for i0 in range(-2, w + 2):
                i = min(max(i0, 0), w - 1); X, Y = u0 + i0, v0 + j0
                if X < 0 or Y < 0 or X >= n or Y >= n: continue
                if i == last: O[Y, X] = O[Y, X - 1]; Q[Y, X] = Q[Y, X - 1]; V[Y, X] = V[Y, X - 1]; ok[Y, X] = ok[Y, X - 1]; continue
                last = i; ao = 1.; tr = tg = tb = 1.
                if kd < 2:
                    cx, cy = int(b0) + i // 4 + oxw, int(b1) + j // 4 + oyw
                    if zf[cy, cx] >= zc[cy, cx]: last = -99; continue
                    x, y = (b0 + (i + .5) / 4 + oxw) * C, (b1 + (j + .5) / 4 + oyw) * C; hz = zf[cy, cx] if kd == 0 else zc[cy, cx]; z = hz + (.004 if kd == 0 else -.004); Nx, Ny, Nz = 0., 0., (1. if kd == 0 else -1.); m = (mat[cy, cx] >> (5 if kd == 0 else 10)) & 31; fx, fy = x / C - cx, y / C - cy
                    for q in range(4):
                        a, b = cx + (1 if q == 0 else -1 if q == 1 else 0), cy + (1 if q == 2 else -1 if q == 3 else 0); d = 1. - fx if q == 0 else fx if q == 1 else 1. - fy if q == 2 else fy; sh = zf[b, a] >= zc[b, a] or (zf[b, a] > hz + .03 if kd == 0 else zc[b, a] < hz - .03)
                        if sh: ao *= 1. - .42 * math.exp(-d * C / .045)
                    xs, ys = x, y
                    for q in range(len(chairs)):
                        if abs(chairs[q, 2] - hz) < .1:
                            pa, pb = turn(x - chairs[q, 0], y - chairs[q, 1], int(chairs[q, 3])); e, f = abs(pa) - .56 + .06, abs(pb) - .40 + .06; d = math.sqrt(max(e, 0.) ** 2 + max(f, 0.) ** 2) + min(max(e, f), 0.) - .06; ao *= .30 * math.exp(d * 9.) if d < 0 else 1. - .62 * math.exp(-d / .07)
                            if abs(pa) < .65 and abs(pb) < .45:            # under the chair: the light from beside it
                                if .65 - abs(pa) < .45 - abs(pb): pa = -.65 if pa < 0 else .65
                                else: pb = -.45 if pb < 0 else .45
                                pa, pb = turn(pa, pb, 4 - int(chairs[q, 3]) % 4); xs, ys = pa + chairs[q, 0], pb + chairs[q, 1]
                    R = Ff if kd == 0 else Fc; H = zf if kd == 0 else zc; gx, gy = xs / C * 2 - .5, ys / C * 2 - .5; ix, iy = int(math.floor(gx)), int(math.floor(gy)); ax, ay = gx - ix, gy - iy; sw = 0.; g[:] = 0.
                    for q in range(4):
                        a, b = ix + (q & 1), iy + (q >> 1); e = (ax if q & 1 else 1 - ax) * (ay if q >> 1 else 1 - ay)
                        if e > 0 and H[b >> 1, a >> 1] == hz:
                            sw += e
                            for t in range(6): g[t] += R[b, a, t] * e
                    if sw > 0: g /= sw
                    direct(zf, zc, D, La, Tl, xs, ys, z, Nx, Ny, Nz, J, o, chairs, -1); U, W_ = x + X0, y + Y0; uu = U
                else:
                    di_ = kd - 2; al = int(b1) + i // 4 + (oyw if di_ < 2 else oxw); ac = int(b0) + (oxw if di_ < 2 else oyw); cx, cy = (ac, al) if di_ < 2 else (al, ac); sg = 1. if di_ % 2 == 0 else -1.; z = z0 + (j + .5) / h * (z1 - z0); pl = (ac + (1 if di_ % 2 == 0 else 0)) * C - sg * .004; t_ = (b1 + (i + .5) / 4 + (oyw if di_ < 2 else oxw)) * C; x, y = (pl, t_) if di_ < 2 else (t_, pl); Nx, Ny, Nz = (-sg, 0., 0.) if di_ < 2 else (0., -sg, 0.); m = mt; f, c = zf[cy, cx], zc[cy, cx]
                    if f >= c: last = -99; continue
                    ao *= (1. - .42 * math.exp(-max(z - f, 0.) / .05)) * (1. - .38 * math.exp(-max(c - z, 0.) / .05)); fr = t_ / C - al
                    for q in range(2):
                        nx_ = 1 if q == 0 else -1; a, b = (cx, cy + nx_) if di_ < 2 else (cx + nx_, cy)
                        if zf[b, a] >= zc[b, a] or z < zf[b, a] or z > zc[b, a]: ao *= 1. - .38 * math.exp(-((1. - fr) if q == 0 else fr) * C / .05)
                    si = S[cy, cx, di_]; g[:] = 0.
                    if si >= 0:
                        gx = (fr * 2 - .5); ix = int(math.floor(gx)); ax = gx - ix; gy = min(max((z - f) / (c - f) * NZ - .5, 0.), NZ - 1.001); iy = int(gy); ay = gy - iy; sw = 0.
                        for q in range(2):
                            kk = si * 2 + ix + q; e = ax if q else 1 - ax
                            if kk < 0 or kk >= 2 * len(Fw): continue
                            if abs((kk >> 1) - si) == 1:
                                a, b = (cx, cy + (kk >> 1) - si) if di_ < 2 else (cx + (kk >> 1) - si, cy)
                                if S[b, a, di_] != kk >> 1: continue
                            sw += e
                            for t in range(6): g[t] += (Fw[kk >> 1, kk & 1, iy, t] * (1 - ay) + Fw[kk >> 1, kk & 1, iy + 1, t] * ay) * e
                        if sw > 0: g /= sw
                    direct(zf, zc, D, La, Tl, x, y, z, Nx, Ny, Nz, J, o, chairs, -1); s = (-1. if di_ == 0 else 1.) if di_ < 2 else (1. if di_ == 2 else -1.); up = ((mat[cy, cx] >> 5) & 31) == 2; zw = (c - z) if up else (z - f); uu = ((y + Y0) if di_ < 2 else (x + X0)) * s; W_ = zw; U = uu + ((x + X0) if di_ < 2 else (y + Y0)) * .37
                # stains and wear that never repeat
                cloud = tex(G3, U * .083 + .11, W_ * .083 + .11) * .65 + tex(G4, uu * .22, W_ * .22) * .35
                if m == 0 or m == 3 or m == 4: low = 1. - sst(0., .55, W_); k = min(1., max(0., (sst(.55, .85, cloud) * .45 + sst(.58, .85, tex(G3, uu * .9, W_ * .05)) * sst(1.2, 2.7, W_) * .30 + low * .40 * sst(.35, .7, cloud) + (1. - ao) * .5) * (.55 if m == 4 else 1.) + damp * low * .8)); tr, tg, tb = 1. - .34 * k, 1. - .45 * k, 1. - .60 * k
                elif m == 1: tr = tg = tb = (1.07 - .27 * sst(.36, .72, cloud)) * (1. - .35 * damp); ao = ao * .8 + .2
                elif m == 2: k = sst(.66, .82, tex(G3, uu * .047 + .31, W_ * .047 + .31)) * .55 + .35 * damp * sst(.45, .7, cloud); tr, tg, tb = 1. - .45 * k, 1. - .60 * k, 1. - .78 * k
                elif m == 5: tr = tg = tb = 1.04 - .18 * sst(.35, .7, cloud)
                O[Y, X, 0] = (o[0] + g[0]) * ao * tr; O[Y, X, 1] = (o[1] + g[1]) * ao * tg; O[Y, X, 2] = (o[2] + g[2]) * ao * tb; k = ao * (tr * .2126 + tg * .7152 + tb * .0722)
                for t in range(3): Q[Y, X, t] = (o[3 + t] + g[3 + t]) * k
                di = o[9]; ind = .2126 * g[0] + .7152 * g[1] + .0722 * g[2] + g[3] + g[4] + g[5]; l = math.sqrt(o[6] ** 2 + o[7] ** 2 + o[8] ** 2); s = di / max(di + ind, 1e-9)
                if l > 1e-9: V[Y, X, 0] = o[6] / l * s; V[Y, X, 1] = o[7] / l * s; V[Y, X, 2] = o[8] / l * s
                V[Y, X, 3] = 1.; ok[Y, X] = 1
    return O, Q, V, ok
def halton(i, b):
    f, r = 1., 0.
    while i: f /= b; r += f * (i % b); i //= b
    return r
def shifts(n): return np.array([(-.5, -.5), (.5, .5), (-.5, .5), (.5, -.5)] + [(halton(i, 2) * 2 - 1, halton(i, 3) * 2 - 1) for i in range(1, n - 3)])
def window(p, n):
    ox, oy = origin(n); a, b = ox - MARG, oy - MARG; src = np.s_[max(b, 0):min(b + N, p.h), max(a, 0):min(a + N, p.w)]; dst = np.s_[max(b, 0) - b:min(b + N, p.h) - b, max(a, 0) - a:min(a + N, p.w) - a]
    def cut(A, v, t): o = np.full((N, N), v, t); o[dst] = A[src]; o[0] = o[-1] = v; o[:, 0] = o[:, -1] = v; return o
    zf, zc, mat, flag = cut(p.zf, 9., np.float64), cut(p.zc, -9., np.float64), cut(p.mat, 0, np.int64), cut(p.flag, 0, np.int64); vf, vc = cut(p.vf, 9., np.float64), cut(p.vc, -9., np.float64); X0, Y0 = a * C, b * C
    La, ids = [], []
    for L in p.lamps.values():
        x, y = L['x'] - X0, L['y'] - Y0
        if .5 < x < N * C - .5 and .5 < y < N * C - .5: La.append([x, y, L['z'] + (.003 if L['up'] else -.003), L['hx'], L['hy'], *L['c'], GROUP.get(L['ch'], 0) if L['ch'] // 10 == n else 0, 1. if L['up'] else 0., (10.5, 19., 48.)[L['far']]])
    La = np.array(La); nt = int(math.ceil(N * C / TL)); rows = []
    for j in range(nt):
        for i in range(nt): d = np.hypot(np.maximum(np.abs(La[:, 0] - (i + .5) * TL) - TL / 2, 0), np.maximum(np.abs(La[:, 1] - (j + .5) * TL) - TL / 2, 0)); q = np.flatnonzero(d < La[:, 10]); rows.append(q[np.argsort(d[q])])
    m = max(len(r) for r in rows); Tl = np.full((nt * nt, m + 1), -1, np.int64)
    for i, r in enumerate(rows): Tl[i, :len(r)] = r
    ch = np.array([[c['x'] - X0, c['y'] - Y0, c['z'], c['dr'], 1. if c['up'] else 0.] for c in p.chairs]); ch = ch[(ch[:, 0] > 2) & (ch[:, 1] > 2) & (ch[:, 0] < N * C - 2) & (ch[:, 1] < N * C - 2)]
    return dict(zf=zf, zc=zc, mat=mat, flag=flag, vf=vf, vc=vc, La=La, Tl=Tl.reshape(nt, nt, m + 1), X0=X0, Y0=Y0, ch=ch)
def grunge():
    import cv2; g = cv2.imread(str(SRC / 'tex/grunge.png'), cv2.IMREAD_UNCHANGED)[::-1, :, 2].astype(np.float64) / 255; return [cv2.resize(g, (k, k), interpolation=cv2.INTER_AREA) for k in (256, 128)]
def run(p, n, fine=24, rays=128, fast=False):
    t0 = time.time(); w = window(p, n); zf, zc, mat = w['zf'], w['zc'], w['mat']; D = free(zf, zc); op = zf < zc; al = AL; J8, J = shifts(8), shifts(fine)
    # where light is kept between two rounds: texels of 0.1 m on floors and ceilings, two columns of 24 on every side of a cell
    S = np.full((N, N, 4), -1, np.int64); at = []; strip = []; st = 0; k = 0; hid = []
    for d, (dx, dy) in enumerate(DIRS):
        b = np.roll(zf, (-dy, -dx), (0, 1)); e = np.roll(zc, (-dy, -dx), (0, 1)); o2 = b < e; need = op & (~o2 | (b > zf + 1e-3) | (e < zc - 1e-3)); need[0] = need[-1] = False; need[:, 0] = need[:, -1] = False; ys, xs = np.nonzero(need); o = np.lexsort((ys, xs)) if d < 2 else np.lexsort((xs, ys)); ys, xs = ys[o], xs[o]; a, r = (xs, ys) if d < 2 else (ys, xs); new = np.ones(len(ys), bool); new[1:] = (a[1:] != a[:-1]) | (r[1:] != r[:-1] + 1) | (zf[ys, xs][1:] != zf[ys, xs][:-1]) | (zc[ys, xs][1:] != zc[ys, xs][:-1]); S[ys, xs, d] = k + np.arange(len(ys)); k += len(ys); strip.append(st + np.cumsum(new)); st = strip[-1][-1] if len(ys) else st; at.append(np.stack([xs, ys, np.full_like(xs, d)], 1))
        lo, hi = zf[ys, xs], zc[ys, xs]; v = lo[:, None] + (np.arange(NZ) + .5) / NZ * (hi - lo)[:, None]; hid.append(o2[ys, xs][:, None] & (v > b[ys, xs][:, None]) & (v < e[ys, xs][:, None]))
    at = np.concatenate(at); strip = np.concatenate(strip); hid = np.concatenate(hid); ns = len(at); zl = zc[at[:, 1], at[:, 0]] - zf[at[:, 1], at[:, 0]]
    g = (np.arange(2 * N) + .5) * C / 2; big = np.repeat(np.repeat(op, 2, 0), 2, 1); yy, xx = np.nonzero(big); fl = lambda h, s: (np.stack([g[xx], g[yy], np.repeat(np.repeat(h, 2, 0), 2, 1)[yy, xx] + .004 * s], 1), np.tile([0., 0., s], (len(yy), 1))); Pf, Nf = fl(zf, 1.); Pc, Nc = fl(zc, -1.)
    i, u, v = np.nonzero(np.repeat(~hid[:, None], 2, 1)); X, Y, d = at[i, 0], at[i, 1], at[i, 2]; f, c = zf[Y, X], zc[Y, X]; z = f + (v + .5) / NZ * (c - f); s = np.where(d % 2 == 0, 1., -1.); pl = (np.where(d < 2, X, Y) + (d % 2 == 0)) * C - s * .004; al_ = (np.where(d < 2, Y, X) + (u + .5) / 2) * C; Pw = np.stack([np.where(d < 2, pl, al_), np.where(d < 2, al_, pl), z], 1); Nw = np.stack([np.where(d < 2, -s, 0), np.where(d < 2, 0, -s), 0 * s], 1)
    P, Nn = np.concatenate([Pf, Pc, Pw]).astype(np.float64), np.concatenate([Nf, Nc, Nw]).astype(np.float64); cuts = np.cumsum([len(Pf), len(Pc)])
    def lay(E): a, b, e = np.split(E, cuts); A, B, W_ = np.zeros((2 * N, 2 * N, 6), np.float32), np.zeros((2 * N, 2 * N, 6), np.float32), np.zeros((ns, 2, NZ, 6), np.float32); A[yy, xx] = a; B[yy, xx] = b; W_[i, u, v] = e; return A, B, W_
    E0 = direct_many(zf, zc, D, w['La'], w['Tl'], P, Nn, J8, w['ch'], -1)[:, :6]; t1 = time.time(); H = np.where(op, zf, 99.), np.where(op, zc, 99.); base = lay(E0); R = base; soft = lambda T: (smooth_flat(T[0], H[0]), smooth_flat(T[1], H[1]), smooth_wall(T[2], strip, zl, hid))
    for b in range(3): I = soft(lay(gather(zf, zc, D, mat, S, *R, al, P, Nn, 32 if b < 2 else rays, b))); R = tuple(x + y for x, y in zip(base, I))
    t2 = time.time(); q = np.load(WORK / f'charts_{n:02d}.npz')['charts']; G3, G4 = grunge(); O, Q, V, ok = finish(q, ATLAS, zf, zc, D, mat, w['flag'], S, *I, w['La'], w['Tl'], J, G3, G4, w['ch'], w['X0'], w['Y0'], 1. if n == 5 else 0., 0, MARG, MARG)
    out = dict(O=O.astype(np.float16), Q=Q.astype(np.float16), V=(V[..., :3] * 127).round().astype(np.int8), ok=ok)
    # the armchairs of this place, vertex by vertex
    cz = WORK / 'chair.npz'
    if cz.exists():
        cz = np.load(cz); Dv = free(w['vf'], w['vc'])
        for ci, c in enumerate(w['ch']):
            if not (MARG * C <= c[0] < (MARG + Z) * C and MARG * C <= c[1] < (MARG + Z) * C): continue
            x, y = turn_many(cz['P'], 4 - int(c[3]) % 4); a, b = turn_many(cz['N'], 4 - int(c[3]) % 4); s = -1. if c[4] else 1.; Pv = np.stack([x + c[0], y + c[1], cz['P'][:, 2] * s + c[2]], 1); Nv = np.stack([a, b, cz['N'][:, 2] * s], 1); E = direct_many(w['vf'], w['vc'], Dv, w['La'], w['Tl'], Pv + Nv * .012, Nv, J, w['ch'], ci); I_ = gather(w['vf'], w['vc'], Dv, mat, S, *R, al, Pv + Nv * .012, Nv, 96, 9); ao = cz['ao'][:, None]; out['chair'] = ((E[:, :6] * (1 - .35 + .35 * ao)) + I_ * ao).astype(np.float32)
    np.savez(WORK / f'light_{n:02d}.npz', **out); o = O[ok > 0]; print(f'place {n}: lamps {len(w["La"])}, {len(P)} points; straight {t1 - t0:.0f} s, round and round {t2 - t1:.0f} s, sheet {time.time() - t2:.0f} s; mean {o.mean(0).round(4)}, highest {o.max():.2f}', flush=True)
def beside(n, p, d, R=64):
    """the floor around an armchair once more: in the sheet it is a rough block that throws the shadow, here it is the chair itself. d: the arrays of light_NN.npz, changed in place"""
    import cv2; w = window(p, n); D, Dv = free(w['zf'], w['zc']), free(w['vf'], w['vc']); q = np.load(WORK / f'charts_{n:02d}.npz')['charts']; J = shifts(48); ox, oy = origin(n)
    for ci, c in enumerate(w['ch']):
        cp = p.chairs[int(np.argmin([math.hypot(k['x'] - w['X0'] - c[0], k['y'] - w['Y0'] - c[1]) for k in p.chairs]))]; a, b, e, f = [v - o for v, o in zip(cp['r'], (ox, oy, ox, oy))]
        if not (0 <= a < Z and 0 <= b < Z): continue
        kind = 1 if c[4] else 0; s = -1. if kind else 1.; x0, y0, H, W_ = a * 4 - R, b * 4 - R, (f - b) * 4 + 2 * R, (e - a) * 4 + 2 * R; yy, xx = np.mgrid[y0:y0 + H, x0:x0 + W_]; at = np.full((H, W_, 2), -1, np.int64)
        for r in q[q[:, 0] == kind]: i = (xx >= r[5] * 4) & (xx < r[7] * 4) & (yy >= r[6] * 4) & (yy < r[8] * 4); at[i] = np.stack([yy[i] - int(r[6]) * 4 + int(r[2]) * 2, xx[i] - int(r[5]) * 4 + int(r[1]) * 2], 1)
        hv = (w['vc'] if kind else w['vf'])[np.clip(yy // 4 + MARG, 0, N - 1), np.clip(xx // 4 + MARG, 0, N - 1)]; got = (at[..., 0] >= 0) & (abs(hv - c[2]) < .06); hole = np.zeros((H, W_), bool); hole[R - 1:H - R + 1, R - 1:W_ - R + 1] = True; hole &= got; x, y = (xx + .5) * C / 4 + MARG * C, (yy + .5) * C / 4 + MARG * C; P = np.stack([x[got], y[got], np.full(got.sum(), c[2] + .004 * s)], 1); Nn = np.tile([0., 0., s], (len(P), 1))
        E1 = direct_many(w['vf'], w['vc'], Dv, w['La'], w['Tl'], P, Nn, J, w['ch'], ci)[:, :6]; E0 = direct_many(w['zf'], w['zc'], D, w['La'], w['Tl'], P, Nn, J, w['ch'], -1)[:, :6]
        X, Y = turn(x - c[0], y - c[1], int(c[3])); u, v = abs(X) - .50, abs(Y) - .34; t = np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - .06; shade = np.where(t < 0, .30 * np.exp(np.minimum(t, 0) * 9), 1 - .62 * np.exp(-np.maximum(t, 0) / .07)); good = (got & ~hole).astype(np.float32); rim = np.minimum.reduce([yy - y0, xx - x0, y0 + H - 1 - yy, x0 + W_ - 1 - xx]) / 16.; mix = np.clip(rim, 0, 1)[..., None]
        for A, k in ((d['O'], 0), (d['Q'], 3)):
            old, e0, e1 = (np.zeros((H, W_, 3), np.float32) for _ in range(3)); old[got] = A[at[got][:, 0], at[got][:, 1]][:, :3]; e0[got] = E0[:, k:k + 3]; e1[got] = E1[:, k:k + 3]; flat = old / shade[..., None]; num = np.maximum(flat - e0, 0) * good[..., None]; I = np.zeros_like(old); have = np.zeros((H, W_), bool)      # what is left without the straight light goes round corners: it changes slowly
            for sg in (10., 24.): g = cv2.GaussianBlur(good, (0, 0), sg); new = ~have & (g > .05); I[new] = cv2.GaussianBlur(num, (0, 0), sg)[new] / g[new][:, None]; have |= new
            spots = np.where((good > 0)[..., None], np.clip(flat / np.maximum(e0 + I, 1e-4), .5, 1.4), 1.); new = (e1 + I) * shade[..., None] * spots; new = np.where(hole[..., None], new, old * (1 - mix) + new * mix); A[at[got][:, 0], at[got][:, 1], :3] = new[got]
    return d
def turn_many(P, k): x, y = P[:, 0], P[:, 1]; k %= 4; return (x, y) if k == 0 else (y, -x) if k == 1 else (-x, -y) if k == 2 else (-y, x)
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('THREADS', max(1, os.cpu_count() - 6)))); p = Plan()
    for n in map(int, sys.argv[1:]): run(p, n)
