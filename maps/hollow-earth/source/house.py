"""house.py: American houses of the suburb. Front towards -y, floor of the porch at z = 0 is the lawn. house(kind, seed) -> Mesh"""
import numpy as np
from kit import *
TR = (1, 1, 1)
def holes(M, o, a, L, H, hs, m, c=TR, step=.8, dep=.10, jamb='trim', top=None):
    """upright wall from o along unit a (outside = a x z) with openings (x0, z0, x1, z1); top(x): the wall ends under a slope"""
    o, a = np.asarray(o, float), np.asarray(a, float); n = np.cross(a, Z); xs = sorted({0., L, *[q for h in hs for q in (h[0], h[2])]}); zs = sorted({0., H, *[q for h in hs for q in (h[1], h[3])]})
    for x0, x1 in zip(xs[:-1], xs[1:]):
        for z0, z1 in zip(zs[:-1], zs[1:]):
            if any(h[0] <= x0 + 1e-6 and h[2] >= x1 - 1e-6 and h[1] <= z0 + 1e-6 and h[3] >= z1 - 1e-6 for h in hs): continue
            M.panel(o + a * x0 + Z * z0, a * (x1 - x0), Z * (z1 - z0), m, c, step, (x0, z0, x1, z1))
    for x0, z0, x1, z1 in hs: p = o + a * x0 + Z * z0; w, h = a * (x1 - x0), Z * (z1 - z0); b = -n * dep; [M.panel(q, u, v, jamb) for q, u, v in ((p, b, h), (p + w + b, -b, h), (p, w, b), (p + h + b, w, -b))]
def window(w, h, room, lit, muntin=(2, 2), shut=None):
    """x 0..w, z 0..h, the wall plane is y = 0, outside -y"""
    M = Mesh(); f = .07
    for lo, hi in (((-f, -.045, -f), (0, .06, h + f)), ((w, -.045, -f), (w + f, .06, h + f)), ((0, -.045, h), (w, .06, h + f)), ((-f - .03, -.10, -f - .05), (w + f + .03, .06, -f + .02))): M.box(lo, hi, 'trim')
    for i in range(1, muntin[0]): x = w * i / muntin[0]; M.box((x - .013, .035, 0), (x + .013, .06, h), 'trim')
    for i in range(1, muntin[1]): z = h * i / muntin[1]; r = .024 if i * 2 == muntin[1] else .013; M.box((0, .03, z - r), (w, .06, z + r), 'trim')
    M.quad(((0, .07, 0), (w, .07, 0), (w, .07, h), (0, .07, h)), 'window' if lit > 0 else 'windark', c=((room + .5) / 8, lit, w / max(h, .1) / 4) if lit > 0 else TR, uv=((0, 0), (1, 0), (1, 1), (0, 1)))
    if shut is not None:
        for x in (-f - .36, w + f + .02):
            M.box((x, -.03, -.02), (x + .34, .01, h + .02), 'paint', shut); [M.box((x + .04, -.045, z), (x + .30, -.028, z + .035), 'paint', shut) for z in np.arange(.06, h - .06, .075)]
    return M
def door(w=.95, h=2.08, col=(.30, .05, .04)):
    M = Mesh(); M.box((-.09, -.05, 0), (0, .06, h + .09), 'trim'); M.box((w, -.05, 0), (w + .09, .06, h + .09), 'trim'); M.box((0, -.05, h), (w, .06, h + .09), 'trim'); M.box((0, .03, 0), (w, .07, h), 'paint', col)
    for x in (.12, w / 2 + .05):
        for z0, z1 in ((.18, .80), (.92, 1.38), (1.50, h - .14)): M.box((x, .012, z0), (x + w / 2 - .17, .031, z1), 'paint', np.array(col) * 1.08)
    M.lathe([(.0, 0), (.032, .01), (.034, .045), (.018, .06), (.0, .062)], 'brass', 10, (w - .08, .03, 1.0), ax=(X, Z, -Y)); M.box((-.2, -.32, -.03), (w + .2, .02, .0), 'wood', (.6, .55, .5)); return M
