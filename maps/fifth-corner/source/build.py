"""blender -b -P build.py      the five corners, flat and at rest -> data/fifth.blend
chunk = region.part    regions: a (corridor A, corners 1 and 4), b (the turning corridor), hall, ds, dn (corridor D), r (the two-coloured room), e (A found changed, Z_E higher)
parts lit per vertex: grid, small, lamps, chairs, drum.  everything else gets a lightmap"""
import bpy, sys, math, json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *; import kit, dim; from dim import *
G = np.random.default_rng(5); LAMPS = []                                                                # (x, y, z, along, group, level)
def P(ax, c, z0): return (lambda u, v, z=0.: (u, c + v, z0 + z)) if ax == 'x' else (lambda u, v, z=0.: (c + v, u, z0 + z))
def rect(p, u0, u1, v0, v1, z, up):
    """flat quad in corridor coordinates, seen from above (up) or from below"""
    q = [p(u0, v0, z), p(u1, v0, z), p(u1, v1, z), p(u0, v1, z)]; a, b, c = (np.array(x) for x in q[:3]); return q if (np.cross(b - a, c - a)[2] > 0) == up else q[::-1]
def bx(ax, u0, u1, v0, v1, z0, z1, c, zb): s = (u1 - u0, v1 - v0, z1 - z0); m = ((u0 + u1) / 2, c + (v0 + v1) / 2, zb + (z0 + z1) / 2); return (s, m) if ax == 'x' else ((s[1], s[0], s[2]), (c + (v0 + v1) / 2, (u0 + u1) / 2, m[2]))
def floor(r, ax, c, z0, u0, u1, v0=-1.5, v1=1.5): quads(f'{r}.floor', [(rect(P(ax, c, z0), u0, u1, v0, v1, 0, True), None, None)], 'carpet')
def lamp(r, ax, c, z0, u, v, group, level=1., lens=None):
    """recessed troffer, 0.6 x 1.2"""
    w, l = LAMP[0] / 2, LAMP[1] / 2; p = P(ax, c, z0); t = .022; B = []
    for a0, a1, b0, b1 in ((u - l, u + l, v - w, v - w + t), (u - l, u + l, v + w - t, v + w), (u - l, u - l + t, v - w + t, v + w - t), (u + l - t, u + l, v - w + t, v + w - t)): B.append((*bx(ax, a0, a1, b0, b1, H - .010, H + .012, c, z0), 'z+', None))
    boxes(f'{r}.lamps', B, 'enamel'); q = rect(p, u - l + t, u + l - t, v - w + t, v + w - t, H + .004, False); n = lens or ('lens' if level > 0 else 'lensoff'); k = [(0, 0), (0, 1), (1, 1), (1, 0)] if ax == 'x' else [(0, 0), (1, 0), (1, 1), (0, 1)]
    i0 = min(range(4), key=lambda i: q[i][0] + q[i][1]); q = q[i0:] + q[:i0]; e = np.subtract(q[1], q[0]); along = abs(e[0]) > abs(e[1]); bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); f = bm.faces.new([bm.verts.new(x) for x in q]); uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if along == (ax == 'y') else ((0, 0), (0, 1), (1, 1), (1, 0)); [setattr(a[L], 'uv', b) for a, b in zip(f.loops, uv)]; emit(f'{r}.lens', bm, n, uv=True)
    LAMPS.append((*p(u, v, H), ax, group, level))
