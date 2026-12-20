"""Trees, lamps, cars, boats, the tram and other small things of the streets.   python street.py  counts triangles of everything, buildings included"""
import numpy as np
from kitn import *
from town import Wall, leaf_tuft, card, BLOCKS, OCHRE, GREEN, BRICK, WHITE, DARK
IRON = (.10, .11, .10); POST = (.30, .31, .29)
def tree(lod, seed=1, h=9., crown=3.4, trunk=.2, kind='round', cards=520):
    b, g = Part(), np.random.default_rng(seed); cz = h * (.62 if kind == 'round' else .55); ends = []
    def branch(p, d, l, r, n):
        P = [p]; q = p.copy()
        for i in range(3): d = unit(d + g.normal(0, .16, 3) + Z * .06); q = q + d * l / 3; P.append(q.copy())
        if r > (.02 if not lod else .06): b.tube(P, np.linspace(r, r * .62, 4), 'bark', 7 if r > .1 else 4, caps=False, vs=.7)
        if n == 0 or r < .014: ends.extend((P[-1], P[2])); return
        for _ in range(g.integers(2, 4)): branch(P[-1] if g.random() < .7 else P[2], unit(d * .8 + g.normal(0, .62, 3) + Z * (.1 if kind == 'round' else .5)), l * g.uniform(.62, .85), r * g.uniform(.5, .7), n - 1)
    branch(np.zeros(3), Z.copy(), h * .36, trunk, 4 if not lod else 3); E = np.array(ends); ctr = v(0, 0, cz); rad = v(crown, crown, h - cz) if kind == 'round' else v(crown * .42, crown * .42, h - cz); sz = (.95 if not lod else 1.6) * crown / 3.4
    for i in range(cards if not lod else cards // 3):
        if g.random() < .5 and len(E): p = E[g.integers(len(E))] + g.normal(0, .35, 3)
        else: d = unit(g.standard_normal(3)); p = ctr + d * rad * g.uniform(.62, 1.) ** .6 * (1 + .18 * np.sin(d[0] * 5 + seed) * np.sin(d[1] * 6 + d[2] * 4))
        if p[2] < h * .26: continue
        o = unit((p - ctr) / rad); d = unit(o + g.normal(0, .55, 3) + Z * .15); a = unit(np.cross(d, g.standard_normal(3))); e = unit(np.cross(a, d) + d * .25); dep = np.clip(np.linalg.norm((p - ctr) / rad), .3, 1.1)
        card(b, p, a, e, sz * g.uniform(.75, 1.25), -.3, .7, g.uniform(.82, 1.12) * (.45 + .6 * dep) * np.array([g.uniform(.94, 1.1), 1, g.uniform(.85, 1.)]), 1., unit(o * .9 + d * .45 + Z * .25), g)
    return b
def bush(lod, seed=3, r=.9): b, g = Part(), np.random.default_rng(seed); leaf_tuft(b, (0, 0, r * .35), r, 26 if lod else 70, g); return b
def hedge(lod, L=4., seed=4, h=1.1, w=.8):
    b, g = Part(), np.random.default_rng(seed); b.box((-L / 2, -w / 2 + .08, 0), (L / 2, w / 2 - .08, h - .08), 'grass', (.34, .42, .26), drop='z-')
    for _ in range(int(L * (22 if lod else 70))):
        k = g.random(); x = g.uniform(-L / 2, L / 2); p, n = (v(x, g.uniform(-w / 2, w / 2), h - .1), Z) if k < .35 else (v(x, -w / 2 + .05, g.uniform(.05, h)), -Y) if k < .65 else (v(x, w / 2 - .05, g.uniform(.05, h)), Y)
        d = unit(n + g.normal(0, .5, 3)); a = unit(np.cross(d, g.standard_normal(3))); card(b, p, a, np.cross(a, d), (.3 if not lod else .5) * g.uniform(.8, 1.2), -.5, .5, np.ones(3) * g.uniform(.5, .85), 0., unit(n + Z * .4), g)
    return b
def lamp(lod, h=7.):
    b = Part(); n = 5 if lod else 10; b.lathe([(.16, 0), (.16, .9), (.1, 1.0), (.085, 1.1), (.05, h)], 'metal', n, c=POST); b.tube([(0, 0, h - .05), (0, -.35, h + .35), (0, -1.1, h + .5), (0, -1.5, h + .48)], .04, 'metal', n, POST)
    b.box((-.16, -2.2, h + .40), (.16, -1.45, h + .56), 'metal', (.36, .36, .33)); b.quad(((-.13, -2.15, h + .395), (-.13, -1.5, h + .395), (.13, -1.5, h + .395), (.13, -2.15, h + .395)), 'lamp', (1, .74, .42)); return b
def lamp_old(lod, h=3.8):
    b = Part(); n = 6 if lod else 12; k = 4 if lod else 6; b.lathe([(.14, 0), (.14, .35), (.09, .45), (.06, .6), (.05, h - .5), (.09, h - .45), (.04, h - .38)], 'metal', n, c=IRON); b.lathe([(.12, h - .38), (.19, h)], 'lamp', k, c=(1, .78, .46), smooth=False)
    b.lathe([(.24, h), (.14, h + .16), (.03, h + .2), (.03, h + .3), (0, h + .33)], 'metal', k, c=IRON, smooth=False); return b
def bench(lod):
    b = Part()
    for y in (-.2, -.09, .02, .13): b.box((-.9, y, .43), (.9, y + .09, .47), 'wood', (.8, .62, .4))
    for i in range(3): b.box((-.9, .24 + i * .035, .58 + i * .12), (.9, .27 + i * .035, .67 + i * .12), 'wood', (.8, .62, .4))
    for x in (-.7, .7): b.box((x - .03, -.2, 0), (x + .03, .24, .43), 'metal', DARK); b.box((x - .03, .2, .4), (x + .03, .27, .95), 'metal', DARK)
    return b
def bin_(lod): b = Part(); b.lathe([(.2, 0), (.23, .75), (.25, .78), (.21, .8), (.19, .5), (0, .5)], 'metal', 10, c=(.24, .27, .22)); return b
def bollard(lod): b = Part(); b.lathe([(.09, 0), (.08, .7), (.1, .74), (.07, .85), (0, .88)], 'metal', 8, c=DARK); return b
SHELL = dict(sedan=[(-2.12, .50, .62), (-2.06, .42, .86), (-1.35, .36, .93), (-.75, .34, .93), (.85, .34, .90), (1.2, .36, .88), (2.0, .40, .76), (2.10, .46, .64)],
             wagon=[(-2.16, .50, .72), (-2.12, .42, .92), (-1.5, .36, .95), (-.75, .34, .94), (.85, .34, .90), (1.2, .36, .88), (2.0, .40, .76), (2.10, .46, .64)],
             van=[(-2.1, .5, .8), (-2.06, .4, 1.0), (-1.4, .36, 1.05), (-.6, .34, 1.05), (.9, .34, 1.02), (1.6, .36, .95), (2.02, .42, .84), (2.08, .48, .7)])
CABIN = dict(sedan=[(-1.45, .93), (-.85, 1.36), (.12, 1.38), (.95, .90)], wagon=[(-2.05, .93), (-1.85, 1.38), (.12, 1.40), (.95, .90)], van=[(-2.02, 1.02), (-1.95, 1.86), (.75, 1.86), (1.35, 1.0)])
def car(lod, kind='sedan'):
    """lofted body, nose towards +x; the paint takes the colour of the copy"""
    b = Part(); w = .82; r = []
    for x, lo, hi in SHELL[kind]: e = w - .06 * (abs(x) / 2.1) ** 4; m = (lo + hi) / 2 + .04; half = [(e - .10, lo - .04), (e, lo + .10), (e + .015, m), (e - .03, hi - .05), (e - .12, hi)]; r.append([v(x, -y, z) for y, z in half] + [v(x, 0, hi + .025)] + [v(x, y, z) for y, z in half[::-1]])
    r = np.array(r); nr = np.cross(np.gradient(r, axis=0), np.gradient(r, axis=1)); nr /= np.maximum(np.linalg.norm(nr, axis=2), 1e-9)[..., None]; nr *= np.sign((nr * (r - v(0, 0, .6))).sum())
    def skin(p, m, n=None, **k):
        """turn the corners so that they face away from the middle of the car"""
        p = [np.asarray(q, float) for q in p]; c = np.mean(p, 0) - v(0, 0, .7); f = np.cross(p[1] - p[0], p[2] - p[0]) @ c < 0; b.quad(p[::-1] if f else p, m, n=None if n is None else n[::-1] if f else n, **k)
    for i in range(len(r) - 1):
        for j in range(10): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; skin([r[a] for a in q], 'carpaint', np.array([nr[a] for a in q]), t=1.)
    for i in (0, -1): [skin((r[i].mean(0), r[i][j], r[i][j + 1]), 'carpaint', t=1.) for j in range(10)]
    (xa, za), (xb, zb), (xc, zc), (xd, zd) = CABIN[kind]; e, f = w - .13, w - .27 if kind != 'van' else w - .16; gl = dict(c=(.5, 0, .5))
    b.box((xb + .02, -f + .01, zb - .05), (xc - .02, f - .01, zb + .015), 'carpaint', t=1., drop='z-'); skin((v(xd, -e, zd), v(xd, e, zd), v(xc, f, zc), v(xc, -f, zc)), 'carglass', **gl); skin((v(xa, -e, za), v(xa, e, za), v(xb, f, zb), v(xb, -f, zb)), 'carglass', **gl)
    for y in (-1, 1):
        q = [v(xa, y * e, za), v(xd, y * e, zd), v(xc, y * f, zc), v(xb, y * f, zb)]; skin(q, 'carglass', **gl); at = lambda t, u: (q[0] + (q[1] - q[0]) * t) * (1 - u) + (q[3] + (q[2] - q[3]) * t) * u + v(0, y * .012, 0)
        for t0, t1 in ((0, .05), (.36, .42), (.69, .74), (.96, 1.)): skin((at(t0, 0), at(t1, 0), at(t1, 1), at(t0, 1)), 'carpaint', t=1.)
        for x in (-1.32, 1.28):
            ax = (X, -Z, -Y) if y < 0 else (X, Z, Y); ax = (ax[0], np.cross(ax[2], ax[0]), ax[2]); o = (x, y * (w - .16), .30); n = 10 if lod else 18; b.lathe([(.30, -.02), (.30, .16), (.27, .185), (.19, .18)], 'rubber', n, o, (.05, .05, .05), ax=ax); b.lathe([(.19, .175), (.17, .15), (.06, .17), (0, .175)], 'metal', n, o, (.6, .6, .58), ax=ax)
            a = np.linspace(0, np.pi, 9); k = y * (w + .004); [skin((v(x, k, .34), v(x + .37 * np.cos(a[i]), k, .34 + .36 * np.sin(a[i])), v(x + .37 * np.cos(a[i + 1]), k, .34 + .36 * np.sin(a[i + 1]))), 'rubber', c=(.02, .02, .02)) for i in range(8)]
        b.box((2.05, y * .58 - .16, .56), (2.12, y * .58 + .16, .72), 'metal', (.85, .84, .78)); b.box((-2.15, y * .60 - .15, .60), (-2.09, y * .60 + .15, .76), 'metal', (.42, .05, .04))
    b.box((2.06, -w + .05, .38), (2.18, w - .05, .50), 'metal', (.62, .62, .6)); b.box((-2.2, -w + .05, .38), (-2.08, w - .05, .50), 'metal', (.62, .62, .6)); return b
def boat(lod):
    b = Part(); n = 12; S = []
    for i in range(n + 1): t = i / n; x = -2.2 + 4.4 * t; w = .75 * np.sin(np.pi * min(t * .85 + .22, 1.)) ** .6 if t < .98 else .04; h = .55 + .18 * t ** 3; S.append([v(x, -w, h), v(x, -w * .8, .05), v(x, 0, -.12 + .25 * t ** 4), v(x, w * .8, .05), v(x, w, h)])
    for i in range(n):
        for j in range(4): q = [S[i][j], S[i][j + 1], S[i + 1][j + 1], S[i + 1][j]]; b.quad(q, 'wood', t=1.); b.quad([p + v(0, 0, .03) for p in q[::-1]], 'wood', (.6, .5, .4))
    b.quad((S[0][0], S[0][4], S[0][3], S[0][1]), 'wood', t=1.); [b.box((x - .12, -.62, .34), (x + .12, .62, .38), 'wood', (.8, .7, .5)) for x in (-1.1, .1, 1.1)]; return b
def tram(lod):
    b, g = Part(), np.random.default_rng(8); L, w = 14.4, 2.3; cr, rd = (.80, .72, .52), (.45, .16, .10)
    for o, t, n, l in (((-L / 2, -w / 2, .35), (1, 0, 0), 9, L), ((L / 2, w / 2, .35), (-1, 0, 0), 9, L), ((L / 2, -w / 2, .35), (0, 1, 0), 1, w), ((-L / 2, w / 2, .35), (0, -1, 0), 1, w)):
        W = Wall(b, o, t, g); u = l / n
        for i in range(n):
            door = n > 1 and i in (1, 7); q = (i * u + .08, .12 if door else .95, (i + 1) * u - .08, 2.15); W.hole(i * u, 0, (i + 1) * u, 2.75, q, 'carpaint', .04, cr, 0.); W.q(*q, 'tramglass', d=-.04, c=(.5, .9, .5), uv=[(x / l, y / 2.75) for x, y in ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3]))])
            if not door: W.q(i * u, .1, (i + 1) * u, .8, 'carpaint', d=.012, c=rd)
    b.box((-L / 2 + .1, -w / 2 + .12, 3.1), (L / 2 - .1, w / 2 - .12, 3.3), 'metal', (.55, .52, .45)); b.box((-L / 2, -w / 2, 3.05), (L / 2, w / 2, 3.12), 'carpaint', cr); b.box((-L / 2 + .8, -w / 2 + .2, .1), (L / 2 - .8, w / 2 - .2, .36), 'rubber', (.04, .04, .04))
    for sx in (1, -1): [b.lathe([(.12, 0), (.12, .05), (0, .06)], 'lamp', 10, (sx * (L / 2 + .005), y, .85), (1, .9, .7) if sx > 0 else (.30, .012, .006), ax=(v(0, sx, 0), Z, v(sx, 0, 0))) for y in (-.75, .75)]
    for x in (-5.4, -3.8, 3.8, 5.4):
        for y in (-1, 1): b.lathe([(.33, 0), (.33, .09), (0, .1)], 'metal', 12, (x, y * .8, .33), (.3, .28, .25), ax=(X, v(0, 0, -y), v(0, y, 0)))
    b.tube([(0, 0, 3.3), (-1.1, 0, 4.1), (.2, 0, 5.2)], .03, 'metal', 5, DARK); b.tube([(.2, -.7, 5.2), (.2, .7, 5.2)], .03, 'metal', 5, DARK); return b
