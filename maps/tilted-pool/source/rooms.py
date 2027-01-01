"""rooms.py: build(r) -> mesh of room r in world metres, lamps [(middle, half side, half side, light rgb)]. Everything is drawn in the frame of the room and turned at the end; what hangs or falls is upright in the world."""
import numpy as np
from kit import *; import dim; from dim import *
ST = .5
class Room:
    def __init__(s, r): s.r, s.M, s.L = r, Mesh(), []; s.xu, s.xd, s.l, s.h, s.th = XU[r], XD[r], LEN[r], H[r], TH[r]; s.Ri = np.linalg.inv(W(r)[:3, :3]); s.g = np.random.default_rng(100 + r)
    def lamp(s, c, hu, hv, L): s.L.append((np.asarray(c, float), np.asarray(hu, float), np.asarray(hv, float), np.asarray(L, float)))
    def plate(s, o, a, b, w, h, m, holes=(), c=(1, 1, 1), st=ST):
        """flat sheet with openings (x0, y0, x1, y1) in its own metres; normal a x b"""
        o, a, b = (np.asarray(q, float) for q in (o, a, b)); xs = sorted({0., w, *[np.clip(q[k], 0, w) for q in holes for k in (0, 2)]}); ys = sorted({0., h, *[np.clip(q[k], 0, h) for q in holes for k in (1, 3)]})
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or any(q[0] < mx < q[2] and q[1] < my < q[3] for q in holes): continue
                s.M.panel(o + a * x0 + b * y0, a * (x1 - x0), b * (y1 - y0), m, c, st, (x0, y0, x1, y1))
    def upright(s, P, o): """place of the room -> frame whose z is up in the world"""; return mat(s.Ri, o) if P is None else P
def basin(q, x0, x1, y0, y1, d, side='sm', bot='mo', cs=(1, 1, 1), cb=(1, 1, 1), lanes=0, cop=True, lad=True, lamps=0, col=(.75, .95, 1.)):
    M = q.M; w, l = x1 - x0, y1 - y0
    M.panel((x0, y0, -d), X * w, Y * l, bot, cb, ST); M.panel((x0, y1, -d), -Y * l, Z * d, side, cs, ST); M.panel((x1, y0, -d), Y * l, Z * d, side, cs, ST); M.panel((x0, y0, -d), X * w, Z * d, side, cs, ST) if False else None
    M.panel((x1, y0, -d), -X * w, Z * d, side, cs, ST); M.panel((x0, y1, -d), X * w, Z * d, side, cs, ST)
    if cop:
        for a, b in (((x0 - .28, y0 - .28, -.05), (x0 + .03, y1 + .28, .02)), ((x1 - .03, y0 - .28, -.05), (x1 + .28, y1 + .28, .02)), ((x0 + .03, y0 - .28, -.05), (x1 - .03, y0 + .03, .02)), ((x0 + .03, y1 - .03, -.05), (x1 - .03, y1 + .28, .02))): M.bev(a, b, 'ta', .018)
        for a in ((x0, y0, -.20), (x1 - .012, y0, -.20)): M.box(a, (a[0] + .012, y1, -.05), 'frame', step=1.)
    for k in range(lanes): y = y0 + l * (k + .5) / lanes; M.box((x0 + .5, y - .13, -d), (x1 - .5, y + .13, -d + .004), 'frame', step=.8, drop='z-'); [M.box((x - .01, y - .45, -d), (x + .24, y + .45, -d + .005), 'frame', step=.8, drop='z-') for x in (x0 + .5, x1 - .74)]
    if lad:
        for y in ((y0 + y1) / 2 - l * .32,): ladder(M, mat(aff(Y, -X, Z)[:3, :3], (x0, y, 0)), min(d - .1, 1.3)); ladder(M, mat(aff(-Y, X, Z)[:3, :3], (x1, y + l * .6, 0)), min(d - .1, 1.3))
    for k in range(lamps):
        for yy, n in ((y0 + .012, 1), (y1 - .012, -1)): x = x0 + w * (k + .5) / lamps; pot(q, (x, yy, -d * .55), Y * n, X, .13, np.array(col) * 34.)
def ladder(M, P, dep=1.2):
    A = Mesh()
    for x in (-.25, .25): A.tube([(x, -.45, 0), (x, -.45, .60), (x, -.38, .80), (x, -.18, .88), (x, .02, .80), (x, .09, .60), (x, .09, -dep)], .021, 'chrome', 10)
    for z in np.arange(-.30, -dep, -.28): A.box((-.24, .04, z), (.24, .15, z + .03), 'chrome')
    M.add(A, P)
def pot(q, c, n, u, r, L):
    """round lamp in a wall: a ring and a glowing lens"""
    n, u = np.asarray(n, float), np.asarray(u, float); v = np.cross(n, u); c = np.asarray(c, float); q.M.lathe([(r * 1.28, 0), (r * 1.30, .02), (r * 1.02, .035), (r, .02)], 'chrome', 56, c, ax=(u, v, n)); q.M.lathe([(r, .02), (r * .6, .035), (0, .04)], 'ulamp', 56, c, c=np.clip(L / 60., 0, 4), ax=(u, v, n)); k = r * .886; q.lamp(c + n * .06, u * k, v * k, L)
def tube_light(q, x, y, z, along, L, n=-Z, wid=.6, ln=1.2, frame=True):
    """a flat panel in the ceiling (or in a wall: n), wid x ln"""
    a = np.asarray(along, float); n = np.asarray(n, float); b = np.cross(n, a); c = np.array((x, y, z), float) + n * .012; q.M.panel(c - a * ln / 2 - b * wid / 2, a * ln, b * wid, 'lens', np.clip(np.asarray(L) / 10., 0, 4), None, (0, 0, ln, wid)); q.lamp(c, a * ln / 2, b * wid / 2, L)
    if frame:
        for s in (-1, 1): A = Mesh(); A.box((-ln / 2 - .03, -.02, 0), (ln / 2 + .03, .02, .03), 'white', drop='z-'); q.M.add(A, aff(a, b, n, c + b * s * (wid / 2 + .01) - n * .012)); A = Mesh(); A.box((-.02, -wid / 2, 0), (.02, wid / 2, .03), 'white', drop='z-'); q.M.add(A, aff(a, b, n, c + a * s * (ln / 2 + .01) - n * .012))
