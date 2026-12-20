"""python build.py     every surface as a grid of points with two uv sets, every contour as a line -> data/geo.npz, data/geo.json
A panel is a rectangle (or a curled sheet) of points.  uv0 is metres on the wall, uv1 its place on the light sheet of its group.  Nothing here knows about pictures."""
import json, pathlib, numpy as np
import dim
from dim import *
ROOT = pathlib.Path(__file__).resolve().parent
PAN, INK, LAMPS, COLL = [], [], [], []
V3 = lambda *a: np.array(a, float)
MAT = ['wall', 'carpet', 'ceil', 'lens', 'base', 'metal', 'door', 'frame', 'paper', 'dark', 'plate', 'peel']                     # order = material number
SHEET = dict(hall=4096, corr=2048, room=1024, slab=1024, door=512)                                                                     # light sheets
DENS = dict(wall=26., carpet=20., ceil=11., lens=2., base=16., metal=6., door=60., frame=30., paper=8., dark=4., plate=12., peel=30.)


def uvof(P, n):
    """metres on the wall, continuous over panels that lie in one plane"""
    a = int(np.argmax(abs(n))); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    if a == 0: return np.stack([y * (1 if n[0] > 0 else -1), z], -1)
    return np.stack([x * (-1 if n[1] > 0 else 1), z], -1) if a == 1 else np.stack([x, y], -1)


def panel(g, piece, mat, o, a, b, step=1.2, dens=None, uv=None, warp=None):
    """rectangle at corner o spanned by a and b; its front is the side of a x b"""
    o, a, b = V3(*o), V3(*a), V3(*b); la, lb = np.linalg.norm(a), np.linalg.norm(b)
    if la < 1e-6 or lb < 1e-6: return
    nu, nv = max(int(np.ceil(la / step - 1e-6)), 1) + 1, max(int(np.ceil(lb / step - 1e-6)), 1) + 1
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = o + u[..., None] * a + v[..., None] * b; n = np.cross(a, b); n /= np.linalg.norm(n)
    if uv is None: U = uvof(P, n)
    elif uv == 'own': U = np.stack([u * la, v * lb], -1)
    else: U = np.array(uv[:2]) + np.stack([u, v], -1) * (np.array(uv[2:]) - np.array(uv[:2]))
    N = np.broadcast_to(n, P.shape)
    if warp is not None: P, N = warp(P, u, v)
    PAN.append(dict(g=g, piece=piece, m=MAT.index(mat), P=P, N=N, U=U, size=(la, lb), d=dens or DENS[mat]))


def ink(g, piece, a, b, w=1.): INK.append((g, piece, a, b, w))


def vwall(g, p, axis, at, lo, hi, side, z0=BASE, z1=H, mat='wall', step=1.2, base=True, lines='tbv', **k):
    """axis 'x': the wall stands at x = at and runs along y from lo to hi; side is the direction it looks to"""
    e = V3(0, 1, 0) if axis == 'x' else V3(1, 0, 0); n = V3(side, 0, 0) if axis == 'x' else V3(0, side, 0); o = V3(at, lo, 0) if axis == 'x' else V3(lo, at, 0); L = hi - lo
    if np.dot(np.cross(e, V3(0, 0, 1)), n) < 0: o, e = o + e * L, -e
    panel(g, p, mat, o + V3(0, 0, z0), e * L, V3(0, 0, z1 - z0), step=step, **k)
    if base:
        t = .014; b = o + n * t
        panel(g, p, 'base', b, e * L, V3(0, 0, BASE - .012), step=step); panel(g, p, 'base', b + V3(0, 0, BASE - .012), e * L, -n * t + V3(0, 0, .012), step=step)
        if 'b' in lines: ink(g, p, b + V3(0, 0, BASE - .004), b + e * L + V3(0, 0, BASE - .004), .8); ink(g, p, b, b + e * L, 1.)
    elif 'b' in lines: ink(g, p, o + V3(0, 0, z0), o + e * L + V3(0, 0, z0), 1.)
    if 't' in lines: ink(g, p, o + V3(0, 0, z1), o + e * L + V3(0, 0, z1), 1.1)
    if 'v' in lines: ink(g, p, o + V3(0, 0, 0), o + V3(0, 0, z1), 1.2); ink(g, p, o + e * L, o + e * L + V3(0, 0, z1), 1.2)


