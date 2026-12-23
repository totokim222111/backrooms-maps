"""figures.py [names]: shop-window figures sculpted as distance fields. metres, standing on z = 0, facing -y -> assets/m_<name>.npz"""
import sys, os, numpy as np; from skimage.measure import marching_cubes; from kit import *; from mats import NAMES
F = np.float32; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); A3 = lambda *a: np.array(a, F)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def cap(p, a, b, ra, rb, full=False):
    a, b = A3(*a), A3(*b); ba = b - a; h = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); q = p - a - h[..., None] * ba; d = np.sqrt((q * q).sum(-1)) - (ra + (rb - ra) * h); return (d, h, q) if full else d
def ell(p, c, r): q = p - A3(*c); r = A3(*r); k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(-1)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def rbox(p, c, b, r, ax=None): q = p - A3(*c); q = q if ax is None else q @ np.stack(ax, 1).astype(F); q = np.abs(q) - A3(*b) + r; return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
def poly2(x, z, pts):
    """signed distance to a flat outline, negative inside"""
    P = np.array(pts, F); d = np.full(x.shape, 9., F); s = np.ones(x.shape, F)
    for i in range(len(P)): a, b = P[i], P[i - 1]; e = b - a; wx, wz = x - a[0], z - a[1]; t = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(wx - e[0] * t, wz - e[1] * t)); c1, c2, c3 = z >= a[1], z < b[1], e[0] * wz > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * d
def elbow(S, H, L1, L2, hint): S, H, hint = map(lambda q: np.array(q, float), (S, H, hint)); d = H - S; L = min(np.linalg.norm(d), (L1 + L2) * .999); d = unit(d); a = (L1 ** 2 - L2 ** 2 + L * L) / (2 * L); h = np.sqrt(max(L1 ** 2 - a * a, 0)); n = hint - S; n = unit(n - d * (n @ d)); return S + d * a + n * h, S + d * L
# ---- a pose: feet, hands, hints
POSE = dict(
    red=dict(coat='duffle', col=(.62, .035, .04), leg=(.035, .04, .07), feet=((-.105, .02, 12), (.115, -.05, -16)), hands=((-.265, -.03, .885), (.262, -.10, .915)), hint=((-.40, .10, 1.15), (.42, .12, 1.18)), turn=9, bag=(-1, (.70, .52, .30))),
    dress=dict(coat='belted', col=(.72, .47, .22), leg=None, feet=((-.075, -.02, 6), (.085, .03, -14)), hands=((-.262, -.11, .93), (.205, -.035, 1.055)), hint=((-.42, .10, 1.15), (.47, .10, 1.13)), turn=-14, bag=None, slim=.90),
    suit=dict(coat='suit', col=(.12, .15, .25), leg=(.12, .15, .25), pants='twill', feet=((-.115, .03, 10), (.115, -.03, -10)), hands=((-.085, -.225, 1.13), (.268, -.06, .905)), hint=((-.42, .02, 1.12), (.42, .12, 1.18)), turn=16, bag=None, k=1.035),
    cam=dict(coat='parka', col=(.16, .20, .11), leg=(.03, .032, .036), feet=((-.115, .02, 9), (.115, -.02, -9)), hands=((-.072, -.200, 1.615), (.060, -.235, 1.590)), hint=((-.34, -.16, 1.18), (.34, -.18, 1.20)), turn=0, bag=None, hood=True))
for i_ in range(8):                                                                                       # eight moments of a walk, seen from behind on the tape
    a_ = 2 * np.pi * i_ / 8; f_ = lambda b: (-.23 * np.cos(b), .075 * max(0., np.sin(b)) ); (y0_, l0_), (y1_, l1_) = f_(a_), f_(a_ + np.pi)
    POSE[f'walk{i_}'] = dict(coat='parka', col=(.16, .20, .11), leg=(.05, .055, .075), feet=((-.095, y0_, 6, l0_), (.095, y1_, -6, l1_)), hands=((-.285, -.03 + .55 * y1_ * -1 * -1, .90), (.285, -.03 + .55 * y0_, .90)), hint=((-.42, .14, 1.15), (.42, .14, 1.15)), turn=0, bag=None, hood=True, nocam=True)
