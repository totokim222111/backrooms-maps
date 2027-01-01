"""kit.py: mesh kit in plain numpy. Metres, z up, normals outward, uv in metres unless given. bend(): a flat street (x along, y across, z up) onto the inside of a drum."""
import numpy as np
from mats import mid
X, Y, Z = np.eye(3); v3 = lambda *a: np.array(a, float); unit = lambda a: np.asarray(a, float) / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def col(c): c = np.asarray(c, float); return np.r_[c, 1.] if c.shape == (3,) else c
class Mesh:
    def __init__(s): s.v, s.n, s.u, s.c, s.i, s.m, s.f, s.k = [], [], [], [], [], [], [], 0; s.face = 0
    def raw(s, P, N, U, I, m, c=(1, 1, 1)):
        P = np.asarray(P, float).reshape(-1, 3); I = np.asarray(I, int).reshape(-1, 3); c = np.asarray(c, float); c = np.broadcast_to(c[..., :3], (len(P), 3)); s.v.append(P); s.n.append(np.broadcast_to(np.asarray(N, float), P.shape)); s.u.append(np.broadcast_to(np.asarray(U, float), (len(P), 2))); s.c.append(c)
        s.i.append(I + s.k); s.m.append(np.full(len(I), mid(m))); s.f.append(np.full(len(I), s.face)); s.k += len(P); return s
    def panel(s, o, a, b, m, c=(1, 1, 1), step=None, uv=None, two=False):
        """flat sheet o + a x + b y, normal a x b; uv in metres along a and b, or uv=(u0, v0, u1, v1)"""
        o, a, b = map(lambda q: np.asarray(q, float), (o, a, b)); la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 1e-6 or lb < 1e-6: return s
        na = nb = 1
        if step: na, nb = max(1, int(np.ceil(la / step - 1e-6))), max(1, int(np.ceil(lb / step - 1e-6)))
        x, y = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb + 1)); x, y = x.ravel(), y.ravel(); P = o + x[:, None] * a + y[:, None] * b; U = np.stack([x * la, y * lb], 1) if uv is None else np.stack([uv[0] + x * (uv[2] - uv[0]), uv[1] + y * (uv[3] - uv[1])], 1)
        k = (np.arange(nb)[:, None] * (na + 1) + np.arange(na)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + na + 2], 1), np.stack([k, k + na + 2, k + na + 1], 1)]); n = unit(np.cross(a, b)); s.raw(P, n, U, I, m, c)
        if two: s.raw(P, -n, U, I[:, ::-1], m, c)
        return s
    def quad(s, p, m, c=(1, 1, 1), uv=None): p = np.asarray(p, float); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); uv = np.array([(0, 0), (np.linalg.norm(p[1] - p[0]), 0), (np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])), (0, np.linalg.norm(p[3] - p[0]))]) if uv is None else np.asarray(uv, float); return s.raw(p, n, uv, [[0, 1, 2], [0, 2, 3]], m, c)
    def box(s, lo, hi, m, c=(1, 1, 1), step=None, drop='', uv=None):
        (x0, y0, z0), (x1, y1, z1) = lo, hi; dx, dy, dz = x1 - x0, y1 - y0, z1 - z0; F = {'z+': ((x0, y0, z1), X * dx, Y * dy), 'z-': ((x0, y1, z0), X * dx, -Y * dy), 'y-': ((x0, y0, z0), X * dx, Z * dz), 'y+': ((x1, y1, z0), -X * dx, Z * dz), 'x+': ((x1, y0, z0), Y * dy, Z * dz), 'x-': ((x0, y1, z0), -Y * dy, Z * dz)}
        for k, (o, a, b) in F.items():
            if k not in drop: s.panel(o, a, b, m, c, step, uv)
        return s
    def bev(s, lo, hi, m, r=.02, c=(1, 1, 1), seg=2):
        """box with rounded edges: a cube sphere pushed out to the corners"""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); r = min(r, (hi - lo).min() * .499); n = seg + 1; t = np.r_[np.linspace(-1, 0, n), np.linspace(0, 1, n)]; g = np.r_[-np.ones(n), np.ones(n)]
        for a in range(3):
            for sg in (-1, 1):
                b, d = (a + 1) % 3, (a + 2) % 3; A, B = np.meshgrid(np.arange(2 * n), np.arange(2 * n)); A, B = A.ravel(), B.ravel(); D = np.zeros((len(A), 3)); ta = np.tan(np.pi / 4 * t); D[:, b] = ta[A]; D[:, d] = ta[B]; D[:, a] = sg; D = unit(D); C = np.zeros_like(D); C[:, b] = g[A]; C[:, d] = g[B]; C[:, a] = sg; P = (lo + hi) / 2 + C * ((hi - lo) / 2 - r) + D * r
                k = (np.arange(2 * n - 1)[:, None] * 2 * n + np.arange(2 * n - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 2 * n + 1], 1), np.stack([k, k + 2 * n + 1, k + 2 * n], 1)]); I = I if sg > 0 else I[:, ::-1]; s.raw(P, D, P[:, [b, d]], I, m, c)
        return s
    def tube(s, P, r, m, n=8, c=(1, 1, 1), caps=True, closed=False, vs=1.):
        P = np.asarray(P, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), k); T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); u = np.cross(T[0], Z if abs(T[0][2]) < .9 else X); u = unit(u); R = np.empty((k, 3))
        for i in range(k): u = unit(u - T[i] * (u @ T[i])); R[i] = u
        W = np.cross(T, R); a = np.linspace(0, 2 * np.pi, n + 1); G = np.cos(a)[None, :, None] * R[:, None] + np.sin(a)[None, :, None] * W[:, None]; Q = P[:, None] + G * r[:, None, None]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if closed: Q = np.concatenate([Q, Q[:1]]); G = np.concatenate([G, G[:1]]); run = np.r_[run, run[-1] + np.linalg.norm(P[0] - P[-1])]
        kk = len(Q); U = np.stack(np.broadcast_arrays(a[None] * r.max(), run[:, None] * vs), -1); q = (np.arange(kk - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)]); s.raw(Q, G.reshape(-1, 3), U.reshape(-1, 2), I, m, c)
        if caps and not closed:
            for e, sg in ((0, -1), (-1, 1)): j = np.arange(n); I = np.stack([np.zeros(n, int), j + 1, j + 2], 1); s.raw(np.r_[P[e][None], Q[e]], T[e] * sg, 0, I if sg > 0 else I[:, ::-1], m, c)
        return s
    def lathe(s, prof, m, n=24, o=(0, 0, 0), c=(1, 1, 1), ax=None, hard=40., a0=0., a1=2 * np.pi, us=None):
        """profile [(r, z)] going up along the outside; corners sharper than `hard` degrees stay hard"""
        e = (X, Y, Z) if ax is None else ax; pr = np.asarray(prof, float); d = np.diff(pr, axis=0); L = np.linalg.norm(d, axis=1); nn = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(L, 1e-9)[:, None]; run = np.r_[0, np.cumsum(L)]; a = np.linspace(a0, a1, n + 1); g = np.cos(a)[:, None] * e[0] + np.sin(a)[:, None] * e[1]; rm = pr[:, 0].max() if us is None else us; o = np.asarray(o, float)
        for i in range(len(pr) - 1):
            if L[i] < 1e-9: continue
            na = nn[i] if i == 0 or nn[i] @ nn[i - 1] < np.cos(np.radians(hard)) else unit(nn[i] + nn[i - 1]); nb = nn[i] if i == len(nn) - 1 or nn[i] @ nn[i + 1] < np.cos(np.radians(hard)) else unit(nn[i] + nn[i + 1]); P = []; N = []; U = []
            for (r, z), w, y in ((pr[i], na, run[i]), (pr[i + 1], nb, run[i + 1])): P.append(o + g * r + e[2] * z); N.append(g * w[0] + e[2] * w[1]); U.append(np.stack([a * rm, np.full(n + 1, y)], 1))
            q = np.arange(n); I = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)]); s.raw(np.concatenate(P), np.concatenate(N), np.concatenate(U), I, m, c)
        return s
    def disc(s, o, r, m, n=32, c=(1, 1, 1), up=1, r0=0., uv01=False):
        a = np.linspace(0, 2 * np.pi, n + 1); g = np.stack([np.cos(a), np.sin(a), 0 * a], 1); o = np.asarray(o, float); P = np.concatenate([o + g * r0, o + g * r]); U = (np.concatenate([g * r0, g * r])[:, :2] / (2 * r) + .5) if uv01 else P[:, :2]; q = np.arange(n); I = np.concatenate([np.stack([q, q + n + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + 1], 1)]); return s.raw(P, Z * up, U, I if up > 0 else I[:, ::-1], m, c)
    def poly(s, pts, z0, z1, m, top=None, c=(1, 1, 1), step=None, ct=None):
        """upright prism over a counter clockwise convex outline"""
        n = len(pts); p = [v3(q[0], q[1], 0) for q in pts]
        for i in range(n): s.panel(p[i] + Z * z0, p[(i + 1) % n] - p[i], Z * (z1 - z0), m, c, step)
        if top: s.raw(np.array(p) + Z * z1, Z, np.array(p)[:, :2], [[0, i, i + 1] for i in range(1, n - 1)], top, c if ct is None else ct)
        return s
    def one(s):
        """everything in one block, so that copies are cheap"""
        o = Mesh(); o.v, o.n, o.u, o.c, o.i, o.m, o.f = ([np.concatenate(a)] for a in (s.v, s.n, s.u, s.c, s.i, s.m, s.f)); o.k = s.k; return o
    def add(s, o, M=None, c=None, face=None):
        Q = None if M is None else np.linalg.inv(M[:3, :3])
        for P, N, U, C in zip(o.v, o.n, o.u, o.c): s.v.append(P if M is None else P @ M[:3, :3].T + M[:3, 3]); s.n.append(N if M is None else unit(N @ Q)); s.u.append(U); s.c.append(C if c is None else C * np.asarray(c, float))
        fl = M is not None and np.linalg.det(M[:3, :3]) < 0
        for I, m, f in zip(o.i, o.m, o.f): s.i.append((I[:, ::-1] if fl else I) + s.k); s.m.append(m); s.f.append(f if face is None else np.full(len(f), face))
        s.k += o.k; return s
    def done(s): return dict(v=np.concatenate(s.v).astype('f4'), n=unit(np.concatenate(s.n)).astype('f4'), u=np.concatenate(s.u).astype('f4'), c=np.concatenate(s.c).astype('f4'), i=np.concatenate(s.i).astype('i4'), m=np.concatenate(s.m).astype('i4'), f=np.concatenate(s.f).astype('i4'))
    @property
    def tris(s): return sum(map(len, s.i))
