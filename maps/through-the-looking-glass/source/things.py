"""things.py: the store: one mesh for every thing that is used more than once or that moves. DEF[name]() -> Mesh. Metres, foot at the origin, z up, front to -y"""
import numpy as np, tk, furn
from make import *
from scipy.interpolate import PchipInterpolator as PCH
DEF = {}
def d(f): DEF[f.__name__] = f; return f
def sm(p, n=60):
    """a turned profile with more points, soft where no hard corner is asked for (a third number 1 makes a corner)"""
    p = [(*q, 0) if len(q) == 2 else q for q in p]; o = []; a = 0; q = np.array([(x[0], x[1]) for x in p], float); k = [0] + [i for i in range(1, len(p) - 1) if p[i][2]] + [len(p) - 1]
    for i, j in zip(k[:-1], k[1:]):
        s = q[i:j + 1]; t = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]
        if len(s) == 2: r = s
        else: u = np.unique(np.r_[np.linspace(0, t[-1], max(4, int(n * t[-1]))), t]); r = np.c_[PCH(t, s[:, 0])(u), PCH(t, s[:, 1])(u)]
        o.append(r if not o else r[1:])
    return np.vstack(o)
# ---------------------------------------------------------------- chess (king 1 high; foot radius about .2)
FOOT = [(.001, 0), (.205, 0, 1), (.212, .012), (.212, .040), (.200, .058, 1), (.196, .062), (.204, .078), (.204, .098), (.185, .120), (.150, .140, 1), (.142, .150)]
def lth(p, m, n=64, k=1., dens=90): return Mesh().lathe([(max(a, .0004) * k, b * k) for a, b in sm(p, dens)], m, n, hard=32.)
def knight_head(m):
    """a horse's head: the drawing blown up from its outline, cut in one piece"""
    from skimage import measure; from scipy import ndimage as nd; from PIL import Image, ImageDraw
    P = [(-.150, .150), (.165, .150), (.158, .215), (.120, .270), (.098, .335), (.102, .395), (.140, .430), (.205, .448), (.252, .470), (.272, .505), (.264, .545), (.225, .575), (.190, .625), (.160, .690), (.120, .745), (.078, .775), (.062, .845), (.030, .800), (-.012, .790), (-.080, .760), (-.140, .690), (-.180, .590), (-.196, .480), (-.190, .370), (-.170, .260)]
    r = 320; W = 224; im = Image.new('L', (W * 4, 320 * 4), 0); q = np.array(P); c = np.vstack([q, q[:3]]); t = np.arange(len(c)); u = np.linspace(1, len(q) + 1, 600); from scipy.interpolate import CubicSpline; cs = CubicSpline(np.arange(len(q) + 1), np.vstack([q, q[:1]]), bc_type='periodic'); s = cs(np.linspace(0, len(q), 700)); s = s * .8 + np.stack([np.interp(np.linspace(0, len(q), 700), np.arange(len(q) + 1), np.r_[q[:, i], q[0, i]]) for i in (0, 1)], 1) * .2
    ImageDraw.Draw(im).polygon([((x + .35) * r * 4, (y - .10) * r * 4 + 40) for x, y in s], fill=255); M = np.asarray(im.resize((W, 320), Image.LANCZOS)) > 127; D = nd.distance_transform_edt(M) / r; X, Y = np.meshgrid(np.arange(W) / r - .35, (np.arange(320) - 10) / r + .10); R = .115 - .035 * np.clip((Y - .40) / .3, 0, 1); h = R * np.sqrt(np.clip(1 - (1 - np.minimum(D / R, 1)) ** 2, 0, 1)) * np.where(X > .10, .80, 1.) * (1 - .25 * np.clip((X - .14) / .12, 0, 1)); h = np.where(M, h, 0); h = nd.gaussian_filter(h, 1.6) * (h > 0)
    a = np.arctan2(Y - .48, X + .02); ma = np.clip((-.055 - X) / .05, 0, 1) * np.clip((Y - .20) / .1, 0, 1); h += ma * .010 * np.sin(np.hypot(X - .25, Y - .48) * 0 + Y * 95 + X * 40) * (h > .02); e = np.hypot((X - .098) / .030, (Y - .655) / .018); h += .014 * np.exp(-(e - 1.) ** 2 * 6) * (h > .02) - .010 * np.exp(-e ** 2 * 1.5) * (h > .02); n_ = np.hypot(X - .236, Y - .522); h -= .014 * np.exp(-(n_ / .012) ** 2) * (h > .01); mo = np.abs((Y - .492) - (X - .27) * .25) / .006; h -= .010 * np.exp(-mo ** 2) * np.clip((X - .165) / .02, 0, 1) * (h > .01); ck = np.hypot(X - .085, Y - .53); h += .012 * np.exp(-((ck - .062) / .014) ** 2) * np.clip((.10 - X) / .03 + .6, 0, 1) * (h > .02)
    z = np.linspace(-.15, .15, 97); V = np.where(M | (D > 0), h, 0)[..., None] - np.abs(z) - (1 - np.minimum(nd.gaussian_filter(M.astype(float), 1.) * 2, 1))[..., None] * .05; v, f, _, _ = measure.marching_cubes(np.pad(V, 1, constant_values=-.05), 0.); p = np.stack([(v[:, 1] - 1) / r - .35, (v[:, 2] - 1) * (z[1] - z[0]) + z[0], (v[:, 0] - 11) / r + .10], 1)
    for _ in range(3):                                                          # smoothing with the neighbours
        from scipy.sparse import coo_matrix; E = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(p),) * 2).tocsr(); A = ((A + A.T) > 0).astype(float); p = p * .5 + (A @ p) / np.asarray(A.sum(1)) * .5
    g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); N = np.zeros_like(p)
    for i in range(3): np.add.at(N, f[:, i], g)
    c_ = p.mean(0)
    if (N * (p - c_)).sum() < 0: N = -N; f = f[:, ::-1]
    return Mesh().raw(p, unit(N), p[:, [0, 2]], f, m)