SH = .176; ZS = 1.390
def arm(q, sd):
    S = np.array([sd * SH, .004, ZS]); i = 0 if sd < 0 else 1; return S, *elbow(S, q['hands'][i], .285, .262, q['hint'][i])
def soft(z, X_, Y_):
    """profile through the points without kinks"""
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    t = np.linspace(-.1, 2.2, 1150); y = gaussian_filter1d(PchipInterpolator(X_, Y_)(np.clip(t, X_[0], X_[-1])), 14); return np.interp(z, t, y).astype(F)
def coat(p, q):
    k = q['coat']; x, y, z = p[..., 0], p[..., 1], p[..., 2]; hem = dict(duffle=.60, belted=.52, suit=.80, parka=.62)[k]; sl = q.get('slim', 1.)
    zz = dict(duffle=[.50, .60, .80, 1.00, 1.15, 1.30, 1.40, 1.46, 1.52], belted=[.45, .52, .80, 1.00, 1.06, 1.27, 1.40, 1.46, 1.52], suit=[.70, .80, .92, 1.02, 1.10, 1.28, 1.40, 1.46, 1.52], parka=[.50, .62, .80, 1.00, 1.15, 1.30, 1.40, 1.46, 1.52])[k]
    rx = dict(duffle=[.262, .255, .236, .218, .212, .212, .192, .146, .075], belted=[.330, .318, .250, .178, .160, .195, .186, .144, .070], suit=[.216, .212, .200, .182, .178, .205, .192, .146, .07], parka=[.262, .262, .252, .236, .230, .228, .200, .140, .085])[k]
    ry = dict(duffle=[.200, .196, .178, .160, .152, .150, .122, .098, .072], belted=[.265, .255, .200, .136, .118, .148, .120, .096, .068], suit=[.158, .154, .146, .128, .122, .142, .122, .096, .07], parka=[.205, .205, .195, .180, .172, .168, .135, .105, .085])[k]
    a, b = soft(z, zz, rx) * sl, soft(z, zz, ry) * sl; cy = np.interp(z, [.6, 1.0, 1.25, 1.45], [0, .004, -.010, .012]).astype(F); yy = y - cy; e = np.sqrt((x / a) ** 2 + (yy / b) ** 2); d = (e - 1) * np.minimum(a, b) * .93; th = np.arctan2(x / a, -yy / b); near = np.clip(1 - np.abs(d) / .05, 0, 1)
    fr = (yy < 0); lo = 1 - sm(hem, 1.05, z); w = th + .16 * np.sin(6.5 * z + 1.3) ; amp = dict(duffle=.0075, belted=.021, suit=.003, parka=.007)[k]
    d = d - near * amp * lo ** 1.2 * (np.sin(7 * w + .6) + .55 * np.sin(12 * w + 2.1 + 3 * z)) - near * .0016 * np.sin(38 * z + 3 * np.sin(2 * th) + 1.7 * th) * np.exp(-((z - 1.07) / .13) ** 2)
    x0 = dict(duffle=.034, belted=.05, suit=.022, parka=.038)[k]
    if k != 'suit': d = d - near * fr * .0045 * sm(-x0 - .004, -x0 + .004, x) * sm(x0 + .004, x0 - .004, x) * sm(1.47, 1.44, z)
    else: d = d + near * fr * .008 * np.exp(-((x - .012 - .25 * np.maximum(1.0 - z, 0) ** 1.5) / .005) ** 2) * (z < 1.12)
    if k in ('duffle', 'parka'):
        for s in (-1, 1): r = poly2(np.abs(x) * np.sign(x) * s, z, [(.055, .74), (.185, .74), (.185, .90), (.055, .90)]); d = d - near * fr * .006 * sm(.003, -.003, r); r = poly2(x * s, z, [(.048, .885), (.192, .885), (.192, .945), (.048, .945)]); d = d - near * fr * .006 * sm(.003, -.003, r)
        d = d - near * .005 * sm(1.300, 1.306, z + .05 * np.abs(x)) * (z < 1.46)                                                       # the yoke
    if k == 'parka': d = d - near * .010 * np.exp(-((z - 1.045) / .014) ** 2) + near * .006 * np.exp(-((z - 1.02) / .012) ** 2)
    if k == 'belted': d = d - near * .012 * sm(1.018, 1.024, z) * sm(1.078, 1.072, z)
    if k in ('suit', 'belted'):
        for s in (-1, 1): d = d - near * fr * .009 * sm(.0025, -.0025, poly2(x * s, z, [(.004, 1.13), (.078, 1.345), (.050, 1.362), (.086, 1.385), (.066, 1.47), (.030, 1.47), (.020, 1.33)])) ; r = poly2(x * s, z, [(.065, .895), (.170, .905), (.170, .950), (.065, .940)]); d = d - near * fr * .005 * sm(.0025, -.0025, r)
        d = d + .075 * fr * sm(0, .03, -poly2(np.abs(x), z, [(-.02, 1.13), (.004, 1.13), (.056, 1.40), (.056, 1.50), (-.02, 1.50)])) * near
    bust = dict(duffle=.4, belted=1., suit=.7, parka=.3)[k]; ax_ = np.abs(x)
    d = smin(d, ell(np.stack([ax_, y, z], -1), (.078 * sl, -.070, 1.255), (.085, .068 + .022 * bust, .105)), .07); d = smin(d, ell(np.stack([ax_, y, z], -1), (.085 * sl, .060, 1.31), (.085, .080, .13)), .07)
    d = smax(np.maximum(d, hem - z), z - 1.515, .015)
    for sd in (-1, 1):
        S, E, H = arm(q, sd); W = E + (H - E) * .86; r0, r1, r2 = (.074, .060, .050) if k != 'suit' else (.068, .053, .044); r0, r1, r2 = r0 * sl, r1 * sl, r2 * sl; d1, h1, q1 = cap(p, S, E, r0, r1, True); d2, h2, q2 = cap(p, E, W, r1, r2, True); g = 1 - sm(.0, .05, np.minimum(np.abs(d1), np.abs(d2))); d1 = d1 - g * .0045 * np.sin(h1 * 26 + q1[..., 1] * 55) * np.exp(-((h1 - 1) / .30) ** 2); d2 = d2 - g * .0045 * np.sin(h2 * 30 + q2[..., 1] * 50 + 1.) * (np.exp(-(h2 / .26) ** 2) + .55 * np.exp(-((h2 - 1) / .22) ** 2)); u = smin(d1, d2, .02); ed = unit(H - E); cut = (p - A3(*W)) @ A3(*ed); u = np.maximum(u, cut - .012)
        c = W - ed * .055; u = smin(u, np.maximum(cap(p, c, W, r2 + .007, r2 + .006), np.maximum(cut - .012, -cut - .055)), .004); d = smin(d, u, .040)
    if k in ('duffle', 'parka') and not q.get('hood'):
        for (c, r, tx, tz) in (((0, .012), .088, 1.500, .030),): g = np.hypot(x / 1.04, y - c[1]) - r; d = smin(d, np.hypot(g, (z - tx - .30 * (y - c[1])) * .85) - tz, .018)
        bag = ell(p, (0, .118, 1.455), (.128, .070, .115)); hole = ell(p, (0, .085, 1.545), (.085, .055, .085)); d = smin(d, smax(bag, -hole, .02), .03)
    elif not q.get('hood'): g = np.hypot(x / 1.02, y - .018) - .073; r = np.hypot(g, (z - 1.492 - .35 * (y - .018)) * .55) - .017; d = smin(d, np.maximum(r, -(y + .030 + .4 * np.abs(x))), .012)
    if q.get('hood'):
        o = ell(p, (0, .030, 1.690), (.128, .142, .158)); i = ell(p, (0, .022, 1.685), (.112, .128, .142)); o = o - .004 * np.sin(30 * z + 5 * x) * np.clip(1 - np.abs(o) / .04, 0, 1); front = ell(p, (0, -.150, 1.668), (.098, .110, .128)); shell = smax(smax(o, -i, .006), -front, .010); neck = np.hypot(np.hypot(x / 1.08, y - .012) - .092, (z - 1.515 - .2 * y) * .8) - .032; d = smin(smin(d, neck, .03), shell, .030)
    return d
