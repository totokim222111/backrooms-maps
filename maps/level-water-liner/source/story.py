"""python story.py    nine minutes, 24 times a second -> data/track.bin data/objs.bin data/story.json data/story.npz
Everything is told in the frame of the ship. phi: how far she has rolled. The eye, the water and whoever stands on it keep to the true level."""
import json, numpy as np; from scipy.interpolate import PchipInterpolator as Pc; from scipy.ndimage import gaussian_filter1d as gs; from dim import *
END = 550.5; N = int(END * FPS) + 1; T = np.arange(N) / FPS; R = np.radians
sm = lambda a, b, x=None: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(np.clip(((T if x is None else np.asarray(x, float)) - a) / (b - a), 0, 1))
def keys(K, s=.25, t=T): k = np.array(K, float); q = np.clip(t, k[0, 0], k[-1, 0]); o = np.stack([Pc(k[:, 0], k[:, i])(q) for i in range(1, k.shape[1])], 1); return gs(o, s * FPS, axis=0, mode='nearest') if s else o
def noise(seed, hz):
    g = np.random.default_rng(seed); x = np.zeros(N)
    for k, f in enumerate(hz): x += np.sin(2 * np.pi * (f * T + g.random())) * (1 / (1 + k * .55)) * g.uniform(.7, 1.2)
    return x / len(hz) ** .5
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
OFF0, OFF1 = 537., 547.2; late_ = lambda t: (t >= SWAP) * 1.; SWAP = 441.0; FALL = 301.6; HITW = FALL + 2.08; DRY = 456.2                                 # which ship is ours; the hatch gives way; the water; the glass of the second ship
# ------------------------------------------------ the roll
ROLL = [(0, 14), (4.5, 16.5), (17, -7.5), (29, 14), (41, -21), (53, 28), (65, -34), (77, 35), (90, -35), (102.5, 35), (114.5, -34), (124.5, 8.6), (127.5, 9.2), (137, 17.5), (144, 34), (156, -31), (168, 33), (180, -32), (192, 32), (203, -30), (214, 30), (226, -27), (238, 27), (242, 27), (250, 42), (259, 64), (269, 90), (311, 90), (345, 180), (SWAP - 1 / FPS, 180), (600, 180)]
phi = keys(ROLL, .55)[:, 0]; phi += .35 * noise(1, (.11, .19, .31)) * (T < 245); phi = np.where(T >= SWAP, 0., np.where(T > SWAP - 3, 180., phi))
tilt = np.where(T >= SWAP, keys([(SWAP, 35), (466, 35), (490, 32), (530, 35), (536, 35), (552, 32)], 0)[:, 0], 0.); PH = R(phi); TL = R(tilt); S_, C_ = np.sin(PH), np.cos(PH); O_ = np.zeros(N)
U = np.stack([-S_, O_, C_], 1); E1 = np.stack([C_, O_, S_], 1); EY = np.tile([0., 1, 0], (N, 1)); dphi = np.gradient(PH) * FPS; dphi[abs(T - SWAP) < .2] = 0
level = lambda s, y, h: E1 * np.asarray(s)[:, None] + EY * np.asarray(y)[:, None] + U * np.asarray(h)[:, None]
# ------------------------------------------------ the water shut in the corridors keeps its volume
def solve(ph, w, h, area):
    """level (along up) of water of that area in a box w wide and h high whose corner 0,0 is the floor on the port side"""
    x, z = np.meshgrid((np.arange(90) + .5) / 90 * w, (np.arange(60) + .5) / 60 * h); q = np.sort((-np.sin(ph) * x + np.cos(ph) * z).ravel()); return q[min(int(area / (w * h) * len(q)), len(q) - 1)]