def skylight(q, x0, y0, x1, y1, L, d=.55, nx=3, ny=3, c=(1, 1, 1)):
    M, h = q.M, q.h; w, l = x1 - x0, y1 - y0; M.panel((x0, y0, h), Y * l, Z * d, 'tw', c, ST); M.panel((x1, y1, h), -Y * l, Z * d, 'tw', c, ST); M.panel((x1, y0, h), -X * w, Z * d, 'tw', c, ST); M.panel((x0, y1, h), X * w, Z * d, 'tw', c, ST)
    M.panel((x0, y1, h + d), X * w, -Y * l, 'sky', np.clip(np.asarray(L) / 10., 0, 4), 1.); [M.box((x0 + w * i / nx - .03, y0, h + d - .10), (x0 + w * i / nx + .03, y1, h + d - .01), 'white', step=2.) for i in range(1, nx)]; [M.box((x0, y0 + l * i / ny - .03, h + d - .09), (x1, y0 + l * i / ny + .03, h + d - .012), 'white', step=2.) for i in range(1, ny)]
    q.lamp(((x0 + x1) / 2, (y0 + y1) / 2, h + d - .12), (w / 2, 0, 0), (0, -l / 2, 0), np.asarray(L) * .9); return (x0, y0, x1, y1)
def bigno(q, k, y, z, w=3.0):
    """angle on the upper wall, read from below"""
    u0, v0 = (k % 4) / 4., 1 - (k // 4 + 1) / 8.; o = np.array((-q.xu + .012, y - w / 2, z), float); h = w / 2; q.M.panel(o, Y * w, Z * h, 'num', (1, 1, 1), None, (u0 + .0015, v0 + .0008, u0 + .2485, v0 + .1242)); q.M.box(np.minimum(o - X * .012, o + Y * w + Z * h), np.maximum(o - X * .001, o + Y * w + Z * h - X * .012), 'ta', drop='')
def number(q, k, x, z, w=1.24, back=False, y=None):
    """angle 5k on the end wall (or on the wall behind)"""
    y = (q.l if not back else 0.) if y is None else y; a = X if not back else -X; n = -Y if not back else Y; u0, v0 = (k % 4) / 4., 1 - (k // 4 + 1) / 8.; o = np.array((x, y, z), float) - a * w / 2 + n * .012; h = w / 2; q.M.panel(o, a * w, Z * h, 'num', (1, 1, 1), None, (u0 + .0015, v0 + .0008, u0 + .2485, v0 + .1242)); _c = np.stack([o - n * .012, o - n * .003, o + a * w + Z * h - n * .012]); q.M.box(_c.min(0), _c.max(0), 'ta', drop='')
def plate_sign(q, i, o, a, b, w=.6):
    """small sign i on a surface: middle o, right a, up b"""
    o, a, b = (np.asarray(k, float) for k in (o, a, b)); n = np.cross(a, b); u0, v0 = .5 + (i % 2) * .25, 1 - (i // 2 + 1) / 8.; h = w / 2; q.M.panel(o - a * w / 2 - b * h / 2 + n * .014, a * w, b * h, 'sign', (1, 1, 1), None, (u0, v0, u0 + .25, v0 + .125)); A = Mesh(); A.box((-w / 2, -h / 2, 0), (w / 2, h / 2, .013), 'white', drop='z-z+'); q.M.add(A, aff(a, b, n, o))
def portal(q, end):
    """frame of a door: half of the wall is mine, the other half belongs to the next room and is turned by five degrees more"""
    f = .14; y0, y1 = ((-WALL, .05) if not end else (q.l - .05, q.l + WALL)); M = q.M
    for lo, hi in (((-DW - f, y0, -.10), (-DW, y1, DH + f)), ((DW, y0, -.10), (DW + f, y1, DH + f)), ((-DW, y0, DH), (DW, y1, DH + f)), ((-DW, y0, -.10), (DW, y1, 0.))): M.box(lo, hi, 'frame', step=.35)
def shell(q, wall='tw', floor='floor', ceil='ceil', cw=(1, 1, 1), cf=(1, 1, 1), cc=(1, 1, 1), fh=(), ch=(), band='ta', uw=(), dw=(), ew=(), first=False, last=False, low=0., num=True):
    """six sides. fh, ch: openings of the floor and the ceiling (x0 y0 x1 y1, room metres); uw, dw: openings of the upper and the lower wall (y0 z0 y1 z1)"""
    xu, xd, l, h = q.xu, q.xd, q.l, q.h; f = .14; T = lambda H_: [(a + xu, b, c + xu, d) for a, b, c, d in H_]
    q.plate((-xu, 0, 0), X, Y, xu + xd, l, floor, T(fh), cf); q.plate((-xu, l, h), X, -Y, xu + xd, l, ceil, [(a + xu, l - d, c + xu, l - b) for a, b, c, d in ch], cc)
    q.plate((-xu, l, 0), -Y, Z, l, h, wall, [(l - c, b, l - a, d) for a, b, c, d in uw], cw); q.plate((xd, 0, 0), Y, Z, l, h, wall, dw, cw)
    door = lambda flip: [(xu - DW - f, 0, xu + DW + f, DH + f)] if not flip else [(xd - DW - f, 0, xd + DW + f, DH + f)]
    q.plate((xd, 0, 0), -X, Z, xu + xd, h, wall, door(True) if not first else [], cw); q.plate((-xu, l, 0), X, Z, xu + xd, h, wall, door(False) if not last else [], cw)
    if band:
        for z0, z1 in ((1.18, 1.34),) if h > 2 else (): q.M.box((-xu, l - .008, z0), (-DW - f, l, z1), band, step=1., drop='y+'); q.M.box((DW + f, l - .008, z0), (xd, l, z1), band, step=1., drop='y+'); q.M.box((-xu, 0, z0), (-xu + .008, l, z1), band, step=1., drop='x-') if not uw else None; q.M.box((xd - .008, 0, z0), (xd, l, z1), band, step=1., drop='x+') if not dw else None; q.M.box((-xu, 0, z0), (-DW - f, .008, z1), band, step=1., drop='y-'); q.M.box((DW + f, 0, z0), (xd, .008, z1), band, step=1., drop='y-')
    portal(q, False) if not first else None; portal(q, True) if not last else None
    if num: number(q, q.r, -1.95 if xu > 2.7 else -1.55, 1.52, 1.5 if xu > 2.7 else .9); number(q, q.r + 1, 0, DH + .22, .9) if h > 3.2 else None; number(q, q.r, 1.95 if xd > 2.8 else 1.6, 1.52, 1.5 if xd > 2.8 else .9, True)
def parapet(q, gaps=(), y0=0., y1=None, top=.60, wide=.45, col=(1, 1, 1), end='tw'):
    """low wall with a handrail along the way on the lower side: from fifty degrees on it is what I walk on"""
    y1 = q.l if y1 is None else y1; e = [y0]
    for a, b in gaps: e += [a, b]
    e.append(y1); M = q.M
    for a, b in zip(e[::2], e[1::2]):
        q.plate((DW, b, 0), -Y, Z, b - a, top, 'floor', (), col, .3); q.plate((DW + wide, a, 0), Y, Z, b - a, top, 'tw', (), col); q.plate((DW, a, top), X, Y, wide, b - a, 'ta', (), (1, 1, 1), .4); M.panel((DW, a, 0), X * wide, Z * top, end if a > y0 else 'tw', col, .4); M.panel((DW + wide, b, 0), -X * wide, Z * top, end if b < y1 else 'tw', col, .4)
        M.tube([(DW + .30, y, top + .52) for y in np.linspace(a + .12, b - .12, max(3, int((b - a) / .8)))], .024, 'chrome', 10); M.tube([(DW + .30, y, top + .26) for y in np.linspace(a + .12, b - .12, max(3, int((b - a) / .8)))], .017, 'chrome', 8)
        for y in np.arange(a + .15, b - .05, 1.35): M.tube([(DW + .30, y, top - .02), (DW + .30, y, top + .52)], .02, 'chrome', 8, caps=False); M.lathe([(.05, 0), (.05, .012), (.02, .02)], 'chrome', 14, (DW + .30, y, top))
def pendant(q, x, y, ln, L, r=.17):
    """globe on a cord: it hangs straight down whatever the ceiling does"""
    d = q.Ri @ -Z; a = np.array((x, y, q.h), float); b = a + d * ln; q.M.tube([a, a + d * (ln - r)], .006, 'rubber', 6, caps=False); P = aff(*q.Ri.T, b) if False else mat(q.Ri, b); A = Mesh(); A.lathe([(.055, r * 1.25), (.055, r * .90), (.10, r * .82)], 'chrome', 16); th = np.linspace(-np.pi / 2, np.pi / 2 * .92, 14); A.lathe(np.stack([np.cos(th) * r, np.sin(th) * r], 1), 'ulamp', 24, c=np.clip(np.asarray(L) / 60., 0, 4)); q.M.add(A, P); u, v = q.Ri[:, 0], q.Ri[:, 1]; q.lamp(b - q.Ri[:, 2] * r * 1.02, u * r * .8, -v * r * .8, np.asarray(L) * 1.6); q.lamp(b + u * r * 1.02, v * r * .8, q.Ri[:, 2] * r * .8, np.asarray(L) * 1.); q.lamp(b - u * r * 1.02, -v * r * .8, q.Ri[:, 2] * r * .8, np.asarray(L) * 1.)
def grate(q, x0=.30, x1=.56, y0=0., y1=None):
    """drain along the way: a hold for the feet"""
    y1 = q.l if y1 is None else y1; M = q.M; M.panel((x0, y0, -.09), X * (x1 - x0), Y * (y1 - y0), 'ta', (.5, .5, .5), ST); M.panel((x0, y1, -.09), -Y * (y1 - y0), Z * .09, 'ta', (1, 1, 1), ST); M.panel((x1, y0, -.09), Y * (y1 - y0), Z * .09, 'ta', (1, 1, 1), ST)
    for x in np.linspace(x0 + .03, x1 - .03, 5): M.box((x - .006, y0, -.035), (x + .006, y1, -.008), 'steel', step=2.)
    for y in np.arange(y0 + .1, y1, .25): M.box((x0, y - .006, -.030), (x1, y + .006, -.012), 'steel')
    return (x0, y0, x1, y1)
DAY, COOL, WARM, NEON = np.array((.92, .98, 1.06)), np.array((.86, .97, 1.08)), np.array((1.12, .94, .70)), np.array((1.06, 1.0, .82))
def flat(q):
    r = q.r; par = 50 <= q.th; tint = {1: (1, 1, 1), 2: (1, 1, 1)}.get(r, (1, 1, 1)); (a, b, c, d, e), = pools(r); h = [(a, c, b, d)]
    sk = skylight(q, 2.4, 1.9, 6.6, q.l - 1.9, DAY * 11., nx=4, ny=4); shell(q, fh=h, ch=[sk], first=r == 0, last=r == N - 1); basin(q, a, b, c, d, e, lanes=2, lamps=2)
    for y in (q.l * .28, q.l * .72): tube_light(q, -3.0, y, q.h, X, NEON * 9.)
    plate_sign(q, 1, (1.55, q.l, 2.05), X, Z, .62); plate_sign(q, 4, (a + .02, q.l * .5, -.26) if False else (-q.xu, q.l * .5, 1.9), -Y, Z, .7) if False else None
    [q.M.lathe([(.05, 0), (.05, .02), (.02, .03), (.02, .06), (.035, .065), (.035, .08), (0, .085)], 'chrome', 14, (-q.xu, y, 1.62), ax=(-Y, Z, X)) for y in np.arange(1.6, q.l - 1.4, .8)]
    parapet(q) if par else None
def cols(q):
    (a, b, c, d, e), = pools(q.r); dark = q.th > 70; h = [(a, 0, b, q.l)]; sk = [] if dark else [skylight(q, x, y - .8, x + 1.6, y + .8, DAY * 13., nx=2, ny=2) for x in (4.6, 9.8) for y in (3.2, 8.8)]
    shell(q, 'sm', cw=(.92, 1.0, 1.0), fh=h, ch=sk); M = q.M; M.panel((a, 0, -e), X * (b - a), Y * q.l, 'mo', (1, 1, 1), ST); M.panel((a, q.l, -e), -Y * q.l, Z * e, 'ta', (1, 1, 1), ST); M.panel((b, 0, -e), Y * q.l, Z * e, 'ta', (1, 1, 1), ST); M.panel((b, 0, -e), -X * (b - a), Z * e, 'ta', (1, 1, 1), ST); M.panel((a, q.l, -e), X * (b - a), Z * e, 'ta', (1, 1, 1), ST); M.bev((a - .26, 0, -.05), (a + .03, q.l, .02), 'ta', .018)
    for x in ([-6.6, -3.8, 2.6, 5.4, 8.2, 11.0] if not dark else [-3.4, 2.6, 5.4, 8.2, 11.0]):
        for y in (2.0, 6.0, 10.0): z0 = -e if x > a else 0.; M.lathe([(.36, z0), (.36, z0 + .22), (.27, z0 + .30), (.27, q.h - .30), (.36, q.h - .20), (.36, q.h)], 'sm', 28, (x, y, 0), c=(.80, .98, 1.0)); M.lathe([(.274, 1.18), (.278, 1.20), (.278, 1.32), (.274, 1.34)], 'frame', 28, (x, y, 0))
    for x in (4.0, 9.6) if not dark else (3.9, 6.8, 9.6, 12.0):
        for y, n in ((.012, 1), (q.l - .012, -1)): pot(q, (x, y, -e * .5 if not dark else -.27), Y * n, X, .13, np.array((.45, 1.0, 1.05)) * (60. if not dark else 46.))
    if not dark: [pendant(q, x, y, .95, NEON * 26.) for x in (-5.2, -2.2) for y in (4.0, 8.0)]
    parapet(q) if q.th >= 50 else None
def tunnel(q):
    """vault: a round ceiling, a channel in the floor, portholes that glow"""
    (a, b, c, d, e), = pools(q.r); M = q.M; xu, xd, l = q.xu, q.xd, q.l; YL = (1.02, .86, .50); q.plate((-xu, 0, 0), X, Y, xu + xd, l, 'floor', [(a + xu, 0, b + xu, l)]); M.panel((a, 0, -e), X * (b - a), Y * l, 'mo', (1, 1, 1), ST); M.panel((a, l, -e), -Y * l, Z * e, 'ta', (1, 1, 1), ST); M.panel((b, 0, -e), Y * l, Z * e, 'ta', (1, 1, 1), ST); M.panel((b, 0, -e), -X * (b - a), Z * e, 'ta', (1, 1, 1), ST); M.panel((a, l, -e), X * (b - a), Z * e, 'ta', (1, 1, 1), ST)
    for x in (a, b): M.bev((x - .16, 0, -.05), (x + .16, l, .02), 'ta', .018)
    q.plate((-xu, l, 0), -Y, Z, l, 1.7, 'tw', (), YL); q.plate((xd, 0, 0), Y, Z, l, 1.7, 'tw', (), YL); cx, R = (xd - xu) / 2, (xu + xd) / 2; n = 22; an = np.linspace(0, np.pi, n + 1); ys = np.linspace(0, l, int(l / .5) + 1); f = .82
    P = np.array([(cx + np.cos(t) * R, y, 1.7 + np.sin(t) * R * f) for y in ys for t in an]); Nn = np.array([(-np.cos(t) * f, 0, -np.sin(t)) for y in ys for t in an]); U = np.array([(t * R, y) for y in ys for t in an]); k = (np.arange(len(ys) - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); M.raw(P, unit(Nn), U, np.concatenate([np.stack([k, k + n + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + 1], 1)]), 'tw', YL)
    for y in np.arange(1.6, l, 2.45):                                          # ribs
        pr = [(cx + np.cos(t) * (R - .16), y, 1.7 + np.sin(t) * (R - .16) * f) for t in an]; pr = [(xd - .16, y, 0)] + pr + [(-xu + .16, y, 0)]; P_ = np.array(pr); M.tube(P_, .13, 'ta', 10, caps=False)
    for y in np.arange(2.8, l, 2.45): pot(q, (-xu + .01, y, 1.55), X, Y, .20, WARM * 46.); pot(q, (xd - .01, y, 1.55), -X, Y, .20, WARM * 46.)
    top = 1.7 + R * f
    for y0, s, nn in ((0., -1, Y), (l, 1, -Y)):                                 # end walls: a fan around the door
        fl = s > 0; q.plate((xd if s < 0 else -xu, y0, 0), X * s, Z, xu + xd, 1.7, 'tw', [((xd if s < 0 else xu) - DW - .14, 0, (xd if s < 0 else xu) + DW + .14, 1.8)], YL); xs = np.linspace(-xu, xd, 25); hz = 1.7 + np.sqrt(np.maximum(1 - ((xs - cx) / R) ** 2, 0)) * R * f
        for i in range(24):
            xm = (xs[i] + xs[i + 1]) / 2; lo = DH + .14 if abs(xm) < DW + .14 + .06 else 1.7; p = [(xs[i], y0, lo), (xs[i + 1], y0, lo), (xs[i + 1], y0, max(hz[i + 1], lo)), (xs[i], y0, max(hz[i], lo))]; p = p if s > 0 else [p[1], p[0], p[3], p[2]]; M.quad(p, 'tw', YL, [(k_[0] * s, k_[2]) for k_ in p])
        for sx in (-1, 1): x_ = np.sort([sx * (DW + .14), sx * (DW + .30)]); M.panel((x_[0] if s > 0 else x_[1], y0 - .001 * s, 1.7), X * s * .16, Z * (DH + .14 - 1.7), 'tw', YL)
    portal(q, False); portal(q, True); number(q, q.r, -1.62, 1.35, .98); number(q, q.r + 1, 0, DH + .20, .8); number(q, q.r, 1.75, 1.35, .98, True)
def kids(q):
    (a, b, c, d, e), = pools(q.r); PK = (1.0, .80, .76); sk = skylight(q, 1.5, 3., 7.5, 9., DAY * 12., nx=4, ny=4); g = grate(q); shell(q, 'sm', cw=PK, fh=[(a, c, b, d), g], ch=[sk], band='ta'); basin(q, a, b, c, d, e, 'sm', 'sm', (.60, .92, .96), (.60, .92, .96), lad=False, lamps=2); M = q.M
    for y in (3., 9.): tube_light(q, -4.0, y, q.h, X, NEON * 9.)
    # mushroom that rains
    o = np.array((5.6, 4.3, -e)); M.lathe([(.16, 0), (.14, .2), (.12, 2.5)], 'gloss', 20, o, c=(.95, .93, .88)); th = np.linspace(0, np.pi / 2, 10); M.lathe(np.stack([np.cos(th) * 1.15, 2.45 + np.sin(th) * .55], 1), 'gloss', 36, o, c=(.86, .10, .07)); M.lathe([(0, 2.40), (1.10, 2.38), (1.15, 2.45)][::1], 'gloss', 36, o, c=(.95, .93, .88))
    for k in range(9): t, p = q.g.uniform(.35, 1.25), k * .7 + q.g.uniform(0, .3); v = np.array((np.cos(t) * np.cos(p) * 1.15, np.cos(t) * np.sin(p) * 1.15, 2.45 + np.sin(t) * .55)); n = unit(v * np.array((1, 1, 3.)) - (0, 0, 7.3)); A = Mesh(); A.lathe([(.12, 0), (.10, .012), (0, .018)], 'gloss', 16, c=(.95, .95, .92)); B_ = np.cross(n, Y); B_ = unit(B_); M.add(A, aff(B_, np.cross(n, B_), n, o + v))
    # slide: ladder, platform, chute that turns once
    s = np.array((-4.2, 8.6, 0.)); 
    for x, y in ((-.5, -.13), (.5, -.13), (-.5, .5), (.5, .5)): M.tube([s + (x, y, 0), s + (x, y, 2.9)], .045, 'gloss', 16, c=(.10, .30, .78))
    M.bev(s + (-.6, -.21, 1.9), s + (.6, .6, 1.98), 'gloss', .02, c=(.95, .70, .05)); [M.tube([s + (-.5, .72 + .28 * (1 - z / 1.9), z), s + (.5, .72 + .28 * (1 - z / 1.9), z)], .02, 'chrome', 8) for z in np.arange(.3, 1.9, .3)]; [M.tube([s + (x, 1.0, 0), s + (x, .60, 2.7)], .025, 'chrome', 8) for x in (-.5, .5)]
    t = np.linspace(0, 1, 64); an = -np.pi / 2 + t * 1.6 * np.pi; C_ = np.stack([s[0] + 1.0 * np.cos(an) * 1.15 + .0, s[1] - 1.75 - 1.15 * np.sin(an) * 1.0, 1.95 - 1.60 * t ** .9], 1); C_ = np.concatenate([[s + (-.44, -.60, 1.99), s + (-.22, -.60, 1.975)], C_]); T_ = unit(np.gradient(C_, axis=0))
    pr = np.array([(-.36, .28), (-.36, .05), (-.24, -.06), (0, -.10), (.24, -.06), (.36, .05), (.36, .28)]); po = np.array([(-.385, .28), (-.385, .04), (-.252, -.083), (0, -.125), (.252, -.083), (.385, .04), (.385, .28)]); sd = unit(np.cross(T_, Z)); up = np.cross(sd, T_); at_ = lambda p: np.array([C_[i] + sd[i] * e[0] + up[i] * e[1] for i in range(len(C_)) for e in p])
    for p_, fl in ((pr, False), (po, True)):                                    # a trough with a thickness: inside, outside, and the rims
        P = at_(p_); k = (np.arange(len(C_) - 1)[:, None] * 7 + np.arange(6)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 8], 1), np.stack([k, k + 8, k + 7], 1)]); g_ = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); Nn = np.zeros_like(P); [np.add.at(Nn, I[:, j], g_) for j in range(3)]; I = I[:, ::-1] if fl else I; M.raw(P, unit(Nn) * (-1 if fl else 1), P[:, :2], I, 'gloss', (.95, .70, .05))
    A_, B_ = at_(pr).reshape(-1, 7, 3), at_(po).reshape(-1, 7, 3); face = lambda a_, b_, c_, d_, n_: M.raw([a_, b_, c_, d_], unit(n_), (0, 0), [[0, 1, 2], [0, 2, 3]] if np.dot(np.cross(b_ - a_, c_ - a_), n_) > 0 else [[2, 1, 0], [3, 2, 0]], 'gloss', (.95, .70, .05))
    for i in range(len(C_) - 1): [face(A_[i, j], A_[i + 1, j], B_[i + 1, j], B_[i, j], up[i]) for j in (0, 6)]
    for i, sg in ((0, -1), (-1, 1)): [face(A_[i, j], A_[i, j + 1], B_[i, j + 1], B_[i, j], T_[i] * sg) for j in range(6)]
    for i in (24, 46): M.tube([(C_[i, 0], C_[i, 1], 0), (C_[i, 0], C_[i, 1], C_[i, 2] - .12)], .04, 'gloss', 16, c=(.10, .30, .78))
    for y in (2.6, 5.6, 8.6): M.lathe([(.36, 0), (.36, .42), (.33, .46), (0, .47)], 'gloss', 24, (-5.9, y, 0), c=[(.95, .70, .05), (.10, .55, .60), (.86, .16, .10)][int(y) % 3])
    plate_sign(q, 0, (1.75, q.l, 2.1), X, Z, .7)
