"""python people.py      photographs -> bodies: web/pack/people.{bin,json}, tex/{fig,hand,leg}_{real,paint}.png
A picture of a thing seen from where the film sees it is blown up from its outline into a closed skin: fingers become round, the coat stays flat. The walker gets a front, a back and bones."""
import json, pathlib, numpy as np, cv2
from scipy import sparse
from scipy.sparse.linalg import factorized
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, distance_transform_edt as edt
ROOT = pathlib.Path(__file__).resolve().parent; A, T, P = ROOT / 'art', ROOT / 'tex', ROOT / 'web/pack'; V = lambda *a: np.array(a, float); out, man, off = [], {}, 0
def put(a):
    global off
    b = np.ascontiguousarray(a).tobytes(); b += b'\0' * (-len(b) % 4); o = off; out.append(b); off += len(b); return [o, int(np.asarray(a).size)]
def cut(n): return cv2.imread(str(A / f'{n}_cut.png'), -1).astype(np.float32) / 255
def bleed(a):
    """colour runs out over the edge, so that a filtered texture never shows the studio"""
    m = cv2.erode((a[..., 3] > .97).astype(np.uint8), np.ones((5, 5))) > 0; i = edt(~m, return_distances=False, return_indices=True); return a[..., :3][i[0], i[1]]
def puff(mask, q=4):
    """height of a skin blown up over the mask, in pixels: a tube where it is narrow"""
    s = cv2.resize(mask.astype(np.float32), None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA) > .5; s = np.pad(s, 1); I = -np.ones(s.shape, int); n = s.sum(); I[s] = np.arange(n); y, x = np.nonzero(s); R, C = [np.arange(n)], [np.arange(n)]; D = [np.full(n, 4.)]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): j = I[y + dy, x + dx]; k = j >= 0; R.append(np.flatnonzero(k)); C.append(j[k]); D.append(np.full(k.sum(), -1.))
    u = factorized(sparse.csc_matrix((np.concatenate(D), (np.concatenate(R), np.concatenate(C))), shape=(n, n)))(np.full(n, 2.6)); h = np.zeros(s.shape); h[s] = u; h = cv2.resize(h[1:-1, 1:-1].astype(np.float32), mask.shape[::-1], interpolation=cv2.INTER_CUBIC); return np.sqrt(np.maximum(h, 0)) * q
def skin(mask, step):
    """flat triangles over the mask, their border lying exactly on the outline"""
    m = gf(mask.astype(float), 1.6); sd = np.where(m > .5, edt(m > .5) - .5, -(edt(m <= .5) - .5)); sd = gf(sd, 1.2); h, w = mask.shape; ys, xs = np.arange(0, h - 1, step), np.arange(0, w - 1, step); Y, X = np.meshgrid(ys, xs, indexing='ij'); p = np.stack([X, Y], -1).astype(float).reshape(-1, 2); gy, gx = np.gradient(sd); S = lambda a, q: mc(a, [q[:, 1], q[:, 0]], order=1, mode='nearest'); d = S(sd, p); e = np.abs(d) < step * .72
    for _ in range(6): dd = S(sd, p[e]); g = np.c_[S(gx, p[e]), S(gy, p[e])]; g /= np.maximum((g ** 2).sum(1, keepdims=True), .2); p[e] -= g * dd[:, None] * .9
    d = S(sd, p); d[e] = 0; a = np.arange(len(p)).reshape(Y.shape); q0, q1, q2, q3 = a[:-1, :-1].ravel(), a[:-1, 1:].ravel(), a[1:, 1:].ravel(), a[1:, :-1].ravel(); F = np.vstack([np.c_[q0, q3, q1], np.c_[q1, q3, q2]]); c = p[F].mean(1); ok = (d[F] >= -1e-6).all(1) & (S(sd, c) > .0); F = F[ok]; ar = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); F = F[np.abs(ar) > .2]; ar = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); F[ar > 0] = F[ar > 0][:, ::-1]
    u, inv = np.unique(F, return_inverse=True); return p[u], inv.reshape(-1, 3), d[u] < .5                                                                       # seen with y up, the triangles turn to the viewer
