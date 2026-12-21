"""things of the last three rooms, lighter than in the film: key, red curtain, tall clock, candle, ink bottle, open book, umbrella that floats. foot at z 0, in metres"""
import numpy as np; from kit import *; import things; from things import Bag, fine
up = lambda m: m if m['N'][:, 2].mean() > 0 else {**m, 'N': -m['N'], 'F': m['F'][:, ::-1]}
def key(k=1., nu=40, nv=12, mat='brass'):
    """a cast key, lies flat along x, 7.2 cm long at k = 1"""
    def tor(r, c, w, f=1.): n_ = max(10, int(nu * f)); u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n_ + 1), np.linspace(0, 2 * np.pi, nv + 1), indexing='ij'); n = np.stack([np.cos(u) * np.cos(v), np.sin(u) * np.cos(v), np.sin(v)], -1); return make(np.stack([c[0] + r * np.cos(u), c[1] + r * np.sin(u), 0 * u], -1) + n * w, n, quads(n_ + 1, nv + 1), mat, np.stack([u / 6.2832 * 4, v / 6.2832], -1))
    def ball(c, r): u, v = np.meshgrid(np.linspace(0, 2 * np.pi, nv + 1), np.linspace(-1.5708, 1.5708, nv // 2 + 1), indexing='ij'); n = np.stack([np.cos(u) * np.cos(v), np.sin(u) * np.cos(v), np.sin(v)], -1); return make(np.array(c, float) + n * r, n, quads(nv + 1, nv // 2 + 1), mat, np.stack([u / 6.2832, v], -1))
    c1, c2, c3 = np.array([-.00973, .00686, 0]), np.array([-.00973, -.00686, 0]), np.array([-.0152, 0, 0]); q = [tor(.0072, (0, 0), .0015), tor(.0042, c1, .0011, .7), tor(.0042, c2, .0011, .7), tor(.0032, c3, .0011, .6)] + [ball(unit(c[None])[0] * .00765, .00168) for c in (c1, c2)] + [ball((.0092, 0, 0), .00178), ball((c1 * 3.2 + c3 * 4.2) / 7.4, .00145), ball((c2 * 3.2 + c3 * 4.2) / 7.4, .00145)]
    z = np.unique(np.r_[np.linspace(.0074, .0190, nv * 2), np.linspace(.0190, .0370, 5), np.linspace(.0370, .0532, nv * 2)]); g = lambda m, w, a: a * np.exp(-np.abs((z - m) / w) ** 3); r = .0016 + g(.0105, .0013, .0015) + g(.0134, .0005, .0008) + g(.0150, .0005, .0008) + g(.0385, .0006, .0008) + g(.0520, .0007, .0009); e = np.clip((.0533 - z) / .0009, 0, 1); r *= np.sqrt(e * (2 - e)); r[-1] = 1e-6
    q.append(affine(lathe(np.c_[r, z], mat, seg=nv, crease=80), rmat(0, 0, np.pi / 2)))
    for x0, x1, y1 in ((.0398, .0502, -.0046), (.0398, .0428, -.0106), (.0438, .0465, -.0080), (.0475, .0502, -.0106)): q.append(rbox((x0, y1, -.00115), (x1, -.0004, .00115), mat, .00035, 1., 2 if nv > 12 else 1))
    m = join(q); m = affine(m, np.eye(3) * k); m['P'] = m['P'] - [0, 0, m['P'][:, 2].min()]; return m
def curtain(hw=1.98, zr=2.72):
    """drawn apart in the middle and held back with gilt rings, rod along x. -> sheet, rod and rings"""
    sh = []; st = []; nu, nv = 151, 34
    for s in (-1, 1):
        u = np.linspace(0, 1, nu); v = np.unique(np.r_[np.linspace(0, .5, 12), np.linspace(.5, .8, 14), np.linspace(.8, 1, 8)]); U, V = np.meshgrid(u, v, indexing='ij'); wid = .92 * np.interp(V, [0, .30, .58, .66, .80, 1.], [1.02, .82, .40, .36, .44, .52]) / 1.02; ph = 2 * np.pi * 15 * (U + .012 * np.sin(V * 5 + U * 9)); amp = (.018 + .045 * np.minimum(V * 2., 1)) * (.7 + .5 * fbm(np.stack([U * 8, V * 2, U * 0 + s], -1), 2)) * np.interp(V, [0, .55, .64, .74, 1], [1, .8, .38, .7, 1.1])
        X = hw - .03 - U * wid + amp * .35 * np.cos(ph); Z = zr - .02 - V * (zr - .035) + .10 * U * np.sin(np.pi * np.clip(V / .64, 0, 1)) * (V < .64); m = surf(np.stack([s * X, amp * np.sin(ph) + .01 * np.sin(V * 7 + U * 21), Z], -1), 'velvet', (.80, .045, .05, 0), np.stack([U * 2, V * 3], -1), seed=4 + s); sh.append(m); zt = zr - .02 - .64 * (zr - .035); a = np.linspace(0, 2 * np.pi, 25); w = .92 * .36 / 1.02
        st.append(tube([(s * (hw - .03 - w / 2 + (w / 2 + .02) * np.cos(q)), .075 * np.sin(q), zt + .035 * np.cos(q)) for q in a], .012, 'gilt', 8, caps=False)); st.append(turn(lathe([(.0001, 0), (.020, .002), (.024, .012), (.012, .022), (.022, .030), (.030, .060), (.034, .11), (.0001, .112)], 'gilt', 14), (s * (hw - .03 - w), -.02, zt - .16)))
        for k in range(12): xr = s * (hw - .06 - k * .078); st.append(tube([(xr, .028 * np.cos(q), zr + .028 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 13)], .0032, 'brass', 5, caps=False))
    st.append(tube([(-hw, 0, zr + .012), (hw, 0, zr + .012)], .016, 'brass', 12)); return join(*sh), join(*st)
def hand(l, w):
    """a hand of the clock, a thin plate that looks to +x, its axis at the origin"""
    t = np.array([-.18, -.10, 0, .3, .55, .80, .92, 1.]); wd = w * np.array([.9, 1.3, .7, .65, .6, 1.5, .5, .06]); o = np.r_[np.stack([wd, t * l], 1), np.stack([-wd, t * l], 1)[::-1]]; f = affine(extrude(o, 0, .001, 'black'), rmat(0, np.pi / 2)); return f
def clock():
    """2.29 m high, front to +x, no figures on its face. the pendulum hangs at (-.02, 0, 1.52) and is a node of its own -> case, hands, pendulum"""
    b = Bag(); c = (.42, .30, .24); w, d = .22, .15; box = lambda lo, hi, r=.006, **k: b.box(lo, hi, 'doorwood', r, c, 1., 8, seg=1, **k); box((-d - .03, -w - .04, 0), (d + .03, w + .04, .12), .012); box((-d, -w, .12), (d, w, .56)); box((-d - .015, -w - .02, .54), (d + .015, w + .02, .60), .010); box((-d, -.17, .60), (-d + .02, .17, 1.62))
    for s in (-1, 1): box((-d, s * .16 - .016, .60), (d - .01, s * .16 + .016, 1.62)); box((d - .03, s * .195 - .025, 1.70), (d, s * .195 + .025, 2.16), .004)
    box((-d, -.17, 1.60), (d - .01, .17, 1.66)); box((-d - .02, -w - .03, 1.64), (d + .02, w + .03, 1.70), .010); box((-d, -w, 1.70), (d - .03, w, 2.16)); [box((d - .03, -w, z - .02), (d, w, z + .02), .004) for z in (1.72, 2.14)]; box((-d - .03, -w - .04, 2.16), (d + .03, w + .04, 2.22), .012); box((-d + .02, -w + .06, 2.22), (d - .02, w - .06, 2.29), .012)
    f = [lathe([(.165, 0), (.172, .004), (.176, .012), (.176, .030), (.168, .040), (.156, .044), (.150, .040), (.148, .028)], 'doorwood', 48, (.22, .26, .34, 0), crease=50), up(lathe([(.149, .0285), (.0001, .0285)][::-1], 'enamel', 48, (.80, .80, .74, 0), seed=9)), lathe([(.150, .0400), (.1475, .0415), (.1455, .0400), (.1455, .0300)], 'brass', 48, crease=70), turn(lathe([(.0075, 0), (.0075, .004), (.004, .006), (.0001, .0065)], 'brass', 12), (0, 0, .033))]
    for k in range(60): l, e = (.022, .0032) if k % 5 == 0 else (.009, .0009); f.append(turn(boxes([(0, .137 - l / 2, .0290)], [(e, l / 2, .0005)], .0001, 'black'), (0, 0, 0), 2 * np.pi * k / 60))
    f = affine(join(f), rmat(np.pi / 2) @ rmat(0, np.pi / 2), (d - .028, 0, 1.93)); hs = [affine(hand(l, wd), rmat(np.pi / 2) @ rmat(0, 0, a), (d + .012 + e, 0, 1.93)) for l, wd, a, e in ((.128, .0042, .9, .002), (.085, .0058, -1.1, 0))]
    bob = join(tube([(0, 0, 0), (0, 0, -.62)], .0035, 'brass', 6), turn(lathe([(.0001, -.012), (.050, -.010), (.066, -.002), (.068, .002), (.050, .010), (.0001, .012)], 'brass', 32, crease=60), (0, 0, -.66), 0, 0, np.pi / 2)); return join(*b.looks().values(), f), join(*hs), bob
def candle(h=.30, r=.0138):
    """in a brass holder, alight -> holder, wax, flame"""
    ho = lathe([(.0001, .001), (.050, 0), (.0545, .003), (.054, .0055), (.046, .0065), (.030, .009), (.016, .013), (.010, .020), (.0088, .034), (.0105, .046), (.017, .052), (.0225, .055), (.0235, .058), (.0195, .060), (.0152, .060), (.0148, .040)], 'brass', 32, crease=60); g = np.random.default_rng(12); na, nz = 32, 20; a = np.linspace(0, 2 * np.pi, na + 1); z = np.r_[np.linspace(0, h * .7, 6), np.linspace(h * .72, h, nz - 6)]; A, Z = np.meshgrid(a, z, indexing='ij'); R_ = np.full(A.shape, r)
    for _ in range(5): c_, l, wd = g.uniform(0, 6.28), g.uniform(.25, .9) * .07, g.uniform(.12, .24); k = np.abs(np.angle(np.exp(1j * (A - c_)))); u = h - Z; R_ += .0018 * np.exp(-(k / wd) ** 2) * np.clip((l - u) / .01, 0, 1)
    m = surf(np.stack([R_ * np.cos(A), R_ * np.sin(A), Z], -1), 'enamel', (.80, .74, .60, 0), seed=3); m = m if (m['P'] * m['N'])[:, :2].sum(1).mean() > 0 else {**m, 'N': -m['N'], 'F': m['F'][:, ::-1]}; wx = join(m, up(lathe([(.0001, h - .003), (.006, h - .0026), (r * .97, h)], 'enamel', 32, (.86, .76, .56, 0)))); wi = tube([(0, 0, h - .004), (.0004, 0, h + .004), (.0018, 0, h + .009)], .0009, 'black', 6); u = np.linspace(0, 1, 14); fl = lathe(list(zip(np.maximum(.0068 * np.sin(np.pi * u ** .60) ** .85 * (1 - .28 * u), .0001), u * .036)), 'lamp', 16); o = (0, 0, .040); return join(ho, turn(wx, o), turn(wi, o)), turn(fl, (0, 0, .040 + h + .006))
def ink(full=.7):
    """a glass bottle with ink -> glass, ink"""
    gl = lathe([(.0001, .004), (.030, .0015), (.040, 0), (.0445, .004), (.046, .010), (.046, .046), (.043, .055), (.030, .062), (.0215, .066), (.0205, .070), (.0215, .078), (.0250, .080), (.0250, .085), (.0215, .087), (.0180, .087), (.0172, .080), (.0168, .068), (.026, .0590), (.0395, .052), (.0425, .045), (.0425, .012), (.0400, .0075), (.0001, .0075)], 'glass', 32, crease=60, seed=5); t = .0078 + full * .040; return gl, lathe([(.0001, .0078), (.0395, .0078), (.0418, .012), (.0418, t), (.0001, t)], 'black', 32)
def book(w=.135, h=.205, seed=3):
    """an old empty book, open. the leaves rise from the fold and one corner has curled"""
    L = []; n = 20
    for sg in (-1, 1):
        for q in (2, 4):
            X, Y = np.meshgrid(np.linspace(0, 1, n) ** 1.4, np.linspace(-h / 2, h / 2, 10), indexing='ij'); t = q / 4; Z = .0035 + .0125 * t * (1 - .10 * X) + .0075 * t * np.sin(np.pi * np.clip(X * 1.15, 0, 1)) * np.exp(-X * 1.7) * 2.1 - .0100 * t * np.exp(-X * 16)
            if q == 4: Z = Z + .055 * np.clip(X - .82 + (Y / h if sg > 0 else -Y / h) * .9, 0, 1) ** 2
            m = surf(np.stack([sg * X * (w - .0016 * t), Y, Z], -1), 'paper', (1, 1, 1, 0), np.stack([X, Y / h + .5], -1), flip=sg < 0, seed=seed + q); L.append(up(m)); L.append({**up(m), 'P': up(m)['P'] - [0, 0, .0002], 'N': -up(m)['N'], 'F': up(m)['F'][:, ::-1]})
        L.append(boxes([(sg * w / 2, 0, .0018)], [(w / 2 + .004, h / 2 + .004, .0018)], .0012, 'leather', col=(.14, .20, .34), seed=seed)); L.append(boxes([(sg * (w / 2 - .001), 0, .0085)], [(w / 2 - .003, h / 2 - .002, .0050)], .0015, 'pages', seed=seed))
    return join(L)
def boat(c=(.90, .34, .12)):
    """an open umbrella upside down, as it floats: the water stands about 11 cm over its tip -> frame, cloth"""
    return [affine(m, rmat(0, np.pi - .10)) for m in things.umbrella(c)]
