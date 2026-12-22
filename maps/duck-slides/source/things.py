"""the things of the pools: duck, ring, lounger, ladder, slides ... metres, z up. The duck is one unit long; the scene scales it"""
import numpy as np; from kit import *
from scipy.interpolate import CubicSpline; from scipy.ndimage import gaussian_filter1d as gs
# ------------------------------------------------ the duck
HOLE = (-.06, 0., -.105); HR = .05                                                   # the squeaker hole in the bottom
EYE = [(.392, s * .108, .700) for s in (-1, 1)]                                        # where the painted eyes sit
def _sm(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def _el(p, c, r, ry=0., rz=0.):
    q = p - np.asarray(c, np.float32); 
    if rz: a, b = np.cos(rz), np.sin(rz); q = np.stack([a * q[..., 0] + b * q[..., 1], -b * q[..., 0] + a * q[..., 1], q[..., 2]], -1)
    if ry: a, b = np.cos(ry), np.sin(ry); q = np.stack([a * q[..., 0] + b * q[..., 2], q[..., 1], -b * q[..., 0] + a * q[..., 2]], -1)
    r = np.asarray(r, np.float32); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def _cap(p, a, b, ra, rb): a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def dfield(p):
    """distance to the vinyl, and to the bill alone"""
    q = p.copy(); q[..., 1] = np.abs(q[..., 1])
    b = _el(q, (-.045, 0, .150), (.455, .345, .255)); b = _sm(b, _el(q, (.12, 0, .17), (.30, .30, .25)), .10)
    b = _sm(b, _cap(q, (-.34, 0, .24), (-.535, 0, .435), .135, .035), .13)                    # tail
    w = _sm(_el(q, (-.085, .292, .205), (.235, .082, .140), ry=.20, rz=.08), _cap(q, (-.16, .285, .245), (-.375, .262, .325), .078, .022), .07); b = _sm(b, w, .024)      # wing
    f = np.abs(((q[..., 2] - .118 + .30 * (q[..., 0] + .20)) / .062) % 1 - .5) * .062; k = ss(q[..., 0], -.06, -.17) * ss(q[..., 0], -.40, -.33) * ss(w, .012, -.004) * ss(q[..., 2], .105, .15) * ss(q[..., 2] + .30 * (q[..., 0] + .2), .315, .28); b = b + .0060 * np.exp(-(f / .0075) ** 2) * k
    b = _sm(b, _cap(q, (.17, 0, .30), (.20, 0, .52), .175, .175), .10)                        # neck
    h = _el(q, (.205, 0, .640), (.232, .222, .222)); h = _sm(h, _el(q, (.27, .10, .585), (.12, .10, .10)), .08); b = _sm(b, h, .055)
    z = q[..., 2] - .018 * np.sin(np.clip((q[..., 0] - .36) / .24, 0, 1) * 3.0)                 # the bill, a little smile
    g = np.stack([q[..., 0], q[..., 1], z - .22 * q[..., 1] ** 2 * 6 * .5], -1); up = _el(g, (.422, 0, .602), (.132, .126, .040)); lo = _el(g, (.408, 0, .560), (.106, .100, .032)); bill = _sm(up, lo, .008)
    bill = _sm(bill, _el(q, (.40, 0, .628), (.08, .075, .035)), .03); d = _sm(b, bill, .014)
    d = -_sm(-d, (q[..., 2] + .105), .025) if False else np.maximum(d, -(q[..., 2] + .105)) * 1.  # flat bottom
    r = np.hypot(p[..., 0] - HOLE[0], p[..., 1]); d = np.maximum(d, -np.maximum(r - HR, p[..., 2] - .02 - 0 * r - 0.0) ) if False else d
    return d, bill - b
def duck(n=300):
    """kept on disk, for it takes a while"""
    import os, hashlib, inspect; k = hashlib.md5((inspect.getsource(dfield) + inspect.getsource(duck_) + str(n)).encode()).hexdigest()[:10]; f = f'data/duck_{k}.npz'
    if not os.path.exists(f): np.savez(f, **duck_(n))
    return dict(np.load(f))
def duck_(n=300):
    from skimage.measure import marching_cubes; lo, hi = np.array([-.64, -.42, -.13]), np.array([.62, .42, .90]); st = 1.26 / n; ax_ = [np.arange(a, b, st, dtype=np.float32) for a, b in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax_, indexing='ij'), -1); d = np.concatenate([dfield(X[i:i + 8])[0] for i in range(0, len(X), 8)])
    from scipy.ndimage import gaussian_filter; d = gaussian_filter(d, .9); V, F, _, _ = marching_cubes(d, 0., spacing=(st,) * 3); V = V + lo; e = 2.2e-3; nrm = lambda V: unit(np.stack([dfield((V + e * np.eye(3)[k]).astype(np.float32))[0].astype(float) - dfield((V - e * np.eye(3)[k]).astype(np.float32))[0] for k in range(3)], -1)); N = nrm(V)
    for _ in range(3): V = V - N * np.clip(dfield(V.astype(np.float32))[0], -2e-3, 2e-3)[:, None] * .9; N = nrm(V)      # onto the true skin
    bill = dfield(V.astype(np.float32))[1]; C = np.ones((len(V), 4)); C[:, 3] = np.clip(.5 - bill / .010, 0, 1); m = make(V, N, F[:, ::-1], 'duck', None, C); a = m['P'][m['F']]; s = (np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) * m['N'][m['F'][:, 0]]).sum(1); m['F'] = np.where((s < 0)[:, None], m['F'][:, ::-1], m['F']); return m
