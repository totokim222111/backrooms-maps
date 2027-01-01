"""parts.py: building parts in plain metres. Every sheet is told where its front looks (n), so light always sits on the right side."""
import numpy as np
from kit import *
ST = .5; DAY, COOL, WARM, NEON = np.array((.92, .98, 1.06)), np.array((.86, .97, 1.08)), np.array((1.14, .94, .68)), np.array((1.06, 1.0, .82))
W1 = (1, 1, 1)
class Q:
    """a piece of building: mesh, lamps (middle, half side, half side, light)"""
    def __init__(s, seed=0): s.M, s.L, s.g = Mesh(), [], np.random.default_rng(seed)
    def lamp(s, c, hu, hv, L): s.L.append((np.asarray(c, float), np.asarray(hu, float), np.asarray(hv, float), np.asarray(L, float)))
    def sheet(s, o, a, b, m, n, c=W1, st=ST, uv=None):
        """flat sheet o + a x + b y whose front looks along n"""
        o, a, b = (np.asarray(q, float) for q in (o, a, b))
        if np.cross(a, b) @ np.asarray(n, float) < 0:
            o, a, uv = o + a, -a, (uv[2], uv[1], uv[0], uv[3]) if uv is not None else None
        s.M.panel(o, a, b, m, c, st, uv)
    def plate(s, o, a, b, w, h, m, n, holes=(), c=W1, st=ST):
        """sheet with openings (x0, y0, x1, y1) in its own metres along the unit sides a and b"""
        o, a, b = (np.asarray(q, float) for q in (o, a, b)); xs = sorted({0., w, *[float(np.clip(q[k], 0, w)) for q in holes for k in (0, 2)]}); ys = sorted({0., h, *[float(np.clip(q[k], 0, h)) for q in holes for k in (1, 3)]})
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or any(q[0] < mx < q[2] and q[1] < my < q[3] for q in holes): continue
                s.sheet(o + a * x0 + b * y0, a * (x1 - x0), b * (y1 - y0), m, n, c, st, (x0, y0, x1, y1))
def ladder(M, P, dep=1.2):
    A = Mesh()
    for x in (-.25, .25): A.tube([(x, -.45, 0), (x, -.45, .60), (x, -.38, .80), (x, -.18, .88), (x, .02, .80), (x, .09, .60), (x, .09, -dep)], .021, 'chrome', 12); A.lathe([(.045, 0), (.045, .012), (.022, .02)], 'chrome', 16, (x, -.45, 0))
    for z in np.arange(-.30, -dep, -.28): A.bev((-.24, .04, z), (.24, .15, z + .03), 'chrome', .008)
    M.add(A, P)
def basin(q, x0, x1, y0, y1, d, side='sm', bot='mo', cs=W1, cb=W1, lanes=0, cop='xXyY', lad=(), lamps=0, col=(.75, .95, 1.), power=34., st=ST, trim='frame'):
    """a pool in the floor. lad: ('x', y) or ('X', y): ladders on the left or the right side"""
    M = q.M; w, l = x1 - x0, y1 - y0; q.sheet((x0, y0, -d), X * w, Y * l, bot, Z, cb, st)
    for o, a, n in (((x0, y0, -d), Y * l, X), ((x1, y0, -d), Y * l, -X), ((x0, y0, -d), X * w, Y), ((x0, y1, -d), X * w, -Y)): q.sheet(o, a, Z * d, side, n, cs, st)
    e0, e1 = (.28 if 'y' in cop else 0.), (.28 if 'Y' in cop else 0.)
    if 'x' in cop: M.bev((x0 - .28, y0 - e0, -.05), (x0 + .03, y1 + e1, .02), 'ta', .018)
    if 'X' in cop: M.bev((x1 - .03, y0 - e0, -.05), (x1 + .28, y1 + e1, .02), 'ta', .018)
    a0, a1 = x0 + (.03 if 'x' in cop else 0.), x1 - (.03 if 'X' in cop else 0.)
    if 'y' in cop: M.bev((a0, y0 - .28, -.05), (a1, y0 + .03, .02), 'ta', .018)
    if 'Y' in cop: M.bev((a0, y1 - .03, -.05), (a1, y1 + .28, .02), 'ta', .018)
    for a, b in (((x0, y0, -.22), (x0 + .012, y1, -.06)), ((x1 - .012, y0, -.22), (x1, y1, -.06)), ((x0 + .012, y0, -.22), (x1 - .012, y0 + .012, -.06)), ((x0 + .012, y1 - .012, -.22), (x1 - .012, y1, -.06))): M.box(a, b, trim, step=1.)
    for k in range(lanes): y = y0 + l * (k + .5) / lanes; M.box((x0 + .5, y - .12, -d), (x1 - .5, y + .12, -d + .004), 'frame', step=.8, drop='z-'); [M.box((x - .01, y - .42, -d), (x + .23, y + .42, -d + .005), 'frame', step=.8, drop='z-') for x in (x0 + .5, x1 - .73)]
    for s, y in lad: ladder(M, mat(aff(Y, -X, Z)[:3, :3], (x0, y, 0)) if s == 'x' else mat(aff(-Y, X, Z)[:3, :3], (x1, y, 0)), min(d - .1, 1.25))
    for k in range(lamps):
        for yy, n in ((y0 + .012, 1), (y1 - .012, -1)): x = x0 + w * (k + .5) / lamps; pot(q, (x, yy, -d * .55), Y * n, X, .13, np.array(col) * power)
