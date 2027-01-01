"""things.py: loose things, each round its own middle (centre of mass near the origin), z up. mesh(name); BODY: contact points, mass, share of water it pushes away"""
import numpy as np
from kit import *
def sign():
    """folding wet floor sign, 62 cm"""
    M = Mesh(); h, w, t = .62, .30, .010; al = np.radians(13.)
    for s in (-1, 1):
        n = np.array((0, s * np.cos(al), np.sin(al))); u = np.array((0, -s * np.sin(al), np.cos(al))); r = X * -s; o = np.array((0, s * h * np.sin(al), 0)); P = aff(r, u, n, o); A = Mesh(); A.bev((-w / 2, .04, -t), (w / 2, h * .93, t * .2), 'yel', .006); A.bev((-w / 2, 0, -t), (-w / 2 + .07, .06, t * .2), 'yel', .006); A.bev((w / 2 - .07, 0, -t), (w / 2, .06, t * .2), 'yel', .006); A.tube([(x, h * .93 + .035 * np.sin(np.pi * (x / .17 + .5)), -t * .4) for x in np.linspace(-.085, .085, 9)], .011, 'yel', 8)
        A.panel((-w / 2 + .012, .055, t * .2 + .0006), X * (w - .024), Y * (h * .90 - .055), 'sign', (1, 1, 1), None, (.012, .045, .488, .955)); M.add(A, P)
    M.box((-.02, -.09, .30), (.02, .09, .306), 'rubber'); return shift(M, (0, 0, -.27))
def shift(M, d): B = Mesh(); B.add(M, mat(p=d)); return B
def straps(M, P0, P1, w, m='vinyl', gap=.012, bw=.050, sag=.012, col=(1, 1, 1)):
    """bands from tube to tube along the way P0 -> P1"""
    L = np.linalg.norm(P1 - P0); n = max(1, int(L / (bw + gap))); a = unit(P1 - P0); up = unit(np.cross(X, a))
    for i in range(n):
        c = P0 + a * (i + .5) * L / n; x = np.linspace(-w / 2, w / 2, 7); z = -sag * (1 - (2 * x / w) ** 2); Q = c + X * x[:, None] + up * z[:, None]
        for s in (-1, 1): V = np.concatenate([Q - a * bw / 2 + up * .002 * s, Q + a * bw / 2 + up * .002 * s]); k = np.arange(6); I = np.concatenate([np.stack([k, k + 1, k + 8], 1), np.stack([k, k + 8, k + 7], 1)]); M.raw(V, up * s, np.concatenate([np.c_[x, 0 * x], np.c_[x, 0 * x + bw]]), I if np.cross(X, a) @ up * s > 0 else I[:, ::-1], m, col)
        for s in (-1, 1): M.tube([c + X * s * (w / 2) - a * bw / 2, c + X * s * (w / 2) + a * bw / 2], .0165, m, 10, c=col)
def rounded(P, r=.06, n=5):
    """corners of a line of tube, rounded"""
    P = [np.asarray(p, float) for p in P]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]): d0, d1 = unit(a - b), unit(c - b); k = min(r, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45); o += [(1 - t) ** 2 * (b + d0 * k) + 2 * t * (1 - t) * b + t * t * (b + d1 * k) for t in np.linspace(0, 1, n)]
    return np.array(o + [P[-1]])
def chair():
    """pool chair: white tube, white bands; the back is -y ... the sitter looks to +y"""
    M = Mesh(); w = .50; T = .0135
    for s in (-1, 1): x = s * w / 2; M.tube(rounded([(x, .24, 0), (x, .27, .43), (x, -.20, .39), (x, -.42, .92)], .07), T, 'white', 12); M.tube(rounded([(x, -.38, 0), (x, -.24, .62), (x * 1.0, .30, .64), (x, .255, .22)], .08), T, 'white', 12); M.box((x - .022, -.16, .652), (x + .022, .24, .664), 'vinyl'); [M.lathe([(.017, 0), (.017, .03), (0, .03)], 'rubber', 10, (x, y, -.004)) for y in (.24, -.38)]
    M.tube([(-w / 2, .245, .11), (w / 2, .245, .11)], .010, 'white', 8); M.tube([(-w / 2, -.355, .11), (w / 2, -.355, .11)], .010, 'white', 8); M.tube([(-w / 2, -.42, .92), (w / 2, -.42, .92)], T, 'white', 10); M.tube([(-w / 2, .25, .43), (w / 2, .25, .43)], T, 'white', 10)
    straps(M, v3(0, .235, .427), v3(0, -.175, .392), w); straps(M, v3(0, -.215, .425), v3(0, -.405, .885), w); return shift(M, (0, .06, -.42))