g_ = np.radians(np.arange(-40, 96, 1.)); ws = np.array([solve(p, 2.2, 2.5, .62) for p in g_]); wx = np.array([solve(p, 49.6, 2.5, 7.5) for p in g_]); pc = np.clip(PH, g_[0], g_[-1])
wS = np.interp(pc, g_, ws) + (U * np.array([CX0, 0, CZ])).sum(1); wX = np.interp(pc, g_, wx) + (U * np.array([-CX1, 0, CZ])).sum(1); k = sm(209, 214.5); wb = wS * (1 - k) + wX * k
wb = np.where((T < 118) | (T > 306), -99., wb)
# ------------------------------------------------ where I am.  A: on the bed
bs = keys([(0, -11.7), (11.5, -11.7), (14.5, -11.4), (20, -8.6), (25, -5.4), (33, -1.6), (46, .9), (60, -.8), (67, .1), (71.5, 1.5), (75, 3.1), (78, 3.6), (84, 3.4), (600, 3.4)], .8)[:, 0]
by = keys([(0, 31.), (12.5, 31), (16, 31.7), (24, 35.2), (40, 47.5), (60, 65), (76, 78.6), (83, 83.4), (600, 83.4)], .9)[:, 0]
kk = gs(sm(12.4, 15.0), 5)[:, None]; bh = -.10 + .035 * noise(5, (.16, .29, .47)) * sm(12, 15); deck0 = np.stack([np.full(N, -11.7), by, np.full(N, DECK)], 1)
bed = deck0 * (1 - kk) + level(bs, by, bh) * kk; bup = unit(np.array([0, 0, 1.]) * (1 - kk) + (U + E1 * (.030 * noise(6, (.21, .37)))[:, None]) * kk)
g1 = int(82.6 * FPS); bed[(by > 79.8) & (T > 74), 2] = np.maximum(bed[(by > 79.8) & (T > 74), 2], DECK + .01); bed[g1:] = bed[g1]; k = sm(82.0, 82.75)[:, None]; bup = unit(bup * (1 - k) + np.array([0, 0, 1.]) * k); A = bed + bup * .80 + EY * -.34                    # past the diving board on the low side, then the water leaves it on the deck
# B: on foot through the ship.  the soles, in the ship
low = np.sin(np.clip(PH, -np.pi / 2, np.pi / 2))
FT = [(80, 3.2, 83.1), (82.6, 3.15, 84.3), (84.4, 2.9, 85.7), (92.4, .5, 94.), (94.2, .4, 95.6), (100, .6, 96.2), (103.4, 2., 96.4), (107.5, 10.5, 97.4), (110.6, 17.6, 95.2), (113.5, 18.0, 90.2), (118.5, 17.5, 83.6), (121.5, 17.8, 79.8), (124.6, 19.4, 76.2), (126.6, 21.4, 75.42), (128.3, 23.3, 75.4), (130.4, 23.75, 75.36), (133, 23.55, 75.4), (144.5, 23.52, 75.38), (150.5, 23.7, 71.), (158, 23.7, 62.6), (164, 23.7, 57.6), (172.5, 23.7, 48.6), (175.5, 23.8, 46.7), (188.5, 23.8, 46.3), (191, 23.7, 43.4), (200, 23.7, 25.6), (208.5, 23.7, 5.6), (212.6, 23.6, -2.2), (214.6, 22.3, -3.45), (217, 19.4, -3.5), (226, 5.4, -3.5), (234, -4.6, -3.5), (243, -16.6, -3.5), (249.5, -22.4, -3.4), (253.5, -23.5, -2.4), (600, -23.5, -2.4)]
f2 = keys(FT, .30); inc = sm(127, 129) * (1 - sm(212, 214.5)); f2[:, 0] += .80 * low * inc; stairz = lambda y: gs(DECK + np.clip((y - 86) / 8, 0, 1) * 3.7, 4); ft = np.stack([f2[:, 0], f2[:, 1], np.where(T < 100, stairz(f2[:, 1]), 4.)], 1)
high = keys([(0, 1.60), (127, 1.60), (131, 1.50), (600, 1.50)], .4)[:, 0]; Bp = ft + U * high[:, None]
# C: along the port corridor, over the corner on to the wall
w9 = sm(250, 266); fy = keys([(248, -3.2), (253.5, -2.2), (258, -.9), (263.5, -.7), (266.5, .6), (272, 3.4), (279, 9.9), (282.4, 12.55), (286.6, 12.8), (288.4, 13.1), (293, 20.8), (296.4, 26.6), (298.6, 28.25), (300.6, 28.38), (600, 28.4)], .35)[:, 0]
fc = np.stack([-23.55 + w9 * .95, fy, 4. + 1.46 * sm(256, 268)], 1); Cp = fc + U * keys([(240, 1.5), (258, 1.42), (270, 1.52), (281, 1.52), (283.6, .82), (286.6, .82), (288.8, 1.5), (295.6, 1.5), (298.4, .82), (300.9, .82), (601, .95)], .4)[:, :1]
def join_(a, b, t0, t1): k = sm(t0, t1)[:, None]; return a * (1 - k) + b * k
pos = join_(A, Bp, 80.2, 82.8); pos = join_(pos, Cp, 249.2, 253.4)
# D: the fall, and in the water. level coordinates s y h
tf = np.clip(T - FALL, 0, 99); dr = np.where(tf < 2.08, 4.9 * tf ** 2, 21.2 + 6.2 * (1 - np.exp(-(tf - 2.08) / .55))); p0 = Cp[int(FALL * FPS)]; h0 = -p0[0]; D_ = level(np.full(N, 5.46), 28.4 + .2 * sm(FALL, FALL + 1.2), h0 - dr)
Wl = keys([(303, 5.46, 28.6, -4.), (305.5, 5.4, 28.6, -5.4), (309, 5.0, 28.9, -5.6), (316, 4.4, 30.4, -5.4), (326, 3.2, 33.6, -6.4), (337, 1.6, 38.6, -8.2), (346, .9, 43.4, -11.2), (353, 1.2, 48.2, -16.4), (359, 1.2, 52.4, -18.2), (365, 1.2, 56.2, -16.), (373, 1.2, 60.2, -9.4), (381, 1.0, 61.8, -3.2), (384.6, .8, 62.2, .22), (387, .7, 62.3, .30), (403, .4, 63.0, .30), (406, .3, 63.2, -1.2), (412, .5, 63.8, -6.), (420, 1.2, 64.4, -13.), (430, 1.75, 64.4, -21.4), (438, 1.75, 63.6, -30.4), (SWAP, 1.75, 63.2, -34.4), (460, 1.75, 62, -50)], .45)
pos = np.where((T >= FALL)[:, None], join_(D_, level(*Wl.T), HITW + .25, HITW + 2.4), pos)
# E: the second ship, dry and level. her own frame
Ek = keys([(438, 1.75, 63.6, 48.), (SWAP, 1.75, 63.2, 45.), (448, 1.75, 62.8, 40.2), (453.5, 1.75, 62.6, 36.), (DRY, 1.75, 62.6, 33.7), (459.5, 1.6, 62.8, 29.6), (464, 1.1, 64.0, 22.6), (468.5, -.2, 67.4, 14.), (473, -3.2, 73., 6.4), (476.4, -5.6, 79.4, 2.2), (478.4, -5.2, 82.4, 1.92)], .4)
Ef = keys([(476, -5.4, 80.6), (478.6, -5.0, 82.8), (481.6, -2.4, 85.7), (488.6, -.6, 94.), (492.4, -.2, 101.), (494.6, 0, 104.6), (499, .3, 111.), (504.6, .3, 119.4), (507.6, .1, 122.8), (511, .9, 129.), (514.6, 1.5, 134.5), (521.4, 1.6, 134.6), (525, -1.0, 132.4), (527.6, -2.7, 130.86), (600, -2.7, 130.86)], .35)
Ep = np.stack([Ef[:, 0], Ef[:, 1], stairz(Ef[:, 1]) + keys([(0, 1.6), (526.8, 1.6), (529.4, .78), (600, .78)], .3)[:, 0]], 1); Es = join_(Ek, Ep, 476.2, 479.0); pos = np.where((T >= SWAP)[:, None], Es, pos)
# ------------------------------------------------ where I look: heading in the true level (0 aft, + to starboard), pitch.  after the swap: the same in the second ship
LOOK = [(0, 34, 26), (2.2, 30, 20), (4.6, 24, 1), (6.4, 30, -13), (9., 40, -16), (11.8, 58, -9), (14.5, 44, -10), (17.5, 10, 2), (21, -14, 9), (25, 4, 3), (29, 34, 9), (33, 26, 16), (36.5, 0, 34), (39.5, -22, 18), (43, -30, 6), (45.4, 2, 3), (51, 10, 4), (55, 14, 4), (58.5, 22, 3), (62, 36, 2), (66, 70, 0), (68.4, 96, -2), (69.6, 118, 0), (71.6, 172, 2), (73.6, 120, 3), (75.6, 40, 6), (77.6, 8, 8), (80.6, 6, -4), (83, 0, -10), (87, -2, 4), (90.6, 6, 6), (92.6, 60, 3), (94.4, 150, -4), (96.4, 184, -5), (99.5, 178, -3), (102.6, 186, 1), (105, 164, -8), (107.4, 118, -10), (109.6, 128, -9), (111.6, 196, -16), (113.6, 236, -34), (117, 240, -44), (119.6, 226, -36), (121.4, 196, -14), (123, 206, -12), (124.4, 172, -8), (126, 96, -4), (127.8, 88, -4), (129.4, 150, -6), (131.2, 262, -3), (134, 270, 1), (138, 271, 6), (142, 270, 5), (145, 262, 1), (147.4, 196, -6),
 (150, 180, -5), (155, 184, -8), (158.4, 180, -2), (161.2, 60, 0), (163.4, 12, -2), (165.4, 100, -3), (167, 178, -3), (171.6, 180, -4), (173.6, 156, -4), (175.4, 98, -4), (179, 84, -2), (183, 92, 0), (187, 86, 2), (189.4, 130, -4), (191.6, 180, -5), (198, 178, -4), (204, 183, -7), (208.6, 180, -8), (211.4, 200, -9), (213.6, 258, -7), (216, 270, -4), (222, 270, -10), (227, 268, -4), (230.4, 160, 0), (231.8, 92, -5), (233.8, 94, -6), (235.8, 200, -4), (237.4, 268, 2), (243, 270, 5), (248.6, 276, 0), (251, 320, -4), (253.4, 364, -5), (256, 357, 3), (259, 354, 1), (261.4, 374, -28), (263.2, 384, -38), (265.4, 368, -18), (268, 360, -7), (271, 361, -10), (276, 358, -12), (279.6, 360, -30), (282.6, 366, -72), (287.6, 356, -74), (290, 360, -20), (293.6, 362, -12), (296.4, 360, -30), (298.6, 364, -66), (301.4, 362, -76), (302.6, 366, -80), (304.2, 372, -50),
 (306.6, 380, 10), (309.6, 366, 34), (314, 350, 12), (320, 330, 2), (328, 352, 10), (336, 372, 4), (343, 360, -14), (349, 346, -24), (353, 354, -44), (357, 360, -57), (361, 361, -56), (364.6, 370, -28), (367.4, 370, 8), (373, 362, 50), (380, 360, 62), (384.4, 358, 14), (388, 342, 8), (393, 372, 14), (397, 366, 22), (400, 362, -20), (403, 360, -64), (407, 360, -76), (414, 364, -70), (424, 360, -74), (434, 358, -78), (SWAP, 360, -80), (450, 360, -80), (455, 360, -78), (459, 368, -58), (463, 392, -34), (467, 424, -22), (470.5, 392, -10), (474.4, 372, -4), (477.6, 402, 6), (480.6, 404, 7), (483, 366, 2), (487, 360, 5), (491, 359, 1), (497, 360, 1), (501, 362, 1), (506, 360, 0), (509, 348, 3), (512, 370, 4), (514.6, 380, -8), (517.2, 384, -30), (519.8, 370, -33), (521.6, 386, -12), (524, 398, -16), (526.8, 390, -24), (529.4, 394, -14), (535, 394, -12), (537.6, 384, 1), (552, 383, 1)]
