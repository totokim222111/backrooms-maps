"""Concourse: a 30 m cube in which three people stand upright in three directions.  Everything is built for the one whose up is z and copied twice by (x, y, z) -> (z, x, y)."""
import numpy as np
from dim import HALL
from kitn import *
from town import leaf_tuft
L = 30.; Q, G = 6., 12.; S0, S1, S2 = HALL['stair']; ST = HALL['step']; T = .4; DW = 3.; BR = HALL['bridge']
CYC = np.zeros((4, 4)); CYC[0, 2] = CYC[1, 0] = CYC[2, 1] = CYC[3, 3] = 1.                         # x' = z, y' = x, z' = y
CREAM, GOLD, WARM, OAK = (.86, .80, .62), (.62, .46, .20), (1, .80, .50), (.50, .36, .20)
def sheet(b, o, ax, ay, w, h, m, c=(1, 1, 1), holes=(), step=6., t=0., off=(0, 0)):
    """flat wall seen along -(ax x ay), with rectangular holes (a0, b0, a1, b1)"""
    o, ax, ay = (np.asarray(q, float) for q in (o, ax, ay)); cut = lambda n, e: sorted({0., n} | {x for q in holes for x in (q[e], q[e + 2]) if 0 < x < n} | set(np.arange(step, n - .5, step)))
    A, B = cut(w, 0), cut(h, 1)
    for a0, a1 in zip(A, A[1:]):
        for b0, b1 in zip(B, B[1:]):
            x, y = (a0 + a1) / 2, (b0 + b1) / 2
            if any(q[0] < x < q[2] and q[1] < y < q[3] for q in holes): continue
            b.quad([o + ax * p + ay * q for p, q in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], m, c, t, uv=[(a0, b0), (a1, b0), (a1, b1), (a0, b1)], off=off)
def slab(b, x0, y0, x1, y1, z, top, under, holes=(), t=T, ct=(1, 1, 1), cu=CREAM, edge='wood', ce=OAK, sides='x-x+y-y+'):
    w, h = x1 - x0, y1 - y0; H = [(q[0] - x0, q[1] - y0, q[2] - x0, q[3] - y0) for q in holes]; sheet(b, (x0, y0, z), X, Y, w, h, top, ct, H); sheet(b, (x0, y1, z - t), X, -Y, w, h, under, cu, [(q[0], h - q[3], q[2], h - q[1]) for q in H])
    b.box((x0, y0, z - t), (x1, y1, z), edge, ce, drop=' '.join(['z-', 'z+'] + [s for s in ('x-', 'x+', 'y-', 'y+') if s not in sides]))
    for q in holes:                                                                  # lining of an opening, looking inwards
        b.quad(((q[0], q[1], z - t), (q[0], q[1], z), (q[0], q[3], z), (q[0], q[3], z - t))[::-1], edge, ce); b.quad(((q[2], q[3], z - t), (q[2], q[3], z), (q[2], q[1], z), (q[2], q[1], z - t))[::-1], edge, ce); b.quad(((q[2], q[1], z - t), (q[2], q[1], z), (q[0], q[1], z), (q[0], q[1], z - t))[::-1], edge, ce); b.quad(((q[0], q[3], z - t), (q[0], q[3], z), (q[2], q[3], z), (q[2], q[3], z - t))[::-1], edge, ce)
def rail(b, p, q, h=.95, gap=1.5, up=Z):
    """glass balustrade with a brass hand rail"""
    p, q = np.asarray(p, float), np.asarray(q, float); n = max(1, round(np.linalg.norm(q - p) / gap)); up = np.asarray(up, float)
    b.tube([p + up * h, q + up * h], .028, 'brass', 8)
    for i in range(n + 1): e = p + (q - p) * i / n; b.tube([e, e + up * h], .014, 'brass', 6, caps=False)
    for i in range(n): a, c = p + (q - p) * (i + .06) / n, p + (q - p) * (i + .94) / n; k = [a + up * .08, c + up * .08, c + up * (h - .08), a + up * (h - .08)]; b.quad(k, 'pane')