def block(g, p, x0, x1, y0, y1, step=1.2, hole=None, **k):
    """a free standing piece of wall, papered on all sides. hole: (x centre, width, height) of a doorway through its y faces"""
    for s, at in ((-1, x0), (1, x1)): vwall(g, p, 'x', at, y0, y1, s, step=step, lines='tbv', **k)
    for s, at in ((-1, y0), (1, y1)):
        if not hole: vwall(g, p, 'y', at, x0, x1, s, step=step, lines='tb', **k); continue
        c, w, h = hole
        vwall(g, p, 'y', at, x0, c - w / 2, s, step=step, lines='tb', **k); vwall(g, p, 'y', at, c + w / 2, x1, s, step=step, lines='tb', **k); vwall(g, p, 'y', at, c - w / 2, c + w / 2, s, z0=h, step=step, base=False, lines='t', **k)
    COLL.append((g, (x0, y0, 0), (x1, y1, H)))


def lamp(g, p, x, y, z, on=1.):
    """a recessed fluorescent panel, long side along y: lip, four sides, lens"""
    a, b, d, i = LAMP[0] / 2, LAMP[1] / 2, .035, .022
    panel(g, p, 'lens', (x - a + i, y + b - i, z + d), (2 * (a - i), 0, 0), (0, -2 * (b - i), 0), step=9, uv=(0, 0, 1, 1) if on else (0, 2, 1, 3))
    for o, e in (((x - a, y - b), (2 * a, 0)), ((x + a, y - b), (0, 2 * b)), ((x + a, y + b), (-2 * a, 0)), ((x - a, y + b), (0, -2 * b))):
        e = np.array(e, float); u = e / np.linalg.norm(e); q = np.array([-u[1], u[0]]); o = np.array(o); A, B = V3(*o, z), V3(*(o + e), z); Ai, Bi = V3(*(o + (q + u) * i), z - .004), V3(*(o + e + (q - u) * i), z - .004)
        panel(g, p, 'metal', B, A - B, (*(q * i), -.004), step=9); panel(g, p, 'metal', Bi, Ai - Bi, (0, 0, d + .004), step=9); ink(g, p, A, B, .9); ink(g, p, Ai, Bi, .6)
    LAMPS.append((g, p, x, y, z + d, on))


