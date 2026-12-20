"""python story.py    196 seconds, 24 times a second -> data/track.bin, data/story.json, data/events.json
One clock W(tau) rules the kitchen: the door opens, a hand takes a carton, the man grows small and walks in, the door shuts. The film lives through it twice, then faster and faster."""
import json, numpy as np; from scipy.interpolate import PchipInterpolator as Pc; from scipy.ndimage import gaussian_filter1d as gs; from dim import *
FPS = 24; END = 197.6; T0, T1 = -14, 200; T = np.arange(T0 * FPS, T1 * FPS + 1) / FPS; N = len(T); L_ = 62.; TW = 13.; DROP_T = 9.5; FALL = 193.; BACK = FALL - DROP_T
sm = lambda a, b, x: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def keys(K, s=.2, t=T): k = np.array(K, float); q = np.clip(t, k[0, 0], k[-1, 0]); o = np.stack([Pc(k[:, 0], k[:, i])(q) for i in range(1, k.shape[1])], 1); return gs(o, s * FPS, axis=0, mode='nearest') if s else o
def noise(seed, hz, n=N):
    g = np.random.default_rng(seed); x = np.zeros(n); t = np.arange(n) / FPS
    for k, f in enumerate(hz): x += np.sin(2 * np.pi * (f * t + g.random())) * (1 / (1 + k * .55)) * g.uniform(.7, 1.2)
    return x / len(hz) ** .5
