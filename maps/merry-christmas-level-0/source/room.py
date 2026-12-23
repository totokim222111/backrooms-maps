# room.py: everything in the living room; run from inside place.py (m, LAMPS, SP, X Y Z are there). moving things go to things.py
def asset(name, M, tint=(1, 1, 1)):
    f = f'assets/{name}.npz'
    if not os.path.exists(f): return False
    z = np.load(f); R = M[:3, :3]; k = np.linalg.norm(R[:, 0]); m.raw(z['v'] @ R.T + M[:3, 3], unit(z['n'] @ np.linalg.inv(R)), z['u'], z['i'], 'a_' + name, tint); return True
def own(name, M):
    f = f'assets/{name}.npz'
    if not os.path.exists(f): return False
    z_ = np.load(f, allow_pickle=True)
    for n_ in sorted(set(z_['m'])): I_ = z_['i'][z_['m'] == n_]; u_, q_ = np.unique(I_, return_inverse=True); m.raw(z_['v'][u_] @ M[:3, :3].T + M[:3, 3], unit(z_['n'][u_] @ M[:3, :3].T), z_['u'][u_], q_.reshape(-1, 3), str(n_), z_['c'][u_])
    return True
def soft(lo, hi, mt, r, c=(1, 1, 1), n=9, puff=.0, s=1.):
    """a cushion: a box with big round edges and a swollen middle, fine enough to take light"""
    o = Mesh(); o.bev(lo, hi, mt, r, c, seg=5); lo, hi = np.array(lo), np.array(hi); C = (lo + hi) / 2; h = (hi - lo) / 2; g = np.linspace(-1, 1, n)
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        for sg in (-1, 1): A, B = np.meshgrid(g, g); P = np.zeros((n * n, 3)); P[:, b] = C[b] + A.ravel() * (h[b] - r); P[:, d] = C[d] + B.ravel() * (h[d] - r); P[:, a] = C[a] + sg * (h[a] + puff * np.cos(A.ravel() * np.pi / 2) * np.cos(B.ravel() * np.pi / 2)); N = np.zeros_like(P); N[:, a] = sg; N[:, b] = puff * np.sin(A.ravel() * np.pi / 2) * 3; N[:, d] = puff * np.sin(B.ravel() * np.pi / 2) * 3; k = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); m.raw(P, unit(N), P[:, [b, d]] * s, I if sg > 0 else I[:, ::-1], mt, c)
    m.add(o)
# rug and its fringe
RC = (0., 3.30); rw, rd_ = 2.85, 1.90; m.panel((RC[0] - rw / 2, RC[1] - rd_ / 2, .011), X * rw, Y * rd_, 'rug', step=.035, uv=(0, 0, 1, 1))
for s in (-1, 1): m.quad([(RC[0] - rw / 2, RC[1] + s * rd_ / 2, 0), (RC[0] + rw / 2, RC[1] + s * rd_ / 2, 0), (RC[0] + rw / 2, RC[1] + s * rd_ / 2, .011), (RC[0] - rw / 2, RC[1] + s * rd_ / 2, .011)][::-s], 'rugedge')
g = np.random.default_rng(3)
for s in (-1, 1):
    for y in np.arange(RC[1] - rd_ / 2 + .01, RC[1] + rd_ / 2, .017): x = RC[0] + s * rw / 2; e = g.normal(0, .006); m.tube([(x, y, .008), (x + s * .025, y + e * .5, .008), (x + s * .055, y + e, .004)], [.0032, .0028, .0036], 'rugedge', 5, caps=False)
# the sofa, its back to the hall
SO = v3(0., 2.36, 0.); SP['sofa'] = SO.tolist()
if os.path.exists('assets/sofa_own.npz'):
    z_ = np.load('assets/sofa_own.npz', allow_pickle=True)
    for n_ in set(z_['m']): I_ = z_['i'][z_['m'] == n_]; u_, q_ = np.unique(I_, return_inverse=True); m.raw(z_['v'][u_], z_['n'][u_], z_['u'][u_], q_.reshape(-1, 3), str(n_), z_['c'][u_])
