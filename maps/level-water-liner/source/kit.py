"""shapes in numpy. a mesh is a dict: P N (n,3)  U (n,2)  F (m,3)  M (n) material  C (n,4) tint and mask"""
import numpy as np
MATS = 'paint teak walnut carpet pile wallpaper tile deck brass steel chrome black rubber porcelain cloth paper glassdark emit crystal plaster ceil leaf ivory hullred hullblack plastic mirror grate cream wood oxide cardb'.split()
MID = {n: i for i, n in enumerate(MATS)}
R = np.random.default_rng(7)
def vec(*a): return np.array(a, float)
def unit(v, ax=-1): return v / np.maximum(np.linalg.norm(v, axis=ax, keepdims=True), 1e-12)
def make(P, N, F, m, U=None, c=(1, 1, 1, 0)):
    P = np.asarray(P, np.float32).reshape(-1, 3); n = len(P); C = np.asarray(c, float); C = np.broadcast_to(C, (n, 4)) if C.ndim == 1 else C
    return dict(P=P, N=unit(np.asarray(N, float).reshape(-1, 3)).astype(np.float32), U=np.zeros((n, 2), np.float32) if U is None else np.asarray(U, np.float32).reshape(-1, 2), F=np.asarray(F, np.int32).reshape(-1, 3), M=np.full(n, MID[m] if isinstance(m, str) else m, np.uint8) if np.ndim(m) == 0 else np.asarray(m, np.uint8), C=np.clip(np.round(C * 255), 0, 255).astype(np.uint8))
def join(*L):
    L = [m for q in L for m in (q if isinstance(q, (list, tuple)) else [q]) if m is not None and len(m['P'])]; o = np.cumsum([0] + [len(m['P']) for m in L])
    return {k: np.concatenate([m[k] + (b if k == 'F' else 0) for m, b in zip(L, o)]) for k in 'PNUFMC'}
def quads(nu, nv, flip=False, wrap=False):
    i = np.arange(nu - (0 if wrap else 1))[:, None]; j = np.arange(nv - 1)[None]; a = i * nv + j; b = ((i + 1) % nu) * nv + j; f = np.stack([np.stack([a, b, b + 1], -1), np.stack([a, b + 1, a + 1], -1)], -2).reshape(-1, 3)
    return f[:, ::-1] if flip else f
def facen(P, F, weld=1e-4):
    """smooth normals, shared across copies of a point"""
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); _, inv = np.unique(np.round(P / weld).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        for a in range(3): N[:, a] += np.bincount(inv[F[:, k]], fn[:, a], len(N))
    return unit(N[inv])
def turn(m, pos=(0, 0, 0), rz=0, rx=0, ry=0, s=1.):
    a, b, g = rz, rx, ry; Z = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Y = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]]); A = Z @ X @ Y; return affine(m, A, pos, s)
def affine(m, A, pos=(0, 0, 0), s=1.): return {**m, 'P': (m['P'] * s @ A.T + np.asarray(pos, float)).astype(np.float32), 'N': (m['N'] @ A.T).astype(np.float32)}
def tint(m, c): C = m['C'].copy(); C[:, :3] = np.clip(C[:, :3] * np.asarray(c), 0, 255); return {**m, 'C': C}
def ax(lo, hi, r, step, seg):
    t = np.tan(np.linspace(np.pi / 4, 0, seg + 1)) * r; n = max(int(np.ceil((hi - lo - 2 * r) / step)), 1); return np.unique(np.concatenate([lo + r - t, np.linspace(lo + r, hi - r, n + 1), hi - r + t]).round(6))
