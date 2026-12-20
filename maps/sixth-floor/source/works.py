"""The single buildings: the house that was cut open, the window of floor 4, the lift tower and its arm, the cab, the jetty."""
import numpy as np
from dim import *
from kitn import *
from town import Wall, roof_flat, WHITE, TRIM
from hall import troffer, desk, chair, armchair, sofa, table, floorlamp, door, picture, sconce, plant, clock, sheet, rail, WARM
def house():
    """ring coordinates (s = x, y, h).  three storeys of yellow rooms, the whole front sliced off at y = -24"""
    b, g = Part(), np.random.default_rng(4); x0, x1, y0, y1, fh = HOUSE['x0'], HOUSE['x1'], HOUSE['y0'], HOUSE['y1'], HOUSE['fh']; n = HOUSE['floors']; cx = CORR['x']; h = CORR['h']; base = .16; w = .16
    cols = [x0 + .25, 74.6, cx - 1.5, cx + 1.5, 85.4, x1 - .25]; lamps = []
    for f in range(n):
        z = base + f * fh
        b.quad(((x0, y1, z - .5 if f else 0), (x1, y1, z - .5 if f else 0), (x1, y1, z), (x0, y1, z)), 'concrete', (.95, .92, .86)); b.quad(((x1, y1, z + h), (x0, y1, z + h), (x0, y1, z + fh - .5), (x1, y1, z + fh - .5))[::-1], 'drywall')
        for i, (a, c) in enumerate(zip(cols, cols[1:])):
            depth = 17. if i == 2 else [5.2, 4.4, 0, 5.6, 4.6][i] + (f % 2) * .8; yb = y1 - depth; a_, c_ = a + w / 2, c - w / 2; m = 'wallpaper'; tn = [(1, 1, 1), (.96, .98, .9), (1, 1, 1), (1.02, .95, .9), (.93, 1., .96)][(i + f) % 5]
            b.quad(((a_, yb, z), (c_, yb, z), (c_, y1, z), (a_, y1, z)), 'carpet'); b.quad(((a_, y1, z + h), (c_, y1, z + h), (c_, yb, z + h), (a_, yb, z + h)), 'ctile'); b.quad(((a_, y1, z), (a_, y1, z + h), (a_, yb, z + h), (a_, yb, z)), m, tn); b.quad(((c_, yb, z), (c_, yb, z + h), (c_, y1, z + h), (c_, y1, z)), m, tn)
            if i != 2 or f: b.quad(((c_, yb, z), (a_, yb, z), (a_, yb, z + h), (c_, yb, z + h)), m, tn)
            for e, q in ((a_, 1), (c_, -1)): b.box((min(e, e + q * .014), yb, z), (max(e, e + q * .014), y1, z + .10), 'plain', (.80, .74, .56), drop='z-')
            b.box((a - w / 2, y1 - .012, z), (a + w / 2, y1, z + h), 'drywall', (1.1, 1.08, 1.), drop='y-'); [b.box((a + e - .018, y1 - .03, z), (a + e + .018, y1 + .02, z + h), 'wood') for e in (-.04, .04)]
            ys = np.arange(y1 - 1.6, yb + .8, -3.); kx = (a + c) / 2
            for y in ys: troffer(b, move(kx, y, z + h - .012) @ np.diag([1., -1., -1., 1.]), .6, 1.2); lamps.append((kx, y, z + h - .02))
            if i == 2 and f == 0: continue
            P = lambda x, y, a=0.: move(x, y, z) @ rot(a); back = yb
            k = (i * 2 + f * 3) % 6
            if k == 0: desk(b, P(kx - .4, back + .5, 180)); chair(b, P(kx - .4, back + 1.35, 10)); picture(b, move(kx + 1., back + .001, z + 1.6) @ rot(180), .8, .6)
            elif k == 1: sofa(b, P(kx, back + .55, 180), (1.6, 2.2, 1.6)); table(b, P(kx, back + 1.7)); floorlamp(b, P(kx + 1.5, back + .5)); picture(b, move(kx, back + .001, z + 1.7) @ rot(180), 1.3, .8)
            elif k == 2: [chair(b, P(a + .6 + j * .62, back + .4, 180)) for j in range(5)]; clock(b, move(kx, back + .001, z + 2.1) @ rot(180), .2)
            elif k == 3: door(b, move(kx, back + .001, z) @ rot(180)); plant(b, P(kx + 1.2, back + .5), 1., 3)
            elif k == 4: armchair(b, P(kx - .7, back + .8, 160), (1, 1, 1)); floorlamp(b, P(kx + .3, back + .5)); picture(b, move(kx - .7, back + .001, z + 1.7) @ rot(180), .7, .9)
            else: door(b, move(kx - .7, back + .001, z) @ rot(180), c=(.8, .9, .7)); door(b, move(kx + .7, back + .001, z) @ rot(180), c=(.8, .9, .7)); chair(b, P(a + .5, y1 - 1.4, 70))
        a = cols[-1]; b.box((a - w / 2, y1 - .012, z), (a + w / 2, y1, z + h), 'drywall', (1.1, 1.08, 1.), drop='y-')
        # rubble line, cables and pipes hanging out of the cut
        for _ in range(16): x = g.uniform(x0 + .3, x1 - .3); p = [np.array([x, y1 - .05, z + h + g.uniform(.05, .35)])]; [p.append(p[-1] + np.array([g.normal(0, .05), g.uniform(.02, .14) / (j + 1), -g.uniform(.05, .22)])) for j in range(4)]; b.tube(p, .010 if g.random() < .7 else .022, 'metal', 5, [(.08, .08, .08), (.55, .50, .42), (.5, .2, .1)][g.integers(3)])
    # the dark turn at the far end of the corridor
    z = base; b.quad(((cx - 1.42, y0 + .0, z), (cx + 1.42, y0, z), (cx + 1.42, y0, z + h), (cx - 1.42, y0, z + h))[::-1], 'wallpaper'); door(b, move(cx, y0 + .002, z) @ rot(180), c=(.9, .9, .8))
    # shell: side walls, back, roof, the wall left and right of the cut
    top = base + n * fh; o, t = (x0, y0, 0), top
    for p, d, l in (((x1, y0, 0), (0, 1, 0), y1 - y0), ((x0, y1, 0), (0, -1, 0), y1 - y0), ((x1, y1 - .02, 0), (-1, 0, 0), 0), ((x0, y0, 0), (1, 0, 0), x1 - x0)):
        if not l: continue
        W = Wall(b, p, d, g); m = max(1, round(l / 3.2)); u = l / m
        for i in range(m):
            for f in range(n): W.window(i * u, base * (f > 0) + f * fh, (i + 1) * u, base + (f + 1) * fh, 1.3, 1.45, 1., 'render', 0, 2, c=(.80, .62, .36), t=0.)
    L_, D = x1 - x0, y1 - y0; r = Part(); roof_flat(r, L_, D, 0, 0, g, 1, m='concrete'); b.add(r, move((x0 + x1) / 2, (y0 + y1) / 2, top)); b.quad(((x0, y1, top - .5), (x1, y1, top - .5), (x1, y1, top), (x0, y1, top)), 'concrete'); b.quad(((x0, y1, 0), (x0 + .25, y1, 0), (x0 + .25, y1, top), (x0, y1, top)), 'concrete'); b.quad(((x1 - .25, y1, 0), (x1, y1, 0), (x1, y1, top), (x1 - .25, y1, top)), 'concrete')
    b.quad(((cx - 1.42, y1, base), (cx + 1.42, y1, base), (cx + 1.42, y1 + 1.1, .16), (cx - 1.42, y1 + 1.1, .16)), 'concrete'); return b, lamps
