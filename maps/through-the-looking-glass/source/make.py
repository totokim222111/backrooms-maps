"""make.py: what all rooms are built with. Room collects one big mesh, things from the store (put), lamps; everything goes through the frame that is set."""
import numpy as np, tk, furn
from kit import *
H, BW, BD, SQ = 3.24, 5.4, 4.5, .9                                                  # height, width, depth of the place in front of a mirror; a chess square
MAP = dict(wallpaper='damask', carpet='carpet', ceiling='ceil', wood='mahog', doorwood='wood', paint='paint', plaster='plaster', lino='lino', brass='brass', iron='iron', gilt='gilt', glass='glass', leather='leather', book='book', cloth='cloth', velvet='velvet', paper='paper', map='map', china='china', black='black', enamel='enamel', concrete='concrete', jarfill='jarfill', lamp='lamp', bulbglass='glass', tube='panex', pages='pages', moss='moss', sand='soil', bark='bark', leaf='leaf', ply='wood')
def conv(d, o=None, mats=None, long=True):
    """a mesh of the furniture kit -> Mesh; patterns laid on from the nearest side, wood along its grain"""
    o = o or Mesh()
    if d is None: return o
    P, N, F, C, M = d['P'].astype(float), d['N'].astype(float), d['F'], d['C'] / 255., d['M']; mm = {**MAP, **(mats or {})}; code = M[F[:, 0], 0]
    for k in np.unique(code):
        n = mm[tk.MATS[k]]; f = F[code == k]; v, inv = np.unique(f, return_inverse=True); p, q = P[v], N[v]; s = 2 ** (M[v, 1] / 16. - 4); sd = M[v, 2] * .173; ax_ = np.abs(q).argmax(1); g = M[v, 3]; la = np.where(g == 1, 0, np.where(g == 2, 1, 2)) if n in ('mahog', 'wood') else np.full(len(v), 2); a = np.where(la != ax_, la, (ax_ + 1) % 3); b = 3 - a - ax_; i = np.arange(len(v)); u = np.stack([p[i, b] / s + sd, p[i, a] / s + sd * 1.7], 1)
        if n == 'map': u = d['U'][v]
        w = C[v, 3:4]; c = np.minimum(C[v, :3] * (1 + (.55 * w if n in ('mahog', 'wood', 'leather', 'book', 'gilt') else 0 * w)), 4.); o.raw(p, q, u, inv.reshape(-1, 3), n, c)
    return o
def bag(b, mats=None):
    """a furn.Bag -> Mesh"""
    o = Mesh(); [conv(m, o, mats) for k, m in b.looks().items() if k != 'glow']; return o
def wallh(m, o, a, b, holes, mat, step=.5, c=(1, 1, 1), uv0=(0, 0)):
    """wall o + a x + b y (normal a x b) with rectangular holes (u0, v0, u1, v1) in metres"""
    o, a, b = (np.asarray(q, float) for q in (o, a, b)); la, lb = np.linalg.norm(a), np.linalg.norm(b); ea, eb = a / la, b / lb; us = sorted({0., la, *[min(max(h[i], 0), la) for h in holes for i in (0, 2)]}); vs = sorted({0., lb, *[min(max(h[i], 0), lb) for h in holes for i in (1, 3)]})
    for u0, u1 in zip(us[:-1], us[1:]):
        for v0, v1 in zip(vs[:-1], vs[1:]):
            if u1 - u0 < 1e-6 or v1 - v0 < 1e-6 or any(h[0] < (u0 + u1) / 2 < h[2] and h[1] < (v0 + v1) / 2 < h[3] for h in holes): continue
            m.panel(o + ea * u0 + eb * v0, ea * (u1 - u0), eb * (v1 - v0), mat, c, step, uv=(uv0[0] + u0, uv0[1] + v0, uv0[0] + u1, uv0[1] + v1))
    return m
