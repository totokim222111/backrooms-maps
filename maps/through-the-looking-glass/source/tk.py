"""shapes in numpy. a mesh is a dict: P N (n,3)  U (n,2)  F (m,3)  M (n,4) material, scale code, seed, flags  C (n,4) tint and wear
(the shape kit of the cold shelf, plus many boxes at once, sweeps, and a per-vertex scale so that wood grain and book cloth grow with the furniture)"""
import numpy as np
MATS = 'wallpaper carpet ceiling wood doorwood paint plaster lino brass iron gilt glass leather book cloth velvet paper map china black enamel concrete jarfill lamp bulbglass tube pages moss sand bark leaf ply'.split()
MID = {n: i for i, n in enumerate(MATS)}
R = np.random.default_rng(7)
def vec(*a): return np.array(a, float)
def unit(v, ax=-1): return v / np.maximum(np.linalg.norm(v, axis=ax, keepdims=True), 1e-12)
def scode(s): return int(np.clip(np.round((np.log2(s) + 4) * 16), 0, 255))          # scale 1/16 .. 2^12 in one byte
def make(P, N, F, m, U=None, c=(1, 1, 1, 0), s=1., seed=0, flag=0):
    P = np.asarray(P, np.float32).reshape(-1, 3); n = len(P); C = np.asarray(c, float); C = np.broadcast_to(C, (n, 4)) if C.ndim == 1 else C.reshape(-1, 4)
    M = np.zeros((n, 4), np.uint8); M[:, 0] = MID[m] if isinstance(m, str) else m; M[:, 1] = scode(s); M[:, 2] = seed % 256; M[:, 3] = flag
    return dict(P=P, N=unit(np.asarray(N, float).reshape(-1, 3)).astype(np.float32), U=np.zeros((n, 2), np.float32) if U is None else np.asarray(U, np.float32).reshape(-1, 2), F=np.asarray(F, np.int32).reshape(-1, 3), M=M, C=np.clip(np.round(C * 255), 0, 255).astype(np.uint8))
def join(*L):
    L = [m for q in L for m in (q if isinstance(q, (list, tuple)) else [q]) if m is not None and len(m['P'])]
    if not L: return None
    o = np.cumsum([0] + [len(m['P']) for m in L])
    return {k: np.concatenate([m[k] + (b if k == 'F' else 0) for m, b in zip(L, o)]) for k in 'PNUFMC'}
def setm(m, mat=None, s=None, seed=None, flag=None, c=None):
    """change what a mesh is made of"""
    m = dict(m); M = m['M'].copy()
    if mat is not None: M[:, 0] = MID[mat]
    if s is not None: M[:, 1] = scode(s)
    if seed is not None: M[:, 2] = seed % 256
    if flag is not None: M[:, 3] = flag
    m['M'] = M
    if c is not None: C = m['C'].copy(); C[:, :len(c)] = np.clip(np.round(np.asarray(c) * 255), 0, 255); m['C'] = C
    return m
def quads(nu, nv, flip=False, wrap=False):
    i = np.arange(nu - (0 if wrap else 1))[:, None]; j = np.arange(nv - 1)[None]; a = i * nv + j; b = ((i + 1) % nu) * nv + j; f = np.stack([np.stack([a, b, b + 1], -1), np.stack([a, b + 1, a + 1], -1)], -2).reshape(-1, 3)
    return f[:, ::-1] if flip else f
def facen(P, F, weld=1e-4):
    """smooth normals, shared across copies of a point"""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); _, inv = np.unique(np.round(P / weld).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        for a in range(3): N[:, a] += np.bincount(inv[F[:, k]], fn[:, a], len(N))
    return unit(N[inv])
def rmat(rz=0., rx=0., ry=0.):
    a, b, g = rz, rx, ry; Z = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Y = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]]); return Z @ X @ Y
def turn(m, pos=(0, 0, 0), rz=0, rx=0, ry=0, s=1.): return affine(m, rmat(rz, rx, ry), pos, s)
def affine(m, A, pos=(0, 0, 0), s=1.):
    if m is None: return None
    return {**m, 'P': (m['P'] * s @ np.asarray(A).T + np.asarray(pos, float)).astype(np.float32), 'N': unit(m['N'] @ np.asarray(A).T).astype(np.float32)}
