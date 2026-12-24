"""town.py: houses, trees, streets of a small town in winter. Everything is made here from numbers; one block lies between two dashed lines: x 0..48 across, y 0..Ly along. python town.py = build all blocks"""
import sys, os, time, numpy as np
from kit import Mesh, mat, rot, aff, unit, X, Y, Z, v3
R_ = np.random.default_rng
BOARD = .125                                                                # height of a clapboard; the game's far pieces are built with .5
HW, VERGE, WALK = 4.4, 1.3, 1.5; YARD = HW + VERGE + WALK                  # half road, strip of grass, pavement
SIDING = [(.80, .79, .75), (.80, .76, .64), (.42, .50, .56), (.50, .54, .46), (.62, .42, .36), (.86, .85, .82), (.70, .62, .46), (.34, .38, .44)]
SHUT = [(.05, .10, .08), (.06, .07, .12), (.20, .05, .04), (.04, .04, .045), (.12, .09, .06)]
# ---------------------------------------------------------------- a wall with openings: o corner bottom left seen from outside, u along, normal u x z
def wall(m, o, u, W, H, op, kind, c, gable=0., z0=0.):
    """op: [(x0, z0, x1, z1)]; gable: extra height in the middle. Clapboards are real boards, each leaning out over the one below"""
    o, u = v3(*o), unit(v3(*u)); n = np.cross(u, Z); bh = BOARD if kind == 'clap' else .5; T = H + gable; zs = np.unique(np.r_[np.arange(0, T, bh), [q for w in op for q in (w[1], w[3])], H, T].round(4)); zs = zs[np.r_[True, np.diff(zs) > .012]]; xs0 = np.unique(np.r_[0, W, [q for w in op for q in (w[0], w[2])], np.linspace(0, W, max(2, int(W / .9) + 1))].round(4)); xs0 = xs0[np.r_[True, np.diff(xs0) > .015]]
    P, N, U, I = [], [], [], []; k = 0; lean = .016 if kind == 'clap' else 0.
    for a, b in zip(zs[:-1], zs[1:]):
        mid_ = (a + b) / 2; cutx = 0. if mid_ <= H or gable <= 0 else (mid_ - H) / gable * W / 2; ca = 0. if a <= H or gable <= 0 else (a - H) / gable * W / 2; cb = 0. if b <= H or gable <= 0 else (b - H) / gable * W / 2; board = np.floor(a / bh + 1e-6) * bh; la, lb = (lean * (1 - (a - board) / bh), lean * (1 - (b - board) / bh)) if lean else (0., 0.)
        for x0, x1 in zip(xs0[:-1], xs0[1:]):
            xm = (x0 + x1) / 2
            if any(w[0] < xm < w[2] and w[1] < mid_ < w[3] for w in op) or x1 <= ca or x0 >= W - ca: continue
            A0, A1, B0, B1 = max(x0, ca), min(x1, W - ca), max(x0, cb), min(x1, W - cb)
            if A1 - A0 < 1e-4: continue
            B0, B1 = min(B0, max(B1, B0)), max(B1, B0); B0, B1 = (min(B0, W / 2), max(B1, W / 2)) if B1 <= B0 else (B0, B1); q = [o + u * A0 + Z * (a + z0) + n * la, o + u * A1 + Z * (a + z0) + n * la, o + u * B1 + Z * (b + z0) + n * lb, o + u * B0 + Z * (b + z0) + n * lb]; P += q; U += [(A0, a), (A1, a), (B1, b), (B0, b)]; N += [unit(n + Z * (lean / bh))] * 4; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; k += 4
            if lean and abs(a - board) < 1e-3 and a > 0: P += [q[0] - n * lean, q[1] - n * lean, q[1], q[0]]; N += [-Z] * 4; U += [(A0, a)] * 4; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; k += 4
    if P: m.raw(P, np.array(N), U, I, kind, c)