lk = keys(LOOK, .30); yaw, pit = R(lk[:, 0]), R(lk[:, 1]); F = E1 * (np.sin(yaw) * np.cos(pit))[:, None] + EY * (np.cos(yaw) * np.cos(pit))[:, None] + U * np.sin(pit)[:, None]
# things that hold the eye
def slerp(a, b, k): k = np.asarray(k, float)[:, None]; c = np.clip((a * b).sum(1, keepdims=True), -.9995, .9995); o = np.arccos(c); return unit(np.sin((1 - k) * o) / np.sin(o) * a + np.sin(k * o) / np.sin(o) * b)
foc = np.zeros(N)
def aim(t0, t1, t2, t3, pt, w=1., focus=False):
    global F, foc
    pt = np.broadcast_to(np.asarray(pt, float), (N, 3)); k = sm(t0, t1) * (1 - sm(t2, t3)); F = slerp(F, unit(pt - pos), k * w)
    if focus: d = np.linalg.norm(pt - pos, axis=1); foc = np.where(k > .02, d, foc)
GL1, GL2, WIN, CABW = np.array([-10.99, 31.72, DECK + .60]), np.array([-1.95, 131.95, 4.56]), np.array([22.30, 75.40, 5.50]), np.array([28.6, 46.9, 5.55]); ONE = (3.4, 71.5); hatchy = lambda y: np.array([-22.33, y, 5.52])
aim(5.0, 6.6, 9.4, 11.2, GL1, 1., True); aim(45.0, 47.2, 67.0, 68.6, level(np.full(N, ONE[0]), np.full(N, ONE[1]), np.full(N, 1.35)), .82); aim(130.4, 132.6, 144.2, 146., WIN, 1.); c_ = np.tile([27.4, 45.5, 4.], (N, 1)) + U * 1.40; c_[:, 0] += .35 * low; aim(176.9, 178.1, 181.7, 182.7, c_, .9); aim(183.2, 184.6, 187.2, 188.8, CABW, .92)
aim(231.0, 232.2, 234.0, 235.4, np.array([10.5, -3.5, 4.]) + U * 1.3, .85); aim(280.6, 282.6, 286.2, 288., hatchy(HATCH[2] + .10), .95); aim(296.6, 298.6, 301.2, 301.9, hatchy(HATCH[5] + .10), .95); aim(528.6, 530.4, 534.8, 537., GL2, 1., True)
# the head keeps to the level; the heart does not quite
rollk = keys([(0, 5), (4, 3), (10, 0), (84, 0), (120, 2), (240, 0), (256, -6), (268, 0), (300, 0), (303, 14), (306, -16), (312, 8), (330, -5), (350, 3), (380, 0), (403, 0), (420, 5), (441, 0), (450, 4), (462, -5), (476, 0), (552, 0)], .6)[:, 0] + np.degrees(-dphi) * .22 * (T < 300)
swim = sm(304, 307) * (1 - sm(383, 385.6)) + sm(404, 406.4) * (1 - sm(474, 478)) + sm(527.4, 528.6); foot = 1 - np.clip(swim + (T < 82) + sm(FALL - .2, FALL) * (T < 480) + ((T > 383) & (T < 405)), 0, 1)
v = np.r_[0, np.linalg.norm(np.diff(pos, axis=0), axis=1)] * FPS; v[abs(T - SWAP) < .1] = 0; cad = np.clip(gs(v, 4), 0, 3.); gait = np.cumsum(np.interp(cad, [0, .08, .5, 1.6, 3.], [0, .3, 1.15, 1.9, 2.5]) * foot) / FPS; st = np.pi * gait; wk = np.clip(cad / 1.2, 0, 1.2) * foot
amp = keys([(0, .5), (80, .6), (84, 1), (118, 1.1), (126, 1.4), (140, .9), (168, 1), (250, 1.3), (300, 1), (304, 1.5), (312, .7), (384, .5), (386, .8), (405, .6), (441, .4), (478, .7), (507, .7), (541, .45)], .4)[:, 0]; nz = [noise(40 + i, (.21, .39, .83, 1.6, 2.9)) for i in range(6)]
Rr = unit(np.cross(F, U)); Up = np.cross(Rr, F); jolt = np.zeros(N); EVT = dict(rail=514.6, sit=528.6, off0=OFF0, off1=OFF1, glass1=6.6, glass2=530.6, one=44.7, bump=82.6, piano=99.0, doorshut=129.2, hatch=FALL, splash=HITW, surface=384.4, glass=DRY)
for t0, a in ((82.6, .6), (129.25, .9), (FALL, 1.2), (HITW, 2.4), (296.9, .7), (299.9, 1.)): d = np.clip(T - t0, 0, 9); jolt += (T >= t0) * a * np.exp(-d / .24) * np.sin(d * 2 * np.pi * 4.6)
pos = pos + U * ((np.abs(np.sin(st)) * .032 * wk + nz[0] * .007 * amp + jolt * .03) + swim * .06 * noise(9, (.13, .24)))[:, None] + Rr * (np.sin(st) * .018 * wk + nz[1] * .007 * amp + swim * .07 * noise(10, (.11, .21)))[:, None]
dy = R(.55 * nz[3] + .34 * np.sin(st) * wk) * amp; dp = R(.45 * nz[4] + .36 * np.sin(2 * st + .6) * wk) * amp + R(1.2) * jolt; F = unit(F + Rr * dy[:, None] + Up * dp[:, None]); Rr = unit(np.cross(F, U)); Up = np.cross(Rr, F); ro = R(.6 * nz[5] + .5 * np.sin(st) * wk) * amp + R(rollk); Up = Up * np.cos(ro)[:, None] + Rr * np.sin(ro)[:, None]
fov = keys([(0, 80), (4.6, 76), (7.2, 44), (9.2, 44), (12, 76), (18, 80), (43, 82), (49, 60), (57, 62), (63, 74), (70, 84), (80, 82), (93, 84), (98, 76), (104, 72), (109, 80), (112, 80), (126, 78), (133, 66), (140, 52), (143.5, 54), (147, 78), (165, 78), (168, 60), (172, 66), (176, 74), (179, 60), (182, 60), (185.5, 46), (187.4, 50), (190.5, 78), (214, 82), (230, 78), (233, 58), (236, 76), (255, 84), (268, 82), (283, 62), (286.4, 60), (289.5, 80), (296, 78), (299, 60), (301.2, 62), (303, 88), (310, 84), (345, 88), (352, 80), (356.6, 48), (361.4, 46), (366, 80), (384, 80), (404, 80), (430, 84), (455, 82), (466, 90), (480, 80), (505, 80), (512, 76), (517.5, 82), (524, 76), (528.6, 66), (531.4, 40), (534.4, 40), (538, 70), (552, 68)], .5)[:, 0]
# ------------------------------------------------ lamps. a lamp that fails, fails twice
def dips(L):
    o = np.ones(N)
    for t0, d, lv in L: o[(T >= t0) & (T < t0 + d)] = lv
    k = np.exp(-np.arange(8) / 1.8); return np.convolve(o, k / k.sum())[:N]