PROF = dict(skirt=[(0, 0), (.022, 0), (.022, .10), (.018, .115), (.012, .125), (.012, .135), (.004, .15), (0, .15)], dado=[(0, 0), (.012, .004), (.020, .018), (.030, .024), (.034, .038), (.030, .050), (.014, .054), (.010, .066), (0, .07)], cornice=[(0, -.20), (.012, -.195), (.016, -.17), (.035, -.155), (.045, -.13), (.055, -.09), (.085, -.055), (.120, -.040), (.128, -.028), (.150, -.020), (.150, 0), (0, 0)], arch=[(0, 0), (.012, 0), (.024, .012), (.030, .030), (.048, .034), (.056, .050), (.070, .054), (.078, .044), (.078, 0)], picture=[(0, 0), (.014, .004), (.018, .016), (.010, .026), (0, .028)])
def mould(m, prof, path, mat='mahog', c=(1, 1, 1), closed=False, up=(0, 0, 1), k=1., flip=False):
    """moulding along a line; a (out) is to the right of the way when looked at from above. checked so that it faces out"""
    q = (PROF[prof] if isinstance(prof, str) else prof); q = [(a * k, b * k) for a, b in q]; p = np.asarray(path, float); pr = np.array(q); nn = len(p); seg = unit(np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)); up = np.asarray(up, float); side = unit(np.cross(seg, up)) * (-1 if flip else 1); S = np.zeros((nn, 3))
    for i in range(nn):
        a = side[i - 1] if (i > 0 or closed) else side[0]; b = side[i] if (i < len(side) and (i < nn - 1 or closed)) else side[-1]; md = unit(a + b); S[i] = md / max(md @ b, .3)
    idx = [(i, (i + 1) % nn) for i in range(nn if closed else nn - 1)]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    for i, j in idx:
        L = np.linalg.norm(p[j] - p[i]); ns = max(1, int(np.ceil(L / .6))); t = np.linspace(0, 1, ns + 1)
        for e in range(len(pr) - 1):
            d = pr[e + 1] - pr[e]
            if np.hypot(*d) < 1e-6: continue
            A = np.array([p[i] + S[i] * pr[f, 0] + up * pr[f, 1] for f in (e, e + 1)]); B = np.array([p[j] + S[j] * pr[f, 0] + up * pr[f, 1] for f in (e, e + 1)]); P = (A[None] * (1 - t[:, None, None]) + B[None] * t[:, None, None]).reshape(-1, 3); n_ = unit(side[i] * d[1] - up * d[0]); r = np.arange(ns) * 2; I = np.concatenate([np.stack([r, r + 2, r + 3], 1), np.stack([r, r + 3, r + 1], 1)])
            if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]) @ n_ < 0: I = I[:, ::-1]
            U = np.stack([np.tile([run[e], run[e + 1]], ns + 1), np.repeat(t * L, 2)], 1); m.raw(P, n_, U, I, mat, c)
    return m
def panelling(m, o, a, h, k, mat='mahog', c=(1, 1, 1), dp=-.012):
    """raised wooden panels: a base o, along a, height h, about k metres each; faces a x z"""
    o, a = np.asarray(o, float), np.asarray(a, float); L = np.linalg.norm(a); e = a / L; n = np.cross(e, Z); q = max(1, int(round(L / k))); w = L / q; st = .075; b = Mesh(); y0 = .15; y1 = h
    F = np.stack([e, -n, Z], 1); G = mat_(F, o)
    b.box((0, -.0, 0), (L, .02, h), mat, c, .6, 'y+z-')
    for i in range(q):
        x0, x1, z0, z1 = i * w + st, (i + 1) * w - st, y0 + .05, y1 - .07; bv = .035; P = [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]; Q = [(x0 + bv, dp, z0 + bv), (x1 - bv, dp, z0 + bv), (x1 - bv, dp, z1 - bv), (x0 + bv, dp, z1 - bv)]; g = [(x0 - .010, -.0004, z0 - .010), (x1 + .010, -.0004, z0 - .010), (x1 + .010, -.0004, z1 + .010), (x0 - .010, -.0004, z1 + .010)]
        b.quad(Q, mat, np.asarray(c) * 1.05, uv=[(q_[0], q_[2]) for q_ in Q]); b.quad(g, mat, np.asarray(c) * .42, uv=[(q_[0], q_[2]) for q_ in g])
        P = [(p_[0], -.001, p_[2]) for p_ in P]
        for j in range(4): r_ = [P[j], P[(j + 1) % 4], Q[(j + 1) % 4], Q[j]]; b.quad(r_, mat, np.asarray(c), uv=[(q_[0], q_[2]) for q_ in r_])
    return m.add(b, G)