eye = lambda x, y, z: (x, y, z)
# ------------------------------------------------ 1  in the body of a man: corridor, kitchen, refrigerator, through the gap
P0 = np.array([5., -112., 74.]); Q = np.array([1.2, 24.5, 1.66]); SH = (24.6, 37.4)
big = keys([(-14, 0, -3360, 126), (0, 2, -1640, 126), (3, -6, -1290, 126), (7, 3, -800, 126), (9.5, 4, -505, 126), (11.2, 12, -330, 126), (12.4, 10, -205, 124), (13.6, 14, -158, 118), (16.2, 7, -150, 112), (18.2, 5, -134, 98), (21., 4, -120, 84), (23.4, *P0), (40, *P0)], .30)
u = np.clip((T - SH[0]) / (SH[1] - SH[0]), 0, 1); u = u * u * (3 - 2 * u) * .35 + u * .65; u = gs(u, 10, mode='nearest'); size = 150. ** (1 - u); sh = Q + (P0 - Q) * ((size - 1) / 149)[:, None] ** 1.0
# ------------------------------------------------ 2  on the shelf (z is the height over the glass)
walk = keys([(37.4, *Q), (39, 1.0, 25.4, 1.64), (42, .2, 30, 1.64), (46, -.4, 37.5, 1.64), (49.5, -1.2, 43.4, 1.62), (52.5, -1.6, 46.6, 1.60), (55, -.6, 51, 1.64), (59, .6, 57.5, 1.64), (63, .2, 65, 1.64), (66.5, -.6, 70.6, 1.64), (71, -.4, 76.6, 1.64), (74.5, -.2, 81.5, 1.64), (77, .0, 83.6, 1.62), (84, .4, 85.4, 1.58), (88, .5, 88, 1.62), (91.5, .2, 93.5, 1.64), (95, -.4, 101, 1.64), (100, -.6, 112.5, 1.64), (105, .2, 128, 1.62), (110, .4, 150, 1.58), (114, -.3, 178, 1.5), (117.5, -1.4, 212, 1.42), (120.5, -2.4, 243, 1.35), (123.5, -3.2, 267, 1.6), (125.5, -4.2, 281, 4.6)], .32)
g = lambda p: np.array([p[0], p[1], float(sag(p[0], p[1])) + p[2]]); shelf = np.array([g(p) for p in walk])
# the fall: round the hole and in.  r in rs, angle about the axis, height
rr = np.exp(keys([(124.6, np.log(13.4)), (127, np.log(9.6)), (130, np.log(6.2)), (133, np.log(4.0)), (136, np.log(2.5)), (138.5, np.log(1.6)), (140.5, np.log(1.14)), (142, np.log(1.022)), (143, np.log(1.016))], .25)[:, 0]); an = keys([(124.6, -96), (127, -88), (130, -60), (133, -18), (136, 38), (138.5, 96), (141, 150), (143, 170)], .3)[:, 0]; hh = keys([(124.6, -.62), (127, -.30), (129.5, .20), (133, .34), (137, .26), (141, .10), (143, .05)], .3)[:, 0]
a_ = np.radians(an); fall = HOLE + RS * rr[:, None] * np.stack([np.cos(a_) * np.cos(hh), np.sin(a_) * np.cos(hh), np.sin(hh)], 1)
pos = np.where((T < 23.9)[:, None], big, np.where((T < 38.4)[:, None], sh, shelf)); w = sm(23.6, 24.8, T)[:, None]; pos = np.where((T < 25)[:, None], big * (1 - w) + sh * w, pos); w = sm(36.6, 39.2, T)[:, None]; pos = np.where(((T >= 36.6) & (T < 39.2))[:, None], sh * (1 - w) + shelf * w, pos); w = sm(123.6, 127.2, T)[:, None]; pos = np.where((T >= 123.6)[:, None], shelf * (1 - w) + fall * w, pos)
size = np.where(T < 25, 150. * 1 ** T, size); size[T >= 38] = 1.
# ------------------------------------------------ where I look: a heading (0 = into the refrigerator, right is +) and a pitch, or a thing
LOOK = [(-14, 0, -6), (0, 1, -7), (2.5, -3, -5), (5, 2, -8), (8, 0, -9), (9.7, 2, -9), (10.6, 30, -11), (11.9, 31, -14), (12.9, 8, -15), (13.8, 12, -20), (15.6, -2, -20), (17.4, -2, -25), (19, -1, -27), (21, 5, -27), (22.2, 4, -25), (24.4, 0, -27), (28, -.6, -27), (32, -1.2, -23), (35.5, -1.5, -9), (37.6, -1, 6), (39.6, -14, 24), (41.6, -30, 22), (43.4, 4, 13), (45.4, 34, 25), (47.2, 22, 10), (49.2, -34, -30), (51.2, -72, -64), (53.2, -84, -68), (54.6, -60, -40), (56.0, -18, 20), (57.2, 20, 50), (59.2, 60, 34), (61.4, 160, 9), (63.6, 180, 7), (65.6, 188, 6), (66.8, 180, 6), (68.4, 120, 2), (70.2, 14, 4), (72, -28, 10), (73.8, -6, 2), (75.2, 64, 6), (76.4, 168, 8), (79, 178, 13), (81.5, 176, 18), (83.4, 180, 16), (85.4, 183, 12), (88, 179, 3), (91.6, 180, 2), (94, 172, 1), (95.4, 88, 1), (97, 6, 2), (100, 0, 3), (104, 2, 2), (108, -2, 0), (112, 2, -4), (115.2, 6, -7), (117, 72, -2), (118.4, 172, 7), (121.2, 186, 11), (122.4, 250, 4), (123.8, 344, 10), (125.5, 362, 22)]
lk = keys(LOOK, .26); yaw, pit = np.radians(lk[:, 0]), np.radians(lk[:, 1]); F = np.stack([np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), np.sin(pit)], 1); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# in the fall the eye holds the hole, then turns to what it leaves
toh = unit(HOLE - pos); tang = unit(np.cross(np.array([.1, -.1, 1.]), toh)); out = unit(np.array([0, 60, 20.]) - pos)
def slerp(a, b, k):
    k = np.asarray(k, float)[:, None]; c = np.clip((a * b).sum(1, keepdims=True), -.9995, .9995); o = np.arccos(c); return unit(np.sin((1 - k) * o) / np.sin(o) * a + np.sin(k * o) / np.sin(o) * b)