SH = dict(pawn=FOOT + [(.112, .185), (.082, .250), (.072, .300), (.074, .322, 1), (.118, .332), (.124, .345), (.112, .360, 1), (.080, .368, 1), (.104, .392), (.122, .430), (.126, .462), (.116, .505), (.088, .545), (.045, .567), (.001, .573)],
 rook=FOOT + [(.128, .190), (.110, .280), (.106, .370), (.112, .405, 1), (.140, .412), (.146, .424), (.138, .438, 1), (.150, .452), (.160, .480), (.162, .570, 1), (.122, .570, 1), (.120, .520, 1), (.001, .520)],
 bishop=FOOT + [(.112, .195), (.080, .300), (.066, .410), (.068, .432, 1), (.112, .440), (.120, .452), (.110, .468, 1), (.076, .474), (.094, .482), (.090, .496, 1), (.068, .506), (.094, .560), (.104, .610), (.090, .680), (.055, .745), (.026, .775, 1), (.030, .782), (.034, .802), (.022, .822), (.001, .828)],
 queen=FOOT + [(.120, .195), (.086, .320), (.066, .480), (.066, .560, 1), (.116, .568), (.126, .582), (.114, .600, 1), (.080, .606), (.100, .616), (.094, .632, 1), (.070, .644), (.082, .720), (.112, .800), (.140, .842, 1), (.128, .846), (.104, .828, 1), (.080, .850), (.050, .872), (.026, .880, 1), (.032, .888), (.034, .905), (.022, .925), (.001, .930)],
 king=FOOT + [(.122, .195), (.090, .330), (.070, .500), (.070, .590, 1), (.122, .598), (.132, .612), (.120, .632, 1), (.084, .638), (.106, .650), (.100, .668, 1), (.074, .682), (.088, .760), (.112, .840), (.118, .852, 1), (.108, .866), (.070, .892), (.030, .904, 1), (.001, .906)])
def piece(n, m, seg=96):
    o = lth(SH[n] if n != 'knight' else FOOT + [(.150, .158), (.158, .172), (.001, .176)], m, seg)
    if n == 'knight': o.add(knight_head(m))
    if n == 'rook':
        for i in range(5): a = i * 2 * np.pi / 5; w = .42; th = np.linspace(a - w, a + w, 9); g = np.stack([np.cos(th), np.sin(th)], 1); P = np.concatenate([np.c_[g * .162, np.full(9, .569)], np.c_[g * .162, np.full(9, .620)], np.c_[g * .122, np.full(9, .620)], np.c_[g * .122, np.full(9, .569)]]); [o.raw(np.concatenate([P[j * 9:j * 9 + 9], P[j * 9 + 9:j * 9 + 18]]), np.concatenate([nn, nn]), np.concatenate([P[j * 9:j * 9 + 9], P[j * 9 + 9:j * 9 + 18]])[:, [0, 2]] if j != 1 else np.concatenate([P[9:18], P[18:27]])[:, :2], np.concatenate([np.stack([np.arange(8), np.arange(8) + 1, np.arange(8) + 10], 1), np.stack([np.arange(8), np.arange(8) + 10, np.arange(8) + 9], 1)]), m) for j, nn in ((0, np.c_[g, 0 * th]), (1, np.c_[0 * g, 0 * th + 1]), (2, np.c_[-g, 0 * th]))]; [o.quad([P[k], P[k + 27], P[k + 18], P[k + 9]] if s_ < 0 else [P[k + 27], P[k], P[k + 9], P[k + 18]], m) for k, s_ in ((0, -1), (8, 1))]
    if n == 'queen':
        for i in range(9): a = i * 2 * np.pi / 9; o.add(ball_(.0135, m, 14), T(np.cos(a) * .134, np.sin(a) * .134, .852))
    if n == 'king':
        for lo, hi in (((-.018, -.014, .90), (.018, .014, 1.03)), ((-.052, -.0142, .955), (.052, .0142, .988))): o.bev(lo, hi, m, .009)
    return o
def ball_(r, m, n=20): a = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); return Mesh().lathe([(max(r * np.cos(x), 1e-5), r * np.sin(x)) for x in a], m, n, hard=80.)
for n_ in ('pawn', 'rook', 'knight', 'bishop', 'queen', 'king'):
    for c_, m_ in (('w', 'white'), ('r', 'red')): DEF[f'{n_}_{c_}'] = (lambda n=n_, m=m_: piece(n, m)); DEF[f'{n_}s_{c_}'] = (lambda n=n_, m=m_: piece(n, m, 192))
# ---------------------------------------------------------------- lamps
@d
def walllamp(): s, g, b, p = furn.walllamp(1.55, np.random.default_rng(8)); o = conv(s); conv(g, o); return conv(b, o)
@d
def tulip():
    for sd in range(60):
        s, g, b, p = furn.walllamp(1.5, np.random.default_rng(sd))
        if p[2] > 0: o = conv(s); conv(g, o); return conv(b, o)
@d
def pendant():
    """green enamel shade on a cord, rim at z = 0, cord to 6 m"""
    o = Mesh(); pr = [(.025, .165), (.050, .150), (.10, .110), (.16, .060), (.20, .012), (.214, .002)]; q = sm(pr[::-1], 90); o.lathe(q, 'enamel', 64, c=(.16, .26, .19)); i = [(a - .004, b - .003) for a, b in q]; b = Mesh().lathe(i, 'enamel', 64, c=(1., .97, .9)); b.i = [x[:, ::-1] for x in b.i]; b.n = [-x for x in b.n]; o.add(b); o.lathe([(.210, -.001), (.2165, -.001), (.2165, .004), (.210, .004)], 'enamel', 64, c=(.16, .26, .19)); o.lathe([(.028, .14), (.030, .165), (.022, .185), (.018, .215), (.001, .225)], 'brass', 28); o.tube([(0, 0, .22), (0, 0, 6.)], .0045, 'rubber', 8); o.add(ball_(.042, 'lamp', 24), T(0, 0, .055)); return o
@d
def globe():
    """milk glass globe on a brass stem that comes down from z = 0; middle of the globe at z = -.62"""
    o = Mesh(); o.lathe([(.001, -.022), (.058, -.020), (.070, -.006), (.070, 0)], 'brass', 32); o.tube([(0, 0, -.015), (0, 0, -.47)], .009, 'brass', 12); o.lathe([(.001, -.505), (.055, -.500), (.064, -.488), (.050, -.470), (.016, -.455), (.009, -.44)], 'brass', 32); o.add(ball_(.13, 'milk', 40), T(0, 0, -.62)); return o
@d
def chandelier():
    """two rings of milk glass bells round a turned brass stem. hangs from z = 0, about 1.9 deep, 1.5 wide"""
    o = Mesh(); o.lathe(sm([(.001, -1.62), (.018, -1.60), (.030, -1.56), (.012, -1.52), (.040, -1.46), (.085, -1.40), (.095, -1.34), (.060, -1.27), (.022, -1.22), (.030, -1.10), (.060, -.98), (.070, -.92), (.040, -.84), (.018, -.78), (.014, -.50), (.028, -.46), (.014, -.42), (.012, -.06), (.060, -.03), (.075, 0)], 60), 'brass', 28)
    for n, R, z0, z1, a0 in ((8, .70, -1.36, -1.02, 0.), (6, .42, -.96, -.62, .4)):
        for i in range(n):
            a = a0 + i * 2 * np.pi / n; g = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, 22); r = .07 + (R - .07) * t; z = z0 - .20 * np.sin(np.pi * t ** .8) * (1 - t * .3) + (z1 - .16 - z0) * t ** 3; o.tube(g * r[:, None] + Z * z[:, None], .0105, 'brass', 8); G = T(g[0] * R, g[1] * R, z1 - .16); b = Mesh(); b.lathe(sm([(.001, 0), (.045, .006), (.052, .016), (.020, .026), (.016, .05), (.026, .055), (.026, .07)], 90), 'brass', 18); b.lathe(sm([(.020, .062), (.045, .085), (.068, .13), (.074, .165), (.090, .19)], 90), 'milk', 26); o.add(b, G)
    return o
