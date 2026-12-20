"""blender -b --factory-startup -P build.py      models the atrium -> data/atrium.blend, data/collision.json, data/census.txt
Chunks: <area>.<piece>; pieces called 'fx', 'plants', 'small' take their light per vertex, all others from the lightmap."""
import bpy, sys, math, json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT))
from dim import *; from kit import *
from mathutils import Euler
bpy.ops.wm.read_factory_settings(use_empty=True); G = np.random.default_rng(20)
COR_Y0, COR_Y1 = COR['y'] - COR['w'] / 2, COR['y'] + COR['w'] / 2
# ================================================================ floors, ceilings
VP, VN = rrect(VX, VY, VR, 8); outer = lambda d: VP + VN * d
def to_wall(d=0.):
    """the rounded ring pushed out to the rectangular walls"""
    P = VP.copy(); n = 9
    for k in range(4): seg = slice(k * n, k * n + n); sx, sy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k]; a = np.linspace(0, 1, n); c0 = (sx * (WX - d), VP[seg][0 if k % 2 == 0 else -1][1]); c1 = (VP[seg][-1 if k % 2 == 0 else 0][0], sy * (WY - d)); q = [c0] * 4 + [(sx * (WX - d), sy * (WY - d))] + [c1] * 4; P[seg] = q if k % 2 == 0 else q[::-1]
    return P
PP, PN = rrect(PIT['hx'], PIT['hy'], PIT['r'], 8, PIT['cx'], PIT['cy']); rim = PP + PN * .32
slab('lobby.floor', [VP + VN * -.02, rim], 0., 'terrazzo', cut=(12.3,)); slab('lobby.floor', [outer(1.14), outer(-.02)], 0., 'border', cut=(12.3,)); R_ = [(WX, -WY), (WX, WY), (-WX, WY), (-WX, -WY)]; slab('lobby.floor', [R_, outer(1.14)], 0., 'terrazzo', cut=(12.3,))
COL.append(('box', (2 * WX, 2 * WY, .2), (0, 0, -.1)))                                              # the pit has its own floor; collision keeps the lobby level simple
for z, nm in ((Z1, 'g1'), (Z2, 'g2')):
    slab(nm + '.floor', [R_, outer(PT - .02)], z, 'carpet', cut=(12.3,)); slab(nm + '.soffit', [R_, outer(.20)], z - SLAB, 'ceiling', up=False, cut=(12.3,)); COL.append(('ring', z))
slab('roof.ceiling', [R_, outer(.0)], ZC, 'ceiling', up=False, cut=(12.3,))
OP, ON = rrect(OX, OY, .45, 8); slab('roof.ceiling', [VP, OP], ZC, 'ceiling', up=False, cut=(12.3,)); sweep('roof.ceiling', [(0, ZL), (0, ZC)], OP, ON, 'concrete', closed=True, caps=False)
# ================================================================ gallery bands
prof = [(.34, 0), (.34, .90), (.32, .94), (.29, .94), (.29, .80), (.05, .80), (.05, .90), (.035, .92), (.015, .91), (0, .88), (0, -.53), (.02, -.55), (.22, -.55), (.22, -.44)]; bm_ = ['paint', 'concrete', 'concrete', 'concrete', 'gravel', 'concrete', 'concrete', 'concrete', 'concrete', 'rib', 'concrete', 'concrete', 'concrete']
def gap_path(y0, y1):
    """the ring, cut open on its west side between y0 and y1, starting south of the gap"""
    P, N = rrect(VX, VY, VR, 8); i = int(np.argmax((P[:, 0] < -VX + 1e-6) & (P[:, 1] < 0))); P, N = np.roll(P, -i, 0), np.roll(N, -i, 0); return np.r_[[(-VX, y0)], P, [(-VX, y1)]], np.r_[[(-1., 0.)], N, [(-1., 0.)]]
def dense(P, N, step=2.25):
    Q, M = [P[0]], [N[0]]
    for a, b, n0, n1 in zip(P, P[1:], N, N[1:]):
        k = max(1, int(round(np.linalg.norm(b - a) / step)))
        for j in range(1, k + 1): Q.append(a + (b - a) * j / k); M.append(n1 if j == k else n0)
    return np.array(Q), np.array(M)
gP, gN = dense(*gap_path(SY[0], SY[1])); sweep('g1.band', prof, gP, gN, bm_, z=Z1); cP, cN = VP, VN; i = int(np.argmax(VP[:, 1] < 0)); sweep('g2.band', prof, *dense(np.r_[VP, VP[:1]], np.r_[VN, VN[:1]]), bm_, z=Z2, caps=False)
slab('g1.floor', [[(-VX - PT, SY[0]), (-VX, SY[0]), (-VX, SY[1]), (-VX - PT, SY[1])]], Z1, 'carpet'); box('g1.band', (PT, SY[1] - SY[0], .55), (-VX - PT / 2, (SY[0] + SY[1]) / 2, Z1 - .2775), 'concrete', 0, drop='z+ x-')
for z, (P, N), cl in ((Z1, (gP, gN), False), (Z2, (VP, VN), True)):                                     # brass rail on the gallery side
    q = np.c_[P + N * .325, np.full(len(P), z + 1.02)]; tube(('g1' if not cl else 'g2') + '.fx', q, .021, 'brass', 8, closed=cl)
    Q, M = dense(np.r_[P, P[:1]] if cl else P, np.r_[N, N[:1]] if cl else N, 1.5); [tube(('g1' if not cl else 'g2') + '.fx', [(*(p + n * .315), z + .93), (*(p + n * .325), z + 1.015)], .009, 'brass', 6, caps=False) for p, n in zip(Q[1:], M[1:])]
# ================================================================ columns
for x, y in [(s * (VX + COLD), y) for s in (-1, 1) for y in COL_L] + [(x, s * (VY + COLD)) for s in (-1, 1) for x in COL_S]:
    for k, (a, b) in enumerate(((0, Z1 - SLAB), (Z1, Z2 - SLAB), (Z2, ZC))):
        c = ('lobby', 'g1', 'g2')[k] + '.columns'; lathe(c, [(COLR, a + .10), (COLR, b)], (x, y, 0), 'rib', 24); lathe(c, [(COLR + .02, a), (COLR + .02, a + .09), (COLR, a + .10)], (x, y, 0), 'brass', 24); lathe(c, [(COLR, b - .05), (COLR + .015, b - .045), (COLR + .015, b)], (x, y, 0), 'brass', 24)
    COL.append(('box', (2 * COLR, 2 * COLR, ZC), (x, y, ZC / 2)))