def rbox(lo, hi, m, r=.1, step=2., seg=3, c=(1, 1, 1, 0), skip=''):
    """a box with rounded edges. skip: sides left out, like '-z'"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); r = min(r, float((hi - lo).min()) * .499); A = [ax(lo[k], hi[k], r, step, seg) for k in range(3)]; out = []
    for k in range(3):
        for s in (0, 1):
            if ('-+'[s] + 'xyz'[k]) in skip: continue
            i, j = (k + 1) % 3, (k + 2) % 3; a, b = np.meshgrid(A[i], A[j], indexing='ij'); q = np.zeros(a.shape + (3,)); q[..., i] = a; q[..., j] = b; q[..., k] = hi[k] if s else lo[k]; e = np.clip(q, lo + r, hi - r); n = unit(q - e); out.append(make(e + n * r, n, quads(len(A[i]), len(A[j]), not s), m, np.stack([a, b], -1), c))
    return join(out)
def lathe(prof, m, seg=48, c=(1, 1, 1, 0), crease=38, arc=(0, 2 * np.pi), step=None, wob=None):
    """turn a profile (r, z), from bottom to top with the outside on the right, about z"""
    p = np.asarray(prof, float)
    if step: q = [p[0]]; [q.extend(np.linspace(a, b, max(int(np.ceil(np.hypot(*(b - a)) / step)), 1) + 1)[1:]) for a, b in zip(p[:-1], p[1:])]; p = np.array(q)
    d = np.diff(p, axis=0); k = np.hypot(*d.T) > 1e-9; p = p[np.r_[True, k]]; d = unit(np.diff(p, axis=0)); ang = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))); cut = [0, *(np.flatnonzero(ang > crease) + 1), len(p) - 1]; full = abs(arc[1] - arc[0] - 2 * np.pi) < 1e-6; th = np.linspace(*arc, seg + 1); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; out = []
    for a, b in zip(cut[:-1], cut[1:]):
        q = p[a:b + 1]; e = d[a:b]; t = unit(np.vstack([e[:1], e[:-1] + e[1:], e[-1:]])); n = np.stack([t[:, 1], -t[:, 0]], 1); rr = q[None, :, 0] * (np.ones((seg + 1, 1)) if wob is None else wob(th)[:, None]); P = np.stack([np.cos(th)[:, None] * rr, np.sin(th)[:, None] * rr, np.broadcast_to(q[None, :, 1], rr.shape)], -1); N = np.stack([np.cos(th)[:, None] * n[None, :, 0], np.sin(th)[:, None] * n[None, :, 0], np.broadcast_to(n[None, :, 1], rr.shape)], -1); U = np.stack(np.broadcast_arrays(th[:, None] / (2 * np.pi), L[None, a:b + 1]), -1); out.append(make(P, N, quads(seg + 1, b - a + 1), m, U, c))
    return join(out)
def tube(path, r, m, sides=10, c=(1, 1, 1, 0), caps=True):
    p = np.asarray(path, float); t = unit(np.gradient(p, axis=0)); u = np.zeros_like(p); a = vec(0, 0, 1) if abs(t[0][2]) < .9 else vec(1, 0, 0); u[0] = unit(np.cross(t[0], a))
    for i in range(1, len(p)): v = u[i - 1] - t[i] * (u[i - 1] @ t[i]); u[i] = unit(v)
    w = np.cross(t, u); th = np.linspace(0, 2 * np.pi, sides + 1); r = np.broadcast_to(np.asarray(r, float), (len(p),)); n = np.cos(th)[:, None, None] * u + np.sin(th)[:, None, None] * w; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = [make(p + n * r[None, :, None], n, quads(sides + 1, len(p)), m, np.stack(np.broadcast_arrays(th[:, None] * r.mean(), L[None]), -1), c)]
    if caps:
        for i, s in ((0, -1), (-1, 1)):
            f = np.array([[0, k + 1, (k + 1) % sides + 1] for k in range(sides)]); f = f if s > 0 else f[:, ::-1]; o.append(make(np.vstack([p[i], p[i] + n[:-1, i] * r[i]]), np.broadcast_to(t[i] * s, (sides + 1, 3)), f, m, None, c))
    return join(o)
def bend(pts, n=8, r=None):
    """a polyline with rounded corners"""
    p = [np.asarray(q, float) for q in pts]; o = [p[0]]
    for a, b, d in zip(p[:-2], p[1:-1], p[2:]): q = min(r or 1e9, np.linalg.norm(a - b) * .48, np.linalg.norm(d - b) * .48); s, e = b + unit(a - b) * q, b + unit(d - b) * q; t = np.linspace(0, 1, n)[:, None]; o.extend((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    o.append(p[-1]); return np.array(o)
def surf(P, m, c=(1, 1, 1, 0), U=None, flip=False, wrap=False):
    nu, nv = P.shape[:2]; Q = P.reshape(-1, 3); F = quads(nu, nv, flip, wrap); return make(Q, facen(Q, F), F, m, U, c if np.ndim(c) == 1 else np.asarray(c).reshape(-1, 4))
def card(o, a, b, m, c=(1, 1, 1, 0), n=1): t = np.linspace(0, 1, n + 1); u, v = np.meshgrid(t, t, indexing='ij'); o, a, b = (np.asarray(q, float) for q in (o, a, b)); return make(o + u[..., None] * a + v[..., None] * b, np.broadcast_to(np.cross(a, b), (n + 1, n + 1, 3)), quads(n + 1, n + 1), m, np.stack([u, v], -1), c)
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
noise = lambda q: fbm(q, 1)
def worley(q, seed=1):
    """distance to the nearest of scattered points, one per cell"""
    from scipy.spatial import cKDTree; q = np.asarray(q, float).reshape(-1, 3); lo = np.floor(q.min(0)).astype(int) - 1; hi = np.ceil(q.max(0)).astype(int) + 1; g = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3); return cKDTree(g + np.random.default_rng(seed).random(g.shape)).query(q, workers=8)[0]
def ss(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def glb(path):
    """read one GLB made by TRELLIS: mesh and its pictures"""
    import json, struct, io; from PIL import Image; b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[20 + n + 8:]
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    def img(i): v = J['bufferViews'][J['images'][i]['bufferView']]; return Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))
    p = J['meshes'][0]['primitives'][0]; a = p['attributes']; P = acc(a['POSITION']); N = acc(a['NORMAL']) if 'NORMAL' in a else facen(P, acc(p['indices']).reshape(-1, 3)); Q = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); m = J['materials'][p['material']]['pbrMetallicRoughness']; T = lambda k: img(J['textures'][m[k]['index']]['source']) if k in m else None
    return make(Q(P), Q(N), acc(p['indices']).reshape(-1, 3).astype(np.int32), 0, acc(a['TEXCOORD_0'])), T('baseColorTexture'), T('metallicRoughnessTexture')

# ---- for this ship
def plane(o, a, b, m, step=.3, c=(1, 1, 1, 0)):
    """a flat patch; it looks along a x b"""
    o, a, b = (np.asarray(q, float) for q in (o, a, b)); na, nb_ = (max(int(np.ceil(np.linalg.norm(q) / step)), 1) for q in (a, b)); u, v = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb_ + 1), indexing='ij'); n = unit(np.cross(a, b))
    return make(o + u[..., None] * a + v[..., None] * b, np.broadcast_to(n, (u.size, 3)), quads(na + 1, nb_ + 1), m, np.stack([u.ravel(), v.ravel()], 1), c)
def ext(sec, ys, m, fx=None, step=.35, c=(1, 1, 1, 0), crease=28, left=True):
    """push a profile of (x, z) along y. walking along the profile the outside is on the left hand. fx(x, z, y) -> x, z moves it about"""
    p = np.asarray(sec, float); d = np.diff(p, axis=0); d = unit(d); ang = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))) if len(d) > 1 else np.zeros(0); cut = [0, *(np.flatnonzero(ang > crease) + 1), len(p) - 1]; ys = np.asarray(ys, float); out = []
    for a, b in zip(cut[:-1], cut[1:]):
        q = [p[a]]
        for r, s in zip(p[a:b], p[a + 1:b + 1]): q.extend(np.linspace(r, s, max(int(np.ceil(np.linalg.norm(s - r) / step)), 1) + 1)[1:])
        q = np.array(q); Y, J = np.meshgrid(ys, np.arange(len(q)), indexing='ij'); x, z = q[J, 0], q[J, 1]
        if fx: x, z = fx(x, z, Y)
        out.append(surf(np.stack([x, Y, z], -1), m, c, np.stack([Y.ravel(), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))][J].ravel()], 1), flip=left))
    return join(out)
def mirror(m):
    """the other side of the ship"""
    P, N = m['P'].copy(), m['N'].copy(); P[:, 0] *= -1; N[:, 0] *= -1; return {**m, 'P': P, 'N': N, 'F': m['F'][:, ::-1]}
def many(m, pos, rz=None, s=None):
    """the same thing in many places"""
    pos = np.asarray(pos, float); n = len(pos); k = len(m['P']); rz = np.zeros(n) if rz is None else np.broadcast_to(rz, n); s = np.ones(n) if s is None else np.broadcast_to(s, n); c, q = np.cos(rz), np.sin(rz); R_ = np.zeros((n, 3, 3)); R_[:, 0, 0] = R_[:, 1, 1] = c; R_[:, 0, 1] = -q; R_[:, 1, 0] = q; R_[:, 2, 2] = 1
    return dict(P=(np.einsum('nij,kj->nki', R_, m['P']) * s[:, None, None] + pos[:, None]).reshape(-1, 3).astype(np.float32), N=np.einsum('nij,kj->nki', R_, m['N']).reshape(-1, 3).astype(np.float32), U=np.tile(m['U'], (n, 1)), F=(m['F'][None] + np.arange(n)[:, None, None] * k).reshape(-1, 3), M=np.tile(m['M'], n), C=np.tile(m['C'], (n, 1)))
def lamp(m, col, k=1.): return {**m, 'M': np.full(len(m['P']), MID['emit'], m['M'].dtype), 'C': np.broadcast_to(np.clip(np.round(np.array([*col, k], float) * 255), 0, 255).astype(np.uint8), (len(m['P']), 4)).copy()}
def grad(m, f): C = m['C'].copy(); C[:, 3] = np.clip(np.round(f(m['P']) * 255), 0, 255); return {**m, 'C': C}