def ceiling(r, ax, c, z0, U, V, lamps, skip=(), vents=()):
    """T bars and loose tiles on the 0.6 m grid. U, V: grid lines along and across; lamps: (u, v) centres"""
    p = P(ax, c, z0); T, B = [], []; inl = lambda u, v: any(abs(u - a) < LAMP[1] / 2 - .01 and abs(v - b) < LAMP[0] / 2 - .01 for a, b in lamps)
    for u0, u1 in zip(U, U[1:]):
        for v0, v1 in zip(V, V[1:]):
            um, vm = (u0 + u1) / 2, (v0 + v1) / 2
            if inl(um, vm) or any(abs(um - a) < .05 and abs(vm - b) < .05 for a, b in skip): continue
            if any(abs(um - a) < .05 and abs(vm - b) < .05 for a, b in vents):
                for k in range(9): a = u0 + .05 + k * .0625; boxes(f'{r}.lamps', [(*bx(ax, a, a + .030, v0 + .03, v1 - .03, H - .006, H - .001, c, z0), '', None)], 'enamel')
                T.append((rect(p, u0, u1, v0, v1, H + .05, False), None, (.05, .05, .05))); continue
            z = H + .006 + G.uniform(0, .004); s = G.uniform(.955, 1.02); t = (s, s, s * G.uniform(.97, 1.)); st = G.random()
            if st < .045: t = (s * .80, s * .70, s * .52)
            elif st < .12: t = (s * .93, s * .89, s * .80)
            T.append((rect(p, u0, u1, v0, v1, z, False), tuple(G.random(2)), t))
    for i, v in enumerate(V):
        for u0, u1 in zip(U, U[1:]):
            if not inl((u0 + u1) / 2, v): e = .012; a, b = (v, v + .020) if i == 0 else (v - .020, v) if i == len(V) - 1 else (v - e, v + e); B.append((*bx(ax, u0, u1, a, b, H - .006, H + .004, c, z0), 'z+ x- x+' if ax == 'x' else 'z+ y- y+', None))
    for u in U[1:-1]:
        for v0, v1 in zip(V, V[1:]):
            if not inl(u, (v0 + v1) / 2) and abs(u % .6 - .3) < .01: B.append((*bx(ax, u - .012, u + .012, v0 + .012, v1 - .012, H - .0055, H + .004, c, z0), 'z+ y- y+' if ax == 'x' else 'z+ x- x+', None))
    quads(f'{r}.ceil', T, 'ctile'); boxes(f'{r}.grid', B, 'enamel')
    quads(f'{r}.lid', [(rect(p, u0, u1, v0, v1, H + .06, False), (0., 0.), (0., 0., 0.)) for u0, u1 in zip(U, U[1:]) for v0, v1 in zip(V, V[1:])], 'black')      # the tiles lie unevenly: nothing may shine through the joints. Same grid as the tiles, so that it bends with them
CV = [-1.5, -.9, -.3, .3, .9, 1.5]
def line(u0, u1): n = math.ceil((u0 - .3) / .6 - 1e-6); L = [u0]; u = .3 + .6 * n; L += [.3 + .6 * k for k in range(n, n + 400) if u0 + .01 < .3 + .6 * k < u1 - .01]; return L + [u1]
def run(r, ax, c, z0, cells, group=0, levels=None, skip=(), vents=(), lens=None):
    """floor, ceiling and lamps of a string of cells given by their centres"""
    u0, u1 = min(cells) - 1.5, max(cells) + 1.5; floor(r, ax, c, z0, u0, u1); ceiling(r, ax, c, z0, line(u0, u1), CV, [(u, 0.) for u in cells], skip, vents)
    for i, u in enumerate(cells): lamp(r, ax, c, z0, u, 0., group, 1. if levels is None else levels[i], lens)