lw = keys([(0, 1), (310, 1), (330, .55), (345, .22), (368, .12), (383, .12), (600, .12)], .3)[:, 0] * dips([(44.1, .16, .1), (44.42, .6, .0), (68.6, .16, .1), (68.95, .5, .0), (98.2, .12, .2), (98.5, .4, .03), (104.78, .3, .02), (138.4, .14, .15), (138.8, .7, .02), (305, .3, .3), (330, .2, .2)])
lc = keys([(0, 1), (300, 1), (318, .85), (384, .85), (404, .7), (424, .35), (436, .18), (600, .18)], .3)[:, 0] * dips([(44.2, .9, .35), (68.7, .9, .35), (98.4, .7, .4), (104.78, .32, .10), (329.8, .5, .3)]); lp = keys([(0, 1), (303, 1), (320, .8), (345, .5), (384, .55), (404, .35), (425, .12), (600, .12)], .3)[:, 0]
lz = dips([(161.0, .1, .3), (182.0, .12, .2), (182.3, .55, .0), (230.0, .3, .15), (285.6, .15, .2), (299.7, .2, .1)])
cz0 = keys([(0, 200), (158.6, 200), (158.7, 80), (160.0, 74), (161.6, 68), (163.4, 64.5), (170, 61), (190, 52), (200, 36), (209, 15), (214, 8), (249, 4), (252, 90), (600, 90)], .12)[:, 0]                            # behind me the lamps go out
torch = keys([(0, 0), (164.2, 0), (164.3, .9), (250, .9), (266, .5), (303.6, .5), (304.6, 0), (308, 0), (308.3, 1.), (384, .8), (425, .5), (441, 0), (600, 0)], .03)[:, 0]
lo = np.where(T >= SWAP, 1., keys([(0, 0), (395, 0), (398, .15), (412, .6), (428, 1), (600, 1)], .2)[:, 0])
dark = np.where(T < OFF0, 1e4, 122 + np.exp(keys([(0, 8.9), (OFF0, 8.9), (539.5, 6.9), (542, 5.75), (544, 4.8), (545.6, 3.7), (546.7, 2.0), (600, 2.0)], .1)[:, 0])); dark = np.where(T > 547., -400., dark); lk = late_(T) * (.5 + .5 * np.sin(np.arctan((dark - 129.) / 52.))); lk = gs(np.where(T > 547., 0., lk), 3); ls = (T >= SWAP) * (1 - sm(546.4, OFF1)) * dips([(547.25, .12, .4)])
le = keys([(0, .0), (108, 1), (125, 1), (126, 0), (386, 0), (394, .0), (396, .25), (402, .6), (412, 1), (600, 1)], .2)[:, 0]
wat = keys([(0, 1), (300, 1), (312, .62), (345, .48), (384, .5), (404, .45), (420, .36), (SWAP, .30), (600, .30)], .5)[:, 0]; wat = gs(np.where((T > 108) & (T < 125), .55, wat), 10); age = keys([(0, 0), (306, 0), (345, .85), (600, .85)], .5)[:, 0]
amb = keys([(0, 0), (302, 0), (315, .5), (345, 1), (384, 1), (404, 1), (425, .9), (SWAP, .7), (DRY - .1, .7), (DRY, 0), (600, 0)], .1)[:, :1] * np.array([.006, .020, .022]) + keys([(0, 0), (499, 0), (508, 1), (600, 1)], .3)[:, :1] * np.array([.30, .245, .135]); rip = keys([(0, .55), (12, .7), (80, 1), (120, 1), (140, 1.6), (214, 2.2), (260, 1.2), (303, 1.), (312, 1.8), (345, 1.2), (384, .9), (404, .9), (SWAP, .5), (600, .5)], .4)[:, 0]
ev = keys([(0, .1), (90, 0), (125, 0), (131, -.5), (300, -.55), (305, -.4), (345, -.2), (384, -.1), (404, -.3), (440, -.2), (460, .1), (500, 0), (538, 0), (545, -.7), (552, -1.4)], .4)[:, 0]; fade = np.where(T > 549.4, 0, np.minimum(sm(0, 1.1), 1 - sm(548.0, 549.4)))
mote = keys([(0, .10), (120, .12), (160, .5), (300, .5), (304, 1), (SWAP, 1), (DRY, 1), (DRY + 1, .35), (600, .3)], .2)[:, 0]; fog = keys([(0, 1), (128, 1), (160, 2.2), (268, 1.8), (300, 1), (SWAP, 1), (470, 1.4), (497, 1), (506, .35), (600, .35)], .4)[:, 0]
# ------------------------------------------------ the chandeliers: a swing of six seconds, stopped by the glass; in the water they rise
CH_ = np.zeros((N, 5)); lim = R(47.5)
for j in range(5):
    a = PH[0] - (.03 if j % 2 else -.02); w = 0.; Lp = 10.6 + .25 * j; sub = 8
    for i in range(N):
        hh = -S_[i] * 0 + C_[i] * 25.; wet = float(np.clip((-hh + 2) / 4, 0, 1)) if T[i] < SWAP else 0.; tgt = PH[i] * (1 - wet) + wet * (PH[i] - np.pi if PH[i] > np.pi / 2 else np.clip(PH[i], -lim, lim)); gd = .06 + .9 * wet
        for _ in range(sub):
            w += (-9.8 / Lp * np.sin(a - tgt) * (1 - .55 * wet) - gd * w) / FPS / sub; a += w / FPS / sub
            if abs(a) > lim: a = np.sign(a) * lim; w *= -.12
        CH_[i, j] = a