elif not asset('sofa', rot(180, 'z', SO)):
    G_ = (.075, .115, .035)
    for s in (-1, 1): soft((s * .86 - .11, 1.92, .10), (s * .86 + .11, 2.80, .64), 'wool', .09, G_); soft((s * .375 - .37, 2.02, .30), (s * .375 + .37, 2.80, .47), 'wool', .06, G_, puff=.02); soft((s * .375 - .37, 1.98, .46), (s * .375 + .37, 2.20, .88), 'wool', .08, G_, puff=.03)
    soft((-.92, 1.90, .08), (.92, 2.04, .82), 'wool', .05, G_); soft((-.80, 1.95, .08), (.80, 2.76, .32), 'wool', .03, G_)
# a cushion with a snowflake colour on one side
# low table: oak, two mugs, plate, a folded note, spoons
TB = v3(0., 3.47, 0.); th = .40; m.bev((TB[0] - .52, TB[1] - .25, th - .035), (TB[0] + .52, TB[1] + .25, th), 'woodgloss', .010); m.box((TB[0] - .515, TB[1] - .245, th - .03), (TB[0] + .515, TB[1] + .245, th + .0006), 'woodgloss', step=.025, drop='z-'); SP['table'] = [*TB[:2], th]
for sx in (-1, 1):
    for sy in (-1, 1): m.lathe([(.016, 0), (.026, .16), (.028, .33), (.034, .365)], 'wood', 16, TB + (sx * .45, sy * .18, 0))
m.box((TB[0] - .44, TB[1] - .19, .30), (TB[0] + .44, TB[1] - .165, .366), 'wood'); m.box((TB[0] - .44, TB[1] + .165, .30), (TB[0] + .44, TB[1] + .19, .366), 'wood')
def mug(p, a, c):
    p = v3(*p); pr = [(.001, 0), (.034, 0), (.039, .004), (.0415, .02), (.0415, .088), (.0400, .0915), (.0382, .090), (.0378, .078)]; m.lathe(pr, 'ceramic', 40, p, c=c); m.lathe([(.0378, .078), (.001, .0785)], 'cocoa', 30, p); t = np.linspace(-1.25, 1.25, 16); d = v3(np.cos(a), np.sin(a), 0); m.tube([p + d * (.036 + .034 * np.cos(q)) + Z * (.047 + .030 * np.sin(q)) for q in t], .0055, 'ceramic', 10, c=c); m.lathe([(.0420, .052), (.0424, .054), (.0424, .064), (.0420, .066)], 'ceramic', 40, p, c=(.45, .05, .05))
    for i in range(5): a_, r = g.uniform(0, 6.28), g.uniform(.0, .023); q = p + (r * np.cos(a_), r * np.sin(a_), .0745); m.bev(q - (.0075, .0075, 0), q + (.0075, .0075, .011), 'marsh', .0035)
    SP.setdefault('cups', []).append([*(p + Z * .086)])