def trouser(p, q):
    d = np.full(p.shape[:-1], 9., F)
    for i, sd in enumerate((-1, 1)):
        fx, fy, a, lf = (*q['feet'][i], 0)[:4]; K = (sd * .092 + (fx - sd * .1) * .4, fy * .5 - .022 - lf * .9, .485 + lf * .25); d1 = cap(p, (sd * .078, .0, .90), K, .092, .070); d2, h, v = cap(p, K, (fx, fy + .012, .085 + lf), .070, .062, True); g = np.clip(1 - np.abs(d2) / .04, 0, 1); d2 = d2 - g * .006 * np.sin(h * 34 + v[..., 1] * 40) * (np.exp(-((h - 1) / .16) ** 2) + .5 * np.exp(-(h / .12) ** 2)) + g * .003 * np.exp(-(v[..., 0] / .006) ** 2) * 0; d = np.minimum(d, np.maximum(smin(d1, d2, .03), .058 + lf - p[..., 2]))
    return d
def legs(p, q):
    d = np.full(p.shape[:-1], 9., F)
    for i, sd in enumerate((-1, 1)): fx, fy, a = q['feet'][i]; K = (sd * .082 + (fx - sd * .08) * .4, fy * .5 - .018, .50); d = np.minimum(d, smin(cap(p, (sd * .078, .0, .90), K, .080, .052), smin(cap(p, K, (fx, fy + .022, .30), .049, .054), cap(p, (fx, fy + .018, .30), (fx, fy + .016, .09), .050, .032), .03), .03))
    return d