lead = unit(toh + tang * .34 + np.array([0, 0, .05])); F = slerp(F, lead, sm(124.2, 127.6, T)); F = slerp(F, unit(out + tang * .03), sm(134.2, 137.6, T))
UP = np.tile([0, 0, 1.], (N, 1)); rollk = keys([(0, 0), (112, 0), (117, 5), (121, -7), (125, 6), (129, 22), (133, 46), (137, 30), (141, 12)], .5)[:, 0]
# ------------------------------------------------ 3  the lattice, in its own measure, and the drop
LD = keys([(141.6, np.log(4.12)), (143, np.log(5.2)), (145, np.log(14)), (147, np.log(44)), (149, np.log(116)), (151, np.log(246)), (152.6, np.log(410)), (154.4, np.log(760)), (157, np.log(1900)), (160, np.log(6000)), (163.5, np.log(26000)), (167, np.log(125000)), (169.5, np.log(292000)), (171.5, np.log(620000)), (174, np.log(1.35e6)), (178, np.log(1.95e6)), (186, np.log(2.05e6)), (191, np.log(1.75e6)), (193, np.log(1.70e6)), (200, np.log(1.70e6))], .5)[:, 0]
KAP = .40 / 230448; X_ = 1.25; XT = np.array([[1, 0, 0], [0, np.cos(X_), -np.sin(X_)], [0, np.sin(X_), np.cos(X_)]]); toL = lambda v: np.asarray(v, float) @ XT
E0 = np.array([0, -1, .045]); Dk = [(141, E0), (152.6, E0), (155.4, [.156, -1, .675]), (158.6, [.057, -.997, .949]), (161.8, [.30, -.80, .95]), (165.5, [.30, -.35, 1.]), (169.5, toL([.30, .95, .10])), (174, toL([.42, .90, -.02])), (180, toL([.36, .93, -.06])), (187, toL([.33, .94, -.03])), (200, toL([.33, .94, -.03]))]; dk = unit(keys([(t, *unit(np.array(d, float))) for t, d in Dk], .5)); Uk = unit(keys([(t, *unit(np.array(d, float))) for t, d in [(141, [.25, 0, 1]), (150, [0, 0, 1]), (158, [-.12, .2, 1]), (163, [-.3, .6, .6]), (168, toL([0, -.1, 1])), (200, toL([0, 0, 1]))]], .6))
CL = np.array([0, 330., 84.]); ck = 1 - sm(np.log(700), np.log(9000), LD); lp = CL * ck[:, None] + dk * np.exp(LD)[:, None]; lat = (T >= 142.) & (T < 400)
Fl = -dk; inX = np.exp(LD) * KAP
# ------------------------------------------------ the clock of the kitchen
rate = keys([(84.6, 1), (86, 2.6), (87.6, 6.2), (91.0, 6.6), (92.4, 3.2), (96.4, 3.2), (98.5, 9), (104, 20), (111, 48), (117, 96), (124, 120), (138, 135), (142, 135)], .12)[:, 0]; rate = np.where(T < 84.6, 1., rate); rate = np.where(T > 142, 1., rate); tau = np.cumsum(rate) / FPS; tau -= np.interp(TW, T, tau); tau = np.where(T >= 141.9, 30 + (T - 142) * 0, tau); ph = np.where(T < TW, 0., np.mod(tau, L_)); DOORA = .085
def door_at(h, e=53.2): return DOORA + (1.82 - DOORA) * (sm(.9, 3.3, h) - sm(e - 2.6, e, h)) - DOORA * sm(e - .6, e, h) + DOORA * sm(61., 61.9, h)
door = np.where(T > 96.9, door_at(ph, 21.), door_at(ph)); door = np.where(T >= 142, np.where(T < 159.8, 1.82, .10), door); bulb = np.where(door > .02, 1., 0.) ; w_ = sm(134., 136.4, T) * (T < 142); door = door * (1 - w_) + w_ * (1.35 + .04 * np.sin(T * 9)); bulb = bulb * (1 - w_) + w_; bulb = np.where(T >= 142, np.where(T < 159.8, 1., .9), bulb)
hi = T > 97; k_ = np.exp(-np.arange(0, 12) / 2.2); bulb = np.convolve(bulb, k_ / k_.sum())[:N]      # a filament takes a moment
# ---- the hand: what it holds, in the space of the world (model fingers -y, palm +x, thumb -z)
PC, PB = np.array([7.5, 13.7, 0.]), np.array([3.5, 12.6, 0.])                                      # the hollow of the hand round a carton and round a bar
def rot(ax, a): c, s = np.cos(a), np.sin(a); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
def hand(c, rx=0., ry=0., rz=0., cup=PC): R = rot('z', rz) @ rot('x', rx) @ rot('y', ry); M = np.zeros((3, 4)); M[:, :3] = R; M[:, 3] = np.asarray(c) - M[:, :3] @ cup; return M
CAR = np.array([4.2, 15.5, 16.5]); hk = np.array([(0., 16, -92, 2, .62, .12, -.42), (.45, 38, -52, 26, .44, .06, -.46), (.95, 44.6, -32.6, 33, .30, 0, -.50)])
REACH = [(4.2, -14, -118, -8, .40, .0, -.20), (4.9, -8, -66, 12, .30, .0, -.16), (5.5, -3.0, -8, 17.5, .20, .0, -.06), (6.0, 1.6, 12.6, 17, .12, .0, .03), (6.45, *CAR, .10, .0, .07), (6.9, *CAR, .10, .0, .07), (7.35, 4.4, 14.6, 20.4, .13, .02, .05), (8.1, 5.5, -10, 22, .20, .04, .0), (8.9, 12, -52, 6, .34, .08, -.10), (9.8, 26, -96, -34, .55, .14, -.3), (10.4, 36, -130, -62, .65, .14, -.4)]
rk = np.array(REACH); RK = Pc(rk[:, 0], rk[:, 1:]); HK = Pc(hk[:, 0], hk[:, 1:]); dk_ = lambda th: rot('z', -th); HG = np.array([HINGE[0], HINGE[1], 0.])
def hand_at(h):
    if h < .9: return hand(*(lambda q: (q[:3], *q[3:]))(HK(max(h, 0))), cup=PB)
    if h < 3.7:                                                                                        # it goes with the handle
        M = hand(hk[-1, 1:4], *hk[-1, 4:], cup=PB); th = float(door_at(h)) - DOORA; R = dk_(th * (1 if h < 2.4 else 1)); k = float(sm(2.5, 3.6, h)); M2 = np.zeros((3, 4)); M2[:, :3] = R @ M[:, :3]; M2[:, 3] = R @ (M[:, 3] - HG) + HG + np.array([-30, -120, -20]) * k; return M2
    if 4.2 <= h <= 10.4: q = RK(h); return hand(q[:3], *q[3:])
    return None
