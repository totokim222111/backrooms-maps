"""the furniture of the shafts and the things on it, at any size. a piece stands in its own frame:
x along the wall (0..w), y back into the wall (0 = the front, facing the shaft), z up (0..h). s is the size of the furniture (1 = ours)."""
import numpy as np
from tk import *
WARM = (1., .70, .40)
class Bag:
    """collects boxes (built all at once), other meshes and lights, in the frame that is set"""
    def __init__(self): self.B = {}; self.L = {}; self.lights = []; self.frame(np.zeros(3), np.eye(3))
    def frame(self, o, A): self.o = np.asarray(o, float); self.A = np.asarray(A, float)
    def w(self, p): return self.o + self.A @ np.asarray(p, float)
    def box(self, lo, hi, mat, r, col=(1, 1, 1), s=1., seed=0, flag=0, R=None, seg=1, look='std', wear=1., skip='', step=None):
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); c = (lo + hi) / 2; h = np.abs(hi - lo) / 2
        if R is not None: c0 = np.asarray(R[1], float); c = c0; RR = self.A @ np.asarray(R[0], float)
        else: RR = self.A
        self.B.setdefault((look, mat, seg, flag, skip, step), []).append((self.w(c), h, r, RR, col, s, seed, wear))
    def add(self, look, m):
        if m is not None and len(m['P']): self.L.setdefault(look, []).append(affine(m, self.A, self.o))
    def light(self, p, k, kind='wall', col=WARM, r=.03): self.lights.append(dict(p=self.w(p).tolist(), k=float(k), kind=kind, col=list(col), r=float(r)))
    def looks(self):
        out = {k: list(v) for k, v in self.L.items()}
        for (look, mat, seg, flag, skip, step), q in self.B.items():
            c, h, r, R, col, s, seed, wear = zip(*q); out.setdefault(look, []).append(boxes(np.array(c), np.array(h), np.array(r, float), mat, np.array(R), np.array(col, float), np.array(s, float), np.array(seed), flag, seg, skip, np.array(wear, float), step))
        return {k: join(v) for k, v in out.items() if v}
def ry_(a): return rmat(0, 0, a)
def rx_(a): return rmat(0, a, 0)
def rz_(a): return rmat(a)
LIE = np.array([[0., 0., 1.], [0., 1., 0.], [-1., 0., 0.]])                                        # a book on its side: its height goes along x, the spine still faces the shaft
def lying(b, x, y, z, wb, db, th, c, s, g, a=0.): b.box((0, 0, 0), (th, db, wb), 'book', .004 * s, c, s, g.integers(256), -1, R=(rmat(a) @ LIE, (x + wb / 2, y + db / 2, z + th / 2)))
# ---------------------------------------------------------------- colours
WOODS = [(1., 1., 1.), (.82, .78, .74), (1.12, 1.02, .9), (.7, .62, .58), (.95, .85, .8)]
BOOKS = np.array([(.34, .055, .040), (.22, .040, .034), (.27, .10, .045), (.15, .070, .036), (.42, .22, .10), (.060, .050, .042), (.095, .13, .070), (.055, .070, .095), (.55, .38, .18), (.20, .13, .075), (.30, .070, .050), (.66, .54, .36), (.12, .055, .035), (.38, .16, .070), (.18, .17, .085), (.47, .30, .16)])
# ---------------------------------------------------------------- small things (built about their own foot, z up)
def jar(r, h, s, g, lid=None, fill=None, sg=None):
    """a glass jar. returns glass, solid parts"""
    t = .0035 * s; rn = r * g.uniform(.72, .86); sh = h * g.uniform(.78, .86)
    out = [(.001 * s, 0), (r - .006 * s, 0), (r, .008 * s), (r, sh), (rn + .004 * s, h - .012 * s), (rn + .004 * s, h - .002 * s), (rn, h), (rn - t, h - .003 * s), (rn - t, h - .02 * s), (r - t, sh - .01 * s), (r - t, .012 * s + t), (r - .01 * s, t * 2), (.001 * s, t * 2)]
    sg = sg or seg_(s, 20); gl = lathe(out, 'glass', sg, (1, 1, 1, 0), crease=50, s=s, seed=int(g.integers(256)))
    so = []
    if lid: so.append(lathe([(.001 * s, h + .016 * s), (rn + .006 * s, h + .016 * s), (rn + .008 * s, h + .01 * s), (rn + .008 * s, h - .008 * s), (rn + .002 * s, h - .008 * s)], lid, sg, crease=40, s=s))
    if fill: lv = h * fill[0]; so.append(setm(lathe([(.001 * s, t * 2), (r - t * 1.6, t * 2), (r - t * 1.6, lv * .96), (r * .7, lv + .006 * s * g.uniform(-1, 1)), (.001 * s, lv)], 'jarfill', 14, (*fill[1], 0), s=s, seed=int(g.integers(256))), flag=1))
    return gl, join(so)