def cell(i, cols=3, rows=2, e=.012): x, y = i % cols, i // cols; return (x / cols + e, 1 - (y + 1) / rows + e, (x + 1) / cols - e, 1 - y / rows - e)
def window(m, o, u, w, h, g, lit, shut=None, trim=(1, 1, 1), sill=True, thru=False):
    """o: lower left corner of the opening on the wall's face"""
    o, u = v3(*o), unit(v3(*u)); n = np.cross(u, Z); F = aff(u, -n, Z, o); q = Mesh(); t = .10
    for lo, hi in (((-t, -.035, -t * .6), (0, .05, h + t)), ((w, -.035, -t * .6), (w + t, .05, h + t)), ((-t - .02, -.05, h), (w + t + .02, .05, h + t + .03))): q.box(lo, hi, 'trim', trim)
    if sill: q.box((-t - .03, -.075, -.05), (w + t + .03, .05, 0), 'trim', trim)
    room = lit and not thru and g.random() < .52
    if room:                                                                                                         # one looks into the room; the picture has its own bars. A narrow window shows half of it
        a, z0, b_, z1 = cell(int(g.integers(0, 6)), e=.002); mid_ = (a + b_) / 2
        if w < 1.3: a, b_ = (a, mid_) if g.random() < .5 else (mid_, b_)
        q.panel((0, .085, 0), X * w, Z * h, 'glass'); q.panel((0, .15, 0), X * w, Z * h, 'room1' if g.random() < .5 else 'room2', (1, 1, 1), None, (a, z0, b_, z1)); b = .04; [q.box(lo, hi, 'trim', trim) for lo, hi in (((0, .07, 0), (w, .11, b)), ((0, .07, h - b), (w, .11, h)), ((0, .07, b), (b, .11, h - b)), ((w - b, .07, b), (w, .11, h - b)))]
    else:
        for x0, x1, z0, z1, y in ((0, w, 0, h / 2 + .02, .075), (0, w, h / 2 - .02, h, .045)):
            b = .045; q.box((x0, y, z0), (x1, y + .03, z0 + b), 'trim', trim); q.box((x0, y, z1 - b), (x1, y + .03, z1), 'trim', trim); q.box((x0, y, z0), (x0 + b, y + .03, z1), 'trim', trim); q.box((x1 - b, y, z0), (x1, y + .03, z1), 'trim', trim)
            if w > .7: xm = (x0 + x1) / 2; q.box((xm - .011, y + .004, z0), (xm + .011, y + .026, z1), 'trim', trim)
            q.panel((x0 + b, y + .016, z0 + b), X * (x1 - x0 - 2 * b), Z * (z1 - z0 - 2 * b), 'glass')
        a, z0, b_, z1 = cell(int(g.integers(0, 6)), e=.002); thru or q.panel((0, .15, 0), X * w, Z * h, 'shade' if lit else 'shadeoff', (1, 1, 1), None, (a, z0, b_, z1))
    for a, b_ in (((0, .05, 0), (0, .16, 0)), ((w, .16, 0), (w, .05, 0))): q.panel(a, v3(*b_) - v3(*a), Z * h, 'trim', trim)      # reveal
    q.panel((0, .16, h), X * w, -Y * .11, 'trim', trim); q.panel((0, .05, 0), X * w, Y * .11, 'trim', trim)
    if shut is not None:
        for x0 in (-t - .02 - .42, w + t + .02):
            q.box((x0, -.045, -.02), (x0 + .42, -.01, h + .02), 'paint', shut); [q.box((x0 + .05, -.058, z), (x0 + .37, -.044, z + .035), 'paint', np.array(shut) * 1.25) for z in np.arange(.08, h - .1, .075)]
    m.add(q, F)
def rail(m, a, b, h=.85, c=(.80, .79, .75)):
    a, b = v3(*a), v3(*b); L = np.linalg.norm(b - a); e = (b - a) / L; F = aff(e, np.cross(Z, e), Z, a); q = Mesh(); q.box((0, -.03, h - .05), (L, .03, h), 'trim', c); q.box((0, -.02, .08), (L, .02, .13), 'trim', c); [q.box((x - .014, -.014, .13), (x + .014, .014, h - .05), 'trim', c, drop='z+z-') for x in np.arange(.12, L - .05, .125)]; m.add(q, F)
def roof(m, x0, x1, y0, y1, z, rise, ov=.42, c=(1, 1, 1), axis='x', trim=(1, 1, 1)):
    """gable roof over the box; ridge along x (axis x) or along y"""
    if axis == 'y': q = Mesh(); roof(q, y0, y1, -x1, -x0, z, rise, ov, c, 'x', trim); m.add(q, aff(Y, -X, Z)); return
    ym = (y0 + y1) / 2; hw = (y1 - y0) / 2; sl = rise / hw; th = .09
    for s in (-1, 1):
        ye = ym + s * (hw + ov); ze = z - ov * sl; a = v3(x0 - ov, ye, ze + th) if s < 0 else v3(x1 + ov, ye, ze + th); al = X * (x1 - x0 + 2 * ov) * (1 if s < 0 else -1); up = v3(0, ym - ye, rise + ov * sl); m.panel(a, al, up, 'shingle', c, .9)
        m.panel(a - Z * th + up * 0, up, al, 'trim', trim, 1.2); m.box((x0 - ov, min(ye, ye - s * .03), ze - .10), (x1 + ov, max(ye, ye - s * .03), ze + th), 'trim', trim)
        xs = np.linspace(x0 - ov, x1 + ov, 2); a_ = np.linspace(np.pi, 2 * np.pi, 7); r = .065; Pg = np.concatenate([np.stack([np.full(7, x), ye + s * r + r * np.cos(a_), ze + th - .02 + r * np.sin(a_)], 1) for x in xs]); Ng = np.concatenate([np.stack([0 * a_, np.cos(a_), np.sin(a_)], 1)] * 2); k = np.arange(6); I = np.concatenate([np.stack([k, k + 1, k + 8], 1), np.stack([k, k + 8, k + 7], 1)]); m.raw(Pg, Ng, 0, I, 'galv', (1.6, 1.6, 1.6)); m.raw(Pg, -Ng, 0, I[:, ::-1], 'galv', (1.2, 1.2, 1.2))
        for x in (x0 - ov, x1 + ov): d = -X if x < x0 else X; p = v3(x, ye, ze + th); q = v3(x, ym, z + rise + th); m.quad([p, p - Z * .2, q - Z * .2, q] if (s < 0) == (x < x0) else [q, q - Z * .2, p - Z * .2, p], 'trim', trim)
    m.tube([(x0 - ov, ym, z + rise + th), (x1 + ov, ym, z + rise + th)], .05, 'shingle', 6, tuple(np.array(c) * .8))
