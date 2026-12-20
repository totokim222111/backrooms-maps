"""Plain numpy modelling kit.  A part is a list of quads with a material, metre-true uvs and a colour (r, g, b, how much the colour of the copy counts)."""
import numpy as np
MAT = []                                                                              # material names, index = id
def mid(m):
    if m not in MAT: MAT.append(m)
    return MAT.index(m)
X, Y, Z = np.eye(3); v = lambda *a: np.array(a, float); unit = lambda a: np.asarray(a, float) / max(np.linalg.norm(a), 1e-12)
class Part:
    def __init__(s): s.P, s.U, s.C, s.M, s.S = [], [], [], [], []                     # corners (4,3), uv (4,2), colour (4,4), material, smooth normals (4,3) or None
    def quad(s, p, m, c=(1, 1, 1), t=0., uv=None, n=None, off=(0, 0)):
        """corners counter clockwise seen from the front; three corners make a triangle"""
        p = [np.asarray(q, float) for q in p]; p = p + [p[2]] if len(p) == 3 else p
        if uv is None:
            k = np.cross(p[1] - p[0], p[2] - p[0]); a = int(np.abs(k).argmax()); g = np.sign(k[a]) or 1; uv = [((q[1] * g, q[2]) if a == 0 else (-q[0] * g, q[2]) if a == 1 else (q[0], q[1] * g)) for q in p]
        elif len(uv) == 3: uv = list(uv) + [uv[2]]
        s.P.append(p); s.U.append(np.asarray(uv, float) + off); cc = np.asarray(c, float); cc = np.broadcast_to(cc, (4, 3)) if cc.ndim == 1 else cc; s.C.append(np.c_[cc, np.full(4, float(t))]); s.M.append(mid(m)); s.S.append(n)
    def box(s, lo, hi, m, c=(1, 1, 1), t=0., drop='', fr=None, off=(0, 0)):
        """axis box between two corners. drop: faces left out ('z- x+').  fr: (origin, x axis, y axis, z axis) when it stands in another frame"""
        (x0, y0, z0), (x1, y1, z1) = lo, hi; d = drop.split()
        F = {'x-': ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), 'x+': ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), 'y-': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), 'y+': ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), 'z-': ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)), 'z+': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))}
        for k, q in F.items():
            if k in d: continue
            if fr is None: s.quad(q, m, c, t, off=off)
            else: o, a, b, e = fr; a0 = 'xyz'.index(k[0]); uv = [((p[1], p[2]) if a0 == 0 else (p[0], p[2]) if a0 == 1 else (p[0], p[1])) for p in q]; s.quad([o + a * p[0] + b * p[1] + e * p[2] for p in q], m, c, t, uv=uv, off=off)
    def tube(s, P, r, m, n=8, c=(1, 1, 1), t=0., caps=True, vs=1.):
        """round bar along a polyline, r one radius or one per point"""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); k = len(P); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = None; R, N = [], []; a = np.linspace(0, 2 * np.pi, n + 1)
        for i in range(k):
            d = unit(P[min(i + 1, k - 1)] - P[max(i - 1, 0)])
            if u is None: u = np.cross(d, Z if abs(d[2]) < .9 else X)
            u = unit(u - d * (u @ d)); w = np.cross(d, u); g = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; N.append(g); R.append(P[i] + g * r[i])
        for i in range(k - 1):
            for j in range(n): s.quad((R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]), m, c, t, uv=[(a[j] * max(r[i], .02), run[i] * vs), (a[j + 1] * max(r[i], .02), run[i] * vs), (a[j + 1] * max(r[i], .02), run[i + 1] * vs), (a[j] * max(r[i], .02), run[i + 1] * vs)], n=np.array([N[i][j], N[i][j + 1], N[i + 1][j + 1], N[i + 1][j]]))
        if caps:
            for R_, o in ((R[0][::-1], P[0]), (R[-1], P[-1])): [s.quad((o, R_[j], R_[j + 1]), m, c, t) for j in range(n)]
    def lathe(s, prof, m, n=16, o=(0, 0, 0), c=(1, 1, 1), t=0., ax=None, smooth=True):
        """profile [(radius, height)] going up on the outside, about z (or about ax = (x, y, z axes))"""
        e = (X, Y, Z) if ax is None else ax; a = np.linspace(0, 2 * np.pi, n + 1); o = np.asarray(o, float); g = np.cos(a)[:, None] * e[0] + np.sin(a)[:, None] * e[1]; pr = np.asarray(prof, float); d = np.diff(pr, axis=0); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; vn = np.array([unit(nn[max(i - 1, 0)] + nn[min(i, len(nn) - 1)]) for i in range(len(pr))]); run = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; rm = pr[:, 0].max()
        for i in range(len(pr) - 1):
            for j in range(n):
                q = [o + g[j] * pr[i, 0] + e[2] * pr[i, 1], o + g[j + 1] * pr[i, 0] + e[2] * pr[i, 1], o + g[j + 1] * pr[i + 1, 0] + e[2] * pr[i + 1, 1], o + g[j] * pr[i + 1, 0] + e[2] * pr[i + 1, 1]]; N = np.array([g[j] * vn[i, 0] + e[2] * vn[i, 1], g[j + 1] * vn[i, 0] + e[2] * vn[i, 1], g[j + 1] * vn[i + 1, 0] + e[2] * vn[i + 1, 1], g[j] * vn[i + 1, 0] + e[2] * vn[i + 1, 1]]) if smooth else None
                uv = [(a[j] * rm, run[i]), (a[j + 1] * rm, run[i]), (a[j + 1] * rm, run[i + 1]), (a[j] * rm, run[i + 1])]
                if pr[i, 0] < 1e-6: q, uv, N = [q[0], q[2], q[3]], [uv[0], uv[2], uv[3]], (N[[0, 2, 3, 3]] if N is not None else None)
                s.quad(q, m, c, t, uv=uv, n=N)
    def prism(s, poly, z0, z1, m, top=None, c=(1, 1, 1), t=0., bottom=False):
        """upright prism over a counter clockwise convex polygon"""
        n = len(poly); p = [v(*q, 0) for q in poly]
        for i in range(n): a, b = p[i], p[(i + 1) % n]; l = np.linalg.norm(b - a); s.quad((a + Z * z0, b + Z * z0, b + Z * z1, a + Z * z1), m, c, t, uv=[(0, z0), (l, z0), (l, z1), (0, z1)])
        for i in range(1, n - 1):
            if top: s.quad((p[0] + Z * z1, p[i] + Z * z1, p[i + 1] + Z * z1), top, c, t)
            if bottom: s.quad((p[0] + Z * z0, p[i + 1] + Z * z0, p[i] + Z * z0), m, c, t)
    def add(s, o, M=None, c=None):
        """another part, moved by a 4x4 matrix"""
        for p, u, cc, m, n in zip(o.P, o.U, o.C, o.M, o.S):
            q = np.asarray(p); f = M is not None and np.linalg.det(M[:3, :3]) < 0
            if M is not None: q = q @ M[:3, :3].T + M[:3, 3]; n = None if n is None else n @ M[:3, :3].T
            if f: q, u, cc, n = q[::-1], np.asarray(u)[::-1], cc[::-1], None if n is None else n[::-1]
            s.P.append(list(q)); s.U.append(u); s.C.append(cc if c is None else cc * np.array([*c, 1.])); s.M.append(m); s.S.append(n)
        return s
    def arrays(s):
        """triangle soup by material: {name: (pos, nrm, uv, col)}"""
        P, U, C, M = np.asarray(s.P, np.float64), np.asarray(s.U, np.float64), np.asarray(s.C, np.float64), np.asarray(s.M); d = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-12)[:, None]; N = np.repeat(d[:, None], 4, 1)
        for i, n in enumerate(s.S):
            if n is not None: N[i] = n
        out = {}
        for m in np.unique(M):
            k = np.flatnonzero(M == m); I = np.concatenate([k[:, None] * 4 + np.array([0, 1, 2]), k[:, None] * 4 + np.array([0, 2, 3])]); p = P.reshape(-1, 3)[I]; ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-9; I = I[ok].ravel(); out[MAT[m]] = tuple(a.reshape(-1, a.shape[-1])[I] for a in (P, N, U, C))
        return out
    @property
    def tris(s): return sum(len(a[0]) // 3 for a in s.arrays().values())
def rot(deg, ax='z', at=(0, 0, 0)):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); i = 'xyz'.index(ax); M = np.eye(4); a, b = (i + 1) % 3, (i + 2) % 3; M[a, a] = M[b, b] = c; M[a, b], M[b, a] = -s, s; M[:3, 3] = at; return M
def move(x=0., y=0., z=0.): M = np.eye(4); M[:3, 3] = x, y, z; return M