CH_LAMPS = [(8, .70, -1.05, 0.), (6, .42, -.65, .4)]
@d
def desklamp():
    o = Mesh(); o.lathe(sm([(.001, 0), (.085, 0, 1), (.088, .010), (.070, .022), (.030, .034), (.014, .055), (.012, .12), (.020, .135), (.012, .15), (.010, .30), (.016, .31), (.001, .33)], 120), 'brass', 32); sh = Mesh(); a = np.linspace(.25, np.pi - .25, 20); P = np.stack([np.stack([np.full(20, x), -np.cos(a) * .072, .285 + np.sin(a) * .062], 1) for x in np.linspace(-.13, .13, 9)]); o_ = tk.surf(P, 'enamel', (.05, .22, .11, 0)); conv(o_, sh); 
    if sh.n[0][:, 2].mean() < 0: sh.n = [-x for x in sh.n]; sh.i = [x[:, ::-1] for x in sh.i]
    o.add(sh); o.tube([(-.09, 0, .305), (.09, 0, .305)], .012, 'lampx', 10); return o
@d
def panel():
    """a light panel of the office ceiling, 1.2 x .6, lies in z = 0, light goes down"""
    o = Mesh(); o.panel((-.575, .275, -.004), (1.15, 0, 0), (0, -.55, 0), 'pane'); [o.box(a, b, 'grid') for a, b in (((-.6, -.3, -.006), (.6, -.275, .02)), ((-.6, .275, -.006), (.6, .3, .02)), ((-.6, -.275, -.006), (-.575, .275, .02)), ((.575, -.275, -.006), (.6, .275, .02)))]; return o
@d
def swinglamp():
    """tin shade and bulb on a steel rod: pivot at the origin, 1 long down to the bulb"""
    o = Mesh(); o.tube([(0, 0, 0), (0, 0, -.90)], .004, 'iron', 8); o.lathe(sm([(.215, -1.00), (.18, -.97), (.10, -.925), (.045, -.905), (.030, -.885), (.024, -.86), (.001, -.85)], 90), 'iron', 40); o.add(ball_(.055, 'bulb', 24), T(0, 0, -.985)); return o
# ---------------------------------------------------------------- clocks
def hand(L, w, tail, m='dark'):
    """a pierced hand, lies in the plane y = 0, points up, turns about y"""
    P = [(-w * .5, -tail), (w * .5, -tail), (w * .42, L * .55), (w * 1.5, L * .66), (w * 1.1, L * .76), (0, L), (-w * 1.1, L * .76), (-w * 1.5, L * .66), (-w * .42, L * .55)]; t = w * .22; o = Mesh(); q = np.array(P); 
    for y, sg in ((-t, -1), (t, 1)): p = np.c_[q[:, 0], np.full(9, y), q[:, 1]]; I = [[0, 1, 2], [0, 2, 8], [8, 2, 3], [8, 3, 7], [7, 3, 4], [7, 4, 6], [6, 4, 5]]; o.raw(p, (0, sg, 0), q, np.array(I) if sg < 0 else np.array(I)[:, ::-1], m)
    for i in range(9): a, b = q[i], q[(i + 1) % 9]; o.quad([(b[0], -t, b[1]), (a[0], -t, a[1]), (a[0], t, a[1]), (b[0], t, b[1])][::-1], m)
    b = Mesh().lathe([(.001, -t * 1.6), (w * 1.3, -t * 1.4), (w * 1.3, t), (.001, t)], m, 20); return o.add(b, rot(90, 'x'))
DEF['hand_h'] = lambda: hand(.62, .055, .14); DEF['hand_m'] = lambda: hand(.90, .040, .20); DEF['hand_s'] = lambda: hand(.94, .013, .30, 'red')
def dialface(r, m='dialw', y=0.):
    """a face without figures in the plane y, looks to -y"""
    return Mesh().add(Mesh().disc((0, 0, 0), r, m, 72, uv01=True), rot(90, 'x', (0, y, 0)))
@d
def mantelclock():
    """black marble, brass bezel, 34 high; dial middle at (0, -.098, .175), radius .085"""
    o = Mesh(); o.bev((-.21, -.10, 0), (.21, .08, .035), 'tileb', .004); o.bev((-.19, -.09, .035), (.19, .07, .055), 'tileb', .006); o.bev((-.155, -.078, .055), (.155, .06, .285), 'tileb', .006); o.bev((-.19, -.09, .285), (.19, .07, .305), 'tileb', .005); o.bev((-.12, -.06, .305), (.12, .05, .325), 'tileb', .004)
    for x in (-.135, .135): o.add(Mesh().lathe(sm([(.022, .056), (.018, .068), (.0145, .08), (.0135, .24), (.018, .262), (.022, .284)], 200), 'brass', 24), T(x, -.082, 0))
    o.add(Mesh().lathe(sm([(.084, 0), (.098, 0, 1), (.100, .008), (.094, .016), (.088, .014), (.084, .006)], 400), 'brass', 72), rot(90, 'x', (0, -.078, .175))); o.add(dialface(.086, 'dialw', -.081), T(0, 0, .175)); o.add(Mesh().lathe(sm([(.001, .325), (.03, .325, 1), (.026, .34), (.034, .36), (.030, .385), (.012, .40), (.001, .41)], 200), 'brass', 32)); return o