def pot(q, c, n, u, r, L, seg=40):
    """round lamp in a wall: a ring and a glowing lens"""
    n, u = np.asarray(n, float), np.asarray(u, float); v = np.cross(n, u); c = np.asarray(c, float); q.M.lathe([(r * 1.28, 0), (r * 1.30, .02), (r * 1.02, .035), (r, .02)], 'chrome', seg, c, ax=(u, v, n)); q.M.lathe([(r, .02), (r * .6, .035), (0, .04)], 'ulamp', seg, c, c=np.clip(np.asarray(L) / 60., 0, 4), ax=(u, v, n)); k = r * .886; q.lamp(c + n * .06, u * k, v * k, L)
def tube_light(q, x, y, z, along, L, n=-Z, wid=.6, ln=1.2, frame=True):
    """a flat panel in the ceiling (or in a wall: n), wid x ln"""
    a = np.asarray(along, float); n = np.asarray(n, float); b = np.cross(n, a); c = np.array((x, y, z), float) + n * .012; q.sheet(c - a * ln / 2 - b * wid / 2, a * ln, b * wid, 'lens', n, np.clip(np.asarray(L) / 10., 0, 4), None, (0, 0, ln, wid)); q.lamp(c + n * .004, a * ln / 2, b * wid / 2, L)
    if frame:
        for s in (-1, 1): A = Mesh(); A.box((-ln / 2 - .03, -.02, 0), (ln / 2 + .03, .02, .03), 'white', drop='z-'); q.M.add(A, aff(a, b, n, c + b * s * (wid / 2 + .01) - n * .012)); A = Mesh(); A.box((-.02, -wid / 2, 0), (.02, wid / 2, .03), 'white', drop='z-'); q.M.add(A, aff(a, b, n, c + a * s * (ln / 2 + .01) - n * .012))