def chimney(m, x, y, z0, z1, w=.62, d=.5): m.box((x - w / 2, y - d / 2, z0), (x + w / 2, y + d / 2, z1), 'brick', step=.8); m.box((x - w / 2 - .06, y - d / 2 - .06, z1 - .22), (x + w / 2 + .06, y + d / 2 + .06, z1 - .08), 'brick', (.9, .9, .9)); m.box((x - w / 2 - .03, y - d / 2 - .03, z1), (x + w / 2 + .03, y + d / 2 + .03, z1 + .06), 'found'); [m.lathe([(.10, 0), (.085, .32), (.10, .34), (.08, .34), (.07, .05)], 'brick', 10, (x + s * .15, y, z1 + .06)) for s in (-1, 1)]
def house(seed, W=8.6, D=9.0, storeys=2, front=None, rise=None):
    """front door towards -y, middle of the front at (0, 0, 0); returns the mesh and its porch lamp"""
    g = R_(seed); m = Mesh(); brick = g.random() < .38; kind = 'brick' if brick else 'clap'; c = (1., .96, .94) if brick else SIDING[int(g.integers(0, len(SIDING)))]; trim = (1, 1, 1) if brick or sum(c) < 2.2 else tuple(np.array([(.95, .94, .9), (.45, .5, .42), (.9, .88, .8)][int(g.integers(0, 3))])); shut = SHUT[int(g.integers(0, 5))] if g.random() < .7 else None
    zf, fh = .62, 2.95; H = fh * storeys + .15; f_ = g.random() < .55; front = f_ if front is None else front; r_ = g.uniform(2.3, 3.0) if front else g.uniform(1.8, 2.4); rise = rise or r_; hw = W / 2; lamps = []; lit = lambda p: g.random() < p
    m.box((-hw - .04, -.04, -.6), (hw + .04, D + .04, zf), 'found', step=1.2, drop='z-z+'); sideb = g.random() < .5; porch = g.random() < .72; pd = 2.1; doorx = -hw + 1.15 if g.random() < .5 else hw - 2.15
    ww, wh = .95, 1.62; op, wn = [], []
    for f in range(storeys):
        z = f * fh + .72; xs = [-hw + 1.15, -.475, hw - 1.15 - ww] if W > 8 else [-hw + 1.1, hw - 1.1 - ww]
        for x in xs:
            if f == 0 and abs(x - doorx) < 1.3: continue
            wide = f == 0 and abs(x + .475) < .1 and g.random() < .4; w = 1.7 if wide else ww; x_ = x - (w - ww) / 2; op.append((x_ + hw, z, x_ + hw + w, z + wh)); wn.append(((x_, 0, z + zf), X, w, wh, None if wide else shut))
    if front: w = .8; op.append((hw - w / 2, H + .35, hw + w / 2, H + .35 + 1.05)); wn.append(((-w / 2, 0, H + .35 + zf), X, w, 1.05, None))
    dw, dh = .98, 2.12; op.append((doorx + hw, .02, doorx + hw + dw, dh)); wall(m, (-hw, 0, 0), X, W, H, op, kind, c, rise if front else 0., zf)
    [window(m, o, u, w, h, g, lit(.62), s, trim) for o, u, w, h, s in wn]
    k = int(g.integers(0, 6)); m.panel((doorx, .07, zf + .02), X * dw, Z * (dh - .02), 'door', (1, 1, 1), None, (k / 6 + .004, .01, (k + 1) / 6 - .004, .99)); [m.box((doorx + a, -.04, zf), (doorx + b, .07, zf + dh + .12), 'trim', trim) for a, b in ((-.12, 0), (dw, dw + .12))]; m.box((doorx - .14, -.05, zf + dh), (doorx + dw + .14, .07, zf + dh + .14), 'trim', trim)
    for sd, (o, u) in enumerate((((hw, 0, 0), Y), ((-hw, D, 0), -Y))):
        op, wn = [], []
        for f in range(storeys):
            for y in (1.3, D / 2 - .4, D - 2.3):
                if g.random() < .30: continue
                z = f * fh + .85; h = 1.4; op.append((y, z, y + .85, z + h)); wn.append((v3(*o) + np.asarray(u) * y + Z * (z + zf), u, .85, h, None))
        wall(m, o, u, D, H, op, kind, c, 0. if front else rise, zf); [window(m, o_, u_, w, h, g, lit(.5), s, trim) for o_, u_, w, h, s in wn]
    op = [(1.2, .85, 2.05, 2.25), (W - 2.4, .02, W - 1.5, 2.1), (1.2, fh + .85, 2.05, fh + 2.25), (W - 2.4, fh + .85, W - 1.55, fh + 2.25)][:4 if storeys > 1 else 2]; wall(m, (hw, D, 0), -X, W, H, op, kind, c, rise if front else 0., zf)
    for i, (a, b, c_, d) in enumerate(op):
        if i == 1: m.panel((hw - a, D - .06, zf + b), -X * (c_ - a), Z * (d - b), 'door', (.8, .8, .8), None, (.34, .01, .49, .99))
        else: window(m, (hw - a, D, zf + b), -X, c_ - a, d - b, g, lit(.45), None, trim)
    if not brick: [m.box((x - .07, y - .07, zf), (x + .07, y + .07, zf + H), 'trim', trim, drop='z+z-') for x in (-hw, hw) for y in (0., D)]
    rc = np.array([(1., 1., 1.), (.8, .85, .95), (1.1, .9, .8), (.7, .72, .75)][int(g.integers(0, 4))]); roof(m, -hw, hw, 0, D, zf + H, rise, .42, tuple(rc), 'y' if front else 'x', trim); top = zf + H + rise
    chimney(m, (hw - 1.2) * (1 if sideb else -1), D * (.62 if front else .5), zf + H - .2, top + .55 - (0 if not front else .3))
    if porch or front:                                                                                                # porch over the whole front
        z = zf - .06; m.box((-hw, -pd, z - .16), (hw, 0, z), 'deck', step=1.); m.box((-hw + .05, -pd + .05, -.3), (hw - .05, -.02, z - .16), 'dark', drop='z+z-'); n = 4 if W > 8 else 3; PX = np.linspace(-hw + .14, hw - .14, n); ph = 2.55
        for x in PX: m.bev((x - .085, -pd + .06, z), (x + .085, -pd + .23, z + ph), 'trim', .02, trim, 1); m.box((x - .12, -pd + .03, z), (x + .12, -pd + .26, z + .16), 'trim', trim); m.box((x - .12, -pd + .03, z + ph - .12), (x + .12, -pd + .26, z + ph), 'trim', trim)
        for a, b in zip(PX[:-1], PX[1:]):
            if not (a < doorx + dw / 2 < b): rail(m, (a + .09, -pd + .145, z), (b - .09, -pd + .145, z), .85, np.array(trim) * .78)
        for x in (PX[0], PX[-1]): rail(m, (x, -pd + .25, z), (x, -.05, z), .85, np.array(trim) * .78)
        m.box((-hw - .02, -pd + .02, z + ph), (hw + .02, -pd + .28, z + ph + .26), 'trim', trim); m.panel((-hw, 0, z + ph + .02), X * W, -Y * (pd - .1), 'trim', np.array(trim) * .9, 1.); zr = z + ph + .26; sl = v3(0, pd + .35, .95); a = v3(-hw - .3, -pd - .3, zr); m.panel(a, X * (W + .6), sl, 'shingle', tuple(rc), .8); m.panel(a - Z * .06, sl, X * (W + .6), 'trim', trim); m.box((-hw - .3, -pd - .33, zr - .12), (hw + .3, -pd - .29, zr + .02), 'trim', trim)
        for x, s in ((-hw - .3, -1), (hw + .3, 1)): p = [v3(x, -pd - .3, zr - .12), v3(x, .05, zr - .12), v3(x, .05, zr + .97)]; m.raw(p, X * s, 0, [[0, 1, 2]] if s < 0 else [[0, 2, 1]], kind, c) if False else m.raw(p, X * s, 0, [[0, 2, 1]] if s < 0 else [[0, 1, 2]], 'trim', trim)
        sx = doorx + dw / 2; n = 3; [m.box((sx - .75, -pd - .28 * (n - i), -.2), (sx + .75, -pd - .28 * (n - i - 1), z * (i + 1) / (n + 1)), 'deck', (.9, .9, .9)) for i in range(n)]; lp = v3(sx, -pd * .5, z + ph - .12); m.lathe([(.0, -.10), (.075, -.07), (.09, 0), (.05, .06), (.05, .12)], 'porch', 12, lp); m.face = 0; fy = -pd - .28 * n
    else:
        sx = doorx + dw / 2; m.box((sx - 1., -1.2, zf - .2), (sx + 1., 0, zf - .04), 'found'); m.box((sx - 1., -1.2, -.2), (sx + 1., 0, zf - .2), 'found', drop='z+z-'); [m.box((sx - .8, -1.2 - .3 * (2 - i), -.2), (sx + .8, -1.2 - .3 * (1 - i), (zf - .04) * (i + 1) / 3), 'found') for i in range(2)]; m.box((sx - 1.1, -1.25, zf + 2.5), (sx + 1.1, 0, zf + 2.62), 'trim', trim); [m.lathe([(.07, 0), (.06, 2.46)], 'trim', 10, (sx + s * .9, -1.08, zf - .04), trim) for s in (-1, 1)]; lp = v3(sx, -.6, zf + 2.38); m.lathe([(.0, -.10), (.075, -.07), (.09, 0), (.05, .06), (.05, .12)], 'porch', 12, lp); fy = -1.8
    return m, lp - Z * .16, dict(door=sx, front=fy, top=top, on=g.random() < .7)