# ------------------------------------------------ beds and tables adrift
def drift(items, H=.28, seed=3):
    g = np.random.default_rng(seed); n = len(items); X = np.array([q[0] for q in items], float); Y = np.array([q[1] for q in items], float); Z = np.where(abs(X) > 9, DECK, floorz(Y)); V = np.zeros((n, 2)); out = np.zeros((N, n, 4)); wf = np.zeros(n); sub = 10; dt = 1 / FPS / sub; mu = g.uniform(.20, .30, n); yv = g.uniform(-.05, .05, n); p_ = g.uniform(0, 6.28, (n, 2)); last = min(int(311 * FPS), N)
    for i in range(last):
        s, c, om = S_[i], C_[i], dphi[i]
        for _ in range(sub):
            d = s * X - c * Z; q = np.clip((d + .02) / H, 0, 1.4); wet = q > .15; dr_ = 2.6 * np.minimum(q, 1)
            ax = 9.8 * s * (1 - 2.1 * q) - dr_ * (V[:, 0] + Z * om) + .05 * np.sin(T[i] * .31 + p_[:, 0]) * wet; az = -9.8 * c * (1 - 2.1 * q) - dr_ * (V[:, 1] - X * om); V[:, 0] += ax * dt; V[:, 1] += az * dt; Xn = X + V[:, 0] * dt; Zn = Z + V[:, 1] * dt
            side = (abs(X) <= 9.05) & (abs(Xn) > 8.4) & (Z < DECK - .05); Xn = np.where(side, np.sign(Xn) * 8.4, Xn); V[:, 0] = np.where(side, V[:, 0] * -.1, V[:, 0]); lm = np.where(Z > 2.4, 15.2, 21.2); hit = abs(Xn) > lm; Xn = np.where(hit, np.sign(Xn) * lm, Xn); V[:, 0] = np.where(hit, V[:, 0] * -.15, V[:, 0])
            fl = np.where(abs(Xn) > 9.05, DECK, floorz(Y)); on = Zn <= fl; fr = mu * np.maximum(9.8 * c * (1 - 2.1 * q), 0) * dt; V[:, 0] = np.where(on, np.sign(V[:, 0]) * np.maximum(abs(V[:, 0]) - fr, 0), V[:, 0]); Xn = np.where(on & (abs(V[:, 0]) < 1e-6), X, Xn); Zn = np.maximum(Zn, fl); V[:, 1] = np.where(on, np.maximum(V[:, 1], 0), V[:, 1]); X, Z = Xn, Zn; wf += (np.where(on & (q < .5), 0., 1.) - wf) * dt / .5
        Y = np.clip(Y + (yv + .10 * np.sin(T[i] * .13 + p_[:, 1])) * wf / FPS, 24.5, 78); out[i] = np.stack([X, Y, Z, wf], 1)
    out[last:] = out[last - 1]; return out