GRIP = hand(CAR, *rk[5, 4:]); inv = lambda M: np.vstack([M, [0, 0, 0, 1]]); GI = np.linalg.inv(inv(GRIP)); HANDM = np.zeros((N, 12)); G1, G2 = np.zeros(N), np.zeros(N); HON = np.zeros(N); TAK = np.tile(np.eye(4)[:3].ravel(), (N, 1)); TON = np.zeros(N)
for i in range(N):
    h = ph[i]
    if T[i] < TW - 1.2 or T[i] >= 142: continue
    if T[i] < TW: h = 0.
    if rate[i] < 14:
        M = hand_at(T[i] - TW if T[i] < TW + 60 else h)
        if M is not None and T[i] >= TW: HANDM[i] = M.ravel(); HON[i] = 1; hh = T[i] - TW if T[i] < TW + 60 else h; G1[i] = sm(5.75, 6.4, hh); G2[i] = sm(.55, .95, hh) - sm(2.45, 2.9, hh)
    if h > 10.4: TON[i] = 2
    elif h > 6.9: M = hand_at(h); TAK[i] = (inv(M) @ GI)[:3].ravel(); TON[i] = 1
TON[T >= 142] = 2; TON[T < TW] = 0
# ---- the other me: on the shelf a loop earlier or later, in the kitchen as a giant
MAN = np.zeros((N, 8)); MAND = np.zeros((N, 4)); MON = np.zeros(N); bob0 = None; stepf = np.r_[0, np.linalg.norm(np.diff(pos, axis=0), axis=1)] / size; cad = np.clip(stepf * FPS, 0, 2.2); onfoot = (T < 24.6) | ((T > 38) & (T < 113)); gait = np.cumsum(np.where(onfoot, np.interp(cad, [0, .08, .5, 1.6, 2.3], [0, .35, 1.25, 1.95, 2.3]), 0)) / FPS      # steps
def pose_of(t): return np.interp(t, T, gait) * 12.5
def me(t):
    p = np.array([np.interp(t, T, pos[:, k]) for k in range(3)]); s = float(np.interp(t, T, size)); y = float(np.interp(t, T, yaw)); f = np.array([np.interp(t, T, F[:, k]) for k in range(3)]); sp = float(np.interp(t, T, cad)); return p, s, y, f, sp