def beds(q):
    (a, b, c, d, e), = pools(q.r); g = grate(q); sk = [skylight(q, x, y, x + 4., y + 3.2, DAY * 13., d=.9, nx=4, ny=3) for x in (-9., 2., 12.) for y in (2.2, 10.4)]; shell(q, cw=(.98, 1, 1), fh=[(a, c, b, d), g], ch=sk); basin(q, a, b, c, d, e, lanes=5, lamps=3); M = q.M
    for x in (-13.0,): [M.box((x, y - .30, 0), (x + .30, y + .30, q.h), 'sm', step=.8, c=(.80, .98, 1.)) for y in np.arange(2., q.l, 3.)]
    for y in (4., 8., 12.): pendant(q, -4.2, y, 1.7, NEON * 30., .20); pendant(q, 6.0, y, 1.7, NEON * 30., .20)
    M.box((-13., 0, 2.9), (-12.6, q.l, 3.1), 'ta', step=.8); plate_sign(q, 2, (2.2, q.l, 2.1), X, Z, .8)
def balls(q):
    (a, b, c, d, e), = pools(q.r); g = grate(q); sk = skylight(q, 4., 2.5, 11., q.l - 2.5, COOL * 12., nx=5, ny=5); hz = (q.l / 2 - 1.5, .5, q.l / 2 + 1.5, 2.3); shell(q, 'sm', cw=(.80, .94, 1.0), fh=[(a, c, b, d), g], ch=[sk], uw=[hz]); basin(q, a, b, c, d, e, lanes=3, lamps=3); M = q.M; x = -q.xu; y0, z0, y1, z1 = hz; D = 2.2
    M.panel((x - D, y0, z0), X * D, Y * (y1 - y0), 'steel', (1, 1, 1), ST); M.panel((x - D, y1, z1), X * D, -Y * (y1 - y0), 'tw', (.5, .5, .5), ST); M.panel((x - D, y0, z0), X * D, Z * (z1 - z0), 'tw', (.5, .5, .5), ST) if False else None; M.panel((x, y0, z0), -X * D, Z * (z1 - z0), 'tw', (.5, .5, .5), ST); M.panel((x - D, y1, z0), X * D, Z * (z1 - z0), 'tw', (.5, .5, .5), ST); M.panel((x - D, y1, z0), -Y * (y1 - y0), Z * (z1 - z0), 'tw', (.12, .12, .12), ST)
    [M.box(lo, hi, 'yel', step=1.) for lo, hi in (((x - .02, y0 - .12, z0 - .12), (x + .07, y1 + .12, z0)), ((x - .02, y0 - .12, z1), (x + .07, y1 + .12, z1 + .12)), ((x - .02, y0 - .12, z0), (x + .07, y0, z1)), ((x - .02, y1, z0), (x + .07, y1 + .12, z1)))]
    for y in (2.6, q.l - 2.6): tube_light(q, -4.5, y, q.h, X, NEON * 9.); tube_light(q, -8., y, q.h, X, NEON * 9.)
    plate_sign(q, 14, (1.85, q.l, 2.1), X, Z, .8)
