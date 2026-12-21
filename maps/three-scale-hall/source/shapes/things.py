"""single things, built about their own foot, z up, in metres. s is the size, 1 = as in your kitchen"""
import numpy as np; from kit import *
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
def book(w, h, t, c, seed):
    """closed, lying on its side: spine to -x"""
    b = Bag(); b.box((-w / 2, -h / 2, -t / 2), (w / 2, h / 2, -t / 2 + .003), 'leather', .0012, c, 1., seed, seg=2, step=.05) if False else None
    c = np.array(c); L = []
    for z0, z1 in ((-t / 2, -t / 2 + .0032), (t / 2 - .0032, t / 2)): L.append(boxes([(0, 0, (z0 + z1) / 2)], [(w / 2, h / 2, (z1 - z0) / 2)], .0012, 'leather', col=c, seed=seed, seg=2, step=.05))
    L.append(boxes([(.002, 0, 0)], [(w / 2 - .005, h / 2 - .004, t / 2 - .003)], .001, 'pages', seed=seed, step=.05)); th = np.linspace(np.pi / 2, 3 * np.pi / 2, 9); y = np.linspace(-h / 2, h / 2, 9); P = np.stack([np.stack([-w / 2 + .002 + .006 * np.cos(a) * np.ones(9), y, t / 2 * np.sin(a) * np.ones(9)], -1) for a in th]); m = surf(P, 'leather', (*c, .3), seed=seed); m['N'] = m['N'] * np.sign((m['N'][:, :1] * -1).mean()); L.append(m)
    for yy in (-.36, -.16, .10, .34): L.append(tube([(-w / 2 + .002 + .0066 * np.cos(a), yy * h, t / 2 * 1.03 * np.sin(a)) for a in th], .0016, 'leather', 6, (*(c * .9), .5), seed=seed))
    return join(L)
def chair(col=(.62, .40, .20), mat='doorwood', legs=4):
    """a plain wooden chair about its own foot, back to +y"""
    q = Bag(); w, d, h = .40, .40, .45; col = np.array(col)
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        if i < legs - 2 or i >= 2: q.box((x * (w / 2 - .02) - .016, y * (d / 2 - .02) - .016, 0), (x * (w / 2 - .02) + .016, y * (d / 2 - .02) + .016, h if y < 0 else .88), mat, .005, col, 1., 5 + i, seg=2)
    q.box((-w / 2, -d / 2, h), (w / 2, d / 2 - .02, h + .022), mat, .008, col * 1.1, 1., 11, seg=3)
    for y in (-d / 2 + .02, d / 2 - .02): q.box((-w / 2 + .03, y - .010, h - .07), (w / 2 - .03, y + .010, h), mat, .003, col, 1., 12)
    for x in (-w / 2 + .02, w / 2 - .02): q.box((x - .010, -d / 2 + .03, h - .07), (x + .010, d / 2 - .03, h), mat, .003, col, 1., 13); q.box((x - .009, -d / 2 + .03, .17), (x + .009, d / 2 - .03, .19), mat, .004, col, 1., 15)
    for z in (.62, .74, .84): q.box((-w / 2 + .02, d / 2 - .03, z - .03), (w / 2 - .02, d / 2 - .012, z + .03), mat, .006, col * 1.05, 1., 14, seg=2)
    return q.looks()['std']
def tablecloth(r, h, drop, seed=5, c=(.88, .90, .84)):
    """a round table under a white cloth, floor at z 0. -> std"""
    na = 168; a = np.linspace(0, 2 * np.pi, na + 1); g = np.random.default_rng(seed); s = np.r_[np.linspace(0, r - .02, 7), r - .02 + np.linspace(.004, drop + .02, 11)]; f = 13; ph = f * a + .9 * np.sin(2 * a + 1.) + .5 * np.sin(3 * a); W = np.stack([np.cos(a), np.sin(a), 0 * a], 1); rows = []
    for q in s: e = max(0., q - (r - .015)); k = min(1., e / max(drop, 1e-6)); fold = np.sin(ph) * .055 * k ** .8 + .018 * k * np.sin(2.3 * ph + 1); rr = min(q, r) + .012 * (1 - np.exp(-e * 60)) + .055 * k + fold; zz = h + .004 - (0 if e == 0 else e * (1 - .02 * k)) - .010 * (1 - np.exp(-e * 90)) * (e > 0) + .018 * k ** 2 * np.sin(2 * a + .4); rows.append(np.stack([rr * W[:, 0], rr * W[:, 1], np.broadcast_to(zz, a.shape) + .0012 * fbm(np.stack([rr * W[:, 0] * 9, rr * W[:, 1] * 9, 0 * a + 2.], -1), 3)], -1))
    m = surf(np.stack(rows), 'cloth', (*c, 0), None, seed=seed); m = m if m['N'][:300, 2].mean() > 0 else {**m, 'N': -m['N'], 'F': m['F'][:, ::-1]}; leg = lathe([(.0001, 0), (.24, 0), (.24, .03), (.06, .06), (.04, .12), (.035, h - .06), (.12, h - .02), (.12, h - .004), (.0001, h - .004)], 'paint', 24, (.30, .36, .32, 0)); top = lathe([(.0001, h - .030), (r - .026, h - .030), (r - .020, h - .026), (r - .018, h - .008), (r - .022, h - .003), (.0001, h - .003)], 'wood', 48, (.5, .5, .5, 0), crease=50, seed=seed); return join(leg, top), m