# ================================================================ walls of the galleries: doors, sconces, number plates
DW, DH, DD = .98, 2.12, .16
def door(ch, o, d, n, z, num, knob=1):
    """o: plan point at the middle of the opening on the wall face, d: right hand direction seen from the gallery, n: out of the wall"""
    o, d, n = np.array(o), np.array(d), np.array(n); P = lambda s, q, h: (*(o + d * s + n * q), z + h); ax = abs(d[0]) > .5; sz = lambda w, t, h: (w, t, h) if ax else (t, w, h)
    box(ch + '.walls', sz(DW - .01, .045, DH - .01), P(0, -DD + .022, DH / 2), 'walnut', .003, off=(G.random(), G.random()))
    for s in (-1, 1): box(ch + '.walls', sz(.09, .05, DH + .09), P(s * (DW / 2 + .045), .012, (DH + .09) / 2), 'walnut', .006)
    box(ch + '.walls', sz(DW, .05, .09), P(0, .012, DH + .045), 'walnut', .006, up='x' if ax else 'y')
    f = {(1, 0): '+x', (-1, 0): '-x', (0, 1): '+y', (0, -1): '-y'}[tuple(int(round(v)) for v in n)]
    if num: sign(ch + '.small', 'n' + num, P(0, -DD + .0475, 1.62), .13, .066, f); sign(ch + '.small', 'black', P(0, -DD + .047, 1.50), .016, .016, f)
    R = Euler((0, math.pi / 2, 0)).to_matrix() if not ax else Euler((math.pi / 2, 0, 0)).to_matrix(); k = P(knob * (DW / 2 - .075), -DD + .045, 1.0); s = 1 if (n[0] > .5 or n[1] < -.5) else -1
    lathe(ch + '.small', [(.026, 0), (.026, s * .006), (.011, s * .010), (.010, s * .034), (.025, s * .042), (.029, s * .054), (.022, s * .066), (0, s * .069)][::s], k, 'brass', 12, rot=R)
def sconce(ch, o, n, z, on):
    o, n = np.array(o), np.array(n); c = (*(o + n * .085), z); box(ch + '.small', (.05 if abs(n[0]) > .5 else .10, .10 if abs(n[0]) > .5 else .05, .16), (*(o + n * .025), z), 'brass', .006); lathe(ch + '.small', [(.052, -.15), (.055, -.15), (.055, .15), (.052, .15), (.050, .12)], c, 'brass', 18); lathe(ch + '.small', [(.050, -.12), (.052, -.15)], c, 'brass', 18); [lathe(ch + '.small', p, c, 'lamp1' if on else 'lampoff', 12) for p in ([(.0, -.12), (.050, -.12)], [(.050, .12), (.0, .12)])]
SC = []
def gallery_walls(z, ch, top, floor_no):
    k = 1; zs = [(z, 'walnut'), (z + .14, 'vinyl')]
    for side, a, b, cs, d, n in (('w', (-WX, -WY), (-WX, WY), LB, (0, 1), (1, 0)), ('n', (-WX, WY), (WX, WY), SB, (1, 0), (0, -1)), ('e', (WX, WY), (WX, -WY), LB[::-1], (0, -1), (-1, 0)), ('s', (WX, -WY), (-WX, -WY), SB[::-1], (-1, 0), (0, 1))):
        H, D_ = [], []; ln = math.dist(a, b)
        for c in cs:
            o = (a[0], c) if side in 'we' else (c, a[1]); s = abs((c - a[1]) if side in 'we' else (c - a[0]))
            if side == 'w' and z == Z1 and c == -4.5: H.append((s - COR['w'] / 2, s + COR['w'] / 2, z, z + COR['h'])); continue
            H.append((s - DW / 2, s + DW / 2, z, z + DH)); D_.append(o)
        wall(ch + '.walls', a, b, z, top, None, [h for h in H if h[1] - h[0] < 1.5] + [(*h, 0) for h in H if h[1] - h[0] > 1.5], DD, 'walnut', zs)
        for o in D_: door(ch, o, d, n, z, f'{floor_no}{k:02d}', 1 if k % 2 else -1); k += 1
        for i, c in enumerate([(u + v) / 2 for u, v in zip(cs, cs[1:])]):
            on = G.random() > .22; o = (a[0], c) if side in 'we' else (c, a[1]); sconce(ch, o, n, z + 1.78, on); SC.append((o[0] + n[0] * .085, o[1] + n[1] * .085, z + 1.78, n[0], n[1], on))
        dd = np.array(b) - np.array(a); dd = dd / ln; m_ = np.array(a) + dd * ln / 2 + np.array(n) * .012; box(ch + '.walls', (.024 if side in 'we' else ln, ln if side in 'we' else .024, .06), (*m_, top - .03), 'walnut', .003, up='y' if side in 'we' else 'x')
gallery_walls(Z1, 'g1', Z2 - SLAB, 1); gallery_walls(Z2, 'g2', ZC, 2)
# the corridor where the take begins
y0, y1, x0, hz = COR_Y0, COR_Y1, COR['x0'], Z1 + COR['h']; quad('cor.shell', [(x0, y0, Z1), (-WX, y0, Z1), (-WX, y1, Z1), (x0, y1, Z1)], 'carpet'); quad('cor.shell', [(x0, y1, hz), (-WX, y1, hz), (-WX, y0, hz), (x0, y0, hz)], 'ceiling')
ds = [1.9, 5.3]; hl = [(s - DW / 2, s + DW / 2, Z1, Z1 + DH) for s in ds]; zs = [(Z1, 'walnut'), (Z1 + .14, 'vinyl')]; wall('cor.shell', (x0, y1), (-WX, y1), Z1, hz, None, hl, DD, 'walnut', zs); wall('cor.shell', (-WX, y0), (x0, y0), Z1, hz, None, hl, DD, 'walnut', zs); wall('cor.shell', (x0, y0), (x0, y1), Z1, hz, None, [(y1 - y0 - 1.44, .46 + 1., Z1, Z1 + DH)] if 0 else [(.46, .46 + DW, Z1, Z1 + DH)], DD, 'walnut', zs)
for i, s in enumerate(ds): door('cor', (x0 + s, y1), (1, 0), (0, -1), Z1, f'{19 + i * 2 + 100}', 1); door('cor', (-WX - s, y0), (-1, 0), (0, 1), Z1, f'{20 + i * 2 + 100}', -1)
door('cor', (x0, COR['y']), (0, 1), (1, 0), Z1, None); sign('cor.small', 'exit', (x0 + .02, COR['y'], Z1 + 2.28), .36, .155, '+x', 'exitsign')
for s in (-1, 1): box('g1.walls', (.06, .10, COR['h'] + .10), (-WX + .02, COR['y'] + s * (COR['w'] / 2 + .05), Z1 + COR['h'] / 2 + .05), 'walnut', .006)
box('g1.walls', (.06, COR['w'], .10), (-WX + .02, COR['y'], hz + .05), 'walnut', .006, up='y')
# ================================================================ stair
a1 = SX + 10 * TREAD; b1 = a1 + LAND; zl = Z1 - 11 * RISE; ym, yw = sum(SY) / 2, SY[1] - SY[0]
for k in range(1, 23):
    z = Z1 - k * RISE; xa = SX + (k - 1) * TREAD if k <= 11 else b1 + (k - 12) * TREAD; xb = a1 + LAND if k == 11 else xa + TREAD
    quad('stair.steps', [(xa, SY[0], z), (xa, SY[1], z), (xa, SY[1], z + RISE), (xa, SY[0], z + RISE)][::-1], 'border') if 0 else quad('stair.steps', [(xa, SY[0], z), (xa, SY[1], z), (xa, SY[1], z + RISE), (xa, SY[0], z + RISE)], 'border'); quad('stair.steps', [(xa, SY[0], z), (xb + .02, SY[0], z), (xb + .02, SY[1], z), (xa, SY[1], z)], 'border'); box('stair.steps', (.034, yw, .02), (xb + .006, ym, z - .006), 'brass', .004, up='y')