def armchair(b, M, c=(1, 1, 1)):
    o = Part(); k = dict(m='velour', c=c); o.box((-.40, -.42, .14), (.40, .34, .42), **k); o.box((-.30, -.46, .40), (.30, .20, .52), **k); o.box((-.42, .24, .14), (.42, .44, .98), **k); [o.box((x - .10, -.44, .14), (x + .10, .40, .64), **k) for x in (-.42, .42)]; [o.box((x - .03, y - .03, 0), (x + .03, y + .03, .14), 'walnut') for x in (-.42, .42) for y in (-.36, .36)]; b.add(o, M)
def sofa(b, M, c=(1, 1, 1)):
    o = Part(); k = dict(m='velour', c=c); o.box((-1.05, -.42, .14), (1.05, .34, .40), **k); [o.box((x - .48, -.47, .40), (x + .48, .20, .54), **k) for x in (-.5, .5)]; o.box((-1.15, .24, .14), (1.15, .46, .90), **k); [o.box((x - .11, -.46, .14), (x + .11, .42, .62), **k) for x in (-1.14, 1.14)]; [o.box((x - .03, y - .03, 0), (x + .03, y + .03, .14), 'walnut') for x in (-1.1, 1.1) for y in (-.38, .38)]; b.add(o, M)
def table(b, M, w=1.1, d=.6, h=.42, m='walnut'): o = Part(); o.box((-w / 2, -d / 2, h - .04), (w / 2, d / 2, h), m); [o.box((x - .025, y - .025, 0), (x + .025, y + .025, h - .04), m) for x in (-w / 2 + .06, w / 2 - .06) for y in (-d / 2 + .06, d / 2 - .06)]; b.add(o, M)
def floorlamp(b, M): o = Part(); o.lathe([(.16, 0), (.16, .03), (.02, .05), (.014, 1.42)], 'brass', 14); o.lathe([(.23, 1.34), (.16, 1.66)], 'shade', 18, c=WARM); o.lathe([(.16, 1.655), (.23, 1.335)], 'shade', 18, c=WARM); b.add(o, M)
def desklamp(b, M): o = Part(); o.lathe([(.09, 0), (.09, .02), (.012, .03), (.010, .34)], 'brass', 12); o.lathe([(.16, .30), (.10, .44), (0, .45)], 'shade', 14, c=WARM); b.add(o, M)
def plant(b, M, s=1., seed=1): o = Part(); g = np.random.default_rng(seed); o.lathe([(.20, 0), (.27, .42), (.29, .44), (.25, .44), (.24, .38), (0, .38)], 'terrazzo', 16); leaf_tuft(o, (0, 0, .95), .62, 60, g); [o.tube([(0, 0, .38), (g.normal(0, .08), g.normal(0, .08), .7), (g.normal(0, .2), g.normal(0, .2), 1.1)], .012, 'wood', 4, (.4, .3, .2)) for _ in range(5)]; m = np.array(M); m[:3, :3] = m[:3, :3] * s; b.add(o, m)
def desk(b, M): o = Part(); o.box((-.8, -.38, .72), (.8, .38, .76), 'walnut'); o.box((-.78, -.34, 0), (-.36, .36, .72), 'walnut'); o.box((.74, -.34, 0), (.78, .36, .72), 'walnut'); [o.box((-.72, -.36, .08 + i * .21), (-.42, -.34, .26 + i * .21), 'walnut', (1.2, 1.15, 1.1)) for i in range(3)]; [o.tube([(-.62, -.37, .19 + i * .21), (-.52, -.37, .19 + i * .21)], .006, 'brass', 5) for i in range(3)]; o.box((.1, -.1, .762), (.31, .2, .768), 'plain', (.9, .88, .8)); b.add(o, M); desklamp(b, M @ move(-.55, .12, .76))
def chair(b, M, c=(.9, .8, .6)): o = Part(); o.box((-.21, -.21, .43), (.21, .21, .46), 'walnut'); [o.box((x - .018, y - .018, 0), (x + .018, y + .018, .43), 'walnut') for x in (-.18, .18) for y in (-.18, .18)]; [o.box((x - .018, .165, .46), (x + .018, .20, .90), 'walnut') for x in (-.18, .18)]; [o.box((-.18, .17, z), (.18, .19, z + .07), 'walnut') for z in (.58, .70, .82)]; b.add(o, M)
def door(b, M, w=.95, h=2.1, c=(1, 1, 1)):
    """closed door on a wall, front = -y"""
    o = Part(); o.box((-w / 2, -.03, 0), (w / 2, .01, h), 'walnut', c, drop='y+ z-'); [o.box((x0, -.05, z0), (x1, -.03, z1), 'walnut', c, drop='y+') for x0, x1 in ((-w / 2 + .1, -.04), (.04, w / 2 - .1)) for z0, z1 in ((.2, .95), (1.1, 1.95))]; [o.box((x - .05, -.06, 0), (x + .05, .01, h + .1), 'walnut', (1.15, 1.1, 1.), drop='y+ z-') for x in (-w / 2 - .05, w / 2 + .05)]; o.box((-w / 2 - .1, -.06, h), (w / 2 + .1, .01, h + .1), 'walnut', (1.15, 1.1, 1.), drop='y+'); o.lathe([(.028, 0), (.03, .02), (0, .035)], 'brass', 10, (w / 2 - .09, -.05, 1.02), ax=(X, Z, -Y)); b.add(o, M)