# ---------------------------------------------------------------- trees, hedges, poles, lamps
THIN = .0075                                                               # twigs thinner than this at their root get two pieces, the others four
def bend(P, Q, k):
    """the same points, joined by a smooth curve instead of straight sticks"""
    E = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); t = np.arange(k)[:, None] / k; n = len(P) - 1; out = [.5 * (2 * E[i + 1] + (E[i + 2] - E[i]) * t + (2 * E[i] - 5 * E[i + 1] + 4 * E[i + 2] - E[i + 3]) * t ** 2 + (3 * E[i + 1] - E[i] - 3 * E[i + 2] + E[i + 3]) * t ** 3) for i in range(n)]
    return np.concatenate(out + [P[-1:]]), np.interp(np.arange(n * k + 1) / k, np.arange(n + 1), Q)
def cloud(x, y, size, seed): from scipy.ndimage import map_coordinates as mc; r = R_(seed); return sum(mc(r.standard_normal((48, 48)), [np.asarray(x) / size * 2 ** i, np.asarray(y) / size * 2 ** i], order=3, mode='grid-wrap') / 1.7 ** i for i in range(3))
def lawn(m, x0, y0, x1, y1, z, seed):
    """ground of grass, no two metres in the same colour: straw, wet dark hollows"""
    n, k = int(np.ceil((x1 - x0) / .5 - 1e-6)), int(np.ceil((y1 - y0) / .5 - 1e-6)); x, y = np.meshgrid(np.linspace(x0, x1, n + 1), np.linspace(y0, y1, k + 1)); a, b = cloud(x, y, 6., seed).ravel(), cloud(x, y, 2.6, seed + 7).ravel(); s = np.clip(.5 + .42 * a, 0, 1)[:, None]; c = (np.array([.66, .84, .74]) * (1 - s) + np.array([1.22, 1.14, .92]) * s) * np.clip(1 + .20 * b, .5, 1.5)[:, None]
    m.panel((x0, y0, z), X * (x1 - x0), Y * (y1 - y0), 'lawn', c, .5)
