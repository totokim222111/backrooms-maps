"""plan.py: when I am where (film seconds), what lets go when, the footprints"""
import numpy as np
from dim import *
END = 420.
# time I come through the door into room r (middle of the wall)
IN = dict(zip(range(19), (-6., 6.5, 20.0, 33.0, 48.0, 62.0, 78.0, 105.0, 130.0, 156.0, 175.0, 189.0, 213.0, 241.0, 253.0, 271.0, 291.0, 307.0, 328.0))); SLIP = 349.0
# stops and steps on the way: time, room, metres from its door
STEP = [(0., 0, 4.6), (3., 0, 6.3), (9.6, 1, 2.2), (13.4, 1, 3.5), (23.2, 2, 2.3), (27.4, 2, 4.4), (37.5, 3, 3.8), (42.5, 3, 7.0), (52., 4, 3.6), (57., 4, 8.0), (65.4, 5, 2.1), (71.4, 5, 5.2), (80., 6, 1.0), (84.4, 6, 1.5), (107.2, 7, 1.3), (111., 7, 2.1), (120.6, 7, 2.9), (125.6, 7, 7.2), (132.4, 8, 1.0), (138.4, 8, 1.7), (151., 8, 8.9), (160., 9, 2.5), (166., 9, 4.9), (178.6, 10, 2.2), (184., 10, 5.4),
        (192.4, 11, 2.7), (196.4, 11, 3.75), (198.4, 11, 4.0), (201.0, 11, 6.55), (203.0, 11, 6.75), (205.6, 11, 8.5), (217.4, 12, 2.8), (222., 12, 5.4), (228.5, 12, 8.4), (235., 12, 14.), (245., 13, 3.8), (257.4, 14, 2.9), (262.6, 14, 5.3), (265.4, 14, 7.6), (275.2, 15, 2.6), (280.6, 15, 4.9), (283.6, 15, 7.1), (287.4, 15, 7.45), (295.5, 16, 3.0), (301., 16, 6.6), (311., 17, 2.4), (318.6, 17, 4.5), (323.4, 17, 7.6), (332.4, 18, 1.7), (339., 18, 3.0), (345., 18, 4.0), (SLIP, 18, 4.35)]
def way():
    from scipy.interpolate import PchipInterpolator as PC
    K = sorted([(t, Y0[r] - WALL) for r, t in IN.items() if r] + [(t, Y0[r] + y) for t, r, y in STEP]); K = np.array(K); return PC(K[:, 0], K[:, 1])
YT = way()
def when(r, y): T = np.arange(0, SLIP, .02); return float(np.interp(Y0[r] + y, YT(T), T))
def SIM(r, L, t0, t1, **k): import sim; return lambda: sim.simulate(r, L(), t0, t1, **k)
def T(*a): import sim; return sim.trio(*a)
def scatter(r, n, seed, x0, x1, kinds=('lounger', 'chair', 'sign', 'ball', 'buoy')):
    """things that fell long ago"""
    g = np.random.default_rng(seed); o = []
    for i in range(n): k = kinds[i % len(kinds)]; R = float(g.uniform(.12, .22)); o.append((k, k if k != 'ball' else f'ball{g.integers(7)}', (float(g.uniform(x0, x1)), float(g.uniform(1.5, LEN[r] - 1.5)), float(g.uniform(.6, 2.))), float(g.uniform(0, 6)), 0., R))
    return o
def beds():
    """two rows; every lounger crosses the way shortly before I would be there"""
    o = []; g = np.random.default_rng(3)
    for i in range(8):
        for j, x in enumerate((-10.6, -7.4)):
            y = 2.35 + i * 1.62; tm = when(6, y); let = tm - (2.45 if j else 2.95) - (1.15 if j else 2.9) - g.uniform(0, .5) - (.0 if i else .6); o.append(('lounger', 'lounger', (x + g.uniform(-.1, .1), y), -np.pi / 2 + g.uniform(-.05, .05), float(let)))
    return o + T(20., 20., 20.)