def picture(b, M, w=1.2, h=.8, c=(.40, .44, .34)): o = Part(); o.box((-w / 2, -.04, -h / 2), (w / 2, 0, h / 2), 'brass', drop='y+'); o.quad(((-w / 2 + .05, -.052, -h / 2 + .05), (w / 2 - .05, -.052, -h / 2 + .05), (w / 2 - .05, -.052, h / 2 - .05), (-w / 2 + .05, -.052, h / 2 - .05)), 'canvas', c, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); b.add(o, M)
def sconce(b, M): o = Part(); o.box((-.05, -.03, -.10), (.05, 0, .10), 'brass', drop='y+'); o.lathe([(0, -.14), (.06, -.12), (.085, 0), (.06, .12), (0, .14)], 'shade', 14, (0, -.13, .02), c=WARM); b.add(o, M)
def clock(b, M, r=.55): o = Part(); ax = (X, Z, -Y); o.lathe([(r, 0), (r, .06), (r * .94, .07), (r * .94, .045), (0, .045)], 'brass', 40, ax=ax); o.lathe([(r * .93, .050), (0, .050)], 'plain', 40, c=(.92, .89, .78), ax=ax); [o.add(_mark(r), rot(-30 * i, 'y')) for i in range(12)]; [o.add(_hand(*q), rot(-a, 'y')) for q, a in (((r * .5, .022), 100), ((r * .78, .014), 222))]; b.add(o, M)
def _mark(r): o = Part(); o.box((-.012, -.054, r * .78), (.012, -.050, r * .9), 'plain', (.06, .05, .04), drop='y+'); return o
def _hand(l, w): o = Part(); o.box((-w, -.062, -.08), (w, -.056, l), 'plain', (.04, .035, .03)); return o
def troffer(b, M, w=1.2, l=2.4): o = Part(); o.quad(((-w / 2, -l / 2, 0), (w / 2, -l / 2, 0), (w / 2, l / 2, 0), (-w / 2, l / 2, 0)), 'lens', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); [o.box(p, q, 'plain', (.82, .80, .72), drop='z-') for p, q in (((-w / 2 - .04, -l / 2 - .04, 0), (-w / 2, l / 2 + .04, .03)), ((w / 2, -l / 2 - .04, 0), (w / 2 + .04, l / 2 + .04, .03)), ((-w / 2, -l / 2 - .04, 0), (w / 2, -l / 2, .03)), ((-w / 2, l / 2, 0), (w / 2, l / 2 + .04, .03)))]; b.add(o, M)
def third():
    """what belongs to the person whose up is z"""
    b = Part(); h1, h2 = (G, S1, G + DW, S2), (S0, G, S1, G + DW); slab(b, G, G, L, L, Q, 'carpet', 'plaster', [h1, h2], sides='x-y-')
    slab(b, 0, G, Q - T, L, G, 'terrazzo', 'plaster', sides='y-'); slab(b, G, 0, L, Q - T, G, 'terrazzo', 'plaster', sides='x-'); slab(b, Q, BR[0], L, BR[1], BR[2], 'carpet', 'plaster', t=.35, sides='y-y+')
    # stair: 24 steps at 45 degrees, at once a stair for the one who stands on x
    n = round(Q / ST)
    for k in range(n):
        x1, x0, z0, z1 = G - ST * k, G - ST * (k + 1), Q + ST * k, Q + ST * (k + 1)
        for y0, y1, c in ((S0, S1, (1, 1, 1)), (S1, S2, (1, 1, 1))): b.quad(((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'terrazzo', c); b.quad(((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), 'terrazzo', c)
        for y in (S0, S1, S2): b.box((x0 + .002, y - .012, z1 - .012), (x1 + .006, y + .012, z1 + .004), 'brass') if y == S1 else None
        b.quad(((x0, S0, z0 - .4), (x1, S0, z0 - .4), (x1, S0, z1), (x0, S0, z1)), 'walnut'); b.quad(((x1, S2, z0 - .4), (x0, S2, z0 - .4), (x0, S2, z1), (x1, S2, z1)), 'walnut')
    d = .40 + ST; b.quad(((G + .0, S0, Q - d), (G, S2, Q - d), (Q, S2, G - d), (Q, S0, G - d))[::-1], 'walnut')
    up = np.array([1, 0, 1]) / np.sqrt(2); [rail(b, (G - .1, y, Q + .25 - .02), (Q + .1, y, G + .05), .78, 1.1, up) for y in (S0 + .03, S2 - .03)]
    # balustrades of the platform and round the two wells
    e = .06; rail(b, (G + e, G + e, Q), (G + e, S0, Q)); rail(b, (G + e, S2, Q), (G + e, L, Q)); rail(b, (G + e, G + e, Q), (S0, G + e, Q)); rail(b, (S2, G + e, Q), (L, G + e, Q))
    rail(b, (G, S1, Q), (G + DW, S1, Q)); rail(b, (G + DW, S1, Q), (G + DW, S2, Q)); rail(b, (G, S2, Q), (G + DW, S2, Q)); rail(b, (S0, G, Q), (S0, G + DW, Q)); rail(b, (S0, G + DW, Q), (S1, G + DW, Q)); rail(b, (S1, G, Q), (S1, G + DW, Q))
    [rail(b, (Q, y, BR[2]), (L, y, BR[2]), gap=2.) for y in (BR[0] + e, BR[1] - e)]
    # outer walls of this one: ceiling at z = 30, floor of the pit at z = 0
    sky = [(8., 18. + i * 3.5, 28., 21. + i * 3.5) for i in range(3)]; sheet(b, (0, L, L), X, -Y, L, L, 'ctile', holes=[(q[0], L - q[3], q[2], L - q[1]) for q in sky]); sheet(b, (0, 0, 0), X, Y, L, L, 'terrazzo', (.95, .9, .82)); sheet(b, (0, 0, 0), Z, X, L, L, 'plaster') if False else None
    for q in sky: window(b, q)
    M = np.diag([1., -1., -1., 1.])
    for x in (2.4, 9., 15., 21., 27.):
        for y in (3., 9., 14.5): troffer(b, move(x, y, L - .02) @ M)
    for y in (6., 14., 22., 28.): troffer(b, move(3., y, L - .02) @ M)
    # furniture
    P = lambda x, y, z=Q, a=0.: move(x, y, z) @ rot(a); red, oliv, sand = (1, 1, 1), (.75, 1.5, .9), (1.7, 2.3, 2.6)
    b.box((20.6, 23.4, Q), (25.6, 27.4, Q + .012), 'velour', (.55, .5, .5), drop='z-'); sofa(b, P(23.1, 26.9, a=0), red); armchair(b, P(21.2, 25., a=90), oliv); armchair(b, P(25., 25.1, a=-95), oliv); table(b, P(23.1, 25.2)); floorlamp(b, P(21., 27.1)); plant(b, P(25.9, 27.2), 1.2, 2); desklamp(b, P(23.4, 25.2, Q + .42))
    desk(b, P(27.6, 16.4, a=-90)); chair(b, P(26.6, 16.2, a=100)); plant(b, P(28.9, 13.2), 1.35, 3); plant(b, P(13.1, 28.9), 1.35, 4); sofa(b, P(23.6, 12.9, a=180), sand); floorlamp(b, P(21.9, 12.7)); armchair(b, P(19.6, 28.9, a=0), red)
    for x, y in ((13., 13.), (28.8, 21.8)): plant(b, P(x, y), 1.1, 5)
    rows = [(14.5 + i * 1.1, 28.7) for i in range(0)]; [chair(b, P(x, y)) for x, y in rows]
    sofa(b, P(2.9, 14.2, G, 180), oliv); plant(b, P(.8, 13., G), 1.2, 6); plant(b, P(5.0, 29., G), 1.1, 7); floorlamp(b, P(4.6, 14., G)); armchair(b, P(1.1, 24.4, G, 90), red); table(b, P(1.1, 25.6, G), .6, .6, .5); desklamp(b, P(1.1, 25.6, G + .5)); armchair(b, P(26.9, 1.2, G, 180), oliv); plant(b, P(29., 1., G), 1.2, 8); desk(b, P(19., 1., G, 180)); chair(b, P(19., 1.9, G, 10))
    armchair(b, P(12., 25.7, BR[2], -90), red); floorlamp(b, P(10.9, 26.4, BR[2])); plant(b, P(22., 25., BR[2]), 1., 9)
    # on the walls: x = 0 and y = 0 planes as walls of this person, and the backs of the other floors
    wx = lambda y, z: np.array([[0, -1, 0, 0.], [1, 0, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]); wy = lambda x, z: np.array([[-1, 0, 0, x], [0, -1, 0, 0.], [0, 0, 1, z], [0, 0, 0, 1.]])
    for y in (16.5, 20.4, 26.6): picture(b, wx(y, G + 1.65), 1.3, .9, [(.42, .40, .26), (.30, .36, .38), (.46, .32, .22)][int(y) % 3])
    for y in (18.4, 22.6, 28.4): sconce(b, wx(y, G + 1.9))
    for x in (15.5, 22., 24.5): sconce(b, wy(x, G + 1.9))
    door(b, wy(16.8, G)); door(b, wy(27., G)); door(b, wx(22.6, G)) if False else None; door(b, wx(14.8 - .2, G)) if False else None; clock(b, wy(20.6, G + 2.9), .42); picture(b, wy(23.2, G + 1.7), 1., .75)
    return b
def window(b, q, d=.5):
    """skylight in the plane z = 30: reveal, frame and panes"""
    x0, y0, x1, y1 = q; b.quad(((x0, y0, L), (x0, y0, L + d), (x0, y1, L + d), (x0, y1, L))[::-1], 'plaster'); b.quad(((x1, y1, L), (x1, y1, L + d), (x1, y0, L + d), (x1, y0, L))[::-1], 'plaster'); b.quad(((x1, y0, L), (x1, y0, L + d), (x0, y0, L + d), (x0, y0, L))[::-1], 'plaster'); b.quad(((x0, y1, L), (x0, y1, L + d), (x1, y1, L + d), (x1, y1, L))[::-1], 'plaster'); z0, z1 = L + d * .55, L + d * .85; k = dict(m='plain', c=(.80, .76, .64))
    for x in np.linspace(x0, x1, 9): b.box((x - .05, y0, z0), (x + .05, y1, z1), **k)
    for y in np.linspace(y0, y1, 4): b.box((x0, y - .04, z0 + .02), (x1, y + .04, z1 - .02), **k)
    b.quad(((x0, y0, L + d * .7), (x0, y1, L + d * .7), (x1, y1, L + d * .7), (x1, y0, L + d * .7)), 'pane')
DOOR = (14.6, Q, 17.4, Q + 2.9); LIFTDOOR = (1.9, G, 4.1, G + 2.45)
def build():
    """(inside, shell) in hall coordinates"""
    t = third(); b = Part(); M = np.eye(4)
    for k in range(3): b.add(t, M); M = CYC @ M
    # the plane y = 30 is the only one with doors: take its tiles away there
    keep = Part(); P0 = np.asarray(b.P); flat = (abs(P0[:, :, 1] - L) < 1e-6).all(1)
    for i in range(len(b.P)):
        if flat[i] and b.M[i] == mid('ctile'): continue
        keep.P.append(b.P[i]); keep.U.append(b.U[i]); keep.C.append(b.C[i]); keep.M.append(b.M[i]); keep.S.append(b.S[i])
    win = [(18. + i * 3.5, 8., 21. + i * 3.5, 28.) for i in range(3)]; sheet(keep, (0, L, 0), X, Z, L, L, 'ctile', holes=win + [DOOR, LIFTDOOR])
    for (a0, c0, a1, c1), n in ((DOOR, 1), (LIFTDOOR, 0)):
        D = .5; [keep.quad(q, 'walnut') for q in (((a0, L, c0), (a0, L + D, c0), (a0, L + D, c1), (a0, L, c1)), ((a1, L + D, c0), (a1, L, c0), (a1, L, c1), (a1, L + D, c1)), ((a0, L, c1), (a0, L + D, c1), (a1, L + D, c1), (a1, L, c1)))]; keep.quad(((a0, L, c0), (a1, L, c0), (a1, L + D, c0), (a0, L + D, c0)), 'terrazzo')
        for x0, x1, z0, z1 in ((a0 - .14, a0, c0, c1 + .14), (a1, a1 + .14, c0, c1 + .14), (a0, a1, c1, c1 + .14)): keep.box((x0, L - .05, z0), (x1, L, z1), 'brass', drop='y+ z-')
    # outside: concrete cube half a metre bigger
    s = Part(); o = .5; V = L + o; lo, hi = -o, V; W = hi - lo; c = (1.02, .98, .90)
    sheet(s, (hi, hi, lo), -X, Z, W, W, 'concrete', c, [(hi - a1, c0 - lo, hi - a0, c1 - lo) for a0, c0, a1, c1 in win + [DOOR, LIFTDOOR]]); sheet(s, (hi, lo, lo), Y, Z, W, W, 'concrete', c, [(a0 - lo, b0 - lo, a1 - lo, b1 - lo) for a0, b0, a1, b1 in [(8., 18. + i * 3.5, 28., 21. + i * 3.5) for i in range(3)]]); sheet(s, (lo, lo, hi), X, Y, W, W, 'concrete', c, [(8. - lo, 18. + i * 3.5 - lo, 28. - lo, 21. + i * 3.5 - lo) for i in range(3)]); sheet(s, (lo, lo, lo), X, Z, W, W, 'concrete', c); sheet(s, (lo, hi, lo), -Y, Z, W, W, 'concrete', c)
    for x in np.arange(0, 30.1, 6.): s.box((x - .25, hi, 5.5), (x + .25, hi + .35, hi), 'concrete', (.95, .92, .85), drop='y-') if not (a_in(x, win) or a_in(x, [DOOR, LIFTDOOR])) else None
    s.box((lo - .2, hi, 29.3), (hi + .2, hi + .5, hi + .3), 'concrete', (.95, .92, .85), drop='y-'); s.box((DOOR[0] - .8, hi, DOOR[3] + .2), (DOOR[2] + .8, hi + 1.8, DOOR[3] + .42), 'concrete', (.95, .92, .85), drop='y-')
    return keep, s
def a_in(x, w): return any(q[0] - .3 < x < q[2] + .3 for q in w)
if __name__ == '__main__':
    a, s = build(); n = {m: len(x[0]) // 3 for m, x in a.arrays().items()}; print(sum(n.values()), n, s.tris)