def mat(R=None, p=(0, 0, 0), k=1.): M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) * np.asarray(k); M[:3, 3] = p; return M
def rot(a, ax='z', p=(0, 0, 0), k=1.): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); i = 'xyz'.index(ax); R = np.eye(3); a_, b = (i + 1) % 3, (i + 2) % 3; R[a_, a_] = R[b, b] = c; R[a_, b], R[b, a_] = -s, s; return mat(R, p, k)
def aff(ex, ey, ez, p=(0, 0, 0)): return mat(np.stack([ex, ey, ez], 1), p)
def bend(o, R, phi0=0., z0=0.):
    """flat x (along) y (across) z (up, 0 = ground of radius R) -> inside of a drum: phi = phi0 + x / R, axis z = z0 - y, radius R - z"""
    B = Mesh(); 
    for P, N in zip(o.v, o.n):
        a = phi0 + P[:, 0] / R; c, s = np.cos(a), np.sin(a); r = R - P[:, 2]; B.v.append(np.stack([r * c, r * s, z0 - P[:, 1]], 1)); t = np.stack([-s, c, 0 * a], 1); u = np.stack([-c, -s, 0 * a], 1); B.n.append(unit(t * N[:, :1] + u * N[:, 2:] - Z * N[:, 1:2]))
    B.u, B.c, B.i, B.m, B.f, B.k = list(o.u), list(o.c), list(o.i), list(o.m), list(o.f), o.k; return B