def rain():
    g = np.random.default_rng(5); o = []; n = 170
    for i in range(n): u = i / n; k = i % 14; o.append(('ball', f'ball{(1 + g.integers(6)) if g.random() > .12 else 0}', (-10.35 - .42 * (i // 14 % 5), 4.75 + .19 * k + g.uniform(-.03, .03), .72 + .21 * (i // 70) + g.uniform(0, .04)), 0., IN[7] + 5.0 + 10. * u ** .62, float(g.uniform(.085, .17)), (float(g.uniform(1.2, 2.6)), float(g.uniform(-.7, .7)), .2)))
    return o + T(20., 20., 20.)
SX, SY = np.arange(-13.4, -2.0, 1.9), np.arange(1.7, 11.6, 1.95)
def signs(t0=None, span=17.5, pw=.55):
    """a field of them; one after the other lets go, those on my way in time"""
    g = np.random.default_rng(8); P = [(x + g.uniform(-.12, .12), y + g.uniform(-.15, .15)) for x in SX for y in SY]; k = np.argsort([-p[0] * .5 + g.uniform(0, 5.5) for p in P]); t = np.zeros(len(P)); t[k] = (IN[8] + 5. if t0 is None else t0) + span * (np.arange(len(P)) / len(P)) ** pw; o = []
    if t0 is not None: i, j = 1, int(np.argmax(t)); t[i], t[j] = t[j], t[i]; t[i] += 1.1; P[i] = (P[i][0], 2.75); q = sorted(range(len(P)), key=lambda n: (P[n][0] + 2.6) ** 2 + .25 * (P[n][1] - 3.7) ** 2)[0]; j = int(np.argmin(t)); t[q], t[j] = t[j], t[q]      # the last one comes straight at me, after a pause
    for p, a in zip(P, t):
        if t0 is None:                                                        # nothing slides through me
            run_ = np.sqrt(2 * (-p[0] + .4) / 5.55); me = when(8, p[1]); hit = a + run_
            if abs(hit - me) < 1.0: a = me - run_ - (1.05 + g.uniform(0, .5))
        o.append(('sign', 'sign', p, np.pi / 2 + g.uniform(-.12, .12), float(a)))
    return o
def chute():
    """the ball that comes down the yellow slide: way in metres, then it is free"""
    s = np.array((-4.2, 8.6, 0.)); t = np.linspace(0, 1, 200); an = -np.pi / 2 + t * 1.6 * np.pi; return np.stack([s[0] + 1.15 * np.cos(an), s[1] - 1.75 - 1.15 * np.sin(an), 1.95 - 1.60 * t ** .9 + .10], 1)
CH0 = IN[5] + 6.2; CHL = 1.9                                                  # it lets go, seconds on the slide
def chute_at(t):
    P = chute(); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.clip((t - CH0) / CHL, 0, 1); a = u * u * .8 + .2 * u; return np.array([np.interp(a * d[-1], d, P[:, k]) for k in range(3)]), a * d[-1]
def kids5(): p = chute_at(CH0 + CHL)[0]; q = chute_at(CH0 + CHL - .02)[0]; v = (p - q) / .02; return T(30., 30., 1e9)[:2] + [('ball', 'ball0', tuple(p), 0., CH0 + CHL, .17, tuple(v))] + [('buoy', 'buoy', (3. + i, 3. + i * 1.3), 0., 30.) for i in range(4)] + [('ball', f'ball{i % 7}', (4. + i * .5, 2.5 + (i * 1.7) % 7), 0., 30., .10 + .012 * (i % 6)) for i in range(12)]
LANES = np.linspace(3., 17., 7)[1:-1] - 1.15                                   # starting blocks in the hall: middle of each
RACE = IN[12] + 11.5
def race(): return scatter(12, 16, 7, 12., 34.) + [('ball', f'ball{k}', (2.65, y, .55 + .20), 0., RACE + d, .20, (.25, 0., 0.)) for k, y, d in zip((1, 2, 3, 0, 4), LANES, (0., .9, 1.5, 1.95, 2.25))]
BOARD = 261.6
def tower_(): return scatter(14, 8, 9, 10., 28.) + [('ball', 'ball0', (8.2 + 3.8 - 2.75, 7., 5.07 + .17), 0., BOARD, .17, (.1, 0., .05)), ('sign', 'sign', (8.2 + 3.2 - 2.9, 7., 3.07 + .27), np.pi / 2, BOARD + 3.4)]
EDGE = (np.cos(np.pi / 4), 0., -np.sin(np.pi / 4), 0.)                          # upright in the world when the floor is a wall
SIMS = {
    '0': SIM(0, lambda: T(1e9, 1e9, 1e9), 0., 14.), '1': SIM(1, lambda: [('sign', 'sign', (-1.02, 2.7), 1.35, .5, .17, (.10, 0, 0)), ('chair', 'chair', (-2.7, 5.4), -1.45, 10.2, .17, (.25, 0, 0)), ('ball', 'ball0', (-2.2, 7.6), 0., 14.6, .17)], 0., 44., mu=.030), '2': SIM(2, lambda: T(12., 23.8, 14.8), 8., 56., mu=.10),
    '3': SIM(3, lambda: T(10., 10., 10.), 10., 66.), '4': SIM(4, lambda: T(20., 20., 20.), 20., 80.), '5': SIM(5, kids5, 30., 98.),
    '6': SIM(6, beds, 50., 128.), '7': SIM(7, rain, 80., 152.), '8': SIM(8, lambda: signs() + [('ball', 'ball0', (3., 3.), 0., 60., .17), ('chair', 'chair', (3., 8.), 0., 60.)], 100., 176.),
    '9': SIM(9, lambda: [('ball', 'ball0', (1.02, 3.4, .25), 0., IN[9] + 1.7, .17, (-1.3, 2.6, .9)), ('sign', 'sign', (.95, 9.7, .30), 2.6, 120.), ('chair', 'chair', (.6, 10.4, .5), .4, 120.)], 120., 200.),
    '10': SIM(10, lambda: scatter(10, 4, 3, 5., 8., ('sign', 'chair', 'ball', 'buoy')), 150., 205.), '11': SIM(11, lambda: scatter(11, 7, 5, 14., 25.), 160., 230.), '12': SIM(12, race, 170., 256.),
    '14': SIM(14, tower_, 220., 285.), '15': SIM(15, lambda: scatter(15, 3, 15, 2., 7., ('sign', 'ball', 'buoy')), 240., 310.), '16': SIM(16, lambda: scatter(16, 3, 16, 5., 12., ('sign', 'chair', 'ball')), 260., 322.), '17': SIM(17, lambda: scatter(17, 6, 17, 5., 13.), 270., 342.),
    '18': SIM(18, lambda: scatter(18, 5, 18, 10., 25., ('buoy', 'ball', 'ball', 'chair', 'ball')) + [('sign', 'sign', (.75 - .2702, 4.93, .32), EDGE, SLIP + .55, .17, (-.3, .25, 1.5))], 300., 420., solid=[(DW, 0, 0, DW + .45, 5.2, .6)]),
    'short': SIM(8, lambda: signs(2.05, 19.5, .78), 0., 40., name='short')}