@d
def dome(): o = Mesh(); return o.add(Mesh().disc((0, 0, 0), .088, 'glass', 40), rot(90, 'x', (0, -.094, .175)))
def longcase(house=False, dc=(1., .35, .25)):
    """a tall clock, 2.3 high, .56 wide. face middle at (0, -.165, 1.93) radius .165; bob hangs from (0, -.03, 1.72). house: it is lived in"""
    b = furn.Bag(); w = (.80, .72, .66) if not house else (.86, .80, .76); s = 1.; B = lambda lo, hi, r=.004, c=w, m='wood', sg=1: b.box(lo, hi, m, r, c, 1., 17, seg=sg)
    B((-.28, -.15, 0), (.28, .15, .07), .006); B((-.26, -.135, .07), (.26, .14, .10), .008); B((-.25, -.125, .10), (.25, .135, .60), .004)
    if not house: furn.door_panel(b, -.22, .22, .13, .57, -.138, 1., w, 17, 1)
    B((-.27, -.14, .60), (.27, .14, .625), .008); B((-.235, -.118, .625), (.235, .135, .655), .008)
    # the trunk: open box with a door of glass
    B((-.19, .10, .65), (.19, .125, 1.60)); B((-.19, -.095, .65), (-.172, .11, 1.60)); B((.172, -.095, .65), (.19, .11, 1.60)); B((-.172, -.095, .65), (-.135, -.075, 1.60)); B((.135, -.095, .65), (.172, -.075, 1.60)); B((-.135, -.095, .65), (.135, -.075, .70)); B((-.135, -.095, 1.555), (.135, -.075, 1.60)); B((-.128, .09, .70), (.128, .101, 1.555), .002, (.55, .40, .30))
    for x in (-.135, .125): B((x, -.100, .70), (x + .010, -.090, 1.555), .003, (1, 1, 1), 'brass')
    for z in (.70, 1.545): B((-.125, -.100, z), (.125, -.090, z + .010), .003, (1, 1, 1), 'brass')
    B((-.235, -.118, 1.60), (.235, .135, 1.63), .008); B((-.27, -.145, 1.63), (.27, .14, 1.66), .008)
    # the hood
    B((-.25, -.12, 1.66), (.25, .135, 2.17), .004); B((-.255, -.165, 1.66), (-.19, -.12, 2.17), .004); B((.19, -.165, 1.66), (.255, -.12, 2.17), .004); B((-.19, -.165, 1.66), (.19, -.12, 1.735), .004); B((-.19, -.165, 2.125), (.19, -.12, 2.17), .004); B((-.28, -.185, 2.17), (.28, .14, 2.20), .010); B((-.265, -.172, 2.20), (.265, .14, 2.215), .005)
    o = bag(b)
    for x in (-.225, .225): o.add(Mesh().lathe(sm([(.024, 1.665), (.024, 1.68, 1), (.017, 1.69), (.016, 1.80), (.015, 2.10), (.017, 2.13), (.024, 2.14, 1), (.024, 2.168)], 60), 'mahog', 22, c=(1, .9, .85)), T(x, -.190, 0)); o.bev((x - .03, -.215, 1.66), (x + .03, -.165, 1.67), 'brass', .002); o.bev((x - .03, -.215, 2.16), (x + .03, -.165, 2.17), 'brass', .002)
    o.box((-.25, -.21, 1.64), (.25, -.16, 1.662), 'mahog', c=(.8, .75, .7)); o.box((-.285, -.222, 2.168), (.285, -.16, 2.20), 'mahog', c=(.8, .75, .7))
    o.panel((-.19, -.128, 1.735), (.38, 0, 0), (0, 0, .39), 'brass', c=(.9, .85, .8)); o.add(dialface(.165, 'dialw' if not house else 'dial', -.131), T(0, 0, 1.93)); o.add(Mesh().lathe(sm([(.162, 0), (.182, 0, 1), (.184, .010), (.176, .018), (.166, .014), (.162, .004)], 300), 'brass', 80), rot(90, 'x', (0, -.129, 1.93)))
    for x, z in ((-.155, 1.775), (.155, 1.775), (-.155, 2.085), (.155, 2.085)): o.add(Mesh().lathe(sm([(.001, .010), (.010, .009), (.020, .003), (.026, 0)], 400), 'gilt', 20), rot(90, 'x', (x, -.129, z)))
    for sg in (-1, 1):                                                          # the swan neck
        t = np.linspace(0, 1, 26); x = sg * (.262 - .215 * t); z = 2.225 + .115 * np.sin(np.pi * .5 * t) ** 2 + .020 * np.sin(np.pi * 2 * t); o.tube(np.stack([x, 0 * t - .165, z], 1), .017 - .004 * t, 'mahog', 10, c=(.9, .8, .75)); o.add(Mesh().lathe([(.001, -.022), (.024, -.018), (.024, .018), (.001, .022)], 'gilt', 20), rot(90, 'x', (sg * .047, -.165, 2.335)))
        n = len(t); q = np.arange(n - 1); P = np.concatenate([np.stack([x, 0 * t - .160, z], 1), np.stack([x, 0 * t - .160, 0 * t + 2.215], 1)]); I = np.concatenate([np.stack([q, q + n, q + n + 1], 1), np.stack([q, q + n + 1, q + 1], 1)]); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])[1] < 0 else I[:, ::-1]; o.raw(P, (0, -1, 0), P[:, [0, 2]], I, 'mahog', (.8, .72, .68))
    o.add(Mesh().lathe(sm([(.001, 2.215), (.028, 2.215, 1), (.022, 2.235), (.014, 2.25), (.030, 2.275), (.034, 2.30), (.020, 2.335), (.007, 2.36), (.001, 2.40)], 200), 'brass', 24), T(0, -.165, 0))
    if house:
        o.box((-.085, -.1275, .10), (.085, -.124, .44), 'dark'); D = furn.Bag(); furn.door_panel(D, -.075, .075, .102, .40, -.150, .32, dc, 3, 3, (.055, .24)); o.add(bag(D, dict(wood='paint'))); o.box((-.10, -.152, .10), (-.076, -.124, .43), 'stone'); o.box((.076, -.152, .10), (.10, -.124, .43), 'stone'); o.box((-.115, -.165, .425), (.115, -.124, .445), 'stone'); o.panel((-.070, -.146, .405), (.14, 0, 0), (0, 0, .018), 'lampx', c=(.16, .16, .16))
        for i, (a, b_) in enumerate(((.16, .0), (.20, .035), (.24, .07))): o.box((-.13 - .02 * (2 - i), -.15 - .035 * (3 - i), b_ - .001), (.13 + .02 * (2 - i), -.12, b_ + .034), 'stone')
        for x in (-.185, .185):
            for z in (.20, .42):
                o.panel((x - .030, -.1265, z), (.06, 0, 0), (0, 0, .085), 'lampx', c=np.array((.085, .085, .08)) * (1. if x < 0 or z > .3 else .35)); [o.box((x - .034 + q * .032, -.132, z - .004), (x - .030 + q * .032, -.124, z + .089), 'paint', drop='y+') for q in (0, 1, 2)]; [o.box((x - .034, -.132, z - .004 + q * .0445), (x + .034, -.124, z + q * .0445), 'paint', drop='y+') for q in (0, 1, 2)]; o.box((x - .040, -.140, z - .012), (x + .040, -.122, z - .004), 'stone')
    return o
