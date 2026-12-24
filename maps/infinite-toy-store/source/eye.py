"""eye.py: one human eye at its real size (metres), looking along -z, up = +y. eyeball centre in the origin"""
import numpy as np; from kit import *
R = .012; W = 1.12                                                               # half width of the opening, in radii
def ball():
    """globe with the bulge of the cornea"""
    n, k = 96, 120; r = np.r_[np.linspace(0, .70, 80), np.sin(np.linspace(np.arcsin(.70), np.pi / 2, 40))[1:]]; zg = np.sqrt(np.maximum(1 - r * r, 0)); zc = .475 + np.sqrt(np.maximum(.645 ** 2 - r * r, 0)); d = zc - zg; b = np.where(r < .645, .5 * (d + np.sqrt(d * d + .0012)), 0); z = zg + b * np.clip((.645 - r) / .06, 0, 1); a = np.linspace(0, 2 * np.pi, n + 1); A, I_ = np.meshgrid(a, np.arange(len(r))); P = np.stack([r[I_] * np.cos(A), r[I_] * np.sin(A), -z[I_]], -1); dz = np.gradient(z, r, edge_order=1); dz = np.clip(dz, -40, 0); N = unit(np.stack([-dz[I_] * np.cos(A), -dz[I_] * np.sin(A), -np.ones_like(A)], -1)); N[0] = (0, 0, -1)
    q = (np.arange(len(r) - 1)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([q, q + n + 2, q + 1], 1), np.stack([q, q + n + 1, q + n + 2], 1)]); m = Mesh(); m.raw(P.reshape(-1, 3) * R, N.reshape(-1, 3), P.reshape(-1, 3)[:, :2] * R, I, 'eye'); return m
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); smax = lambda a, b, k: np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
def margins(x, o):
    """upper and lower edge of the lids at x, o = 0 shut .. 1 open"""
    e = np.sqrt(np.clip(1 - (x / W) ** 2, 0, 1)); sk = x / W; u = (.74 * e ** 1.15 + .10 * sk * e) * o + (-.33 * e ** 1.1) * (1 - o) + .06 * sk; l = -.52 * e ** 1.3 * (.62 + .38 * o) + .06 * sk; return np.maximum(u, l + .001 * e), l
def high(x, y, o):
    """how far the skin stands out (radii)"""
    r2 = x * x * .92 + y * y; gl = np.sqrt(np.maximum(1.10 ** 2 - r2, 0.)) + .085 * np.exp(-((x * x + y * y) / .55 ** 2) ** 1.5); f = .46 + .50 * np.exp(-((y - 2.35) / .75) ** 2) * (1 - .25 * np.exp(-((x + 1.9) / .8) ** 2)) + 1.0 * np.exp(-((x + 3.1) / .85) ** 2) * sm(3.4, .5, np.abs(y + .6)) + .22 * np.exp(-((y + 2.4) / 1.0) ** 2) - .10 * (np.maximum(np.abs(x) - 2.2, 0)) ** 1.6 * (x > 0) - .06 * np.maximum(np.abs(y) - 3, 0) ** 1.5; f = np.maximum(f, -.6); h = smax(gl, f, .34)
    c = margins(x, 1.)[0] + .27 + .05 * o; h = h - .085 * o * np.exp(-((y - c) / .055) ** 2) * sm(1.75, 1.0, np.abs(x)) + .045 * o * np.exp(-((y - c - .16) / .13) ** 2) * sm(1.8, 1.1, np.abs(x)); lo = margins(x, 1.)[1]
    for k, a in ((.17, .020), (.33, .022), (.52, .014)): h = h - a * np.exp(-((y - lo + k + .10 * x * x * .2) / .030) ** 2) * sm(1.6, .8, np.abs(x - .1))
    h = h - .010 * np.sin(17 * y + 5 * np.sin(2.1 * x) + 3 * x) * sm(1.3, 2.4, np.hypot(x, y)) * .6; return h