k = 23; quad('stair.steps', [(STAIR_END, SY[0], 0), (STAIR_END, SY[1], 0), (STAIR_END, SY[1], RISE), (STAIR_END, SY[0], RISE)], 'border'); box('stair.steps', (.034, yw, .02), (SX + .006, ym, Z1 - .006), 'brass', .004, up='y')
top = [(SX, Z1 + .92), (a1, zl + RISE + .86), (b1, zl + .92), (STAIR_END - .1, .30 + .86), (STAIR_END + .12, 1.0)]; bot = [(SX, Z1 - .55), (a1 + .1, zl - .34), (b1 - .05, zl - .34), (STAIR_END - .95, 0.), (STAIR_END + .12, 0.)]
for s, yy in ((-1, SY[0]), (1, SY[1])):
    for f in (0, 1):                                                                                  # outer and inner cheek
        y = yy + s * .16 * (1 - f); bm = bmesh.new(); out = (s > 0) != bool(f); pts = [(x, y, z) for x, z in bot] + [(x, y, z) for x, z in top[::-1]]; V = [bm.verts.new(p) for p in pts]; fc = bm.faces.new(V if not out else V[::-1]); emit('stair.cheeks', bm, 'rib' if not f else 'paint')
    for (xa, za), (xb, zb) in zip(top, top[1:]): q = [(xa, yy, za), (xb, yy, zb), (xb, yy + s * .16, zb), (xa, yy + s * .16, za)]; quad('stair.cheeks', q if s > 0 else q[::-1], 'concrete')
    q = [(STAIR_END + .12, yy, 0), (STAIR_END + .12, yy + s * .16, 0), (STAIR_END + .12, yy + s * .16, 1.), (STAIR_END + .12, yy, 1.)]; quad('stair.cheeks', q if s > 0 else q[::-1], 'concrete')
    tube('stair.fx', [(x, yy - s * .05, z + .04) for x, z in top], .021, 'brass', 8); [tube('stair.fx', [(x, yy + s * .03, z - .06), (x, yy - s * .05, z + .02)], .009, 'brass', 6, caps=False) for x, z in ((SX + .3, Z1 + .80), (a1, top[1][1]), (b1, top[2][1]), (STAIR_END - .4, 1.36))]
for (xa, za), (xb, zb) in zip(bot[:3], bot[1:4]): quad('stair.cheeks', [(xa, SY[1] + .16, za), (xb, SY[1] + .16, zb), (xb, SY[0] - .16, zb), (xa, SY[0] - .16, za)], 'concrete')
COL.append(('ramp', (SX, Z1), (STAIR_END, 0), SY)); [COL.append(('box', (STAIR_END - SX, .16, Z1 + .9), ((SX + STAIR_END) / 2, yy + s * .08, (Z1 + .9) / 2))) for s, yy in ((-1, SY[0]), (1, SY[1]))]
# ================================================================ lobby walls: walnut panels, brass joints
H0 = Z1 - SLAB
def joints(side, at, lo, hi, skip=()):
    p = lo + .75
    while p < hi - .3:
        if not any(a < p < b for a, b in skip): box('lobby.walls', (.012, .02, H0) if side in 'we' else (.02, .012, H0), ((at, p, H0 / 2) if side in 'we' else (p, at, H0 / 2)), 'brass', .002)
        p += 1.5
def dbl(side, at, c, text):
    """pair of ballroom doors"""
    n = 1 if side == 'w' else -1; f = '+x' if n > 0 else '-x'
    for s in (-1, 1): box('lobby.walls', (.05, .98, 2.28), (at - n * .12, c + s * .495, 1.14), 'walnut', .004, off=(G.random(), 0)); box('lobby.small', (.03, .05, .62), (at - n * .06, c + s * .10, 1.12), 'brass', .008); box('lobby.small', (.012, .92, .22), (at - n * .09, c + s * .495, .13), 'brass', .003)
    for s in (-1, 1): box('lobby.walls', (.07, .10, 2.40), (at + n * .02, c + s * 1.05, 1.20), 'brass', .006)
    box('lobby.walls', (.07, 2.2, .10), (at + n * .02, c, 2.35), 'brass', .006); sign('lobby.small', text, (at + n * .03, c, 2.58), 1.25, .18, f)