def blades(m, P, lean, g, h=(.035, .085)):
    """single blades of winter grass standing at the points P, bent towards lean"""
    n = len(P); t = g.uniform(0, 2 * np.pi, n); a = np.stack([np.cos(t), np.sin(t), 0 * t], 1); H = g.uniform(*h, n)[:, None] * g.choice([.7, 1., 1.35], n, p=[.35, .5, .15])[:, None]; d = unit(Z + np.asarray(lean) * .55 + g.normal(0, .42, (n, 3)) * [1, 1, .2]); w = g.uniform(.0022, .0042, n)[:, None]; bow = (np.asarray(lean) * .5 + g.normal(0, .45, (n, 3)) * [1, 1, 0]) * H * .55; M_ = P + d * H * .55
    V = np.stack([P + Z * .003, M_ - a * w, P + d * H + bow - Z * H * .10, M_ + a * w], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 4; s = g.random((n, 1)) ** 1.4; c = (np.array([.80, 1.15, .85]) * (1 - s) + np.array([2.4, 1.95, 1.8]) * s) * g.uniform(.7, 1.25, (n, 1)); m.raw(V, np.repeat(unit(Z + d * .5 + a * .25), 4, 0), 0, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), 'grass', np.repeat(c, 4, 0))
def patch(g, r, h=.035):
    """what is left of the snow on a lawn: thin, ragged, higher in the middle"""
    n, k = 56, 7; t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; e = 1 + sum(g.normal(0, .24 / j) * np.cos(j * t + g.uniform(0, 6.3)) for j in (1, 2, 3, 4, 5)) + sum(g.normal(0, .018) * np.cos(j * t + g.uniform(0, 6.3)) for j in (7, 9, 12, 16)); e = np.clip(e, .5, 1.5); q = np.linspace(0, 1, k + 1)[1:]; ax = r * np.array([1., g.uniform(.45, .85)]); P = [np.array([[0, 0, h]])]
    for u in q: P.append(np.stack([ax[0] * e * u * np.cos(t), ax[1] * e * u * np.sin(t), h * (1 - u ** 3) ** .8 * (1 + g.normal(0, .10, n)) - .004 * (u > .99)], 1))
    V = np.concatenate(P); I = [np.stack([np.zeros(n, int), 1 + np.arange(n), 1 + (np.arange(n) + 1) % n], 1)]
    for j in range(k - 1): a = 1 + j * n + np.arange(n); b = 1 + j * n + (np.arange(n) + 1) % n; I += [np.stack([a, a + n, b + n], 1), np.stack([a, b + n, b], 1)]
    I = np.concatenate(I); N = np.zeros_like(V); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); [np.add.at(N, I[:, j], f) for j in range(3)]; m = Mesh(); m.raw(V, unit(N + Z * 1e-9), V[:, :2] + g.uniform(0, 2, 2), I, 'snow'); return m
def tree(seed, H=9.5, r0=.19):
    g = R_(seed); S = [[], [], []]                                                                                   # segments: thick 7 sides, middle 4, thin 3
    def grow(p, d, r, L, lev):
        n = 5 if lev < 2 else 4; P, Q = [p], [r]
        for i in range(n): d = unit(d + g.normal(0, .10 + .05 * lev, 3) + Z * (.10 if lev else .02)); p = p + d * L / n; P.append(p); Q.append(r * (1 - .55 * (i + 1) / n)); 
        S[0 if lev < 2 else 1 if lev < 4 else 2].append((np.array(P), np.array(Q)))
        if lev >= 5: return
        for i in range(1 if lev else 3, n + 1):
            for _ in range((2 if lev < 4 else 3) if i == n else 1 if g.random() < (.9 if lev < 3 else .62) else 0):
                a = unit(np.cross(d, g.normal(size=3))); t = g.uniform(.35, .85) if i == n else g.uniform(.6, 1.1); e = unit(d * np.cos(t) + a * np.sin(t)); e = unit(v3(e[0], e[1], max(e[2], .28 if lev == 0 else -.12 + .1 * (lev < 3)))); grow(P[i], e, Q[i] * g.uniform(.62, .80), L * g.uniform(.58, .78), lev + 1)
    grow(v3(0, 0, -.1), Z, r0, H * .50, 0); m = Mesh(); [m.tube(*bend(P, Q, 3), 'bark', 8, caps=False) for P, Q in S[0]]; [m.tube(*bend(P, Q, 2), 'twig', 5, caps=False) for P, Q in S[1]]; [m.tube(P, np.maximum(Q, .0035), 'twig', 3, caps=False) if Q[0] > THIN else m.tube(P[[0, 2, 4]], np.maximum(Q[[0, 2, 4]], .0035), 'twig', 3, caps=False) for P, Q in S[2]]; m.lathe([(r0 * 1.9, -.05), (r0 * 1.25, .12), (r0, .4)], 'bark', 9); return m