def lids(o, seed=1):
    m = Mesh(); xs = np.r_[-5.8, -5.0, -4.3, np.linspace(-3.7, -1.5, 34), np.linspace(-1.45, 1.45, 150), np.linspace(1.5, 3.7, 34), 4.3, 5.0, 5.8]; nx = len(xs)
    for s in (1, -1):
        t = np.r_[0, np.cumsum(np.geomspace(.012, .55, 64))]; t = t / t[-1]; top = 5.4 if s > 0 else -5.0; mu, ml = margins(xs, o); e = mu if s > 0 else ml; X_ = np.broadcast_to(xs, (len(t), nx)); Y_ = e + (top - e) * t[:, None]; H = high(X_, Y_, o); near = np.exp(-np.abs(Y_ - e) / .10) * (np.abs(xs) < W * 1.02)
        out = np.stack([X_, Y_, -H - .0 * near], -1); rows = [out[::-1]]; eg = np.clip(1 - (np.abs(xs) / (W * 1.0)) ** 6, 0, 1)                      # from far to the edge, then the rim going in to the globe
        gz = np.sqrt(np.maximum(1.0 - xs ** 2 * .92 - e ** 2, .0)); h0 = high(xs, e, o); Rm = []
        for q, (dy, f) in enumerate(((-.022, .06), (-.040, .30), (-.034, .62), (-.004, .92), (.05, 1.06))): z = h0 * (1 - f) + gz * f; Rm.append(np.stack([xs, e + s * dy * eg * (1 if o > .06 else .3), -np.where(eg > 0, z, h0)], -1))
        P = np.concatenate([rows[0], np.array(Rm)]); nr = len(P); du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = unit(np.cross(du, dv)); N = np.where((N[..., 2:] > 0) & (np.arange(nr)[:, None, None] < len(t)), -N, N)
        if s < 0: N[len(t):] = np.where(N[len(t):, :, 1:2] < 0, -N[len(t):], N[len(t):])
        else: N[len(t):] = np.where(N[len(t):, :, 1:2] > 0, -N[len(t):], N[len(t):])
        red = np.zeros((nr, nx)); red[:len(t)] = (np.exp(-np.abs(Y_ - e) / .05) * sm(1.5, 1.1, np.abs(xs)))[::-1]; red[len(t):] = eg; dk = np.zeros((nr, nx)); dk[:len(t)] = (np.exp(-((Y_ - e) / .55) ** 2) * sm(2.4, .9, np.abs(xs)) * .35)[::-1]; C = np.ones((nr, nx, 3)) * (1 - dk[..., None] * [.30, .42, .36]) * (1 - red[..., None] * [.02, .30, .26]); k = (np.arange(nr - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + nx + 1], 1), np.stack([k, k + nx + 1, k + nx], 1)]); rim = np.repeat(np.arange(nr - 1) >= len(t), nx - 1); rim = np.r_[rim, rim]; U = P[..., :2] * R + [0, 0]; U[len(t):, :, 1] += (np.arange(nr - len(t))[:, None]) * .0004
        m.raw(P.reshape(-1, 3) * R, N.reshape(-1, 3), U.reshape(-1, 2), I[~rim], 'skin', C.reshape(-1, 3)); m.raw(P.reshape(-1, 3) * R, N.reshape(-1, 3), U.reshape(-1, 2), I[rim], 'lid', C.reshape(-1, 3))
    g = np.random.default_rng(seed); x0 = -W * .80                                                                                                 # lashes
    for s, n, L, z0 in ((1, 150, .80, .10), (-1, 80, .40, .12)):
        for i in range(n):
            x = x0 + (W * .96 - x0) * (i + g.uniform(0, 1)) / n; mu, ml = margins(np.array(x), o); y = float(mu if s > 0 else ml); h = float(high(np.array(x), np.array(y), o)); l = L * g.uniform(.62, 1.08) * (.72 + .40 * (x + W) / (2 * W)) * (1 if s > 0 else .9); f = x / W * .55 + g.normal(0, .10) + .05; b = np.array([x, y - s * .012, -h * g.uniform(.955, .995)]); tt = np.linspace(0, 1, 9); bend = .95 * (o * .9 + .1) if s > 0 else 1.0
            fw = l * (tt * .92 - .30 * tt ** 2 * bend); up = s * l * ((-.16 + .10 * (1 - o)) * tt + (.95 if s > 0 else .75) * bend * tt ** 2) if o > .15 or s < 0 else s * l * (-.55 * tt + .25 * tt ** 2); P = b + np.stack([f * l * tt ** 1.3, up, -fw], 1); m.tube(P * R, np.interp(tt, [0, .15, .6, 1], [.0085, .0105, .0075, .0012]) * R * (1 if s > 0 else .75), 'hair', 5, caps=False)
    m.panel((-1.5 * R, .95 * R, -.40 * R), X * 3 * R, -Y * 1.9 * R, 'wet', (.95, .85, .80))                                                       # the pink behind the corners
    for i in range(420):                                                                                                                       # brow
        u = g.uniform(-1, 1); x = .1 + 2.5 * u; y = 2.25 + .28 * (1 - (u - .25) ** 2 * 1.3) + g.normal(0, .12) * (1.1 - .6 * abs(u)); h = float(high(np.array(x), np.array(y), o)); l = g.uniform(.45, .8); a = np.radians(20 - 48 * u + g.normal(0, 11)); d = np.array([np.cos(a), np.sin(a), 0]) * (1 if u > -9 else -1); tt = np.linspace(0, 1, 6); P = np.array([x, y, -h + .01]) + d * l * tt[:, None] + np.stack([0 * tt, -.12 * l * tt ** 2, -.16 * np.sin(tt * 2.6)], 1); m.tube(P * R, np.interp(tt, [0, .5, 1], [.0075, .0065, .001]) * R, 'hair', 4, caps=False)
    x = np.linspace(-W * .93, W * .95, 60); ml = margins(x, o)[1]; m.tube(np.stack([x, ml + .012, -np.sqrt(np.maximum(1.012 - x ** 2 * .92 - ml ** 2, .02))], 1) * R, .012 * R, 'wet', 8, caps=False)
    if o > .1: c = np.array([-W * .97, -.055, -.36]); t = np.linspace(0, np.pi, 12); a = np.linspace(0, 2 * np.pi, 19); A, T_ = np.meshgrid(a, t); D = np.stack([np.sin(T_) * np.cos(A), np.sin(T_) * np.sin(A), np.cos(T_)], -1).reshape(-1, 3); q = (np.arange(11)[:, None] * 19 + np.arange(18)).ravel(); m.raw((c + D * [.15, .085 * min(1, o * 1.3), .16]) * R, unit(D / [.15, .085, .16]), D[:, :2] * R, np.concatenate([np.stack([q, q + 19, q + 20], 1), np.stack([q, q + 20, q + 1], 1)]), 'wet')
    return m
NL = 15
def load(S): S.add('eyeball', ball()); [S.add(f'lids{i}', lids(i / (NL - 1))) for i in range(NL)]
def things(c, o, gaze=(0, 0), roll=0.):
    """c: eyeball centre in the store, eye looks down (-z), forehead towards +y; gaze: degrees right, up"""
    L = mat(rot(roll)[:3, :3], c); G = L @ rot(gaze[0], 'y') @ rot(-gaze[1], 'x'); o = float(np.clip(o, 0, 1)); return [('eyeball', G, 0, 1., (1, 1, 1), 1), (f'lids{int(round(o * (NL - 1)))}', L, 0, 1., (1, 1, 1), 2)]