def ducklow(): return duck(110)
# ------------------------------------------------ the ring we ride: origin in the middle of the ring at the water, x to the front
RR, Rr = .47, .172
def raft():
    na, nb_ = 320, 64; a = np.linspace(0, 2 * np.pi, na + 1); b = np.linspace(0, 2 * np.pi, nb_ + 1); A, B = np.meshgrid(a, b, indexing='ij'); seam = np.abs((A / (2 * np.pi) * 8 + .5) % 1 - .5) * 2 * np.pi / 8 * RR * 2 / 2
    r = Rr * (1 - .030 * np.exp(-(seam / .012) ** 2)) + .0022 * np.sin(A * 46 + 2 * np.sin(B * 2)) * np.exp(-(np.cos(B) + .92) ** 2 * 22) + .0016 * np.sin(A * 23 + 1.7) * np.exp(-(seam / .06) ** 2)
    x = (RR + r * np.cos(B)); P = np.stack([x * np.cos(A), x * np.sin(A), r * np.sin(B) + .055], -1); k = np.floor((A / (2 * np.pi) * 8 + .5) % 8).astype(int); C = np.ones(A.shape + (4,)); red = (k % 2 == 0); C[red, :3] = (.72, .035, .035); C[..., 3] = 1.
    m = surf(P, 'raft', C, np.stack([A.ravel() * RR, B.ravel() * Rr], 1)); out = [m]
    for s in (-1, 1):                                                                  # two handles, webbing on welded patches
        a0 = s * .62; q = np.linspace(-.13, .13, 24); h = .055 * (1 - (q / .13) ** 4); R0 = RR + .02; base = np.stack([np.cos(a0 + q / R0) * R0, np.sin(a0 + q / R0) * R0, .055 + Rr + h - .004], -1); wv = np.stack([np.cos(a0 + q / R0), np.sin(a0 + q / R0), 0 * q], -1); t = np.linspace(-.016, .016, 7); P = base[:, None] + wv[:, None] * t[None, :, None]; out += [surf(P, 'black', (.10, .10, .11, 0)), surf(P - [0, 0, .003], 'black', (.10, .10, .11, 0), flip=True)]
        for e in (-.15, .15):
            c = np.array([np.cos(a0 + e / R0) * R0, np.sin(a0 + e / R0) * R0]); th = np.linspace(0, 2 * np.pi, 33); rr = np.linspace(0, .043, 7); T, Q = np.meshgrid(th, rr, indexing='ij'); xy = c + np.stack([np.cos(T), np.sin(T)], -1) * Q[..., None]; d = np.hypot(xy[..., 0], xy[..., 1]) - RR; z = .055 + np.sqrt(np.maximum(Rr ** 2 - d ** 2, 0)) + .003 * (1 - (Q / .043) ** 8); out.append(surf(np.concatenate([xy, z[..., None]], -1), 'raft', (.9, .9, .9, 1), flip=False))
    return join(out)