def shoe(p, q, sole=False):
    d = np.full(p.shape[:-1], 9., F); hl = q['coat'] == 'belted'
    for i, sd in enumerate((-1, 1)):
        fx, fy, a, lf = (*q['feet'][i], 0)[:4]; c, s = np.cos(np.radians(a * -1.)), np.sin(np.radians(a * -1.)); o = p - A3(fx, fy, lf); u = np.stack([c * o[..., 0] + s * o[..., 1], -s * o[..., 0] + c * o[..., 1], o[..., 2]], -1); w = 1 - .10 * sm(-.02, .10, u[..., 1])
        if sole: b = np.hypot(u[..., 0] / (.047 * w), (u[..., 1] + .052) / .148); e = np.maximum((b - 1) * .044, np.abs(u[..., 2] - .012) - .012); d = np.minimum(d, e); continue
        t = smin(ell(u, (0, -.105, .040), (.044, .088, .040)), ell(u, (0, .010, .058), (.038, .078, .060)), .035); t = smin(t, cap(u, (0, .022, .07), (0, .022, .125 if not hl else .30), .047, .050 if not hl else .056), .025); t = np.maximum(t, .020 - u[..., 2]); d = np.minimum(d, t)
    return d
def head(p, q):
    y = p[..., 1]; d = smin(ell(p, (0, .014, 1.690), (.075, .094, .097)), ell(p, (0, -.022, 1.622), (.053, .062, .064)), .055); m = p * A3(1, 1, 1); m = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); d = smin(d, ell(m, (.026, -.064, 1.707), (.034, .015, .011)), .034); d = smax(d, -ell(m, (.032, -.098, 1.686), (.021, .019, .012)), .016); d = smin(d, cap(p, (0, -.078, 1.695), (0, -.094, 1.655), .006, .0105), .016); d = smin(d, ell(p, (0, -.079, 1.626), (.021, .009, .0065)), .010); d = smin(d, ell(m, (.077, .016, 1.668), (.008, .019, .030)), .010); return smin(d, cap(p, (0, .024, 1.44), (0, .014, 1.62), .054, .048), .030)
def hand(p, q, sd):
    S, E, H = arm(q, sd); f = unit(H - E); W = E + (H - E) * .86; side = unit(np.cross(f, (0, 1., .0) if abs(f[1]) < .8 else (0, 0, 1.))); k = q['coat']
    if k == 'parka': side = unit(np.cross(f, (0, 0, 1.))) * sd
    n = np.cross(side, f); C = W + f * .070; d = cap(p, W - f * .03, W + f * .035, .026, .024); d = smin(d, rbox(p, C, (.040, .046, .0145), .013, (side, f, n)), .018); curl = .50 if k != 'parka' else 1.05; r_ = -1 if k == 'parka' else 1
    for j in range(4):
        b = C + f * .036 + side * (-.029 + .0195 * j); L = (.040, .046, .043, .034)[j]; a1, a2 = curl * (.35 + .06 * j), curl * (1.05 + .1 * j); v1 = f * np.cos(a1) - n * np.sin(a1) * r_; v2 = f * np.cos(a2) - n * np.sin(a2) * r_; m = b + v1 * L; d = smin(d, smin(cap(p, b, m, .0095, .0086), cap(p, m, m + v2 * L * .85, .0086, .0070), .006), .010)
    t = sd * (1 if k != 'parka' else -1); b = C - f * .030 + side * .036 * t; m = b + unit(f * .7 + side * .55 * t - n * .5 * r_) * .040; return smin(d, smin(cap(p, b, m, .012, .0095), cap(p, m, m + unit(f * .95 - n * .35 * r_) * .030, .0095, .0075), .008), .014)