DEF['longcase'] = longcase; 
for i_, c_ in enumerate(((.42, .045, .03), (.05, .16, .08), (.05, .09, .22), (.50, .30, .04))): DEF[f'clockhouse{i_}'] = lambda c=c_: longcase(True, c)
@d
def pend():
    """rod and brass bob, pivot at the origin, 1 long to the middle of the bob"""
    o = Mesh(); o.box((-.007, -.003, -.90), (.007, .003, 0), 'mahog', c=(1.2, 1.1, 1.)); o.add(Mesh().lathe(sm([(.001, -.020), (.06, -.018), (.105, -.008), (.112, 0), (.105, .008), (.001, .012)], 200), 'brass', 56), rot(90, 'x', (0, 0, -1.))); o.box((-.004, -.002, -1.16), (.004, .002, -1.1), 'brass'); return o
@d
def glasspane(): return Mesh().panel((-.5, 0, 0), (1, 0, 0), (0, 0, 1), 'glass', uv=(0, 0, 1, 1))
# ---------------------------------------------------------------- furniture
def bk(w, h, D, seed, kind='books', s=1.):
    b = furn.Bag(); g = np.random.default_rng(seed); furn.bay(b, kind, w, h, D, s, g); return bag(b)
for i_ in range(5): DEF[f'case{i_}'] = lambda i=i_: bk(1.2, 2.55, .34, 40 + i)
for i_ in range(2): DEF[f'low{i_}'] = lambda i=i_: bk(1.3, .98, .30, 60 + i)
DEF['cupboard'] = lambda: bk(1.25, 2.3, .42, 12, 'cupboard'); DEF['chest'] = lambda: (lambda b: (furn.chest(b, 1.05, .86, .46, 1., np.random.default_rng(3)), bag(b))[1])(furn.Bag())
@d
def teacup(): return conv(furn.teacup(1., 3, hi=True))
@d
def teapot(): return conv(furn.teapot(3.2, 5)).one() if False else conv(tk.turn(furn.teapot(4., 5), s=.25))
def sheet_(w, h, seed, k=1.):
    g = np.random.default_rng(seed); nu, nv = 24, 18; u, v = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(-.5, .5, nv), indexing='ij'); a = g.uniform(0, np.pi); s = u * np.cos(a) + v * np.sin(a); z = k * (.10 * s ** 2 * np.sign(g.normal()) + .02 * np.sin(s * 9 + g.uniform(0, 6))) * w; z += .012 * w * tk.fbm(np.stack([u * 5, v * 5, u * 0 + seed], -1), 3); return conv(tk.surf(np.stack([u * w, v * h, z - z.min()], -1), 'paper', seed=seed))
for i_ in range(3): DEF[f'sheet{i_}'] = lambda i=i_: sheet_((.21, .17, .24)[i], (.297, .24, .32)[i], 20 + i)
def book_(w, h, t, c, seed):
    c = np.array(c); L = [tk.boxes([(0, 0, z)], [(w / 2, h / 2, .0016)], .0012, 'leather', col=c, seed=seed, seg=2, step=.05) for z in (-t / 2 + .0016, t / 2 - .0016)]; L.append(tk.boxes([(.002, 0, 0)], [(w / 2 - .005, h / 2 - .004, t / 2 - .003)], .001, 'pages', seed=seed, step=.05)); th = np.linspace(np.pi / 2, 3 * np.pi / 2, 9); y = np.linspace(-h / 2, h / 2, 9); m = tk.surf(np.stack([np.stack([-w / 2 + .002 + .006 * np.cos(a) * np.ones(9), y, t / 2 * np.sin(a) * np.ones(9)], -1) for a in th]), 'leather', (*c, .3), seed=seed)
    if m['N'][:, 0].mean() > 0: m['N'] = -m['N']; m['F'] = m['F'][:, ::-1]
    return conv(tk.affine(tk.join(*L, m), np.eye(3), (0, 0, t / 2)))
for i_ in range(6): DEF[f'book{i_}'] = lambda i=i_: book_((.15, .13, .16, .12, .17, .14)[i], (.22, .19, .24, .18, .25, .21)[i], (.035, .028, .045, .022, .04, .03)[i], furn.BOOKS[[0, 3, 2, 9, 4, 11][i]], 60 + i)
@d
def openbook():
    w, h, seed = .16, .24, 7; L = []; n = 22
    for sg in (-1, 1): x = np.linspace(0, 1, n); y = np.linspace(-h / 2, h / 2, 14); z = .030 * np.exp(-((x - .22) / .22) ** 2) + .014 * (1 - x) + .006; z[0] = .012; X_, Y_ = np.meshgrid(x, y, indexing='ij'); m = tk.surf(np.stack([sg * X_ * w, Y_, np.interp(X_, x, z) + .003 * np.sin(Y_ * 30 + X_ * 4) * X_], -1), 'paper', flip=sg < 0, seed=seed); (m.__setitem__('N', -m['N']), m.__setitem__('F', m['F'][:, ::-1])) if m['N'][:, 2].mean() < 0 else None; L += [m, tk.boxes([(sg * w / 2, 0, -.002)], [(w / 2 + .003, h / 2 + .003, .002)], .001, 'leather', col=(.27, .10, .045), seed=seed, step=.05), tk.boxes([(sg * (w / 2 - .002), 0, .004)], [(w / 2 - .004, h / 2 - .002, .0045)], .001, 'pages', seed=seed, step=.05)]
    return conv(tk.affine(tk.join(*L), np.eye(3), (0, 0, .004)))
@d
def chair():
    """a dining chair with a turned back; back to +y"""
    b = furn.Bag(); c = (.62, .52, .48); w, dd, h = .44, .43, .455
    for x in (-1, 1): b.box((x * .20 - .017, .185, 0), (x * .20 + .017, .220, .98), 'wood', .008, c, 1., 5, seg=2)
    b.box((-w / 2, -dd / 2, h - .055), (w / 2, dd / 2, h), 'wood', .006, c, 1., 6, seg=2)
    for z0, z1 in ((.90, .99), (.56, .60)): b.box((-.21, .190, z0), (.21, .214, z1), 'wood', .008, c, 1., 7, seg=2)
    o = bag(b); o.bev((-w / 2 + .012, -dd / 2 + .008, h - .004), (w / 2 - .012, dd / 2 - .03, h + .040), 'velvet', .020, c=(.9, .8, .8), seg=4)
    for x in (-1, 1): o.add(Mesh().lathe(sm([(.012, 0), (.014, .02), (.010, .05), (.017, .10), (.020, .28), (.024, .33), (.016, .345), (.024, .36), (.024, .40)], 90), 'wood', 20, c=c), T(x * .19, -.185, 0))
    for x in np.linspace(-.14, .14, 5): o.add(Mesh().lathe(sm([(.007, .60), (.009, .66), (.013, .70), (.008, .73), (.011, .77), (.008, .84), (.007, .90)], 90), 'wood', 12, c=c), T(x, .202, 0))
    return o