mug((TB[0] - .24, TB[1] - .13, th), 3.6, (1, 1, 1)); SP['cups'].append([TB[0] + .25, TB[1] - .12, th + .086]); [m.lathe([(.050, 0), (.052, .003), (.050, .0045), (.001, .0045)], 'cut', 30, (TB[0] + s, TB[1] + d_, th), c=(.8, .6, .4)) if False else None for s, d_ in ((-.24, -.13), (.25, -.12))]
asset('cookies', rot(20, 'z', (TB[0] + .02, TB[1] + .06, th), 1.)) or m.lathe([(.001, 0), (.07, 0), (.118, .014), (.12, .017), (.115, .016), (.07, .005), (.001, .005)], 'ceramic', 48, (TB[0] + .02, TB[1] + .06, th))
# slippers move: see things.py; mine to the left, a far bigger pair to the right
# two stockings on the mantel; the names of nobody on them
for s in (-1, 1): m.lathe([(.006, 0), (.010, .004), (.004, .012), (.004, .02), (.009, .024), (.001, .028)], 'brass', 12, (s * .40, BY - .205, 1.2756)); M = rot(4 * s, 'y', (s * .40, BY - .262, .845)); own('stocking_own', mat(p=(s * .40, BY - .252, .846))) or m.bev((s * .40 - .07, BY - .275, .90), (s * .40 + .07, BY - .245, 1.24), 'knit', .012, (.75, .05, .05))
# cabinet with the television, the recorder, the console
CX, CY, CH = 2.10, 5.20, .44; m.bev((CX - .62, CY - .24, CH - .03), (CX + .62, CY + .25, CH), 'woodgloss', .006); m.box((CX - .615, CY - .235, CH - .02), (CX + .615, CY + .25, CH + .0006), 'woodgloss', step=.03, drop='z-'); m.box((CX - .60, CY - .22, .05), (CX - .575, CY + .25, CH - .03), 'wood', step=.05); m.box((CX + .575, CY - .22, .05), (CX + .60, CY + .25, CH - .03), 'wood', step=.05); m.box((CX - .60, CY - .22, .05), (CX + .60, CY + .25, .075), 'wood', step=.05); m.panel((CX - .60, CY + .24, .05), X * 1.2, Z * (CH - .08), 'wood', step=.05); m.box((CX - .60, CY - .21, .235), (CX + .60, CY + .24, .250), 'wood', step=.05)
for sx in (-1, 1): m.box((CX + sx * .55 - .02, CY - .20, 0), (CX + sx * .55 + .02, CY - .16, .05), 'dark')
g = np.random.default_rng(12); x = CX - .555                                                                                              # tapes standing in the lower shelf
while x < CX + .50:
    w = .0265; hh = g.uniform(.150, .157); c = np.array([(.55, .10, .09), (.08, .16, .34), (.70, .60, .42), (.06, .06, .07), (.12, .28, .16), (.60, .34, .10)][g.integers(0, 6)]); m.bev((x, CY - .17 + g.uniform(0, .012), .0752), (x + w - .001, CY + .02, .0752 + hh), 'plastic', .002, tuple(c), seg=1); m.panel((x + .004, CY - .1705 + .0, .0752 + .03), X * (w - .009), Z * .09, 'white', c=(1, .95, .85)) if g.random() < .7 else None; x += w + (g.uniform(.0, .002) if g.random() < .9 else .05)
