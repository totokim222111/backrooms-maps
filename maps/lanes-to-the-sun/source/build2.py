"""build2.py: things that ride on the lanes. x along the lane, y across (never more than 1 m deep), z up, all standing on z = 0"""
import sys, numpy as np; from kit import *; sys.path.append('../signature')
from build import save, cup
def arcade(W=4., R=1.42, S=2.05, H=4.7, D=.36, n=28):
    """one bay of an arcade that runs along the lane; bays join without a seam"""
    m = Mesh(); a = np.linspace(np.pi, 0, n + 1); A = np.stack([R * np.cos(a), S + R * np.sin(a)], 1); lo = np.concatenate([[(-R, 0)], A, [(R, 0)]])
    for sg, y in ((1, -D / 2), (-1, D / 2)):
        def q(p): p = [np.array([x, y, z]) for x, z in p]; p = p if sg > 0 else p[::-1]; uv = [(v[0], v[2]) for v in p]; m.quad(p, 'tilew', uv=uv)
        q([(-W / 2, 0), (-R, 0), (-R, S), (-W / 2, S)]); q([(R, 0), (W / 2, 0), (W / 2, S), (R, S)])
        T = np.interp(np.arange(n + 1), [0, n * .22, n * .78, n], [0, 1, 2, 3]); top = np.stack([np.interp(T, [0, 1, 2, 3], [-W / 2, -W / 2, W / 2, W / 2]), np.interp(T, [0, 1, 2, 3], [S, H, H, S])], 1)
        for i in range(n): q([A[i], A[i + 1], top[i + 1], top[i]])
    for i in range(len(lo) - 1): p, r = lo[i], lo[i + 1]; m.quad([(p[0], -D / 2, p[1]), (p[0], D / 2, p[1]), (r[0], D / 2, r[1]), (r[0], -D / 2, r[1])], 'tilew')
    save('arcade', m)
def slab(): m = Mesh(); m.box((-2.5, -.485, 4.7), (2.5, .485, 5.0), 'white'); save('slab', m)
def ladder():
    m = Mesh()
    for y in (-.24, .24): t = np.linspace(0, np.pi, 13); m.tube(np.concatenate([[(0, y, -.1)], np.stack([.0 + .16 - .16 * np.cos(t), 0 * t + y, .92 + .16 * np.sin(t)], 1), [(.32, y, .0)]]), .021, 'steel', 14)
    save('ladder', m)
def chair():
    m = Mesh(); W = 'woodd'
    for sx in (-1, 1): m.tube([(sx * .175, -.185, .43), (sx * .20, -.215, 0)], [.019, .013], W, 10); t = np.linspace(0, 1, 9); m.tube(np.stack([sx * (.185 - .012 * t), .19 + .065 * np.maximum(t - .45, 0) ** 1.2 * 2 + .05 * np.maximum(.45 - t, 0), .90 * t], 1), np.interp(t, [0, .45, 1], [.013, .019, .014]), W, 10)
    m.bev((-.215, -.215, .425), (.215, .205, .462), W, .016); t = np.linspace(-1, 1, 11)
    for z, h in ((.86, .055), (.64, .032)):
        y = .19 + .065 * max(z / .9 - .45, 0) ** 1.2 * 2; P = np.stack([t * .19, y + .028 * (1 - t * t), 0 * t + z], 1)
        for i in range(10): a, b = P[i], P[i + 1]; [m.quad(q, W) for q in ([a - Z * h, b - Z * h, b + Z * h, a + Z * h], [b - Z * h + Y * .016, a - Z * h + Y * .016, a + Z * h + Y * .016, b + Z * h + Y * .016], [a + Z * h, b + Z * h, b + Z * h + Y * .016, a + Z * h + Y * .016])]
    for i in range(5): x = (i - 2) * .072; m.tube([(x, .205, .46), (x, .235, .62)], .007, W, 8)
    for sx in (-1, 1): m.tube([(sx * .19, -.20, .20), (sx * .19, .205, .22)], .009, W, 8)
    m.tube([(-.19, .0, .21), (.19, .0, .21)], .009, W, 8); save('chair', m)