def lantern(): M = Mesh(); M.box((-.05, -.03, -.06), (.05, 0, .10), 'dark'); M.box((-.012, -.10, .09), (.012, 0, .11), 'dark'); M.lathe([(.035, -.10), (.06, .06)], 'porch', 6, (0, -.10, 0)); M.lathe([(.075, .06), (.02, .13), (0, .14)], 'dark', 6, (0, -.10, 0)); M.lathe([(.0, -.12), (.045, -.11), (.045, -.095)], 'dark', 6, (0, -.10, 0)); return M
def gable(M, x0, x1, y0, y1, z, rise, over=.45, end=.35, c=TR, wall='siding', wc=TR, step=.9):
    """ridge along x; walls of the two gable ends filled in"""
    ym = (y0 + y1) / 2; k = rise / (ym - y0); a, b = x0 - end, x1 + end; t = .11
    for s, ye in ((-1, y0 - over), (1, y1 + over)):
        ze = z - over * k; p0, p1 = np.array((a, ye, ze)), np.array((b, ye, ze)); up = np.array((0, ym - ye, rise + over * k)); q = p0 if s < 0 else p1; d = p1 - p0 if s < 0 else p0 - p1
        M.panel(q + Z * t, d, up, 'shingle', c, step); M.panel(q + up, d, -up, 'trim', (.9, .9, .9), step * 2)
        M.panel(q, d, Z * t, 'trim', TR, step * 2); [M.panel(np.array((x, ye, ze)) if (s < 0) == (x == b) else np.array((x, ye, ze)) + up, up if (s < 0) == (x == b) else -up, Z * t, 'trim') for x in (a, b)]
        M.tube([(a - .02, ye - s * -.05, ze + .02), (b + .02, ye - s * -.05, ze + .02)], .055, 'paint', 7, (.82, .80, .76)); M.tube([(b - .5, ye - s * -.05, ze), (b - .5, (y0 if s < 0 else y1) + s * .06, ze - .35), (b - .5, (y0 if s < 0 else y1) + s * .06, .25), (b - .5, (y0 if s < 0 else y1) + s * .30, .12)], .035, 'paint', 6, (.82, .80, .76))
    M.tube([(a, ym, z + rise + t * .9), (b, ym, z + rise + t * .9)], .07, 'shingle', 6)
    for x, s in ((x0, -1), (x1, 1)):
        n = max(2, int((y1 - y0) / step)); Yv = np.linspace(y0, y1, n + 1)
        for a_, b_ in zip(Yv[:-1], Yv[1:]):
            h0, h1 = rise - abs(a_ - ym) * k, rise - abs(b_ - ym) * k; p = [(x, a_, z), (x, b_, z), (x, b_, z + h1), (x, a_, z + h0)]; uv = [(a_, z), (b_, z), (b_, z + h1), (a_, z + h0)]; p, uv = (p, uv) if s > 0 else (p[::-1], uv[::-1]); M.raw(p, X * s, uv, [[0, 1, 2], [0, 2, 3]], wall, wc)
        M.box((x + min(0, s * .05), ym - .3, z + rise * .45), (x + max(0, s * .05), ym + .3, z + rise * .45 + .7), 'trim'); [M.box((x + min(0, s * .07), ym - .24, z + rise * .45 + zz), (x + max(0, s * .07), ym + .24, z + rise * .45 + zz + .03), 'paint', (.55, .54, .5)) for zz in np.arange(.08, .62, .08)]
def put(M, o, p, a): a = np.asarray(a, float); n = np.cross(a, Z); M.add(o, aff(a, -n, Z, p))
COL = [((.92, .90, .84), (.10, .13, .12), (.32, .05, .04)), ((.86, .80, .64), (.22, .10, .07), (.08, .14, .12)), ((.72, .80, .82), (.85, .84, .80), (.42, .28, .08)), ((.80, .84, .72), (.12, .16, .10), (.70, .68, .60)), ((.90, .82, .76), (.20, .20, .22), (.10, .12, .22)), ((.93, .92, .90), (.05, .06, .09), (.45, .10, .05))]
def body(M, x0, y0, x1, y1, z0, H, floors, col, g, front, lit=.6, back=True):
    """four walls with windows; front: list of openings (x0, z0, x1, z1, kind)"""
    wc, sh, dc = col; fz = z0; L, D = x1 - x0, y1 - y0
    def fill(o, a, len_, ops): 
        holes(M, o, a, len_, H * floors, [q[:4] for q in ops], 'siding', wc)
        for q in ops:
            p = np.asarray(o, float) + np.asarray(a, float) * q[0] + Z * q[1]
            if q[4] == 'w': on = g.random() < lit; put(M, window(q[2] - q[0], q[3] - q[1], int(g.integers(5)) if g.random() < .93 else 5, g.uniform(.45, 1.15) if on else 0., (2, 4) if q[3] - q[1] > 1.3 else (2, 2), sh if len(q) > 5 else None), p, a)
            elif q[4] == 'd': put(M, door(q[2] - q[0], q[3] - q[1], dc), p, a)
    fill((x0, y0, z0), X, L, front)
    side = lambda n_: [(D * (i + 1) / (n_ + 1) - .5, .95 + H * f, D * (i + 1) / (n_ + 1) + .5, 2.25 + H * f, 'w') for f in range(floors) for i in range(n_)]
    fill((x1, y0, z0), Y, D, side(2)); fill((x0, y1, z0), -Y, D, side(2)); fill((x1, y1, z0), -X, L, [(L * (i + 1) / 5 - .5, .95 + H * f, L * (i + 1) / 5 + .5, 2.25 + H * f, 'w') for f in range(floors) for i in range(4)])
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): M.box((x - .055, y - .055, z0), (x + .055, y + .055, z0 + H * floors), 'trim', step=1.2)
    M.box((x0 - .04, y0 - .04, z0 + H * floors - .22), (x1 + .04, y0 + .0, z0 + H * floors), 'trim', step=2.); M.box((x0 - .03, y0 - .03, 0), (x1 + .03, y1 + .03, z0), 'found', step=1.2, drop='z+z-'); M.box((x0 - .06, y0 - .06, z0 - .06), (x1 + .06, y1 + .06, z0 + .04), 'trim', step=2., drop='z+z-')
