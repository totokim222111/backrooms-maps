"""toys.py: every toy stands on z = 0 and faces -y"""
import numpy as np, os
from kit import *
RED, YEL, BLU, TEA, PNK, GRN, ORA, VIO, CRE = (.62, .03, .03), (.86, .52, .03), (.03, .12, .50), (.02, .38, .34), (.80, .18, .30), (.04, .28, .09), (.85, .25, .02), (.25, .07, .42), (.85, .78, .60)
PAL = [RED, YEL, BLU, TEA, PNK, GRN, ORA, VIO]
SX = 'assets/'
def ball(m, p, r, cs, seg=16, rings=10, tilt=None, mt='plastic'):
    """beach ball: gores of colour"""
    k = len(cs); M_ = np.eye(3) if tilt is None else rot(*tilt)[:3, :3]; t = np.linspace(0, np.pi, rings + 1); n = max(1, seg // k)
    for i, c in enumerate(cs): a = np.linspace(2 * np.pi * i / k, 2 * np.pi * (i + 1) / k, n + 1); A, T_ = np.meshgrid(a, t); D = np.stack([np.sin(T_) * np.cos(A), np.sin(T_) * np.sin(A), np.cos(T_)], -1).reshape(-1, 3) @ M_.T; q = (np.arange(rings)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([q, q + n + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + 1], 1)]); m.raw(np.asarray(p) + D * r, D, D[:, :2], I, mt, c)
    return m