# ------------------------------------------------ pool furniture
def lounger():
    """a white resin sun bed, 1.95 m long along x, head up at -x"""
    o = []; W = .32; prof = lambda x: .34 + np.where(x < -.25, (-.25 - x) * .72, 0.)
    xs = np.arange(-.93, .96, .058)
    for i, x in enumerate(xs[:-1]):
        a, b = x + .006, xs[i + 1] - .006; za, zb = prof(a), prof(b); P = np.array([[a, za], [b, zb]]); d = unit(P[1] - P[0]); nn = np.array([-d[1], d[0]]); L = np.linalg.norm(P[1] - P[0]); s = rbox((0, -W + .03, -.010), (L, W - .03, .010), 'plastic', .008, .3, 2); ang = np.arctan2(d[1], d[0]); o.append(turn(s, (a, 0, za), ry=-ang))
    for s in (-1, 1): q = np.linspace(-.96, .97, 30); o.append(tube(np.stack([q, np.full_like(q, s * W), prof(q) - .012], -1), .024, 'plastic', 12))
    for x in (-.55, .62):
        for s in (-1, 1): zt = float(prof(np.array(x))) - .02; o.append(tube(bend([(x, s * (W - .01), zt), (x + .03, s * (W + .02), .18), (x + .07, s * (W + .04), .0)], 6), np.linspace(.030, .022, 14 if False else len(bend([(x, 0, zt), (x + .03, 0, .18), (x + .07, 0, 0)], 6))), 'plastic', 10))
        o.append(tube(np.array([(x + .03, -W, .19), (x + .03, W, .19)]), .016, 'plastic', 8))
    return join(o)
def lounger_far():
    """the same bed for rows of them"""
    def slab(lo, hi): v = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float); f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]; n = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1)]; P = np.concatenate([v[list(q)] for q in f]); N = np.repeat(np.array(n, float), 4, 0); F = np.concatenate([[[i * 4, i * 4 + 1, i * 4 + 2], [i * 4, i * 4 + 2, i * 4 + 3]] for i in range(5)]); return make(P, N, F, 'plastic')
    o = []; W = .32; prof = lambda x: .34 + np.where(x < -.25, (-.25 - x) * .72, 0.); xs = np.arange(-.93, .96, .116)
    for a, b in zip(xs[:-1], xs[1:]): a, b = a + .012, b - .012; za, zb = float(prof(a)), float(prof(b)); L_ = np.hypot(b - a, zb - za); o.append(turn(slab((0, -W, -.012), (L_, W, .012)), (a, 0, za), ry=-np.arctan2(zb - za, b - a)))
    for t in (-1, 1):
        q = np.array([-.96, -.25, .97]); o.append(tube(np.stack([q, np.full(3, t * W), prof(q) - .012], -1), .024, 'plastic', 5, caps=False))
        for x in (-.55, .62): o.append(tube(np.array([(x, t * W, float(prof(np.array(x))) - .02), (x + .07, t * (W + .04), 0.)]), .026, 'plastic', 5, caps=False))
    return join(o)
def ladder(depth=1.0):
    """a steel pool ladder at the edge. The pool is at -x, the deck z = 0"""
    o = []
    for s in (-.25, .25): o.append(tube(bend([(.52, s, 0), (.52, s, .55), (.30, s, .80), (.0, s, .80), (-.09, s, .45), (-.09, s, -depth)], 9, .24), .021, 'steel', 14)); o.append(turn(lathe([(.045, 0), (.045, .012), (.024, .02)], 'steel', 20), (.52, s, 0)))
    for z in np.arange(-.22, -depth + .05, -.27): o.append(rbox((-.135, -.25, z - .012), (-.05, .25, z + .012), 'steel', .008, .2, 2))
    return join(o)
def buoy():
    """a life ring on the wall, flat on x = 0, looking to +x"""
    a = np.linspace(0, 2 * np.pi, 97); b = np.linspace(0, 2 * np.pi, 25); A, B = np.meshgrid(a, b, indexing='ij'); P = np.stack([.055 + .055 * np.sin(B), (.29 + .072 * np.cos(B)) * np.cos(A), (.29 + .072 * np.cos(B)) * np.sin(A)], -1); C = np.ones(A.shape + (4,)); C[..., 3] = 0; C[np.abs((A / (np.pi / 2) + .5) % 1 - .5) < .16, :3] = (.80, .10, .04); m = surf(P, 'plastic', C); return m