W_ = [(-9, 'ball_a'), (0, 'ball_b')]; H = [(c + WY - 1.0, c + WY + 1.0, 0, 2.30) for c, _ in W_] + [(4.5 + WY - 1.9, 4.5 + WY + 1.9, .0, 2.7)]
wall('lobby.walls', (-WX, -WY), (-WX, WY), 0, H0, 'walnut', H[:2], .15, 'walnut'); [dbl('w', -WX, c, t) for c, t in W_]; joints('w', -WX, -WY, WY, [(c - 1.1, c + 1.1) for c, _ in W_] + [(2.4, 6.6)])
wall('lobby.walls', (WX, WY), (WX, -WY), 0, H0, 'walnut', [(WY - 9 - 1., WY - 9 + 1., 0, 2.3)], .15, 'walnut'); dbl('e', WX, 9, 'ball_b'); joints('e', WX, -WY, WY, [(7.9, 10.1), (-6.8, 2.3)])
wall('lobby.walls', (-WX, WY), (WX, WY), 0, H0, 'walnut', [], 0); joints('n', WY, -WX, -6.7); joints('n', WY, 6.7, WX); sign('lobby.mural', [0, 0, 1, 1], (0, WY - .03, 1.75), 13.2, 2.8, '-y', 'mural')
for s in (-1, 1): box('lobby.mural', (.05, .04, 2.9), (s * 6.63, WY - .02, 1.75), 'brass', .004)
for z in (.33, 3.17): box('lobby.mural', (13.3, .04, .05), (0, WY - .02, z), 'brass', .004)
# elevators on the south wall
E = [-4.5, 0, 4.5]; wall('lobby.walls', (WX, -WY), (-WX, -WY), 0, H0, 'walnut', [(WX - c - .65, WX - c + .65, 0, 2.25) for c in E], .16, 'brass'); joints('s', -WY, -WX, WX, [(c - .9, c + .9) for c in E])
for c in E:
    for s in (-1, 1): box('lobby.walls', (.645, .03, 2.245), (c + s * .3245, -WY - .14, 1.1225), 'brass', .003, off=(c * .3 + s, .2)); [box('lobby.walls', (.02, .012, 2.1), (c + s * (.12 + .13 * j), -WY - .120, 1.12), 'brass', .003) for j in range(4)]
    for s in (-1, 1): box('lobby.walls', (.09, .06, 2.34), (c + s * .695, -WY + .02, 1.17), 'brass', .006)
    box('lobby.walls', (1.3, .06, .09), (c, -WY + .02, 2.295), 'brass', .006); sign('lobby.small', 'floors', (c, -WY + .014, 2.58), .44, .11, '+y', 'indicator'); box('lobby.small', (.48, .02, .15), (c, -WY + .004, 2.58), 'brass', .004); box('lobby.small', (.10, .014, .20), (c + 1.05, -WY + .007, 1.10), 'brass', .004); lathe('lobby.small', [(.017, 0), (.017, .006), (0, .008)], (c + 1.05, -WY + .014, 1.13), 'lamp2', 12, rot=Euler((-math.pi / 2, 0, 0)).to_matrix()); lathe('lobby.small', [(.017, 0), (.017, .006), (0, .008)], (c + 1.05, -WY + .014, 1.07), 'lampoff', 12, rot=Euler((-math.pi / 2, 0, 0)).to_matrix())
