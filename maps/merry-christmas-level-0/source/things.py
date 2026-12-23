"""things.py [build]: everything that moves or changes: gift, tape, mittens, blanket, boot prints, clock hands, slippers, mug, the man in red, the one who walks ahead -> data/things.pkl"""
import sys, os, pickle, json, numpy as np
from kit import *; import figures as Fg; from figures import cap, ell, smin, smax, field, put, A3, sm
F = np.float32; BY = 5.08; HEARTH = .055
def mitt(col, fur, curl, sleeve, scol):
    """a right hand: wrist at 0, fingers to +y, palm down, thumb to -x, sleeve to -y"""
    m = Mesh(); a1, a2 = curl * .75, curl * 1.55; d1 = np.array([0, np.cos(a1), -np.sin(a1)]); d2 = np.array([0, np.cos(a1 + a2 * .6), -np.sin(a1 + a2 * .6)])
    def hand(p):
        d = ell(p, (0, .058, 0), (.050, .066, .031))
        for i, x in enumerate((-.024, 0., .024)): b = np.array([x, .092 - .10 * abs(x), .0]); L = (.043, .050, .044)[i]; e = b + d1 * L; d = smin(d, smin(cap(p, b, e, .0245, .0235), cap(p, e, e + d2 * L * .9, .0235, .0200), .012), .020)
        t = np.array([-.036, .036, -.006]); e = t + unit((-.62, .72, -.15 - .5 * curl)) * .044; d = smin(d, smin(cap(p, t, e, .0215, .0200), cap(p, e, e + unit((-.25 + .5 * curl, .92, -.25 - .5 * curl)) * .030, .0200, .0165), .010), .018); return smin(d, cap(p, (0, .02, 0), (0, -.02, 0), .037, .036), .02)
    def cuff(p):
        th = np.arctan2(p[..., 0], p[..., 2]); d = np.maximum(np.hypot(p[..., 0], p[..., 2] * 1.12) - .0415 - .0015 * np.sin(th * 26), np.abs(p[..., 1] + .030) - .032); return d - .003
    def furr(p):
        q = np.hypot(np.hypot(p[..., 0], p[..., 2]) - .052, (p[..., 1] + .055) * .72) - .021; n = np.sin(p[..., 0] * 310 + 2 * np.sin(p[..., 1] * 200)) * np.sin(p[..., 1] * 290 + 1.3) * np.sin(p[..., 2] * 300 + .7); return q - .0042 * n - .004 * np.sin(p[..., 0] * 95) * np.sin(p[..., 1] * 90 + 1) * np.sin(p[..., 2] * 100)
    def slv(p): d, h, v = cap(p, (0, -.055, 0), (0, -.46, -.03), .056, .083, True); return np.maximum(d - .0055 * np.sin(h * 34 + v[..., 0] * 38) * np.clip(1.2 - h, 0, 1) - .003 * np.sin(h * 71 + v[..., 2] * 60), p[..., 1] + .062)
    parts = [(hand, (-.12, -.04, -.17), (.09, .21, .07), .0030, 'knit', col), (cuff, (-.06, -.075, -.06), (.06, .012, .06), .0024, 'knit', np.array(col) * .85)] + ([(furr, (-.085, -.09, -.085), (.085, -.018, .085), .0026, 'wool', fur)] if fur else []) + [(slv, (-.11, -.56, -.15), (.11, -.05, .11), .0045, 'wool' if fur else 'twill', scol)]
    every = lambda p: np.min([f(p) for f, *_ in parts], 0)
    for fn, lo, hi, h, mt, c in parts:
        v, f, n = field(fn, lo, hi, h); ao = np.ones(len(v))
        for r, w in ((.010, .35), (.03, .30), (.07, .2)): ao -= w * np.clip(1 - every((v + n * r).astype(F)) / r, 0, 1)
        put(m, v, f, n, mt, np.clip(ao, .15, 1)[:, None] * np.array(c)[None])
    if fur:
        g = np.random.default_rng(3)
        for _ in range(900): a, b = g.uniform(0, 6.283), g.uniform(0, 6.283); r = .052 + .023 * np.cos(b); p = np.array([r * np.cos(a), -.055 + .030 * np.sin(b), r * np.sin(a)]); n = unit(np.array([np.cos(b) * np.cos(a), np.sin(b), np.cos(b) * np.sin(a)]) + g.normal(0, .45, 3)); L = g.uniform(.008, .018); m.tube([p, p + n * L * .6, p + n * L + g.normal(0, .003, 3)], [.0011, .0008, .0002], 'wool', 4, c=tuple(np.array(fur) * g.uniform(.85, 1.15)), caps=False)
    return m
