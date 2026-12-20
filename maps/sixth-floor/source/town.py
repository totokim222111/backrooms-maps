"""The blocks of the six floors: flats, offices, old houses, terraces.  Front is -y, the ground is z = 0.  Street things are in street.py."""
import numpy as np
from kitn import *
OCHRE, GREEN, BRICK, SAND, GREY, WHITE, DARK = (.66, .44, .17), (.36, .42, .30), (.46, .24, .16), (.80, .70, .52), (.56, .55, .52), (.86, .83, .76), (.09, .085, .08)
TRIM = (.84, .82, .77)
class Wall:
    """a wall seen from outside: u to the right, z up, d outwards"""
    def __init__(s, b, o, t, rnd):
        s.b, s.o, s.t, s.n, s.g = b, np.asarray(o, float), unit(t), np.cross(unit(t), Z), rnd
        s.fr = (s.o, s.t, -s.n, Z)
    def p(s, u, z, d=0.): return s.o + s.t * u + Z * z + s.n * d
    def q(s, u0, z0, u1, z1, m, d=0., c=(1, 1, 1), t=0., uv=None):
        s.b.quad((s.p(u0, z0, d), s.p(u1, z0, d), s.p(u1, z1, d), s.p(u0, z1, d)), m, c, t, uv=uv or [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], off=(0, 0) if uv else (s.o[0] * .37 + s.o[1] * .61, 0))
    def bx(s, u0, z0, d0, u1, z1, d1, m, c=(1, 1, 1), t=0., drop=''):
        """box on the wall; drop in wall axes: x along u, y into the wall ('y+' is the side that touches it)"""
        s.b.box((u0, -d1, z0), (u1, -d0, z1), m, c, t, drop=drop, fr=s.fr)
    def hole(s, u0, z0, u1, z1, o, m, r, c=(1, 1, 1), t=1.):
        """cell with an opening o = (u0, z0, u1, z1), its four sides going r metres in"""
        a, b, e, f = o
        if b > z0 + 1e-6: s.q(u0, z0, u1, b, m, c=c, t=t)
        if f < z1 - 1e-6: s.q(u0, f, u1, z1, m, c=c, t=t)
        if a > u0 + 1e-6: s.q(u0, b, a, f, m, c=c, t=t)
        if e < u1 - 1e-6: s.q(e, b, u1, f, m, c=c, t=t)
        k, P = np.asarray(c) * .92, s.p
        s.b.quad((P(a, b), P(a, b, -r), P(a, f, -r), P(a, f)), m, k, t)
        s.b.quad((P(e, b, -r), P(e, b), P(e, f), P(e, f, -r)), m, k, t)
        s.b.quad((P(a, f, -r), P(e, f, -r), P(e, f), P(a, f)), m, k, t)
        s.b.quad((P(a, b), P(e, b), P(e, b, -r), P(a, b, -r)), m, k, t)
    def glass(s, o, cell, r, lod, split=2, fc=WHITE, kind=.5, bar=.06):
        """pane with a room behind it.  uv: place in the cell, colour: (random, how often lit, random)"""
        a, b, e, f = o; u0, z0, u1, z1 = cell; w, h = u1 - u0, z1 - z0; g = s.g.random(2)
        s.q(a, b, e, f, 'glass', d=-r, c=(g[0], kind, g[1]), uv=[((x - u0) / w, (y - z0) / h) for x, y in ((a, b), (e, b), (e, f), (a, f))])
        if lod: return
        d0, d1 = -r, -r + .05
        s.bx(a, b, d0, e, b + bar, d1, 'metal', fc, drop='y+ z-'); s.bx(a, f - bar, d0, e, f, d1, 'metal', fc, drop='y+ z+')
        s.bx(a, b + bar, d0, a + bar, f - bar, d1, 'metal', fc, drop='y+ x- z- z+'); s.bx(e - bar, b + bar, d0, e, f - bar, d1, 'metal', fc, drop='y+ x+ z- z+')
        for i in range(1, split): x = a + (e - a) * i / split; s.bx(x - bar * .6, b + bar, d0, x + bar * .6, f - bar, d1, 'metal', fc, drop='y+ z- z+')
    def window(s, u0, z0, u1, z1, w, h, sill, m, lod, split=2, r=.16, fc=WHITE, c=(1, 1, 1), t=1., blind=.12, kind=.5):
        x = (u0 + u1) / 2; o = (x - w / 2, z0 + sill, x + w / 2, z0 + sill + h)
        s.hole(u0, z0, u1, z1, o, m, r, c, t); s.glass(o, (u0, z0, u1, z1), r, lod, split, fc, kind)
        if s.g.random() < blind: k = s.g.uniform(.25, 1.); s.q(o[0] + .03, o[3] - h * k, o[2] - .03, o[3], 'metal', d=-r + .055, c=(.72, .68, .58))
        if not lod: s.bx(o[0] - .06, o[1] - .05, 0, o[2] + .06, o[1], .07, 'render', TRIM, drop='y+')
    def balcony(s, u0, z0, u1, z1, m, lod, panel, depth=1.15, style='panel', fc=WHITE, c=(1, 1, 1)):
        o = (u0 + .35, z0 + .04, u1 - .35, z0 + 2.28); s.hole(u0, z0, u1, z1, o, m, .16, c, 1.); s.glass(o, (u0, z0, u1, z1), .16, lod, 3, fc)
        a, e, G = u0 + .04, u1 - .04, s.g; s.bx(a, z0 - .2, 0, e, z0, depth, 'render', TRIM, drop='y+')
        if style in ('panel', 'solid'):
            k = dict(m='metal', c=panel, t=0.) if style == 'panel' else dict(m='render', c=(1, 1, 1), t=1.); th, lo = (.07, .06) if style == 'panel' else (.1, 0.)
            s.bx(a, z0 + lo, depth - th, e, z0 + 1., depth, **k); s.bx(a, z0 + lo, 0, a + th, z0 + 1., depth - th, drop='y+ y-', **k); s.bx(e - th, z0 + lo, 0, e, z0 + 1., depth - th, drop='y+ y-', **k)
        else:
            s.bx(a, z0 + .98, depth - .05, e, z0 + 1.03, depth, 'metal', DARK); st = .115 if not lod else .46
            for x in np.arange(a + .06, e, st): s.bx(x - .008 - .01 * lod, z0, depth - .035, x + .008 + .01 * lod, z0 + .98, depth - .018, 'metal', DARK, drop='z- z+')
        if lod: return
        if G.random() < .45: x = G.uniform(a + .2, e - .9); s.bx(x, z0 + .86, depth, x + .7, z0 + 1.02, depth + .16, 'metal', (.42, .22, .12)); leaf_tuft(s.b, s.p(x + .35, z0 + 1.05, depth + .08), .34, 9, G)
        if G.random() < .25: x = G.uniform(a + .15, e - 1.); s.bx(x, z0 + .02, .05, x + .8, z0 + .6, .38, 'metal', (.78, .76, .70)); s.q(x + .12, z0 + .1, x + .6, z0 + .52, 'metal', d=.385, c=(.12, .12, .12))
        if G.random() < .22:
            for i in range(G.integers(2, 5)):
                x = a + .3 + i * .45; lo = z0 + 1.2 - G.uniform(.1, .5); k = G.uniform(.45, .9, 3)
                s.q(x, lo, x + .4, z0 + 1.85, 'cloth', d=.7, c=k); s.b.quad([s.p(x + .4, lo, .695), s.p(x, lo, .695), s.p(x, z0 + 1.85, .695), s.p(x + .4, z0 + 1.85, .695)], 'cloth', k * .8)
    def entrance(s, u0, z0, u1, z1, m, lod, c=(1, 1, 1)):
        x = (u0 + u1) / 2; o = (x - 1.05, z0, x + 1.05, z0 + 2.35); s.hole(u0, z0, u1, z1, o, m, .5, c, 1.); s.glass(o, (u0, z0, u1, z1), .5, lod, 2, (.30, .20, .12), kind=.95, bar=.1)
        s.bx(x - 1.7, z0 + 2.5, 0, x + 1.7, z0 + 2.66, 1.4, 'render', TRIM, drop='y+')
        if lod: return
        s.bx(x + 1.25, z0 + 1.1, 0, x + 1.5, z0 + 1.6, .04, 'metal', (.5, .47, .4), drop='y+'); s.b.lathe([(0, -.08), (.09, -.06), (.12, 0)], 'lamp', 10, o=s.p(x, z0 + 2.49, .7), c=(1, .85, .55))