RES = 1.
def field(fn, lo, hi, h):
    h = h * RES
    ax = [np.arange(a, b + h, h, dtype=F) for a, b in zip(lo, hi)]; out = np.empty([len(a) for a in ax], F); n = 40
    for i in range(0, len(ax[0]), n): out[i:i + n] = fn(np.stack(np.meshgrid(ax[0][i:i + n], ax[1], ax[2], indexing='ij'), -1))
    v, f, nr, _ = marching_cubes(out, 0., spacing=(h,) * 3, gradient_direction='ascent'); v = v + np.array(lo); a = v[f]; vol = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum()
    if vol < 0: f = f[:, ::-1]
    e = h * .5; g = np.stack([fn((v + d).astype(F)) - fn((v - d).astype(F)) for d in np.eye(3) * e], -1); return v, f, unit(g)
def put(m, v, f, n, mt, c, s=1.):
    """box mapping: every triangle takes the plane it faces most"""
    k = np.abs(n[f].sum(1)).argmax(1)
    for a in range(3):
        t = f[k == a]
        if len(t): u, i = np.unique(t, return_inverse=True); q = v[u]; m.raw(q, n[u], np.stack([q[:, 1 if a == 0 else 0], q[:, 1 if a == 2 else 2]], 1) * s, i.reshape(-1, 3), mt, c[u] if np.ndim(c) > 1 else c)