def sph(m, p, r, mt, c=(1, 1, 1), s=14, sq=(1, 1, 1)):
    t = np.linspace(0, np.pi, s // 2 + 2); a = np.linspace(0, 2 * np.pi, s + 1); A, T_ = np.meshgrid(a, t); D = np.stack([np.sin(T_) * np.cos(A), np.sin(T_) * np.sin(A), np.cos(T_)], -1).reshape(-1, 3); n = s; q = (np.arange(len(t) - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([q, q + n + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + 1], 1)]); sq = np.asarray(sq, float); return m.raw(np.asarray(p) + D * r * sq, unit(D / sq), D[:, :2] * r, I, mt, c)
ART = None
def slot(i):
    """picture i of the 35: sheet, u0, u1, top and bottom from above"""
    k, j = divmod(i % 35, 12); c, r = j % 4, j // 4
    if k == 2: V = ((0, .374), (.384, .676), (.690, .995)); j += j > 2; c, r = j % 4, j // 4; return (2, c / 3, (c + 1) / 3, *V[0]) if r == 0 else (2, c / 4, (c + 1) / 4, *V[r])
    return k, c / 4, (c + 1) / 4, r / 3, (r + 1) / 3
def art():
    """mean colour of the boxes, for their sides"""
    global ART
    if ART is None:
        Q = np.load('tex/asset.npy', mmap_mode='r'); A = np.zeros((36, 3))
        for i in range(36): k, u0, u1, a, b = slot(i); q = np.asarray(Q[k, ::-1][int(a * 2048) + 30:int(b * 2048) - 30:8, int(u0 * 2048) + 30:int(u1 * 2048) - 30:8, :3]).reshape(-1, 3) / 255.; e = q[np.argsort(q.max(1) - q.min(1))[-len(q) // 3:]].mean(0); A[i] = e ** 2.2 * .9
        ART = A
    return ART
def box(w, d, h, i):
    m = Mesh(); s_, u0, u1, a, b = slot(i); u0, u1, v0, v1 = u0 + .007, u1 - .007, 1 - b + .009, 1 - a - .009; mt = 'a_boxes%d' % (s_ + 1); k = tuple(art()[i]); o = (-w / 2, -d / 2, 0)
    m.panel(o, X * w, Z * h, mt, uv=(u0, v0, u1, v1)); m.panel((w / 2, d / 2, 0), -X * w, Z * h, 'plastic', k); m.panel((w / 2, -d / 2, 0), Y * d, Z * h, 'plastic', k); m.panel((-w / 2, d / 2, 0), -Y * d, Z * h, 'plastic', k); m.panel((-w / 2, -d / 2, h), X * w, Y * d, 'plastic', tuple(np.array(k) * 1.1)); return m
_c = {}
def scan(n, faces):
    if (n, faces) not in _c:
        f = f'data/{n}_{faces}.npz'
        if not os.path.exists(f):
            import trimesh; z = np.load(SX + n + '.npz'); v, i, uv = z['v'], z['i'], z['u']; key = np.round(v * 2e4).astype(int); _, w, iv = np.unique(key, axis=0, return_index=True, return_inverse=True); t = trimesh.Trimesh(v[w], iv.reshape(-1)[i], process=False)
            q = t.simplify_quadric_decimation(face_count=faces); from scipy.spatial import cKDTree; C = v[i].mean(1); T = cKDTree(C); F = q.faces; P = q.vertices[F]; cen = P.mean(1); _, j = T.query(cen); a, b, c = (v[i[j, k]] for k in range(3)); ua, ub, uc = (uv[i[j, k]] for k in range(3)); e1, e2 = b - a, c - a; d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); de = np.maximum(d11 * d22 - d12 * d12, 1e-18); U = np.zeros((len(F), 3, 2))
            for k in range(3): r = P[:, k] - a; x, y = (r * e1).sum(1), (r * e2).sum(1); s = (d22 * x - d12 * y) / de; t_ = (d11 * y - d12 * x) / de; U[:, k] = ua + s[:, None] * (ub - ua) + t_[:, None] * (uc - ua)
            N = q.vertex_normals[F]; np.savez(f, v=P.reshape(-1, 3), n=N.reshape(-1, 3), u=np.clip(U.reshape(-1, 2), 0, 1), i=np.arange(len(F) * 3).reshape(-1, 3)); print(n, len(F), 'faces')
        z = np.load(f); m = Mesh(); m.raw(z['v'], z['n'], z['u'], z['i'], 'a_' + n); _c[n, faces] = m
    return _c[n, faces]
def bear(faces=5000, c=(1, 1, 1)): m = Mesh(); return m.add(scan('bear', faces), c=c)
def horse():
    m = Mesh(); m.add(scan('horse', 9000), mat(None, (0, 0, .06), .82))
    for s in (-1, 1): t = np.linspace(-.62, .62, 13); m.tube(np.c_[t, np.full(13, s * .17), .035 + .22 * t ** 2], .022, 'gloss', 8, c=RED)
    [m.tube([(x, -.17, .035 + .22 * x * x), (x, .17, .035 + .22 * x * x)], .016, 'gloss', 8, c=YEL) for x in (-.42, .42)]; o = Mesh(); return o.add(m, rot(-90))
def duck(c=YEL, r=.07):
    m = Mesh(); sph(m, (0, 0, r * .85), r, 'plastic', c, 14, (.95, 1.15, .85)); sph(m, (0, -r * .72, r * 1.95), r * .66, 'plastic', c, 12); m.lathe([(r * .22, 0), (r * .24, r * .18), (r * .08, r * .5), (1e-4, r * .52)], 'plastic', 8, (0, -r * 1.25, r * 1.95), c=ORA, ax=(X, Z, -Y)); [sph(m, (s * r * .30, -r * 1.24, r * 2.18), r * .10, 'dark', s=6) for s in (-1, 1)]; m.lathe([(r * .5, 0), (r * .25, r * .5), (1e-4, r * .7)], 'plastic', 8, (0, r * .95, r * 1.0), c=c, ax=(X, unit(v3(0, -.6, 1)), unit(v3(0, 1, .6)))); return m
def robot(c=BLU, h=.30, e=TEA):
    m = Mesh(); k = h / .30; b = lambda lo, hi, mt, r, c: m.bev(np.array(lo) * k, np.array(hi) * k, mt, r * k, c, 1)
    b((-.055, -.035, .085), (.055, .035, .200), 'gloss', .010, c); b((-.038, -.030, .212), (.038, .030, .272), 'gloss', .010, CRE); [b((s * .030 - .018, -.030, 0), (s * .030 + .018, .028, .090), 'gloss', .008, e) for s in (-1, 1)]; [b((s * .072 - .011, -.014, .100), (s * .072 + .011, .014, .195), 'gloss', .006, e) for s in (-1, 1)]; [m.lathe([(.012 * k, 0), (.012 * k, .006 * k), (.008 * k, .009 * k), (1e-4, .010 * k)], 'metal', 10, (s * .072 * k, 0, .196 * k)) for s in (-1, 1)]
    for s in (-1, 1): m.lathe([(.011 * k, 0), (.011 * k, .004 * k), (1e-4, .007 * k)], 'led', 10, (s * .017 * k, -.030 * k, .246 * k), ax=(X, Z, -Y), c=(1., .16, .05))
    for i, q in enumerate([(1, .1, .05), (1, .7, .05), (.1, 1, .2)]): m.lathe([(.007 * k, 0), (1e-4, .005 * k)], 'led', 8, ((-.026 + .026 * i) * k, -.035 * k, .165 * k), ax=(X, Z, -Y), c=q)
    m.panel((-.036 * k, -.0355 * k, .105 * k), X * .072 * k, Z * .034 * k, 'dark'); m.tube([(0, 0, .27 * k), (0, 0, .31 * k)], .003 * k, 'metal', 6); sph(m, (0, 0, .312 * k), .008 * k, 'gloss', RED, 8); return m
def soldier(h=.34, c=RED):
    m = Mesh(); k = h / .34; L = lambda pr, z, mt, c, s=14: m.lathe([(r * k, y * k) for r, y in pr], mt, s, (0, 0, z * k), c=c)
    m.bev((-.05 * k, -.04 * k, 0), (.05 * k, .04 * k, .02 * k), 'gloss', .004 * k, GRN, 1); [m.lathe([(.016 * k, 0), (.017 * k, .03 * k), (.015 * k, .11 * k)], 'gloss', 10, (s * .018 * k, 0, .02 * k), c=(.02, .02, .03)) for s in (-1, 1)]; L([(.034, 0), (.038, .02), (.034, .06), (.040, .095), (.030, .108), (1e-4, .11)], .125, 'gloss', c); L([(.0385, .015), (.0385, .026)], .125, 'gloss', YEL); L([(.018, -.01), (.026, .008), (.027, .030), (.022, .044), (1e-4, .05)], .235, 'paint', (.75, .47, .33)); L([(.028, 0), (.032, .012), (.030, .062), (.024, .072), (1e-4, .074)], .268, 'gloss', (.02, .02, .025)); L([(.0325, .012), (.0325, .018)], .268, 'gloss', YEL)
    for s in (-1, 1): m.tube([np.array((s * .040, 0, .222)) * k, np.array((s * .052, -.004, .175)) * k, np.array((s * .047, -.018, .135)) * k], .0115 * k, 'gloss', 8, c=c); sph(m, np.array((s * .040, 0, .222)) * k, .014 * k, 'gloss', YEL, 8); sph(m, np.array((s * .010, -.0255, .258)) * k, .0032 * k, 'dark', s=6)
    m.panel(np.array((-.014, -.0275, .238)) * k, X * .028 * k, Z * .008 * k, 'paint', (.9, .9, .86)); return m
def drum(r=.13, c=RED):
    m = Mesh(); m.lathe([(r, .02), (r, .17)], 'gloss', 24, c=c); [m.lathe([(r + .006, z), (r + .008, z + .008), (r + .008, z + .022), (r + .004, z + .028)], 'gloss', 24, c=YEL) for z in (0, .165)]; m.disc((0, 0, .188), r, 'paint', 24, (.88, .84, .74)); a = np.linspace(0, 2 * np.pi, 17); [m.tube([((r + .004) * np.cos(a[i]), (r + .004) * np.sin(a[i]), .165 if i % 2 else .025), ((r + .004) * np.cos(a[i + 1]), (r + .004) * np.sin(a[i + 1]), .025 if i % 2 else .165)], .0025, 'paint', 4, c=(.9, .88, .8), caps=False) for i in range(16)]; return m
def cube(s, i, j=None): m = Mesh(); q = lambda i: (i % 4 / 4 + .002, 1 - (i // 4 + 1) / 4 + .002, (i % 4 + 1) / 4 - .002, 1 - (i // 4) / 4 - .002); h = s / 2; F = [((-h, -h, 0), X, Z), ((h, -h, 0), Y, Z), ((h, h, 0), -X, Z), ((-h, h, 0), -Y, Z), ((-h, -h, s), X, Y)]; [m.panel(o, a * s, b * s, 'blocks', uv=q((i + 5 * k) % 16)) for k, (o, a, b) in enumerate(F)]; return m
def rings(k=1.):
    m = Mesh(); z = .015; m.lathe([(.07 * k, 0), (.072 * k, .008), (.065 * k, .015), (1e-4, .016)], 'gloss', 20, c=CRE)
    for i, c in enumerate((BLU, TEA, GRN, YEL, ORA, RED)): R = (.062 - .006 * i) * k; h = .030 * k; a = np.linspace(-np.pi / 2, np.pi / 2, 7); m.lathe([(R - h / 2 + h / 2 * np.cos(q), h / 2 + h / 2 * np.sin(q)) for q in a], 'gloss', 20, (0, 0, z), c=c); z += h
    sph(m, (0, 0, z + .012 * k), .02 * k, 'gloss', RED, 10); return m
def car(c=RED, k=1.):
    m = Mesh(); m.bev((-.05 * k, -.115 * k, .018 * k), (.05 * k, .115 * k, .055 * k), 'gloss', .014 * k, c, 2); m.bev((-.040 * k, -.040 * k, .050 * k), (.040 * k, .070 * k, .088 * k), 'gloss', .014 * k, c, 2); m.panel((-.032 * k, -.0405 * k, .058 * k), X * .064 * k, Z * .022 * k, 'dark'); [m.lathe([(.022 * k, -.010 * k), (.024 * k, 0), (.022 * k, .010 * k), (.012 * k, .012 * k), (1e-4, .012 * k)], 'dark', 14, (sx * .050 * k, y * k, .024 * k), ax=(Y, Z * sx, X * sx), c=(1, 1, 1)) for sx in (-1, 1) for y in (-.072, .072)]; [m.lathe([(.008 * k, 0), (1e-4, .004 * k)], 'gloss', 8, (s * .032 * k, -.115 * k, .038 * k), ax=(X, Z, -Y), c=(.9, .88, .75)) for s in (-1, 1)]; o = Mesh(); return o.add(m)
def top_(c1=RED, c2=YEL, c3=BLU):
    m = Mesh(); P = [(.004, 0), (.02, .022), (.075, .06), (.105, .085), (.075, .11), (.02, .125), (.008, .13)]
    for i, c in enumerate((c3, c1, c2, c1, c2, c3)): m.lathe(P[i:i + 2], 'gloss', 24, c=c)
    m.lathe([(.008, .13), (.008, .185), (.014, .19), (.014, .205), (1e-4, .21)], 'gloss', 10, c=CRE); return m
def jack(c=BLU):
    m = Mesh(); m.add(cube(.14, 9)); t = np.linspace(0, 1, 40); m.tube(np.c_[.028 * np.cos(t * 30), .028 * np.sin(t * 30), .14 + t * .09], .004, 'metal', 6, caps=False); sph(m, (0, 0, .262), .038, 'paint', (.84, .70, .58), 14); sph(m, (0, -.038, .262), .008, 'gloss', RED, 8); [sph(m, (s * .014, -.034, .275), .0045, 'dark', s=6) for s in (-1, 1)]
    for a, q in ((-55, RED), (0, YEL), (55, TEA)): d = v3(np.sin(np.radians(a)), .1, np.cos(np.radians(a))); m.tube([v3(0, 0, .285), v3(0, 0, .285) + d * .035, v3(0, 0, .29) + d * .075 + v3(0, 0, -.02 * abs(np.sin(np.radians(a))))], [.026, .016, .003], 'paint', 8, c=q); sph(m, v3(0, 0, .29) + d * .078 + v3(0, 0, -.02 * abs(np.sin(np.radians(a)))), .009, 'brass', s=8)
    return m
def xylo(): m = Mesh(); [m.bev((-.16 + i * .042, -.075 + i * .006, .02), (-.125 + i * .042, .075 - i * .006, .032), 'gloss', .004, PAL[i], 1) for i in range(8)]; [m.box((-.17, y - .008, 0), (.17, y + .008, .02), 'wood') for y in (-.045, .045)]; o = Mesh(); return o.add(m, rot(-62, 'x', (0, .03, .07)))
def rocket(c=RED): m = Mesh(); m.lathe([(.020, .03), (.045, .06), (.050, .14), (.044, .20)], 'gloss', 18, c=CRE); m.lathe([(.044, .20), (.030, .25), (.010, .29), (1e-4, .30)], 'gloss', 18, c=c); m.lathe([(.0508, .10), (.0508, .125)], 'gloss', 18, c=c); [m.add(_fin(c), rot(120 * i + 30)) for i in range(3)]; m.lathe([(.016, 0), (.018, .005), (1e-4, .008)], 'gloss', 12, (0, -.046, .165), ax=(X, Z, -Y), c=BLU); return m
def _fin(c): m = Mesh(); P = [(.04, 0, .10), (.09, 0, 0), (.085, 0, 0), (.035, 0, .035)]; m.quad([np.add(p, (0, -.004, 0)) for p in (P[3], P[2], P[1], P[0])], 'gloss', c); m.quad([np.add(p, (0, .004, 0)) for p in (P[0], P[1], P[2], P[3])], 'gloss', c); m.quad([np.add(P[0], (0, .004, 0)), np.add(P[0], (0, -.004, 0)), np.add(P[1], (0, -.004, 0)), np.add(P[1], (0, .004, 0))], 'gloss', c); return m
def wuv(i): return (i % 4 / 4 + .004, 1 - (i // 4 + 1) / 4 + .004, (i % 4 + 1) / 4 - .004, 1 - (i // 4) / 4 - .004)
def star(m, c, ex, ey, n, r, mt='brass', th=.02):
    """five-pointed star, a little raised in the middle"""
    c, ex, ey, n = map(np.asarray, (c, ex, ey, n)); q = [c + (r if i % 2 == 0 else r * .42) * (np.cos(np.pi / 2 + i * np.pi / 5) * ex + np.sin(np.pi / 2 + i * np.pi / 5) * ey) for i in range(10)]; t = c + n * r * .16
    for i in range(10): k = np.cross(q[(i + 1) % 10] - q[i], t - q[i]); m.raw([q[i], q[(i + 1) % 10], t], unit(k) * np.sign(k @ n), 0, [(0, 1, 2)], mt)
def gift(w, d, h, i, rib=None):
    """i = 0: the red box of the whole Christmas series, thin golden ribbon, one golden star in the middle of the front"""
    m = Mesh(); q = wuv(i); s = wuv(1) if i == 0 else q; q = s; a, b = w / 2, d / 2; m.panel((-a, -b, 0), X * w, Z * h, 'wrap', uv=q); [m.panel(o, e * l, Z * h, 'wrap', uv=s) for o, e, l in (((a, -b, 0), Y, d), ((a, b, 0), -X, w), ((-a, b, 0), -Y, d))]; m.panel((-a, -b, h), X * w, Y * d, 'wrap', uv=s)
    if i == 0: t = w * .028; e = w * .008; m.box((-t, -b - e, 0), (t, b + e, h + e), 'brass'); m.box((-a - e, -t, 0), (a + e, t, h + e), 'brass'); m.box((-a - e, -b - e * .8, h / 2 - t), (a + e, b + e * .8, h / 2 + t), 'brass'); star(m, (0, -b - e * 1.4, h / 2), X, Z, -Y, w * .27); star(m, (0, 0, h + e * 1.4), X, Y, Z, w * .20)
    if rib and i: t = min(w, d) * .07; e = .0015; [m.box(lo, hi, 'gloss', rib) for lo, hi in (((-t, -b - e, 0), (t, b + e, h + e)), ((-a - e, -t, 0), (a + e, t, h + e)))]; [m.lathe([(1e-4, 0), (t * 1.6, t * .8), (t * 1.8, t * 2.0), (t * .8, t * 2.6)], 'gloss', 8, (0, 0, h), c=rib, ax=(unit(v3(np.cos(p), np.sin(p), .5)), v3(-np.sin(p), np.cos(p), 0), unit(v3(-.5 * np.cos(p), -.5 * np.sin(p), 1)) + .6 * v3(np.cos(p), np.sin(p), 0))) for p in np.arange(5) * 1.2566]
    return m
def tree(h=2.1, seed=0, lights=True):
    """artificial tree: whorls of branches with flat needles"""
    g = np.random.default_rng(seed); m = Mesh(); m.tube([(0, 0, 0), (0, 0, h * .97)], [.035, .008], 'bark', 8); m.lathe([(.20, 0), (.16, .16), (.17, .18), (.03, .18)], 'gloss', 16, c=RED); P, N, I, U = [], [], [], []; k = 0; tips = []; nb = int(16 * h)
    for w in range(nb):
        z = h * (.16 + .82 * (w / nb)); R = .44 * h * (1 - (z / h - .10) / .92) ** .9 + .03; n = max(4, int(11 * R / (.4 * h)) + 3); off = g.uniform(0, 6)
        for j in range(n):
            a = off + 2 * np.pi * j / n + g.normal(0, .12); L = R * g.uniform(.82, 1.05); d = unit(v3(np.cos(a), np.sin(a), g.uniform(-.10, .22))); b = v3(0, 0, z); side = unit(np.cross(d, Z)); up = np.cross(side, d); tips.append((b + d * L, d)); q = max(5, int(L / .034))
            for i in range(q):
                c = b + d * L * (.18 + .82 * i / q) - Z * .05 * (L * (i / q)) ** 1.5
                for s in (-1, 1): l = .055 * g.uniform(.8, 1.2) * (1.15 - .55 * i / q); v = unit(d * .75 + side * s + up * g.uniform(-.35, .6)) * l; e = unit(np.cross(v, up)) * .0065; P += [c - e, c + e, c + v]; nn = unit(np.cross(e, v)); nn = nn if nn[2] > 0 else -nn; N += [nn] * 3; I += [(k, k + 1, k + 2), (k, k + 2, k + 1)]; U += [(0, 0), (.1, 0), (0, .1)]; k += 3
    m.raw(P, N, U, I, 'needle', np.repeat(np.random.default_rng(1).uniform(.7, 1.5, (len(P) // 3, 1)), 3, 0) * np.ones(3))
    for i, (t, d) in enumerate(tips):
        if i % 3 == 0: sph(m, t - Z * .035, .026, 'gloss' if i % 2 else 'brass', PAL[i % 8] if i % 2 else (1, 1, 1), 10)
        elif lights: sph(m, t - d * .05 + Z * .01, .010, 'bulbA' if i % 2 else 'bulbB', BC[i % 5], 6)
    for a in range(5): p = np.radians(90 + 72 * a); q = lambda r, t: v3(r * np.cos(t), 0, h + .02 + r * np.sin(t)); o = v3(0, .02, h + .02); [m.raw([q(.10, p), o * [1, s, 1], q(.040, p + e * .628)], unit(v3(0, s, 0)), 0, [(0, 1, 2), (0, 2, 1)], 'brass') for s in (-1, 1) for e in (-1, 1)]
    return m
BC = [(1., .05, .03), (1., .50, .06), (.06, .85, .14), (.08, .22, 1.), (1., .10, .42)]
def cage(g, r=(.55, .45), h=.95, n=70):
    """wire bin with balls"""
    m = Mesh(); a, b = r; [m.tube([(sx * a, sy * b, 0), (sx * a, sy * b, h)], .012, 'metal', 6) for sx in (-1, 1) for sy in (-1, 1)]
    for z in np.linspace(.08, h, 8): m.tube([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)], .004, 'metal', 5, closed=True)
    for t in np.linspace(-1, 1, 11)[1:-1]: [m.tube([(t * a, s * b, .08), (t * a, s * b, h)], .003, 'metal', 4, caps=False) for s in (-1, 1)]; [m.tube([(s * a, t * b, .08), (s * a, t * b, h)], .003, 'metal', 4, caps=False) for s in (-1, 1)]
    m.box((-a, -b, .05), (a, b, .08), 'metal'); Q = []; R = .115
    for _ in range(9000):
        x, y = g.uniform(-a + R, a - R), g.uniform(-b + R, b - R); z = .08 + R
        for q in Q: d2 = (x - q[0]) ** 2 + (y - q[1]) ** 2; z = max(z, q[2] + np.sqrt(4 * R * R - d2)) if d2 < 4 * R * R else z
        if z < h + .10: Q.append((x, y, z))
        if len(Q) >= n: break
    for i, q in enumerate(Q): c = PAL[g.integers(8)]; ball(m, q, R, [c, CRE] * 3 if i % 3 else [c], 18 if i % 3 else 16, 10, (g.uniform(0, 180), 'xyz'[i % 3]), 'gloss')
    return m