def giant_window():
    """world coordinates; the opening is in the ground of floor 4 (y = +H). like the window of a room, for someone two hundred times as big"""
    b, w = Part(), WIN; x0, x1, z0, z1, t, d = w['x0'], w['x1'], w['z0'], w['z1'], w['t'], w['d']; nx, nz = w['nx'], w['nz']; c = (.86, .80, .64); k = dict(m='plain', c=c)
    r = .03          # the frame stands a little inside the opening, so that no two faces share a plane
    for a0, e0, a1, e1 in ((x0 - 3, z0 - 3, x0 + r, z1 + 3), (x1 - r, z0 - 3, x1 + 3, z1 + 3), (x0 + r, z1 - r, x1 - r, z1 + 3), (x0 + r, z0 - 3, x1 - r, z0 + r)): b.box((a0, H - .9, e0), (a1, H + d, e1), off=(0, 0), **k); b.box((a0 + .5, H - 1.4, e0 + .5), (a1 - .5, H - .9, e1 - .5), **k)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(1, nx): x = x0 + i * dx; s = t if i == nx // 2 else t * .55; b.box((x - s / 2, H + .6, z0), (x + s / 2, H + d - .6, z1), **k); b.box((x - s * .32, H + .1, z0), (x + s * .32, H + .6, z1), **k)
    for j in range(1, nz): z = z0 + j * dz; s = t * .55; b.box((x0, H + .8, z - s / 2), (x1, H + d - .8, z + s / 2), **k); b.box((x0, H + .3, z - s * .3), (x1, H + .8, z + s * .3), **k)
    for i in range(nx):
        for j in range(nz):
            X0, Z0 = x0 + i * dx, z0 + j * dz
            for a in (1, 2, 3): b.box((X0 + a * dx / 4 - .16, H + 1.6, Z0), (X0 + a * dx / 4 + .16, H + 2.4, Z0 + dz), 'metal', (.46, .42, .34))
            for a in (1, 2, 3, 4): b.box((X0, H + 1.7, Z0 + a * dz / 5 - .13), (X0 + dx, H + 2.3, Z0 + a * dz / 5 + .13), 'metal', (.46, .42, .34))
    # the handle on the middle bar: as long as a tram
    x = (x0 + x1) / 2; z = -118 + 60.; ax = (X, Z, -Y); b.lathe([(1.5, 0), (1.5, .5), (1.2, .7), (.7, .8), (.7, 2.2), (0, 2.3)], 'brass', 28, (x, H + .1, z), ax=ax); b.tube([(x, H - 1.6, z), (x, H - 2.0, z - 1.5), (x, H - 2.1, z - 7.), (x, H - 1.9, z - 12.)], np.array([.62, .62, .55, .42]), 'brass', 16); return b
