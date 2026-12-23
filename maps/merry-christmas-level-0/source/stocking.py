"""stocking.py: a knitted Christmas stocking with something in it, sculpted -> assets/stocking_own.npz. hangs from z = .40 at x = 0, y = 0 is the wall side, front -y"""
import numpy as np, figures as Fg; from figures import cap, ell, smin, smax, A3, F; from kit import *; from mats import NAMES
def body(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = p * A3(1, 1.45, 1); d = cap(q, (0, 0, .40), (-.004, 0, .17), .062, .058); d = smin(d, cap(q, (-.004, 0, .16), (.030, 0, .085), .060, .056), .03); d = smin(d, cap(q, (.030, 0, .083), (.108, 0, .062), .055, .046), .03); d = d - .006 * np.exp(-((z - .22) / .05) ** 2) * (y < 0); n = np.clip(1 - np.abs(d) / .03, 0, 1); d = d - n * .0022 * np.sin(z * 75 + x * 30) * np.exp(-((z - .13) / .05) ** 2); return np.maximum(d / 1.2, z - .385)
def cuff(p): q = p * A3(1, 1.45, 1); r = np.hypot(q[..., 0], q[..., 1]) - .064; e = np.abs(p[..., 2] - .362) - .040; k = np.sin(p[..., 0] * 260 + 2 * np.sin(p[..., 2] * 190)) * np.sin(p[..., 2] * 270 + 1.) ; return smax(np.abs(r) - .010, e, .012) - .0022 * k
def make():
    m = Mesh()
    for fn, lo, hi, h, mt, c in ((body, (-.09, -.07, -.01), (.19, .07, .40), .0036, 'knit', None), (cuff, (-.09, -.07, .30), (.09, .07, .42), .0032, 'wool', (.80, .75, .66))):
        v, f, n = Fg.field(fn, lo, hi, h); ao = np.clip(1 - .45 * np.clip(1 - np.minimum(cuff((v + n * .02).astype(F)), body((v + n * .02).astype(F))) / .02, 0, 1), .3, 1)[:, None]
        if c is None: X_, Z_ = v[:, 0], v[:, 2]; heel = (np.hypot(X_ + .035, Z_ - .075) < .045); toe = X_ > .112; band = (np.abs(((Z_ - .16) / .048) % 1 - .5) < .20) & (Z_ > .16); c = np.where((heel | toe)[:, None], (.75, .70, .60), np.where(band[:, None], (.10, .26, .10), (.60, .035, .040)))
        Fg.put(m, v, f, n, mt, ao * np.asarray(c))
    m.tube([(-.05, 0, .39), (-.052, .004, .425), (-.046, .004, .445), (-.040, 0, .39)], .003, 'wool', 6, c=(.55, .05, .05)); return m.done()
if __name__ == '__main__': d = make(); np.savez('assets/stocking_own.npz', **{**{k: d[k] for k in ('v', 'n', 'u', 'c', 'i')}, 'm': np.array([NAMES[i] for i in d['m']])}); print('stocking', len(d['i']))
