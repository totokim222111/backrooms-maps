"""body.py: me, in a quilted coat, hood up, red mittens. every part starts in 0 and runs along +z, its front is -y"""
import os, numpy as np; from kit import *
F = np.float32; A3 = lambda *a: np.array(a, F); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def cap(p, a, b, ra, rb): a, b = A3(*a), A3(*b); ba = b - a; h = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); q = p - a - h[..., None] * ba; return np.sqrt((q * q).sum(-1)) - (ra + (rb - ra) * h)
def ell(p, c, r): q = p - A3(*c); r = A3(*r); k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(-1)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def mesh(f, lo, hi, h, mt, c=(1, 1, 1)):
    from skimage.measure import marching_cubes; ax = [np.arange(a, b + h, h, dtype=F) for a, b in zip(lo, hi)]; p = np.stack(np.meshgrid(*ax, indexing='ij'), -1); v, i, n, _ = marching_cubes(f(p), 0., spacing=(h,) * 3, gradient_direction='ascent'); v = v + np.array(lo); n = unit(n); a = np.abs(n); U = np.where((a[:, 2] > np.maximum(a[:, 0], a[:, 1]))[:, None], v[:, :2], np.stack([np.where(a[:, 0] > a[:, 1], v[:, 1], v[:, 0]), v[:, 2]], 1)); m = Mesh(); m.raw(v, n, U, i, mt, c); return m