def truss(n, a=6., s=4.):
    """lattice tower: n storeys of s metres going up z, a metres wide, centred"""
    b = Part(); h = a / 2; P = [(-h, -h), (h, -h), (h, h), (-h, h)]; st = dict(m='metal', c=(.34, .30, .22))
    for x, y in P: b.box((x - .16, y - .16, 0), (x + .16, y + .16, n * s), drop='z- z+', **st)
    for k in range(n):
        z = k * s
        for (x, y), (p, q) in zip(P, P[1:] + P[:1]):
            lo, hi = (min(x, p) - .1, min(y, q) - .1, z - .12), (max(x, p) + .1, max(y, q) + .1, z + .12); b.box(lo, hi, **st); e = 1 if k % 2 else 0; A, B = ((x, y, z), (p, q, z + s)) if e else ((p, q, z), (x, y, z + s)); b.tube([A, B], .06, 'metal', 5, (.34, .30, .22), caps=False)
        b.quad(((-h + .8, -h + .8, z + .02), (h - .8, -h + .8, z + .02), (h - .8, h - .8, z + .02), (-h + .8, h - .8, z + .02)), 'steel', (.55, .52, .46)); b.quad(((-h + .8, h - .8, z - .02), (h - .8, h - .8, z - .02), (h - .8, -h + .8, z - .02), (-h + .8, -h + .8, z - .02)), 'steel', (.5, .48, .42))
        b.box((-.10, -.10, z + s / 2 - .25), (.10, .10, z + s / 2 + .25), 'lamp', WARM) if k % 2 else None
    return b