def mat_(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def T(*p): return mat(None, p)
def S1(): return np.diag([1., -1., 1., 1.])
SIGNS = ['EVERY MIRROR REVERSES ONE MORE THING', 'LETTERS', 'CLOCKS', 'WATER', 'SHADOWS', 'DOWN', 'SOUND', 'COLOURS', 'DISTANCE', 'EXIT', 'SILENCE', 'A — F', 'G — M', 'N — S', 'T — Z', 'NO DIVING', 'DEEP END', 'THIS WAY UP', 'RING ONCE', 'KEEP OFF THE CEILING', 'LOOKING-GLASS HOUSE', 'WET FLOOR', 'LEVEL 0', 'PLEASE STAY ON THE PATH', 'THE GARDEN', 'HALL OF CLOCKS', 'READING ROOM', 'HOME']
def signuv(t, flip): i = SIGNS.index(t); u0, v1 = (i % 2) / 2, 1 - i // 2 / 16; u1, v0 = u0 + .5, v1 - 1 / 16; return (u1, v0, u0, v1) if flip else (u0, v0, u1, v1)
def plate(m, t, w, c=(0, 0, 0), flip=False, mat='sign', out=(0, -1, 0), th=.006, h=None, rim='brass'):
    """a plate with words, middle at c, facing out (sideways only)"""
    h = h or w / 8; n = np.asarray(out, float); e = np.cross(Z, n); c = np.asarray(c, float); u = signuv(t, flip); m.panel(c - e * w / 2 - Z * h / 2 + n * (th + .0005), e * w, Z * h, mat, uv=u); b = Mesh().bev((-w / 2 - .004, -th, -h / 2 - .004), (w / 2 + .004, 0, h / 2 + .004), rim, .003); return m.add(b, mat_(np.stack([e, -n, Z], 1), c + n * 0))
class Room:
    def __init__(s, k): s.k = k; s.m = Mesh(); s.I = []; s.L = []; s.G = np.eye(4); s.E = np.eye(4); s.rings = []; s.flip = k >= 1; s.par = {}; s.clocks = []; s.pends = []; s.drip = []; s.bells = []; s.loose = []
    def frame(s, G=None): s.G = np.eye(4) if G is None else np.asarray(G, float)
    def add(s, o, M=None): s.m.add(o, s.G if M is None else s.G @ M); return s
    def put(s, n, M=None, em=1., tint=(1, 1, 1), flag=0): s.I.append((n, s.G @ (np.eye(4) if M is None else M), em, tint, flag)); return s
    def at(s, n, x, y, z=0., rz=0., k=1., **q): return s.put(n, rot(rz, 'z', (x, y, z), k), **q)
    def ball(s, p, r, col, I): """round lamp: I is its strength (light on a white sheet a metre away)"""; s.L.append((*(s.G @ np.r_[p, 1.])[:3], 0, *(np.asarray(col, float) * I / r ** 2), r, *([0] * 8))); return s
    def rect(s, p, u, v, col, Le): """flat lamp facing u x v; u, v half sides; Le how bright it is"""; q = s.G[:3, :3]; d = np.linalg.det(q); u, v = np.asarray(u, float), np.asarray(v, float); (u, v) = (v, u) if d < 0 else (u, v); a = 2 * np.sqrt(np.linalg.norm(np.cross(u, v)) / np.pi); s.L.append((*(s.G @ np.r_[p, 1.])[:3], 1, *(np.asarray(col, float) * Le), a, *(q @ u), 0, *(q @ v), 0)); return s
    def clock(s, M, r, sec=True, t0=None, speed=1.): """hands that story.py turns: place of the middle of the face (looks to -y), length"""; s.clocks.append((s.G @ M, r, sec, t0, speed)); return s
    def pend(s, M, L, T_=None, ph=0., mesh='pend', amp=.06, k=None):
        """something that swings about its x-z plane's normal: pivot, length, time of one swing, scale"""
        s.pends.append((s.G @ M, L, T_ or 2.006 * np.sqrt(L), ph, mesh, amp, k or L)); return s
    def house(s, x, y, rz, k, n='clockhouse0', z=0., glass=True, ph=0., t0=None):
        """a tall clock with hands and pendulum"""
        G = rot(rz, 'z', (x, y, z)); s.put(n, G @ np.diag([k, k, k, 1.])); s.clock(G @ T(0, -.136 * k, 1.93 * k), .150 * k, sec=False, t0=t0); s.pend(G @ T(0, -.02 * k, 1.72 * k), .82 * k, ph=ph, amp=.075, k=.82 * k); glass and s.put('glasspane', G @ T(0, -.088 * k, .70 * k) @ np.diag([.27 * k, 1, .855 * k, 1.])); return s
def rail(m, p0, p1, h=1.0, step=.16, post=2.7, c=(1, 1, 1)):
    """iron railing with a wooden hand rail from p0 to p1 (z of the floor)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0); e = (p1 - p0) / L; m.tube([p0 + Z * h, p1 + Z * h], .028, 'mahog', 12, c); m.tube([p0 + Z * .10, p1 + Z * .10], .014, 'iron', 8); m.tube([p0 + Z * (h - .14), p1 + Z * (h - .14)], .010, 'iron', 8)
    for t in np.arange(step, L - .02, step): q = p0 + e * t; m.tube([q, q + Z * h], .008, 'iron', 6, caps=False)
    for t in np.arange(step / 2, L - step, step * 2): a = np.linspace(0, 2 * np.pi, 13); m.tube(p0 + e * (t + step / 2 + .07 * np.cos(a))[:, None] + Z * (h * .48 + .07 * np.sin(a))[:, None], .006, 'iron', 6, caps=False)
    for t in np.linspace(0, L, max(2, int(round(L / post)) + 1)): q = p0 + e * min(max(t, .04), L - .04); m.bev(q - [.035, .035, 0], q + [.035, .035, h + .12], 'mahog', .008)
    return m
