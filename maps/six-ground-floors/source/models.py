"""models.py: the little locomotive and the popcorn cart, built part by part"""
import numpy as np; from kit import *; from parts import globe, ring
R_, CR, GO = (.58, .022, .024), (.86, .76, .56), 'brass'
def xl(m, pr, mt, seg, p, c=(1, 1, 1), hard=30):
    """turned part along +x"""
    m.lathe(pr, mt, seg, p, ax=(-Z, Y, X), c=c, hard=hard)
def wheel(m, p, r, w, sy):
    ax = (X, -Z * sy, Y * sy); m.lathe([(r - .045, -w / 2), (r - .012, -w / 2), (r, -w / 2 + .014), (r, w / 2 - .014), (r - .012, w / 2), (r - .045, w / 2)], 'rubber', 40, p, ax=ax, c=(.25, .25, .25)); m.lathe([(r - .045, w / 2 - .01), (r - .055, w / 2 - .035), (.05, w / 2 - .028), (.045, w / 2 + .004), (.03, w / 2 + .012), (1e-4, w / 2 + .013)], 'chrome', 32, p, ax=ax)
    for i in range(6): a = i * np.pi / 3; q = np.add(p, (.032 * 1.9 * np.cos(a), sy * (w / 2 - .02), .032 * 1.9 * np.sin(a))); m.lathe([(.008, 0), (.007, .008), (1e-4, .010)], 'chrome', 6, q, ax=ax)