def skirt(r, a, b, z0):
    """vinyl base along a wall, a on the left"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; n = np.array([d[1], -d[0]]); h, t = .105, .012; n0, n1 = a, b; q = lambda p, o, z: (*(p + n * o), z0 + z); quads(f'{r}.base', [([q(n0, t, 0), q(n1, t, 0), q(n1, t, h - .006), q(n0, t, h - .006)], None, None), ([q(n0, t, h - .006), q(n1, t, h - .006), q(n1, 0, h), q(n0, 0, h)], None, None)], 'vinyl')
def paper(r, a, b, z0=0., h=H, holes=(), base=True): wall(f'{r}.walls', a, b, z0, z0 + h, 'wallpaper', [(s0, s1, z0 + q0, z0 + q1) for s0, s1, q0, q1 in holes], depth=0); base and skirt(r, a, b, z0)
def plate(r, n, c, face):
    """enamel number, 0.6 m, on four spacers"""
    d = dict(zip(('+x', '-x', '+y', '-y'), ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))))[face]; s = (.006, .6, .6) if d[0] else (.6, .006, .6); box(f'{r}.plate', s, [c[i] + d[i] * .011 for i in range(3)], 'enamel', bevel=.002); sign(f'{r}.plate', n, [c[i] + d[i] * .0146 for i in range(3)], .594, .594, face)
def clock(r, c, face):
    d = np.array({'-x': (-1, 0, 0), '-y': (0, -1, 0)}[face], float); rot = Matrix.Rotation(math.radians(-90), 3, 'Y') if face == '-x' else Matrix.Rotation(math.radians(90), 3, 'X'); lathe(f'{r}.small', [(.168, 0), (.172, .030), (.166, .038), (.158, .034), (.158, .012)], c, 'black', n=40, rot=rot); 
    u0, v0, u1, v1 = SIGN['clock']; e = np.array({'-x': (0, -1, 0), '-y': (1, 0, 0)}[face], float); bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); A_ = np.linspace(0, 2 * math.pi, 41)[:-1]; o = np.array(c, float) + d * .0125; f = bm.faces.new([bm.verts.new(o + .1595 * (math.cos(a) * e + math.sin(a) * np.array([0, 0, 1.]))) for a in A_]); [setattr(l[L], 'uv', (u0 + (u1 - u0) * (.5 + .48 * math.cos(a)), v0 + (v1 - v0) * (.5 + .48 * math.sin(a)))) for l, a in zip(f.loops, A_)]; emit(f'{r}.small', bm, 'signs', uv=True)
def outlet(r, c, face):
    d = np.array({'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0)}[face], float); w = np.array([abs(d[1]), abs(d[0]), 0]); box(f'{r}.small', tuple(w * .072 + abs(d) * .006 + np.array([0, 0, .116])), np.array(c) + d * .003, 'cream', bevel=.0018)
    for dz in (-.028, .028):
        box(f'{r}.small', tuple(w * .034 + abs(d) * .003 + np.array([0, 0, .026])), np.array(c) + d * .0068 + np.array([0, 0, dz]), 'cream', bevel=.001)
        for s in (-1, 1): box(f'{r}.small', tuple(w * .0022 + abs(d) * .001 + np.array([0, 0, .008])), np.array(c) + d * .0084 + w * s * .006 + np.array([0, 0, dz + .003]), 'black', bevel=0)
# ---------------------------------------------------------------- A with corners 4 and 1
px, pz, pw, ph = PATCH['x'], PATCH['z'], PATCH['w'] / 2, PATCH['h'] / 2
run('a', 'x', 0., 0., [-1.5] + a_cells() + [19.5], vents=[(6., .6), (13.2, -.6)]); paper('a', (-3, 1.5), (21, 1.5), holes=[(px - pw + 3, px + pw + 3, pz - ph, pz + ph)]); paper('a', (18, -1.5), (0, -1.5)); paper('a', (21, 1.5), (21, -1.5)); paper('a', (-3, -1.5), (-3, 1.5))
quads('a.patch', [([(px - pw, 1.5, pz - ph), (px + pw, 1.5, pz - ph), (px + pw, 1.5, pz + ph), (px - pw, 1.5, pz + ph)], None, None)], 'wallpaper'); plate('a', '1', (21, 0., 1.55), '-x'); clock('a', (21, 0., 2.42), '-x'); plate('a', '4', (-1.5, 1.5, 1.55), '-y'); clock('a', (-1.5, 1.5, 2.42), '-y')
for x, y, f in ((3.6, -1.5, '+y'), (12.6, 1.5, '-y'), (16.2, -1.5, '+y')): outlet('a', (x, y, .34), f)
# ---------------------------------------------------------------- B
run('b', 'y', B['x'], 0., b_cells(), vents=[(-9., .6), (-18., -.6)]); paper('b', (21, -1.5), (21, -25.5)); paper('b', (18, -25.5), (18, -1.5))
# ---------------------------------------------------------------- D, both ends, and the room between them
run('ds', 'y', D['x'], 0., [-24.]); paper('ds', (0, -22.5), (0, -25.5)); paper('ds', (-3, -25.5), (-3, -22.5)); run('dn', 'y', D['x'], 0., [-3.]); paper('dn', (0, -1.5), (0, -4.5)); paper('dn', (-3, -4.5), (-3, -1.5))
RX0, RX1, RY0, RY1 = D['x'] - D['hx'], D['x'] + D['hx'], D['r0'], D['r1']; V9 = [-4.5 + .6 * k for k in range(16)]; rl = [(y, v) for y in (-21., -18., -15., -12., -9., -6.) for v in (-3., 0., 3.)]
floor('r', 'y', D['x'], 0., RY0, RY1, -4.5, 4.5); ceiling('r', 'y', D['x'], 0., line(RY0, RY1), V9, rl, vents=[(-19.2, 1.8), (-7.8, 1.8)])
for y, v in rl: lamp('r', 'y', D['x'], 0., y, v, 1 if y < -13.5 else 2, 1., 'lensred' if y < -13.5 else 'lensblue')
for a, b in (((RX1, RY0), (0, RY0)), ((-3, RY0), (RX0, RY0)), ((RX0, RY1), (-3, RY1)), ((0, RY1), (RX1, RY1)), ((RX0, RY0), (RX0, RY1)), ((RX1, RY1), (RX1, RY0))): paper('r', a, b)
ym, dr = D['ym'], DRUM['r'] + .09; M = []
for s in (-1, 1):
    x0, x1 = (RX0, D['x'] - dr) if s < 0 else (D['x'] + dr, RX1); n = 3; w = (x1 - x0) / n
    for k in range(n + 1): M.append(((.05, .09, 3.), (x0 + k * w + (.025 if k == 0 else -.025 if k == n else 0), ym, 1.5), 'z- z+', None))
    M += [((x1 - x0, .09, .10), ((x0 + x1) / 2, ym, .05), 'z- x- x+', None), ((x1 - x0, .09, .06), ((x0 + x1) / 2, ym, 2.97), 'z+ x- x+', None), ((x1 - x0, .05, .04), ((x0 + x1) / 2, ym, 1.02), 'x- x+', None)]
    for k in range(n): a, b = x0 + k * w + .025, x0 + (k + 1) * w - .025; [quads('r.glass', [([(a, ym, z0), (b, ym, z0), (b, ym, z1), (a, ym, z1)], None, None)], 'glass') for z0, z1 in ((.10, 1.0), (1.04, 2.94))]
for m in M: box('r.small', m[0], m[1], 'steel', bevel=.003, drop='')
cx, cy = DRUM['x'], DRUM['y']; ring = lambda r, a0, a1, n: [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
lathe('r.small', [(dr + .06, 0.), (dr + .06, .012), (dr - .02, .016), (dr - .02, .0)], (cx, cy, 0), 'steel', n=72); lathe('r.small', [(dr - .04, 2.93), (dr + .05, 2.93), (dr + .05, 3.0)], (cx, cy, 0), 'steel', n=72)
half = DRUM['arc'] / 2
for mid in (90, 270):                                                                                  # closed: the two leaves stand to the south and to the north
    n = 33; Po, Pi = ring(DRUM['r'], mid - half, mid + half, n), ring(DRUM['r'] - .07, mid - half, mid + half, n); arc = math.radians(DRUM['arc']) * DRUM['r']
    for pts, flip in ((Po, 0), (Pi, 1)):
        bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); zs = [.035, .6, 1.2, 1.8, 2.4, 2.90]; W = [[bm.verts.new((*p, z)) for z in zs] for p in pts]
        for i in range(n - 1):
            for j in range(5): k = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; k = k[::-1] if flip else k; f = bm.faces.new([W[a][b] for a, b in k]); [setattr(l[L], 'uv', ((-1 if flip else 1) * a / (n - 1) * round(arc / .15) * .1, zs[b] / 1.5)) for l, (a, b) in zip(f.loops, k)]
        emit('r.drum', bm, 'wallpaper', uv=True)
    for a in (mid - half, mid + half): t = math.radians(a); r_ = DRUM['r'] - .035; box('r.drum', (.085, .020, 2.865), (cx + r_ * math.cos(t), cy + r_ * math.sin(t), 1.4675), 'steel', bevel=.003, rot=Matrix.Rotation(t, 3, 'Z'))
    for z in (.022, 2.912):
        bm = bmesh.new(); R_ = [[bm.verts.new((*p, zz)) for zz in (z - .013, z + .013)] for p in ring(DRUM['r'] + .012, mid - half, mid + half, n)], [[bm.verts.new((*p, zz)) for zz in (z - .013, z + .013)] for p in ring(DRUM['r'] - .085, mid - half, mid + half, n)]
        for i in range(n - 1): a, b, c, d = R_[0][i], R_[0][i + 1], R_[1][i], R_[1][i + 1]; bm.faces.new((a[0], b[0], b[1], a[1])); bm.faces.new((d[0], c[0], c[1], d[1])); bm.faces.new((a[1], b[1], d[1], c[1])); bm.faces.new((c[0], d[0], b[0], a[0]))
        emit('r.drum', bm, 'steel')
quads('r.drum', [([(cx + s * x, cy + y, .004) for x, y in q], None, None) for s in (1,) for q in (((-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9)),)], 'steel')
def chair(x, y, face, tilt=0.):
    """moulded shell on a steel beam, facing +x or -x"""
    s = 1 if face == '+x' else -1; n, m = 13, 17; prof = [(.235, .418), (.215, .432), (.15, .428), (.05, .418), (-.06, .412), (-.14, .418), (-.185, .445), (-.205, .50), (-.215, .58), (-.228, .66), (-.245, .74), (-.262, .80), (-.272, .825)]; pr = np.array(prof); u = np.linspace(0, 1, m); t = np.linspace(0, 1, len(pr)); pu = np.stack([np.interp(u, t, pr[:, k]) for k in (0, 1)], 1); pu = np.stack([np.convolve(np.pad(pu[:, k], 1, 'edge'), [.25, .5, .25], 'valid') for k in (0, 1)], 1)
    for th, flip in ((0., False), (.010, True)):
        bm = bmesh.new(); W = []
        for i, (a, z) in enumerate(pu):
            d = np.gradient(pu, axis=0)[i]; d /= np.linalg.norm(d); nn = np.array([d[1], -d[0]]); w = np.interp(u[i], [0, .08, .45, .55, .9, 1], [.205, .222, .222, .215, .200, .165]); W.append([])
            for j in range(n): v = j / (n - 1) * 2 - 1; cup = .045 * abs(v) ** 3; q = np.array([a, z]) - nn * (cup * (-1)) * 1. - nn * th * 1.; W[-1].append(bm.verts.new((x + s * q[0], y + s * w * v, q[1])))
        for i in range(m - 1):
            for j in range(n - 1): q = [W[i][j], W[i][j + 1], W[i + 1][j + 1], W[i + 1][j]]; bm.faces.new(q[::-1] if flip else q)
        emit('r.chairs', bm, 'plastic')
for x, f in ((RX0 + .42, '+x'), (RX1 - .42, '-x')):
    for m_ in (-1, 1):
        ys = [ym + m_ * (3.4 + .56 * k) for k in range(5)]; [chair(x, y, f) for y in ys]; s = 1 if f == '+x' else -1; y0, y1 = min(ys) - .20, max(ys) + .20; box('r.chairs', (.045, y1 - y0, .045), (x - s * .02, (y0 + y1) / 2, .375), 'black', bevel=.004)
        for y in (ys[0] + m_ * .28, ys[3] + m_ * .28): box('r.chairs', (.04, .04, .36), (x - s * .02, y, .18), 'black', bevel=.004); box('r.chairs', (.46, .05, .022), (x - s * .02, y, .012), 'black', bevel=.005)
# ---------------------------------------------------------------- E: the same corner later. one more turning, one tile on the floor, half the lamps gone
Z = Z_E; run('e', 'y', D['x'], Z, [-3.]); paper('e', (0, -1.5), (0, -4.5), Z); paper('e', (-3, -4.5), (-3, 1.5), Z); tx, ty = TILE['x'], TILE['y']; run('e', 'x', 0., Z, [-1.5, 1.5, 4.5, 7.5], levels=[1., 0., .0, 1.], skip=[(tx, ty)], vents=[(6., .6)]); paper('e', (-3, 1.5), (6, 1.5), Z); paper('e', (9, -1.5), (0, -1.5), Z); paper('e', (9, 1.5), (9, -1.5), Z)
paper('e', (6, 1.5), (6, STUB), Z); paper('e', (9, STUB), (9, 1.5), Z); floor('e', 'y', 7.5, Z, 1.5, STUB); ceiling('e', 'y', 7.5, Z, line(1.5, STUB), CV, [(3., 0.)]); lamp('e', 'y', 7.5, Z, 3., 0., 0, 0.); plate('e', '5', (9, 0., Z + 1.55), '-x'); plate('e', '4', (-1.5, 1.5, Z + 1.55), '-y'); clock('e', (-1.5, 1.5, Z + 2.42), '-y'); outlet('e', (3.6, -1.5, Z + .34), '+y')
h0, h1 = Z + H + .012, Z + H + .9; a0, a1, b0, b1 = tx - .9, tx + .9, ty - .9 + .0, ty + .9; quads('e.ceil', [([(a0, b0, h1), (a0, b1, h1), (a1, b1, h1), (a1, b0, h1)], None, (.5, .5, .5)), ([(a0, b0, h0), (a1, b0, h0), (a1, b0, h1), (a0, b0, h1)][::-1], None, (.5, .5, .5)), ([(a0, b1, h0), (a0, b1, h1), (a1, b1, h1), (a1, b1, h0)][::-1], None, (.5, .5, .5)), ([(a0, b0, h0), (a0, b0, h1), (a0, b1, h1), (a0, b1, h0)][::-1], None, (.5, .5, .5)), ([(a1, b0, h0), (a1, b1, h0), (a1, b1, h1), (a1, b0, h1)][::-1], None, (.5, .5, .5))], 'ply')
boxes('e.edge', [((3.4, .04, .30), (7.5, STUB + .0, Z - .152), 'y-', None), ((3.4, .04, .30), (7.5, STUB, Z + H + .16), 'y-', None), ((.2, .04, 3.6), (5.9, STUB, Z + 1.5), 'y-', None), ((.2, .04, 3.6), (9.1, STUB, Z + 1.5), 'y-', None)], 'ply')
# ---------------------------------------------------------------- the hall without a roof
segs, hl = maze(); hx0, hx1, hy0, hy1 = HALL['x0'], HALL['x1'], HALL['y0'], HALL['y1']; TH = .10; quads('hall.floor', [([(hx0, hy1, 0), (hx1, hy1, 0), (hx1, hy0, 0), (hx0, hy0, 0)], None, None)], 'carpet')
wall('hall.near', (hx0, hy0), (hx1, hy0), 0, 3.6, 'wallpaper', [(D['x'] - 1.5 - hx0, D['x'] + 1.5 - hx0, 0, 3.), (B['x'] - 1.5 - hx0, B['x'] + 1.5 - hx0, 0, 3.)], depth=0); [skirt('hall', a, b, 0) for a, b in (((hx0, hy0), (-3, hy0)), ((0, hy0), (18, hy0)), ((21, hy0), (hx1, hy0)))]
boxes('hall.cap', [((hx1 - hx0, .24, .04), ((hx0 + hx1) / 2, hy0 + .10, 3.62), 'z-', None)], 'enamel')
for (x0, y0), (x1, y1) in segs:
    near = max(y0, y1) > -52 and -8 < (x0 + x1) / 2 < 26; r = 'hall.near' if near else 'hall.walls'; al = abs(x1 - x0) > abs(y1 - y0); e = TH
    if al: a, b = min(x0, x1) - e, max(x0, x1) + e; c = [((b, y0 + TH), (a, y0 + TH)), ((a, y0 - TH), (b, y0 - TH)), ((a, y0 + TH), (a, y0 - TH)), ((b, y0 - TH), (b, y0 + TH))]
    else: a, b = min(y0, y1) - e, max(y0, y1) + e; a, b = (a, min(b, hy0 - .0)); c = [((x0 + TH, a), (x0 + TH, b)), ((x0 - TH, b), (x0 - TH, a)), ((x0 - TH, a), (x0 + TH, a)), ((x0 + TH, b), (x0 - TH, b))]
    meets = lambda x, y: any((abs(u1 - u0) > abs(w1 - w0)) != al and min(u0, u1) - .01 < x < max(u0, u1) + .01 and min(w0, w1) - .01 < y < max(w0, w1) + .01 for (u0, w0), (u1, w1) in segs)      # the end of a wall lies in the face of the one it runs into: leave it out, both would bake black
    ends = [(min(x0, x1), y0), (max(x0, x1), y0)] if al else [(x0, min(y0, y1)), (x0, max(y0, y1))]
    for n, (p, q) in enumerate(c): n > 1 and meets(*ends[n - 2]) or wall(r, p, q, 0, 3., 'wallpaper', depth=0); skirt('hall', p, q, 0)
    sz = (b - a, 2 * TH + .03) if al else (2 * TH + .03, b - a); boxes('hall.cap', [((*sz, .03), ((a + b) / 2 if al else x0, y0 if al else (a + b) / 2, 3.012 + (0 if al else .004)), 'z-', None)], 'enamel')
plate('hall', '2', (19.5, -31.5 + TH, 1.55), '+y'); plate('hall', '3', (-3 + TH, -27., 1.55), '+x')
rows = sorted({y for _, y, _ in hl}); boxes('hall.rail', [((hx1 - hx0, .045, .06), ((hx0 + hx1) / 2, y, 3.075), '', None) for y in rows], 'enamel')
for x, y, on in hl:
    if any(abs(x - q) < .01 and abs(y + 27) < .01 for q in ()): continue
    boxes('hall.lamps', [((.60, 1.20, .085), (x, y, 3.0025), 'z-', None), ((.60, .02, .012), (x, y - .59, 2.954), 'z+', None), ((.60, .02, .012), (x, y + .59, 2.954), 'z+', None), ((.02, 1.16, .012), (x - .29, y, 2.954), 'z+', None), ((.02, 1.16, .012), (x + .29, y, 2.954), 'z+', None)], 'enamel'); w, l = .28, .58
    for z, up, n in ((2.956, False, 'lens'), (3.0465, True, 'lensup')):
        q = [(x - w * (.35 if up else 1), y - l, z), (x + w * (.35 if up else 1), y - l, z), (x + w * (.35 if up else 1), y + l, z), (x - w * (.35 if up else 1), y + l, z)]; quad('hall.lens', q if up else q[::-1], n if on else 'lensoff', uv=(0, 0, 1, 1) if up else (0, 1, 1, 0))
    LAMPS.append((x, y, 2.95, 'y', 0, 1. if on else 0.)); on and LAMPS.append((x, y, 3.05, 'y', 0, -.12))                              # a little light goes up
boxes('hall.cap', [((hx1 - hx0, .06, .34), ((hx0 + hx1) / 2, hy1, -.17), 'z+', None), ((.06, hy0 - hy1, .34), (hx0, (hy0 + hy1) / 2, -.17), 'z+', None), ((.06, hy0 - hy1, .34), (hx1, (hy0 + hy1) / 2, -.17), 'z+', None)], 'ply')
def cuts(c):
    r, q = c.split('.'); L = []
    if r == 'b': L += [(1, np.arange(B['t1'], B['t0'] + .01, .20))]
    if r == 'hall' and q != 'plate': L += [(1, np.arange(FOLD['y'] - FOLD['arc'], FOLD['y'] + .01, FOLD['arc'] / 56))]
    if r == 'hall' and q in ('base', 'cap', 'rail'): L += [(0, np.arange(HALL['x0'] + .75, HALL['x1'], 1.5))] + ([(1, np.r_[np.arange(FOLD['y'] + .75, HALL['y0'], 1.5), np.arange(HALL['y1'] + .75, FOLD['y'] - FOLD['arc'], 1.5)])] if q != 'rail' else [])
    if r != 'hall' and q == 'base': L += [(0, np.arange(-6, 21, .6) + .3), (1, np.arange(-25.5, 4.7, .6) + .3)]
    return L
out = finish(cuts, weighted=('r.small', 'r.chairs')); T = {}
for n, o in sorted(out.items()): t = sum(len(p.vertices) - 2 for p in o.data.polygons); T[n.split('.')[0]] = T.get(n.split('.')[0], 0) + t; print(f'{n:14s} {t:8d} tris  {[m.name for m in o.data.materials]}')
print(T, 'TOTAL', sum(T.values()), 'lamps', len(LAMPS)); json.dump(dict(lamps=LAMPS), open(ROOT / 'data/lamps.json', 'w')); bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'data/fifth.blend'), compress=True); print('BUILT')