def lounger():
    M = Mesh(); w = .62; T = .015
    for s in (-1, 1):
        x = s * w / 2; M.tube(rounded([(x, .95, .33), (x, -.28, .33), (x, -.86, .74)], .06), T, 'white', 12)
        for y in (.72, -.22): M.tube(rounded([(x, y + .17, .33), (x, y + .13, .02), (x, y - .13, .02), (x, y - .17, .33)], .05), T, 'white', 10)
    for y, z in ((.95, .33), (-.86, .74), (.85, .02), (-.35, .02)): M.tube([(-w / 2, y, z), (w / 2, y, z)], T, 'white', 10)
    BL = (.05, .30, .52); straps(M, v3(0, .92, .333), v3(0, -.25, .333), w, col=BL); straps(M, v3(0, -.31, .36), v3(0, -.84, .728), w, col=BL); return shift(M, (0, 0, -.30))
def ball(k=0):
    """k 0: beach ball in six colours; 1.. plain ones"""
    M = Mesh(); C_ = [(.86, .07, .06), (.95, .95, .92), (.06, .22, .70), (.95, .95, .92), (.95, .66, .03), (.95, .95, .92)]; th = np.linspace(-np.pi / 2, np.pi / 2, 25); pr = np.stack([np.cos(th), np.sin(th)], 1)
    for i in range(6): M.lathe(pr, 'gloss', 8, c=C_[i] if k == 0 else [(.86, .07, .06), (.06, .30, .76), (.95, .66, .03), (.05, .55, .30), (.93, .93, .90), (.86, .25, .52)][k - 1], a0=i * np.pi / 3, a1=(i + 1) * np.pi / 3)
    if k == 0: [M.lathe([(.16, .987 * s), (.0, 1.0 * s)] if s > 0 else [(0, -1.0), (.16, -.987)], 'gloss', 16, c=(.95, .95, .92)) for s in (-1, 1)]; M.lathe([(.03, 1.0), (.028, 1.03), (0, 1.032)], 'gloss', 10, c=(.95, .95, .92))
    return M
def drop(): M = Mesh(); th = np.linspace(-np.pi / 2, np.pi / 2, 9); M.lathe(np.stack([np.cos(th), np.sin(th)], 1), 'drop', 12); return M
def buoy():
    M = Mesh(); a = np.linspace(0, 2 * np.pi, 49)[:-1]; P = np.stack([np.cos(a) * .27, np.sin(a) * .27, 0 * a], 1)
    for i in range(8): b = np.linspace(i, i + 1, 9) * np.pi / 4; M.tube(np.stack([np.cos(b) * .27, np.sin(b) * .27, 0 * b], 1), .062, 'gloss', 14, c=(.90, .22, .05) if i % 2 else (.94, .94, .92), caps=False)
    return M
MAKE = dict(sign=sign, chair=chair, lounger=lounger, drop=drop, buoy=buoy, **{f'ball{k}': (lambda k=k: ball(k)) for k in range(7)}); NAMES_ = list(MAKE)
def mesh(n): return MAKE[n]()
# points that touch, and the middle of the thing (own frame)
def pts_sign(): return np.array([(x, y, -.27) for x in (-.14, .14) for y in (-.135, .135)] + [(x, y, .30) for x in (-.09, .09) for y in (-.02, .02)] + [(x, y, .02) for x in (-.15, .15) for y in (-.09, .09)])
def pts_chair(): return np.array([(x, y, -.42) for x in (-.25, .25) for y in (.30, -.32)] + [(x, -.36, .50) for x in (-.25, .25)] + [(x, y, z) for x in (-.25, .25) for y, z in ((.36, .22), (-.18, .20), (.32, .01), (-.14, -.03))])
def pts_lounger(): return np.array([(x, y, -.295) for x in (-.31, .31) for y in (.85, .59, -.09, -.35)] + [(x, -.86, .44) for x in (-.31, .31)] + [(x, y, .03) for x in (-.31, .31) for y in (.95, .3, -.28)])
if __name__ == '__main__':
    for n in NAMES_: M = mesh(n); d = M.done(); print(n, M.tris, np.round(d['v'].min(0), 2), np.round(d['v'].max(0), 2))