def swings(lod):
    b = Part(); red = (.55, .30, .18); b.tube([(-1.8, 0, 2.3), (1.8, 0, 2.3)], .04, 'metal', 6, red); [b.tube([(x, -1., 0), (x, 0, 2.3), (x, 1., 0)], .04, 'metal', 6, red) for x in (-1.7, 1.7)]
    for c, y in ((-.8, .12), (.8, -.3)): [b.tube([(x, 0, 2.3), (x, y, .5)], .009, 'metal', 4, DARK) for x in (c - .22, c + .22)]; b.box((c - .24, y - .1, .47), (c + .24, y + .1, .5), 'wood', (.6, .45, .3))
    return b
def kiosk(lod):
    b, g = Part(), np.random.default_rng(2); b.box((-1.6, -1.2, 0), (1.6, 1.2, .9), 'metal', OCHRE, drop='z-'); [b.box((x, y, .9), (x + .1, y + .1, 2.4), 'metal', DARK) for x in (-1.6, 1.5) for y in (-1.2, 1.1)]
    for o, t, l in (((-1.6, -1.15, .9), (1, 0, 0), 3.2), ((1.6, 1.15, .9), (-1, 0, 0), 3.2), ((1.55, -1.2, .9), (0, 1, 0), 2.4), ((-1.55, 1.2, .9), (0, -1, 0), 2.4)): Wall(b, o, t, g).q(.1, 0, l - .1, 1.5, 'glass', c=(.4, .9, .5), uv=[(0, .3), (1, .3), (1, .8), (0, .8)])
    b.box((-2., -1.9, 2.4), (2., 1.5, 2.62), 'metal', (.75, .70, .58)); return b