def loco():
    m = Mesh(); zc = .78; r = .33
    m.bev((-.98, -.40, .17), (.80, .40, .27), 'gloss', .02, (.10, .09, .09)); m.bev((-.99, -.42, .27), (.72, .42, .32), 'gloss', .015, R_); m.tube([(-.99, .425, .325), (.72, .425, .325)], .012, GO, 8); m.tube([(-.99, -.425, .325), (.72, -.425, .325)], .012, GO, 8)
    xl(m, [(r, -.12), (r, .70), (r + .022, .705), (r + .026, .72), (r + .022, .745), (r - .02, .75)], 'gloss', 64, (0, 0, zc), R_)
    xl(m, [(r - .02, .748), (r - .035, .765), (.19, .80), (.135, .802)], 'gloss', 64, (0, 0, zc), CR); xl(m, [(.150, .798), (.156, .83), (.150, .86), (.128, .872), (.122, .862), (.120, .84)], GO, 48, (0, 0, zc)); xl(m, [(.121, .846), (.08, .862), (1e-4, .868)], 'headlamp', 40, (0, 0, zc))
    m.lathe([(r, 0), (1e-4, .001)], 'gloss', 64, (-.12, 0, zc), ax=(Z, Y, -X), c=R_); m.box((.70, -.29, .27), (.77, .29, .48), 'dark')
    for i in range(12): a = i * np.pi / 6 + .26; xl(m, [(.011, 0), (.009, .008), (1e-4, .011)], GO, 10, (.752, (r + .002) * np.cos(a) * .985, zc + (r + .002) * np.sin(a) * .985))
    for x in (.12, .52): xl(m, [(r + .001, -.022), (r + .007, -.018), (r + .007, .018), (r + .001, .022)], GO, 64, (x, 0, zc))
    m.lathe([(.105, -.05), (.095, .0), (.088, .02), (.088, .20), (.100, .30), (.150, .42), (.158, .43), (.158, .47), (.146, .475), (.138, .46), (.09, .33), (1e-4, .32)], 'gloss', 48, (.50, 0, zc + r - .02), c=R_); m.lathe([(.0895, .08), (.0895, .17)], 'gloss', 48, (.50, 0, zc + r - .02), c=CR); m.lathe([(.159, .428), (.164, .435), (.164, .468), (.146, .478)], GO, 48, (.50, 0, zc + r - .02))
    m.lathe([(.115, -.03), (.115, .01), (.120, .016), (.120, .03), (.100, .04)], GO, 40, (.20, 0, zc + r - .01)); m.lathe([(.100, .035), (.098, .07), (.075, .115), (.03, .135), (1e-4, .137)], 'gloss', 40, (.20, 0, zc + r - .01), c=CR); m.lathe([(.022, .13), (.026, .15), (.018, .17), (1e-4, .18)], GO, 20, (.20, 0, zc + r - .01))
    n = 15; A = np.linspace(-1.15, 1.15, n)                                     # the skirt in front, slats with dark between them
    top, bot = lambda a: np.array([.74 + .10 * np.cos(a), .30 * np.sin(a) / .91, .46]), lambda a: np.array([.86 + .20 * np.cos(a), .43 * np.sin(a) / .91, .10])
    for a, b in zip(A[:-1], A[1:]):
        q = lambda f, t: top(f) * (1 - t) + bot(f) * t; k = (b - a) * .24
        for u, v, t0, t1 in ((a, b, 0, .10), (a, b, .84, 1.), (a, a + k, .1, .84), (b - k, b, .1, .84)): m.quad([q(u, t1), q(v, t1), q(v, t0), q(u, t0)], 'gloss', R_)
        ins = np.array([.03, 0, 0]); m.quad([q(a, .84) - ins, q(b, .84) - ins, q(b, .1) - ins, q(a, .1) - ins], 'dark'); m.quad([q(b, 1.) - ins * 1.3, q(a, 1.) - ins * 1.3, q(a, 0) - ins * 1.3, q(b, 0) - ins * 1.3], 'dark')
    P = np.array([bot(a) for a in A]); m.tube(P + [.004, 0, .02], .020, GO, 8); m.tube(np.array([top(a) for a in A]) + [.004, 0, 0], .014, GO, 8)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * .30, sy * .43)); m.bev((-.05, y0, .32), (.60, y1, .54), 'gloss', .02, R_); s = X * (1 if sy < 0 else -1); o = np.array([-.01 if sy < 0 else .56, sy * .4315, .355]); m.panel(o, s * .57, Z * .150, 'gloss', c=CR); fr = [o + Y * sy * .003, o + s * .57 + Y * sy * .003, o + s * .57 + Z * .15 + Y * sy * .003, o + Z * .15 + Y * sy * .003]; m.tube(fr + fr[:1], .005, GO, 6)
        y0, y1 = sorted((sy * .33, sy * .43)); m.bev((-.98, y0, .32), (-.40, y1, .82), 'gloss', .025, R_); o = np.array([-.93 if sy < 0 else -.45, sy * .4315, .47]); m.panel(o, s * .48, Z * .30, 'gloss', c=CR); fr = [o + Y * sy * .003, o + s * .48 + Y * sy * .003, o + s * .48 + Z * .30 + Y * sy * .003, o + Z * .30 + Y * sy * .003]; m.tube(fr + fr[:1], .005, GO, 6); m.tube([(-.98, sy * .38, .835), (-.40, sy * .38, .835)], .016, GO, 8)
        for x in (.36, -.68):
            wheel(m, (x, sy * .40, .19), .19, .11, sy); t = np.linspace(.05, np.pi - .05, 15); O = np.stack([x + .245 * np.cos(t), np.full(15, sy * .335), .19 + .245 * np.sin(t)], 1)
            for a, b in zip(O[:-1], O[1:]): w = Y * sy * .145; m.quad([a, b, b + w, a + w][::1 if sy < 0 else -1], 'gloss', R_); ni = -unit(np.array([(a + b)[0] / 2 - x, 0, (a + b)[2] / 2 - .19])) * -.012; m.quad([a - ni, b - ni, b + w - ni, a + w - ni][::-1 if sy < 0 else 1], 'dark')
            m.tube(O + Y * sy * .145, .009, GO, 6)
    m.bev((-.98, -.34, .32), (-.93, .34, .82), 'gloss', .02, R_); m.bev((-.90, -.32, .34), (-.45, .32, .52), 'leather', .05, (.62, .10, .09)); m.bev((-.94, -.32, .50), (-.82, .32, .98), 'leather', .05, (.62, .10, .09)); m.panel((-.985, .30, .40), -Y * .60, Z * .34, 'gloss', c=CR); m.tube([(-.945, -.33, .99), (-.945, .33, .99)], .016, GO, 8)
    m.bev((-.16, -.33, .32), (-.10, .33, .96), 'gloss', .02, R_); d = unit(np.array([-.5, 0, .85])); c = np.array([-.26, 0, .98]); u, v = Y, np.cross(Y, d); m.tube([(-.13, 0, .86), tuple(c)], .014, 'dark', 8); a = np.linspace(0, 2 * np.pi, 33)[:-1]; m.tube(c + .13 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v), .013, 'dark', 10, closed=True); [m.tube([tuple(c), tuple(c + .125 * (np.cos(q) * u + np.sin(q) * v))], .010, 'dark', 6) for q in (.5, 2.6, 4.7)]
    m.tube([(.03, .20, zc + r - .06), (.03, .20, zc + r + .10)], .012, GO, 8); m.lathe([(.055, 0), (.050, .03), (.030, .055), (.028, .075), (1e-4, .085)], GO, 24, (.03, .20, zc + r + .04)); return m