def leaf_tuft(b, at, r, n, g, c=None):
    for _ in range(n):
        d = unit(g.standard_normal(3) * (1, 1, .7) + (0, 0, .35)); a = unit(np.cross(d, g.standard_normal(3))); h = np.cross(a, d); p = np.asarray(at) + d * r * g.uniform(.1, .6); w = r * g.uniform(.7, 1.1)
        k = g.uniform(.75, 1.1) * np.ones(3) if c is None else np.asarray(c); card(b, p, a, h, w, -.1, .9, k, 0., unit(d * .8 + Z * .5), g)
def card(b, p, a, e, w, lo, hi, c, t, n, g):
    """one of the nine twigs on a square"""
    u0, v0 = g.integers(0, 3, 2) / 3; i = 1 / 3
    b.quad([p - a * w / 2 + e * w * lo, p + a * w / 2 + e * w * lo, p + a * w / 2 + e * w * hi, p - a * w / 2 + e * w * hi], 'leaf', c, t, uv=[(u0, v0), (u0 + i, v0), (u0 + i, v0 + i), (u0, v0 + i)], n=np.array([n] * 4))
# ------------------------------------------------ roofs
def roof_flat(b, L, D, z, lod, g, heads=1, par=.55, m='render', tank=False):
    x0, x1, y0, y1, w = -L / 2, L / 2, -D / 2, D / 2, .22; b.quad(((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)), 'roof'); kw = dict(c=(.95, .94, .9), t=.6)
    for lo, hi, d in (((x0, y0), (x1, y0 + w), 'z-'), ((x0, y1 - w), (x1, y1), 'z-'), ((x0, y0 + w), (x0 + w, y1 - w), 'z- y- y+'), ((x1 - w, y0 + w), (x1, y1 - w), 'z- y- y+')):
        b.box((*lo, z), (*hi, z + par), m, drop=d, **kw)
        if not lod: b.box((lo[0] - .04, lo[1] - .04, z + par), (hi[0] + .04, hi[1] + .04, z + par + .05), 'metal', (.45, .43, .38))
    for i in range(heads):
        x = x0 + L * (i + .5) / heads + g.uniform(-1, 1); b.box((x - 1.6, -.6, z), (x + 1.6, 3.2, z + 2.6), m, drop='z-', t=1.); b.box((x - 1.8, -.8, z + 2.6), (x + 1.8, 3.4, z + 2.75), 'render', TRIM)
        b.quad(((x - .45, -.61, z), (x + .45, -.61, z), (x + .45, -.61, z + 2.05), (x - .45, -.61, z + 2.05)), 'metal', (.34, .24, .16))
    for _ in range(int(L * D / 45)):
        x, y, k = g.uniform(x0 + 1.2, x1 - 1.2), g.uniform(y0 + 1., y1 - 1.), g.random()
        if k < .35: h = g.uniform(.8, 1.7); b.box((x - .35, y - .3, z), (x + .35, y + .3, z + h), 'render', (.75, .68, .58), drop='z-'); b.box((x - .42, y - .37, z + h), (x + .42, y + .37, z + h + .08), 'concrete')
        elif k < .6:
            if not lod: b.lathe([(.16, 0), (.16, .7), (.26, .72), (.26, .86), (0, .95)], 'metal', 8, (x, y, z), (.6, .6, .57))
        elif k < .75: b.box((x - .6, y - .45, z + .1), (x + .6, y + .45, z + .95), 'metal', (.68, .67, .62))
        elif not lod:
            h = g.uniform(2, 3.6); b.tube([(x, y, z), (x, y, z + h)], .025, 'metal', 5, DARK); b.tube([(x, y - .6, z + h - .25), (x, y + .5, z + h - .25)], .012, 'metal', 4, DARK)
            for i in range(4): b.tube([(x - .5 + .12 * i, y, z + h - .1 - i * .13), (x + .5 - .12 * i, y, z + h - .1 - i * .13)], .011, 'metal', 4, DARK)
    if tank:
        x = x0 + L * .25; b.lathe([(1.5, 1.4), (1.5, 3.6), (1.3, 3.9), (0, 4.)], 'concrete', 14, (x, 0, z)); b.lathe([(0, 1.38), (1.5, 1.4)], 'concrete', 14, (x, 0, z))
        for a in (-.9, .9):
            for c in (-.9, .9): b.box((x + a - .12, c - .12, z), (x + a + .12, c + .12, z + 1.4), 'concrete')