# recorder on the shelf, slot and digits
VX, VY, VZ = CX - .20, CY - .02, .2505; m.bev((VX - .215, VY - .17, VZ), (VX + .215, VY + .17, VZ + .092), 'plastic', .004, (.035, .034, .036)); m.box((VX - .213, VY - .1735, VZ + .004), (VX + .213, VY - .169, VZ + .088), 'satin', (.05, .05, .054), drop='y+'); m.box((VX - .195, VY - .1742, VZ + .040), (VX - .000, VY - .172, VZ + .076), 'black', drop='y+'); [m.box((a_, VY - .176, b_), (c_, VY - .171, d_), 'steel', (.5, .5, .52)) for a_, b_, c_, d_ in ((VX - .197, VZ + .076, VX + .002, VZ + .078), (VX - .197, VZ + .038, VX + .002, VZ + .040))]; m.panel((VX - .193, VY - .1745, VZ + .041), X * .191, Z * .034, 'plastic', c=(.06, .06, .064))
for i in range(5): m.bev((VX + .075 + i * .024, VY - .179, VZ + .016), (VX + .094 + i * .024, VY - .172, VZ + .026), 'plastic', .002, (.30, .30, .31), seg=1)
SP['vcr'] = [VX - .098, VY - .1745, VZ + .058]; SP['digits'] = [VX + .082, VY - .1745, VZ + .040, .108, .034]; m.face = 7; m.box((VX + .200, VY - .1752, VZ + .018), (VX + .206, VY - .173, VZ + .024), 'led', drop='y+'); m.face = 0
# the television, turned to the sofa
def tv(o, a, W=.62, HH=.50):
    q = Mesh(); q.bev((-W / 2, -.02, 0), (W / 2, .16, HH), 'plastic', .016, (.055, .048, .042)); B = [(-W / 2 + .03, .15, .03), (W / 2 - .03, .15, .03), (W / 2 - .03, .15, HH - .03), (-W / 2 + .03, .15, HH - .03)]; E_ = [(-.17, .42, .07), (.17, .42, .07), (.17, .42, .34), (-.17, .42, .34)]
    for i in range(4): j = (i + 1) % 4; q.quad([B[j], B[i], E_[i], E_[j]], 'plastic', (.045, .040, .036))
    q.quad([E_[1], E_[0], E_[3], E_[2]], 'plastic', (.04, .036, .032)); sx0, sx1, sz0, sz1 = -W / 2 + .042, W / 2 - .13, .062, HH - .045; q.box((sx0 - .014, -.026, sz0 - .014), (sx1 + .014, -.018, sz1 + .014), 'satin', (.016, .015, .015), drop='y+')
    n = 26; A, B_ = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r8 = lambda t: np.sign(t) * np.abs(t) ** 1.; P = np.stack([(sx0 + sx1) / 2 + A * (sx1 - sx0) / 2 * (1 - .028 * B_ ** 2), -.0265 - .022 * (1 - .5 * A ** 2 - .5 * B_ ** 2), (sz0 + sz1) / 2 + B_ * (sz1 - sz0) / 2 * (1 - .028 * A ** 2)], -1).reshape(-1, 3); N = unit(np.stack([-A.ravel() * .10 * -1, -np.ones(n * n), B_.ravel() * .10], 1)); k = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)]); q.face = 8; q.raw(P, N, np.stack([(A.ravel() + 1) / 2, (B_.ravel() + 1) / 2], 1), I, 'screen'); q.face = 0
    kx = W / 2 - .058
    for z_, r in ((HH - .10, .026), (HH - .17, .026)): q.lathe([(r, 0), (r, .012), (r - .003, .016), (1e-4, .016)], 'steel', 28, (kx, -.022, z_), ax=(X, Z, -Y), c=(.55, .54, .52)); q.box((kx - .0025, -.043, z_ - r * .8), (kx + .0025, -.037, z_ + r * .8), 'dark')
    for i in range(9): q.box((kx - .036, -.0215, .055 + i * .016), (kx + .036, -.0195, .061 + i * .016), 'black', drop='y+')
    M = rot(a, 'z', o); m.add(q, M); c_ = M[:3, :3] @ v3((sx0 + sx1) / 2, -.045, (sz0 + sz1) / 2) + M[:3, 3]; return c_, M[:3, :3] @ v3(0, -1, 0), M, (sx0, sx1, sz0, sz1)
c_, n_, M_, R_ = tv((CX - .07, CY - .02, CH), -30); SP['tv'] = dict(c=c_.tolist(), n=n_.tolist(), w=R_[1] - R_[0], h=R_[3] - R_[2], M=M_.tolist())
for s in (-1, 1): m.tube([(CX - .06, CY + .10, CH + .50), (CX - .06 + s * .19, CY + .12, CH + .50 + .20)], [.0022, .0014], 'steel', 6)                                  # its aerial, below the window sill
# console with two pads on the rug before the cabinet
KX, KY = 1.12, 4.18; o = Mesh(); o.bev((-.125, -.095, 0), (.125, .095, .046), 'plastic', .012, (.46, .45, .43), seg=3); o.bev((-.062, -.018, .040), (.062, .030, .100), 'plastic', .004, (.20, .20, .22)); o.panel((-.052, -.0185, .054), X * .104, Z * .040, 'sign', uv=(0, .4375, .25, .6875)); o.bev((-.105, -.085, .040), (.105, -.045, .049), 'plastic', .003, (.30, .29, .31)); [o.bev((s * .082 - .016, -.075, .046), (s * .082 + .016, -.055, .054), 'plastic', .003, (.32, .12, .30)) for s in (-1, 1)]; m.add(o, rot(-24, 'z', (KX, KY, .0115)))
def pad(p, a, c1):
    q = Mesh(); q.bev((-.072, -.031, 0), (.072, .031, .021), 'plastic', .010, (.20, .20, .215), seg=3); q.bev((-.055, -.007, .019), (-.029, .007, .0245), 'plastic', .002, (.04, .04, .045), seg=1); q.bev((-.049, -.013, .019), (-.035, .013, .0245), 'plastic', .002, (.04, .04, .045), seg=1); [q.lathe([(.0062, .0), (.0060, .0045), (.0001, .005)], 'gloss', 14, (.032 + dx, dy, .0205), c=c) for dx, dy, c in ((0, -.006, c1), (.018, .005, c1))]; [q.bev((x_ - .007, -.014, .019), (x_ + .007, -.009, .0225), 'plastic', .0012, (.05, .05, .055), seg=1) for x_ in (-.012, .008)]; m.add(q, rot(a, 'z', p))