def tint(m, c): C = m['C'].copy(); C[:, :3] = np.clip(C[:, :3] * np.asarray(c), 0, 255); return {**m, 'C': C}
def ax(lo, hi, r, step, seg):
    t = np.tan(np.linspace(np.pi / 4, 0, seg + 1)) * r; n = max(int(np.ceil((hi - lo - 2 * r) / step)), 1); return np.unique(np.concatenate([lo + r - t, np.linspace(lo + r, hi - r, n + 1), hi - r + t]).round(7))
def rbox(lo, hi, m, r=.1, step=2., seg=3, c=(1, 1, 1, 0), skip='', s=1., seed=0, flag=0, wear=1.):
    """a box with rounded edges. skip: sides left out, like '-z'. the fourth tint channel is the wear of the edges"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); r = min(r, float((hi - lo).min()) * .499); A = [ax(lo[k], hi[k], r, step, seg) for k in range(3)]; out = []
    for k in range(3):
        for sg in (0, 1):
            if ('-+'[sg] + 'xyz'[k]) in skip: continue
            i, j = (k + 1) % 3, (k + 2) % 3; a, b = np.meshgrid(A[i], A[j], indexing='ij'); q = np.zeros(a.shape + (3,)); q[..., i] = a; q[..., j] = b; q[..., k] = hi[k] if sg else lo[k]; e = np.clip(q, lo + r, hi - r); n = unit(q - e)
            cc = np.broadcast_to(np.asarray(c, float), a.shape + (4,)).copy(); cc[..., 3] = np.clip((1 - np.abs(n).max(-1)) * 3.4, 0, 1) * wear if wear else cc[..., 3]
            out.append(make(e + n * r, n, quads(len(A[i]), len(A[j]), not sg), m, np.stack([(a - lo[i]) / (hi[i] - lo[i]), (b - lo[j]) / (hi[j] - lo[j])], -1), cc, s, seed, flag))
    return join(out)
# ---- many rounded boxes at once (books, boards, tiles): one template, scaled and turned
_T = {}; _NQ = np.array([1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64])
def _template(seg, n):
    if (seg, n) not in _T:
        t = np.tan(np.linspace(np.pi / 4, 0, seg + 1)) * .5; A = [np.unique(np.concatenate([-.5 - t, np.linspace(-.5, .5, k + 1), .5 + t]).round(7)) for k in n]; Q, NN, F, PA = [], [], [], []; o = 0
        for k in range(3):
            i, j = (k + 1) % 3, (k + 2) % 3; a, b = np.meshgrid(A[i], A[j], indexing='ij')
            for sg in (0, 1): q = np.zeros(a.shape + (3,)); q[..., i] = a; q[..., j] = b; q[..., k] = 1 if sg else -1; e = np.clip(q, -.5, .5); Q.append(e.reshape(-1, 3) * 2); NN.append(unit(q - e).reshape(-1, 3)); F.append(quads(len(A[i]), len(A[j]), not sg) + o); PA.append(np.full(a.size, k * 2 + sg)); o += a.size
        nn = np.vstack(NN); _T[seg, n] = dict(sg=np.vstack(Q), n=nn, F=np.vstack(F), w=np.clip((1 - np.abs(nn).max(1)) * 3.4, 0, 1), patch=np.concatenate(PA))
    return _T[seg, n]
STEP = .24; GRAIN = {MID[k] for k in ('wood', 'doorwood')}
def boxes(c, h, r, mat, R=None, col=(1, 1, 1), s=1., seed=0, flag=0, seg=1, skip='', wear=1., step=None):
    """N boxes: centres c (N,3), half sizes h (N,3), edge radius r (N), turned by R (N,3,3) or one matrix. col (N,3) or one colour, s scale (N) or one, seed (N) or one.
    step: longest stretch without a point, in furniture metres (light is kept in the points). wood gets the direction of its grain in the flag"""
    c = np.atleast_2d(np.asarray(c, float)); n = len(c)
    if n == 0: return None
    h = np.broadcast_to(np.asarray(h, float), (n, 3)); r = np.minimum(np.broadcast_to(np.asarray(r, float), (n,)), h.min(1) * .499); R = np.broadcast_to(np.eye(3) if R is None else np.asarray(R, float), (n, 3, 3)); col = np.broadcast_to(np.asarray(col, float), (n, 3)); s = np.broadcast_to(np.asarray(s, float), (n,)); seed = np.broadcast_to(np.asarray(seed), (n,)); wear = np.broadcast_to(np.asarray(wear, float), (n,)); mid = MID[mat] if isinstance(mat, str) else mat
    fl = np.full(n, max(flag, 0))
    if mid in GRAIN and flag == 0: k = np.argmax(h, 1); d = np.abs(np.take_along_axis(R, k[:, None, None].repeat(3, 1), 2)[:, :, 0]); fl = np.array([1, 2, 0])[np.argmax(d, 1)]
    step = (1e9 if mid == MID['book'] else STEP) if step is None else step; k = np.ceil(2 * h / (step * s[:, None])); q = _NQ[np.minimum(np.searchsorted(_NQ, k), len(_NQ) - 1)]; key, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel()
    return join([_boxes(c[i], h[i], r[i], mid, R[i], col[i], s[i], seed[i], fl[i], flag < 0, _template(seg, tuple(int(x) for x in t)), skip, wear[i]) for g, t in enumerate(key) for i in [np.flatnonzero(inv == g)]])
def _boxes(c, h, r, mat, R, col, s, seed, flag, pflag, T, skip, wear):
    n = len(c); keep = np.ones(len(T['sg']), bool)
    for q in [skip[i:i + 2] for i in range(0, len(skip), 2)]: keep &= T['patch'] != ('xyz'.index(q[1]) * 2 + (q[0] == '+'))
    vi = np.flatnonzero(keep); remap = -np.ones(len(keep), np.int64); remap[vi] = np.arange(len(vi)); F = remap[T['F']]; F = F[(F >= 0).all(1)]; sg, nn = T['sg'][vi], T['n'][vi]; m_ = len(vi)
    L = sg[None] * (h - r[:, None])[:, None] + nn[None] * r[:, None, None]                                  # (n, m, 3) local
    U = np.zeros((n, m_, 2)); pa = T['patch'][vi]
    for p in range(6):
        k = p // 2; i, j = (k + 1) % 3, (k + 2) % 3; w = pa == p; U[:, w, 0] = (L[:, w, i] + h[:, None, i]) / (2 * h[:, None, i]); U[:, w, 1] = (L[:, w, j] + h[:, None, j]) / (2 * h[:, None, j])
    L = np.einsum('nij,nmj->nmi', R, L); N = np.einsum('nij,mj->nmi', R, nn); P = (L + c[:, None]).reshape(-1, 3); C = np.concatenate([np.repeat(col, m_, 0), np.tile(T['w'][vi], n)[:, None] * np.repeat(wear, m_)[:, None]], 1)
    out = make(P, N.reshape(-1, 3), (F[None] + (np.arange(n) * m_)[:, None, None]).reshape(-1, 3), mat, U.reshape(-1, 2), C)
    out['M'][:, 1] = np.repeat(np.clip(np.round((np.log2(s) + 4) * 16), 0, 255).astype(np.uint8), m_); out['M'][:, 2] = np.repeat(seed % 256, m_).astype(np.uint8); out['M'][:, 3] = np.tile(pa, n) if pflag else np.repeat(flag, m_)
    return out
def lathe(prof, m, seg=48, c=(1, 1, 1, 0), crease=38, arc=(0, 2 * np.pi), step=None, wob=None, s=1., seed=0):
    """turn a profile (r, z), from bottom to top with the outside on the right, about z"""
    p = np.asarray(prof, float)
    if step: q = [p[0]]; [q.extend(np.linspace(a, b, max(int(np.ceil(np.hypot(*(b - a)) / step)), 1) + 1)[1:]) for a, b in zip(p[:-1], p[1:])]; p = np.array(q)
    d = np.diff(p, axis=0); k = np.hypot(*d.T) > 1e-9; p = p[np.r_[True, k]]; d = unit(np.diff(p, axis=0)); ang = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))); cut = [0, *(np.flatnonzero(ang > crease) + 1), len(p) - 1]; th = np.linspace(*arc, seg + 1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; out = []
    for a, b in zip(cut[:-1], cut[1:]):
        q = p[a:b + 1]; e = d[a:b]; t = unit(np.vstack([e[:1], e[:-1] + e[1:], e[-1:]])); n = np.stack([t[:, 1], -t[:, 0]], 1); rr = q[None, :, 0] * (np.ones((seg + 1, 1)) if wob is None else wob(th)[:, None]); P = np.stack([np.cos(th)[:, None] * rr, np.sin(th)[:, None] * rr, np.broadcast_to(q[None, :, 1], rr.shape)], -1); N = np.stack([np.cos(th)[:, None] * n[None, :, 0], np.sin(th)[:, None] * n[None, :, 0], np.broadcast_to(n[None, :, 1], rr.shape)], -1); U = np.stack(np.broadcast_arrays(th[:, None] / (2 * np.pi), L[None, a:b + 1] / max(L[-1], 1e-9)), -1); out.append(make(P, N, quads(seg + 1, b - a + 1), m, U, c, s, seed))
    return join(out)
def tube(path, r, m, sides=10, c=(1, 1, 1, 0), caps=True, s=1., seed=0):
    p = np.asarray(path, float); t = unit(np.gradient(p, axis=0)); u = np.zeros_like(p); a = vec(0, 0, 1) if abs(t[0][2]) < .9 else vec(1, 0, 0); u[0] = unit(np.cross(t[0], a))
    for i in range(1, len(p)): v = u[i - 1] - t[i] * (u[i - 1] @ t[i]); u[i] = unit(v)
    w = np.cross(t, u); th = np.linspace(0, 2 * np.pi, sides + 1); r = np.broadcast_to(np.asarray(r, float), (len(p),)); n = np.cos(th)[:, None, None] * u + np.sin(th)[:, None, None] * w; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = [make(p + n * r[None, :, None], n, quads(sides + 1, len(p)), m, np.stack(np.broadcast_arrays(th[:, None] / (2 * np.pi), L[None] / max(L[-1], 1e-9)), -1), c, s, seed)]
    if caps:
        for i, sg in ((0, -1), (-1, 1)):
            f = np.array([[0, k + 1, (k + 1) % sides + 1] for k in range(sides)]); f = f if sg > 0 else f[:, ::-1]; o.append(make(np.vstack([p[i], p[i] + n[:-1, i] * r[i]]), np.broadcast_to(t[i] * sg, (sides + 1, 3)), f, m, None, c, s, seed))
    return join(o)
def bend(pts, n=8, r=None):
    """a polyline with rounded corners"""
    p = [np.asarray(q, float) for q in pts]; o = [p[0]]
    for a, b, d in zip(p[:-2], p[1:-1], p[2:]): q = min(r or 1e9, np.linalg.norm(a - b) * .48, np.linalg.norm(d - b) * .48); s_, e = b + unit(a - b) * q, b + unit(d - b) * q; t = np.linspace(0, 1, n)[:, None]; o.extend((1 - t) ** 2 * s_ + 2 * t * (1 - t) * b + t * t * e)
    o.append(p[-1]); return np.array(o)
def surf(P, m, c=(1, 1, 1, 0), U=None, flip=False, wrap=False, s=1., seed=0):
    nu, nv = P.shape[:2]; Q = P.reshape(-1, 3); F = quads(nu, nv, flip, wrap)
    if U is None: U = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'), -1)
    return make(Q, facen(Q, F), F, m, U, c if np.ndim(c) == 1 else np.asarray(c).reshape(-1, 4), s, seed)
def card(o, a, b, m, c=(1, 1, 1, 0), n=1, s=1., seed=0, nb=None):
    nb = nb or n; u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, nb + 1), indexing='ij'); o, a, b = (np.asarray(q, float) for q in (o, a, b)); return make(o + u[..., None] * a + v[..., None] * b, np.broadcast_to(unit(np.cross(a, b)), (n + 1, nb + 1, 3)), quads(n + 1, nb + 1), m, np.stack([u, v], -1), c, s, seed)
def sweep(prof, path, m, up=(0, 0, 1), closed=False, c=(1, 1, 1, 0), s=1., seed=0):
    """a moulding: profile (a, b) with a out to the side, b up, carried along a polyline with mitred corners"""
    p = np.asarray(path, float); q = np.asarray(prof, float); up = np.asarray(up, float); n = len(p)
    seg = unit(np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)); side = unit(np.cross(seg, up)); S = np.zeros((n, 3))
    for i in range(n):
        a = side[i - 1] if (i > 0 or closed) else side[0]; b = side[i] if (i < len(side) and (i < n - 1 or closed)) else side[-1]; mid = unit(a + b); S[i] = mid / max(mid @ b, .3)
    P = p[:, None] + q[None, :, 0, None] * S[:, None] + q[None, :, 1, None] * up
    if closed: P = np.concatenate([P, P[:1]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]; U = np.stack(np.broadcast_arrays(L[:, None], np.linspace(0, 1, len(q))[None]), -1)
    out = surf(P, m, c, U, s=s, seed=seed); j = np.argmax(np.abs(q[:, 1])); sg = np.sign(q[j, 1]) or 1.; w = q[:, 1] * sg; k = np.flatnonzero(w > .6 * w.max())           # the crest of the moulding must look away from what it sits on
    if (out['N'].reshape(P.shape)[:, k] @ (up * sg)).mean() < 0: out['N'] = -out['N']; out['F'] = out['F'][:, ::-1]
    return out
def extrude(poly, z0, z1, m, c=(1, 1, 1, 0), s=1., seed=0, caps=True):
    """a straight prism over a closed outline in xy (counter clockwise)"""
    q = np.asarray(poly, float); n = len(q); P = np.stack([np.c_[q, np.full(n, z)] for z in (z0, z1)], 1); P = np.concatenate([P, P[:1]]); e = unit(np.diff(np.vstack([q, q[:1]]), axis=0)); nn = np.c_[e[:, 1], -e[:, 0], np.zeros(n)]
    Q = []; N = []; F = []
    for i in range(n): a, b = q[i], q[(i + 1) % n]; k = len(Q); Q += [[*a, z0], [*b, z0], [*b, z1], [*a, z1]]; N += [nn[i]] * 4; F += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    out = [make(Q, N, F, m, None, c, s, seed)]
    if caps:
        from scipy.spatial import Delaunay
        tr = Delaunay(q).simplices; ok = np.array([_inside(q, q[t].mean(0)) for t in tr]); tr = tr[ok]
        for z, sg in ((z0, -1), (z1, 1)): t = tr if sg > 0 else tr[:, ::-1]; out.append(make(np.c_[q, np.full(n, z)], np.broadcast_to([0, 0, sg], (n, 3)), t, m, q, c, s, seed))
    return join(out)
def _inside(poly, p):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]: c = not c
    return c
# ---- noise
import numba as nb
_p = np.random.default_rng(3).permutation(4096).astype(np.int64); _g = unit(np.random.default_rng(4).normal(size=(4096, 3)))
@nb.njit(parallel=True, fastmath=True, cache=True)
def _fbm(q, o, lac, p, g):
    n = len(q); out = np.empty(n, np.float64)
    for k in nb.prange(n):
        x, y, z = q[k, 0], q[k, 1], q[k, 2]; s = 0.; a = 1.; t = 0.
        for e in range(o):
            X, Y, Z = x + 13.7 * e, y + 13.7 * e, z + 13.7 * e; i, j, l = int(np.floor(X)), int(np.floor(Y)), int(np.floor(Z)); u, v, w = X - i, Y - j, Z - l; U = u * u * u * (u * (u * 6 - 15) + 10); V = v * v * v * (v * (v * 6 - 15) + 10); W = w * w * w * (w * (w * 6 - 15) + 10); r = 0.
            for dx in range(2):
                for dy in range(2):
                    for dz in range(2): h = p[(p[(p[(i + dx) & 4095] + j + dy) & 4095] + l + dz) & 4095]; r += (g[h, 0] * (u - dx) + g[h, 1] * (v - dy) + g[h, 2] * (w - dz)) * (U if dx else 1 - U) * (V if dy else 1 - V) * (W if dz else 1 - W)
            s += a * r * 1.5; t += a; a *= .5; x *= lac; y *= lac; z *= lac
        out[k] = s / t
    return out
def fbm(q, o=4, lac=2.03): q = np.asarray(q, float); return _fbm(q.reshape(-1, 3).copy(), o, lac, _p, _g).reshape(q.shape[:-1])
def ss(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def wobble(m, amp, freq, seed=0, keep_z=False):
    """push the points along their normals a little: nothing made by hand is quite straight"""
    if m is None: return m
    d = fbm(m['P'] * freq + seed * 3.1, 2) * amp; P = m['P'] + m['N'] * d[:, None]
    if keep_z: P[:, 2] = m['P'][:, 2]
    return {**m, 'P': P.astype(np.float32)}