def roof_pitch(b, L, D, z, lod, g, rise, dorm=0, over=.45):
    x0, x1, y0, y1 = -L / 2, L / 2, -D / 2, D / 2; s = rise / (D / 2); lo = z - over * s; l = np.hypot(D / 2 + over, rise + over * s); X0, X1 = x0 - .3, x1 + .3; G = (.5, .42, .32)
    for q in (-1, 1):
        ye = q * (D / 2 + over); a = [(X0, ye, lo), (X1, ye, lo), (X1, 0, z + rise), (X0, 0, z + rise)]; uv = [(x0, 0), (x1, 0), (x1, l), (x0, l)]; o = [0, 1, 2, 3] if q < 0 else [1, 0, 3, 2]
        e = [(p[0], p[1], p[2] - .12) for p in a]; b.quad([a[i] for i in o], 'rooftile', uv=[uv[i] for i in o]); b.quad([e[i] for i in o[::-1]], 'metal', (.40, .30, .2))
        for i, j in ((0, 1), (1, 2), (3, 0)): i, j = (i, j) if q < 0 else (j, i); b.quad([e[i], e[j], a[j], a[i]], 'metal', G)
    b.quad(((x1, y0, z), (x1, y1, z), (x1, 0, z + rise)), 'render', t=1.); b.quad(((x0, y1, z), (x0, y0, z), (x0, 0, z + rise)), 'render', t=1.); nc = max(1, int(L / 8))
    for i in range(nc): x = x0 + (i + .5) * L / nc + g.uniform(-1, 1); y = g.choice([-1, 1]) * D * .12; b.box((x - .45, y - .3, z + rise * .5), (x + .45, y + .3, z + rise + 1.), 'render', (.62, .42, .32)); b.box((x - .52, y - .37, z + rise + 1.), (x + .52, y + .37, z + rise + 1.1), 'concrete')
    for q in (-1, 1):
        for i in range(dorm):
            x = x0 + (i + .5) * L / dorm; y = q * D * .33; zb = z + rise - abs(y) * s; w = Wall(b, (x - .7 if q < 0 else x + .7, y, zb), (1, 0, 0) if q < 0 else (-1, 0, 0), g); w.window(0, 0, 1.4, 1.5, .9, 1.1, .2, 'render', lod, 2, .08, blind=0); yr = q * max(abs(y) - 1.5 / s, 0); ya, yb = sorted((y, yr))
            for e, k in ((-.7, 1), (.7, -1)): t = [(x + e, y, zb), (x + e, y, zb + 1.5), (x + e, yr, zb + 1.5)]; b.quad(t if k * q > 0 else t[::-1], 'render', t=1.)
            b.box((x - .85, ya - (.2 if q < 0 else 0), zb + 1.5), (x + .85, yb + (.2 if q > 0 else 0), zb + 1.6), 'metal', (.42, .34, .28))