def plate_sign(q, i, o, a, b, w=.6):
    """small sign i on a surface: middle o, right a, up b"""
    o, a, b = (np.asarray(k, float) for k in (o, a, b)); n = np.cross(a, b); u0, v0 = .5 + (i % 2) * .25, 1 - (i // 2 + 1) / 8.; h = w / 2; q.M.panel(o - a * w / 2 - b * h / 2 + n * .0136, a * w, b * h, 'sign', W1, None, (u0, v0, u0 + .25, v0 + .125)); A = Mesh(); A.box((-w / 2, -h / 2, 0), (w / 2, h / 2, .013), 'white', drop='z-z+'); q.M.add(A, aff(a, b, n, o))
def globe(q, c, r, L, cord=None, up=Z, faces=5):
    """glowing ball; cord: length of the line it hangs on, against up"""
    c, up = np.asarray(c, float), np.asarray(up, float); u = unit(np.cross(up, Y)); v = np.cross(up, u); th = np.linspace(-np.pi / 2, np.pi / 2 * .92, 14); q.M.lathe(np.stack([np.cos(th) * r, np.sin(th) * r], 1), 'ulamp', 24, c, c=np.clip(np.asarray(L) / 60., 0, 4), ax=(u, v, up)); q.M.lathe([(.055, r * 1.25), (.055, r * .90), (.10, r * .82)][::-1], 'chrome', 16, c, ax=(u, v, up))
    if cord: q.M.tube([c + up * r * 1.2, c + up * cord], .008, 'rubber', 6, caps=False)
    globe_lamp(q, c, r, L, up)
def globe_lamp(q, c, r, L, up=Z):
    """light of a ball: one square below and four round it"""
    c, up = np.asarray(c, float), np.asarray(up, float); u = unit(np.cross(up, Y)); v = np.cross(up, u); L = np.asarray(L, float); k = r * .8; q.lamp(c - up * r * 1.03, u * k, -v * k, L * 1.5)
    for a, b in ((u, v), (v, -u), (-u, -v), (-v, u)): q.lamp(c + a * r * 1.03, b * k, up * k, L * .8)
def towel(M, hook, down, side, w=.46, l=.92, c=(.9, .9, .88), seed=0, off=(0, 0, 0)):
    """cloth on a hook, hanging along down, wide along side"""
    g = np.random.default_rng(seed); d, s = unit(np.asarray(down, float)), unit(np.asarray(side, float)); s = unit(s - d * (d @ s)); n = np.cross(s, d); nu, nv = 26, 24; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv)); ph = g.uniform(0, 6.28, 3); sp = .16 + .84 * np.clip(v * 2.2, 0, 1) ** .8
    x = u * w / 2 * sp; y = v * l * (1 + .05 * np.cos(u * 2.6 + ph[0])) - .10 * (1 - np.abs(u)) * (1 - v) ** 3; z = (.030 * np.sin(u * 7.5 + ph[1] + v) + .016 * np.sin(u * 13 + ph[2] - v * 2)) * (.35 + .65 * v) * (1.25 - .4 * v); P = np.asarray(hook, float) + np.asarray(off, float) + x[..., None] * s + y[..., None] * d + z[..., None] * n; k = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + nu + 1], 1), np.stack([k, k + nu + 1, k + nu], 1)]); a, b = np.gradient(P, axis=1), np.gradient(P, axis=0); N = unit(np.cross(a, b)); st_ = np.where((np.abs(v - .82) < .03) | (np.abs(v - .90) < .012), .45, 1.)[..., None] * np.array(c)
    for sg in (1, -1): M.raw((P + N * .004 * sg).reshape(-1, 3), (N * sg).reshape(-1, 3), np.stack([x, y], -1).reshape(-1, 2), I if sg > 0 else I[:, ::-1], 'cloth', st_.reshape(-1, 3))
def hook(M, p, n): n = np.asarray(n, float); u = np.cross(n, Z); M.lathe([(.034, 0), (.034, .008), (.014, .014), (.011, .05), (.020, .056), (.020, .066), (0, .070)], 'chrome', 16, p, ax=(u, np.cross(n, u), n))
def bench(M, o, a, ln, dep=.36, h=.44, c=(1.1, .86, .58)):
    """slatted bench: o left front foot on the floor, along a; its depth goes to the left of a"""
    a = np.asarray(a, float); b = np.cross(Z, a); A = Mesh(); [A.bev((0, k * (dep + .012) / 4, h - .035), (ln, k * (dep + .012) / 4 + dep / 4 - .012, h), 'wood', .008, c) for k in range(4)]
    for x in (.22, ln / 2, ln - .22): A.tube([(x, .03, 0), (x, .03, h - .06), (x, dep - .03, h - .06), (x, dep - .03, 0)], .016, 'white', 10); [A.lathe([(.03, 0), (.03, .012), (.016, .016)], 'white', 14, (x, y, 0)) for y in (.03, dep - .03)]
    M.add(A, aff(a, b, Z, o))
def vent(q, o, a, b, w, h):
    """grille on a wall: middle o"""
    o, a, b = (np.asarray(k, float) for k in (o, a, b)); n = np.cross(a, b); A = Mesh(); A.box((-w / 2, -h / 2, .001), (w / 2, h / 2, .004), 'rubber', drop='z-'); [A.box(lo, hi, 'white') for lo, hi in (((-w / 2 - .03, -h / 2 - .03, 0), (w / 2 + .03, -h / 2, .016)), ((-w / 2 - .03, h / 2, 0), (w / 2 + .03, h / 2 + .03, .016)), ((-w / 2 - .03, -h / 2, 0), (-w / 2, h / 2, .016)), ((w / 2, -h / 2, 0), (w / 2 + .03, h / 2, .016)))]
    for y in np.arange(-h / 2 + .02, h / 2 - .005, .032): B = Mesh(); B.box((-w / 2, -.012, -.0015), (w / 2, .012, .0015), 'white'); A.add(B, rot(38, 'x', (0, y, .012)))
    q.M.add(A, aff(a, b, n, o))