def house(n, wall, c, roof=(.20, .10, .08), W=4.6, E=2.55, A=4.35, door=0., wins=((-1.45, 1.05), (1.25, 1.05)), chim=1.1):
    """a house as a child draws it, less than a metre deep"""
    m = Mesh(); d = .42; f = [(-W / 2, 0), (W / 2, 0), (W / 2, E), (0, A), (-W / 2, E)]
    for sg, y in ((1, -d), (-1, d)): p = [np.array([x, y, z]) for x, z in f]; p = p if sg > 0 else p[::-1]; o = p[0]; [m.raw(np.array([p[0], p[i], p[i + 1]]), -Y * sg, np.array([(q[0] * sg, q[2]) for q in (p[0], p[i], p[i + 1])]), [[0, 1, 2]], wall, c) for i in range(1, 4)]
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.panel((x, -d * s, 0), Y * 2 * d * s, Z * E, wall, c)
    k = np.array([W / 2, 0, E - A]) / np.hypot(W / 2, E - A)
    for s in (-1, 1): a, b = np.array([0, 0, A + .02]), np.array([s * (W / 2 + .22), 0, E + .02 - .22 * (A - E) / (W / 2)]); q = [a - Y * (d + .06), b - Y * (d + .06), b + Y * (d + .06), a + Y * (d + .06)]; m.quad(q if s > 0 else q[::-1], 'matt', roof); u = [p + Z * -.07 for p in q]; m.quad(u[::-1] if s > 0 else u, 'matt', roof); [m.quad([q[i], u[i], u[j], q[j]] if s < 0 else [q[j], u[j], u[i], q[i]], 'matt', (.55, .52, .46)) for i, j in ((0, 1), (1, 2), (2, 3))]
    if chim: m.box((chim - .2, -.2, 2.9), (chim + .2, .2, A + .35), 'brick', drop='z-')
    fr = (.80, .78, .72)
    for sg in (-1, 1):
        y = d * sg
        for x, z in wins: w, h = .52, .62; m.box((x - w, y - .015, z - h + .15), (x + w, y + .015, z + h + .15), 'winw', (1, 1, 1)); [m.box((x + a, y - .035, z + .15 + b), (x + e, y + .035, z + .15 + g), 'matt', fr) for a, b, e, g in ((-w - .07, -h - .07, w + .07, -h), (-w - .07, h, w + .07, h + .07), (-w - .07, -h, -w, h), (w, -h, w + .07, h), (-.022, -h, .022, h), (-w, -.02, w, .02))]
        m.box((door - .42, y - .03, 0), (door + .42, y + .03, 2.02), 'plain', tuple(np.array(roof) * 1.3 + (.06, .02, .02))); m.box((door - .30, y - .036, 1.35), (door + .30, y + .036, 1.85), 'winw', (.8, .8, .8)); [m.box((door + a, y - .045, 0), (door + b, y + .045, 2.09), 'matt', fr) for a, b in ((-.50, -.42), (.42, .50))]; m.box((door - .5, y - .045, 2.02), (door + .5, y + .045, 2.10), 'matt', fr)
    save(n, m)
def rwall(n, mt, c, win):
    """the back wall of a living room on a lane"""
    m = Mesh(); W, H = 2.6, 2.5; m.panel((-W, .36, 0), X * 2 * W, Z * H, mt, c); m.panel((W, .46, 0), -X * 2 * W, Z * H, 'plaster'); m.panel((-W, .46, 0), -Y * .10, Z * H, 'white'); m.panel((W, .36, 0), Y * .10, Z * H, 'white'); m.panel((-W, .36, H), X * 2 * W, Y * .10, 'white'); m.box((-W, .335, 0), (W, .36, .12), 'white', drop='y+z-')
    if win: x, z, w, h = 1.35, 1.45, .62, .72; m.box((x - w, .345, z - h), (x + w, .475, z + h), 'winw', (.75, .8, 1.)); [m.box((x + a, .325, z + b), (x + e, .49, z + g), 'white') for a, b, e, g in ((-w - .07, -h - .07, w + .07, -h), (-w - .07, h, w + .07, h + .07), (-w - .07, -h, -w, h), (w, -h, w + .07, h), (-.02, -h, .02, h))]
    for x, z, w, h, k in ((-1.3, 1.62, .34, .26, (.10, .22, .24)), (-.45, 1.55, .20, .28, (.42, .20, .10))) if not win else ((-1.1, 1.6, .42, .30, (.28, .30, .16)),): m.box((x - w - .035, .325, z - h - .035), (x + w + .035, .36, z + h + .035), 'woodd'); m.quad([(x - w, .323, z - h), (x + w, .323, z - h), (x + w, .323, z + h), (x - w, .323, z + h)], 'matt', k)
    save(n, m)
def flamp():
    m = Mesh(); m.lathe([(0, 0), (.13, 0), (.135, .012), (.12, .022), (.02, .03)], 'brass', 32); m.tube([(0, 0, .02), (0, 0, 1.45)], .010, 'brass', 12); m.lathe([(.20, 1.36), (.125, 1.66)], 'shade', 32); m.lathe([(.119, 1.66), (.194, 1.36)][::-1], 'shade', 32); save('flamp', m)
