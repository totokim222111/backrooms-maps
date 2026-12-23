"""tree.py: a real-looking fir, its lamps, balls, garland and star. metres, standing on z = 0"""
import numpy as np; from kit import *
RGBW = np.array([(1., .10, .05), (1., .48, .08), (.12, .85, .16), (.10, .26, 1.), (1., .62, .30)])
def tree(m, o=(0, 0, 0), H=2.12, R=.80, seed=3, bulbs=150):
    g = np.random.default_rng(seed); o = np.asarray(o, float); m.tube([o + (0, 0, z) for z in (0, .3, 1., 1.7, H)], [.045, .042, .030, .016, .006], 'bark', 10); V, N, C, I = [], [], [], []; k = 0; tips = []
    rad = lambda z: R * (1 - ((z - .22) / (H - .16)) ** 1.0) ** .92 * (1 + .0 * z) + .015
    def needles(P0, P1, dens, ln, col):
        nonlocal k
        L = np.linalg.norm(P1 - P0); n = max(4, int(L * dens)); t = g.uniform(0, 1, n)[:, None]; d = (P1 - P0) / L; a = np.cross(d, Z); a = a / max(np.linalg.norm(a), 1e-6); b = np.cross(a, d); f = g.uniform(0, 2 * np.pi, n)[:, None]; out = a * np.cos(f) + b * np.sin(f) * .8 + b * .18; q = unit(out + d * g.uniform(.35, .9, n)[:, None]); base = P0 + (P1 - P0) * t; ln_ = ln * g.uniform(.7, 1.15, n)[:, None]; w = unit(np.cross(q, g.normal(size=(n, 3)))) * .0017; nn = unit(np.cross(q, w)); nn = np.where((nn[:, 2:] < 0), -nn, nn); nn = unit(nn + out * .5 + Z * .3)
        V.append(np.stack([base - w, base + w, base + q * ln_], 1).reshape(-1, 3)); N.append(np.repeat(nn, 3, 0)); c = np.asarray(col) * g.uniform(.65, 1.25, n)[:, None]; C.append(np.stack([c * .6, c * .6, c * 1.25], 1).reshape(-1, 3)); I.append(np.arange(3 * n).reshape(-1, 3) + k); k += 3 * n
    z = .20; w = 0
    while z < H - .10:
        nb = int(np.interp(z, [.2, H], [13, 6])); a0 = w * 2.39996
        for i in range(nb):
            a = a0 + 2 * np.pi * i / nb + g.normal(0, .10); L = rad(z) * g.uniform(.86, 1.06); u = np.array([np.cos(a), np.sin(a), 0]); side = np.array([-u[1], u[0], 0]); s = np.linspace(0, 1, 7); drop = (-.10 * L * s ** 1.0 - .10 * L * s ** 2 + .13 * L * s ** 4); z0_ = z + g.uniform(-.035, .035); P = o + Z * z0_ + u * (L * s)[:, None] + Z * drop[:, None] + side * (g.normal(0, .02) * s ** 2)[:, None]; col = np.array([.050, .125, .040]) * g.uniform(.8, 1.25); m.tube(P, np.linspace(.0075, .0022, 7), 'bark', 5, caps=False)
            for q in range(6): needles(P[q], P[q + 1], 640 if q > 0 else 300, .027, col)
            for q in np.arange(.24, .97, .115 / max(L / .55, .7)):
                b = np.array([np.interp(q, s, P[:, j]) for j in range(3)]); l = L * (.40 * (1 - q) + .10) * g.uniform(.8, 1.15)
                for sg in (-1, 1): e = b + unit(u * .72 + side * sg * .70 + Z * g.uniform(-.55, .30)) * l; needles(b, e, 640, .025, col * 1.1); m.tube([b, e], [.0028, .0012], 'bark', 4, caps=False)
            tips.append((P[-1], P[5], z))
        z += np.interp(z, [.2, H], [.092, .064]); w += 1
    needles(o + Z * (H - .16), o + Z * (H + .02), 700, .022, np.array([.035, .09, .03])); m.raw(np.concatenate(V), np.concatenate(N), 0, np.concatenate(I), 'needle', np.concatenate(C)); nd = k // 3
    lamps = []; T = np.linspace(0, 1, bulbs); zz = .26 + (H - .36) * T ** 1.12; an = np.cumsum(np.r_[0, .150 / np.maximum(np.array([rad(q) for q in zz[1:]]) * .93, .06)]); W = []
    for i in range(bulbs):
        r = rad(zz[i]) * g.uniform(.84, .99); p = o + (r * np.cos(an[i]), r * np.sin(an[i]), zz[i] - .16 * r + g.normal(0, .012)); W.append(p); c = RGBW[i % 5]; m.face = 6 + (i % 2); d = unit(np.array([np.cos(an[i]), np.sin(an[i]), .25])); ax = (unit(np.cross(d, Z)), unit(np.cross(np.cross(d, Z), d)) * -1, d); m.lathe([(.0045, 0), (.0062, .006), (.0055, .015), (.0022, .022), (1e-4, .0235)], 'bulb', 8, p, c=c, ax=ax); m.face = 0; m.lathe([(.0048, -.012), (.0048, 0)], 'green', 6, p, c=(.02, .06, .02), ax=ax); lamps.append((p + d * .035, 6 + (i % 2), c * .030))
    m.tube(np.array(W), .0014, 'green', 4, c=(.015, .04, .015), caps=False)
    for i in range(46):                                                                                    # balls hang from the tips
        P, B, z = tips[g.integers(0, len(tips))] if i > 4 else tips[i * 3]; c = [(.75, .03, .035), (1., .68, .25), (.75, .03, .035), (.9, .88, .84)][i % 4]; r = g.uniform(.026, .038); q = B * .55 + P * .45 - Z * (r + .028); a = np.linspace(-np.pi / 2, np.pi / 2, 13); m.lathe(np.c_[np.maximum(r * np.cos(a), 1e-4), r * np.sin(a)], 'ball', 20, q, c=c); m.lathe([(.007, r - .002), (.007, r + .007), (1e-4, r + .008)], 'gold', 10, q); m.tube([q + Z * (r + .007), q + Z * (r + .034)], .0006, 'dark', 3, caps=False)
    s_ = o + Z * (H + .085); P = []                                                                         # the star
    for i in range(10): a = np.pi / 2 + i * np.pi / 5; r = .095 if i % 2 == 0 else .040; P.append((r * np.cos(a), 0, r * np.sin(a)))
    P = np.array(P)
    for sg in (-1, 1): F = np.array([0, sg * .022, 0]); [m.quad([s_ + P[i], s_ + P[(i + 1) % 10], s_ + F, s_ + F][:4] if sg < 0 else [s_ + P[(i + 1) % 10], s_ + P[i], s_ + F, s_ + F], 'gold') for i in range(10)]
    m.lathe([(.012, -.06), (.010, -.02)], 'gold', 10, s_ - Z * .02); lamps.append((s_ - Y * .07, 6, RGBW[4] * .10)); return lamps, nd