def house(kind=0, seed=0):
    g = np.random.default_rng(seed * 77 + kind); M = Mesh(); col = COL[(seed + kind) % len(COL)]; rc = np.array([(1, 1, 1), (.85, .80, .78), (1.1, 1.0, .9), (.75, .8, .85)][(seed * 3 + kind) % 4]); z0, H = .55, 2.75
    if kind == 0:                                                                        # low ranch house with a garage
        body(M, -6.4, 0, 3.2, 8.2, z0, H, 1, col, g, [(.9, .95, 2.5, 2.35, 'w', 1), (3.6, .0, 4.55, 2.08, 'd'), (5.6, .75, 8.4, 2.35, 'w', 1)]); gable(M, -6.4, 3.2, 0, 8.2, z0 + H, 2.0, c=rc, wc=col[0])
        M.box((-3.6, -1.75, .0), (-1.0, 0, z0 - .02), 'found', drop='z-', step=.6); [M.box((-3.0, -1.75 - .32 * (i + 1), 0), (-1.6, -1.75 - .32 * i, z0 - .02 - .18 * (i + 1)), 'concrete', drop='z-', step=.6) for i in range(2)]
        for x in (-3.45, -1.15): M.box((x - .06, -1.68, z0), (x + .06, -1.56, z0 + 2.45), 'trim')
        M.box((-3.8, -1.95, z0 + 2.45), (-.8, .1, z0 + 2.58), 'trim', step=.8); M.panel((-3.85, -2.0, z0 + 2.60), (3.1, 0, 0), (0, 2.2, .55), 'shingle', rc, .8); put(M, lantern(), (-1.62, 0, z0 + 1.95), X)
        garage(M, 3.2, 1.0, 7.2, 8.2, col, rc, g)
    elif kind == 1:                                                                      # two floors, porch along the front
        body(M, -4.6, 0, 4.6, 7.8, z0, H, 2, col, g, [(1.0, .85, 2.7, 2.35, 'w', 1), (4.1, .0, 5.05, 2.08, 'd'), (6.4, .85, 8.1, 2.35, 'w', 1)] + [(x, H + .85, x + 1.1, H + 2.25, 'w', 1) for x in (1.1, 4.05, 7.0)]); gable(M, -4.6, 4.6, 0, 7.8, z0 + 2 * H, 2.7, c=rc, wc=col[0]); porch(M, -4.6, 4.6, 2.1, z0, rc); put(M, lantern(), (-.82, 0, z0 + 1.95), X)
        M.box((3.2, 6.2, 4.), (3.9, 6.9, z0 + 2 * H + 3.6), 'brick', step=.9); M.box((3.12, 6.12, z0 + 2 * H + 3.6), (3.98, 6.98, z0 + 2 * H + 3.72), 'concrete')
    elif kind == 2:                                                                      # one and a half floors, gable to the street, garage wing
        body(M, -2.6, -1.2, 3.4, 8.0, z0, H, 1, col, g, [(1.2, .75, 4.6, 2.35, 'w', 1)]); N = Mesh(); gable(N, -1.6, 8.4, -3.9, 3.1, z0 + H, 3.2, c=rc, wc=col[0]); M.add(N, aff(Y, -X, Z, (-.1 + .1, 0, 0))); put(M, window(1.1, 1.3, 2, .8, (2, 2), col[1]), (-.15, -1.6, z0 + H + .7), X)
        body(M, -7.4, .8, -2.6, 7.4, z0, H, 1, col, g, [(.9, .95, 2.3, 2.25, 'w', 1), (3.3, .0, 4.25, 2.08, 'd')]); gable(M, -7.4, -2.6, .8, 7.4, z0 + H, 1.9, c=rc, wc=col[0]); M.box((-4.6, -.5, 0), (-2.65, .8, z0 - .02), 'found', drop='z-', step=.6); [M.box((-4.3, -.5 - .32 * (i + 1), 0), (-2.9, -.5 - .32 * i, z0 - .02 - .18 * (i + 1)), 'concrete', drop='z-') for i in range(2)]; put(M, lantern(), (-2.95, .8, z0 + 1.95), X)
    return M