for i in range(N):
    t = T[i]; lit = 1.
    if 13.5 < t < 23.8: q = t + L_; hide = False
    elif 75. <= t < 97.: q = TW + ph[i]; hide = q > TW + 53.4
    elif 116.5 < t < 122.6: q = TW + ph[i]; hide = q > TW + 53.4
    elif 170. <= t <= FALL + 4: q = t - BACK; hide = False
    else: continue
    if hide: continue
    p, s, y, f, sp = me(q); b = min(abs(y), .6) * np.sign(y) if s > 100 else y; c, n_ = np.cos(-b), np.sin(-b); off = np.array([.035, .27, 1.63]) * s; foot = p - np.array([c * off[0] - n_ * off[1], n_ * off[0] + c * off[1], off[2]])
    if s < 1.5: foot[2] = float(sag(foot[0], foot[1]))
    elif s > 149.9 and t > 160: foot[2] = FLOOR
    ps = pose_of(q); MAN[i] = [*foot, -b, ps, s / 150 if s > 1.5 else s / 150, 1., float(sp <= .30)]; MAND[i] = [*f, 1]; MON[i] = 1
for a_, b_ in zip(*[np.flatnonzero(np.diff(np.r_[0, MON, 0]) == k) for k in (1, -1)]): q_ = gs(MAN[a_:b_, 7], 4.5, mode='nearest'); MAN[a_:b_, 7] = q_ * q_ * (3 - 2 * q_)
MAN[:, 6] = np.where((T > 13) & (T < 24), .8, np.where(T > 160, 1.1, 1.))
# ------------------------------------------------ hand held
amp = keys([(0, 1), (13, .9), (23, .8), (26, .35), (36, .35), (39, 1), (76, 1), (78, 1.6), (84, 1.3), (96, 1), (112, 1.5), (122, 1.6), (127, .6), (134, .25), (141, .05), (142, 0), (200, 0)], .3)[:, 0]; nz = [noise(40 + k, (.23, .41, .83, 1.7, 3.1)) for k in range(6)]; st_ = np.pi * gait; wk = np.clip(cad / 1.1, 0, 1.15) * onfoot; R_ = unit(np.cross(F, UP)); Up = np.cross(R_, F)
ev_ = {'boom': TW + 53.1, 'boom2': None}; jolt = np.zeros(N)
for t0, a in ((TW + 53.15, 1.), (75.4, .5), (76.6, .8), (79.0, .5), (81.4, 1.), (81.9, .8), (92.6, .9)): d = np.clip(T - t0, 0, 9); jolt += (T >= t0) * a * np.exp(-d / .22) * np.sin(d * 2 * np.pi * 5.2)
pos = pos + size[:, None] * (np.abs(np.sin(st_))[:, None] * np.array([0, 0, .030]) * wk[:, None] + R_ * (np.sin(st_) * .016 * wk)[:, None] + np.stack(nz[:3], 1) * .006 * amp[:, None]) + jolt[:, None] * np.array([0, 0, .03])
dy = np.radians(.50 * nz[3] + .32 * np.sin(st_) * wk) * amp; dp = np.radians(.42 * nz[4] + .34 * np.sin(2 * st_ + .6) * wk) * amp + np.radians(1.0) * jolt; F = unit(F + R_ * dy[:, None] + Up * dp[:, None]); R_ = unit(np.cross(F, UP)); Up = np.cross(R_, F); ro = np.radians(.55 * nz[5] + .5 * np.sin(st_) * wk) * amp + np.radians(rollk); Up = Up * np.cos(ro)[:, None] + R_ * np.sin(ro)[:, None]
nl = np.radians(.10) * np.stack([nz[3], nz[4], nz[5]], 1); Rl = unit(np.cross(Fl, Uk)); Ul = np.cross(Rl, Fl); Fl = unit(Fl + Rl * nl[:, :1] + Ul * nl[:, 1:2]); Rl = unit(np.cross(Fl, Uk)); Ul = np.cross(Rl, Fl); F = np.where(lat[:, None], Fl, F); Up = np.where(lat[:, None], Ul, Up)
# ------------------------------------------------ lens
fov = keys([(0, 64), (9, 64), (11.2, 50), (12.6, 62), (16, 66), (19, 62), (24, 60), (31, 70), (37, 78), (43, 74), (50, 62), (57, 70), (62, 62), (70, 70), (77, 64), (81, 62), (86, 56), (91, 46), (93, 60), (98, 66), (106, 60), (112, 64), (118, 60), (122, 70), (127, 74), (134, 78), (139, 74), (141.9, 70), (142.1, 58), (150, 62), (160, 64), (168, 58), (173, 46), (180, 34), (187, 30), (192, 29), (200, 29)], .4)[:, 0]
foc = np.zeros(N); foc[lat] = np.clip(np.exp(LD[lat]), 1.2, None) * 1.0; m = (T >= 150) & (T < 161); foc[m] = np.exp(LD[m]) * .9
dr = (T >= 170.5); foc[dr] = np.exp(LD[dr]) - keys([(170, 0), (174, .0), (179, .55 / KAP), (200, .58 / KAP)], .5)[dr, 0]
u_ = sm(192.9, 194.3, T); man_d = 1. / KAP * np.linalg.norm(np.array([200, 62, 62.]) - np.array([-3, -546, -60.])); foc = np.where((T >= 188) & (u_ > 0), np.exp(np.log(np.maximum(foc, 1)) * (1 - u_) + np.log(man_d) * u_), foc); ap = .0020 * size; ap = np.where(lat, np.exp(LD) * keys([(142, .004), (149, .010), (156, .006), (165, .005), (170, .010), (176, .012), (192.6, .012), (194, .016), (200, .016)], .5)[:, 0], ap)
disc = keys([(0, 0), (66.6, 0), (72, .012), (75.8, .012), (76.4, 0), (84, 0), (92.6, .0), (95, .05), (99, .30), (104, .8), (108, 1), (200, 1)], .2)[:, 0]; disc = np.where(T >= 159.8, 0, disc)
hall = keys([(0, 1), (74, 1), (76.5, 2.2), (92, 2.2), (95, 1), (200, 1)], .3)[:, 0]; town = keys([(0, 1), (66, 1), (66.4, .25), (66.9, 1.), (69, 1.), (75, 1), (104, .9), (118, .5), (126, .3), (200, .3)], .04)[:, 0]
torch = keys([(0, .55), (13, .55), (24, .6), (30, .8), (38, .6), (66, .6), (67.4, 1), (76.4, 1), (77.6, .5), (92, .5), (93, 1), (104, .8), (110, .35), (118, .5), (124, 0), (200, 0)], .1)[:, 0]
kit = keys([(142, 0), (160.5, 0), (165, .10), (168.5, .45), (171, 1), (200, 1)], .3)[:, 0]; tl = T - FALL; neck = np.where(T < FALL - .9, .30, .30 - .24 * np.clip((tl + .9) / .9, 0, 1) ** 2); neck = np.where(T >= FALL, 0, neck); fl = np.clip(tl, 0, 9); dz = .10 * np.clip((tl + 2.2) / 2.2, 0, 1) ** 2 + 735 * fl ** 2 * .12; wob = .035 * np.sin(T * 2 * np.pi * .9) * (T < FALL) + (T >= FALL) * .20 * np.exp(-fl / .2) * np.cos(fl * 2 * np.pi * 7)
hall = np.where((T >= 142) & (T < 159.8), 0., hall); night = np.where((T >= 142) & (T < 159.8), .45, 1.); ev = keys([(0, 0), (13, 0), (38, 0), (66, 0), (66.4, -.5), (76, -.4), (77, 0), (92, -.4), (104, 0), (126, 0), (130, -1.2), (132, -2.2), (135.2, -2.4), (137, -1.0), (138.2, 1.5), (140.8, 1.5), (142.4, -2.4), (146, -2.2), (148.6, -.6), (151, 0), (200, 0)], .2)[:, 0]
CH = {}; K = [pos, F, Up, np.radians(fov)[:, None], foc[:, None], ap[:, None]]; nk = 12
def put(n, a): global nk; a = np.asarray(a, float).reshape(N, -1); CH[n] = nk; K.append(a); nk += a.shape[1]
ST = dict(g1=G1, g2=G2, door=door, bulb=bulb, hall=hall, night=night, disc=disc, town=town, torch=torch, size=size, spin=np.cumsum(keys([(0, 1), (126, 1), (141, 3)], .2)[:, 0]) / FPS, lat=((T >= 142) & (inX < .575)) * 1., drop=((T >= 142) & (inX >= .575)) * 1., neck=neck, dropz=dz, wob=wob, kit=kit, lhole=lat * 1., fog=keys([(0, 1), (200, 1)], 0)[:, 0])
for n, a in ST.items(): put(n, a)
put('ev', ev); put('hand', HANDM); put('handon', HON); put('taken', TAK); put('takenon', TON); put('man', MAN); put('mand', MAND); put('manon', MON); put('laton', lat * 1.); put('lp', lp); TRK = np.hstack(K).astype('<f4'); assert np.isfinite(TRK).all(); TRK.tofile('data/track.bin')
json.dump(dict(black=FALL + 2.45, plink=FALL + .36, drop=DROP_T, drop_anim=DROP_T - .0, fall=FALL, fps=FPS, t0=T0, n=N, end=END, keys=nk, ch=CH, states=list(ST)), open('data/story.json', 'w')); np.savez('data/story.npz', T=T, pos=pos, F=F, size=size, gait=gait, cad=cad, onfoot=onfoot, door=door, bulb=bulb, ph=ph, tau=tau, rate=rate, disc=disc, r=np.linalg.norm(pos - HOLE, axis=1) / RS, LD=LD, HON=HON, TON=TON)
print(N, 'keys', nk, '| door shuts at', TW + 53.2, '| loops', np.round(T[1:][np.diff(ph) < -1], 2)); sp = np.linalg.norm(np.diff(pos, axis=0), axis=1) * FPS / size[1:]; print('fastest on foot', sp[(T[1:] < 108) & onfoot[1:]].max().round(2), 'at', T[1:][np.argmax(np.where((T[1:] < 108) & onfoot[1:], sp, 0))]); print('leaves the drop at', T[np.argmax(inX >= .575)], 'man at drop', MAN[np.argmin(abs(T - FALL))][:3].round())