def cushion(o, lo, hi, m, r, c=(1, 1, 1), puff=.02):
    """a stuffed block: rounded, the middle of its sides pushed out"""
    b = Mesh(); lo, hi = np.array(lo, float), np.array(hi, float); n = 10; e = hi - lo
    for a in range(3):
        for sg in (-1, 1):
            p, q = (a + 1) % 3, (a + 2) % 3; t = np.linspace(-1, 1, 2 * n + 1); A, B = np.meshgrid(t, t); A, B = A.ravel(), B.ravel(); D_ = np.zeros((len(A), 3)); D_[:, p] = A; D_[:, q] = B; D_[:, a] = sg; h = e / 2; P = D_ * h; I_ = np.clip(P, -(h - r), h - r); N = unit(P - I_ + 1e-9 * D_); P = I_ + N * r; w = (1 - A ** 2) * (1 - B ** 2); P[:, a] += sg * puff * w; k = (np.arange(2 * n)[:, None] * (2 * n + 1) + np.arange(2 * n)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + 2 * n + 2], 1), np.stack([k, k + 2 * n + 2, k + 2 * n + 1], 1)]); I = I if sg > 0 else I[:, ::-1]; b.raw(P + (lo + hi) / 2, tk.facen(P, I), P[:, [p, q]] + .3, I, m, c)
    return o.add(b)
@d
def armchair():
    """a deep wing chair in dark green velvet, front to -y, .86 wide, 1.12 high"""
    o = Mesh(); c = (.22, .95, .42); c = (.10, .36, .19); m = 'cloth'; cushion(o, (-.29, -.38, .27), (.29, .22, .47), m, .06, c, .03); cushion(o, (-.40, -.34, .14), (.40, .34, .30), m, .04, c, .01)
    for x in (-1, 1): cushion(o, (x * .36 - .075, -.37, .20), (x * .36 + .075, .30, .62), m, .070, c, .010); o.add(Mesh().tube([(x * .36, -.36, .60), (x * .36, .26, .62)], .085, m, 24, c=c)); cushion(o, (x * .37 - .045, .06, .60), (x * .37 + .045, .34, 1.02), m, .044, c, .008)
    b = Mesh(); cushion(b, (-.34, -.075, 0), (.34, .075, .80), m, .070, c, .045); o.add(b, rot(-9, 'x', (0, .27, .32)))
    for x in (-1, 1):
        for y in (-1, 1): o.add(Mesh().lathe(sm([(.014, 0), (.020, .02), (.014, .05), (.026, .11), (.030, .15)], 90), 'wood', 18, c=(.5, .4, .38)), T(x * .33, y * .28 - .01, 0))
    return o
@d
def sidetable():
    """round, three feet, top .68 high, .27 radius"""
    o = Mesh(); o.lathe(sm([(.001, .655), (.25, .655, 1), (.262, .660), (.27, .670), (.262, .680, 1), (.255, .682), (.001, .682)], 90), 'mahog', 64); o.lathe(sm([(.02, .16), (.034, .20), (.044, .27), (.028, .33), (.020, .42), (.024, .56), (.036, .60), (.030, .64), (.06, .655)], 60), 'mahog', 32)
    for i in range(3): a = i * 2 * np.pi / 3 + .5; g = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, 14); o.tube(g * (.02 + .23 * t[:, None]) + Z * (.24 - .225 * t ** .7 + .02 * np.sin(t * np.pi) * 2)[:, None], .017 - .004 * t, 'mahog', 10)
    return o
@d
def teatable():
    """a table with a white cloth, 1.0 across, .74 high"""
    n = 180; a = np.linspace(0, 2 * np.pi, n + 1); o = Mesh(); r = .50; Q = []; zz = np.r_[.745, .745, .741, np.linspace(.730, .40, 12)]; rr = np.r_[.001, r - .01, r, np.full(12, r + .008)]
    for i, (q, z) in enumerate(zip(rr, zz)): f = np.clip((.741 - z) / .34, 0, 1); w = f * (.045 * np.sin(a * 9 + .5 * np.sin(a * 2)) + .018 * np.sin(a * 23 + 1.)); sq = f * .05 * np.cos(4 * a + .3); Q.append(np.stack([(q + w + sq * .4) * np.cos(a), (q + w + sq * .4) * np.sin(a), z - sq * 1.1], 1))
    m = tk.surf(np.stack(Q, 1), 'cloth', (1.7, 1.66, 1.55, 0)); (m.__setitem__('N', -m['N']), m.__setitem__('F', m['F'][:, ::-1])) if m['N'][0, 2] < 0 else None; conv(m, o); i = Mesh(); q = {**m, 'N': -m['N'], 'F': m['F'][:, ::-1]}; conv(q, i); o.add(i); o.lathe(sm([(.001, 0), (.05, 0), (.045, .03), (.03, .06), (.03, .70)], 60), 'mahog', 20); return o
@d
def readingtable():
    """2.6 x 1.1, .77 high, green leather let into the top"""
    b = furn.Bag(); c = (.74, .64, .58); b.box((-1.3, -.55, .73), (1.3, .55, .77), 'wood', .010, c, 1., 3, seg=2); b.box((-1.2, -.46, .64), (1.2, -.43, .73), 'wood', .004, c, 1., 4); b.box((-1.2, .43, .64), (1.2, .46, .73), 'wood', .004, c, 1., 4); b.box((-1.2, -.43, .64), (-1.17, .43, .73), 'wood', .004, c, 1., 4); b.box((1.17, -.43, .64), (1.2, .43, .73), 'wood', .004, c, 1., 4); o = bag(b); o.box((-1.19, -.44, .7695), (1.19, .44, .7712), 'leather', c=(.10, .24, .15), drop='z-')
    for x in (-1.12, 1.12):
        for y in (-.38, .38): o.add(Mesh().lathe(sm([(.030, 0), (.036, .03), (.024, .06), (.034, .12), (.048, .30), (.030, .40), (.046, .44, 1), (.046, .52), (.030, .55), (.050, .60, 1), (.050, .73)], 60), 'mahog', 28, c=c), T(x, y, 0))
    return o