def gift(open_=False):
    """0.20 m, crimson paper, a thin gold ribbon cross, one gold star in the middle of the front (-y)"""
    b, l = Mesh(), Mesh(); s = .100; h = .150; t = .004
    for (lo, hi) in (((-s, -s, 0), (s, -s + t, h)), ((-s, s - t, 0), (s, s, h)), ((-s, -s, 0), (-s + t, s, h)), ((s - t, -s, 0), (s, s, h)), ((-s, -s, 0), (s, s, t))): b.bev(lo, hi, 'giftred', .0015, seg=1)
    for sg in (-1, 1): b.box((-.009, sg * (s + .0008) - .0008, .001), (.009, sg * (s + .0008) + .0008, h), 'ribbon'); b.box((sg * (s + .0008) - .0008, -.009, .001), (sg * (s + .0008) + .0008, .009, h), 'ribbon')
    g = np.random.default_rng(6)
    for i in range(26): p = np.array([g.uniform(-.07, .07), g.uniform(-.07, .07), .05 + g.uniform(0, .03)]); n = 7; A, B = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r = rot(g.uniform(0, 360), 'z')[:3, :3] @ rot(g.uniform(-35, 35), 'x')[:3, :3]; P = np.stack([A * .030, B * .030, .010 * np.sin(A * 3 + g.uniform(0, 6)) * np.cos(B * 3 + g.uniform(0, 6))], -1).reshape(-1, 3) @ r.T + p; P[:, :2] = np.clip(P[:, :2], -.093, .093); k = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); [np.add.at(N, I[:, j], fn) for j in range(3)]; b.raw(P, unit(N), 0, I, 'papr', (.80, .76, .66))
    sl = s + .006; l.bev((-sl, -sl, 0), (sl, sl, .042), 'giftred', .003, seg=1)
    l.box((-.009, -sl - .0012, 0), (.009, sl + .0012, .0432), 'ribbon'); l.box((-sl - .0012, -.009, 0), (sl + .0012, .009, .0432), 'ribbon'); a = np.linspace(0, 2 * np.pi, 41)
    for q in range(6): t_ = np.linspace(0, 1, 15); w = q * np.pi / 3 + .3; R = .050 if q % 2 else .040; P = np.stack([np.cos(w) * R * np.sin(np.pi * t_) * (1 + .1 * q % 2), np.sin(w) * R * np.sin(np.pi * t_), .043 + .028 * np.sin(np.pi * t_) + .018 * np.sin(2 * np.pi * t_)], 1); e = np.array([-np.sin(w), np.cos(w), 0]) * .009; T = np.gradient(P, axis=0); n = unit(np.cross(e, T)); j = np.arange(14); l.raw(np.r_[P - e, P + e], np.r_[n, n], 0, np.concatenate([np.stack([j, j + 15, j + 16], 1), np.stack([j, j + 16, j + 1], 1)]), 'ribbon')
    l.lathe([(.013, .040), (.014, .052), (.006, .060), (1e-4, .061)], 'ribbon', 18)
    P = [];  r0, r1 = .034, .0145                                                                       # the star, raised, across body and lid: it belongs to the front of the box
    for i in range(10): q = np.pi / 2 + i * np.pi / 5; r = r0 if i % 2 == 0 else r1; P.append((r * np.cos(q), 0, r * np.sin(q)))
    o = np.array([0, -s - .0025, .080]); P = np.array(P) + o; [b.quad([P[(i + 1) % 10], P[i], o + (0, -.011, 0), o + (0, -.011, 0)][::-1][:0] or [P[i], P[(i + 1) % 10], o + (0, -.011, 0), o + (0, -.011, 0)][::1], 'gold') for i in range(10)]
    return b, l
def tag():
    m = Mesh(); w, h = .092, .0575; P = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]; U = [(0, 1 - 640 / 2048), (.5, 1 - 640 / 2048), (.5, 1), (0, 1)]; m.quad(P, 'sign', uv=U); m.quad([(x, .0012, z) for x, _, z in P][::-1], 'papr', (.80, .72, .55)); q_ = np.linspace(0, 1, 26); hx, hz = -w / 2 + .0055, h / 2 - .0055; m.disc((hx, -.0004, hz), .0016, 'black', 12) if False else None; m.tube(np.stack([hx - .010 * np.sin(q_ * np.pi) + .006 * np.sin(q_ * 2 * np.pi), -.0012 - .003 * np.sin(q_ * np.pi), hz + .024 * np.sin(q_ * np.pi * .97)], 1), .00055, 'ribbon', 6); return m