def ceiling(g, p, x0, x1, y0, y1, z, lamps, step=1.2):
    """tiles around the lamps; lamps all turned along y and lined up in rows"""
    rows = sorted({round(y, 3) for _, y, _ in lamps}); ys = [y0]
    for r in rows: ys += [r - LAMP[1] / 2, r + LAMP[1] / 2]
    ys.append(y1)
    for k, (a, b) in enumerate(zip(ys, ys[1:])):
        if b - a < 1e-6: continue
        if k % 2 == 0: panel(g, p, 'ceil', (x0, b, z), (x1 - x0, 0, 0), (0, a - b, 0), step=step); continue
        L = sorted(l for l in lamps if abs(l[1] - rows[k // 2]) < 1e-6); xs = [x0] + sum([[l[0] - LAMP[0] / 2, l[0] + LAMP[0] / 2] for l in L], []) + [x1]
        for c, d in zip(xs[::2], xs[1::2]): panel(g, p, 'ceil', (c, b, z), (d - c, 0, 0), (0, a - b, 0), step=step)
    for x, y, on in lamps: lamp(g, p, x, y, z, on)


def box(g, p, mat, lo, hi, drop='', inks=0., **k):
    lo, hi = V3(*lo), V3(*hi); s = hi - lo
    F = {'x-': (V3(lo[0], hi[1], lo[2]), V3(0, -s[1], 0), V3(0, 0, s[2])), 'x+': (V3(hi[0], lo[1], lo[2]), V3(0, s[1], 0), V3(0, 0, s[2])), 'y-': (lo, V3(s[0], 0, 0), V3(0, 0, s[2])), 'y+': (V3(hi[0], hi[1], lo[2]), V3(-s[0], 0, 0), V3(0, 0, s[2])), 'z+': (V3(lo[0], lo[1], hi[2]), V3(s[0], 0, 0), V3(0, s[1], 0)), 'z-': (V3(lo[0], hi[1], lo[2]), V3(s[0], 0, 0), V3(0, -s[1], 0))}
    for n, (o, a, b) in F.items():
        if n not in drop.split(): panel(g, p, mat, o, a, b, uv='own', **k)
    if inks:
        c = [V3(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        for i in range(8):
            for b in (1, 2, 4):
                if not i & b: ink(g, p, c[i], c[i | b], inks)


def trim(g, p, c, at, w, h, side, t=.07, d=.022, z0=0.):
    """a moulding round an opening in a wall that stands at y = at"""
    n = side * d; o = [((c - w / 2 - t, z0), (c - w / 2, h)), ((c + w / 2, z0), (c + w / 2 + t, h)), ((c - w / 2 - t, h), (c + w / 2 + t, h + t))]
    if z0 > 0: o.append(((c - w / 2 - t, z0 - t), (c + w / 2 + t, z0)))
    for (a, b), (e, f) in o: box(g, p, 'frame', (a, min(at, at + n), b), (e, max(at, at + n), f), drop='y+' if side < 0 else 'y-')
    y = at + n; lo = z0 - t if z0 > 0 else 0
    q = [(c - w / 2 - t, lo), (c - w / 2 - t, h + t), (c + w / 2 + t, h + t), (c + w / 2 + t, lo)]; r = [(c - w / 2, z0), (c - w / 2, h), (c + w / 2, h), (c + w / 2, z0)]
    for s, wt in ((q, 1.1), (r, 1.)):
        for i in range(4 if z0 > 0 else 3): (a, b), (e, f) = s[i], s[(i + 1) % 4]; ink(g, p, V3(a, y, b), V3(e, y, f), wt)


def uvrect(o, e, w, h, n): U = uvof(np.array([o, o + e * w + V3(0, 0, h)]), n); return (*U[0], *U[1])


def peel(g, p, at, n, w, h, curl, seed):
    """a strip of paper that has come off the wall: fixed at the foot, rolling over at the top"""
    n = V3(*n); e = np.cross(V3(0, 0, 1), n); o = V3(*at) - e * w / 2 + n * .004
    def warp(P, u, v):
        s = v * h; k = np.clip((s - h * .45) / (h * .55), 0, 1); ang = k ** 1.4 * curl; ds = np.diff(np.concatenate([np.zeros_like(s[:, :1]), s], 1), axis=1); up, out = np.cumsum(np.cos(ang) * ds, 1), np.cumsum(np.sin(ang) * ds, 1)
        wob = .012 * np.sin(u * 5 + seed) * v + .006 * k * np.sin(u * 9 + seed * 3); Q = o + (u * w * (1 - .25 * k * (u - .5)))[..., None] * e + up[..., None] * V3(0, 0, 1) + (out + wob)[..., None] * n
        N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); return Q, N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    panel(g, p, 'peel', o, e * w, V3(0, 0, h), step=.03, uv=uvrect(o, e, w, h, n), warp=warp); q = PAN[-1]; Q = q['P']
    for a in (Q[0], Q[-1], Q[:, -1]): [ink(g, p, a[j], a[min(j + 3, len(a) - 1)], .9) for j in range(0, len(a) - 1, 3)]
    PAN.append(dict(q, P=Q[:, ::-1] - q['N'][:, ::-1] * .0012, N=-q['N'][:, ::-1], U=q['U'][:, ::-1], m=MAT.index('paper')))


def outlet(g, p, c, n):
    n = V3(*n); e = np.cross(V3(0, 0, 1), n); c = V3(*c); q = [c + n * .007 + e * a * .036 + V3(0, 0, b * .058) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    panel(g, p, 'plate', q[0], q[1] - q[0], q[3] - q[0], uv=(0, 0, 1, 1))
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; panel(g, p, 'plate', a - n * .007, b - a, n * .007, uv=(0, 0, .02, .02)); ink(g, p, a, b, .8)


# ================================================================ the hall
def hall():
    g = 'hall'; Q = HALL; r = np.random.default_rng(8); near = lambda x, y: -8 < x < 9 and -13.3 < y < 16
    for xa, xb, ya, yb, s in ((-31.2, -7.2, -13.2, 58.8, 1.8), (9.6, 31.2, -13.2, 58.8, 1.8), (-7.2, 9.6, 16.8, 58.8, 1.8), (-7.2, 9.6, -13.2, 16.8, .6)): panel(g, '', 'carpet', (xa, ya, 0), (xb - xa, 0, 0), (0, yb - ya, 0), step=s, dens=28 if s < 1 else None)
    L = [(x, y, 0. if (r.random() < .07 and not near(x, y)) else 1.) for x in lamp_x for y in lamp_y]; ceiling(g, '', Q['x0'], Q['x1'], Q['y0'], Q['y1'], H, L, step=1.2)
    vwall(g, '', 'x', Q['x0'], Q['y0'], Q['y1'], 1); vwall(g, '', 'x', Q['x1'], Q['y0'], Q['y1'], -1); vwall(g, '', 'y', Q['y1'], Q['x0'], Q['x1'], -1); d = DOOR2
    vwall(g, '', 'y', Q['y0'], Q['x0'], d['x'] - d['w'] / 2, 1, step=.6); vwall(g, '', 'y', Q['y0'], d['x'] + d['w'] / 2, Q['x1'], 1, step=.6); vwall(g, '', 'y', Q['y0'], d['x'] - d['w'] / 2, d['x'] + d['w'] / 2, 1, z0=d['h'], base=False, lines='t'); trim(g, '', d['x'], Q['y0'], d['w'], d['h'], 1)
    for s in (-1, 1): vwall(g, '', 'x', d['x'] + s * d['w'] / 2, Q['y0'] - .3, Q['y0'], -s, z0=0, z1=d['h'], mat='frame', base=False, lines='v')
    panel(g, '', 'frame', (d['x'] - d['w'] / 2, Q['y0'], d['h']), (d['w'], 0, 0), (0, -.3, 0)); panel(g, '', 'carpet', (d['x'] - d['w'] / 2, Q['y0'] - .3, 0), (d['w'], 0, 0), (0, .3, 0))
    for b in partitions():
        isd = b[2] == DOOR['y'] and b[0] == -.9; nr = near(b[0], b[2])
        block(g, '', *b, step=.6 if nr else 1.2, hole=(DOOR['x'], DOOR['w'], DOOR['h']) if isd else None, dens=34 if nr else None)
    for x, y in columns(): block(g, '', x - COL / 2, x + COL / 2, y - COL / 2, y + COL / 2, step=.6 if near(x, y) else 1.35, dens=40 if near(x, y) else None)
    d = DOOR; trim(g, '', d['x'], d['y'], d['w'], d['h'], -1); trim(g, '', d['x'], d['y'] + d['t'], d['w'], d['h'], 1)
    for s in (-1, 1): vwall(g, '', 'x', d['x'] + s * d['w'] / 2, d['y'], d['y'] + d['t'], -s, z0=0, z1=d['h'], mat='frame', base=False, lines='')
    panel(g, '', 'frame', (d['x'] - d['w'] / 2, d['y'] + d['t'], d['h']), (d['w'], 0, 0), (0, -d['t'], 0))
    for a in (((-2.4, -7.9, .55), (1, 0, 0), .26, .95, 2.5, 1), ((-2.4, -5.2, 1.3), (1, 0, 0), .16, .75, 1.7, 2), ((3.3, 1.75, .9), (1, 0, 0), .14, .8, 2.1, 3), ((4.9, 15.6, .5), (0, -1, 0), .22, 1.15, 2.7, 4), ((.2, 15.6, 1.2), (0, -1, 0), .15, .7, 1.6, 5), ((-4.0, -5.7, .8), (0, -1, 0), .15, .9, 2.0, 6), ((2.7, -5.2, 1.1), (-1, 0, 0), .16, .85, 2.3, 7)): peel(g, '', *a)
    for c, n in (((-2.4, -9.2, .32), (1, 0, 0)), ((.9, 15.6, .32), (0, -1, 0)), ((7.4, 2.4, .32), (0, -1, 0))): outlet(g, '', c, n)


# ================================================================ the corridor
def corridor():
    g = 'corr'; c = CORR; x0, x1 = c['x'] - c['w'] / 2, c['x'] + c['w'] / 2; y0, y1 = c['y0'], c['y1']; n = int(round((y1 - y0) / c['pitch']))
    panel(g, '', 'carpet', (x0, y0, 0), (c['w'], 0, 0), (0, y1 - y0, 0), step=.6); ceiling(g, '', x0, x1, y0, y1, H, [(c['x'], y0 + 1.8 + c['pitch'] * i, 1.) for i in range(n)], step=.6)
    for s, at in ((1, x0), (-1, x1)):
        y = y0
        for i in range(n + 1):                                                                                                              # pilasters every 3.6 m give the length a beat
            a, b = max(y0 + c['pitch'] * i - .2, y0), min(y0 + c['pitch'] * i + .2, y1)
            if a > y: vwall(g, '', 'x', at, y, a, s, step=.6, lines='tb')
            q = at + s * .11; vwall(g, '', 'x', q, a, b, s, step=.6, lines='tbv')
            for f, sd in ((a, -1), (b, 1)):
                if y0 < f < y1: vwall(g, '', 'y', f, min(at, q), max(at, q), sd, lines='')
            y = b
    d = DOOR
    for at, sd, w, h, cx in ((y0, 1, d['w'], d['h'], d['x']), (y1, -1, RDOOR['w'], RDOOR['h'], c['x'])): vwall(g, '', 'y', at, x0, cx - w / 2, sd, lines='tb'); vwall(g, '', 'y', at, cx + w / 2, x1, sd, lines='tb'); vwall(g, '', 'y', at, cx - w / 2, cx + w / 2, sd, z0=h, base=False, lines='t')
    trim(g, '', c['x'], y1, RDOOR['w'], RDOOR['h'], -1)
    for a in (((x0, 20.1, .4), (1, 0, 0), .22, 1.2, 2.6, 8), ((x1, 24.4, .9), (-1, 0, 0), .18, 1.0, 2.2, 9), ((x1, 31.2, .35), (-1, 0, 0), .24, 1.3, 2.8, 10), ((x0, 35.2, 1.0), (1, 0, 0), .16, .9, 1.9, 11), ((x0, 41.9, .5), (1, 0, 0), .2, 1.1, 2.4, 12)): peel(g, '', *a)
    COLL.extend([(g, (x0 - .3, y0, 0), (x0, y1, H)), (g, (x1, y0, 0), (x1 + .3, y1, H))])


# ================================================================ the room that opens. local frame; pieces: floor, west, east, south, north, ceil
def room():
    g = 'room'; w, d, h, t = ROOM['w'] / 2, ROOM['d'], ROOM['h'], ROOM['t']; rd = RDOOR; W = WIN; P = 'paper'
    panel(g, 'floor', 'carpet', (-w, 0, 0), (2 * w, 0, 0), (0, d, 0), step=.6); panel(g, 'floor', 'carpet', (-rd['w'] / 2, -.3, 0), (rd['w'], 0, 0), (0, .3, 0)); box(g, 'floor', P, (-w - t, -t, -.14), (w + t, d + t, -.005), drop='z+', inks=1.)
    for y in (-t, d): panel(g, 'floor', P, (-w - t, y, -.005), (2 * w + 2 * t, 0, 0), (0, t, 0))
    for x in (-w - t, w): panel(g, 'floor', P, (x, 0, -.005), (t, 0, 0), (0, d, 0))
    vwall(g, 'west', 'x', -w, 0, d, 1, z1=h, step=.6); vwall(g, 'east', 'x', w, 0, d, -1, z1=h, step=.6)
    for p, s in (('west', -1), ('east', 1)):
        x = s * (w + t); m = min(x, s * w); vwall(g, p, 'x', x, -t, d + t, s, z0=0, z1=h, base=False, mat=P); ink(g, p, V3(s * w, -t, h), V3(s * w, d + t, h), 1.)
        panel(g, p, P, (m, -t, h), (t, 0, 0), (0, d + 2 * t, 0)); panel(g, p, P, (m, d + t, 0), (0, 0, h), (t, 0, 0)); panel(g, p, P, (m, -t, 0), (t, 0, 0), (0, 0, h)); panel(g, p, P, (m, d + t, 0), (t, 0, 0), (0, -d - 2 * t, 0))
    vwall(g, 'south', 'y', 0, -w, -rd['w'] / 2, 1, z1=h, step=.6); vwall(g, 'south', 'y', 0, rd['w'] / 2, w, 1, z1=h, step=.6); vwall(g, 'south', 'y', 0, -rd['w'] / 2, rd['w'] / 2, 1, z0=rd['h'], z1=h, base=False, lines='t'); trim(g, 'south', 0, 0, rd['w'], rd['h'], 1)
    for a, b, z0 in ((-w, -rd['w'] / 2, 0), (rd['w'] / 2, w, 0), (-rd['w'] / 2, rd['w'] / 2, rd['h'])): vwall(g, 'south', 'y', -t, a, b, -1, z0=z0, z1=h, base=False, mat=P, lines='tbv')
    for s in (-1, 1): vwall(g, 'south', 'x', s * rd['w'] / 2, -.3, 0, -s, z0=0, z1=rd['h'], mat='frame', base=False, lines='v')
    panel(g, 'south', 'frame', (-rd['w'] / 2, 0, rd['h']), (rd['w'], 0, 0), (0, -.3, 0)); panel(g, 'south', P, (-w, -t, h), (2 * w, 0, 0), (0, t, 0))
    for at, s, m, bs in ((d, -1, 'wall', True), (d + t, 1, P, False)):                                                                      # the wall with the window
        k = dict(mat=m, step=.6); z = BASE if bs else 0
        for a, b in ((-w, W['x0']), (W['x1'], w)): vwall(g, 'north', 'y', at, a, b, s, z0=z, z1=h, base=bs, lines='tbv', **k)
        vwall(g, 'north', 'y', at, W['x0'], W['x1'], s, z0=W['z1'], z1=h, base=False, lines='t', **k); vwall(g, 'north', 'y', at, W['x0'], W['x1'], s, z0=z, z1=W['z0'], base=bs, lines='b', **k)
    a, b, z0, z1 = W['x0'], W['x1'], W['z0'], W['z1']; e = .03
    trim(g, 'north', (a + b) / 2, d, b - a, z1, -1, t=.085, d=e, z0=z0); trim(g, 'north', (a + b) / 2, d + t, b - a, z1, 1, t=.085, d=e, z0=z0)
    panel(g, 'north', 'frame', (a, d - e, z0), (b - a, 0, 0), (0, t + 2 * e, 0)); panel(g, 'north', 'frame', (a, d + t + e, z1), (b - a, 0, 0), (0, -t - 2 * e, 0)); panel(g, 'north', 'frame', (a, d + t + e, z0), (0, -t - 2 * e, 0), (0, 0, z1 - z0)); panel(g, 'north', 'frame', (b, d - e, z0), (0, t + 2 * e, 0), (0, 0, z1 - z0)); panel(g, 'north', P, (-w, d, h), (2 * w, 0, 0), (0, t, 0))
    ceiling(g, 'ceil', -w, w, 0, d, h, [(-1.5, 3., 1.), (1.5, 3., 1.)], step=.6); box(g, 'ceil', P, (-w - t, -t, h + .05), (w + t, d + t, h + .16), drop='z-', inks=1.)
    for s in (-1, 1): vwall(g, 'ceil', 'x', s * (w + t), -t, d + t, s, z0=h, z1=h + .05, base=False, mat=P, lines=''); vwall(g, 'ceil', 'y', -t if s < 0 else d + t, -w - t, w + t, s, z0=h, z1=h + .05, base=False, mat=P, lines='')
    peel(g, 'west', (-w, 2.2, .5), (1, 0, 0), .2, 1.2, 2.5, 13); peel(g, 'east', (w, 4.4, 1.1), (-1, 0, 0), .17, 1., 2., 14)
    COLL.extend([(g, (-w - .2, 0, 0), (-w, d, h)), (g, (w, 0, 0), (w + .2, d, h)), (g, (-w, d, 0), (w, d + .2, h)), (g, (-w, -.2, 0), (-.6, 0, h)), (g, (.6, -.2, 0), (w, 0, h))])


# ================================================================ one leaf of the hollow: an open storey with a paper back. local: x along 28.8, y depth 14.4
def slab():
    g = 'slab'; W, D = SLAB['w'], SLAB['d']; r = np.random.default_rng(21); P = 'paper'; e = .22; panel(g, '', 'carpet', (-W / 2, 0, 0), (W, 0, 0), (0, D, 0), step=2.4)
    ceiling(g, '', -W / 2, W / 2, 0, D, H, [(-W / 2 + 1.8 + 3.6 * i, 2.4 + 4.8 * j, float(r.random() > .1)) for i in range(8) for j in range(3)], step=2.4)
    B = []; q = np.random.default_rng(34); tries = 0
    while len(B) < 26 and tries < 4000:
        tries += 1; L = float(q.choice([1.8, 2.4, 3.6, 4.8, 6.])); t = float(q.choice([.3, .3, .6])); x, y = round(q.uniform(-14, 12) / .6) * .6, round(q.uniform(.9, 13.2) / .6) * .6; b = (x, x + L, y, y + t) if q.random() < .5 else (x, x + t, y, y + L)
        if b[1] > 14.1 or b[3] > 14.1 or any(b[0] < c[1] + .9 and b[1] > c[0] - .9 and b[2] < c[3] + .9 and b[3] > c[2] - .9 for c in B): continue
        B.append(b)
    for b in B: block(g, '', *b)
    for x in (-12.9, -8.7, -4.5, -.3, 3.9, 8.1, 12.3):
        for y in (3.6, 10.8):
            if not any(x - .6 < c[1] and x + .6 > c[0] and y - .6 < c[3] and y + .6 > c[2] for c in B): block(g, '', x - .3, x + .3, y - .3, y + .3)
    panel(g, '', P, (-W / 2, D, -e), (W, 0, 0), (0, -D, 0), step=2.4); panel(g, '', P, (-W / 2, 0, H + e), (W, 0, 0), (0, D, 0), step=2.4)                                      # paper backs, above and below, and the cut edges
    for z0, z1 in ((-e, 0), (H, H + e)):
        h = (0, 0, z1 - z0); panel(g, '', P, (-W / 2, 0, z0), (W, 0, 0), h, step=4.8); panel(g, '', P, (W / 2, D, z0), (-W, 0, 0), h, step=4.8); panel(g, '', P, (-W / 2, D, z0), (0, -D, 0), h, step=4.8); panel(g, '', P, (W / 2, 0, z0), (0, D, 0), h, step=4.8)
        for z in (z0, z1): q = [V3(-W / 2, 0, z), V3(W / 2, 0, z), V3(W / 2, D, z), V3(-W / 2, D, z)]; [ink(g, '', q[i], q[(i + 1) % 4], 1.2) for i in range(4)]
    for k in range(3):                                                                                                                      # flights that start on the paper back of one storey
        x, y = -W / 2 + 1.2 + k * 8.4, 2. + k * 4.
        for i in range(12): box(g, '', P, (x, y + i * .28, H + e), (x + 1.3, y + (i + 1) * .28, H + e + (i + 1) * .18), drop='z-', inks=.5)


# ================================================================ the leaf of the door. local frame: hinge on the z axis, opens towards +y
def leaf():
    g = 'door'; w, h, t = DOOR['w'] - .012, DOOR['h'] - .012, .042; box(g, '', 'door', (.006, -t / 2, .006), (w, t / 2, h), inks=1.)
    for y, s in ((-t / 2, -1), (t / 2, 1)):
        for a, b, c, d in ((.14, .2, w - .14, .92), (.14, 1.08, w - .14, h - .16)):                                                         # two sunk panels: lines here, relief in the shader
            e = .03; q = [(a, b), (c, b), (c, d), (a, d)]; i = [(a + e, b + e), (c - e, b + e), (c - e, d - e), (a + e, d - e)]; yy = y + s * .001
            for L, wt in ((q, .8), (i, .7)): [ink(g, '', V3(L[k][0], yy, L[k][1]), V3(L[(k + 1) % 4][0], yy, L[(k + 1) % 4][1]), wt) for k in range(4)]
        R = [(.0, .012), (.006, .012), (.010, .020), (.026, .027), (.040, .027), (.052, .018), (.056, .0005)]; c = V3(w - .065, y, 1.0); A = np.linspace(0, 2 * np.pi, 15)                      # knob
        G = np.array([[c + V3(r * np.cos(a), s * o, r * np.sin(a)) for a in A] for o, r in R]); N = np.array([[V3(np.cos(a) * k, s * q, np.sin(a) * k) for a in A] for k, q in ((1, 0), (1, 0), (.7, -.7), (1, 0), (.9, .4), (.5, .87), (0, 1))])
        if np.cross(G[4, 0] - G[3, 0], G[3, 1] - G[3, 0]) @ N[3, 0] < 0: G, N = G[:, ::-1], N[:, ::-1]
        PAN.append(dict(g=g, piece='', m=MAT.index('metal'), P=G, N=N, U=np.zeros((*G.shape[:2], 2)), size=(.08, .16), d=60.)); [ink(g, '', G[3, i], G[3, i + 1], .7) for i in range(14)]


# ================================================================ light sheets
def pack(L, n, pad=3):
    """shelves; returns scale and corner of every panel. the density is lowered until it fits"""
    s = 1.
    while True:
        wh = [(max(int(np.ceil(p['size'][0] * p['d'] * s)), 3) + pad * 2, max(int(np.ceil(p['size'][1] * p['d'] * s)), 3) + pad * 2) for p in L]; rot = [h > w for w, h in wh]; q = [(max(a), min(a)) for a in wh]; x = y = row = 0; at = [None] * len(L); ok = True
        for i in sorted(range(len(L)), key=lambda i: -q[i][1]):
            w, h = q[i]
            if w > n: ok = False; break
            if x + w > n: x, y, row = 0, y + row, 0
            if y + h > n: ok = False; break
            at[i] = (x, y); x += w; row = max(row, h)
        if ok: return s, at, rot, wh, y + row
        s *= .97


def main():
    [f() for f in (hall, corridor, room, slab, leaf)]; out, man = {}, dict(mat=MAT, sheet=SHEET, groups={}, lamps=[(g, p, *map(float, q)) for g, p, *q in LAMPS], coll=COLL)
    for g, n in SHEET.items():
        L = [p for p in PAN if p['g'] == g]; s, at, rot, wh, used = pack(L, n); P, N, U, W_, F, M, PC, off = [], [], [], [], [], [], [], 0; pieces = sorted({p['piece'] for p in L})
        for p, (x, y), r, (w, h) in zip(L, at, rot, wh):
            a, b = p['P'].shape[:2]; iu, iv = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing='ij'); pu, pv = 3.5 + iu * (w - 7), 3.5 + iv * (h - 7)
            if r: pu, pv = pv, pu
            W_.append(np.stack([(x + pu) / n, (y + pv) / n], -1).reshape(-1, 2)); P.append(p['P'].reshape(-1, 3)); N.append(np.asarray(p['N']).reshape(-1, 3)); U.append(p['U'].reshape(-1, 2))
            i = (np.arange(a - 1)[:, None] * b + np.arange(b - 1)).ravel() + off; F.append(np.stack([i, i + b, i + b + 1, i, i + b + 1, i + 1], 1).reshape(-1, 3)); M.append(np.full(len(F[-1]), p['m'])); PC.append(np.full(len(F[-1]), pieces.index(p['piece']))); off += a * b
        P, N, U, W_, F, M, PC = map(np.concatenate, (P, N, U, W_, F, M, PC)); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = int((np.einsum('ij,ij->i', f, N[F[:, 0]]) < 0).sum())
        for k, v, t in (('P', P, 'f4'), ('N', N, 'f4'), ('U', U, 'f4'), ('W', W_, 'f4'), ('F', F, 'i4'), ('M', M, 'i4'), ('C', PC, 'i4')): out[f'{g}_{k}'] = v.astype(t)
        seen, S = set(), []
        for _, p, a, b, w in (k for k in INK if k[0] == g):
            k = (p, *sorted((tuple(np.round(a, 3)), tuple(np.round(b, 3)))))
            if k in seen or np.linalg.norm(np.subtract(a, b)) < 1e-4: continue
            seen.add(k); S.append((*a, *b, w, pieces.index(p)))
        out[f'{g}_I'] = np.array(S, np.float32); man['groups'][g] = dict(pieces=pieces, verts=len(P), tris=len(F), inks=len(S), scale=s)
        print(f'{g:5s} {len(P):7d} verts {len(F):7d} tris {len(S):6d} lines   light sheet {n}, density x{s:.2f}, filled to {used / n:.2f}   turned faces {bad}')
    np.savez(ROOT / 'data/geo.npz', **out); json.dump(man, open(ROOT / 'data/geo.json', 'w'))


if __name__ == '__main__': main()