def fine(p, n):
    """the same profile, with the bends carried through more points"""
    from scipy.interpolate import PchipInterpolator as Pc; p = np.array(p, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.unique(np.r_[np.linspace(0, t[-1], n), t]); return list(zip(Pc(t, p[:, 0])(q), Pc(t, p[:, 1])(q)))
seg_ = lambda s, a=22, b=64: int(np.clip(a + 3.2 * (s - 1), a, b))                                 # larger things stand nearer to the eye than their size: more sides
def teacup(s, seed=0, big=1., hi=False):
    k = s * big; sg = 144 if hi else seg_(k); p = [(.001 * k, 0), (.024 * k, 0), (.025 * k, .004 * k), (.022 * k, .007 * k), (.032 * k, .016 * k), (.047 * k, .040 * k), (.056 * k, .068 * k), (.057 * k, .072 * k), (.0545 * k, .0725 * k), (.0535 * k, .068 * k), (.045 * k, .042 * k), (.030 * k, .018 * k), (.001 * k, .013 * k)]
    p = fine(p, 90) if hi else p; cup = lathe(p, 'china', sg, crease=60, s=k, seed=seed); hp = bend([(.0522 * k, 0, .060 * k), (.078 * k, 0, .062 * k), (.082 * k, 0, .038 * k), (.066 * k, 0, .024 * k), (.0355 * k, 0, .022 * k)], 18 if hi else 6, .012 * k)
    hd = setm(tube(hp, np.linspace(.0055, .0045, len(hp)) * k, 'china', 24 if hi else 7 + int(k > 3) * 5, s=k, seed=seed), flag=1)
    ps = [(.001 * k, -.012 * k), (.035 * k, -.012 * k), (.036 * k, -.009 * k), (.060 * k, -.004 * k), (.075 * k, .002 * k), (.074 * k, .0045 * k), (.060 * k, -.0015 * k), (.036 * k, -.005 * k), (.001 * k, -.005 * k)]; sau = lathe(fine(ps, 90) if hi else ps, 'china', sg, crease=50, s=k, seed=seed)
    return join(cup, hd, turn(sau, (0, 0, .012 * k)))
def teapot(s, seed=0):
    p = [(.001 * s, 0), (.04 * s, 0), (.045 * s, .006 * s), (.07 * s, .03 * s), (.082 * s, .06 * s), (.08 * s, .09 * s), (.066 * s, .115 * s), (.04 * s, .128 * s), (.038 * s, .132 * s), (.001 * s, .132 * s)]
    body = lathe(fine(p, 30) if s > 3 else p, 'china', seg_(s, 24), crease=60, s=s, seed=seed); lid = lathe([(.001 * s, .128 * s), (.042 * s, .128 * s), (.04 * s, .136 * s), (.02 * s, .146 * s), (.008 * s, .148 * s), (.012 * s, .158 * s), (.001 * s, .162 * s)], 'china', seg_(s, 18), s=s, seed=seed)
    sp = np.array([(.072 * s, 0, .035 * s), (.10 * s, 0, .05 * s), (.125 * s, 0, .085 * s), (.14 * s, 0, .118 * s), (.152 * s, 0, .124 * s)]); spout = tube(sp, np.linspace(.016, .006, len(sp)) * s, 'china', 8, s=s, seed=seed)
    hd = tube(bend([(-.07 * s, 0, .10 * s), (-.12 * s, 0, .105 * s), (-.125 * s, 0, .06 * s), (-.09 * s, 0, .035 * s), (-.072 * s, 0, .035 * s)], 6, .02 * s), .008 * s, 'china', 7, s=s, seed=seed)
    if s > 3:                                                                                       # seen from close by: a round spout with a lip and an opening, a round handle
        from scipy.interpolate import PchipInterpolator as PI
        n, k = (56, 32) if s > 20 else (20, 14); u = np.linspace(0, 1, n); lid = lathe(fine([(r_ * s, z_ * s) for r_, z_ in ((.001, .128), (.042, .128), (.0425, .131), (.040, .135), (.030, .1415), (.018, .1455), (.0085, .1475), (.0075, .150), (.0105, .1535), (.0118, .157), (.0095, .1605), (.005, .1622), (.001, .1626))], 60 if s > 20 else 24), 'china', seg_(s, 24), s=s, seed=seed); b_ = u[:, None]; q = ((1 - b_) ** 3 * [.054, 0, .037] + 3 * (1 - b_) ** 2 * b_ * [.116, 0, .040] + 3 * (1 - b_) * b_ ** 2 * [.116, 0, .108] + b_ ** 3 * [.150, 0, .127]) * s; r = PI([0, .25, .55, .9, 1], np.array([.0205, .0150, .0098, .0080, .0094]) * s)(u); a = tube(q, r, 'china', k, s=s, seed=seed, caps=False); m = 9 if s > 20 else 5; i = tube(q[-m:], r[-m:] * .78, 'china', k, s=s, seed=seed, caps=False, c=(.55, .50, .44, 0)); i['N'] = -i['N']; i['F'] = i['F'][:, ::-1]; t = unit(q[-1] - q[-2]); x = unit(np.cross(t, [0., 1., 0.])); th = np.linspace(0, 2 * np.pi, k + 1); d = np.cos(th)[:, None] * x + np.sin(th)[:, None] * np.array([0., 1., 0.]); w = np.array([.77, .84, .94, 1.01]) * r[-1]; h = np.array([-.001, .0012, .0012, -.001]) * s; lip = surf(np.stack([q[-1] + d * w_ + t * h_ for w_, h_ in zip(w, h)]), 'china', s=s, seed=seed)
        if (lip['N'] @ t).mean() < 0: lip['N'] = -lip['N']; lip['F'] = lip['F'][:, ::-1]
        e = q[-m]; v = tube(np.stack([e - t * .0005 * s, e]), r[-m] * .8, 'china', k, c=(.08, .07, .06, 0), s=s, seed=seed); spout = join(a, i, lip, v)
        hd = tube(bend([(-.066 * s, 0, .100 * s), (-.115 * s, 0, .108 * s), (-.128 * s, 0, .066 * s), (-.100 * s, 0, .034 * s), (-.066 * s, 0, .034 * s)], 20 if s > 20 else 10, .024 * s), .008 * s, 'china', k * 2 // 3, s=s, seed=seed)
    return join(body, setm(lid, flag=1), setm(spout, flag=1), setm(hd, flag=1))
def frame_gilt(w, h, s, seed=0):
    """an empty gilt frame, flat on the wall (x across, z up, y out of the wall to -y)"""
    k = min(s * 1.45, .23 * min(w, h) / .066); prof = [(0, 0), (-.004 * k, .002 * k), (-.010 * k, .010 * k), (-.020 * k, .018 * k), (-.030 * k, .026 * k), (-.036 * k, .022 * k), (-.040 * k, .030 * k), (-.048 * k, .034 * k), (-.058 * k, .030 * k), (-.064 * k, .022 * k), (-.066 * k, .0 * k)]
    def side(a, c): n = max(4, int(np.linalg.norm(c - a) / (.012 * k))); return a + (c - a) * np.linspace(0, 1, n, endpoint=False)[:, None]
    q = [np.array(p, float) for p in [(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)]]; path = np.vstack([side(q[i], q[(i + 1) % 4]) for i in range(4)])
    m = sweep(prof, path, 'gilt', up=(0, -1, 0), closed=True, s=s, seed=seed); pr = np.array(prof, float); R = []                                                       # each side runs from mitre to mitre at every depth of the moulding
    for i in range(4):
        d = unit(q[(i + 1) % 4] - q[i]); LL = np.linalg.norm(q[(i + 1) % 4] - q[i]); n = len(side(q[i], q[(i + 1) % 4])); t = np.linspace(0, 1, n, endpoint=False)[:, None, None]; a = -pr[None, :, 0, None]; R.append(q[i] + d * (a + t * (LL - 2 * a)) + unit(q[(i + 3) % 4] - q[i]) * a + np.array([0, -1., 0]) * pr[None, :, 1, None])
    R = np.concatenate(R); R = np.concatenate([R, R[:1]]); m2 = surf(R, 'gilt', (1, 1, 1, 0), m['U'].reshape(*R.shape[:2], 2), s=s, seed=seed); assert len(m2['P']) == len(m['P'])
    if (m2['N'].reshape(R.shape)[:, 6:9] @ np.array([0, -1., 0])).mean() < 0: m2['N'] = -m2['N']; m2['F'] = m2['F'][:, ::-1]
    m = m2; P = m['P'].astype(float); c = np.array([w / 2, 0, h / 2]); e = np.abs(P - c); corner = np.exp(-((np.minimum(w / 2 - e[:, 0], 0) ** 2 + np.minimum(h / 2 - e[:, 2], 0) ** 2)) / (.03 * k) ** 2)
    orn = np.abs(fbm(P / (.018 * k) + seed, 2)) * .004 * k * (1 + 1.6 * corner) * np.clip(-P[:, 1] / (.02 * k), 0, 1); m['P'] = (P + m['N'] * orn[:, None]).astype(np.float32); i = .05 * k
    return join(m, boxes([(w / 2, -.004 * k, h / 2)], [((w / 2 - i), .003 * k, (h / 2 - i))], .001 * k, 'wood', col=(.62, .60, .58), s=s, seed=seed, wear=.4), sweep([(0, 0), (0, .010 * k), (-.006 * k, .012 * k), (-.009 * k, .008 * k), (-.009 * k, 0)], [(i * 1.15, 0, i * 1.15), (w - i * 1.15, 0, i * 1.15), (w - i * 1.15, 0, h - i * 1.15), (i * 1.15, 0, h - i * 1.15)], 'gilt', up=(0, -1, 0), closed=True, s=s, seed=seed + 1))
def mapsheet(w, h, s, g, curl=1.):
    """a sheet of paper pinned to a wall, corners curling out (to -y). front = map, back = plain paper"""
    nu, nv = 14, 11; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); cu = g.uniform(.4, 1, 4) * curl
    d = 0.
    for (a, b), c in zip(((0, 0), (1, 0), (0, 1), (1, 1)), cu): r = np.hypot(u - a, (v - b) * h / w); d = d + c * .09 * w * np.clip(1 - r / .38, 0, 1) ** 2.2
    d += .004 * w * np.sin(u * 7 + g.uniform(0, 9)) * np.sin(v * 5 + g.uniform(0, 9)) + .012 * w * (fbm(np.stack([u * 2, v * 2, u * 0 + g.uniform(0, 50)], -1), 2))
    P = np.stack([u * w, -.0015 * s - np.maximum(d, 0), v * h], -1); m = surf(P, 'map', (1, 1, 1, 0), np.stack([u, v], -1), s=s, seed=int(g.integers(256)))
    m['N'] = -np.abs(m['N']) * [0, 1, 0] + m['N'] * [1, 0, 1]; m['N'] = unit(m['N']).astype(np.float32)
    return m
def tack(s): return lathe([(.001 * s, 0), (.0055 * s, 0), (.0055 * s, .0012 * s), (.0035 * s, .0026 * s), (.001 * s, .0029 * s)], 'brass', 12, s=s)
def walllamp(s, g):
    """a brass arm off the wall: either a glass tulip that looks up, or a brass bell with a milky globe that looks down. returns solid, glass, glow parts and the place of the light"""
    bp = turn(lathe([(.001 * s, 0), (.045 * s, 0), (.048 * s, .006 * s), (.040 * s, .016 * s), (.012 * s, .022 * s), (.001 * s, .022 * s)], 'brass', 28, s=s), (0, 0, 0), 0, np.pi / 2)
    if g.random() < .6:
        arm = tube(bend([(0, -.02 * s, 0), (0, -.08 * s, .01 * s), (0, -.13 * s, .11 * s), (0, -.23 * s, .13 * s), (0, -.255 * s, .06 * s)], 8, .06 * s), .0075 * s, 'brass', 10, s=s)
        bell = lathe([(.001 * s, .070 * s), (.016 * s, .068 * s), (.022 * s, .056 * s), (.022 * s, .040 * s), (.034 * s, .032 * s), (.060 * s, .012 * s), (.082 * s, -.022 * s), (.090 * s, -.030 * s), (.0905 * s, -.034 * s), (.087 * s, -.034 * s), (.079 * s, -.024 * s), (.056 * s, .009 * s), (.030 * s, .028 * s), (.001 * s, .030 * s)], 'brass', 30, crease=55, s=s)
        gl = lathe([(.001 * s, -.080 * s), (.020 * s, -.076 * s), (.036 * s, -.062 * s), (.044 * s, -.040 * s), (.042 * s, -.018 * s), (.030 * s, .002 * s), (.022 * s, .014 * s)], 'bulbglass', 22, crease=70, s=s); q = (0, -.255 * s, 0); bulb = turn(lathe([(.001 * s, -.056 * s), (.012 * s, -.05 * s), (.015 * s, -.036 * s), (.010 * s, -.02 * s), (.001 * s, -.016 * s)], 'lamp', 10, s=s), q)
        return join(bp, arm, turn(bell, q)), turn(gl, q), bulb, (0, -.255 * s, -.052 * s)
    arm = tube(bend([(0, -.02 * s, 0), (0, -.14 * s, -.01 * s), (0, -.24 * s, .02 * s), (0, -.26 * s, .055 * s)], 8, .05 * s), .0075 * s, 'brass', 10, s=s)
    cup = turn(lathe([(.001 * s, 0), (.022 * s, 0), (.026 * s, .012 * s), (.020 * s, .03 * s), (.014 * s, .034 * s), (.001 * s, .034 * s)], 'brass', 24, s=s), (0, -.26 * s, .045 * s))
    gl = turn(lathe([(.016 * s, 0), (.022 * s, .005 * s), (.040 * s, .03 * s), (.058 * s, .075 * s), (.066 * s, .105 * s), (.067 * s, .110 * s), (.063 * s, .110 * s), (.055 * s, .078 * s), (.037 * s, .034 * s), (.012 * s, .008 * s)], 'bulbglass', 28, crease=70, s=s), (0, -.26 * s, .07 * s))
    bulb = turn(lathe([(.001 * s, 0), (.012 * s, .004 * s), (.02 * s, .025 * s), (.017 * s, .045 * s), (.001 * s, .05 * s)], 'lamp', 12, s=s), (0, -.26 * s, .075 * s))
    return join(bp, arm, cup), gl, bulb, (0, -.26 * s, .10 * s)
# ---------------------------------------------------------------- the pieces
def books(b, x0, x1, z, hmax, D, s, g, y0=.006, allow_things=True):
    """fill a shelf from x0 to x1 standing on z. returns nothing; puts into the bag"""
    x = x0 + g.uniform(0, .01) * s
    while x < x1 - .012 * s:
        r = g.random()
        if r < .035 and allow_things and x1 - x > .18 * s:                                        # a stack lying down
            n = g.integers(2, 6); wb = g.uniform(.13, .19) * s; zz = z
            for k in range(n):
                th = g.uniform(.018, .04) * s; db = g.uniform(.12, min(.2, D / s - .03)) * s; a = g.uniform(-.06, .06); c = BOOKS[g.integers(len(BOOKS))] * g.uniform(.75, 1.1)
                lying(b, x, y0, zz, wb, db, th, c, s, g, a * .5)
                zz += th
            x += wb + g.uniform(.005, .02) * s; continue
        if r < .06 and allow_things and x1 - x > .14 * s:                                          # a thing among the books
            k = g.random(); xc = x + .07 * s
            if k < .45: gl, so = jar(g.uniform(.035, .055) * s, min(hmax * .85, g.uniform(.09, .16) * s), s, g, lid=['brass', 'iron', None][g.integers(3)], fill=None if g.random() < .5 else (g.uniform(.3, .8), [(.55, .32, .12), (.35, .38, .12), (.7, .6, .45), (.25, .1, .06)][g.integers(4)])); b.add('glass', turn(gl, (xc, y0 + .07 * s, z))); b.add('std', turn(so, (xc, y0 + .07 * s, z)) if so else None)
            elif k < .8: b.add('std', turn(teacup(s, int(g.integers(256))), (xc, y0 + .07 * s, z), g.uniform(0, 6.3)))
            else: b.add('std', turn(teapot(s * .8, int(g.integers(256))), (xc, y0 + .08 * s, z), g.uniform(0, 6.3)))
            x += .15 * s; continue
        th = s * (.016 + .05 * g.random() ** 1.6); hb = min(hmax - .008 * s, s * g.uniform(.17, .31)); db = min(D - .02 * s, s * g.uniform(.13, .22)); c = BOOKS[g.integers(len(BOOKS))] * g.uniform(.7, 1.15); fy = y0 + g.uniform(0, .025) * s
        if x + th > x1: break
        lean = 0.
        if g.random() < .045 and x1 - x > .1 * s: lean = g.uniform(.08, .35)                      # leaning into a gap
        if lean:
            R = ry_(lean); c0 = np.array([x + th / 2 + hb / 2 * np.sin(lean), fy + db / 2, z + hb / 2 * np.cos(lean) + th / 2 * np.sin(lean)]); b.box((0, 0, 0), (th, db, hb), 'book', .005 * s, c, s, g.integers(256), -1, R=(R, c0), skip='+y'); x += th + hb * np.sin(lean) + .004 * s
        else: b.box((x, fy, z), (x + th, fy + db, z + hb), 'book', .0045 * s, c, s, g.integers(256), -1, skip='+y-z'); x += th + g.uniform(0, .0025) * s
def bookcase(b, w, h, D, s, g, sides=True, ncol=None):
    t = .022 * s; pl = .07 * s; wc = WOODS[g.integers(len(WOODS))]; r = .004 * s; sd = int(g.integers(256))
    if sides: b.box((0, 0, 0), (t, D, h), 'wood', r, wc, s, sd); b.box((w - t, 0, 0), (w, D, h), 'wood', r, wc, s, sd)
    xa, xb = (t, w - t) if sides else (0, w)
    b.box((xa, D - .012 * s, 0), (xb, D, h), 'wood', .002 * s, np.array(wc) * .8, s, sd); b.box((xa, .012 * s, 0), (xb, D, pl), 'wood', r, wc, s, sd); b.box((xa, 0, 0), (xb, .014 * s, pl), 'wood', r * 1.5, wc, s, sd)
    ncol = ncol or max(1, int(round((xb - xa) / (.85 * s))))
    cols = np.linspace(xa, xb, ncol + 1)
    for c in cols[1:-1]: b.box((c - t / 2, 0, pl), (c + t / 2, D - .012 * s, h - t), 'wood', r, wc, s, sd)
    z = pl; tops = []
    while z < h - .3 * s:
        sp = g.uniform(.27, .37) * s
        if z + sp + t > h - .18 * s: sp = h - t - z
        tops.append((z, z + sp)); z += sp
        if z < h - t - .01 * s: b.box((xa, .004 * s, z), (xb, D - .012 * s, z + t), 'wood', r, wc, s, sd); b.box((xa, 0, z - .01 * s), (xb, .016 * s, z + t), 'wood', r * 1.3, wc, s, sd); z += t
    b.box((xa - (t if sides else 0), -.012 * s, h - t), (xb + (t if sides else 0), D, h), 'wood', r * 1.5, wc, s, sd)
    for z0, z1 in tops:
        for a, c in zip(cols[:-1], cols[1:]): books(b, a + (t / 2 if a > xa else 0), c - (t / 2 if c < xb else 0), z0, z1 - z0, D - .015 * s, s, g)
def door_panel(b, x0, x1, z0, z1, y, s, wc, sd, panels=2, knob=None, keyhole=True, mat='wood'):
    """a frame-and-panel door in the plane y (front), from x0..x1, z0..z1"""
    st = min(.07 * s, (x1 - x0) * .2); rl = min(.08 * s, (z1 - z0) * .15); th = .02 * s; r = .004 * s
    b.box((x0, y, z0), (x0 + st, y + th, z1), mat, r, wc, s, sd); b.box((x1 - st, y, z0), (x1, y + th, z1), mat, r, wc, s, sd)
    zs = np.linspace(z0 + rl, z1 - rl, panels + 1); b.box((x0 + st, y, z0), (x1 - st, y + th, z0 + rl), mat, r, wc, s, sd); b.box((x0 + st, y, z1 - rl), (x1 - st, y + th, z1), mat, r, wc, s, sd)
    for z in zs[1:-1]: b.box((x0 + st, y, z - rl * .4), (x1 - st, y + th, z + rl * .4), mat, r, wc, s, sd)
    for a, c in zip(zs[:-1], zs[1:]):
        a2 = a + (rl * .4 if a > zs[0] else 0); c2 = c - (rl * .4 if c < zs[-1] else 0); b.box((x0 + st - .002 * s, y + .006 * s, a2 - .002 * s), (x1 - st + .002 * s, y + th * .9, c2 + .002 * s), mat, .012 * s, np.array(wc) * 1.04, s, sd, seg=2)
    if knob is not None:
        kx, kz = knob; k = turn(lathe([(.001 * s, 0), (.008 * s, 0), (.006 * s, .012 * s), (.014 * s, .022 * s), (.015 * s, .03 * s), (.010 * s, .036 * s), (.001 * s, .037 * s)], 'brass', 20, s=s), (kx, y, kz), 0, np.pi / 2); b.add('std', k)
        if keyhole: b.box((kx - .011 * s, y - .003 * s, kz - .055 * s), (kx + .011 * s, y + .001 * s, kz - .02 * s), 'brass', .002 * s, (1, 1, 1), s, sd); b.box((kx - .003 * s, y - .0035 * s, kz - .045 * s), (kx + .003 * s, y - .002 * s, kz - .03 * s), 'black', .0015 * s, (1, 1, 1), s, sd)
def cupboard(b, w, h, D, s, g, sides=True):
    t = .024 * s; wc = WOODS[g.integers(len(WOODS))]; r = .005 * s; sd = int(g.integers(256)); pl = .08 * s
    if sides: b.box((0, .01 * s, 0), (t, D, h), 'wood', r, wc, s, sd); b.box((w - t, .01 * s, 0), (w, D, h), 'wood', r, wc, s, sd)
    b.box((0, D - .012 * s, 0), (w, D, h), 'wood', .002 * s, wc, s, sd); b.box((0, .02 * s, 0), (w, D, pl), 'wood', r, np.array(wc) * .85, s, sd)
    b.box((-.01 * s, -.02 * s, h - .03 * s), (w + .01 * s, D, h), 'wood', r * 2, wc, s, sd); b.box((-.005 * s, -.012 * s, h - .07 * s), (w + .005 * s, D, h - .03 * s), 'wood', r * 2, np.array(wc) * .92, s, sd)
    split = g.random() < .55; zd = h - .07 * s
    nd = max(1, int(round(w / (.48 * s)))); xs = np.linspace(t if sides else 0, w - (t if sides else 0), nd + 1)
    if split:                                                                                       # doors below, open shelves above
        zm = pl + g.uniform(.75, .95) * s; b.box((xs[0], -.01 * s, zm), (xs[-1], D, zm + t), 'wood', r * 1.4, wc, s, sd)
        for i, (a, c) in enumerate(zip(xs[:-1], xs[1:])): door_panel(b, a + .002 * s, c - .002 * s, pl + .004 * s, zm - .004 * s, .004 * s, s, wc, sd, 1, (c - .045 * s if i % 2 == 0 else a + .045 * s, zm - .12 * s))
        bookcase_like = g.random() < .5; z = zm + t
        while z < zd - .25 * s:
            sp = min(g.uniform(.26, .36) * s, zd - z - .02 * s)
            if bookcase_like: books(b, xs[0], xs[-1], z, sp - .02 * s, D - .03 * s, s, g)
            else: shelf_things(b, xs[0], xs[-1], z, sp - .02 * s, D, s, g)
            z += sp
            if z < zd - .05 * s: b.box((xs[0], .01 * s, z), (xs[-1], D, z + t * .8), 'wood', r, wc, s, sd); z += t * .8
    else:
        for i, (a, c) in enumerate(zip(xs[:-1], xs[1:])): door_panel(b, a + .002 * s, c - .002 * s, pl + .004 * s, zd - .004 * s, .004 * s, s, wc, sd, 2 if zd - pl > .8 * s else 1, (c - .045 * s if i % 2 == 0 else a + .045 * s, pl + (zd - pl) * .48))
def shelf_things(b, x0, x1, z, hmax, D, s, g):
    x = x0 + g.uniform(.01, .05) * s
    while x < x1 - .1 * s:
        k = g.random();
        if k < .6:
            r_ = g.uniform(.03, .06) * s; hh = min(hmax * .92, g.uniform(.08, .2) * s); gl, so = jar(r_, hh, s, g, lid=['brass', 'iron', None, None][g.integers(4)], fill=None if g.random() < .45 else (g.uniform(.25, .85), [(.55, .32, .12), (.35, .38, .12), (.7, .6, .45), (.25, .1, .06), (.6, .2, .1)][g.integers(5)]))
            if x + 2 * r_ > x1: break
            b.add('glass', turn(gl, (x + r_, D * .45, z))); b.add('std', turn(so, (x + r_, D * .45, z)) if so else None); x += 2 * r_ + g.uniform(.005, .03) * s
        elif k < .8: b.add('std', turn(teacup(s, int(g.integers(256))), (x + .06 * s, D * .4, z), g.uniform(0, 6.3))); x += .14 * s
        elif k < .9 and hmax > .17 * s: b.add('std', turn(teapot(s, int(g.integers(256))), (x + .1 * s, D * .45, z), g.uniform(0, 6.3))); x += .26 * s
        else:
            n = int(g.integers(2, 5)); zz = z; wb = g.uniform(.12, .18) * s
            if x + wb > x1: break
            for _ in range(n): th = g.uniform(.02, .045) * s; c = BOOKS[g.integers(len(BOOKS))]; lying(b, x, .02 * s, zz, wb, g.uniform(.12, .19) * s, th, c, s, g); zz += th
            x += wb + .02 * s
def chest(b, w, h, D, s, g, sides=True):
    t = .022 * s; wc = WOODS[g.integers(len(WOODS))]; sd = int(g.integers(256)); r = .005 * s; pl = .06 * s
    b.box((0, .01 * s, 0), (w, D, pl), 'wood', r, np.array(wc) * .85, s, sd); b.box((-.012 * s, -.025 * s, h - .03 * s), (w + .012 * s, D, h), 'wood', r * 2, wc, s, sd); b.box((0, 0, pl), (w, D, h - .03 * s), 'wood', r, wc, s, sd, look='std')
    rows = max(2, int(round((h - pl) / (.2 * s)))); cols = max(1, int(round(w / (.55 * s)))); zs = np.linspace(pl + .006 * s, h - .036 * s, rows + 1); xs = np.linspace(.012 * s, w - .012 * s, cols + 1)
    for i in range(rows):
        for j in range(cols):
            a, c, z0, z1 = xs[j] + .003 * s, xs[j + 1] - .003 * s, zs[i] + .003 * s, zs[i + 1] - .003 * s; b.box((a, -.018 * s, z0), (c, .004 * s, z1), 'wood', .006 * s, np.array(wc) * g.uniform(.95, 1.05), s, sd, seg=2)
            xm, zm = (a + c) / 2, (z0 + z1) / 2
            for dx in (-1, 1): b.add('std', turn(lathe([(.001 * s, 0), (.009 * s, 0), (.009 * s, .002 * s), (.004 * s, .004 * s), (.003 * s, .014 * s), (.001 * s, .014 * s)], 'brass', 12, s=s), (xm + dx * .05 * s, -.018 * s, zm + .012 * s), 0, np.pi / 2))
            arc = [(xm + .05 * s * np.cos(a_), -.03 * s - .006 * s * np.sin(a_), zm + .012 * s - .03 * s * np.sin(a_)) for a_ in np.linspace(0, np.pi, 11)]; b.add('std', tube(arc, .003 * s, 'brass', 8, s=s))
            if g.random() < .5: b.box((xm - .008 * s, -.021 * s, zm + .02 * s), (xm + .008 * s, -.017 * s, zm + .042 * s), 'brass', .002 * s, (1, 1, 1), s, sd)
def panelwall(b, w, h, D, s, g, z0=0., lamp=False):
    """wood panelling with pinned maps, empty gilt frames and perhaps a little shelf"""
    wc = WOODS[g.integers(len(WOODS))]; sd = int(g.integers(256)); r = .004 * s; y = .05 * s
    b.box((0, y, z0), (w, D, z0 + h), 'wood', .002 * s, np.array(wc) * .9, s, sd)
    n = max(1, int(round(w / (.5 * s)))); xs = np.linspace(0, w, n + 1)
    for a in xs: b.box((a - .025 * s, y - .012 * s, z0), (a + .025 * s, y + .01 * s, z0 + h), 'wood', r, wc, s, sd)
    b.box((0, y - .015 * s, z0 + h - .05 * s), (w, y + .01 * s, z0 + h), 'wood', r * 1.5, wc, s, sd)
    k = g.random(); used = []
    def free(x, z, ww, hh): return all(x + ww < a or x > c or z + hh < bz or z > dz for a, bz, c, dz in used)
    for _ in range(int(g.integers(2, 5))):
        if g.random() < .55:
            ww, hh = g.uniform(.3, .55) * s, g.uniform(.25, .45) * s
            if ww > w * .9: ww = w * .8; hh = min(hh, h * .6)
            for _ in range(8):
                x = g.uniform(.03 * s, max(w - ww - .03 * s, .031 * s)); z = z0 + g.uniform(.08 * s, max(h - hh - .1 * s, .081 * s))
                if free(x, z, ww, hh): break
            else: continue
            used.append((x, z, x + ww, z + hh)); a = g.uniform(-.06, .06); m = mapsheet(ww, hh, s, g); b.add('sheet', turn(m, (x, y - .013 * s, z), 0, 0, a))
            for cx, cz in ((.03, .03), (ww / s - .03, .03), (.03, hh / s - .03), (ww / s - .03, hh / s - .03)):
                if g.random() < .85: ca, sa = np.cos(a), np.sin(a); b.add('std', turn(tack(s), (x + cx * s * ca - cz * s * sa, y - .016 * s, z + cx * s * sa + cz * s * ca), 0, np.pi / 2))
        else:
            ww, hh = g.uniform(.26, .5) * s, g.uniform(.3, .62) * s
            if ww > w * .9: ww = w * .7
            for _ in range(8):
                x = g.uniform(.04 * s, max(w - ww - .04 * s, .041 * s)); z = z0 + g.uniform(.1 * s, max(h - hh - .12 * s, .101 * s))
                if free(x, z, ww, hh): break
            else: continue
            used.append((x - .07 * s, z - .07 * s, x + ww + .07 * s, z + hh + .07 * s)); b.add('std', turn(frame_gilt(ww, hh, s * g.uniform(.8, 1.2), int(g.integers(256))), (x, y - .013 * s, z)))
            b.add('std', tube([(x + ww / 2 - .1 * s, y - .014 * s, z + hh + .03 * s), (x + ww / 2, y - .016 * s, z + hh + .16 * s), (x + ww / 2 + .1 * s, y - .014 * s, z + hh + .03 * s)], .0015 * s, 'brass', 5, s=s)) if g.random() < .5 else None
def jarshelf(b, w, h, D, s, g, sides=True):
    t = .02 * s; wc = WOODS[g.integers(len(WOODS))]; sd = int(g.integers(256)); r = .004 * s; D2 = min(D, .3 * s)
    if sides: b.box((0, 0, 0), (t, D, h), 'wood', r, wc, s, sd); b.box((w - t, 0, 0), (w, D, h), 'wood', r, wc, s, sd)
    xa, xb = (t, w - t) if sides else (0, w); b.box((xa, D - .012 * s, 0), (xb, D, h), 'wood', .002 * s, np.array(wc) * .75, s, sd)
    z = .05 * s; b.box((xa, 0, 0), (xb, D, z), 'wood', r, wc, s, sd)
    while z < h - .2 * s:
        sp = min(g.uniform(.22, .32) * s, h - z - .03 * s); shelf_things(b, xa, xb, z, sp - .02 * s, D2, s, g); z += sp
        if z < h - .04 * s: b.box((xa, 0, z), (xb, D, z + t), 'wood', r, wc, s, sd); b.box((xa, -.008 * s, z - .025 * s), (xb, .01 * s, z + t), 'wood', r, wc, s, sd); z += t
    b.box((xa - .01 * s, -.015 * s, h - t), (xb + .01 * s, D, h), 'wood', r * 1.5, wc, s, sd)
def bay(b, kind, w, h, D, s, g, sides=True):
    if kind == 'books': bookcase(b, w, h, D, s, g, sides)
    elif kind == 'cupboard': cupboard(b, w, h, D, s, g, sides)
    elif kind == 'jars': jarshelf(b, w, h, D, s, g, sides)
    elif kind == 'chest':
        hc = min(h * .48, g.uniform(.8, 1.0) * s); chest(b, w, hc, D, s, g, sides); panelwall(b, w, h - hc, D, s, g, hc)
    else: panelwall(b, w, h, D, s, g)