def normals(X, F, weld): n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N = np.zeros_like(X); [np.add.at(N, weld[F[:, i]], n) for i in range(3)]; N = N[weld]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def cel(a, k=9, warm=(1.04, 1., .92)):
    """what a background painter would make of the photograph: a few flat tones with soft brushed borders"""
    b = (np.clip(a, 0, 1) * 255).astype(np.uint8); b = cv2.pyrMeanShiftFiltering(b, 14, 26); b = cv2.bilateralFilter(b, 9, 40, 9); L = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32); cv2.setRNGSeed(4); _, l, c = cv2.kmeans(L[::7], k, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS); i = ((L[:, None] - c[None]) ** 2).sum(-1).argmin(1); q = cv2.cvtColor(c[i].reshape(b.shape).astype(np.uint8), cv2.COLOR_LAB2BGR); q = cv2.medianBlur(q, 7).astype(np.float32) / 255; q = cv2.GaussianBlur(q, (0, 0), .8) * .85 + b.astype(np.float32) / 255 * .15; s = q.mean(-1, keepdims=True); q = s + (q - s) * 1.25; return np.clip(q * np.array(warm[::-1], np.float32) * 1.08 + .012, 0, 1)
def tex(n, a, **k): cv2.imwrite(str(T / f'{n}_real.png'), (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(str(T / f'{n}_paint.png'), (cel(a, **k) * 255 + .5).astype(np.uint8))
def body(n, X, F, U, weld, B=None, W=None):
    N = normals(X, F, weld); nb = np.zeros((len(X), 4), np.int8); nb[:, :3] = np.round(N * 127); c = np.full((len(X), 4), 255, np.uint8); m = dict(p=put(X.astype('<f4')), n=put(nb), c=put(c), uv=put(U.astype('<f4')), f=put(F.astype('<u4').ravel()), nv=len(X))
    if B is not None: m['b'], m['bw'] = put(B.astype(np.uint8)), put(W.astype(np.uint8))
    man[n] = m; print(n, len(X), 'verts', len(F), 'tris', X.min(0).round(3), X.max(0).round(3))
def two(p, F, h, edge): n = len(p); weld = np.r_[np.arange(n), np.where(edge, np.arange(n), np.arange(n) + n)]; return np.r_[p, p], np.r_[h, -h], np.vstack([F, F[:, ::-1] + n]), weld
soft = lambda h, t: h / (1 + (h / t) ** 3) ** (1 / 3)
ramp = lambda x, *k: np.interp(x, [a for a, _ in k], [b for _, b in k])
# ---------------------------------------------------------------- the hand: wrist at 0, fingers +y, back of the hand +z. the sleeve takes the colour of the coat
a = cut('hand'); c = bleed(a); coat = np.median(cut('fig')[500:900, 430:560, :3], (0, 1)); h, w = a.shape[:2]; xx = np.mgrid[:h, :w][1]; lab = cv2.cvtColor(c, cv2.COLOR_BGR2LAB); k = np.clip((xx - 872) / 8., 0, 1); k = np.where((xx > 840) & (c.max(-1) < .36), 1, k) * (xx > 840); k = gf(k.astype(float), 1.5)[..., None]; g = c.mean(-1, keepdims=True); g0 = np.median(g[300:800, 1000:1400]); c = c * (1 - k) + np.clip(coat * (g / g0) ** .9 * .92, 0, 1) * k; tex('hand', c.astype(np.float32), k=12)
mk = a[..., 3] > .5; mk[:, :44] = False; S = 3826.; H = puff(mk); p, F, e = skin(mk, 5); z = mc(H, [p[:, 1], p[:, 0]], order=1) / S; z = soft(z, ramp(p[:, 0], (300, .0125), (560, .0145), (780, .019), (880, .026), (960, .040), (1486, .050))); z[e] = 0; q, zz, F2, weld = two(p, F, z, e); y = -(q[:, 0] - 775) / S; y = np.where(y < -.06, -.06 + (y + .06) * 1.9, y); X = np.c_[-(q[:, 1] - 500) / S, y, zz - .006 * np.clip(y / .1, 0, 2) ** 2]; F2 = F2[:, ::-1] if np.cross(X[F2[:len(F), 1]] - X[F2[:len(F), 0]], X[F2[:len(F), 2]] - X[F2[:len(F), 0]])[:, 2].mean() < 0 else F2; body('hand', X, F2, np.c_[q[:, 0] / w, 1 - q[:, 1] / h], weld)
# ---------------------------------------------------------------- my right leg seen from my eyes: ankle over 0, toe +y
import subprocess, sys
if not (A / 'leg_cut.png').exists(): subprocess.run([sys.executable, str(A / 'cut.py'), 'leg'], check=True)
a = cut('leg'); tex('leg', bleed(a), k=12); h, w = a.shape[:2]; mk = a[..., 3] > .5; mk[-3:] = False; H = puff(mk); p, F, e = skin(mk, 6); z = mc(H, [p[:, 1], p[:, 0]], order=1); v = p[:, 1]; KV = [100, 350, 560, 690, 900, 1200, 1533]; cy, cz, s = (np.interp(v, KV, q) for q in ([.262, .165, .075, .030, .035, .080, .040], [.022, .050, .086, .125, .300, .680, 1.140], [2450, 2450, 2450, 2450, 2650, 3100, 4000])); cy, cz = cy, cz; gv = np.linspace(100, 1533, 400); dy = np.gradient(gf(np.interp(gv, KV, [.262, .165, .075, .030, .035, .080, .040]), 12), gv); dz = np.gradient(gf(np.interp(gv, KV, [.022, .050, .086, .125, .300, .680, 1.140]), 12), gv); ty, tz = np.interp(v, gv, dy), np.interp(v, gv, dz); l = np.hypot(ty, tz); n = np.c_[np.zeros(len(v)), tz / l, -ty / l]; cx = np.interp(v, [100, 690, 1533], [510, 515, 505]); z = soft(z / s, np.interp(v, KV, [.040, .055, .062, .065, .075, .085, .095])); z[e] = 0
q, zz, F2, weld = two(p, F, z, e); C = np.c_[(p[:, 0] - cx) / s, cy, cz]; X = np.r_[C, C] + np.r_[n, n] * zz[:, None]; X[:, 2] = np.maximum(X[:, 2], .004); fn = np.cross(X[F2[:len(F), 1]] - X[F2[:len(F), 0]], X[F2[:len(F), 2]] - X[F2[:len(F), 0]]); F2 = F2 if (fn * n[F].mean(1)).sum() > 0 else F2[:, ::-1]; body('leg', X, F2, np.c_[q[:, 0] / w, 1 - q[:, 1] / h], weld)
# ---------------------------------------------------------------- the walker, from the front and from behind. looks to +y, feet at z = 0
a, b = cut('fig'), cut('fig_back')[:, ::-1]; h, w = a.shape[:2]; mk = a[..., 3] > .5; sdf = lambda m: np.where(m, edt(m), -edt(~m)); q8 = lambda s: np.clip(s * 2.2 + 128, 0, 255).astype(np.uint8); mb = b[..., 3] > .5
ya, yb = (np.flatnonzero(m.any(1))[[0, -1]] for m in (mk, mb)); xa, xb = (np.median(np.nonzero(m)[1]) for m in (mk, mb)); sc = (yb[1] - yb[0]) / (ya[1] - ya[0]); yy, xx = np.mgrid[:h, :w].astype(np.float32); mx, my = xb + (xx - xa) * sc, yb[0] + (yy - ya[0]) * sc; b1 = cv2.remap(np.dstack([bleed(b), b[..., 3]]).astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = f.calc(q8(sdf(mk)), q8(sdf(b1[..., 3] > .5)), None); fl = np.dstack([gf(fl[..., i], 6) for i in (0, 1)]); b2 = cv2.remap(b1, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b2[..., 3] = np.where(b2[..., 3] > .97, 1, 0); cb = bleed(b2); tex('fig', np.hstack([bleed(a), cb]), k=14, warm=(1.02, 1., .98))
S, CX, Y0 = 835., 500., 1513.; W2 = lambda x, y: V(-(x - CX) / S, 0, (Y0 - y) / S)
J = dict(pelvis=W2(500, 760), spine=W2(500, 640), head=W2(500, 235), uaL=W2(385, 345), faL=W2(250, 550), uaR=W2(625, 345), faR=W2(762, 550), thL=W2(440, 780), shL=W2(415, 1105), ftL=W2(390, 1425), thR=W2(570, 780), shR=W2(595, 1105), ftR=W2(615, 1425)); BN = ['pelvis', 'spine', 'head', 'uaL', 'faL', 'uaR', 'faR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']; PA = dict(spine='pelvis', head='spine', uaL='spine', faL='uaL', uaR='spine', faR='uaR', thL='pelvis', shL='thL', ftL='shL', thR='pelvis', shR='thR', ftR='shR')
px = lambda v: V(CX - v[0] * S, Y0 - v[2] * S); SEG = dict(pelvis=((500, 720), (500, 800), 70), spine=((500, 300), (500, 660), 95), head=((500, 60), (500, 205), 60), uaL=((372, 360), (258, 540), 36), faL=((250, 560), (165, 860), 28), uaR=((638, 360), (755, 540), 36), faR=((762, 560), (850, 860), 28), thL=((430, 900), (418, 1090), 55), shL=((412, 1120), (395, 1400), 42), ftL=((385, 1450), (385, 1490), 40), thR=((580, 900), (592, 1090), 55), shR=((598, 1120), (612, 1400), 42), ftR=((625, 1450), (625, 1490), 40))
Dn = np.stack([(lambda p0, p1, r: (lambda t: np.hypot(xx - p0[0] - t * (p1[0] - p0[0]), yy - p0[1] - t * (p1[1] - p0[1])) - r)(np.clip(((xx - p0[0]) * (p1[0] - p0[0]) + (yy - p0[1]) * (p1[1] - p0[1])) / ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2), 0, 1)))(V(*SEG[k][0]), V(*SEG[k][1]), SEG[k][2]) for k in BN]); lab = Dn.argmin(0); R = cv2.resize(mk.astype(np.float32), None, fx=.5, fy=.5) > .5; w0 = np.stack([(lab[::2, ::2] == i) & R for i in range(len(BN))], -1).astype(np.float32); m1 = R.astype(np.float32)
for _ in range(70): w0 = cv2.GaussianBlur(w0, (3, 3), 1.) / np.maximum(cv2.GaussianBlur(m1, (3, 3), 1.), 1e-4)[..., None] * m1[..., None]
i_ = edt(w0.sum(-1) < .2, return_distances=False, return_indices=True); w0 = w0[i_[0], i_[1]]; skirt = np.clip((1045 - np.mgrid[:h // 2, :w // 2][0] * 2) / 60., 0, 1)[..., None]; leg = [BN.index(k) for k in ('thL', 'thR')]; mv = w0[..., leg] * skirt * .45; w0[..., leg] -= mv; w0[..., 0] += mv.sum(-1)
H = puff(mk); p, F, e = skin(mk, 5); zz = (Y0 - p[:, 1]) / S; z = mc(H, [p[:, 1], p[:, 0]], order=1) / S; z = soft(z, ramp(zz, (0, .05), (.1, .055), (.5, .075), (.62, .12), (1.0, .125), (1.35, .125), (1.5, .07), (1.6, .10), (1.78, .10))); z[e] = 0; q, zh, F2, weld = two(p, F, z, e); X = np.c_[-(q[:, 0] - CX) / S, zh, (Y0 - q[:, 1]) / S]; lo = np.clip((.11 - X[:, 2]) / .08, 0, 1); X[:, 1] += lo * np.where(zh >= 0, .085, .0) + .012 * np.clip((X[:, 2] - 1.45) / .1, 0, 1)
fn = np.cross(X[F2[:len(F), 1]] - X[F2[:len(F), 0]], X[F2[:len(F), 2]] - X[F2[:len(F), 0]]); F2 = F2 if fn[:, 1].sum() > 0 else F2[:, ::-1]; U = np.c_[q[:, 0] / w * .5 + np.r_[np.zeros(len(p)), np.full(len(p), .5)], 1 - q[:, 1] / h]; wt = np.stack([mc(w0[..., i], [p[:, 1] / 2, p[:, 0] / 2], order=1, mode='nearest') for i in range(len(BN))], -1); wt = np.r_[wt, wt]; o = np.argsort(-wt, 1)[:, :4]; ww = np.take_along_axis(wt, o, 1); ww /= ww.sum(1, keepdims=True); wq = np.round(ww * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); body('fig', X, F2, U, weld, o, wq)
# ---- poses: rows of bone matrices. 0..63 a walk, 64 standing, 65..96 the right hand comes up
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def pose(rot, lift=0., sway=0.):
    M = {}
    for k in BN:
        j = J[k]; L = np.eye(4); L[:3, :3] = rot.get(k, np.eye(3)); L[:3, 3] = j - L[:3, :3] @ j
        if k == 'pelvis': L[2, 3] += lift; L[0, 3] += sway
        M[k] = M[PA[k]] @ L if k in PA else L
    return np.stack([M[k][:3] for k in BN])
HANG = .42; rows = []
def arms(sl, sr, bl=.18, br=.18): return dict(uaL=rx(sl) @ ry(HANG), uaR=rx(sr) @ ry(-HANG), faL=rx(bl), faR=rx(br))                                          # L and R are the sides of the front picture: L is his right arm, x > 0
for i in range(64):
    f = 2 * np.pi * i / 64; s, sb = np.sin(f), np.sin(f + np.pi); kn = lambda a: -(.10 + .95 * max(0, np.sin(a + 1.15)) ** 2 * (np.cos(a) > -.35) * 1.); K = lambda a: -(.08 + .92 * np.clip(np.cos(a - .35), 0, 1) ** 1.6)
    rows.append(pose(dict(thL=rx(.40 * s + .06), thR=rx(.40 * sb + .06), shL=rx(K(f) * .95), shR=rx(K(f + np.pi) * .95), ftL=rx(.12 * s), ftR=rx(.12 * sb), spine=rz(.07 * s) @ rx(-.05), pelvis=rz(-.06 * s), head=rx(.10), **arms(-.34 * s, -.34 * sb, .25 + .12 * max(0, -s), .25 + .12 * max(0, s))), lift=-.028 + .018 * np.cos(2 * f), sway=.012 * np.sin(f)))
rows.append(pose(dict(head=rx(.03), **arms(0, 0))))
for i in range(32): k = i / 31; k = k * k * (3 - 2 * k); rows.append(pose(dict(head=rx(.03), **{**arms(0, 0), 'uaL': rx(1.05 * k) @ ry(HANG * (1 - .4 * k)), 'faL': rx(.18 + 1.35 * k)})))
R_ = np.stack(rows).astype('<f4'); man['fig']['bones'] = put(R_); man['fig']['nb'] = len(BN); man['fig']['rows'] = len(rows)
# ---------------------------------------------------------------- the thing that has no sound: ink, too tall, too thin
from skimage.measure import marching_cubes
d = .011; lo, hi = V(-.46, -.2, -.02), V(.46, .22, 2.24); G = np.stack(np.meshgrid(*[np.arange(l, u, d) for l, u in zip(lo, hi)], indexing='ij'), -1)
def cone(a, b, ra, rb): ab = b - a; t = np.clip(((G - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(G - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def smin(a, b, k): u = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - u) + a * u - k * u * (1 - u)
def limb(*P): return [cone(V(*a[:3]), V(*b[:3]), a[3], b[3]) for a, b in zip(P, P[1:])]
Q = limb((0, 0, 1.12, .058), (0, .0, 1.30, .046), (0, .02, 1.52, .070), (0, .03, 1.63, .036), (.015, .05, 1.76, .023), (.03, .07, 1.84, .046), (.06, .09, 1.99, .066), (.075, .095, 2.06, .050))
for s in (-1, 1): Q += limb((s * .045, 0, 1.14, .050), (s * .062, .025, .78, .034), (s * .070, .035, .56, .027), (s * .072, -.005, .28, .021), (s * .072, -.02, .05, .014), (s * .080, .11, .012, .008)) + limb((0, .02, 1.585, .040), (s * .13, .005, 1.585, .033), (s * .170, -.005, 1.50, .026), (s * .195, -.015, 1.14, .019), (s * .205, .03, .80, .013), (s * .208, .05, .68, .014)) + [w for j in range(4) for w in limb((s * .208, .05, .69, .010), (s * (.208 + .020 * (j - 1.5)), .058 + .008 * j, .58 - .015 * (j in (1, 2)), .0065), (s * (.208 + .017 * (j - 1.5)), .085 + .008 * j, .45 - .03 * (j in (1, 2)), .003))]
D = Q[0]
for q_ in Q[1:]: D = smin(D, q_, .022)
vv, ff, nn, _ = marching_cubes(gf(D, .8), 0., spacing=(d,) * 3); X = vv + lo; X[:, 2] = np.maximum(X[:, 2], .0); nrm = np.cross(X[ff[:, 1]] - X[ff[:, 0]], X[ff[:, 2]] - X[ff[:, 0]]); vol = np.einsum('ij,ij->i', X[ff[:, 0]], np.cross(X[ff[:, 1]], X[ff[:, 2]])).sum(); ff = ff if vol > 0 else ff[:, ::-1]; weld = np.arange(len(X)); N = normals(X, ff, weld); nb = np.zeros((len(X), 4), np.int8); nb[:, :3] = np.round(N * 127); c = np.full((len(X), 4), 255, np.uint8); c[:, :3] = (34, 30, 29); man['ink'] = dict(p=put(X.astype('<f4')), n=put(nb), c=put(c), f=put(ff.astype('<u4').ravel()), nv=len(X)); print('ink', len(X), len(ff))
(P / 'people.bin').write_bytes(b''.join(out)); json.dump(man, open(P / 'people.json', 'w')); print(off / 1e6, 'MB')