def hedge(L, h=1.0, w=.7, seed=1):
    g = R_(seed); m = Mesh(); n = int(L * h * 420 + L * w * 260); S = 2 * L * h + L * w; pick = g.random(n) * S; x = g.uniform(0, L, n); side = pick < 2 * L * h; z = np.where(side, g.uniform(.02, h, n), h + g.normal(0, .03, n)); y = np.where(side, np.where(pick < L * h, -w / 2, w / 2) + g.normal(0, .035, n), g.uniform(-w / 2, w / 2, n)); P = np.stack([x, y, z], 1); N = np.where(side[:, None], np.stack([0 * x, np.sign(y), 0 * x], 1), Z); N = unit(N + g.normal(0, .55, (n, 3))); a = unit(np.cross(N, g.normal(size=(n, 3)))); b = np.cross(N, a); s = g.uniform(.022, .045, n)[:, None]
    V = np.stack([P - a * s * .6, P + b * s * 1.3, P + a * s * .6, P - b * s * 1.3], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 4; I = np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]); m.raw(V, np.repeat(N, 4, 0), 0, I, 'leaf', np.repeat(g.uniform(.6, 1.7, (n, 1)) * np.where(g.random((n, 1)) < .12, [[2.4, 1.5, .7]], [[1., 1., 1.]]), 4, 0)); m.box((.03, -w / 2 + .06, 0), (L - .03, w / 2 - .06, h - .05), 'leaf', (.35, .35, .35), step=.5, drop='z-'); return m
def pole(): m = Mesh(); m.tube([(0, 0, -.2), (0, 0, 9.2)], [.15, .105], 'pole', 9); [m.box((-1.15, -.05, z), (1.15, .05, z + .11), 'pole') for z in (8.55, 7.75)]; [m.lathe([(.035, 0), (.05, .05), (.03, .08), (.045, .12), (0, .15)], 'gloss', 8, (x, 0, z + .11), (.35, .42, .40)) for z in (8.55, 7.75) for x in (-1.05, -.45, .45, 1.05)]; return m
def lamp(): m = Mesh(); m.tube([(0, 0, 0), (0, 0, 5.4), (0, .12, 5.95), (0, .5, 6.3), (0, 1.2, 6.42), (0, 1.75, 6.36)], [.075, .06, .045, .04, .035, .035], 'galv', 10); m.lathe([(.12, 0), (.12, .5), (.08, .62)], 'galv', 10); m.lathe([(.0, .16), (.09, .15), (.13, .08), (.21, .0), (.20, -.02), (.12, .03), (0, .05)], 'galv', 16, (0, 1.85, 6.26), (.8, .8, .8)); m.lathe([(0, -.13), (.07, -.10), (.105, -.03), (.10, .02)], 'sodium', 14, (0, 1.85, 6.26)); return m
LAMP = v3(0, 1.85, 6.10)
def bank(x0, x1, y, w=.5, h=.16, seed=1):
    """ridge of old snow along x"""
    g = R_(seed); n = max(4, int((x1 - x0) / .16)); k = 7; xs = np.linspace(x0, x1, n); amp = np.clip(np.interp(np.arange(n), np.arange(0, n + 6, 6), g.uniform(.0, 1.25, len(np.arange(0, n + 6, 6)))) + g.normal(0, .08, n), 0, 1.4); amp[[0, -1]] = 0; t = np.linspace(-1, 1, k); P = np.stack([np.repeat(xs, k), y + np.tile(t, n) * w / 2 * np.repeat(.6 + .4 * amp, k) + g.normal(0, .012, n * k), np.maximum(np.repeat(amp, k) * h * np.tile(np.cos(t * np.pi / 2) ** .7, n) + g.normal(0, .006, n * k), -.01) - .004], 1); q = P.reshape(n, k, 3); du = np.gradient(q, axis=0); dv = np.gradient(q, axis=1); N = unit(np.cross(du, dv)).reshape(-1, 3); a = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)).ravel(); m = Mesh(); m.raw(P, N, P[:, :2], np.concatenate([np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)]), 'snow'); return m
# ---------------------------------------------------------------- one block between two dashed lines and two cross streets
def dashes(m, a, b, L=1.6, gap=1.6, w=.13, mat='line'):
    a, b = v3(*a), v3(*b); T = np.linalg.norm(b - a); e = (b - a) / T; f = np.cross(Z, e); n = int(round(T / (L + gap))); p = T / n; rng = R_(5)
    for i in range(n): o = a + e * (p * i + (p - L) / 2) - f * w / 2 + Z * .004; u0 = rng.uniform(0, .6); m.panel(o, e * L, f * w, mat, (1, 1, 1), .5, (u0, .1, u0 + L / 1.5, .1 + w / 1.5))