@d
def vase(): return Mesh().lathe(sm([(.001, 0), (.045, 0, 1), (.050, .008), (.075, .07), (.082, .12), (.060, .18), (.030, .225), (.026, .25), (.040, .27), (.036, .27, 1), (.022, .25), (.026, .22), (.001, .05)], 160), 'porc', 48)
def leafsheet(o, G, L, w, c, bend=.35, fold=.25):
    """one leaf from the origin along +x"""
    t = np.linspace(0, 1, 9); q = np.linspace(-1, 1, 5); W = w * np.sin(np.pi * t ** .75) ** .8 * (1 - .15 * t); P = np.stack([np.stack([np.full(5, x * L) - bend * .15 * L * x * x, q * a, -bend * L * x * x + fold * np.abs(q) * a], 1) for x, a in zip(t, W)]); m = tk.surf(P, 'leaf', (1, 1, 1, 0)); b = conv(m); b.c = [np.broadcast_to(np.asarray(c, float), b.v[0].shape)]; return o.add(b, G)
@d
def rose():
    """a rose on a stalk with leaves, 42 high, flower middle at (0, 0, .40)"""
    o = Mesh(); g = np.random.default_rng(5); o.tube([(0, 0, 0), (.006, .004, .15), (-.004, 0, .30), (0, 0, .385)], .0032, 'leaf', 8, c=(1.2, 1., 1.)); GA = 2.39996
    for i in range(34):
        f = i / 33; r = .004 + .030 * f ** .9; h = .034 - .020 * f; a = i * GA; lean = np.radians(8 + 62 * f ** 1.3); w = .014 + .020 * f; L = .024 + .018 * f; t = np.linspace(0, 1, 9); q = np.linspace(-1, 1, 9); P = np.zeros((9, 9, 3))
        for j, x in enumerate(t): ww = w * np.sin(np.pi * (.18 + .74 * x) ** .8); th = q * ww / max(r + .012 * x, .006); rr = r + L * x * np.sin(lean) + .008 * f * x ** 4; z = L * x * np.cos(lean) - .006 * f * x ** 6 * (1 + np.abs(q)); P[j] = np.stack([rr * np.cos(th * .8), rr * np.sin(th * .8) , z + .0025 * np.sin(q * 5 + i) * x * f], 1)
        b = conv(tk.surf(P, 'leaf')); b.m = [np.full(len(b.i[0]), mid('petal'))]; b.c = [np.broadcast_to(np.array((1., 1., 1.)) * (.62 + .5 * f), b.v[0].shape)]; o.add(b, rot(np.degrees(a), 'z', (0, 0, .372)))
    for a, z, s in ((20, .13, 1.), (150, .19, .9), (265, .24, .75)):
        G = rot(a, 'z', (0, 0, z)) @ rot(-28, 'y'); o.add(Mesh().tube([(0, 0, 0), (.05 * s, 0, .004)], .0016, 'leaf', 6), G)
        for k in (-55, 0, 55): leafsheet(o, G @ T(.05 * s, 0, .004) @ rot(k, 'z'), .060 * s, .020 * s, (1., 1., 1.))
    for k in range(5): leafsheet(o, rot(k * 72, 'z', (0, 0, .372)) @ rot(20, 'y'), .040, .006, (1.1, 1., 1.), bend=.5)
    return o
@d
def bell():
    """a servant's bell on a curled spring. fixed at (0, 0, 0) on the wall behind (+y), bell hangs at (0, -.16, -.10)"""
    o = Mesh(); t = np.linspace(0, 1, 90); a = t * 2 * np.pi * 2.4; r = .055 * (1 - t * .75); P = np.stack([r * np.sin(a), -.03 - .10 * t, r * np.cos(a) - .055], 1); o.tube(np.vstack([[(0, .0, 0), (0, -.02, 0)], P, [(0, -.16, -.055)]]), .0035, 'steel', 8); o.add(Mesh().lathe(sm([(.052, -.075), (.050, -.066), (.038, -.050), (.030, -.030), (.026, -.012), (.014, -.002), (.001, 0)], 400), 'brass', 40), T(0, -.16, -.055)); b = Mesh().lathe(sm([(.049, -.074), (.034, -.050), (.022, -.014), (.001, -.006)], 400), 'brass', 40, c=(.5, .5, .5)); b.n = [-x for x in b.n]; b.i = [x[:, ::-1] for x in b.i]; o.add(b, T(0, -.16, -.055)); o.add(ball_(.010, 'iron', 14), T(0, -.16, -.055 - .070)); return o
def drop_(): a = np.linspace(-np.pi / 2, np.pi / 2, 9); return Mesh().lathe([(max(np.cos(x), 1e-4) * (1 - .25 * max(np.sin(x), 0)), np.sin(x) * (1 + .5 * max(np.sin(x), 0) ** 2)) for x in a], 'drop', 14, hard=80.)
DEF['drop'] = drop_
@d
def doorleaf():
    """one half of the double door: hinge at the origin, reaches to +x, 1.75 x 3.02"""
    b = furn.Bag(); w, h = 1.745, 3.01; c = (.80, .72, .66); b.box((0, -.022, .006), (w, .022, h), 'wood', .004, c, 1., 3); o = bag(b)
    for sg in (-1, 1):
        for x0, x1 in ((.10, .82), (.92, 1.645)):
            for z0, z1 in ((.12, .88), (1.02, 2.12), (2.24, 2.92)):
                q = Mesh(); bv = .045; P = [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]; Q = [(x0 + bv, -.016, z0 + bv), (x1 - bv, -.016, z0 + bv), (x1 - bv, -.016, z1 - bv), (x0 + bv, -.016, z1 - bv)]; q.quad(Q, 'mahog', uv=[(p[0], p[2]) for p in Q]); [q.quad([P[j], P[(j + 1) % 4], Q[(j + 1) % 4], Q[j]], 'mahog', (.8, .8, .8), uv=[(p[0], p[2]) for p in (P[j], P[(j + 1) % 4], Q[(j + 1) % 4], Q[j])]) for j in range(4)]; e = [(x0 - .012, .0005 * 0 - .0006, z0 - .012), (x1 + .012, -.0006, z0 - .012), (x1 + .012, -.0006, z1 + .012), (x0 - .012, -.0006, z1 + .012)]; q.quad(e, 'mahog', (.35, .35, .35)); o.add(q, T(0, -.022, 0) if sg < 0 else np.diag([1., -1., 1., 1.]) @ T(0, -.022, 0))
        o.add(Mesh().lathe(sm([(.001, .075), (.022, .072), (.032, .058), (.022, .040), (.011, .030), (.011, .008), (.030, .006, 1), (.032, 0)], 400), 'brass', 28), (T(1.66, -.022, 1.08) if sg < 0 else T(1.66, .022, 1.08) @ rot(180, 'z')) @ rot(90, 'x'))
    return o