pad((.44, 4.08, .0115), 28, (.60, .05, .06)); pad((.76, 3.86, .0115), -14, (.60, .05, .06)); g = np.random.default_rng(21)
for a_, b_, sd in (((.47, 4.10), (KX - .06, KY - .09), 1), ((.76, 3.89), (KX + .05, KY - .11), -1)): t = np.linspace(0, 1, 40); P = np.c_[a_[0] + (b_[0] - a_[0]) * t + .055 * np.sin(t * 9 * 1.) * np.sin(np.pi * t), a_[1] + (b_[1] - a_[1]) * t + sd * .07 * np.sin(np.pi * t) + .04 * np.sin(t * 13) * np.sin(np.pi * t), np.full(40, .0145)]; m.tube(P, .0024, 'dark', 6, c=(2, 2, 2), caps=False)
t = np.linspace(0, 1, 30); m.tube(np.c_[KX + .06 + (1.62 - KX - .06) * t + .04 * np.sin(t * 8), KY + .09 + (4.98 - KY - .09) * t, np.where(t < .28, .014, .006)], .003, 'dark', 6, c=(2, 2, 2), caps=False)
# floor lamp between tree and fire
LX, LY = -1.17 - .10, 5.02; LX = 2.72; LY = 4.30; m.lathe([(.13, 0), (.13, .012), (.05, .022), (.014, .04), (.011, .06), (.011, 1.30), (.02, 1.32), (.008, 1.34)], 'brass', 30, (LX, LY, 0)); pr = [(.185, 1.22), (.115, 1.50)]
for s in (0, 1): a_ = np.linspace(0, 2 * np.pi, 49); P = np.concatenate([np.c_[LX + r * np.cos(a_), LY + r * np.sin(a_), np.full(49, z_)] for r, z_ in pr]); N = np.concatenate([np.c_[np.cos(a_), np.sin(a_), np.full(49, .25)]] * 2); q = np.arange(48); I = np.concatenate([np.stack([q, q + 1, q + 50], 1), np.stack([q, q + 50, q + 49], 1)]); m.face = 10; m.raw(P if s == 0 else P * (1, 1, 1) - np.c_[N[:, :2] * .002, np.zeros(98)], unit(N) * (1 if s == 0 else -1), np.zeros((98, 2)), I if s == 0 else I[:, ::-1], 'shade', (1, 1, 1)); m.face = 0
[m.tube(np.c_[LX + r * np.cos(np.linspace(0, 6.283, 49)[:-1]), LY + r * np.sin(np.linspace(0, 6.283, 49)[:-1]), np.full(48, z_)], .004, 'wool', 6, c=(.5, .32, .16), closed=True) for r, z_ in pr]; [LAMPS.append((v3(LX + r_ * np.cos(q_), LY + r_ * np.sin(q_), z_), 10, v3(1., .58, .26) * 4.0 / 14)) for z_, r_, q_ in [(1.29 + .010 * i, .062 * ((i % 3) / 2), i * 2.4) for i in range(14)]]; SP['lamp'] = [LX, LY, 1.36]
# arm chair is missing on purpose: everything is for two. pictures on the walls: a child's drawings
def frame(o, ax_, w, h, uv, d=.018):
    o = v3(*o); n = np.cross(ax_, Z); m.panel(o - ax_ * w / 2 - Z * h / 2 + n * (d * .5), ax_ * w, Z * h, 'photo', uv=uv)
    for (p0, p1) in ((-w / 2 - .02, -w / 2), (w / 2, w / 2 + .02)): q = Mesh(); q.bev((p0, -d, -h / 2 - .02), (p1, 0, h / 2 + .02), 'wood', .003, seg=1); m.add(q, aff(ax_, -n, Z, o))
    for (z0, z1) in ((-h / 2 - .02, -h / 2), (h / 2, h / 2 + .02)): q = Mesh(); q.bev((-w / 2, -d, z0), (w / 2, 0, z1), 'wood', .003, seg=1); m.add(q, aff(ax_, -n, Z, o))