def rails(l, g=1.0): b = Part(); [b.box((x - .07, -.07, 0), (x + .07, .07, l), 'steel', (.7, .68, .62)) for x in (-g, g)]; return b
def tower():
    """world coordinates: lattice from floor 1 up to floor 6, and the arm that reaches over to the hall on floor 2"""
    b = Part(); x, y = LIFT['x'], TOWER['y']; n = int(2 * H / TOWER['storey']); b.add(truss(n), move(x, y, -H)); b.add(rails(2 * H - 4.), move(x, y + 3.45, -H + 1.)); z = LIFT['z']
    L0, L1 = x + 3., H - 24. - .5; l = L1 - L0; m = int(l / 4.); B = np.eye(4); B[:3, :3] = np.stack([Z, Y, -X], 1) @ np.diag([1, 1, 1]); B[:3, 0] = Z; B[:3, 1] = -Y; B[:3, 2] = X; B[:3, 3] = (L0, y + .6, z); k = np.linalg.det(B[:3, :3]); B[:3, 1] *= np.sign(k); b.add(truss(m, 3.6, l / m), B); r = rails(l + 3.4); C = np.array(B); C[:3, 3] = (L0 - 3.4, y + .6 + 2.1, z); b.add(r, C); b.box((x - 4.2, y - 4.2, -H + .1), (x + 4.2, y + 3.2, -H + .6), 'concrete', drop='z-'); b.box((x - 4.2, y - 4.2, H - .6), (x + 4.2, y + 3.2, H - .1), 'concrete'); return b
def cab():
    """lift cab, own coordinates: floor at z = 0, centre at (0, 0), door on -y and on +y side a window too"""
    b = Part(); w, d, h = LIFT['cab']; x, y = w / 2, d / 2; br = dict(m='brass'); b.box((-x, -y, -.14), (x, y, 0), 'walnut', drop='z+'); b.quad(((-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)), 'carpet'); b.box((-x, -y, h), (x, y, h + .14), 'walnut', drop='z-'); b.quad(((-x, y, h), (x, y, h), (x, -y, h), (-x, -y, h)), 'plain', (.86, .80, .62))
    for px in (-x, x):
        for py in (-y, y): b.box((px - .035, py - .035, 0), (px + .035, py + .035, h), **br)
    for q in (-1, 1): b.box((q * x - .02, -y, .85), (q * x + .02, y, .90), **br); b.box((q * x - .015, -.02, 0), (q * x + .015, .02, h), **br)
    for q in (-1, 1): b.quad(((q * x, -q * y, 0), (q * x, q * y, 0), (q * x, q * y, h), (q * x, -q * y, h)), 'pane'); b.box((q * x - .02, -y, 0), (q * x + .02, y, .22), 'walnut')
    for q in (-1, 1):
        b.box((-x, q * y - .02, h - .20), (x, q * y + .02, h), 'walnut')
        for e in (-1, 1): b.box((e * .80 - .02, q * y - .025, 0), (e * .80 + .02, q * y + .025, h - .2), **br); u0, u1 = sorted((e * .82, e * (x - .035))); b.quad(((u0, q * y, 0), (u1, q * y, 0), (u1, q * y, h - .2), (u0, q * y, h - .2)), 'pane')
    b.lathe([(.32, h - .02), (.30, h - .05), (0, h - .06)], 'shade', 24, c=(1, .84, .58))
    # six buttons
    b.box((x - .20, y - .05, 1.02), (x - .06, y - .03, 1.52), 'brass'); [b.lathe([(.020, 0), (.018, .012), (0, .013)], 'lamp' if i == 5 else 'plain', 12, (x - .13, y - .052, 1.08 + i * .075), (1, .7, .35) if i == 5 else (.9, .87, .76), ax=(X, Z, -Y)) for i in range(6)]
    seg = dict(a=((-1, 2), (1, 2)), g=((-1, 0), (1, 0)), d=((-1, -2), (1, -2)), f=((-1, 2), (-1, 0)), b=((1, 2), (1, 0)), e=((-1, 0), (-1, -2)), c=((1, 0), (1, -2)))          # engraved numbers
    for i, k in enumerate(['bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc']):
        for q in k: (p0, r0), (p1, r1) = seg[q]; u0, u1 = sorted((p0, p1)); w0, w1 = sorted((r0, r1)); cx, cz = x - .178, 1.08 + i * .075; b.box((cx + u0 * .0055 - .0014, y - .0512, cz + w0 * .0055 - .0014), (cx + u1 * .0055 + .0014, y - .0496, cz + w1 * .0055 + .0014), 'plain', (.05, .04, .03))
    return b