def umbrella(c=(.80, .52, .10), seed=8):
    """open, upright, its tip at z 0, the handle below. -> std, sheet"""
    g = np.random.default_rng(seed); n = 8; R0 = .54; A = 1.12; nu, nv = 9, n * 6; u = np.linspace(.03, 1, nu); a = np.linspace(0, 2 * np.pi, nv + 1); U_, AA = np.meshgrid(u, a, indexing='ij'); w = (1 - np.cos(AA * n)) / 2                                                       # 0 on a rib, 1 between two
    def dome(U_, w): return R0 * np.sin(U_ * A) / np.sin(A) * (1 - .055 * w * U_ - .035 * w * U_ ** 8), -.30 * (1 - np.cos(U_ * A)) / (1 - np.cos(A)) + .012 * w * U_ * (1 - U_) * 2
    r, z = dome(U_, w); P = np.stack([r * np.cos(AA), r * np.sin(AA), z], -1); sh = [surf(P, 'cloth', (*c, 0), np.stack([AA / (2 * np.pi), U_], -1), seed=seed)]; std = []
    if sh[0]['N'][:, 2].mean() < 0: sh[0]['N'] *= -1; sh[0]['F'] = sh[0]['F'][:, ::-1]
    for k in range(n):
        b = 2 * np.pi * k / n; q = np.linspace(.02, 1.02, 8); r_, z_ = dome(q, 0 * q); d = np.array([np.cos(b), np.sin(b), 0]); std.append(tube(np.stack([d * x + [0, 0, y - .004] for x, y in zip(r_, z_)]), .0016, 'iron', 5, (.9, .9, .9, 0))); i = 4; e = d * r_[i] + [0, 0, z_[i] - .005]; std.append(tube([e, d * .010 + [0, 0, -.33]], .0014, 'iron', 5, (.9, .9, .9, 0))); x = d * r_[-1] + [0, 0, z_[-1] - .004]; std.append(turn(lathe([(.0001, -.0035), (.0035, 0), (.0001, .0035)], 'brass', 6), x))
    std += [tube([(0, 0, .055), (0, 0, -.74)], .0050, 'iron', 8, (.7, .7, .7, 0)), lathe([(.0001, .062), (.003, .058), (.0045, .03), (.007, .008), (.012, .002), (.012, -.012), (.0001, -.012)], 'brass', 12), lathe([(.0001, -.345), (.010, -.345), (.012, -.335), (.012, -.322), (.0075, -.315), (.0075, -.27), (.0001, -.27)], 'black', 10)]
    hk = np.array([(0, 0, -.70), (0, 0, -.80)] + [(.032 - .032 * np.cos(q), 0, -.80 - .036 * np.sin(q)) for q in np.linspace(.2, np.pi, 8)] + [(.064, 0, -.775)]); std.append(tube(hk, np.r_[.0085, np.full(len(hk) - 2, .0095), .008], 'doorwood', 10, (.62, .36, .20, 0), seed=seed)); std.append(lathe([(.0001, -.712), (.0105, -.712), (.0110, -.704), (.0105, -.692), (.0001, -.690)], 'brass', 12))
    return join(std), join(sh)
def suitcase(seed=11):
    """an old leather case that has come open while it fell. origin: the hinge -> std"""
    b = Bag(); W, D, H = .52, .34, .085; c = np.array([.36, .17, .09]); t = .006
    for k, a in enumerate((0., 2.05)):
        A = rmat(0, a) if k else np.eye(3); s = 1 if not k else -1; b.frame((0, 0, 0), A)
        def bx(lo, hi, m, r, col, **q): lo, hi = np.array(lo, float), np.array(hi, float); (lo.__setitem__(2, -hi[2]), hi.__setitem__(2, -lo[2])) if False else None; b.box(np.minimum(lo, hi), np.maximum(lo, hi), m, r, col, 1., seed + k, **q)
        z0, z1 = (-H, 0) if not k else (0, H); zb = -H if not k else H
        bx((-W / 2, 0, min(zb, zb + s * t)), (W / 2, D, max(zb, zb + s * t)), 'leather', .004, c, seg=1)
        for x in (-W / 2, W / 2 - t): bx((x, 0, z0), (x + t, D, z1), 'leather', .003, c * .95, seg=1)
        for y in (0, D - t): bx((-W / 2, y, z0), (W / 2, y + t, z1), 'leather', .003, c * 1.05, seg=1)
        bx((-W / 2 + t, t, min(zb + s * t, zb + s * (t + .0015))), (W / 2 - t, D - t, max(zb + s * t, zb + s * (t + .0015))), 'cloth', .0005, (.66, .60, .44))
        for x in (-W / 2, W / 2):
            for y in (0, D): bx((x - .012 if x < 0 else x - .022, y - .002 if y == 0 else y - .022, min(zb - s * .002, zb + s * .024)), (x + .022 if x < 0 else x + .012 - .010, y + .022 if y == 0 else y + .002, max(zb - s * .002, zb + s * .024)), 'brass', .003, (.8, .8, .8), seg=1)
        for x in (-.15, .15): bx((x - .014, D - t - .002, z0), (x + .014, D + .003, z1), 'leather', .002, c * .7, seg=1); bx((x - .017, D + .001, z1 - .03 if not k else z0), (x + .017, D + .006, z1 if not k else z0 + .02), 'brass', .002, (.9, .9, .9), seg=1)
    b.frame((0, 0, 0), np.eye(3)); hd = bend([(-.06, D + .002, -.03), (-.055, D + .032, -.036), (.055, D + .032, -.036), (.06, D + .002, -.03)], 4, .02); b.add('std', tube(hd, .0075, 'leather', 8, (*(c * .8), .3))); b.box((-W / 2 + .02, .02, -H + .009), (.05, D - .05, -.028), 'cloth', .012, (.52, .56, .50), 1., 3, seg=1); b.box((.075, .03, -H + .009), (W / 2 - .02, D - .10, -.040), 'cloth', .012, (.70, .66, .56), 1., 5, seg=1); return b.looks()['std']