def plate(w=.32, cell=0):
    """an enamel sign on the wall x = 0, looking to +x. cell: 0 depth 1 no diving 2 arrow 3 slide"""
    u0, v0 = (cell % 2) * .5, .5 - (cell // 2) * .5; m = rbox((0, -w / 2, -w / 2), (.012, w / 2, w / 2), 'plastic', .006, 1., 2); f = plane((.0125, -w / 2 + .004, -w / 2 + .004), (0, w - .008, 0), (0, 0, w - .008), 'sign', .5); f['U'] = np.stack([u0 + f['U'][:, 0] * .5, v0 + f['U'][:, 1] * .5], 1).astype(np.float32); return join([m, f])
def grate(L=1., w=.26, z=0.):
    """overflow grate, along y"""
    o = []; n = int(L / .034)
    for i in range(n): y = (i + .5) * L / n; o.append(rbox((0, y - .0105, z - .012), (w, y + .0105, z + .004), 'plastic', .003, 1., 1, skip=('-z',)))
    return join(o)
# ------------------------------------------------ slides
def curve(pts, step=.25, closed=False):
    """a smooth line through points, evenly stepped"""
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .5)]; c = CubicSpline(t, p, bc_type='natural'); q = c(np.linspace(0, t[-1], 6000)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(int(L[-1] / step), 2); s = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(s, L, q[:, k]) for k in range(3)], 1), s
def frames(P, up=(0, 0, 1), bank=.4, v=7., ups=None):
    """T U R along a line; the trough leans into the bends"""
    T = unit(np.gradient(P, axis=0)); ds = np.linalg.norm(np.gradient(P, axis=0), axis=1); K = np.gradient(T, axis=0) / ds[:, None]; K = gs(K, 6, axis=0, mode='nearest'); G = np.broadcast_to(np.asarray(up, float), P.shape) if ups is None else ups; a = G * 9.81 + bank * K * v * v; U = a - (a * T).sum(1, keepdims=True) * T; U = unit(U); turn_ = np.cumprod(np.where((U[1:] * U[:-1]).sum(1) < -.5, -1., 1.)); U[1:] *= turn_[:, None]; U = gs(U, 5, axis=0, mode='nearest'); U = unit(U - (U * T).sum(1, keepdims=True) * T); return T, U, np.cross(T, U)
def sweep(P, s, F, r, a0, a1, m, c, k=1., na=30, flip=False, wet=None, speed=8., s0=0., rows=1):
    """a skin around a line. angle 0 is the bottom, towards +R is positive. wet(angle) -> 0..1 goes to the alpha"""
    T, U, R = F; th = np.linspace(a0, a1, na + 1); rr = np.broadcast_to(np.asarray(r, float), (len(P),)); Q = P[:, None] + rr[:, None, None] * (np.sin(th)[None, :, None] * R[:, None] - np.cos(th)[None, :, None] * U[:, None]); N = np.sin(th)[None, :, None] * R[:, None] - np.cos(th)[None, :, None] * U[:, None]; n = len(P)
    C = np.ones((n, na + 1, 4)); C[..., :3] = c[:3]; C[..., 3] = 0 if wet is None else wet(th)[None]; me = make(Q.reshape(-1, 3), (N if flip else -N).reshape(-1, 3), quads(n, na + 1, flip), m, np.stack([np.tile(th * rr.mean() / k, n), np.repeat((s + s0) / k, na + 1)], 1), C.reshape(-1, 4)); me['Q'][:] = (min(round(speed * 8), 255), round(np.log2(k) * 16) + 64); return me