# telephones, west
box('lobby.walls', (.02, 3.8, .24), (-WX + .012, 4.5, 2.16), 'brass', .004); sign('lobby.small', 'phone', (-WX + .026, 4.5, 2.16), .70, .18, '+x')
for c in (3.4, 4.5, 5.6):
    q = [(.30, -.46), (.30, -.2)] + [(.30 * math.cos(t), .36 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(-.30, -.2), (-.30, -.46)]; nq = len(q) - 1
    for sc, fl in ((1., 1), (.90, -1)):
        bm = bmesh.new(); rows = [[bm.verts.new((-WX + x, c + a * sc, 1.52 + b * sc)) for a, b in q] for x in (.0, .56)]; F_ = [bm.faces.new((rows[0][i], rows[0][i+1], rows[1][i+1], rows[1][i])[::fl]) for i in range(nq)]; emit('lobby.hoods', bm, 'plastic', tint=(1, .42, .12))
    bm = bmesh.new(); A_, B_ = [[bm.verts.new((-WX + .56, c + a * s, 1.52 + b * s)) for a, b in q] for s in (1., .90)]; [bm.faces.new((A_[i], A_[i+1], B_[i+1], B_[i])) for i in range(nq)]; emit('lobby.hoods', bm, 'plastic', tint=(1, .42, .12))
    box('lobby.small', (.12, .22, .34), (-WX + .07, c, 1.42), 'plastic', .012, tint=(.06, .055, .05)); sign('lobby.small', 'dial', (-WX + .132, c + .03, 1.40), .13, .13, '+x'); tube('lobby.small', [(-WX + .155, c - .075, 1.30), (-WX + .175, c - .075, 1.33), (-WX + .175, c - .075, 1.51), (-WX + .155, c - .075, 1.54)], [.026, .015, .015, .026], 'plastic', 10, tint=(.05, .05, .05)); tube('lobby.small', [(-WX + .15, c - .075, 1.29)] + [(-WX + .15 + .02 * math.sin(t * 9), c - .075 + .10 * t, 1.29 - .26 * math.sin(math.pi * t)) for t in np.linspace(.1, 1, 9)], .006, 'plastic', 6, tint=(.05, .05, .05)); box('lobby.walls', (.34, .62, .03), (-WX + .17, c, 1.02), 'walnut', .006, up='y')
# reception, east
DX = WX - 2.55; pr = [(0, 0), (0, 1.06)]; PD, ND = np.array([(DX + .55, -6.6), (DX + .18, -6.45), (DX, -6.1), (DX, -2.25), (DX, 1.6), (DX + .18, 1.95), (DX + .55, 2.1), (WX - 1.1, 2.1)]), np.array([(-.3, -.95), (-.7, -.7), (-1, 0), (-1, 0), (-1, 0), (-.7, .7), (-.2, .98), (0, 1)]); ND = ND / np.linalg.norm(ND, axis=1)[:, None]
sweep('desk.body', [(-.10, .0), (-.10, .10), (0, .10), (0, 1.02)], PD[::-1], ND[::-1], ['steel', 'steel', 'walnut'], caps=False); sweep('desk.body', [(.05, 1.02), (.06, 1.03), (.06, 1.07), (.05, 1.08), (-.56, 1.08), (-.56, 1.02)], PD[::-1], ND[::-1], 'border'); sweep('desk.body', [(-.56, 1.02), (-.56, 0)], PD[::-1], ND[::-1], 'walnut', caps=False); [sweep('desk.body', [(.004, h), (.012, h), (.012, h + .02), (.004, h + .02)], PD[::-1], ND[::-1], 'brass') for h in (.24, .52, .80)]
COL.append(('box', (.7, 8.6, 1.08), (DX + .28, -2.25, .54))); sign('desk.small', 'desk', (WX - .02, -2.25, 2.86), 1.9, .28, '-x'); lathe('desk.small', [(.31, 0), (.33, .01), (.33, .05), (.31, .06), (.0, .06)], (WX, 1.35, 2.35), 'brass', 28, rot=Euler((0, -math.pi / 2, 0)).to_matrix()); CK = (WX - .064, 1.35, 2.35); bm = bmesh.new(); L_ = bm.loops.layers.uv.new('uv0'); V = [bm.verts.new((CK[0], CK[1] - .29 * math.cos(a), CK[2] + .29 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]; f = bm.faces.new(V); u0, v0, u1, v1 = SIGN['clock']; [setattr(l[L_], 'uv', ((u0 + u1) / 2 + (CK[1] - l.vert.co.y) / .29 * (u1 - u0) / 2 * .985, (v0 + v1) / 2 + (l.vert.co.z - CK[2]) / .29 * (v1 - v0) / 2 * .985)) for l in f.loops]; f.normal_update(); (f.normal.x > 0) and f.normal_flip(); emit('desk.small', bm, 'signs', uv=True)
for ang, ln, w in ((math.radians(95), .15, .016), (math.radians(48), .22, .011)): o = box('desk.small', (.006, w, ln), (0, 0, 0), 'plastic', 0, tint=(.05, .04, .03)); o.data.transform(Matrix.Translation((0, 0, ln / 2 - .03))); o.data.transform(Matrix.Rotation(ang, 4, 'X')); o.data.transform(Matrix.Translation((CK[0] - .008, CK[1], CK[2])))
kx = WX - .17                                                                                           # key rack
for j in range(6): box('desk.rack', (.34, 5.2, .022), (kx, -2.25, 1.15 + j * .235), 'walnut', .002, up='y')
for i in range(19): box('desk.rack', (.34, .020, 1.197), (kx, -2.25 - 2.59 + i * 5.18 / 18, 1.7375), 'walnut', .002)
box('desk.rack', (.36, 5.2, 1.15), (kx - .01, -2.25, .565), 'walnut', .004)
for i in range(18):
    for j in range(5):
        c, h = -2.25 - 2.59 + (i + .5) * 5.18 / 18, 1.161 + j * .235
        if G.random() < .62: lathe('desk.small', [(0, -.018), (.018, -.010), (.020, 0), (.018, .010), (0, .018)], (kx - .10, c + .02, h + .020), 'brass', 10, rot=Euler((.2, 1.2, G.uniform(0, 6))).to_matrix()); box('desk.small', (.05, .022, .004), (kx - .12, c - .04, h + .004), 'brass', .001, rot=Euler((0, 0, G.uniform(-.8, .8))).to_matrix())
        if G.random() < .18: box('desk.small', (.23, .11, .003), (kx - .02, c + G.uniform(-.04, .04), h + .016), 'signs', 0, rot=Euler((0, .12, G.uniform(-.2, .2))).to_matrix(), uv=None, tint=(.8, .75, .62)) if 0 else box('desk.small', (.23, .11, .003), (kx - .02, c + G.uniform(-.04, .04), h + .016), 'plastic', 0, rot=Euler((0, .12, G.uniform(-.2, .2))).to_matrix(), tint=(.78, .72, .58))
lathe('desk.small', [(.045, 0), (.045, .008), (.040, .012), (.042, .02), (.036, .045), (.016, .062), (.005, .066), (.005, .076), (0, .078)], (DX + .2, -2.0, 1.08), 'brass', 18); box('desk.small', (.34, .46, .05), (DX + .27, -2.7, 1.105), 'velour', .008); box('desk.small', (.31, .43, .012), (DX + .27, -2.7, 1.136), 'plastic', .002, tint=(.8, .74, .6))
for c in (-4.9, .5): lathe('desk.small', [(.09, 0), (.095, .012), (.02, .03), (.012, .05), (.012, .30), (.0, .30)], (DX + .28, c, 1.08), 'brass', 16); lathe('desk.small', [(.15, .27), (.115, .41), (.11, .41), (.145, .27)], (DX + .28, c, 1.08), 'plastic', 20, tint=(.10, .22, .12)); lathe('desk.small', [(0, .25), (.028, .27), (.032, .30), (.02, .33)], (DX + .28, c, 1.08), 'lamp2', 10)
# events board
box('lobby.walls', (.05, 1.0, 1.40), (WX - .03, 4.5, 1.62), 'brass', .008); sign('lobby.small', 'board', (WX - .0565, 4.5, 1.62), .90, 1.30, '-x')
# ================================================================ sunken lounge
wallp = [(.30, 0), (.30, .035), (.285, .05), (.02, .05), (0, .035), (0, PIT['z'])]; a, b = PIT['gap'], PIT['cy'] - PIT['hy']
def pit_path():
    P, N = rrect(PIT['hx'], PIT['hy'], PIT['r'], 8, PIT['cx'], PIT['cy']); i = int(np.argmax((P[:, 1] < b + 1e-6) & (P[:, 0] > 0))); P, N = np.roll(P, -i, 0), np.roll(N, -i, 0); return np.r_[[(a, b)], P, [(-a, b)]], np.r_[[(0., -1.)], N, [(0., -1.)]]
qP, qN = pit_path(); sweep('lounge.shell', wallp, qP, qN, ['border', 'border', 'border', 'border', 'walnut']); slab('lounge.shell', [PP], PIT['z'], 'shag'); quad('lounge.shell', [(-a, b - .32, 0), (a, b - .32, 0), (a, b, 0), (-a, b, 0)], 'border')
for k in range(3):
    ya = b + k * .32; z = -k * .18
    quad('lounge.shell', [(a, ya, z - .18), (-a, ya, z - .18), (-a, ya, z), (a, ya, z)], 'border'); box('lounge.shell', (2 * a, .034, .02), (0, ya + .004, z - .006), 'brass', .004, up='x')
    if k < 2: quad('lounge.shell', [(-a, ya, z - .18), (a, ya, z - .18), (a, ya + .34, z - .18), (-a, ya + .34, z - .18)], 'border')
for s in (-1, 1): q = [(s * a, b, PIT['z']), (s * a, b + .66, PIT['z']), (s * a, b + .66, .05), (s * a, b, .05)]; quad('lounge.shell', q if s < 0 else q[::-1], 'walnut'); box('lounge.shell', (.16, .70, .60), (s * (a + .08), b + .35, -.245), 'walnut', .006)
def seg_path(P, N, s0, s1, n):
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(s0, s1, n); return np.c_[[np.interp(s, run, P[:, i]) for i in (0, 1)]].T, (lambda M: M / np.linalg.norm(M, axis=1)[:, None])(np.c_[[np.interp(s, run, N[:, i]) for i in (0, 1)]].T)
fP, fN = dense(qP, qN, .12); run = np.linalg.norm(np.diff(fP, axis=0), axis=1).sum(); s0, s1 = 2.55, run - 2.55; nseg = int(round((s1 - s0) / .86)); w = (s1 - s0) / nseg
seat = [(-.04, .02), (-.04, .36), (-.06, .40), (-.10, .425), (-.80, .425), (-.88, .405), (-.915, .36), (-.915, .20), (-.89, .165)]; back = [(-.03, .42), (-.03, .72), (-.06, .78), (-.12, .80), (-.20, .78), (-.245, .72), (-.30, .46), (-.28, .425)]
for i in range(nseg):
    t = (1, .62, .38) if i % 2 else (1.55, .62, .24); pf = lambda k, n=9: 1 - .16 * max(0, 1 - min(k, n - 1 - k) / 1.1) ** 1.6
    for pr_ in (seat, back): P, N = seg_path(fP, fN, s0 + i * w + .006, s0 + (i + 1) * w - .006, 9); sweep('lounge.sofa', pr_, P, N, 'velour', z=PIT['z'], shrink=pf, tint=t)
P, N = seg_path(fP, fN, s0, s1, 60); sweep('lounge.sofa', [(-.84, 0), (-.84, .17)][::-1], P, N, 'walnut', z=PIT['z'], caps=False)
T0 = (0, 8.15, PIT['z']); lathe('lounge.table', [(.30, 0), (.30, .04), (.10, .06), (.10, .30), (.62, .33), (.66, .345), (.66, .385), (.645, .395), (0, .395)], T0, 'walnut', 36); lathe('lounge.small', [(.085, .395), (.10, .40), (.105, .435), (.095, .435), (.085, .412), (0, .408)], (T0[0] - .2, T0[1] + .1, T0[2]), 'plastic', 20, tint=(.62, .22, .06))
for i, (x, y, r) in enumerate(((.18, -.12, .4), (.21, -.10, .9), (.30, .24, -.5))): box('lounge.small', (.21, .275, .008), (T0[0] + x, T0[1] + y, T0[2] + .400 + (i if i < 2 else 0) * .009), 'plastic', .001, rot=Euler((0, 0, r)).to_matrix(), tint=(.8, .74, .62)); o = sign('lounge.small', 'mag', (0, 0, 0), .21, .275, '+z'); o.data.transform(Matrix.Translation((T0[0] + x, T0[1] + y, T0[2] + .4046 + (i if i < 2 else 0) * .009)) @ Matrix.Rotation(r, 4, 'Z'))
COL.append(('box', (2 * PIT['hx'] + .6, 2 * PIT['hy'] + .6, .1), (PIT['cx'], PIT['cy'], .05)))
# ================================================================ planters and plants
def planter(x, y, r=.55, h=.62):
    lathe('lobby.planters', [(r * .86, 0), (r * .86, .05), (r, .08), (r, h - .03), (r - .02, h), (r - .07, h), (r - .07, h - .07)], (x, y, 0), 'rib', 28); lathe('lobby.planters', [(r - .07, h - .07), (0, h - .05)], (x, y, 0), 'gravel', 28); COL.append(('box', (2 * r, 2 * r, h), (x, y, h / 2)))
def leaves(ch, items, kind):
    """items: (base, direction, up, length, width, droop, tint). six triangles, folded along the midrib"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); C = bm.loops.layers.float_color.new('Color'); u0 = .5 if kind else 0.
    for base, d, up, ln, wd, dr, tint in items:
        d = np.array(d, float); d /= np.linalg.norm(d); up = np.array(up, float); sd = np.cross(d, up); sd /= np.linalg.norm(sd) + 1e-9; up = np.cross(sd, d); P = lambda s, v: np.array(base) + d * ln * v * (1 - .25 * dr * v) + up * (-dr * ln * v * v * .55 + abs(s) * wd * .22) + sd * s * wd
        S = ((0, 0.), (.26, .12), (.43, .36), (.36, .68), (0, 1.)) if not kind else ((0, 0.), (.42, .06), (.52, .26), (.34, .64), (0, 1.)); M = [bm.verts.new(P(0, v)) for v in (0., .36, .68, 1.)]; mv = (0., .36, .68, 1.)
        for s in (-1, 1):
            E_ = [bm.verts.new(P(s * a, v)) for a, v in S[1:4]]; e = [(s * a, v) for a, v in S[1:4]]
            for vs, uv in (((M[0], E_[0], E_[1], M[1]), ((0, 0), e[0], e[1], (0, .36))), ((M[1], E_[1], E_[2], M[2]), ((0, .36), e[1], e[2], (0, .68))), ((M[2], E_[2], M[3]), ((0, .68), e[2], (0, 1)))):
                f = bm.faces.new(vs if s > 0 else vs[::-1]); uv = uv if s > 0 else uv[::-1]
                for l, (a, v) in zip(f.loops, uv): l[L].uv = (u0 + .25 + a * .46, v); l[C] = (*tint, 1)
    me = bpy.data.meshes.new(ch); bm.to_mesh(me); bm.free(); me.materials.append(mat('leaf')); o = bpy.data.objects.new(ch, me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(ch, []).append(o)
def rubber(x, y, z, h, seed):
    g = np.random.default_rng(seed); I = []
    for k in range(g.integers(5, 7)):
        a = g.uniform(0, 6.28); lean = g.uniform(.08, .30); P = [(x + math.cos(a) * (lean * t * h + .08), y + math.sin(a) * (lean * t * h + .08), z + t * h * g.uniform(.96, 1.04)) for t in np.linspace(0, 1, 7)]; tube('lobby.plants', P, np.linspace(.016, .006, 7), 'bark', 6); n = int(h * 17)
        for i in range(n): t = .22 + .78 * i / n; q = np.array([np.interp(t, np.linspace(0, 1, 7), [p[c] for p in P]) for c in range(3)]); b = i * 2.4 + g.uniform(-.3, .3); e = g.uniform(.15, .75) * (1.3 - .5 * t); old = g.random() < .10; I.append((q, (math.cos(b), math.sin(b), e), (0, 0, 1), g.uniform(.24, .36) * (1.15 - .35 * t), g.uniform(.13, .18), g.uniform(.2, .8) + old * .6, (1.5, 1.05, .55) if old else tuple(g.uniform(.82, 1.12) * np.array([1, 1, 1]))))
    leaves('lobby.plants', I, 0)
PLS = [(-6.4, -7.6), (6.4, -8.2), (7.4, -2.4), (-7.4, 2.2), (-5.9, 4.2), (5.9, 4.2), (-6.4, 11.9), (6.4, 11.9)]
for i, (x, y) in enumerate(PLS): planter(x, y); rubber(x, y, .55, 1.35 + .5 * ((i * .618) % 1), 60 + i)
def vines(ch, P, N, z, seed):
    g = np.random.default_rng(seed); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda s: (np.array([np.interp(s, run, P[:, i]) for i in (0, 1)]), np.array([np.interp(s, run, N[:, i]) for i in (0, 1)])); I = []; s = .2; dens = np.interp(np.linspace(0, run[-1], 60), np.linspace(0, run[-1], 24), g.uniform(0, 1, 24)) ** 1.6
    while s < run[-1] - .1:
        p, n = at(s); n /= np.linalg.norm(n); dn = np.interp(s, np.linspace(0, run[-1], 60), dens); dead = g.random() < .13; tint = np.array((1.5, .95, .45) if dead else (1, 1, 1)) * g.uniform(.8, 1.15)
        for _ in range(g.integers(2, 5)): b = g.uniform(0, 6.28); I.append(((*(p + n * g.uniform(.08, .26)), z + .80), (math.cos(b) * .8, math.sin(b) * .8, g.uniform(.5, 1.3)), (0, 0, 1), g.uniform(.09, .15), g.uniform(.07, .11), g.uniform(.3, 1.2), tint))
        if g.random() < .25 + .75 * dn:                                                                   # a strand over the edge
            ln = g.uniform(.15, .5) + dn * g.exponential(1.05); q0 = p + n * .05; tdir = np.array([-n[1], n[0]]); st = [(*(p + n * .14), z + .80), (*(p + n * .03), z + .955), (*(p - n * .035), z + .88)]; m = int(ln / .16) + 1; wob = g.uniform(-.05, .05)
            for j in range(1, m + 1): st.append((*(p - n * (.035 + .01 * math.sin(j)) + tdir * (wob * j + .015 * math.sin(j * 1.9))), z + .88 - ln * j / m))
            tube(ch, st, .0035, 'bark', 3, caps=False, tint=(.9, 1.2, .6) if not dead else (1.4, 1., .6))
            for j in range(1, len(st)):
                q = np.array(st[j]); sd = 1 if j % 2 else -1; I.append((q, (*(-n * g.uniform(.3, .8) + tdir * sd * g.uniform(.5, 1.)), -g.uniform(.2, .8)), (*(-n), .6), g.uniform(.085, .15), g.uniform(.07, .11), g.uniform(.1, .7), tint * g.uniform(.85, 1.15)))
        s += g.uniform(.06, .17)
    leaves(ch, I, 1)
vines('g1.plants', gP, gN, Z1, 31); vines('g2.plants', *dense(np.r_[VP, VP[:1]], np.r_[VN, VN[:1]]), Z2, 32)
# ================================================================ lamps that can be seen
for kind, x, y, z, g_, lv in lamps():
    m = f'lamp{g_}' if lv > .5 else 'lampdim' if lv > 0 else 'lampoff'
    if kind == 'can': ch = {2: 'lobby', 1: 'g1' if z < 8 else 'g2'}[g_] + '.small'; lathe(ch, [(.086, -.05), (.10, 0), (.115, -.006), (.118, 0)][::-1], (x, y, z), 'brass', 18); lathe(ch, [(.0, -.0), (.088, -.0)][::-1], (x, y, z + .052), m, 18); lathe(ch, [(.10, 0), (.088, .052)], (x, y, z), 'plastic', 18, tint=(.1, .09, .08))
    if kind == 'cor': box('cor.small', (.62, .62, .05), (x, y, z - .025), 'brass', .006, drop='z+'); quad('cor.small', [(x - .28, y + .28, z - .0515), (x + .28, y + .28, z - .0515), (x + .28, y - .28, z - .0515), (x - .28, y - .28, z - .0515)], m)
    if kind == 'globe': lathe('lid.globes', [(.17 * math.sin(a), -.17 * math.cos(a)) for a in np.linspace(0, math.pi, 13)], (x, y, z), m if lv else 'lampoff', 20); lathe('lid.globes', [(.055, .155), (.06, .16), (.06, .20), (.02, .22)], (x, y, z), 'brass', 14); tube('lid.globes', [(x, y, z + .2), (x, y, ZL)], .007, 'brass', 5, caps=False)
# ================================================================ the lid: a steel frame with glass, lifts as one piece
ex, ey = OX + .34, OY + .34; sz = .34
for s in (-1, 1): box('lid.frame', (2 * ex, .30, sz), (0, s * (ey - .15), ZL + sz / 2), 'steel', .02, up='x'); box('lid.frame', (.30, 2 * ey - .6, sz), (s * (ex - .15), 0, ZL + sz / 2), 'steel', .02, up='y')
nx, ny = 6, 9; xs = np.linspace(-OX, OX, nx + 1); ys = np.linspace(-OY, OY, ny + 1)
for x in xs[1:-1]: box('lid.frame', (.09, 2 * OY, .26), (x, 0, ZL + .17), 'steel', .008, up='y'); box('lid.frame', (.20, 2 * OY, .03), (x, 0, ZL + .030), 'steel', .004, up='y')
for y in ys[1:-1]: box('lid.frame', (2 * OX, .09, .24), (0, y, ZL + .18), 'steel', .008, up='x'); box('lid.frame', (2 * OX, .18, .03), (0, y, ZL + .058), 'steel', .004, up='x')
for x in (xs[1:] + xs[:-1]) / 2: box('lid.frame', (.05, 2 * OY, .09), (x, 0, ZL + .245), 'steel', .004, up='y')
for y in (ys[1:] + ys[:-1]) / 2: box('lid.frame', (2 * OX, .05, .085), (0, y, ZL + .2475), 'steel', .004, up='x')
for x in xs[1:-1]:
    for y in ys[1:-1]:
        for s in (-1, 1): [lathe('lid.frame', [(.022, 0), (.022, -.014), (0, -.018)][::-1], (x + s * .065, y + q * .2, ZL + .015), 'steel', 6) for q in (-1, 1)]
bm = bmesh.new(); L_ = bm.loops.layers.uv.new('uv0')
for i in range(2 * nx):
    for j in range(2 * ny):
        a, b2 = -OX + i * OX / nx, -OY + j * OY / ny; V = [bm.verts.new((a + u * OX / nx, b2 + v * OY / ny, ZL + .295 + .004 * math.sin(i * 7.3 + j * 3.1))) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; f = bm.faces.new(V); [setattr(l[L_], 'uv', (l.vert.co.x / 4, l.vert.co.y / 4)) for l in f.loops]
emit('lid.glass', bm, 'glass', uv=True)
for s in (-1, 1): tube('lid.frame', [(-.9, s * (ey - .15), ZL + sz - .02), (-.9, s * (ey - .15), ZL + sz + .42), (-.7, s * (ey - .15), ZL + sz + .56), (.7, s * (ey - .15), ZL + sz + .56), (.9, s * (ey - .15), ZL + sz + .42), (.9, s * (ey - .15), ZL + sz - .02)], .10, 'brass', 12)
# ================================================================ the model on its plinth: everything here is in our metres
px, p0, p1, pz = PL['x'], PL['y0'], PL['y1'], PL['z']; cy, ly = (p0 + p1) / 2, p1 - p0; box('case.plinth', (2 * px, ly, .05), (0, cy, pz - .025), 'walnut', .008, seg=2, up='x'); box('case.plinth', (2 * px - .07, ly - .07, pz - .13), (0, cy, (pz - .05 + .08) / 2), 'walnut', .004, drop='z+ z-'); box('case.plinth', (2 * px - .16, ly - .16, .09), (0, cy, .04), 'steel', .003, drop='z+ z-')
for x in (-px + .035, px - .035):
    for y in (p0 + .035, p1 - .035): box('case.plinth', (.014, .014, pz - .13), (x, y, (pz + .03) / 2), 'brass', .002)
k_ = lambda x, y, z: (x * K, y * K, MZ[2] + z * K); bx, by, t = WX + .62, WY + .62, .0; zb, zt = (pz - MZ[2]) / K, ZL - .0
def K_(size): return tuple(v * K for v in size)
for s in (-1, 1): box('case.model', K_((2 * bx, .55, zt - zb)), k_(0, s * (by - .275), (zt + zb) / 2), 'basswood', .0012, up='x'); box('case.model', K_((.55, 2 * by - 1.1, zt - zb)), k_(s * (bx - .275), 0, (zt + zb) / 2), 'basswood', .0012)
slab('case.model', [[k_(*p, 0)[:2] for p in ((bx, -by), (bx, by), (-bx, by), (-bx, -by))], [(p[0] * K, p[1] * K) for p in OP]], MZ[2] + zt * K, 'basswood')
for s in (-1, 1):
    for x in np.linspace(-bx + .12, bx - .12, 17): box('case.model', K_((.20, .14, zt - zb)), k_(x, s * (by + .07), (zt + zb) / 2), 'basswood', .0006, drop='z-')
    for y in np.linspace(-by + .12, by - .12, 23):
        if s < 0 and abs(y - COR['y']) < 1.5: continue
        box('case.model', K_((.14, .20, zt - zb)), k_(s * (bx + .07), y, (zt + zb) / 2), 'basswood', .0006, drop='z-')
for z in (Z1 - .2, Z2 - .2): [box('case.model', K_((2 * bx + .12, .06, .16)), k_(0, s * (by + .03), z), 'basswood', 0, up='x') for s in (-1, 1)]; [box('case.model', K_((.06, 2 * by + .12, .16)), k_(s * (bx + .03), 0, z), 'basswood', 0) for s in (-1, 1)]
xa, xb = COR['x0'] - .5, -bx; box('case.model', K_((xb - xa, COR['w'] + 1., COR['h'] + 1.)), k_((xa + xb) / 2, COR['y'], Z1 + COR['h'] / 2 + .05), 'basswood', .001, up='x', drop='x+')
for x in (-19.2, -14.6): tube('case.model', [k_(x, COR['y'], zb), k_(x, COR['y'], Z1 - .4)], .0035, 'basswood', 8, caps=False)
sign('case.small', 'plaque', (-.235, p0 + .105, pz + .018), .30, .0964, '+z', tilt=0); o = PARTS['case.small'][-1]; o.data.transform(Matrix.Translation((-.235, p0 + .105, pz + .018)) @ Matrix.Rotation(math.radians(14), 4, 'X') @ Matrix.Translation((.235, -p0 - .105, -pz - .018))); box('case.small', (.30, .0964, .012), (-.235, p0 + .105, pz + .0115), 'brass', .002, rot=Euler((math.radians(14), 0, 0)).to_matrix())
cc = np.array((.27, p0 + .115)); al = math.radians(24); w, h = .19, .136                                          # tent card
for s, nm in ((-1, 'card'), (1, 'cream')):
    u = np.array([0, -s * math.sin(al), math.cos(al)]); r = np.array([-s, 0, 0.]); b0 = np.array([cc[0], cc[1] + s * h * math.sin(al), pz + .0015]); quad('case.small', [b0 - r * w / 2, b0 + r * w / 2, b0 + r * w / 2 + u * h, b0 - r * w / 2 + u * h], 'signs', SIGN[nm])
COL.append(('box', (2 * px, ly, pz), (0, cy, pz / 2))); COL.append(('box', (2 * bx * K, 2 * by * K, .55), (0, 0, pz + .27)))
for s in (-1, 1): COL.append(('box', (.3, 2 * WY, ZC), (s * (WX + .15), 0, ZC / 2))) if s > 0 else [COL.append(('box', (.3, y1_ - y0_, zt_ - zb_), (-WX - .15, (y0_ + y1_) / 2, (zb_ + zt_) / 2))) for y0_, y1_, zb_, zt_ in ((-WY, COR_Y0, 0, ZC), (COR_Y1, WY, 0, ZC), (COR_Y0, COR_Y1, 0, Z1 - .05), (COR_Y0, COR_Y1, hz, ZC))]; COL.append(('box', (2 * WX, .3, ZC), (0, s * (WY + .15), ZC / 2)))
COL += [('box', (8, .2, COR['h']), (-16, COR_Y0 - .1, Z1 + COR['h'] / 2)), ('box', (8, .2, COR['h']), (-16, COR_Y1 + .1, Z1 + COR['h'] / 2)), ('box', (.2, COR['w'], COR['h']), (x0 - .1, COR['y'], Z1 + COR['h'] / 2)), ('box', (8, COR['w'], .2), (-16, COR['y'], Z1 - .1))]
OB = finish(); json.dump(dict(col=COL, sconces=[[float(v) for v in s[:5]] + [bool(s[5])] for s in SC]), open(ROOT / 'data/collision.json', 'w'))
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'data/atrium.blend'), compress=True); tot = 0; R = []
for n, o in sorted(OB.items()): t = sum(len(p.vertices) - 2 for p in o.data.polygons); tot += t; R.append(f'{n:18s} {t:7d} tris  {len(o.data.vertices):7d} verts  {[m.name for m in o.data.materials]}')
print('\n'.join(R)); print('TOTAL', tot); open(ROOT / 'data/census.txt', 'w').write('\n'.join(R + [f'TOTAL {tot}']))