def frame3(p, up, fx):
    """columns: x along fx, z up"""
    z = unit(up); x = unit(fx - z * (fx * z).sum(-1, keepdims=True)); y = np.cross(z, x); return np.concatenate([np.stack([x, y, z], -1), p[..., None]], -1).reshape(*p.shape[:-1], 12)
tile = lambda *v: np.tile(np.array(v, float), (N, 1)); OBJ = {}; g = np.random.default_rng(12); hide = T > 306
BL = [(-11.8, 34.6), (-11.9, 38.4), (-11.7, 46.), (-11.8, 50.), (11.8, 28.), (11.9, 32.), (11.7, 40.), (11.8, 44.5), (11.8, 56.), (11.9, 62), (-11.8, 57), (-11.7, 27), (11.8, 71)]; dr1 = drift(BL)
b0 = frame3(bed, bup, tile(.10, -1, 0)); b0[hide] = 0; b0[T >= SWAP] = frame3(tile(-2.7, 131.2, 3.96), tile(0, 0, 1), tile(.10, -1, 0))[T >= SWAP]; OBJ['lounger0'] = b0
for j in range(13):
    q = dr1[:, j]; an = g.uniform(-.25, .25) + (np.pi if q[0, 0] > 0 else 0); yw = an + np.cumsum(q[:, 3]) / FPS * g.uniform(-.05, .05); up = unit(np.array([0, 0, 1.]) * (1 - q[:, 3:4]) + U * q[:, 3:4]); m = frame3(q[:, :3], up, np.stack([-np.cos(yw), np.sin(yw), 0 * yw], 1)); m[hide] = 0; OBJ[f'lounger{j + 1}'] = m
# the little table beside the bed, the glass on it, the level of the wine
tb = np.array([-10.95, 31.75, DECK]); go = np.array([-1.95, 131.95, 4.46]); late = T >= SWAP; t0_ = frame3(tile(*tb), tile(0, 0, 1), tile(1, 0, 0)); t0_[T > 20] = 0; OBJ['table0'] = t0_; t1_ = frame3(tile(*(go - [0, 0, .5])), tile(0, 0, 1), tile(1, 0, 0)); t1_[~late] = 0; OBJ['table1'] = t1_
cup = tb + np.array([-.04, -.03, .50]); dp = S_ * cup[0] - C_ * cup[2] - .092; sw = .5 * (dp + np.sqrt(dp * dp + .012 ** 2)) * (T < 21); fl_ = np.clip(sw / .05, 0, 1); fl_ = np.maximum.accumulate(np.where(T < 21, fl_, 0)); fl_ = fl_ * fl_ * (3 - 2 * fl_); go_ = np.cumsum(fl_) / FPS          # the water comes over the deck, lifts the glass off the table and carries it away
cup = cup + U * sw[:, None] + np.stack([.05 * go_ + .012 * fl_ * np.sin(T * 2.1), .17 * go_, .004 * fl_ * np.sin(T * 3.3)], 1); cu = unit(np.array([0, 0, 1.]) * (1 - fl_[:, None]) + (U + np.stack([.09 * np.sin(T * 2.6 + 1), .07 * np.sin(T * 2.1), O_], 1)) * fl_[:, None])
cu = np.where(late[:, None], [0, 0, 1.], cu); cup = np.where(late[:, None], go, cup); OBJ['coupe'] = frame3(cup, cu, tile(1, 0, 0)); tw = PH + TL; m = frame3(cup + [0, 0, .126], np.stack([-np.sin(tw), O_, np.cos(tw)], 1), np.stack([np.cos(tw), O_, np.sin(tw)], 1)); OBJ['wine'] = m
for k_ in ('coupe', 'wine'): OBJ[k_][(T > 20) & ~late] = 0
# two rings adrift in the corridor, two in the hall
lv = lambda s, y, h=0.: level(s * np.ones(N), y * np.ones(N), h * np.ones(N))
for j, (y0, vy) in enumerate(((66., -.10), (30., .08))): xx = np.clip(23.7 + .95 * np.tanh(PH * 4), 22.9, 24.5); zz = (wb + xx * S_) / np.maximum(C_, .2); m = frame3(np.stack([xx, y0 + vy * (T - 150), np.maximum(zz, 4.06)], 1), E1 * .15 + U * .02 + EY, E1); m[(T < 128) | (T > 216)] = 0; OBJ[f'ring{j}'] = m
for j, (s0, y0) in enumerate(((3.2, 40.), (-3.6, 66.))): m = frame3(lv(s0 + .5 * noise(70 + j, (.05, .09)), y0 + .8 * noise(75 + j, (.03, .07))), EY + U * .08, E1); m[hide] = 0; OBJ[f'ring{j + 2}'] = m
# the piano slides twenty metres and goes in
x, z, vx, vz = -12.6, DECK, 0., 0.; ang = np.zeros(N); PX = np.zeros((N, 3)); hitp = None; dry_ = False
for i in range(N):
    if 90.8 <= T[i] < 312:
        for _ in range(8):
            dt = 1 / FPS / 8; s, c = S_[i], C_[i]; w_ = np.clip((s * x - c * z) / .9, 0, 1); vx += (9.8 * s * (1 - .72 * w_) - 2.2 * w_ * vx) * dt; vz += (-9.8 * c * (1 - .72 * w_) - 2.2 * w_ * vz) * dt; fl = DECK if abs(x) > 9.05 else float(floorz(68.))
            if z <= fl + 1e-6 and vz < 0: vz = 0.; vx = np.sign(vx) * max(abs(vx) - .30 * 9.8 * c * dt, 0)
            xn = x + vx * dt
            if abs(xn) > 20.2: xn = np.sign(xn) * 20.2; vx *= -.2
            if abs(x) <= 8.2 and abs(xn) > 8.2 and z < DECK: xn = np.sign(xn) * 8.2; vx *= -.1
            x = xn; z = max(z + vz * dt, fl)
            dry_ = dry_ or (w_ < .02 and T[i] > 94)
            if hitp is None and dry_ and w_ > .3: hitp = T[i]
    PX[i] = x, 68., z; ang[i] = ang[i - 1] + (np.clip(vz * -.35, -.9, .9) - ang[i - 1]) * .06 if i else 0
