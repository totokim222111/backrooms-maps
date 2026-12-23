"""sofa.py: the green sofa, sculpted as distance fields (same seat as before: .47 high, back cushions in front of y = 2.20) -> assets/sofa_own.npz  (in the room's coordinates, centre x = 0)"""
import numpy as np, time; from scipy.ndimage import gaussian_filter, map_coordinates; import figures as Fg; from figures import rbox, smin, smax, A3, F; from kit import *; from mats import NAMES
g = np.random.default_rng(5); NO = [gaussian_filter(g.normal(size=(64, 64, 64)).astype(F), s, mode='wrap') for s in (1.6, 3.2)]; NO = [n / n.std() for n in NO]
def noise(p, k, f): q = np.moveaxis(p * f, -1, 0) % 64; return map_coordinates(NO[k], q, order=1, mode='wrap')
def cushion(p, c, b, r, puff, ax=None, a=1, dent=None):
    """a filled bag: the middle of its big faces swells, the edge is pinched"""
    q = p - A3(*c); q = q if ax is None else q @ np.stack(ax, 1).astype(F); o = [i for i in range(3) if i != a]; w = np.clip(1 - (q[..., o[0]] / b[o[0]]) ** 2, 0, 1) * np.clip(1 - (q[..., o[1]] / b[o[1]]) ** 2, 0, 1); d = rbox(q, (0, 0, 0), b, r); s = np.abs(q[..., a]) / b[a]; d = d - puff * w ** .55 * np.clip(s, 0, 1)
    if dent is not None: d = d + dent[2] * np.exp(-((q[..., o[0]] - dent[0]) ** 2 + (q[..., o[1]] - dent[1]) ** 2) / dent[3] ** 2) * (q[..., a] > 0)
    e = np.minimum(b[o[0]] - np.abs(q[..., o[0]]), b[o[1]] - np.abs(q[..., o[1]])); near = np.clip(1 - np.abs(d) / .05, 0, 1); return d - near * (.0035 * noise(p, 0, 90) * np.exp(-(e / .10) ** 2) + .0045 * noise(p, 1, 60))
tilt = lambda a: (lambda c, s: (A3(1, 0, 0), A3(0, c, s), A3(0, -s, c)))(np.cos(np.radians(a)), np.sin(np.radians(a)))
def frame(p):
    x = np.abs(p[..., 0]); q = np.stack([x, p[..., 1], p[..., 2]], -1); d = rbox(q, (0, 2.36, .215), (.80, .41, .105), .03); d = smin(d, rbox(q, (0, 1.985, .44), (.86, .075, .34), .055), .02)
    top = np.hypot(p[..., 1] - 1.985, p[..., 2] - .775) - .070; top = np.maximum(top, x - .88); d = smin(d, top, .03)                                    # rolled back
    arm = rbox(q, (.865, 2.36, .33), (.085, .435, .22), .05); roll = np.hypot(x - .885, q[..., 2] - .565) - (.098 - .006 * np.cos((q[..., 1] - 2.36) * 7.)); roll = np.maximum(roll, np.abs(q[..., 1] - 2.36) - .452); d = smin(d, smin(arm, roll, .035), .012); near = np.clip(1 - np.abs(d) / .04, 0, 1)
    return d - near * (.0030 * noise(p, 0, 70) + .0035 * noise(p, 1, 50))
def seat(s): return lambda p: cushion(p, (s * .390, 2.425, .392), (.382, .385, .080), .052, .024, a=2, dent=(.02, -.04, .020, .20))
def back(s): return lambda p: cushion(p, (s * .390, 2.130, .665), (.378, .092, .215), .070, .040, ax=tilt(-9), a=1, dent=(.0, .03, .022, .17))
def make():
    m = Mesh(); C = np.array((.115, .175, .062)); parts = [(frame, (-1.02, 1.86, .06), (1.02, 2.86, .90), .0140)] + [(f(s), (s * .39 - .43, 2.0 if f is seat else 1.94, .28 if f is seat else .40), (s * .39 + .43, 2.86 if f is seat else 2.34, .52 if f is seat else .93), .0110) for s in (-1, 1) for f in (seat, back)]
    every = lambda p: np.min([f(p) for f, *_ in parts], 0)
    for fn, lo, hi, h in parts:
        v, f, n = Fg.field(fn, lo, hi, h); ao = np.ones(len(v))
        for r, w in ((.02, .35), (.05, .25), (.11, .20)): ao -= w * np.clip(1 - every((v + n * r).astype(F)) / r, 0, 1)
        Fg.put(m, v, f, n, 'cord', np.clip(ao, .15, 1)[:, None] * C[None])
    for s in (-1, 1):                                                                                        # piping round the front of the arms and the seat cushions
        a = np.linspace(-.6, np.pi + .75, 40); m.tube(np.c_[s * .885 + .101 * np.cos(a) * s, np.full(40, 2.813), .565 + .101 * np.sin(a)], .0045, 'cord', 7, c=tuple(C * .7))
        x0, x1 = s * .39 - .372, s * .39 + .372
        for z in (.343, .441): m.tube([(x0, 2.44, z), (x0 + .004, 2.78, z), (x0 + .028, 2.803, z), (x1 - .028, 2.803, z), (x1 - .004, 2.78, z), (x1, 2.44, z)], .0042, 'cord', 7, c=tuple(C * .7))
        for y in (1.96, 2.74): m.lathe([(.022, 0), (.030, .03), (.026, .11)], 'wood', 18, (s * .84, y, 0), c=(.6, .5, .45))
    return m.done()
if __name__ == '__main__':
    t = time.time(); d = make(); np.savez('assets/sofa_own.npz', **{**{k: d[k] for k in ('v', 'n', 'u', 'c', 'i', 'f')}, 'm': np.array([NAMES[i] for i in d['m']])}); print('sofa', len(d['i']), 'faces', round(time.time() - t, 1), 's')
