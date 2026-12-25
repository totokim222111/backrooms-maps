"""frame.py: a carved and gilded frame, cut as a relief: leaves on the bulge, two rows of beads, a shell on each corner"""
from make import *
SS = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def relief(al, L, s, W):
    """height over the wall in shares of W. al: way along the side, s: way in from the outside (0..W)"""
    q = s / W; h = .16 + .26 * SS(0, .10, q); h = np.where(q > .14, .30 + .0 * q, h); t = np.clip((q - .20) / .44, 0, 1); tor = np.sin(np.pi * t) ** .55; h = np.where((q > .20) & (q < .64), .26 + .34 * tor, h); h = np.where(q >= .64, .24, h); h = np.where(q > .84, .30 - .30 * SS(.88, 1., q), h)
    m = al - L / 2; n = max(1, round(L / (.40 * W))); P = L / n
    # beads outside and inside
    for q0, r in ((.155, .038), (.735, .052)): nb = max(2, round(L / (2.3 * r * W))); pb = L / nb; x = ((al / pb) % 1 - .5) * pb / (r * W); y = (q - q0) / r; h = np.maximum(h, (.24 if q0 > .5 else .28) + .085 * np.sqrt(np.clip(1 - x * x - y * y, 0, 1)) * (1.2 if q0 > .5 else .8))
    # leaves that lean away from the middle, one over the other
    for sh, k in ((0., 1.), (.5, .8)):
        x = (((m / P) + sh) % 1 - .5) * 2; y = np.clip((q - .22) / .40, 0, 1); w = .92 * np.sin(np.pi * np.clip(y * .86 + .10, 0, 1)) ** .7 * (1 - .10 * np.abs(np.sin(y * np.pi * 5))); e = np.clip((w - np.abs(x)) / .22, 0, 1); vein = .5 + .5 * np.cos((np.abs(x) * 1.4 - y * 2.2) * np.pi * 3.2); rib = np.exp(-(x / .09) ** 2); on = (q > .22) & (q < .62); h += on * k * SS(0, 1, e) * (.055 + .040 * vein + .035 * rib) * tor
    # the shell on the corner
    for a, sg in ((al, 1), (L - al, 1)):
        dx, dy = a / W - .46, q - .46; r = np.hypot(dx, dy); th = np.arctan2(dy, dx); f = SS(.62, .50, r); fan = .5 + .5 * np.cos((th - np.pi / 4) * 13); sh = .50 + .17 * np.sqrt(np.clip(1 - (r / .60) ** 2, 0, 1)) + .055 * fan * SS(.10, .22, r) * SS(.60, .46, r) + .10 * np.sqrt(np.clip(1 - (r / .13) ** 2, 0, 1)); h = h * (1 - f) + sh * f
    return h
def carved(w, h, W=.17, dep=None, m='gilt', st=.0042):
    """opening w x h with its middle at the origin on the plane y = 0; W the breadth of the frame"""
    D = dep or W * .60; A, B = w + 2 * W, h + 2 * W; q = [np.array(p, float) for p in [(0, 0, 0), (A, 0, 0), (A, 0, B), (0, 0, B)]]; o = Mesh(); nb = int(W / st)
    for i in range(4):
        a, b, c = q[i], q[(i + 1) % 4], q[(i + 3) % 4]; e = unit(b - a); f = unit(c - a); L = np.linalg.norm(b - a); na = int(L / st); t = np.linspace(0, 1, na + 1)[:, None]; s = np.linspace(0, W, nb + 1)[None]; al = s + t * (L - 2 * s); s = np.broadcast_to(s, al.shape); R_ = relief(al, L, s, W); g = np.stack(np.meshgrid(np.arange(na + 1), np.arange(nb + 1), indexing='ij')); k = (g[0][:-1, :-1] * (nb + 1) + g[1][:-1, :-1]).ravel(); P = a + e * al[..., None] + f * s[..., None] - Y * (R_ * D)[..., None]; I = np.concatenate([np.stack([k, k + nb + 1, k + nb + 2], 1), np.stack([k, k + nb + 2, k + 1], 1)])
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N = unit(N); N = -N if N[..., 1].mean() > 0 else N; v = P.reshape(-1, 3); I = I if np.cross(v[I[0, 1]] - v[I[0, 0]], v[I[0, 2]] - v[I[0, 0]])[1] < 0 else I[:, ::-1]; from scipy.ndimage import gaussian_filter; cav = np.clip(.92 + (R_ - gaussian_filter(R_, 5)) * 9, .42, 1.25); o.raw(v - q[2] / 2, N.reshape(-1, 3), np.stack([al.ravel(), s.ravel()], 1), I, m, cav.reshape(-1, 1) * np.ones(3)); z = [a, b, b - Y * .16 * D, a - Y * .16 * D]; z = [p - q[2] / 2 for p in z]; z = z if np.cross(z[1] - z[0], z[2] - z[0]) @ -f > 0 else z[::-1]; o.quad(z, m, (.6, .6, .6))
    return o