def cabdoor():
    """one leaf, hinge side at x = 0, 0.8 m wide"""
    b = Part(); h = LIFT['cab'][2] - .2; b.quad(((0, 0, .02), (.8, 0, .02), (.8, 0, h), (0, 0, h)), 'pane'); [b.box((x0, -.014, .01), (x1, .014, h - .01), 'brass') for x0, x1 in ((0, .03), (.77, .80))]; [b.box((.03, -.012, z0), (.77, .012, z1), 'brass') for z0, z1 in ((.01, .16), (h - .07, h - .01))]; return b
def jetty():
    """ring coordinates, floor 6: where the lift arrives"""
    b = Part(); s = 2 * SIDE - LIFT['x']; b.box((s - 8, -32, -3), (s + 8, -16, .14), 'concrete', drop='z- z+'); b.quad(((s - 8, -32, .14), (s + 8, -32, .14), (s + 8, -16, .14), (s - 8, -16, .14)), 'wood', (.72, .66, .56)); [rail(b, p, q, gap=2.) for p, q in (((s - 7.9, -31.9, .14), (s + 7.9, -31.9, .14)), ((s - 7.9, -31.9, .14), (s - 7.9, -16, .14)), ((s + 7.9, -31.9, .14), (s + 7.9, -16, .14)))]; return b
def bend(p, n=None):
    """a Part given in ring coordinates -> world"""
    o = Part(); Q_ = np.asarray(p.P); s = Q_.shape; w, a = ring_xyz(Q_[..., 0].ravel(), Q_[..., 1].ravel(), Q_[..., 2].ravel()); w = w.reshape(s); a = a.reshape(s[:2]); o.U, o.C, o.M = p.U, p.C, p.M; o.P = list(w)
    for i, m in enumerate(p.S):
        if m is None: o.S.append(None); continue
        c, t = np.cos(a[i]), np.sin(a[i]); m = np.asarray(m, float); o.S.append(np.stack([m[:, 0] * c - m[:, 2] * t, m[:, 1], m[:, 0] * t + m[:, 2] * c], 1))
    return o
def hall_world(p):
    """hall coordinates -> world"""
    M = np.eye(4); M[:3, :3] = np.stack([Z, Y, -X], 1); M[:3, 3] = (H + HALL['street'], HALL['y0'], -F + HALL['s0'] - S2); return Part().add(p, M), M
if __name__ == '__main__':
    for n, p in dict(house=house()[0], window=giant_window(), tower=tower(), cab=cab(), jetty=jetty()).items(): a = p.arrays(); q = np.concatenate([x[0] for x in a.values()]); print(n, p.tris, q.min(0).round(1), q.max(0).round(1))
    _, M = hall_world(Part()); print(np.linalg.det(M[:3, :3]), (M @ np.array([3, 30, 12, 1])).round(2), LIFT)