def signs(q):
    (a, b, c, d, e), = pools(q.r); g = grate(q); shell(q, cw=(1.0, .90, .56), fh=[(a, c, b, d), g], num=True); basin(q, a, b, c, d, e, lanes=0, lamps=2); bigno(q, q.r, 6.5, 1.75, 3.6)
    for x in np.arange(-13.2, 7, 2.6):
        for y in (3.2, 9.8): tube_light(q, x, y, q.h, Y, NEON * 10.)
    plate_sign(q, 11, (1.85, q.l, 2.1), X, Z, .8)
def vee(q):
    """the floor and the wall are the same: a square room standing on its edge"""
    M = q.M; xu, xd, l, h = q.xu, q.xd, q.l, q.h; Fl = Mesh(); s0 = xu + xd; T = aff(-X, Y, Z) ; keep, q.M = q.M, Mesh()       # one side in its own metres: s away from the valley, y, up from the side
    w = 3.0; bx = (2.6, 2.2, 5.8, l - 2.2, .9); q.plate((0, 0, 0), Y, X, l, s0, 'floor', [(bx[1], bx[0], bx[3], bx[2])], (1, 1, 1)); one = q.M; q.M = Mesh(); L0 = q.L; q.L = []; basin(q, bx[0], bx[2], bx[1], bx[3], bx[4], 'sm', 'mo', lanes=0, lad=True, lamps=2); ml = q.M; Lb = q.L; q.M, q.L = keep, L0
    # panel (Y, X) has the normal -Z: turn it over by hand
    one.i = [i[:, ::-1] for i in one.i]; one.n = [-n for n in one.n]; one.add(ml); 
    for y in (1.2, l - 1.2): one.bev((6.9, y - .8, 0), (7.35, y + .8, .45), 'ta', .02)
    [one.lathe([(.05, 0), (.05, .02), (.02, .03), (.02, .06), (.035, .065), (.035, .08), (0, .085)], 'chrome', 14, (8.3, y, 0)) for y in np.arange(1.6, l - 1.4, .8)]
    A = aff(-X, Y, Z, (xd, 0, 0)); A = mat(np.stack([-X, Y, Z], 1), (xd, 0, 0)); B = mat(np.stack([Z, Y, -X], 1), (xd, 0, 0)); M.add(one, A); M.add(one, B)
    for c, u, v, L in Lb: [q.lamp(P[:3, :3] @ c + P[:3, 3], P[:3, :3] @ u, P[:3, :3] @ v, L) for P in (A, B)]
    q.plate((-xu, l, h), X, -Y, s0, l, 'ceil'); q.plate((-xu, l, 0), -Y, Z, l, h, 'ceil')
    for y in (2.5, 6., 9.5): [(tube_light(q, x, y, h, X, NEON * 11.), tube_light(q, -xu, y, h - (x + xu), Z, NEON * 11., n=X)) for x in (-6.6, -3.6, -.6)]
    for y0, s in ((0., -1), (l, 1)):
        x0 = xd if s < 0 else -xu; c0 = xd if s < 0 else xu; q.plate((x0, y0, 0), X * s, Z, s0, h, 'tw', [(c0 - DW - .14, 0, c0 + DW + .14, DH + .14)])
    portal(q, False); portal(q, True); number(q, q.r, -2.5, 1.5, 1.5); number(q, q.r + 1, 0, DH + .2, .9)
    u0, v0 = (q.r % 4) / 4., 1 - (q.r // 4 + 1) / 8.; M.panel((xd - 1.75, l - .013, 3.1), Z * 1.5, -X * .75, 'num', (1, 1, 1), None, (u0 + .0015, v0 + .0008, u0 + .2485, v0 + .1242)) ; M.n[-1] = np.broadcast_to(-Y, M.n[-1].shape)
def showers(q):
    M = q.M; g = (DW + .02, 0., DW + .03, 0.); shell(q, 'sm', cw=(.62, .90, .86), num=True); parapet(q)
    for y in (2.2, 4.6, 7.0): tube_light(q, -.4, y, q.h, X, COOL * 10.); tube_light(q, 5.2, y, q.h, X, COOL * 10.)
    for x in (3.0, 5.0, 7.0): q.plate((x, .0, 0), Y, Z, 2.4, 2.1, 'ta'); q.plate((x - .1, 2.4, 0), -Y, Z, 2.4, 2.1, 'ta'); M.box((x - .1, 0, 2.1), (x, 2.4, 2.14), 'white'); M.box((x - .1, 2.4, 0), (x, 2.43, 2.1), 'white')
    for y in SHOWER: M.tube([(-q.xu, y, 1.1), (-q.xu + .06, y, 1.1), (-q.xu + .06, y, 2.35), (-q.xu + .20, y, 2.45), (-q.xu + .50, y, 2.45)], .013, 'chrome', 8); M.lathe([(.02, .06), (.10, .02), (.105, 0), (0, -.004)][::-1], 'chrome', 20, (-q.xu + .52, y, 2.41)); M.lathe([(.045, 0), (.045, .05), (.02, .07), (0, .07)], 'chrome', 16, (-q.xu + .005, y - .16, 1.1), ax=(-Y, Z, X))
    plate_sign(q, 12, (1.75, q.l, 2.1), X, Z, .7); plate_sign(q, 10, (-1.6, q.l, 2.55), X, Z, .8)
SHOWER = (1.6, 3.2, 4.8, 6.4)
def gap(q):
    (a, b, c, d, e), = pools(q.r); sk = [skylight(q, x, 3.5, x + 4., 8.5, DAY * 11., nx=4, ny=4) for x in (6., 18.)]; shell(q, fh=[(a, c, b, d)], ch=sk); basin(q, a, b, c, d, e, lanes=3, lamps=3); parapet(q, [(4.3, 7.3)], end='conc'); M = q.M
    [tube_light(q, -1.5, y, q.h, X, NEON * 9.) for y in (3., 9.)]
    for y, sg in ((4.3, 1), (7.3, -1)):                                        # broken edge: lumps with a tile still on some of them
        for k in range(46):
            u, v = q.g.uniform(.02, .43), q.g.uniform(.03, .57); s = q.g.uniform(.028, .085); n = q.g.integers(6, 10); D = q.g.normal(size=(n + 6, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); from scipy.spatial import ConvexHull; P = D * s * np.array((1., .8, .9)); h = ConvexHull(P); A = Mesh()
            for t_ in h.simplices: p = P[t_]; n_ = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n_ @ p.mean(0) > 0 else p[::-1]; n_ = unit(np.cross(p[1] - p[0], p[2] - p[0])); M.raw(p + (DW + u, y + sg * q.g.uniform(-.03, .035), v), n_, p[:, :2] * 1.3 + k, [[0, 1, 2]], 'conc', (1, 1, 1) if k % 3 else (.86, .84, .80))
        [M.box((DW + .05 + .13 * k, y + sg * .0 - .004, .10 + .17 * (k % 3)), (DW + .058 + .13 * k, y + sg * q.g.uniform(.10, .26) if sg > 0 else y + .004, .108 + .17 * (k % 3)), 'steel') if sg > 0 else M.box((DW + .05 + .13 * k, y - q.g.uniform(.10, .26), .10 + .17 * (k % 3)), (DW + .058 + .13 * k, y + .004, .108 + .17 * (k % 3)), 'steel') for k in range(3)]
        M.tube([(DW + .30, y - sg * .1, 1.12), (DW + .33, y + sg * .10, 1.10), (DW + .44, y + sg * .22, .98), (DW + .62, y + sg * .27, .80)], .024, 'chrome', 10)
    plate_sign(q, 10, (1.95, q.l, 2.1), X, Z, .8)
def hall(q):
    (a, b, c, d, e), = pools(q.r); L_ = np.array((1.10, 1.02, .90)) * 15.; sk = [skylight(q, x, y, x + 5.2, y + 3.6, L_, d=1.2, nx=5, ny=4) for x in (-6., 3., 12., 21., 30.) for y in (2.6, 8.2, 13.8)]; shell(q, cw=(.97, 1., 1.), fh=[(a, c, b, d)], ch=sk); basin(q, a, b, c, d, e, 'sm', 'mo', lanes=6, lamps=5); parapet(q); M = q.M
    for y0, n in ((0, 1), (q.l, -1)):                                           # tall pilasters on both ends
        for x in (5., 12., 19., 26., 33.): M.box((x - .45, y0 - .2 if n > 0 else y0 - .35, 0), (x + .45, y0 + .35 if n > 0 else y0 + .2, q.h), 'sm', (.72, .95, 1.0), .7)
    for x in np.arange(-6., 36, 7.): M.box((x, 0, q.h - 1.1), (x + .5, q.l, q.h), 'ceil', step=1.2, drop='z+')
    for k, x in enumerate((8., 13., 18., 23., 28.)): plate_sign(q, 5 + k, (x + 1.2, q.l, 1.9), X, Z, 1.1)
    for y in np.linspace(c, d, 7)[1:-1]:                                       # starting blocks
        M.box((a - .85, y - 1.35, 0), (a - .25, y - .95, .55), 'sm', step=.5)
def round_(q):
    """a pipe: here nobody can tell what is up, only the lamps can"""
    M = q.M; R, l = 2.05, q.l; n = 40; an = np.linspace(0, 2 * np.pi, n + 1); ys = np.linspace(0, l, int(l / .4) + 1); P = np.array([(np.cos(t) * R, y, ZC + np.sin(t) * R) for y in ys for t in an]); Nn = np.array([(-np.cos(t), 0, -np.sin(t)) for y in ys for t in an]); U = np.array([(t * R, y) for y in ys for t in an]); k = (np.arange(len(ys) - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([k, k + n + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + 1], 1)]); band = ((np.arange(len(I)) % (len(I) // 2)) % n)
    fl = np.isin(band, range(26, 34)); cl = np.isin(band, (0, 1, 18, 19)); M.raw(P, Nn, U, I[~fl & ~cl], 'sm', (.96, .98, 1.)); M.raw(P, Nn, U, I[fl], 'floor'); M.raw(P, Nn, U, I[cl], 'ta')
    for y in np.arange(1.2, l - .5, 1.75): tube_light(q, 0, y, ZC + R - .03, Y, NEON * 13., wid=.26)
    for y in np.arange(2.05, l, 2.6): M.tube([(np.cos(t) * (R - .02), y, ZC + np.sin(t) * (R - .02)) for t in np.linspace(0, 2 * np.pi, 49)[:-1]], .07, 'frame', 8, closed=True)
    for y0, s in ((0., -1), (l, 1)):                                            # end walls: ring round a door
        m = 48; t = np.linspace(0, 2 * np.pi, m + 1); f = .14; O = np.stack([np.cos(t) * (R + .04), 0 * t + y0, ZC + np.sin(t) * (R + .04)], 1); hx, hz = DW + f, DH / 2 + f; k_ = 1 / np.maximum(np.abs(np.cos(t)) / hx, np.abs(np.sin(t)) / hz); In = np.stack([np.cos(t) * k_, 0 * t + y0, ZC + np.sin(t) * k_], 1); Pq = np.concatenate([In, O]); i = np.arange(m); J = np.concatenate([np.stack([i, i + 1, i + m + 2], 1), np.stack([i, i + m + 2, i + m + 1], 1)]); M.raw(Pq, -Y * s, Pq[:, [0, 2]], J if s < 0 else J[:, ::-1], 'sm', (.96, .98, 1.))
        for sx in (-1, 1):
            for sz in (-1, 1): c_ = np.array((sx * hx, y0, ZC + sz * hz)); th = np.arctan2(sz * hz, sx * hx); j = int(np.round((th % (2 * np.pi)) / (2 * np.pi) * m)); M.raw([In[j - 1], In[j], In[(j + 1) % m], c_], -Y * s, 0, [[0, 1, 3], [1, 2, 3]], 'sm', (.96, .98, 1.))
    for y0, y1 in ((-WALL, .05), (l - .05, l + WALL)): M.box((-DW - .14, y0, -.16), (DW + .14, y1, -.10), 'frame', step=.35, drop='z+')                    # the round wall is cut four centimetres lower than the frame
    portal(q, False); portal(q, True); number(q, q.r, -1.42, 1.05, .80); number(q, q.r, 1.42, 1.05, .80, True)
def tower(q):
    (a, b, c, d, e), = pools(q.r); sk = [skylight(q, x, 2.4, x + 5., q.l - 2.4, COOL * 12., d=1., nx=4, ny=5) for x in (-2., 9., 20.)]; shell(q, cw=(.86, .97, 1.), fh=[(a, c, b, d)], ch=sk); basin(q, a, b, c, d, e, lamps=4); parapet(q); M = q.M; o = np.array((8.2, q.l / 2, 0.)); BL = (.10, .32, .62)
    M.box(o + (-2.9, -.55, 0), o + (-2.3, .55, 11.2), 'sm', (.90, .97, 1.), .6)
    for z, ln in ((3., 3.2), (5., 3.8), (7.5, 4.4), (10., 5.0)):                 # platforms, boards, rails
        M.box(o + (-2.3, -1.3, z - .22), o + (-.2, 1.3, z), 'tw', step=.5); M.box(o + (-.4, -.32, z + .01), o + (ln - 2.4, .32, z + .07), 'gloss', step=.5, c=(.92, .93, .92)); M.box(o + (ln - 2.6, -.33, z + .072), o + (ln - 2.4, .33, z + .076), 'gloss', c=(.85, .12, .08))
        for s in (-1, 1): M.tube([o + (-2.3, 1.26 * s, z + 1.), o + (-.25, 1.26 * s, z + 1.)], .022, 'chrome', 8); M.tube([o + (-2.3, 1.26 * s, z + .55), o + (-.25, 1.26 * s, z + .55)], .017, 'chrome', 8); [M.tube([o + (x, 1.26 * s, z), o + (x, 1.26 * s, z + 1.)], .018, 'chrome', 8) for x in (-2.2, -1.2, -.25)]
    for s in (-1, 1): M.tube([o + (-3.05, .30 * s, 0), o + (-3.05, .30 * s, 11.2)], .024, 'chrome', 10)
    [M.tube([o + (-3.05, -.30, z), o + (-3.05, .30, z)], .018, 'chrome', 8) for z in np.arange(.3, 11.2, .3)]
    [tube_light(q, -1.5, y, q.h, X, NEON * 12.) for y in (4., 10.)]; plate_sign(q, 1, (1.95, q.l, 2.1), X, Z, .8)
def prints(q):
    (a, b, c, d, e), = pools(q.r); shell(q, cw=(1, 1, 1), fh=[(a, c, b, d)]); basin(q, a, b, c, d, e, lanes=2, lamps=3); parapet(q)
    for y in np.arange(1.5, q.l, 1.8): tube_light(q, -.6, y, q.h, X, NEON * 11.); tube_light(q, 7., y, q.h, X, NEON * 8.) if int(y * 10) % 2 else None
    plate_sign(q, 15, (1.95, q.l, 2.1), X, Z, .8)
def well(q):
    (a, b, c, d, e), = pools(q.r); sk = [skylight(q, x, 3., x + 2.2, q.l - 3., DAY * 12., nx=2, ny=4) for x in (-2.6, 8., 17.)]; shell(q, fh=[(a, c, b, d)], ch=sk); basin(q, a, b, c, d, e, 'sm', 'mo', lanes=3, lamps=4, lad=True); parapet(q, y1=5.2); M = q.M
    for x, i in ((5., 5), (10., 6), (15., 7), (20., 8), (25., 9)): plate_sign(q, i, (x + a, d, -.62), X, Z, .8); plate_sign(q, i, (x + a, q.l, 1.6), X, Z, 1.0); M.box((x + a - .06, c, -e), (x + a + .06, d, -e + .006), 'frame', step=.8)
    for y in (c + (d - c) / 3, c + 2 * (d - c) / 3):                             # lane lines that have become plumb lines
        M.tube([(a, y, -.10), (b, y, -.10)], .008, 'steel', 6)
        for k, x in enumerate(np.arange(a + .2, b - .1, .13)): M.lathe([(.012, 0), (.055, .012), (.062, .05), (.055, .088), (.012, .10)], 'gloss', 14, (x, y, -.10), c=((.86, .10, .08) if (k // 8) % 3 == 0 else (.93, .93, .92) if (k // 8) % 3 == 1 else (.08, .25, .66)), ax=(Y, Z, X))
    [tube_light(q, x, 1.3, q.h, X, NEON * 9.) for x in (3., 13., 22.)]
MAKE = dict(flat=flat, cols=cols, tunnel=tunnel, kids=kids, beds=beds, balls=balls, signs=signs, vee=vee, showers=showers, gap=gap, hall=hall, round=round_, tower=tower, prints=prints, well=well)
def build(r):
    q = Room(r); MAKE[NAME[r]](q); M = Mesh(); M.add(q.M.one(), W(r)); R = W(r)[:3, :3]; q.lamps = np.array([(*(R @ c + W(r)[:3, 3]), 0, *(R @ u), 0, *(R @ v), 0, *L, 0) for c, u, v, L in q.L], 'f4').reshape(-1, 16); return M, q.lamps
if __name__ == '__main__':
    import time
    for r in range(N): t = time.time(); M, L = build(r); print(r, NAME[r], M.tris, M.k, 'lamps', len(L), round(time.time() - t, 2), 's')