def make(name):
    q = POSE[name]; m = Mesh(); k = q['coat']; skin = [lambda p: head(p, q)]; hem = dict(duffle=.60, belted=.52, suit=.80, parka=.62)[k]
    parts = [(lambda p: coat(p, q), (-.50, -.40, hem - .02), (.50, .30, 1.87 if q.get('hood') else 1.60), .0056, 'wool' if k in ('duffle', 'belted') else 'twill', q['col']), (lambda p: head(p, q), (-.10, -.12, 1.42), (.10, .13, 1.80), .0036, 'skin', (1, 1, 1)), (lambda p: shoe(p, q), (-.23, -.62, 0), (.23, .52, .33 if k != 'belted' else .36), .0045, 'leather', (.10, .07, .06) if k != 'duffle' else (.20, .10, .06)), (lambda p: shoe(p, q, True), (-.23, -.62, -.012), (.23, .52, .20), .0045, 'dark', (1, 1, 1))]
    parts.append((lambda p: trouser(p, q), (-.24, -.40, .04), (.24, .42, min(hem + .10, .95)), .0055, q.get('pants', 'denim'), q['leg']) if q['leg'] else (lambda p: legs(p, q), (-.20, -.13, .06), (.20, .13, .70), .0045, 'skin', (1, 1, 1)))
    for sd in (-1, 1): S, E, H = arm(q, sd); W = E + (H - E) * .86; parts.append(((lambda sd: lambda p: hand(p, q, sd))(sd), W - .15, W + .19, .0032, 'skin', (1, 1, 1)))
    every = lambda p: np.min([f(p) for f, *_ in parts], 0)
    for fn, lo, hi, h, mt, c in parts:
        v, f, n = field(fn, lo, hi, h); ao = np.ones(len(v))
        for r, w in ((.018, .30), (.05, .30), (.11, .25), (.20, .15)):
            for i in range(0, len(v), 400000): ao[i:i + 400000] -= w * np.clip(1 - every((v[i:i + 400000] + n[i:i + 400000] * r).astype(F)) / r, 0, 1)
        put(m, v, f, n, mt, np.clip(ao, .12, 1)[:, None] ** 1.1 * np.array(c)[None])
    if k == 'duffle':
        for z in (1.36, 1.22, 1.08, .955):
            y = surf(q, .0, z) - .010; m.tube([(-.030, y - .004, z), (-.012, y - .009, z), (.012, y - .009, z), (.030, y - .004, z)], [.0055, .0085, .0085, .0055], 'plastic', 10, c=(.30, .15, .07))
            for s in (-1, 1): xs = np.linspace(.018, .078, 7); [m.tube([(s * x_, surf(q, s * x_, z + dz) - .004, z + dz * min(1, (x_ - .010) / .02)) for x_ in xs], .0030, 'leather', 6, c=(.22, .12, .07)) for dz in (-.007, .007)]; x_ = s * .080; m.bev((x_ - .014, surf(q, x_, z) - .008, z - .014), (x_ + .014, surf(q, x_, z) + .01, z + .014), 'leather', .004, (.25, .13, .08))
    if k == 'suit':
        for z in (1.105, 1.0): y = surf(q, .022, z); m.lathe([(.0095, .0), (.0095, .003), (.006, .0035), (1e-4, .0032)], 'plastic', 14, (.024, y - .001, z), ax=(X, Z, -Y), c=(.05, .05, .07))
        shirt(m, (1., 1., 1.)); tie = [(1.452, .013, -.078), (1.40, .016, -.099), (1.30, .024, -.121), (1.20, .031, -.121), (1.13, .033, -.117)]; [m.raw([(-w0, y0, z0), (0, y0 - .006, z0), (w0, y0, z0), (-w1, y1, z1), (0, y1 - .006, z1), (w1, y1, z1)], [unit((-.3, -1, .1)), (0, -1, .1), unit((.3, -1, .1))] * 2, [(-w0, z0), (0, z0), (w0, z0), (-w1, z1), (0, z1), (w1, z1)], [(0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2)], 'denim', (.42, .05, .06)) for (z0, w0, y0), (z1, w1, y1) in zip(tie[:-1], tie[1:])]; m.bev((-.017, -.094, 1.434), (.017, -.066, 1.470), 'denim', .009, (.42, .05, .06)); globe_ = np.linspace(0, 2 * np.pi, 28)[:-1]; m.tube(np.c_[.056 * np.cos(globe_), .018 + .056 * np.sin(globe_), 1.478 + .012 * np.sin(globe_)], .010, 'white', 8, closed=True)
    if k == 'belted':
        shirt(m, (.95, .90, .80), .9)
        for z, s in ((1.19, 1), (1.19, -1), (.955, 1), (.955, -1), (.86, 1), (.86, -1)): x_ = .040 * s; y = surf(q, x_, z); m.lathe([(.012, .0), (.012, .004), (.008, .005), (1e-4, .0045)], 'plastic', 16, (x_, y - .001, z), ax=(X, Z, -Y), c=(.20, .10, .05))
        y = surf(q, .0, 1.048); fr = [(-.028, y - .008, 1.018), (.028, y - .008, 1.018), (.028, y - .008, 1.078), (-.028, y - .008, 1.078)]; m.tube(fr, .0045, 'plastic', 8, c=(.20, .10, .05), closed=True)
    if k == 'parka':
        g = np.random.default_rng(2); a = np.linspace(0, 2 * np.pi, 150)[:-1]; R = np.c_[.098 * np.sin(a), -.070 + .012 * np.cos(2 * a), 1.672 + .128 * np.cos(a)]          # fur along the hood
        for i in range(len(a)):
            for j in range(9): o = np.array([np.sin(a[i]), 0, np.cos(a[i])]); v = unit(o * g.uniform(.4, 1.1) + g.normal(0, .35, 3) + (0, -.75, 0)); b = R[i] + g.normal(0, .004, 3); L = g.uniform(.020, .036); m.tube([b, b + v * L * .6, b + v * L + (0, 0, -.006)], [.0022, .0016, .0004], 'wool', 4, c=tuple(np.array([.42, .33, .22]) * g.uniform(.6, 1.3)), caps=False)
        if not q.get('nocam'): camcorder(m)
    if q['bag']:
        sd, c = q['bag']; S, E, H = arm(q, sd); W = E + (H - E); x0, y0, z0 = H[0] - .010, H[1] + .0, H[2] - .085; w, d, h = .062, .150, .34; zt = z0 - .11; o = Mesh()
        P = [(-w, -d), (w, -d), (w, d), (-w, d)]
        for i in range(4): a_, b_ = np.array([*P[i], 0.]), np.array([*P[(i + 1) % 4], 0.]); o.panel(a_, b_ - a_, Z * h, 'paper', c)
        o.panel((-w, -d, .002), X * 2 * w, Y * 2 * d, 'paper', c)
        for s in (-1, 1): t = np.linspace(0, np.pi, 15); o.tube(np.c_[s * w * (1 - .92 * np.sin(t)), -.07 * np.cos(t), h - .03 + (z0 + .015 - zt + .03) * np.sin(t) ** .8], .0032, 'wool', 6, c=(.35, .20, .10))
        m.add(o, mat(p=(x0, y0, zt - h)))
    d = m.done(); a = np.radians(q['turn']); s = q.get('k', 1.) * (q.get('slim', 1.) ** .35); w = sm(1.50, 1.60, d['v'][:, 2]) * a * 1. if name != 'cam' else 0 * d['v'][:, 2]
    for key in ('v', 'n'): c, s_ = np.cos(w), np.sin(w); V = d[key]; V[:, 0], V[:, 1] = c * V[:, 0] - s_ * V[:, 1], s_ * V[:, 0] + c * V[:, 1]
    d['v'] = (d['v'] * s).astype('f4'); return d