def stand(): m = Mesh(); m.bev((-.52, -.21, .10), (.52, .21, .46), 'woodd', .02); [m.tube([(x, y, 0), (x * .96, y * .9, .11)], .016, 'woodd', 10) for x in (-.45, .45) for y in (-.15, .15)]; save('stand', m)
def clock():
    """alarm clock, face to -y"""
    m = Mesh(); a = (X, Z, -Y); R = .075; o = np.array([0, 0, R + .018]); m.lathe([(0, -.030), (R * .7, -.030), (R, -.018), (R + .003, .010), (R + .003, .022), (R - .006, .025), (R - .008, .017)], 'brass', 48, o, ax=a); m.lathe([(R - .008, .017), (0, .017)], 'face', 48, o, ax=a)
    for i in range(12): t = i * np.pi / 6; d = np.array([np.sin(t), 0, np.cos(t)]); w = .0022 if i % 3 else .0036; l = .009 if i % 3 else .014; n = np.array([np.cos(t), 0, -np.sin(t)]); c = o + d * (R - .017) - Y * .0176; m.quad([c - n * w - d * l / 2, c + n * w - d * l / 2, c + n * w + d * l / 2, c - n * w + d * l / 2], 'black')
    for s in (-1, 1): m.lathe([(.024, 0), (.022, .012), (.012, .020), (0, .022)], 'brass', 24, o + (s * .045, 0, R + .004), ax=(np.array([np.cos(.5), 0, -s * np.sin(.5)]), Y, unit(np.array([s * np.sin(.5), 0, np.cos(.5)])))) ; m.tube([(s * .035, .0, .025), (s * .055, 0, 0)], .005, 'brass', 8)
    save('clock', m)
    for n, l, w in (('hand_h', .034, .0034), ('hand_m', .052, .0022)): m = Mesh(); m.quad([(-w, 0, -.010), (w, 0, -.010), (w * .5, 0, l), (-w * .5, 0, l)], 'black'); save(n, m)
def table5():
    """five cups that came along"""
    m = Mesh(); h = .60; r = .40; m.lathe([(0, h - .028), (r - .02, h - .028), (r - .004, h - .020), (r, h - .010), (r - .004, h - .002), (r - .012, h)], 'woodd', 72, hard=30); m.disc((0, 0, h), r - .012, 'woodd', 72); m.lathe([(.034, .10), (.028, .16), (.040, .24), (.022, .34), (.022, .44), (.034, .52), (.12, h - .03)], 'woodd', 28)
    for i in range(4): a = i * np.pi / 2 + .6; d = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, 12)[:, None]; m.tube((1 - t) ** 2 * (Z * .17) + 2 * t * (1 - t) * (d * .20 + Z * .20) + t * t * (d * .34 + Z * .016), np.linspace(.024, .013, 12), 'woodd', 12)
    for i, c in enumerate(CUPS): p = cupat(i); k = Mesh(); cup(k, (0, 0, 0), 'china', c); m.add(k, rot(40 + 75 * i, 'z', (*p, h)))
    save('table5', m)
CUPS = [(1.15, 1.13, 1.08), (.22, .42, .48), (1.05, .46, .28), (.98, .80, .36), (.16, .17, .20)]
def cupat(i): a = np.radians(90 + 72 * i + 8); return (.235 * np.cos(a), .235 * np.sin(a))
def stable(n='stable'):
    """small table without a cup, and the cup alone"""
    m = Mesh(); h = .56; m.lathe([(0, h - .022), (.20, h - .022), (.212, h - .014), (.215, h - .006), (.208, h)], 'woodd', 56, hard=30); m.disc((0, 0, h), .208, 'woodd', 56); m.tube([(0, 0, .02), (0, 0, h - .02)], .016, 'woodd', 14); m.lathe([(0, 0), (.15, 0), (.155, .010), (.13, .020), (.03, .030)], 'woodd', 40); save(n, m); m = Mesh(); cup(m); save('cup', m)
def case():
    import suitcase, mats; suitcase_names = ['a_suitcase'] * 4; m = Mesh(); suitcase.add(m, mat(p=(0, 0, 0)), tint=suitcase.YELLOW, mats=None if False else suitcase_names); save('case', m)
def prop(n):
    import os; f = f'assets/{n}.npz'; z = np.load(f if os.path.exists(f) else f'../fold/{f}'); v = z['v'].copy(); k = dict(tv=.62, sofa_grey=1.72).get(n, 1.); v *= k; v[:, 2] -= v[:, 2].min(); m = Mesh(); m.raw(v, z['n'], z['u'], z['i'], 'a_' + n); save(n, m)
def houses(): house('house1', 'matt', (.62, .55, .40)); house('house2', 'matt', (.20, .34, .36), (.10, .09, .09), W=3.8, E=2.9, A=4.9, door=-1., wins=((.75, 1.1), (.75, 2.75)), chim=0); house('house3', 'brick', (1., 1., 1.), (.09, .09, .10), W=5.4, E=2.4, A=4.0, door=1.4, wins=((-1.6, 1.0), (-.1, 1.0)), chim=-1.5); house('house4', 'matt', (.66, .60, .56), (.30, .12, .08), W=3.2, E=2.3, A=4.2, door=.7, wins=((-.75, 1.0),), chim=0)
def walls(): rwall('rwall1', 'wall', (1, 1, 1), 1); rwall('rwall2', 'matt', (.24, .36, .33), 0); rwall('rwall3', 'matt', (.52, .30, .24), 1)
ALL = dict(arcade=arcade, slab=slab, ladder=ladder, chair=chair, houses=houses, walls=walls, flamp=flamp, stand=stand, clock=clock, table5=table5, stable=stable, case=case, **{n: (lambda n: lambda: prop(n))(n) for n in ('sofa', 'armchair', 'tv', 'sofa_grey')})