def pop():
    m = Mesh(); g = np.random.default_rng(4); w, d = .46, .30
    m.bev((-w, -d, .52), (w, d, .96), 'gloss', .02, R_); [m.tube([(sx * (w - .03), sy * (d - .03), .04), (sx * (w - .03), sy * (d - .03), .54)], .022, 'gloss', 8, c=R_) for sx in (-1, 1) for sy in (-1, 1)]; m.box((-w, -d, .22), (w, d, .24), 'gloss', c=R_)
    for sy in (-1, 1): fr = [(-.38, sy * (d + .002), .60), (.38, sy * (d + .002), .60), (.38, sy * (d + .002), .89), (-.38, sy * (d + .002), .89), (-.38, sy * (d + .002), .60)]; m.tube(fr, .005, GO, 6)
    m.bev((-w - .02, -d - .02, .96), (w + .02, d + .02, .99), 'steel', .008); m.box((-w, -d, 1.62), (w, d, 1.65), 'steel'); [m.tube([(sx * w, sy * d, .99), (sx * w, sy * d, 1.63)], .016, 'steel', 8) for sx in (-1, 1) for sy in (-1, 1)]
    m.panel((-w, -d, .99), X * 2 * w, Z * .63, 'glass'); m.panel((w, d, .99), -X * 2 * w, Z * .63, 'glass'); m.panel((w, -d, .99), Y * 2 * d, Z * .63, 'glass'); m.panel((-w, d, .99), -Y * 2 * d, Z * .63, 'glass')
    for i in range(620): x, y = g.uniform(-w + .03, w - .03), g.uniform(-d + .03, d - .03); h = .99 + .20 * np.exp(-(x / .30) ** 2 - (y / .22) ** 2) + g.uniform(-.02, .012); r = g.uniform(.013, .021); m.lathe([(r * .7, -r * .6), (r, 0), (r * .75, r * .6), (1e-4, r)], 'paint', 6, (x, y, h), c=tuple(np.array([.93, .82, .50]) * g.uniform(.82, 1.05)), hard=180)
    m.lathe([(.12, 1.32), (.13, 1.33), (.13, 1.46), (.12, 1.47), (1e-4, 1.475)], 'steel', 30, (.10, 0, 0)); m.tube([(.10, 0, 1.47), (.10, 0, 1.62)], .012, 'steel', 8); m.disc((0, 0, 1.615), .16, 'lit', 24, up=-1)
    for sg in (-1, 1): A = np.array([-.60 * sg, -.44 * sg, 1.60]); up = np.array([0, .44 * sg, .30]); m.panel(A, X * 1.2 * sg, up, 'awning'); dn = -.012 * unit(np.cross(X * sg, up)); m.panel(A + up + dn, X * 1.2 * sg, -up, 'awning'); m.panel(A - Z * .10, X * 1.2 * sg, Z * .10, 'awning'); m.panel(A + X * 1.2 * sg - Z * .10 + dn, -X * 1.2 * sg, Z * .10, 'awning')
    for sx in (-1, 1): m.raw([(sx * .60, -.44, 1.60), (sx * .60, .44, 1.60), (sx * .60, 0, 1.90)], X * sx, [(0, 0), (.9, 0), (.45, .3)], [(0, 1, 2) if sx > 0 else (0, 2, 1)], 'gloss', R_); globe(m, (sx * .60, 0, 1.92), .03, GO)
    for sy in (-1, 1):
        c = np.array([.24, sy * (d + .05), .33]); a = np.linspace(0, 2 * np.pi, 49)[:-1]; m.tube(c + .32 * np.c_[np.cos(a), 0 * a, np.sin(a)], .016, 'rubber', 8, closed=True, c=(.3, .3, .3)); m.tube(c + .30 * np.c_[np.cos(a), 0 * a, np.sin(a)], .010, 'gloss', 6, closed=True, c=R_); [m.tube([tuple(c), tuple(c + .30 * np.array([np.cos(q), 0, np.sin(q)]))], .007, 'gloss', 5, c=R_, caps=False) for q in np.arange(16) * np.pi / 8]; m.lathe([(.04, -.03), (.04, .03), (.02, .045), (1e-4, .05)], GO, 16, c, ax=(X, -Z * sy, Y * sy))
    [m.tube([(-w, sy * .24, .90), (-w - .16, sy * .24, .98), (-w - .30, sy * .24, 1.0)], .014, 'gloss', 8, c=R_) for sy in (-1, 1)]; m.tube([(-w - .30, -.28, 1.0), (-w - .30, .28, 1.0)], .020, 'walk5', 10); m.bev((w, -.2, .90), (w + .28, .2, .92), 'steel', .006); return m