def block(Ly=80., seed=1, lots=5, hmax=2, cars=True, back=4.6, ends=(1, 1), pitch=None, first=0., front=None, poles=True, th=(8.5, 10.5), lampx=0., rise=None, sides=(0, 1)):
    """returns mesh, point lamps [(x, y, z, group, r, g, b)], places for cars [(kind, matrix)]"""
    g = R_(seed); m = Mesh(); BX = 48.; e0, e1 = ends; LP, CARS = [], []; x0, x1, y0, y1 = HW, BX - HW, HW * e0, Ly - HW * e1
    for a, b, c, d in [(0, HW, 0, Ly), (BX - HW, BX, 0, Ly)] + [(HW, BX - HW, 0, HW)] * e0 + [(HW, BX - HW, Ly - HW, Ly)] * e1: m.panel((a, c, 0), X * (b - a), Y * (d - c), 'road', (1, 1, 1), .55)
    k = .15; e = .16                                                                                                   # kerb stones
    for a, b, c, d in [(x0, x1, y0, y0 + e)] * e0 + [(x0, x1, y1 - e, y1)] * e1 + [(x0, x0 + e, y0, y1), (x1 - e, x1, y0, y1)]: m.box((a, c, -.05), (b, d, k), 'curb', (1, 1, 1), .8, 'z-')
    lawn(m, x0 + e, y0 + e, x1 - e, y1 - e, k, seed * 31 + 5); g2 = R_(seed * 977 + 5); w0 = VERGE; w1 = VERGE + WALK
    for a, b, c, d in [(x0 + w0, x0 + w1, y0 + w0 * e0, y1 - w0 * e1), (x1 - w1, x1 - w0, y0 + w0 * e0, y1 - w0 * e1)] + [(x0 + w1, x1 - w1, y0 + w0, y0 + w1)] * e0 + [(x0 + w1, x1 - w1, y1 - w1, y1 - w0)] * e1: m.box((a, c, k - .02), (b, d, k + .025), 'slab', (1, 1, 1), .5, 'z-')
    dashes(m, (0, 0, 0), (0, Ly, 0)); dashes(m, (BX, 0, 0), (BX, Ly, 0)); [dashes(m, (HW + .3, 0, 0), (BX - HW - .3, 0, 0)) for _ in range(e0)]; [dashes(m, (HW + .3, Ly, 0), (BX - HW - .3, Ly, 0)) for _ in range(e1)]; trees = [tree(seed * 10 + i, g.uniform(*th)) for i in range(3)]; P_ = pole(); LM = lamp(); A0 = (HW + w1) * e0 + .6; Lt = pitch or (Ly - A0 - (HW + w1) * e1 - .6) / lots; tops = []
    for side in sides:                                                                                             # local: x along the street, y away from it
        F = aff(-Y, X, Z, (0, Ly, 0)) if side == 0 else aff(Y, -X, Z, (BX, 0, 0)); s = Mesh(); paths = []
        for i in range(lots):
            cx = (A0 + Lt * (i + .5) + g.uniform(-.25, .25)) if pitch is None else first + Lt * i; cx = cx if side or pitch is None else Ly - cx; W = min(g.uniform(7.6, 9.4), Lt - 2.6) if pitch is None else 8.5; setb = YARD + back + g.uniform(-.3, .3) * (pitch is None); H_, lp, inf = house(int(seed * 100 + side * 20 + i), W, 8.6 + g.uniform(-.4, .4), hmax, front, rise); s.add(H_, mat(None, (cx, setb, k))); q = v3(cx, setb, k) + lp; tops.append((side, cx, W, inf['top']))
            if inf['on']: LP.append((F[:3, :3] @ q + F[:3, 3], 1, (3.4, 2.1, 1.0)))
            dx = cx + inf['door']; s.box((dx - .6, YARD + .02, k - .02), (dx + .6, setb + inf['front'] + .05, k + .03), 'slab', (1, 1, 1), .5, 'z-'); s.box((dx - .6, HW + e, k - .02), (dx + .6, HW + w0, k + .024), 'slab', (1, 1, 1), .6, 'z-')
            paths.append(dx)
            for _ in range(int(g2.integers(2, 5))): s.add(patch(g2, g2.uniform(.35, 1.25), g2.uniform(.018, .05)), rot(g2.uniform(-25, 25), 'z', (cx + g2.uniform(-Lt / 2, Lt / 2), g2.uniform(YARD + .5, max(YARD + .9, setb - 3.4)), k)))
            dv = cx + Lt / 2 - .1                                                                                      # hedge between the lots, a drive on some
            if back > 3 and g.random() < .5: s.add(hedge(3.6, g.uniform(.8, 1.15), .6, int(seed * 50 + side * 9 + i)), aff(Y, -X, Z, (dv, YARD + .35, k)))
            for a, b in ((cx - W / 2, dx - .8), (dx + .8, cx + W / 2)):
                if back > 3 and b - a > 1.2 and g.random() < .75: s.add(hedge(b - a - .2, g.uniform(.55, .85), .75, int(seed * 70 + side * 9 + i + a * 3) % 9999), mat(None, (a + .1, setb + (inf['front'] if False else -2.75), k)))
            if g.random() < .52: s.add(trees[int(g.integers(0, 3))], rot(g.uniform(0, 360), 'z', (cx + g.uniform(-2.5, 2.5), HW + .66, k), g.uniform(.85, 1.1)))
            if g.random() < .5: s.add(trees[int(g.integers(0, 3))], rot(g.uniform(0, 360), 'z', (cx + g.uniform(-3, 3), setb + 10.6, k), g.uniform(.7, .95)))
        ea, eb = (e1, e0) if side == 0 else (e0, e1); xa, xb = (HW + e if ea else 0.), (Ly - HW - e if eb else Ly); W0, W1 = HW + w0, HW + w1                    # grass: thick along every edge of a pavement, in tufts on the ground near it
        for y, u in ((W0, -1), (W1, 1)): q = g2.uniform(xa, xb, int((xb - xa) * 62)); q = q[cloud(q, y * 0 + q * .3, 1.1, seed + side + u) > g2.uniform(-1.5, .8, len(q))]; q = q[np.all([np.abs(q - p) > .6 for p in paths], 0) & ((q > W1) | (q < W0) | (not ea)) & ((q < Ly - W1) | (q > Ly - W0) | (not eb))]; blades(s, np.stack([q, y + u * np.abs(g2.normal(0, .035, len(q))), np.full(len(q), k)], 1), -Y * u * .8, g2, (.045, .095))
        for p in paths:
            for u in (-1, 1):
                for a, b in ((HW + e, W0), (YARD + .02, YARD + back - 2.)): q = g2.uniform(a, max(b, a + .1), int(max(b - a, 0) * 55)); blades(s, np.stack([p + u * (.6 + np.abs(g2.normal(0, .03, len(q)))), q, np.full(len(q), k)], 1), -X * u * .8, g2, (.04, .085))
        for a, b, d in ((HW + e + .03, W0 - .03, 11.), (W1 + .03, W1 + 1.7, 10.)): n = int((xb - xa) * (b - a) * d); q = np.stack([g2.uniform(xa, xb, n), g2.uniform(a, b, n), np.full(n, k)], 1); q = q[np.all([np.abs(q[:, 0] - p) > .68 for p in paths], 0)]; r = np.repeat(q, 7, 0); r[:, :2] += g2.normal(0, .026, (len(r), 2)); blades(s, r[(r[:, 1] > HW + e) & ((r[:, 1] < W0) | (r[:, 1] > W1)) & ((r[:, 0] > W1) | (r[:, 0] < W0) | (not ea)) & ((r[:, 0] < Ly - W1) | (r[:, 0] > Ly - W0) | (not eb))], v3(0, 0, 0), g2, (.035, .08))
        for y in np.arange(12. + side * 9 + lampx, Ly - 6, 23.): s.add(LM, rot(180, 'z', (y, HW + .55, k))); LP.append((F[:3, :3] @ (v3(y, HW + .55, k) + v3(0, -1.85, 6.10)) + F[:3, 3], 0, (62., 30., 9.)))
        if side == 1 and poles:
            PY = np.arange(6.5, Ly, 26.); [s.add(P_, mat(None, (y, HW + .45, k))) for y in PY]; PY = np.r_[0, PY, Ly]
            for a, b in zip(PY[:-1], PY[1:]):
                for z in (8.70, 7.90):
                    for x in (-1.05, -.45, .45, 1.05):
                        t = np.linspace(0, 1, 11); sag = .55 * (b - a) / 26. * 4 * t * (1 - t); s.tube(np.stack([a + (b - a) * t, np.full(11, HW + .45) + x * 0 , z + k + .1 - sag - abs(x) * .0], 1) + Y * x * .0 + v3(0, 0, 0) + np.stack([0 * t, 0 * t + x, 0 * t], 1) * (1 if False else 0) + v3(0, x * .35, 0), .011, 'wire', 4, caps=False)
        for a in np.arange(HW + 2, Ly - HW - 4, 7.):
            if g.random() < .8: s.add(bank(a, a + g.uniform(3, 6.5), HW - .22, .55, .17, int(a * 7 + seed)), mat(None, (0, 0, .0)))
            if g.random() < .7: s.add(bank(a, a + g.uniform(2, 6), YARD + .30, .7, .13, int(a * 5 + seed + 3)), mat(None, (0, 0, k)))
        if cars:
            for a in np.arange(HW + 6, Ly - HW - 8, 6.6):
                if g.random() < .42: CARS.append((['car_sedan', 'car_wagon', 'car_sedan'][int(g.integers(0, 3))], F @ rot(90 if g.random() < .8 else -90, 'z', (a, HW - 1.15, 0)), float(g.uniform(.5, 1.)), int(g.integers(0, 6))))
        m.add(s, F)
    return m, LP, CARS, tops