def rail(M, P, posts=(), r=.022, low=True, foot=0.):
    """handrail along the points P with a second line under it; posts: places along the way (points on the floor)"""
    P = np.asarray(P, float); M.tube(P, r, 'chrome', 12); M.tube(P - Z * .45, r * .7, 'chrome', 10) if low else None
    for p in posts: M.tube([(p[0], p[1], foot), (p[0], p[1], P[0, 2])], r * .85, 'chrome', 10, caps=False); M.lathe([(.05, 0), (.05, .012), (.02, .02)], 'chrome', 18, (p[0], p[1], foot))
def arcwall(q, o, a, up, w, h, m, n, holes, c=W1, seg=14, th=0., edge='frame'):
    """wall with round arches: holes (middle, half width, height of the spring line); th: depth of the reveal along -n"""
    o, a, up, n = (np.asarray(k, float) for k in (o, a, up, n)); xs = [0.]
    for cx, r, z in holes:
        q.sheet(o + a * xs[-1], a * (cx - r - xs[-1]), up * h, m, n, c, ST, (xs[-1], 0, cx - r, h)); t = np.linspace(np.pi, 0, seg + 1); px, pz = cx + r * np.cos(t), z + r * np.sin(t)
        for i in range(seg):
            p = [o + a * px[i] + up * pz[i], o + a * px[i + 1] + up * pz[i + 1], o + a * px[i + 1] + up * h, o + a * px[i] + up * h]; uv = [(px[i], pz[i]), (px[i + 1], pz[i + 1]), (px[i + 1], h), (px[i], h)]; f = np.cross(p[1] - p[0], p[2] - p[0]) @ n > 0; q.M.quad(p if f else [p[1], p[0], p[3], p[2]], m, c, uv if f else [uv[1], uv[0], uv[3], uv[2]])
            if th: r0, r1 = p[0], p[1]; k = -n * th; mid_ = (r0 + r1) / 2; q.sheet(r0, r1 - r0, k, edge, o + a * cx + up * z - mid_, W1, None)
        if th: [q.sheet(o + a * (cx + s * r), up * z, -n * th, edge, -a * s, W1, ST) for s in (-1, 1)]
        xs.append(cx + r)
    q.sheet(o + a * xs[-1], a * (w - xs[-1]), up * h, m, n, c, ST, (xs[-1], 0, w, h))
def column(q, x, y, z0, z1, r=.27, c=(.86, .98, 1.), m='sm', band=True, seg=32):
    q.M.lathe([(r * 1.32, z0), (r * 1.32, z0 + .22), (r, z0 + .30), (r, z1 - .30), (r * 1.32, z1 - .20), (r * 1.32, z1)], m, seg, (x, y, 0), c=c)
    if band: q.M.lathe([(r + .002, 1.18), (r + .007, 1.20), (r + .007, 1.32), (r + .002, 1.34)], 'frame', seg, (x, y, 0))
def spiral(M, c, z0, z1, r=.95, turns=1.2, a0=0., ccol=(.93, .93, .91)):
    n = int((z1 - z0) / .19); c = np.asarray(c, float); M.tube([c + Z * z0, c + Z * (z1 + .9)], .06, 'white', 16)
    for i in range(n): a = a0 + turns * 2 * np.pi * i / n; A = Mesh(); A.poly([(.05, -.05), (r, -.20), (r, .20), (.05, .05)], z0 + (z1 - z0) * (i + 1) / n - .04, z0 + (z1 - z0) * (i + 1) / n, 'white', 'white', ccol); M.add(A, mat(rot(np.degrees(a))[:3, :3], (c[0], c[1], 0))); M.tube([c + (np.cos(a) * r * .96, np.sin(a) * r * .96, z0 + (z1 - z0) * (i + 1) / n), c + (np.cos(a) * r * .96, np.sin(a) * r * .96, z0 + (z1 - z0) * (i + 1) / n + .9)], .010, 'chrome', 6, caps=False)
    t = np.linspace(0, 1, n * 2); a = a0 + turns * 2 * np.pi * t; M.tube(np.stack([c[0] + np.cos(a) * r * .96, c[1] + np.sin(a) * r * .96, z0 + (z1 - z0) * t + .19 + .9], 1), .022, 'chrome', 10)