def vhs():
    """label side up (+z), the edge that goes into the machine first to +y"""
    m = Mesh(); w, d, h = .188, .104, .025; m.bev((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'plastic', .0022, (.022, .021, .022), seg=2); m.box((-w / 2 + .004, d / 2 - .020, .0006), (w / 2 - .004, d / 2 + .0008, h + .0006), 'plastic', (.03, .029, .03))
    for sx in (-1, 1): m.panel((sx * .046 - .026, -.030, h + .0003), X * .052, Y * .042, 'satin', (.035, .03, .028)); m.disc((sx * .046, -.009, h + .0006), .0135, 'white', 24); m.disc((sx * .046, -.009, h + .0009), .0085, 'black', 6)
    m.panel((-.018, -.034, h + .0008), X * .036, Y * .050, 'papr', (.86, .82, .74)); m.panel((-.075, -d / 2 - .0003, .004), X * .150, Z * .0175, 'sign', uv=(.5, 1 - 320 / 2048, 1, 1)); m.panel((-.072, -.0505, h + .0010), X * .144, Y * .0205, 'sign', uv=(.5, 1 - 320 / 2048, 1, 1)); return m
def blanket(fold=1.):
    """over the lap of someone in the left seat; origin at that seat (x 0 = middle of the person), y from the waist to beyond the knees"""
    nu, nv = 150, 170; u = np.linspace(-.47, .47, nu); v = np.linspace(0, 1.02, nv); U, V = np.meshgrid(u, v); kn, r = .50, .075
    top = .655 - .02 * np.exp(-((V - .1) / .1) ** 2); a = np.clip((V - kn) / r, 0, np.pi / 2 * .96); ln = np.clip(V - kn - r * np.pi / 2 * .96, 0, 9); y = np.minimum(V, kn) + r * np.sin(a) + ln * .05; z = top - r * (1 - np.cos(a)) - ln * .995; ny, nz = np.sin(a), np.cos(a)
    pr = np.exp(-((np.abs(U) - .115) / .072) ** 2); lap = np.interp(np.abs(U), [0, .05, .115, .19, .25, .32, .47], [-.035, -.022, 0, -.035, -.115, -.165, -.175]); hang = np.interp(np.abs(U), [0, .05, .115, .19, .25, .32, .47], [-.05, -.03, 0, -.012, -.03, -.055, -.10]); k = np.clip((V - .44) / .16, 0, 1); k = k * k * (3 - 2 * k); D = lap * (1 - k) + hang * k
    f = .012 * np.sin(U * 21 + 3.1 * np.sin(V * 5.2) + 1.2) * np.clip(np.abs(U) * 4 - .5, 0, 1) + .010 * np.sin(U * 34 + V * 7 + 2 * np.sin(V * 9)) * k * np.clip(np.abs(np.abs(U) - .115) * 14, .15, 1) + .006 * np.sin(V * 38 + 9 * U + 2 * np.sin(U * 13)) * (1 - k) * np.exp(-((np.abs(U) - .05) / .08) ** 2); D = D + f; X_ = U * (1 - .05 * k); P = np.stack([X_, y + ny * D, z + nz * D], -1); P[..., 2] = np.maximum(P[..., 2], .02); P[..., 2] = np.where(V < .40, np.maximum(P[..., 2], .478 + .004 * np.sin(U * 50 + V * 30)), P[..., 2])
    m = Mesh()
    for s in (1, -1):
        Q = P if s > 0 else P - np.stack([0 * U, ny, nz], -1) * .006; gu, gv = np.gradient(Q, axis=1), np.gradient(Q, axis=0); n = unit(np.cross(gu, gv)) * s; j = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); I = np.concatenate([np.stack([j, j + 1, j + nu + 1], 1), np.stack([j, j + nu + 1, j + nu], 1)]); m.raw(Q, n.reshape(-1, 3), np.stack([U, V], -1).reshape(-1, 2), I if s > 0 else I[:, ::-1], 'plaid')
    g = np.random.default_rng(8)
    for i in range(150): x = -.465 + .93 * i / 149; j = int(i * (nu - 1) / 149); p = P[-1, j]; e = g.normal(0, .006, 3); m.tube([p, p + (e[0], e[1] * .5 + .003, -.022), p + (e[0] * 1.8, e[1] + .004, max(-.045, -.004 - p[2]))], [.0022, .0024, .0010], 'wool', 5, c=[(.55, .05, .05), (.06, .16, .08), (.75, .68, .52)][i % 3], caps=False)
    return m
def folded():
    m = Mesh(); [m.bev((-.21, -.16 + .004 * i, .018 * i), (.21, .16 - .003 * i, .018 * i + .0175), 'plaid', .0085, seg=3) for i in range(5)]; return m
def prints(kind):
    m = Mesh(); u = (0, 0, .5, 1) if kind == 0 else (.5, 0, 1, 1); m.panel((-.105, -.205, 0), X * .21, Y * .41, 'prints', uv=u, step=.1); return m