def pole(lod):
    b = Part(); b.lathe([(.14, 0), (.1, 8.5), (0, 8.55)], 'bark', 6 if lod else 8, c=(.8, .72, .6)); b.box((-1., -.06, 7.6), (1., .06, 7.74), 'wood', (.5, .42, .33)); [b.lathe([(.05, 0), (.05, .16), (0, .2)], 'metal', 6, (x, 0, 7.74), (.6, .62, .58)) for x in (-.9, -.3, .3, .9)]; return b
PROPS = dict(tree_a=lambda l: tree(l, 1), tree_b=lambda l: tree(l, 2, 11.5, 4.3, .26, cards=680), tree_c=lambda l: tree(l, 3, 7., 2.7, .15, cards=380), poplar=lambda l: tree(l, 4, 14., 3.6, .22, 'tall', 560), bush=bush, hedge=hedge, lamp=lamp, lamp_old=lamp_old, bench=bench, bin=bin_, bollard=bollard,
             sedan=lambda l: car(l), wagon=lambda l: car(l, 'wagon'), van=lambda l: car(l, 'van'), boat=boat, tram=tram, swings=swings, kiosk=kiosk, pole=pole)
ALL = {**BLOCKS, **PROPS}
def make(n, lod=0): return ALL[n](lod)
if __name__ == '__main__':
    import time
    f = lambda q: sum(len(z[0]) // 3 for z in q.values())
    for n in ALL: t = time.time(); a, c = make(n, 0).arrays(), make(n, 1).arrays(); P = np.concatenate([z[0] for z in a.values()]); print(f'{n:10s} {f(a):7d} {f(c):6d}  {np.ptp(P, axis=0).round(1)}  {time.time() - t:.1f} s', sorted(a))
    print(MAT)