def chute(M, C_, col=(.95, .70, .05), w=1.):
    """open slide along the points C_: a trough with a thickness"""
    C_ = np.asarray(C_, float); T_ = unit(np.gradient(C_, axis=0)); pr = np.array([(-.36, .28), (-.36, .05), (-.24, -.06), (0, -.10), (.24, -.06), (.36, .05), (.36, .28)]) * w; po = np.array([(-.385, .28), (-.385, .04), (-.252, -.083), (0, -.125), (.252, -.083), (.385, .04), (.385, .28)]) * w; sd = unit(np.cross(T_, Z)); up = np.cross(sd, T_); at_ = lambda p: np.array([C_[i] + sd[i] * e[0] + up[i] * e[1] for i in range(len(C_)) for e in p])
    for p_, fl in ((pr, False), (po, True)):
        P = at_(p_); k = (np.arange(len(C_) - 1)[:, None] * 7 + np.arange(6)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 8], 1), np.stack([k, k + 8, k + 7], 1)]); g_ = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); Nn = np.zeros_like(P); [np.add.at(Nn, I[:, j], g_) for j in range(3)]; I = I[:, ::-1] if fl else I; M.raw(P, unit(Nn) * (-1 if fl else 1), P[:, :2], I, 'gloss', col)
    A_, B_ = at_(pr).reshape(-1, 7, 3), at_(po).reshape(-1, 7, 3)
    for j, s in ((0, -1), (6, 1)): P = np.stack([A_[:, j], B_[:, j]], 1).reshape(-1, 3); k = np.arange(len(C_) - 1) * 2; I = np.concatenate([np.stack([k, k + 2, k + 3], 1), np.stack([k, k + 3, k + 1], 1)]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]) @ up[0] < 0; M.raw(P, np.repeat(up, 2, 0), P[:, :2], I[:, ::-1] if f else I, 'gloss', col)
def pipe(M, C_, r=.55, col=(.10, .45, .75), n=20, rings=1.6):
    """closed slide: a pipe with a wall, flanges every so many metres"""
    C_ = np.asarray(C_, float); M.tube(C_, r, 'gloss', n, col, caps=False); A = Mesh(); A.tube(C_, r * .95, 'gloss', n, np.array(col) * .8, caps=False); A.n = [-k for k in A.n]; A.i = [k[:, ::-1] for k in A.i]; M.add(A); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]; T = unit(np.gradient(C_, axis=0))
    for s in np.arange(0, L[-1] + .01, rings): i = min(int(np.searchsorted(L, s)), len(C_) - 1); t = T[i]; u = unit(np.cross(t, Z if abs(t[2]) < .9 else X)); M.lathe([(r * .94, -.05), (r * 1.10, -.05), (r * 1.10, .05), (r * .94, .05)], 'gloss', n, C_[i], np.array(col) * .9, ax=(u, np.cross(t, u), t))
def sphere(M, c, r, m='gloss', col=W1, n=24): th = np.linspace(-np.pi / 2, np.pi / 2, max(8, n * 2 // 3)); M.lathe(np.stack([np.cos(th) * r, np.sin(th) * r], 1), m, n, c, col)
def steps(q, o, a, n, w, run, rise, m='sm', c=W1, edge=True):
    """stairs that go down along a: top edge o, width to the left of a"""
    a = np.asarray(a, float); b = np.cross(Z, a); o = np.asarray(o, float)
    for i in range(n):
        p = o + a * run * i - Z * rise * (i + 1); q.sheet(p, b * w, Z * rise, m, a, c, ST); q.sheet(p, a * run, b * w, m, Z, c, ST)
        if edge: A = Mesh(); A.box((0, 0, -.03), (.035, w, .004), 'frame', step=.6, drop='x-'); q.M.add(A, aff(a, b, Z, p + Z * rise - a * .0))