frame((-RX, 2.55, 1.52), Y * -1. * -1., .30, .30, (0, .5, .5, 1)) if False else None
frame((-RX, 3.05, 1.55), Y, .34, .34, (0, .5, .5, 1)); frame((-RX, 2.45, 1.50), Y, .34, .34, (.5, .5, 1, 1)); frame((-RX, 1.85, 1.56), Y, .28, .28, (0, 0, .5, .5)); frame((RX, 2.30, 1.55), -Y, .34, .34, (.5, 0, 1, .5)); frame((.0, BY, 1.93), X, .62, .62, (.5, .5, 1, 1))
# paper snowflakes on threads from the ceiling
g = np.random.default_rng(31)
for i, (x, y) in enumerate([(-2.3, 1.0), (-1.5, .55), (-.6, 1.25), (.35, .5), (1.2, 1.1), (2.2, .7), (-1.0, 2.9), (1.05, 2.8), (2.35, 2.6), (-2.5, 2.4), (.1, 4.35), (1.45, 4.3)]): z_ = g.uniform(1.95, 2.30); r = g.uniform(.055, .10); a_ = g.uniform(0, 3.14); d = v3(np.cos(a_), np.sin(a_), 0); q = i % 4; u0, v0 = (q % 2) * .5, (q // 2) * .5; m.quad([v3(x, y, z_) - d * r - Z * r, v3(x, y, z_) + d * r - Z * r, v3(x, y, z_) + d * r + Z * r, v3(x, y, z_) - d * r + Z * r], 'flake', uv=[(u0, v0), (u0 + .5, v0), (u0 + .5, v0 + .5), (u0, v0 + .5)]); m.tube([(x, y, z_ + r * .9), (x, y, H)], .0006, 'white', 3, caps=False)
# paper chain across the open front
for k in range(2):
    a, b = (v3(-2.95, .10, 2.62), v3(0, .10, 2.60)) if k == 0 else (v3(0, .10, 2.60), v3(2.95, .10, 2.62)); n = 44
    for i in range(n): t = (i + .5) / n; p = a + (b - a) * t - Z * (.30 * 4 * t * (1 - t)); T_ = unit((b - a) / 1. - Z * .30 * 4 * (1 - 2 * t)); up = np.cross(T_, Y) if i % 2 == 0 else Y; up = unit(up); an = np.linspace(0, 2 * np.pi, 21); P = p + (np.cos(an)[:, None] * T_ + np.sin(an)[:, None] * up) * .040; w_ = np.cross(T_, up) * .011; N = np.cos(an)[:, None] * T_ + np.sin(an)[:, None] * up; j = np.arange(20); I = np.concatenate([np.stack([j, j + 1, j + 22], 1), np.stack([j, j + 22, j + 21], 1)]); m.raw(np.r_[P - w_, P + w_], np.r_[N, N], 0, I, 'papr', ((.55, .03, .035), (.04, .17, .06), (.80, .74, .60))[i % 3])