WET = lambda th: np.clip(1.25 - np.abs(th) / .95, 0, 1) ** .8
def pipe(P, s, F, r=.86, c=(.03, .22, .62), k=1., seg=2.4, inside=True, na=28, speed=9., s0=0., wet=True, flange=True, caps=(True, True)):
    """a closed tube with flanges. inside: also the inner skin"""
    o = [sweep(P, s, F, r + .012 * k, -np.pi, np.pi, 'gel', c, k, na, True, None, speed, s0)]
    if inside: o.append(sweep(P, s, F, r, -np.pi, np.pi, 'gelin', c, k, na, False, WET if wet else None, speed, s0))
    if flange:
        T, U, R = F; L = s[-1]
        for q in np.arange(seg * k - (s0 % (seg * k)), L, seg * k):
            i = min(int(np.searchsorted(s, q)), len(s) - 1); t = np.array([-.05, -.05, -.012, -.010, .010, .012, .05, .05]) * k; h = np.array([.012, .045, .050, .078, .078, .050, .045, .012]) * k; th = np.linspace(-np.pi, np.pi, na + 1); D = np.sin(th)[:, None] * R[i] - np.cos(th)[:, None] * U[i]; X = P[i] + D[:, None] * (r + h)[None, :, None] + T[i] * t[None, :, None]; o.append(surf(X, 'gel', (*(np.array(c[:3]) * .86), 0), np.stack([np.repeat(th * r, 8), np.full(8 * (na + 1), 1.2)], 1), flip=False))
    for e, i in ((caps[0], 0), (caps[1], -1)):                                              # the mouth: a rolled rim
        if e: T, U, R = F; th = np.linspace(-np.pi, np.pi, 2 * na + 1); D = np.sin(th)[:, None] * R[i] - np.cos(th)[:, None] * U[i]; b = np.linspace(0, 2 * np.pi, 13); X = P[i] + D[:, None] * (r + .035 * k + .05 * k * np.cos(b))[None, :, None] + T[i] * (.05 * k * np.sin(b))[None, :, None]; o.append(surf(X, 'gel', (*c[:3], 0), np.stack([np.repeat(th * r, 13), np.full(13 * (2 * na + 1), 1.2)], 1)))
    return o
def chute(P, s, F, r=.80, c=(.86, .52, .02), k=1., half=1.40, na=26, speed=9., s0=0., seg=2.4):
    """an open trough"""
    T, U, R = F; o = [sweep(P, s, F, r, -half, half, 'gel', c, k, na, False, WET, speed, s0), sweep(P, s, F, r + .014 * k, -half, half, 'gel', c, k, na, True, None, speed, s0)]
    for g in (-1, 1):
        D = np.sin(g * half) * R - np.cos(half) * U; E = np.cos(half) * R * 1. + g * np.sin(half) * U * 1.; E = g * (np.cos(half) * R) + np.sin(half) * U; b = np.linspace(0, 2 * np.pi, 11); X = P[:, None] + D[:, None] * (r + .03 * k + .042 * k * np.cos(b))[None, :, None] + E[:, None] * (.02 * k + .042 * k * np.sin(b))[None, :, None]; o.append(surf(X, 'gel', (*c[:3], 0), np.stack([np.tile(b * .04, len(P)), np.repeat((s + s0) / k, 11)], 1)))
    for q in np.arange(seg * k, s[-1], seg * k):
        i = min(int(np.searchsorted(s, q)), len(s) - 1); t = np.array([-.05, -.05, -.010, -.010, .010, .010, .05, .05]) * k; h = np.array([.014, .04, .045, .075, .075, .045, .04, .014]) * k; th = np.linspace(-half, half, na + 1); D = np.sin(th)[:, None] * R[i] - np.cos(th)[:, None] * U[i]; X = P[i] + D[:, None] * (r + h)[None, :, None] + T[i] * t[None, :, None]; o.append(surf(X, 'gel', (*(np.array(c[:3]) * .86), 0), np.stack([np.repeat(th * r, 8), np.full(8 * (na + 1), 1.2)], 1)))
    return o
def rest(P, F, i, r, floor, k=1., m='steel'):
    """a post under a slide"""
    T, U, R = F; a = P[i] - U[i] * (r + .05 * k); b = np.array([a[0], a[1], floor]); 
    if a[2] - floor < .5 * k: return None
    h = T[i] * [1, 1, 0]; h = unit(h) if np.linalg.norm(h) > .1 else vec(1, 0, 0); w = np.cross([0, 0, 1], h); th = np.linspace(-1.1, 1.1, 13); D = np.sin(th)[:, None] * R[i] - np.cos(th)[:, None] * U[i]; X = P[i] + D * (r + .06 * k); return join([tube(np.array([b, a + [0, 0, .02 * k]]), .09 * k, m, 14), tube(X, .045 * k, m, 8), turn(lathe([(.22 * k, 0), (.22 * k, .03 * k), (.1 * k, .035 * k), (.1 * k, .2 * k)], m, 18), b)])