m = frame3(PX, np.stack([-np.sin(ang), O_, np.cos(ang)], 1), tile(0, 1, 0)); m[hide] = 0; OBJ['piano'] = m; EVT['piano'] = float(hitp or 99)
# doors
a = R(keys([(0, 0), (117, 0), (119.6, 72), (123, 96), (127.6, 100), (128.6, 60), (129.2, 0), (129.35, 4), (129.6, 0), (600, 0)], .03)[:, 0]); c, s = np.cos(a), np.sin(a); lx = np.stack([-s, c, O_], 1); m = np.zeros((N, 3, 4)); m[:, :, 0] = -lx; m[:, :, 1] = np.stack([c, s, O_], 1); m[:, 2, 2] = 1; m[:, :, 3] = np.array([22.33, DOORS - .44, CZ]) + lx * .44; OBJ['door'] = m.reshape(N, 12)      # hung at its forward edge, opens into the corridor
for j, y in enumerate(HATCH):
    a = np.zeros(N)
    if abs(y - HDROP) < .01: d = np.clip(T - FALL, 0, 9); a = np.minimum(8. * d ** 2, 1.9 + .25 * np.sin(d * 7) * np.exp(-d)) + R(2.2) * np.sin(np.clip((T - 299.9) * 9, 0, 9)) * np.exp(-np.clip(T - 299.9, 0, 9) * 2) * ((T > 299.9) & (T < FALL))
    c, s = np.cos(a), np.sin(a); lx = np.stack([s, c, O_], 1); m = np.zeros((N, 3, 4)); m[:, :, 0] = lx; m[:, :, 1] = np.stack([-c, s, O_], 1); m[:, 2, 2] = 1; m[:, :, 3] = np.array([-22.33, y - .44, CZ]) + lx * .44; OBJ[f'hatch{j}'] = m.reshape(N, 12)
# ------------------------------------------------ the passengers. they stand on the water and never move while one looks
Pn = 24; PT = np.zeros((N, Pn, 12)); used = np.zeros((N, Pn), bool); flat = lambda v, u: unit(v - u * (v * u).sum(1, keepdims=True))
def cast(t0, t1, at, up, fr): i = (T >= t0) & (T < t1); f = next(k for k in range(Pn) if not used[i, k].any()); used[i, f] = True; PT[i, f] = frame3(at[i], up[i], fr[i])
def stand(t0, t1, L):
    for s0, y0 in L: f = lv(s0, y0, -.01); d = flat(pos - f, U)[min(int(t0 * FPS) + 6, N - 1)]; q = np.arctan2(d @ EY[0], d @ E1[min(int(t0 * FPS) + 6, N - 1)]); cast(t0, t1, f, U, E1 * np.cos(q) + EY * np.sin(q))