def hands_(L, w): m = Mesh(); m.bev((-w, -.0008, -.016), (w, .0008, L), 'dark', .0006, seg=1, c=(.6, .5, .5)); return m
def cookies(bit):
    """what lies on the plate: four with chocolate, a star with icing, a gingerbread man; bit: one of them has been bitten into"""
    m = Mesh(); g = np.random.default_rng(12); SPOT = [((-.050, -.036, .010), 0, 0), ((.048, -.044, .010), 0, 1), ((.000, .058, .010), 0, 2), ((.004, -.004, .0245), 9, 3)]
    def put_(v, f, n, mt, c, M): k = Mesh(); put(k, v, f, n, mt, c); m.add(k, M)
    for (o, tilt, k) in SPOT:
        R = .0345; h1 = [(g.uniform(0, 6.283), np.sqrt(g.uniform(.02, .72)) * R, g.uniform(.0036, .0056)) for _ in range(9)]; ch = [(r * np.cos(a), r * np.sin(a), s) for a, r, s in h1]; ph = g.uniform(0, 6, 4)
        cut = bit and k == 1
        def bite(p): return np.min([np.hypot(np.hypot(p[..., 0] - x, p[..., 1] - y), .4 * (p[..., 2] - .006)) - .0125 for x, y in ((.030, -.016), (.022, -.028), (.036, -.001))], 0)
        def dough(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = np.hypot(x, y); a = np.arctan2(y, x); e = R + .0013 * np.sin(3 * a + ph[0]) + .0008 * np.sin(7 * a + ph[1]); top = .0118 - .0052 * (r / R) ** 3 + .0010 * np.sin(x * 190 + ph[2]) * np.sin(y * 210 + ph[3]) + .00045 * np.sin(x * 700 + 3 * np.sin(y * 300)) * np.sin(y * 640); d = smax(r - e, np.maximum(z - top, -z), .005)
            for cx, cy, s in ch: d = np.maximum(d, -(np.hypot(np.hypot(x - cx, y - cy), z - .0125) - s * 1.12))
            return smax(d, -bite(p), .001) if cut else d
        def chip(p):
            d = np.min([np.hypot(np.hypot(p[..., 0] - cx, p[..., 1] - cy), (p[..., 2] - .0118) * 1.25) - s for cx, cy, s in ch], 0); return smax(d, -bite(p), .001) if cut else d
        M = mat(p=o) @ rot(g.uniform(0, 360), 'z') @ rot(tilt, 'x')
        v, f, n = field(dough, (-.040, -.040, -.002), (.040, .040, .017), .0014); r = np.hypot(v[:, 0], v[:, 1]); q = np.clip((r / R - .55) / .5, 0, 1)[:, None]; c = np.array((.62, .37, .16)) * (1 - q) + np.array((.40, .19, .065)) * q; c = c * (.86 + .28 * (np.sin(v[:, 0] * 330 + ph[1]) * np.sin(v[:, 1] * 290 + ph[2]) * .5 + .5))[:, None]
        if cut: c = np.where((np.abs(bite(v)) < .0011)[:, None], (.72, .49, .25), c)
        put_(v, f, n, 'papr', c, M); v, f, n = field(chip, (-.040, -.040, .002), (.040, .040, .021), .0013); put_(v, f, n, 'satin', np.tile((.055, .022, .012), (len(v), 1)), M)
    man = lambda p: smin(smin(smin(np.hypot(p[..., 0], p[..., 1] - .034) - .0145, cap(p * A3(1, 1, 0), (0, .016, 0), (0, -.006, 0), .0125, .0145), .006), np.minimum(cap(p * A3(1, 1, 0), (-.026, .014, 0), (.026, .014, 0), .0072, .0072), 1), .006), np.minimum(cap(p * A3(1, 1, 0), (-.005, -.008, 0), (-.0135, -.036, 0), .0088, .0080), cap(p * A3(1, 1, 0), (.005, -.008, 0), (.0135, -.036, 0), .0088, .0080)), .005)
    body = lambda p: smax(man(p), np.abs(p[..., 2] - .0040) - .0040, .003)
    ice = lambda p: np.minimum(np.maximum(np.abs(man(p) + .0034) - .0007, np.abs(p[..., 2] - .0084) - .0009), np.min([np.hypot(np.hypot(p[..., 0] - x, p[..., 1] - y), p[..., 2] - .0082) - r for x, y, r in ((-.0048, .0375, .0015), (.0048, .0375, .0015), (0, .012, .0019), (0, .002, .0019), (-.0050, .0305, .0011), (-.0026, .0290, .0011), (0, .0285, .0011), (.0026, .0290, .0011), (.0050, .0305, .0011))], 0))
    M = mat(p=(.064, .034, .0125)) @ rot(-128, 'z') @ rot(-7, 'x'); v, f, n = field(body, (-.040, -.050, -.002), (.040, .054, .011), .0010); put_(v, f, n, 'papr', np.array((.36, .165, .060)) * (.9 + .2 * (np.sin(v[:, 0] * 410) * np.sin(v[:, 1] * 370) * .5 + .5))[:, None], M); v, f, n = field(ice, (-.040, -.050, .005), (.040, .054, .012), .0007); put_(v, f, n, 'white', np.tile((.86, .84, .80), (len(v), 1)), M)
    def st(p, r0=.0335, r1=.0165):
        r = np.hypot(p[..., 0], p[..., 1]); a = np.abs((np.arctan2(p[..., 0], p[..., 1]) + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5); u, w = r * np.cos(a), r * np.sin(a); ex, ey = r1 * np.cos(np.pi / 5) - r0, r1 * np.sin(np.pi / 5); return -(ex * w - ey * (u - r0)) / np.hypot(ex, ey) - .0016
    M = mat(p=(-.058, .044, .0125)) @ rot(24, 'z') @ rot(6, 'x'); v, f, n = field(lambda p: smax(st(p), np.abs(p[..., 2] - .004) - .004, .003), (-.040, -.040, -.002), (.040, .040, .011), .0010); put_(v, f, n, 'papr', np.tile((.60, .37, .17), (len(v), 1)), M); v, f, n = field(lambda p: smax(st(p) + .0042, np.abs(p[..., 2] - .0084) - .0012, .001), (-.040, -.040, .005), (.040, .040, .012), .0009); put_(v, f, n, 'ceramic', np.tile((.55, .035, .035), (len(v), 1)), M)
    return m
def slip_own(m):
    """one felt slipper, toe to -y, open at the heel, wool round the opening"""
    w = lambda y: .046 + .006 * np.sin((y + .13) / .26 * np.pi * 1.0) - .010 * np.clip((y - .02) / .11, 0, 1)
    def out(p): x, y, z = p[..., 0], p[..., 1], p[..., 2]; k = w(y); e = np.hypot(np.clip(np.abs(x) - k + .044, 0, None), np.clip(np.abs(y) - .092, 0, None)) - .044; return e
    sole = lambda p: smax(out(p) - .001, np.abs(p[..., 2] - .009) - .009, .006)
    def upper(p):
        o = ell(p, (0, -.052, .020), (.0505, .088, .058)); i = ell(p, (0, -.050, .020), (.0435, .081, .051)); d = smax(o, -i, .004); d = np.maximum(d, .012 - p[..., 2]); d = smax(d, p[..., 1] - .012 - .55 * (p[..., 2] - .03) * -1, .006); return d - .0012 * np.sin(p[..., 0] * 160) * np.sin(p[..., 1] * 150)
    inner = lambda p: smax(out(p) + .006, np.abs(p[..., 2] - .020) - .005, .005)
    def trim(p): r = np.hypot(p[..., 0] / .0500, (p[..., 2] - .020) / .0560); ring = np.hypot((r - 1) * .050, p[..., 1] - .010 + .55 * (p[..., 2] - .03)) - .0095; k = np.sin(p[..., 0] * 420 + 2 * np.sin(p[..., 1] * 300)) * np.sin(p[..., 2] * 430) * np.sin(p[..., 1] * 400 + 1); return np.maximum(ring, .016 - p[..., 2]) - .0018 * k
    for fn, mt, c, h in ((sole, 'rubber', (1.6, 1.3, 1.1), .0030), (upper, 'wool', (.34, .055, .050), .0026), (inner, 'wool', (.62, .55, .44), .0030), (trim, 'wool', (.80, .75, .66), .0026)): v, f, n = field(fn, (-.075, -.16, -.004), (.075, .155, .095), h); put(m, v, f, n, mt, np.tile(np.array(c), (len(v), 1)))
def slippers():
    f = 'assets/slipper.npz'; m = Mesh()
    for s in (0, 1):
        o = Mesh()
        if os.path.exists(f): z = np.load(f); o.raw(z['v'], z['n'], z['u'], z['i'], 'a_slipper')
        else: slip_own(o)
        M = rot(180, 'z', ((-.0625, .0625)[s], 0, 0)); M[:3, 0] *= -1 if s else 1; m.add(o, M)
    return m
def sleeper():
    """the one who followed the lights, asleep in the left seat; origin like the blanket's: hips at y 0, facing +y"""
    q = dict(Fg.POSE['cam']); q.update(hands=((-.10, -.245, 1.045), (.075, -.255, 1.030)), hint=((-.42, -.05, 1.12), (.42, -.05, 1.12))); Fg.POSE['sit_'] = q; m = Mesh(); ln = lambda p: p
    parts = [(lambda p: np.maximum(Fg.coat(p, q), .90 - p[..., 2]), (-.50, -.40, .88), (.50, .30, 1.87), .0062, 'twill', q['col']), (lambda p: Fg.head(p, q), (-.10, -.12, 1.42), (.10, .13, 1.80), .004, 'skin_', (.55, .36, .27))]
    for sd in (-1, 1): S, E, H = Fg.arm(q, sd); W = E + (H - E) * .86; parts.append(((lambda sd: lambda p: Fg.hand(p, q, sd) - .004)(sd), W - .15, W + .19, .0036, 'knit', (.34, .33, .33)))
    for fn, lo, hi, h, mt, c in parts: v, f, n = field(fn, lo, hi, h); put(m, v, f, n, 'paint' if mt == 'skin_' else mt, np.array(c)[None] * np.ones((len(v), 1)))
    g = np.random.default_rng(2); a = np.linspace(0, 2 * np.pi, 150)[:-1]; R = np.c_[.098 * np.sin(a), -.070 + .012 * np.cos(2 * a), 1.672 + .128 * np.cos(a)]
    for i in range(len(a)):
        for j in range(7): o = np.array([np.sin(a[i]), 0, np.cos(a[i])]); v = unit(o * g.uniform(.4, 1.1) + g.normal(0, .35, 3) + (0, -.75, 0)); b = R[i] + g.normal(0, .004, 3); L = g.uniform(.020, .036); m.tube([b, b + v * L * .6, b + v * L + (0, 0, -.006)], [.0022, .0016, .0004], 'wool', 4, c=tuple(np.array([.42, .33, .22]) * g.uniform(.6, 1.3)), caps=False)
    d = m.done(); z = np.clip((d['v'][:, 2] - 1.45) / .22, 0, 1); z = z * z * (3 - 2 * z)                         # head down and a little to the side
    for key in ('v', 'n'):
        V = d[key].astype(float); o = np.array([0, .02, 1.45]) if key == 'v' else 0; w = np.radians(26) * z; b = np.radians(-13) * z; V = V - o; c, s = np.cos(w), np.sin(w); y_, z_ = c * V[:, 1] - s * V[:, 2], s * V[:, 1] + c * V[:, 2]; V[:, 1], V[:, 2] = y_, z_; c, s = np.cos(b), np.sin(b); x_, z_ = c * V[:, 0] - s * V[:, 2], s * V[:, 0] + c * V[:, 2]; V[:, 0], V[:, 2] = x_, z_; V = V + o; d[key] = V.astype('f4')
    A = rot(180, 'z') @ rot(-11, 'x', (0, 0, 0)); B = mat(p=(0, 0, -.93)); M = mat(p=(0, .03, .50)) @ A @ B; d['v'] = (d['v'] @ M[:3, :3].T + M[:3, 3]).astype('f4'); d['n'] = (d['n'] @ M[:3, :3].T).astype('f4')
    l = Mesh()
    for sd in (-1, 1): fn = lambda p: smin(cap(p, (sd * .10, .02, .565), (sd * .115, .50, .575), .088, .068), cap(p, (sd * .115, .50, .575), (sd * .10, .56, .11), .066, .048), .03); v, f, n = field(fn, (-.24, -.10, .05), (.24, .66, .68), .008); put(l, v, f, n, 'twill', (.05, .055, .075))
    e = l.done(); k = len(d['v']); return {a_: np.concatenate([d[a_], e[a_] + (k if a_ == 'i' else 0)]) for a_ in d}
def coarse(n):
    Fg.RES = 2.1; d = Fg.make(n); Fg.RES = 1.; return d
def standin():
    """a tall man in a long red coat, only for as long as the modelled one is missing"""
    q = dict(Fg.POSE['cam']); q.update(col=(.42, .02, .025), nocam=True, hands=((-.29, -.04, .90), (.29, -.04, .90)), hint=((-.44, .10, 1.15), (.44, .10, 1.15)), k=1.12); Fg.POSE['red_'] = q; return coarse('red_')
def santa_own():
    """the one in red: 2 m, wide, white beard, a cap that falls to one side, fur at every edge; front -y"""
    m = Mesh(); n3 = lambda p, f, a: a * np.sin(p[..., 0] * f + 2 * np.sin(p[..., 1] * f * .7)) * np.sin(p[..., 1] * f * .93 + 1.3) * np.sin(p[..., 2] * f * 1.04 + .7); flat = A3(1, 1.12, 1)
    rad = lambda z: np.interp(z, [.30, .60, .95, 1.10, 1.30, 1.48, 1.58], [.335, .315, .300, .292, .262, .205, .10])
    fold = lambda p: .010 * np.sin(np.arctan2(p[..., 0], p[..., 1]) * 9 + p[..., 2] * 2.) * np.clip((1.0 - p[..., 2]) / .6, 0, 1)
    def robe(p): r = np.hypot(p[..., 0], p[..., 1] * 1.12); return smax((r - rad(p[..., 2]) - fold(p)) * .9, np.abs(p[..., 2] - .945) - .635, .03) + n3(p, 160, .0010)
    def ring(p, z, h, k, w=.030): r = np.hypot(p[..., 0], p[..., 1] * 1.12) - rad(z) - .012; return np.hypot(np.maximum(np.abs(r) - w * .45, 0), np.maximum(np.abs(p[..., 2] - z) - h, 0)) - w * .75 + n3(p, 210, .006)
    SH, EL, WR = (.235, .0, 1.455), (.395, .035, 1.20), (.330, -.115, .985)
    def side(p): return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
    def arms(p): q = side(p); d = smin(cap(q, SH, EL, .105, .098), cap(q, EL, WR, .098, .088), .03); return d - .006 * np.sin(q[..., 2] * 46 + q[..., 0] * 30)
    def cuffs(p): q = side(p); e = np.array(WR) + (np.array(WR) - np.array(EL)) * .05; return cap(q, tuple(e), tuple(e + unit(np.array(WR) - np.array(EL)) * .035), .096, .096) + n3(p, 210, .006)
    def mits(p): q = side(p); return smin(cap(q, (.318, -.145, .915), (.315, -.170, .815), .050, .042), cap(q, (.292, -.165, .905), (.272, -.200, .850), .024, .020), .02)
    def face(p): return smin(ell(p, (0, -.010, 1.700), (.092, .108, .125)), ell(p, (0, -.122, 1.690), (.021, .024, .022)), .012)
    def beard(p): d = smin(ell(p, (0, -.070, 1.575), (.118, .088, .150)), ell(p, (0, -.100, 1.455), (.082, .062, .125)), .05); d = smin(d, ell(p * A3(1, 1, 1), (0, .02, 1.66), (.112, .100, .085)), .03); d = np.maximum(d, -ell(p, (0, -.13, 1.735), (.080, .070, .070))); return d + n3(p, 95, .0085) + n3(p, 230, .0030)
    def lip(p): q = side(p); return cap(q, (.012, -.128, 1.655), (.075, -.105, 1.632), .021, .012) + n3(p, 200, .003)
    def brow(p): q = side(p); return cap(q, (.022, -.108, 1.752), (.062, -.092, 1.756), .010, .007) + n3(p, 260, .002)
    def hat(p): d = smin(ell(p, (0, .008, 1.800), (.112, .122, .100)), cap(p, (0, .02, 1.86), (.085, .045, 1.945), .082, .058), .05); d = smin(d, cap(p, (.085, .045, 1.945), (.185, .055, 1.870), .056, .034), .04); d = smin(d, cap(p, (.185, .055, 1.870), (.205, .050, 1.780), .034, .020), .03); return smax(d, 1.782 - p[..., 2], .01) + .004 * np.sin(p[..., 0] * 60 + p[..., 2] * 40)
    def band(p): r = np.hypot(p[..., 0], (p[..., 1] - .004) * .93) - .112; return np.hypot(np.maximum(np.abs(r) - .008, 0), np.maximum(np.abs(p[..., 2] - 1.795) - .018, 0)) - .020 + n3(p, 210, .006)
    pom = lambda p: np.linalg.norm(p - A3(.208, .050, 1.735), axis=-1) - .038 + n3(p, 190, .008)
    def strip(p): r = np.hypot(p[..., 0], p[..., 1] * 1.12) - rad(p[..., 2]) - .014; return smax(np.hypot(np.maximum(np.abs(r) - .010, 0), np.maximum(np.abs(p[..., 0]) - .030, 0)) - .020, np.maximum(np.abs(p[..., 2] - .90) - .56, p[..., 1]), .01) + n3(p, 210, .006)
    def belt(p): r = np.hypot(p[..., 0], p[..., 1] * 1.12) - rad(1.0) - .016; return smax(np.abs(r) - .012, np.abs(p[..., 2] - 1.0) - .040, .008)
    def boots(p): q = side(p); d = smin(cap(q, (.125, .02, .38), (.125, .02, .10), .088, .078), ell(q, (.130, -.075, .062), (.075, .155, .072)), .04); return smax(d, -q[..., 2] + .002, .01)
    red, fur = (.62, .022, .028), (.88, .85, .78); al = [robe, arms, beard, hat]
    for fn, lo, hi, h, mt, c in ((robe, (-.40, -.36, .27), (.40, .36, 1.62), .010, 'wool', red), (arms, (-.53, -.24, .86), (.53, .17, 1.60), .009, 'wool', red), (lambda p: ring(p, .325, .030, 0, .040), (-.46, -.42, .23), (.46, .42, .42), .008, 'wool', fur), (strip, (-.09, -.40, .30), (.09, .02, 1.50), .007, 'wool', fur), (cuffs, (-.47, -.27, .83), (.47, .06, 1.08), .007, 'wool', fur), (mits, (-.40, -.27, .74), (.40, -.06, .99), .006, 'knit', (.50, .02, .025)), (face, (-.13, -.16, 1.55), (.13, .13, 1.86), .005, 'skin', (.78, .50, .40)), (beard, (-.16, -.20, 1.29), (.16, .15, 1.80), .005, 'wool', (.90, .88, .84)), (lip, (-.11, -.17, 1.60), (.11, -.07, 1.70), .004, 'wool', (.93, .91, .88)), (brow, (-.09, -.14, 1.73), (.09, -.07, 1.78), .003, 'wool', (.93, .91, .88)), (hat, (-.15, -.15, 1.74), (.28, .19, 2.06), .006, 'wool', red), (band, (-.17, -.17, 1.74), (.17, .18, 1.85), .005, 'wool', fur), (pom, (.15, -.01, 1.68), (.27, .11, 1.79), .004, 'wool', fur), (belt, (-.36, -.33, .94), (.36, .33, 1.06), .006, 'leather', (.05, .035, .025)), (boots, (-.24, -.26, -.01), (.24, .14, .49), .007, 'leather', (.05, .038, .03))):
        v, f, n = field(fn, lo, hi, h); ao = np.ones(len(v))
        for r, w in ((.03, .30), (.09, .30)): q_ = (v + n * r).astype(F); ao -= w * np.clip(1 - np.min([g(q_) for g in al], 0) / r, 0, 1)
        put(m, v, f, n, mt, np.clip(ao, .2, 1)[:, None] * np.array(c)[None])
    for s in (-1, 1): m.lathe([(.001, 0), (.008, .003), (.0105, .009), (.001, .016)], 'black', 12, (s * .036, -.108, 1.722))
    m.tube([(-.05, -.322, .955), (.05, -.322, .955), (.05, -.322, 1.045), (-.05, -.322, 1.045)], .007, 'brass', 8, closed=True); return m
def digits(i):
    m = Mesh(); x, y, z, w, h = json.load(open('data/spots.json'))['digits']; m.face = 9; u, v = .5 + (i % 2) * .25, 1 - (320 + (i // 2 + 1) * 160) / 2048; m.panel((x, y - .0006, z), X * w, Z * h, 'digit', uv=(u, v, u + .25, v + 160 / 2048)); return m
def mug2(full):
    m = Mesh(); g = np.random.default_rng(5 + full); m.lathe([(.001, 0), (.034, 0), (.039, .004), (.0415, .02), (.0415, .088), (.0400, .0915), (.0382, .090), (.0378, .078), (.0375, .010), (.001, .008)], 'ceramic', 40); m.lathe([(.0420, .052), (.0424, .054), (.0424, .064), (.0420, .066)], 'ceramic', 40, c=(.45, .05, .05)); t = np.linspace(-1.25, 1.25, 16); d = v3(np.cos(-.4), np.sin(-.4), 0); m.tube([d * (.036 + .034 * np.cos(q)) + Z * (.047 + .030 * np.sin(q)) for q in t], .0055, 'ceramic', 10); z = .078 if full else .0125; m.lathe([(.0377, z), (.001, z + .0004)], 'cocoa', 30)
    if full:
        for i in range(5): a_, r = g.uniform(0, 6.28), g.uniform(.0, .023); q = v3(r * np.cos(a_), r * np.sin(a_), .0745); m.bev(q - (.0075, .0075, 0), q + (.0075, .0075, .011), 'marsh', .0035)
    else: m.lathe([(.0376, .060), (.03745, .078)], 'cocoa', 40, c=(3, 3, 3)); m.lathe([(.0402, .0913), (.0415, .086)], 'cocoa', 12, c=(3.5, 3.5, 3.5), a0=3.6, a1=4.6)          # a ring, and where somebody drank
    return m
JOBS = dict(santa0=lambda: santa_own().done(), cookies0=lambda: cookies(0).done(), cookies1=lambda: cookies(1).done(), dig0=lambda: digits(0).done(), dig1=lambda: digits(1).done(), mug_full=lambda: mug2(1).done(), mug_empty=lambda: mug2(0).done(), mitt_red=lambda: mitt((.62, .030, .035), (.86, .83, .76), .18, 1, (.45, .020, .026)).done(), grip_red=lambda: mitt((.62, .030, .035), (.86, .83, .76), .85, 1, (.45, .020, .026)).done(), mitt_me=lambda: mitt((.34, .33, .33), None, .15, 1, (.16, .20, .11)).done(), grip_me=lambda: mitt((.34, .33, .33), None, .80, 1, (.16, .20, .11)).done(), box=lambda: gift()[0].done(), lid=lambda: gift()[1].done(), tag=lambda: tag().done(), vhs=lambda: vhs().done(), blanket=lambda: blanket().done(), folded=lambda: folded().done(), print0=lambda: prints(0).done(), print1=lambda: prints(1).done(), hour=lambda: hands_(.052, .0028).done(), minute=lambda: hands_(.080, .0019).done(), slippers=lambda: slippers().done(), sleeper=sleeper, standin=standin, **{f'walk{i}': (lambda i: lambda: coarse(f'walk{i}'))(i) for i in range(8)})
def job(n): import time; t = time.time(); d = JOBS[n](); os.makedirs('data/th', exist_ok=True); np.savez(f'data/th/{n}.npz', **{k: d[k] for k in ('v', 'n', 'u', 'c', 'i', 'm', 'f')}); return n, len(d['i']), round(time.time() - t, 1)
if __name__ == '__main__':
    import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS); from concurrent.futures import ProcessPoolExecutor
    N = sys.argv[1:] or list(JOBS)
    with ProcessPoolExecutor(5) as X_:
        for r in X_.map(job, N): print(*r, flush=True)