# ------------------------------------------------ buildings
def block(lod, nx, floors, pat, ny=3, bw=3., dw=3.6, fh=2.85, gf=3.2, seed=1, panel=OCHRE, bal='panel', roof='flat', back=None, ww=1.5, wh=1.45, heads=None, rise=4.2, dorm=0, tank=False, ground='w', wall='render', wc=(1, 1, 1)):
    """pat: one letter per bay: w window, n narrow, b balcony, l small window, s staircase, x blank, o office band"""
    b, g = Part(), np.random.default_rng(seed); L, D = nx * bw, ny * dw; top = gf + floors * fh
    def side(o, t, n, w_, P, front):
        W = Wall(b, o, t, g); ln = n * w_
        for i in range(n):
            u0, u1 = i * w_, (i + 1) * w_; k = P[i % len(P)]
            if k == 's' and front: W.entrance(u0, 0, u1, gf, wall, lod, wc)
            elif k == 'x': W.q(u0, 0, u1, gf, wall, c=wc, t=1.)
            elif ground == 'shop' and front: o_ = (u0 + .2, .35, u1 - .2, gf - .55); W.hole(u0, 0, u1, gf, o_, 'concrete', .2, (.8, .78, .74), 0.); W.glass(o_, (u0, 0, u1, gf), .2, lod, 2, DARK, kind=.9)
            elif ground == 'garage' and front: o_ = (u0 + .25, 0, u1 - .25, 2.3); W.hole(u0, 0, u1, gf, o_, wall, .25, wc); W.q(*o_, 'ribbed', d=-.25, c=(.55, .50, .38))
            else: W.window(u0, 0, u1, gf, min(ww, 1.2), 1.15, 1.2, wall, lod, c=wc)
            for f in range(floors):
                z0 = gf + f * fh; z1 = z0 + fh; a = (u0, z0, u1, z1)
                if k == 'b': W.balcony(*a, wall, lod, panel, style=bal, c=wc)
                elif k == 's': W.window(*a, 1.3, 1.9, .1, wall, lod, 2, .1, blind=0, c=wc, kind=.97)
                elif k == 'n': W.window(*a, .75, 1.25, .95, wall, lod, 1, c=wc)
                elif k == 'l': W.window(*a, .6, .6, 1.5, wall, lod, 1, c=wc)
                elif k == 'x': W.q(*a, wall, c=wc, t=1.)
                elif k == 'o': o_ = (u0, z0 + .95, u1, z0 + 2.55); W.hole(*a, o_, wall, .12, wc); W.glass(o_, a, .12, lod, 2, (.5, .48, .42), kind=.75); W.q(u0 + .06, z0 + .1, u1 - .06, z0 + .85, 'metal', d=.03, c=panel)
                else: W.window(*a, ww, wh, .9, wall, lod, c=wc)
        if lod: return
        for f in range(floors): z = gf + f * fh; W.bx(0, z - .09, 0, ln, z + .04, .035, 'render', TRIM, drop='y+')
        for u in np.arange(bw * 2, ln - 1, bw * 4): b.tube([W.p(u, .2, .07), W.p(u, top, .07)], .05, 'metal', 6, (.50, .46, .38), caps=False)
    pb = back or pat.replace('s', 'w'); e = ('xnx' if ny == 3 else 'xwwx') if ny < 5 else pat
    side((-L / 2, -D / 2, 0), (1, 0, 0), nx, bw, pat, True); side((L / 2, D / 2, 0), (-1, 0, 0), nx, bw, pb, False); side((L / 2, -D / 2, 0), (0, 1, 0), ny, dw, e, False); side((-L / 2, D / 2, 0), (0, -1, 0), ny, dw, e, False)
    if roof == 'flat': roof_flat(b, L, D, top, lod, g, heads or max(1, pat.count('s') * nx // len(pat)), tank=tank, m=wall)
    else: roof_pitch(b, L, D, top, lod, g, rise, dorm)
    return b
def access(lod, nx=10, floors=6, seed=5, bw=3.6, fh=2.8):
    """flats reached by open walkways, with a staircase tower at one end"""
    b, g = Part(), np.random.default_rng(seed); L, D, top = nx * bw, 9., fh * floors; W = Wall(b, (-L / 2, -D / 2, 0), (1, 0, 0), g); doors = [OCHRE, BRICK, GREEN, (.2, .28, .36), (.5, .42, .3)]
    for f in range(floors):
        z0, z1 = f * fh, (f + 1) * fh
        for i in range(nx):
            u0 = i * bw; um = u0 + 1.25; o = (u0 + .2, z0 + .03, u0 + 1.1, z0 + 2.1); W.hole(u0, z0, um, z1, o, 'render', .1); W.q(*o, 'metal', d=-.1, c=doors[g.integers(5)]); W.window(um, z0, u0 + bw, z1, 1.6, 1.15, 1., 'render', lod, 2)
            if not lod: b.lathe([(0, -.06), (.08, -.05), (.1, 0)], 'lamp', 8, W.p(u0 + .65, z1 - .22, .8), (1, .85, .55)); W.q(u0 + .5, z0 + 1.5, u0 + .8, z0 + 1.62, 'metal', d=-.09, c=(.75, .62, .3))
        if f: W.bx(0, z0 - .22, 0, L, z0, 1.5, 'concrete', drop='y+'); W.bx(0, z0, 1.42, L, z0 + 1.05, 1.5, 'render', t=1.)
    W.bx(0, top - .22, 0, L, top, 1.6, 'concrete', drop='y+'); Q = Wall(b, (L / 2, D / 2, 0), (-1, 0, 0), g)
    for i in range(nx // 2 + 1): W.bx(i * bw * 2 - .12, 0, 1.2, i * bw * 2 + .12, top, 1.44, 'concrete')
    for f in range(floors):
        for i in range(nx):
            a = (i * bw, f * fh, (i + 1) * bw, (f + 1) * fh)
            if i % 2 and f: Q.balcony(*a, 'render', lod, OCHRE)
            else: Q.window(*a, 1.7, 1.3, .9, 'render', lod)
    for o, t in (((L / 2, -D / 2, 0), (0, 1, 0)), ((-L / 2, D / 2, 0), (0, -1, 0))): Wall(b, o, t, g).q(0, 0, D, top, 'render', t=1.)
    roof_flat(b, L, D, top, lod, g, 1); x = L / 2 + 1.9; b.box((x - 1.9, -D / 2 - 1.5, 0), (x + 1.9, -D / 2 + 3.5, top + 2.8), 'concrete', drop='z-'); S = Wall(b, (x - 1.9, -D / 2 - 1.52, 0), (1, 0, 0), g)
    for f in range(1, floors + 1): S.glass((.5, f * fh + .6, 3.3, f * fh + 2.5), (0, f * fh, 3.8, (f + 1) * fh), -.005, lod, 3, DARK, kind=.97)
    return b
def terraces(lod, nx=9, floors=6, seed=6, bw=3.4, fh=2.9, step=2.2):
    """every storey stands back behind the garden of the one above"""
    b, g = Part(), np.random.default_rng(seed); L = nx * bw; D = 8. + floors * step
    for f in range(floors):
        y, z = -D / 2 + f * step, f * fh; W = Wall(b, (-L / 2, y, z), (1, 0, 0), g)
        for i in range(nx): o = (i * bw + .3, .05, (i + 1) * bw - .3, 2.35); W.hole(i * bw, 0, (i + 1) * bw, fh, o, 'concrete', .3, t=.4); W.glass(o, (i * bw, 0, (i + 1) * bw, fh), .3, lod, 3, DARK)
        for e, t in ((1, (0, 1, 0)), (-1, (0, -1, 0))): Wall(b, (e * L / 2, y if e > 0 else D / 2, z), t, g).q(0, 0, D / 2 - y, fh, 'concrete', t=.4)
        if f == floors - 1: continue
        b.quad(((-L / 2, y, z + fh), (L / 2, y, z + fh), (L / 2, y + step, z + fh), (-L / 2, y + step, z + fh)), 'paving'); W.bx(0, fh - .25, 0, L, fh + .95, .18, 'concrete', t=.4)
        for i in range(nx + 1): W.bx(i * bw - .08, fh, -step, i * bw + .08, fh + 1.5, 0, 'concrete', t=.4, drop='z-')
        for u in np.arange(.8, L, 1.3 if not lod else 2.6):
            if g.random() < .75: leaf_tuft(b, W.p(u, fh + 1., .1), .55, 5 if lod else 14, g)
    B = Wall(b, (L / 2, D / 2, 0), (-1, 0, 0), g); m = Part()
    for f in range(floors):
        for i in range(nx): B.window(i * bw, f * fh, (i + 1) * bw, (f + 1) * fh, 1.2, 1.2, 1., 'concrete', lod, t=.4)
    y = D / 2 - (8. + step) / 2; roof_flat(m, L, 8. + step, fh * floors, lod, g, 1, m='concrete'); return b.add(m, move(0, y))
def house(lod, seed=1, L=9., D=7.5, floors=1, rise=3.2):
    b, g, nx = Part(), np.random.default_rng(seed), 3; h = 2.9 * floors + .4; doors = [(.30, .16, .1), (.2, .28, .24), (.42, .33, .18)]
    for o, t, n, w in (((-L / 2, -D / 2, 0), (1, 0, 0), nx, L / nx), ((L / 2, D / 2, 0), (-1, 0, 0), nx, L / nx), ((L / 2, -D / 2, 0), (0, 1, 0), 2, D / 2), ((-L / 2, D / 2, 0), (0, -1, 0), 2, D / 2)):
        W = Wall(b, o, t, g)
        for i in range(n):
            for f in range(floors):
                z0, z1 = f * 2.9 + (.4 if f else 0), (f + 1) * 2.9 + .4; x = (i + .5) * w; s0 = .9 if f else 1.3
                if t == (1, 0, 0) and i == 1 and not f: q = (x - .5, .4, x + .5, 2.5); W.hole(i * w, 0, (i + 1) * w, z1, q, 'render', .12); W.q(*q, 'metal', d=-.12, c=doors[g.integers(3)]); continue
                W.window(i * w, z0, (i + 1) * w, z1, 1.25, 1.3, s0, 'render', lod, 2, .1, blind=.05, kind=.6)
                if not lod: [W.bx(x + a, z0 + s0, 0, x + a + .42, z0 + s0 + 1.3, .04, 'ribbed', [(.22, .30, .24), (.40, .22, .14), (.32, .30, .27)][seed % 3], drop='y+') for a in (-1.07, .65)]
        if not lod: W.bx(0, 0, 0, n * w, .4, .05, 'concrete', (.7, .66, .6), drop='y+ z-')
    roof_pitch(b, L, D, h, lod, g, rise, 1 if floors == 1 else 0); y = -D / 2; b.box((-1.5, y - 1.6, 0), (1.5, y, .4), 'concrete', drop='z- y+'); b.box((-1.1, y - 2., 0), (1.1, y - 1.6, .2), 'concrete', drop='z- y+')
    for x in (-1.35, 1.35): b.box((x - .06, y - 1.5, .4), (x + .06, y - 1.38, 2.7), 'metal', WHITE)
    b.quad(((-1.7, y - 1.75, 2.65), (1.7, y - 1.75, 2.65), (1.7, y, 3.1), (-1.7, y, 3.1)), 'rooftile'); b.quad(((-1.7, y, 3.04), (1.7, y, 3.04), (1.7, y - 1.75, 2.59), (-1.7, y - 1.75, 2.59)), 'metal', WHITE); b.lathe([(0, -.1), (.1, -.06), (.1, .04), (0, .08)], 'lamp', 10, (0, y - .3, 2.6), (1, .82, .5)); return b
def garages(lod, n=6):
    b = Part(); L = n * 3.; b.box((-L / 2, -3, 0), (L / 2, 3, 2.7), 'render', drop='z- z+', t=.5); b.quad(((-L / 2 - .1, -3.1, 2.7), (L / 2 + .1, -3.1, 2.7), (L / 2 + .1, 3.1, 2.7), (-L / 2 - .1, 3.1, 2.7)), 'roof'); b.box((-L / 2 - .1, -3.15, 2.55), (L / 2 + .1, -3., 2.75), 'metal', (.45, .42, .36))
    for i in range(n): x = -L / 2 + i * 3 + .2; b.quad(((x, -3.02, 0), (x + 2.6, -3.02, 0), (x + 2.6, -3.02, 2.2), (x, -3.02, 2.2)), 'ribbed', [(.55, .5, .38), (.38, .42, .33), (.5, .3, .2)][i * 7 % 3])
    return b
BLOCKS = dict(
    flats_a=lambda l: block(l, 8, 5, 'wbswbwbs', seed=11), flats_b=lambda l: block(l, 12, 4, 'bwsw', seed=12, panel=GREEN, ground='garage'),
    flats_c=lambda l: block(l, 6, 7, 'bwwbsw', ny=4, seed=13, bal='solid', tank=True), flats_d=lambda l: block(l, 10, 6, 'wwbsbww', seed=14, bal='rail'),
    tower_a=lambda l: block(l, 5, 14, 'bwswb', ny=5, dw=3., seed=15, bal='solid', heads=1, tank=True), tower_b=lambda l: block(l, 6, 11, 'o', ny=5, dw=3., seed=16, panel=(.52, .46, .36), wall='concrete', wc=(.96, .95, .92), ground='shop', heads=1),
    office_a=lambda l: block(l, 9, 6, 'o', ny=4, seed=17, ground='shop', heads=2), office_b=lambda l: block(l, 14, 4, 'ooooxoooo', ny=4, seed=18, panel=GREEN, wall='concrete', ground='shop', heads=2),
    old_a=lambda l: block(l, 6, 3, 'wws', seed=19, roof='pitch', dorm=3, fh=3.1, ww=1.1, wh=1.7, ground='shop'), old_b=lambda l: block(l, 9, 2, 'wswww', seed=20, roof='pitch', dorm=4, fh=3.1, ww=1.1, wh=1.6, rise=4.6), old_c=lambda l: block(l, 5, 4, 'wwsww', seed=21, roof='pitch', fh=3.1, ww=1.15, wh=1.7, rise=4.8, dorm=2),
    access=access, terraces=terraces, garages=garages, house_a=lambda l: house(l, 1), house_b=lambda l: house(l, 2, 8., 7., 2, 2.8), house_c=lambda l: house(l, 3, 11., 7., 1, 3.4))