stand(44.7, 68.75, [ONE]); stand(98.85, 105.05, [(3.2, 83), (6.5, 79.5), (10, 82.5), (5, 74), (13, 77), (8.5, 71), (15.5, 83.5), (2.4, 68), (12, 66), (17, 73), (6, 62)])
def under_(t, y): i = int(t * FPS); w = hatchy(y); d = w - pos[i]; k = -(pos[i] @ U[i]) / (d @ U[i]); q = pos[i] + d * k; return float(q @ E1[i]), float(q[1])                            # where the look through the window meets the water
s0, y0 = under_(284.6, HATCH[2] + .10); stand(268, 285.7, [(s0 + a, y0 + b) for a, b in ((.4, .3), (-1.6, 1.9), (2.4, 1.2), (1.2, -2.3), (-2.2, -1.4))]); s0, y0 = 5.46, 28.6; print('the crowd stands at', round(s0, 2), round(y0, 2)); stand(286.0, HITW + .5, [(s0 + r_ * np.cos(q), y0 + r_ * np.sin(q)) for r_, n_, o_ in ((1.5, 5, .2), (3.0, 8, .5), (4.7, 10, .1)) for q in o_ + np.arange(n_) * 6.2832 / n_])
f = tile(10.5, -3.5, 4.); cast(230.15, 236.4, f, U, flat(pos - f, U))
# one outside the door, on the drowned balcony; one in the cabin; one at the end of the corridor; a wood of them on the glass under the chandeliers
f = tile(20.6, 75.3, 4.0); cast(129.6, 150, f, U, flat(pos - f, U)); f = tile(27.4, 45.5, 4.); f[:, 0] += .35 * low; cast(170., 182.35, f, U, flat(pos - f, U)); f = tile(23.7, 12., 4.); f[:, 0] += .8 * low; cast(167.5, 191.4, f, U, flat(pos - f, U))
for x, y in [(-1.2 + r_ * np.cos(q), 62.2 + r_ * np.sin(q)) for r_, n_, o_ in ((1.5, 5, .3), (3.1, 8, .1), (4.8, 9, .4)) for q in o_ + np.arange(n_) * 6.2832 / n_]: f = tile(x, y, float(vault(x)) - .75); up_ = tile(0, 0, -1); d = flat(pos - f, up_)[int(359 * FPS)]; cast(347, 403.2, f, up_, tile(*d))
# in the second ship they stand in the pool, on the leaning water, and lean with it
u2 = np.stack([-np.sin(TL), O_, np.cos(TL)], 1); e2 = np.stack([np.cos(TL), O_, np.sin(TL)], 1)
for s0, y0 in ((7.5, 84), (9.8, 88.5), (11.4, 81), (13.4, 86), (8.8, 77.5), (12.6, 75), (15.2, 82.5), (10.4, 92), (6.4, 72), (14.6, 90.5)): f = e2 * s0 + EY * y0; cast(SWAP + 3, 497, f, u2, flat(pos[int(481 * FPS)] - f, u2))
for f in range(Pn): OBJ[f"{'man' if f % 2 == 0 else 'lady'}{f // 2}"] = PT[:, f]
# ------------------------------------------------ the other ship. ext: her outside. oth: her hall
def roty180(gap): m = np.zeros((N, 3, 4)); m[:, 0, 0] = -1; m[:, 1, 1] = 1; m[:, 2, 2] = -1; m[:, 2, 3] = gap; return m.reshape(N, 12)
gap = keys([(345, 175), (396, 160), (404, 132), (420, 104), (432, 84), (SWAP, 79.4), (460, 79.4)], .8)[:, 0]; ext = roty180(gap); und = (T > 104) & (T < 127); m = np.zeros((N, 3, 4)); m[:, :, 0] = E1; m[:, :, 1] = EY; m[:, :, 2] = U; m[:, :, 3] = E1 * 3. + EY * keys([(104, 160), (127, -60)], 0)[:, :1] + U * -40.
ext = np.where(((T > 103) & (T < 128))[:, None], m.reshape(N, 12), ext); ext = np.where(late[:, None], np.eye(4)[:3].ravel(), ext); exton = (und | ((T > 392) & (T < 470)) | (T > 486)) * 1.; oth = roty180(gap); othon = (((T > 404) & (T < SWAP)) | (T > 486)) * 1.
yw, rl = R(80.), R(35.); far = np.array([[np.cos(yw), -np.sin(yw), 0], [np.sin(yw), np.cos(yw), 0], [0, 0, 1]]) @ np.array([[np.cos(rl), 0, -np.sin(rl)], [0, 1, 0], [np.sin(rl), 0, np.cos(rl)]]); FARP = np.array([196., 500., -5.]); m = np.zeros((3, 4)); m[:, :3] = far; m[:, 3] = FARP - far @ np.array([0, 40., 4.]); ext[T > 485.5] = m.ravel(); oth[T > 485.5] = m.ravel(); glass = ((T > 300) & (T < DRY)) * 1.; mode = late * 1.; sea = (T > 486) * 1.
ring = np.zeros((N, 16))
def drop(slot, t0, s0, y0, a, t1=9e9): ring[(T >= t0) & (T < t1), slot * 4:slot * 4 + 4] = s0, y0, t0, a
ip = int(EVT['piano'] * FPS); drop(0, 13.6, -11.5, 31.6, .05, 60); drop(0, EVT['piano'], float(PX[ip] @ E1[ip]), 68., .22, 200); drop(0, HITW, 5.46, 28.6, .30, 330); drop(1, 384.3, .8, 62.2, .10, 420); drop(2, 82.4, 3.2, 83.6, .05, 100)
# ------------------------------------------------ out
CH = {}; nk = 12; K = [pos, F, Up, R(fov)[:, None], foc[:, None], np.full((N, 1), .0024)]
def put(n, a): global nk; a = np.asarray(a, float).reshape(N, -1); CH[n] = nk; K.append(a); nk += a.shape[1]
for n, a in dict(phi=PH, tilt=TL, wb=wb, rip=rip, lw=lw, lp=lp, lc=lc, lo=lo, lz=lz, ls=ls, le=le, wat=wat, cau=np.ones(N), fog=fog, age=age, torch=torch, set=mode, mode=mode, othon=othon, exton=exton, ambr=amb[:, 0], ambg=amb[:, 1], ambb=amb[:, 2], cz0=cz0, cz1=np.full(N, 1.6), cz2=np.full(N, 1.), cz3=np.full(N, .015), outy=1.6 * T, glass=glass, mote=mote, sea=sea, dark=dark, lk=lk, leaf=1.75 * sm(491.1, 494.0) * (T > SWAP), ev=ev, fade=fade, ring=ring, oth=oth, ext=ext).items(): put(n, a)
for j in range(5): a = CH_[:, j]; c, s = np.cos(a), np.sin(a); m = np.zeros((N, 3, 4)); m[:, 0, 0] = c; m[:, 2, 0] = s; m[:, 1, 1] = 1; m[:, 0, 2] = -s; m[:, 2, 2] = c; m[:, 1, 3] = CHY[j]; m[:, 2, 3] = 34; OBJ[f'chand{j}'] = m.reshape(N, 12)
TR = np.hstack(K).astype('<f4'); assert np.isfinite(TR).all(); names = list(OBJ); OT = np.stack([OBJ[n] for n in names], 1).astype('<f4'); assert np.isfinite(OT).all(); TR.tofile('data/track.bin'); OT.tofile('data/objs.bin')
cut = [int(SWAP * FPS) - 1]; json.dump(dict(fps=FPS, n=N, end=END, keys=nk, ch=CH, objs=names, cuts=cut, events=EVT, swap=SWAP, dry=DRY), open('data/story.json', 'w'))
np.savez('data/story.npz', T=T, pos=pos, F=F, phi=phi, tilt=tilt, wb=wb, gait=gait, cad=cad, foot=foot, swim=swim, chand=CH_, lw=lw, lz=lz, lc=lc, torch=torch, U=U, E1=E1, bed=bed, piano=PX, dark=dark, ls=ls, wat=wat, lk=lk)
print(N, 'frames, keys', nk, ',', len(names), 'things; piano in at', EVT['piano'], 'passengers at most', used.sum(1).max()); sp = np.linalg.norm(np.diff(pos, axis=0), axis=1) * FPS; sp[abs(T[1:] - SWAP) < .1] = 0; m = foot[1:] > .5; print('fastest on foot', sp[m].max().round(2), 'at', T[1:][m][np.argmax(sp[m])].round(1)); hu = (pos * U).sum(1)
for t0, t1 in ((0, 82), (90, 128), (304, 383), (383, 404), (404, 440)): q = (T >= t0) & (T < t1); print(t0, t1, 'height over the water', hu[q].min().round(2), hu[q].max().round(2))