def save(n, m, LP=(), CARS=(), tops=()): import pickle; np.savez(f'data/{n}.npz', **m.done()); pickle.dump((list(LP), list(CARS), list(tops)), open(f'data/{n}.pkl', 'wb'))
P2, F2 = 12.5, 13.                                                         # leg 2: one house every 12.5 m; those overhead half a step further, so that the roofs mesh like a zipper
JOBS = dict(block1=lambda: block(80., 1, 5), block2=lambda: block(80., 2, 5), block3=lambda: block(80., 3, 5), block4=lambda: block(60., 4, 4), low=lambda: block(74., 21, 5, 1, back=2.6, ends=(1, 0), pitch=P2, first=F2, front=True, poles=False, th=(4.6, 5.6), rise=3.95, cars=True), high=lambda: block(56., 22, 4, 1, back=2.6, ends=(0, 0), pitch=P2, first=7.75, front=True, poles=False, th=(4.6, 5.6), rise=3.95, lampx=6.))
if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); m, LP, CARS, tops = JOBS[n](); save(n, m, LP, CARS, tops); print(n, m.tris, 'triangles', len(LP), 'lamps', len(CARS), 'cars, highest', round(float(max(q[3] for q in tops)), 2), round(time.time() - t, 1), 's', flush=True)