def shirt(m, c, sl=1.):
    x = np.linspace(-.075, .075, 9); z = np.linspace(1.10, 1.485, 9); X_, Z_ = np.meshgrid(x, z); Y_ = np.interp(Z_, [1.10, 1.20, 1.30, 1.40, 1.485], [-.103, -.111, -.111, -.090, -.066]) * sl + 1.6 * X_ ** 2; P = np.stack([X_, Y_, Z_], -1); n = unit(np.stack([3.2 * X_, -np.ones_like(X_), -np.gradient(Y_, axis=0) / np.gradient(Z_, axis=0) * -1], -1)); k = (np.arange(8)[:, None] * 9 + np.arange(8)).ravel(); m.raw(P, n.reshape(-1, 3), P.reshape(-1, 3)[:, [0, 2]], np.concatenate([np.stack([k, k + 1, k + 10], 1), np.stack([k, k + 10, k + 9], 1)]), 'white', c)
def surf(q, x, z):
    """y of the front of the coat"""
    y = np.arange(-.40, .05, .001, dtype=F); d = coat(np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1), q); i = np.argmax(d < 0); return float(y[i])
def camcorder(m):
    c = np.array([-.006, -.225, 1.655]); o = Mesh(); D = (.09, .085, .09)
    o.bev((-.038, -.100, -.052), (.038, .095, .050), 'plastic', .012, D); o.bev((-.046, -.06, -.040), (-.036, .08, .036), 'dark', .006); o.lathe([(.040, 0), (.041, .012), (.036, .016), (.036, .046), (.041, .050), (.041, .062), (.034, .064), (.031, .046)], 'plastic', 36, (.0, -.098, .0), ax=(X, Z, -Y), c=D); o.lathe([(.0315, .046), (.022, .052), (1e-4, .054)], 'gloss', 30, (.0, -.098, .0), ax=(X, Z, -Y), c=(.012, .014, .030))
    o.bev((-.016, -.03, .050), (.020, .13, .084), 'plastic', .008, D); o.lathe([(.017, 0), (.020, .010), (.021, .022), (.014, .022)], 'rubber', 20, (.002, .13, .067), ax=(X, -Z, Y)); o.tube([(.0, -.11, .066), (.0, -.03, .066)], .009, 'dark', 12); o.bev((-.030, -.0995, .020), (-.014, -.098 + -.004, .032), 'dark', .001); o.bev((.0385, -.05, -.03), (.0405, .05, .02), 'steel', .0008); o.panel((.0385 + .003, -.02, -.012), Y * .05, Z * .018, 'paper', (.9, .9, .9)); m.add(o, mat(p=c))
CAMREC = (-.006 - .022, -.225 - .104, 1.655 + .026)
if __name__ == '__main__':
    import time
    for n in sys.argv[1:] or POSE: t = time.time(); d = make(n); np.savez(f'assets/m_{n}.npz', **{**d, 'm': np.array([NAMES[i] for i in d['m']])}); print(n, len(d['i']), 'faces', np.ptp(d['v'], axis=0).round(2), round(time.time() - t, 1), 's', flush=True)