@d
def post():
    """gas lamp post, 3.3 high, milk globe with its middle at 3.05"""
    o = Mesh(); o.lathe(sm([(.001, 0), (.17, 0, 1), (.17, .06, 1), (.14, .10), (.13, .30), (.15, .34), (.09, .42), (.055, .60), (.045, 1.4), (.055, 1.45), (.040, 1.52), (.034, 2.60), (.05, 2.66), (.04, 2.72), (.07, 2.80), (.12, 2.86, 1), (.10, 2.885), (.001, 2.885)], 40), 'iron', 28); o.tube([(-.32, 0, 2.52), (.32, 0, 2.52)], .014, 'iron', 10); o.add(ball_(.175, 'milk', 36), T(0, 0, 3.05)); o.lathe(sm([(.09, 3.20), (.07, 3.24), (.03, 3.27), (.034, 3.31), (.001, 3.36)], 90), 'iron', 24); return o
@d
def watch():
    """a gold hunter on its chain: hangs from the origin, middle of the dial 1 lower, radius .30"""
    o = Mesh(); q = Mesh().lathe(sm([(.001, -.050), (.16, -.046), (.25, -.034), (.300, -.012), (.306, 0), (.300, .014), (.284, .024, 1), (.270, .020)], 120), 'brass', 80, c=(1.1, 1., .85)); o.add(q, rot(90, 'x', (0, 0, -1.))); o.add(dialface(.272, 'dial', -.020), T(0, 0, -1.)); o.add(dialface(.250, 'dial', -.052) if False else Mesh(), T(0, 0, 0)); o.add(Mesh().lathe(sm([(.022, 0), (.024, .03), (.034, .036), (.036, .062), (.024, .070), (.001, .072)], 300), 'brass', 24), T(0, 0, -.70)); a = np.linspace(0, 2 * np.pi, 33)[:-1]; o.tube(np.stack([np.cos(a) * .055, 0 * a, -.60 + np.sin(a) * .055], 1), .010, 'brass', 10, closed=True)
    for i in range(15): t = np.linspace(0, 2 * np.pi, 17)[:-1]; e = np.array([1., 0, 0]) if i % 2 else np.array([0, 1., 0]); o.tube(e * np.cos(t)[:, None] * .012 + Z * (-.545 + i * .037 + np.sin(t) * .023)[:, None], .0045, 'brass', 6, closed=True)
    return o
@d
def swimring():
    o = Mesh(); a = np.linspace(0, 2 * np.pi, 49)[:-1]
    for i in range(8): t = np.linspace(i * np.pi / 4, (i + 1) * np.pi / 4, 10); o.tube(np.stack([np.cos(t) * .34, np.sin(t) * .34, 0 * t], 1), .11, 'gloss', 24, c=(.80, .06, .05) if i % 2 else (.86, .84, .80), caps=False)
    return o
DEF['rod'] = lambda: Mesh().tube([(0, 0, 0), (0, 0, -1)], .010, 'brass', 8, caps=False)

@d
def seat():
    """a folding theatre seat, .56 wide, faces -y"""
    o = Mesh(); c = (1., .9, .9); cushion(o, (-.23, -.30, .40), (.23, .14, .50), 'velvet', .04, c, .015); b = Mesh(); cushion(b, (-.24, -.045, 0), (.24, .045, .56), 'velvet', .042, c, .012); o.add(b, rot(-12, 'x', (0, .20, .44))); q = Mesh(); q.bev((-.255, .045, -.03), (.255, .065, .58), 'mahog', .008); o.add(q, rot(-12, 'x', (0, .20, .44)))
    for x in (-.28, .28): o.bev((x - .02, -.22, 0), (x + .02, .20, .60), 'iron', .01); o.bev((x - .035, -.26, .60), (x + .035, .18, .64), 'mahog', .012)
    return o
def pipe(o, x, y, z, r, L, m='steel'):
    """an organ pipe: foot, mouth, body; foot at (x, y, z)"""
    f = r * 3.2; o.lathe([(r * .22, 0), (r * .98, f), (r, f + r * .1), (r, L), (r * .94, L), (r * .94, L - .25)], m, 28, o=(x, y, z)); w = r * .62; o.box((x - w, y - r * 1.02, z + f + r * .15), (x + w, y - r * .80, z + f + r * .75), 'dark', drop='y+'); o.box((x - w * 1.1, y - r * 1.10, z + f - r * .02), (x + w * 1.1, y - r * .8, z + f + r * .14), m); o.box((x - w * 1.1, y - r * 1.10, z + f + r * .75), (x + w * 1.1, y - r * .8, z + f + r * .95), m)
import plants
for i_ in range(3): DEF[f'tree{i_}'] = lambda i=i_: plants.tree(3 + i, (9.5, 8.2, 10.5)[i], (3.4, 3.0, 2.8)[i], .19, 20000, .15, tall=i == 2)
DEF['bush0'] = lambda: plants.bush(2, .9, .8, 1.1, 5200, .07); DEF['hedge'] = lambda: plants.bush(5, 1.2, .30, .85, 7000, .05, box=True); DEF['lawn'] = lambda: plants.lawn(1, 1100, .075)
@d
def rosebush():
    """a standard rose: stem, round head of leaves, thirty flowers; 1.7 high"""
    g = np.random.default_rng(8); o = Mesh(); o.tube([(0, 0, 0), (.01, 0, .5), (0, .01, 1.05)], .016, 'bark', 8); b = plants.bush(9, .42, .42, .72, 2600, .055); o.add(b, T(0, 0, .95)); r = Mesh(); n = 13
    for i in range(n):
        f = i / (n - 1); h = .055 - .03 * f; a0 = i * 2.4; L = .035 + .03 * f; t = np.linspace(0, 1, 4); q = np.linspace(-1, 1, 5); lean = np.radians(5 + 62 * f); P = np.stack([np.stack([(.006 + .03 * f + L * x * np.sin(lean)) * np.cos(a0 + q * .75), (.006 + .03 * f + L * x * np.sin(lean)) * np.sin(a0 + q * .75), h * .3 + L * x * np.cos(lean) - .008 * f * q * q], 1) for x in t]); m = tk.surf(P, 'leaf'); v = conv(m); v.m = [np.full(len(v.i[0]), mid('petal'))]; v.c = [np.broadcast_to(np.ones(3) * (.6 + .5 * f), v.v[0].shape)]; r.add(v)
    for i in range(30): d_ = unit(g.normal(0, 1, 3) * (1, 1, .8) + (0, 0, .35)); p = np.array((0, 0, 1.28)) + d_ * (.44, .44, .40); u = unit(np.cross(d_, X + .01)); o.add(r, mat(np.stack([u, np.cross(d_, u), d_], 1) * g.uniform(.9, 1.35), p))
    return o