def cut(o, step):
    """long triangles split until no edge is longer than step (metres): so that a bent sheet stays round and light has corners to sit on"""
    o = o.one(); P, N, U, C, I, m, f = o.v[0], o.n[0], o.u[0], o.c[0], o.i[0], o.m[0], o.f[0]
    for _ in range(14):
        E = np.stack([np.linalg.norm(P[I[:, (k + 1) % 3]] - P[I[:, k]], axis=1) for k in range(3)], 1); j = E.argmax(1); L = E[np.arange(len(I)), j]; w = L > step
        if not w.any(): break
        T = I[w]; jw = j[w]; a, b, c = T[np.arange(len(T)), jw], T[np.arange(len(T)), (jw + 1) % 3], T[np.arange(len(T)), (jw + 2) % 3]; lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype(np.int64) * len(P) + hi; q, first, inv = np.unique(key, return_index=True, return_inverse=True); A_, B_ = lo[first], hi[first]; n = len(P); mid_ = n + inv
        P = np.concatenate([P, (P[A_] + P[B_]) / 2]); N = np.concatenate([N, unit(N[A_] + N[B_])]); U = np.concatenate([U, (U[A_] + U[B_]) / 2]); C = np.concatenate([C, (C[A_] + C[B_]) / 2]); I = np.concatenate([I[~w], np.stack([a, mid_, c], 1), np.stack([mid_, b, c], 1)]); m = np.concatenate([m[~w], m[w], m[w]]); f = np.concatenate([f[~w], f[w], f[w]])
    B = Mesh(); B.v, B.n, B.u, B.c, B.i, B.m, B.f, B.k = [P], [N], [U], [C], [I], [m], [f], len(P); return B
def boxes(m, lo, hi, mt, c, drop='z-'):
    """many plain boxes at once"""
    lo, hi, c = np.asarray(lo, float), np.asarray(hi, float), np.broadcast_to(np.asarray(c, float), (len(lo), 3)); n = len(lo)
    for f, ax, s in (('z+', 2, 1), ('z-', 2, 0), ('y+', 1, 1), ('y-', 1, 0), ('x+', 0, 1), ('x-', 0, 0)):
        if f in drop: continue
        a, b = (ax + 1) % 3, (ax + 2) % 3; P = np.empty((n, 4, 3)); w = (hi if s else lo)[:, ax]
        for j, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): P[:, j, ax] = w; P[:, j, a] = np.where(u, hi[:, a], lo[:, a]); P[:, j, b] = np.where(v, hi[:, b], lo[:, b])
        N = np.zeros(3); N[ax] = 1 if s else -1; k = np.arange(n)[:, None] * 4; I = np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]); I = I if s else I[:, ::-1]; m.raw(P.reshape(-1, 3), N, P.reshape(-1, 3)[:, [a, b]], I, mt, np.repeat(c, 4, 0))
    return m