def quilt(z, s, a): return a * np.abs(np.sin(np.pi * z / s)) ** .45
def torso(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; rx = np.interp(z, [-.22, -.05, .15, .33, .43, .50, .56], [.235, .225, .205, .215, .200, .13, .08]).astype(F); ry = np.interp(z, [-.22, -.05, .15, .33, .43, .50, .56], [.185, .175, .150, .155, .130, .10, .075]).astype(F); e = np.sqrt((x / rx) ** 2 + (y / ry) ** 2); d = (e - 1) * np.minimum(rx, ry) * .9; d = d - quilt(z + .01 * np.sin(9 * x), .072, .014) + .006 * np.exp(-(x / .006) ** 2) * (y < 0); return smax(smax(d, z - .54, .03), -.235 - z, .02)
def arm(L, r0, r1): return lambda p: cap(p, (0, 0, 0), (0, 0, L), r0, r1) - quilt(p[..., 2] + .02, .062, .010)
def hood(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; o = ell(p, (0, .020, .135), (.130, .145, .165)); i = ell(p, (0, .006, .130), (.108, .122, .142)); front = ell(p, (0, -.150, .120), (.092, .105, .122)); neck = np.hypot(np.hypot(x / 1.1, y) - .085, (z + .015) * .7) - .040; s = smax(smax(o - .006 * np.abs(np.sin(24 * z)) ** .5, -i, .006), -front, .012); return smin(s, neck, .03)
def fur(m):
    g = np.random.default_rng(2); a = np.linspace(0, 2 * np.pi, 41)[:-1]; R_ = np.stack([.090 * np.cos(a), np.full(40, -.112) + .02 * np.abs(np.cos(a)), .120 + .118 * np.sin(a)], 1)
    P, N, I, k, C = [], [], [], 0, []
    for _ in range(3800): t = g.uniform(0, 40); i = int(t); b = R_[i] * (1 - t + i) + R_[(i + 1) % 40] * (t - i); r = unit(b - np.array([0, -.10, .12])); v = unit(r * .8 + g.normal(0, .45, 3) + np.array([0, -.35, 0])) * g.uniform(.022, .042); e = unit(np.cross(v, g.normal(size=3))) * .0016; b = b + g.normal(0, .005, 3); P += [b - e, b + e, b + v]; N += [unit(r + .4 * unit(v))] * 3; I += [(k, k + 1, k + 2), (k, k + 2, k + 1)]; C += [np.ones(3) * g.uniform(.6, 1.5)] * 3; k += 3
    m.raw(P, N, 0, I, 'fur', np.array(C)); m.tube(R_, .010, 'fur', 8, closed=True)
def face(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = ell(p, (0, .010, .125), (.078, .098, .118)); d = smin(d, ell(p, (0, -.060, .070), (.050, .050, .050)), .03); d = smin(d, cap(p, (0, -.088, .138), (0, -.108, .108), .008, .013), .014)
    for s in (-1, 1): d = smax(d, -ell(p, (s * .032, -.100, .143), (.020, .016, .012)), .010); d = smin(d, ell(p, (s * .044, -.062, .108), (.026, .026, .022)), .02)
    d = smin(d, ell(p, (0, -.090, .164), (.056, .014, .008)), .014); d = smin(d, ell(p, (0, -.092, .080), (.022, .012, .006)), .008); return smin(d, cap(p, (0, .015, -.05), (0, .012, .06), .055, .055), .02)
def scarf(p): x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = 9. * np.ones(x.shape, F); 
def mitten(p): d = ell(p, (0, 0, .085), (.046, .026, .082)); d = smin(d, ell(p, (.050, -.008, .062), (.017, .018, .040)), .012); c = cap(p, (0, 0, -.03), (0, 0, .015), .036, .038) - .004 * np.abs(np.sin(8 * np.arctan2(p[..., 1], p[..., 0]))); return smin(d, c, .012)
def boot(p): d = cap(p, (0, .0, 0), (0, 0, .07), .058, .055); return smin(smin(d, cap(p, (0, -.02, .085), (0, -.15, .10), .050, .042), .03), 9 + 0 * d, .01)
def build():
    P = {}; h = .0042; P['torso'] = mesh(torso, (-.27, -.22, -.26), (.27, .22, .58), .006, 'coat'); P['uarm'] = mesh(arm(.28, .075, .062), (-.1, -.1, -.1), (.1, .1, .37), .005, 'coat'); P['farm'] = mesh(arm(.24, .062, .050), (-.09, -.09, -.09), (.09, .09, .32), .005, 'coat')
    H = mesh(hood, (-.16, -.16, -.09), (.16, .20, .33), .0045, 'coat'); fur(H); Q = mesh(face, (-.10, -.13, -.11), (.10, .13, .26), .0035, 'face'); a = np.linspace(0, 2 * np.pi, 25)[:-1]
    for k, (z, r, w) in enumerate(((-.005, .088, .030), (.028, .082, .026))): H.tube(np.stack([r * np.cos(a), r * 1.05 * np.sin(a) - .012, z - .015 * np.sin(a + .4 * k)], 1), w, 'mitten', 12, closed=True)
    for s in (-1, 1): t = np.linspace(0, np.pi, 9); b = np.linspace(0, 2 * np.pi, 13); A, T_ = np.meshgrid(b, t); D = np.stack([np.sin(T_) * np.cos(A), np.sin(T_) * np.sin(A), np.cos(T_)], -1).reshape(-1, 3); q = (np.arange(8)[:, None] * 13 + np.arange(12)).ravel(); I = np.concatenate([np.stack([q, q + 13, q + 14], 1), np.stack([q, q + 14, q + 1], 1)]); Q.raw(np.array([s * .032, -.0865, .143]) + D * .0118, D, 0, I, 'gloss', (.85, .82, .78)); Q.raw(np.array([s * .032, -.0935, .1435]) + D * .0062, D, 0, I, 'gloss', (.02, .015, .01))
    P['head'] = H; P['face'] = Q; P['mitR'] = mesh(mitten, (-.07, -.05, -.08), (.09, .05, .19), .0032, 'mitten'); q = Mesh(); q.add(P['mitR'], mat(np.diag([-1., 1, 1]))); P['mitL'] = q
    P['thigh'] = mesh(lambda p: cap(p, (0, 0, 0), (0, 0, .42), .088, .066) - .003 * np.sin(40 * p[..., 2] + 6 * p[..., 0] / .08), (-.11, -.11, -.11), (.11, .11, .51), .006, 'jeans'); P['shin'] = mesh(lambda p: cap(p, (0, 0, 0), (0, 0, .40), .064, .050) - .003 * np.sin(46 * p[..., 2] + 4 * p[..., 0] / .08), (-.09, -.09, -.09), (.09, .09, .47), .006, 'jeans'); P['boot'] = mesh(boot, (-.08, -.22, -.08), (.08, .08, .17), .005, 'dark', (4, 2.4, 1.4)); return P
def load(S):
    f = 'data/body.npz'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime('body.py'): z = np.load(f, allow_pickle=True); [S.add('b_' + n, z[n].item()) for n in z.files]; return
    P = {k: m.done() for k, m in build().items()}; np.savez(f, **P); [S.add('b_' + n, d) for n, d in P.items()]
def aim(p, d, front):
    """matrix that puts +z along d and -y towards front"""
    z = unit(np.asarray(d, float)); y = -np.asarray(front, float); y = y - z * (y @ z); y = unit(y); return mat(np.stack([np.cross(y, z), y, z], 1), p)
def elbow(S, H, L1, L2, hint): d = H - S; L = min(np.linalg.norm(d), (L1 + L2) * .999); d = unit(d); a = (L1 ** 2 - L2 ** 2 + L * L) / (2 * L); h = np.sqrt(max(L1 ** 2 - a * a, 0)); n = np.asarray(hint, float); n = unit(n - d * (n @ d)); return S + d * a + n * h, S + d * L
def kneel(lean, pitch, yaw=0., x=-.032, reach=1.):
    """kneeling at the south side of the round stand, looking north. lean 0 upright .. 75 bent, pitch of the face: -88 down, 80 up"""
    a, p, w = np.radians(lean), np.radians(pitch), np.radians(yaw); hip = v3(x, -3.215, .49); t = v3(0, np.sin(a), np.cos(a)); f0 = v3(0, np.cos(a), -np.sin(a)); O = []; neck = hip + t * .505; f = v3(np.sin(w) * np.cos(p), np.cos(w) * np.cos(p), np.sin(p)); u = v3(-np.sin(w) * np.sin(p), -np.cos(w) * np.sin(p), np.cos(p)); O.append(('b_torso', aim(hip, t, f0))); O += [('b_head', aim(neck + t * .02, u, f)), ('b_face', aim(neck + t * .02, u, f))]
    for s, n in ((-1, 'L'), (1, 'R')):
        sh = hip + t * .425 + X * s * .185; hd = v3(x + s * .235, -2.925, .548); hd = hd * reach + (sh + v3(s * .10, .10, -.42)) * (1 - reach); el, wr = elbow(sh, hd, .27, .235, v3(s * 1.0, -.55, -.15)); O += [('b_uarm', aim(sh, el - sh, f0)), ('b_farm', aim(el, wr - el, f0)), ('b_mit' + ('L' if n == 'R' else 'R'), aim(wr, v3(-s * .25, .95, -.10), -Z) if reach > .5 else aim(wr, wr - el, f0))]
        h = hip + X * s * .085; k = v3(x + s * .115, -3.20, .068); O += [('b_thigh', aim(h, k - h, Y)), ('b_shin', aim(k, v3(s * .02, -1, .02), -Z)), ('b_boot', aim(k + v3(s * .02, -.40, .012), v3(0, -1, .05), -Z))]
    return O
def lying(p=(0, -3.5), breath=0., turn=0.):
    """on the back, head to the north, feet to the stand"""
    x, y = p; O = [('b_torso', aim((x, y - .62, .155), v3(0, 1, .02 + breath), Z)), ('b_head', aim((x, y - .115, .135), v3(.0, 1, .10), Z)), ('b_face', aim((x, y - .115, .135), v3(.0, 1, .10), Z))]
    for s in (-1, 1): sh = v3(x + s * .18, y - .20, .13); el = sh + v3(s * .21, -.16, -.05); wr = el + v3(s * .13, -.19, -.015); O += [('b_uarm', aim(sh, el - sh, Z)), ('b_farm', aim(el, wr - el, Z)), ('b_mit' + ('L' if s > 0 else 'R'), aim(wr, wr - el, -Z))]; h = v3(x + s * .085, y - .62, .12); k = h + v3(s * .05, -.42, .02); O += [('b_thigh', aim(h, k - h, Z)), ('b_shin', aim(k, v3(s * .06, -1, -.05), Z)), ('b_boot', aim(k + v3(s * .024, -.40, -.02), v3(s * .1, -1, 0), Z + X * s * .5))]
    return O
def mittens(k=1.):
    """only the two hands on the rim, what I see of myself"""
    return [o for o in kneel(20, 0, reach=1.) if 'mit' in o[0]]