def porch(M, x0, x1, d, z0, rc):
    M.box((x0, -d, .28), (x1, 0, z0 - .02), 'wood', (.62, .60, .56), step=.7); M.box((x0 + .1, -d + .1, 0), (x1 - .1, -.02, .28), 'found', drop='z-z+', step=1.); xs = np.linspace(x0 + .15, x1 - .15, 5)
    for x in xs: M.box((x - .07, -d + .05, z0), (x + .07, -d + .19, z0 + 2.4), 'trim', step=1.2); M.box((x - .10, -d + .02, z0), (x + .10, -d + .22, z0 + .18), 'trim'); M.box((x - .10, -d + .02, z0 + 2.25), (x + .10, -d + .22, z0 + 2.4), 'trim')
    for a, b in zip(xs[:-1], xs[1:]):
        if a < 0 < b or abs(a + b) < 1.2 and b - a > 2.2 and a < .4: continue
        M.box((a, -d + .08, z0 + .85), (b, -d + .16, z0 + .92), 'trim'); M.box((a, -d + .09, z0 + .10), (b, -d + .15, z0 + .15), 'trim'); [M.box((x - .018, -d + .10, z0 + .15), (x + .018, -d + .136, z0 + .85), 'trim') for x in np.arange(a + .16, b - .08, .13)]
    M.box((x0 - .1, -d - .1, z0 + 2.4), (x1 + .1, 0, z0 + 2.62), 'trim', step=1.); M.panel((x0 - .3, -d - .35, z0 + 2.60), (x1 - x0 + .6, 0, 0), (0, d + .35, .75), 'shingle', rc, .9); M.panel((x1 + .3, -d - .35, z0 + 2.58), (x0 - x1 - .6, 0, 0), (0, d + .35, .75), 'trim', step=1.)
    for i in range(3): M.box((-.9, -d - .30 * (i + 1), 0), (.9, -d - .30 * i, z0 - .02 - .14 * (i + 1)), 'concrete', drop='z-', step=.6)
def garage(M, x0, y0, x1, y1, col, rc, g):
    H = 2.55; w = x1 - x0; holes(M, (x0, y0, 0), X, w, H, [(.55, 0, w - .55, 2.15)], 'siding', col[0]); holes(M, (x1, y0, 0), Y, y1 - y0, H, [], 'siding', col[0]); holes(M, (x1, y1, 0), -X, w, H, [], 'siding', col[0]); a, b = x0 + .55, x1 - .55
    M.box((a, y0 + .06, 0), (b, y0 + .10, 2.15), 'paint', (.86, .84, .79))
    for i in range(4):
        for j in range(4): u, v = a + (b - a) * j / 4, .53 * i; M.box((u + .07, y0 + .035, v + .08), (u + (b - a) / 4 - .07, y0 + .061, v + .45), 'paint', (.88, .86, .81))
        M.box((a, y0 + .052, .53 * i - .006), (b, y0 + .064, .53 * i + .006), 'dark')
    for lo, hi in (((a - .1, y0 - .03, 0), (a, y0 + .1, 2.25)), ((b, y0 - .03, 0), (b + .1, y0 + .1, 2.25)), ((a, y0 - .03, 2.15), (b, y0 + .1, 2.25))): M.box(lo, hi, 'trim')
    put(M, lantern(), (x1 - .28, y0, 1.95), X); gable(M, x0, x1, y0, y1, H, 1.35, c=rc, wc=col[0], over=.4, end=.3)
if __name__ == '__main__':
    for k in range(3): h = house(k, 1); print(k, h.tris, h.k)
