"""python sound.py    data/story.npz -> audio/liner.wav   (48 kHz stereo, all of it computed)
A ship that rolls, water that does not. What creaks is the ship; what is quiet is the water. When somebody stands on it, everything holds its breath."""
import json, pathlib, numpy as np; from scipy.signal import butter, sosfilt, fftconvolve; from scipy.io import wavfile; from scipy.ndimage import maximum_filter1d, uniform_filter1d
R = pathlib.Path(__file__).resolve().parent; SR = 48000; S = json.load(open(R / 'data/story.json')); Q = np.load(R / 'data/story.npz'); END = S['end']; DUR = END + 1.; N = int(DUR * SR); t = np.arange(N, dtype=np.float32) / SR; TT = Q['T']; EV = S['events']; SWAP, DRY, FALL, HIT = S['swap'], S['dry'], EV['hatch'], EV['splash']
src = open(R.parent / 'sixth/sound.py', encoding='utf8').read(); exec(src[src.index('at = lambda a, x=t'):src.index('COR, HALL, CUBE, CAB')])
out = np.zeros((2, N), np.float32); rng = np.random.default_rng
def add(x, g): global out; out += (x * g).astype(np.float32)
def osc(f, seed=0, chn=2): ph = 2 * np.pi * np.cumsum(np.broadcast_to(np.asarray(f, np.float64), N)) / SR; q = rng(seed); return np.stack([np.sin(ph * (1 + .0006 * c) + q.uniform(0, 6)) for c in range(chn)]).astype(np.float32)
def slower(x, k): m = np.arange(int(len(x) * k)) / k; return np.interp(m, np.arange(len(x)), x).astype(np.float32)
HALL, COR, POOL, LOUNGE, OPEN, DEEP = ir(5.2, 1.3, 5.5, 6, .03, 3200), ir(1.5, .45, 1.8, 7, .006, 4200), ir(2.6, .9, 3., 8, .010, 5200), ir(.7, .25, .9, 9, .004, 2200), ir(1.6, .3, 2.2, 10, .06, 900), ir(8., .9, 8., 11, .02, 420)
phi = np.unwrap(np.radians(Q['phi'])); phi[TT >= SWAP] = np.pi; vr = np.gradient(phi) * 24; rate = at(np.abs(vr)); pos = Q['pos']; lat = np.abs(at(vr))
hall = np.clip((1 - sm(127.0, 129.2)) + win(279, 283, 288.6, 290.5) * .5 + win(296, 298, 301.6, 303.5) * .6, 0, 1); cor = win(126.6, 129.2, 301.4, 301.9); under = win(HIT - .02, HIT + .10, 384.25, 384.45) + win(403.9, 404.25, DRY - .05, DRY + .02); air = 1 - np.clip(under, 0, 1); basin = win(384.25, 384.5, 403.9, 404.2); dry = sm(DRY - .02, DRY + .15); OFF0, OFF1 = EV['off0'], EV['off1']; seaO = sm(504, 512) * (t < OFF1 + .1)
still = 1 - .62 * (win(44.6, 46., 60, 68.4) + win(98.6, 99.0, 100.2, 101.0) + win(139.0, 139.5, 143.5, 146) + win(176.6, 177.6, 181.8, 182.6) + win(230.2, 231.2, 235, 236.4) + win(282.5, 283.4, 285.5, 286.) + win(297.5, 298.5, 299.6, 300) + .8 * win(347, 350, 356, 366) + win(480, 482, 487, 492))                  # somebody is there
# ---------------------------------------------- the ship: engines very far below, plates
eng = sum(a * osc(f, 10 + i) for i, (f, a) in enumerate(((31.5, .8), (38.2, 1.), (47.6, .5), (63.1, .35), (76.4, .28), (95., .14)))); beat = 1 + .28 * np.sin(2 * np.pi * .71 * t) + .16 * slow(20, .3); add(eng * beat, db(-39) * (t < SWAP) * (hall * .75 + cor * 1.15 + under * .9 + basin * .7)); add(lp(coloured(N, 1.7, 21), 170) * (1 + .3 * slow(22, .15)), db(-39) * (1 - dry) * (1 - .3 * under)); air_ = coloured(N, 1.25, 23); add(air_, db(-50) * (hall + basin * .6)); add(bp(coloured(N, .5, 24), 260, 3400, 1), db(-53) * cor)
# creaks: at the end of every roll the ship complains
b, bc = bus(), bus(); q = rng(30); turn = [i for i in range(2, len(TT) - 2) if (vr[i] > 0) != (vr[i + 1] > 0) and abs(phi[i]) > .09 and TT[i] < 268]; EXT = [float(TT[i]) for i in turn if i == turn[0] or True]; ext_ = []; [ext_.append(x) for x in EXT if not ext_ or x - ext_[-1] > 4]
for T_ in ext_:
    d = b if T_ < 128 else bc; a = .55 + 1.1 * min(abs(float(np.interp(T_, TT, phi))) / .6, 1.2)
    for k in range(4): put(d, slower(groan(q.uniform(1.0, 2.2), q.uniform(48, 92), q.uniform(40, 80), int(q.integers(1e6)), .9), q.uniform(1., 1.9)), T_ + q.uniform(-1.9, 1.5), a * q.uniform(.25, .8), q.uniform(-.8, .8))
    put(d, modes([33, 52, 81, 122], [1.1, .8, .5, .3], [1, .8, .5, .3], 3., int(T_ * 7), .03), T_ + q.uniform(-.3, .3), a * .8, q.uniform(-.5, .5))
for _ in range(150): T_ = q.uniform(1, 300); d = b if T_ < 128 else bc; put(d, modes(np.array([310, 720, 1330, 2400]) * q.uniform(.6, 1.5), [.03, .022, .014, .008], [1, .7, .4, .2], .2, int(q.integers(1e6))), T_, q.uniform(.05, .3), q.uniform(-.9, .9))
add(b, db(-37)); add(wet(b, HALL), db(-27)); add(bc, db(-33)); add(wet(bc, COR), db(-31)); del bc
# ---------------------------------------------- the water keeps still, and the ship drags its walls through it
n1 = coloured(N, 1.1, 40); w1 = bp(n1, 130, 900, 1); w2 = bp(coloured(N, .7, 41), 700, 4200, 1); e = np.clip(lat / .16, 0, 1.6); sw = np.maximum(uniform_filter1d(e * np.clip(1 + .5 * slow(42, .55), .1, 3), SR // 3), 0); add(w1, db(-37) * hall * sw * sm(8, 20)); add(w2, db(-46) * hall * sw ** 1.5 * sm(8, 20)); x = wet((w1 * (hall * sw ** 1.3)).astype(np.float32), HALL); add(x, db(-37)); del x
add(w1, db(-33) * cor * sw * win(140, 148, 246, 256)); add(w2, db(-40) * cor * np.clip(sw, 0, 2) ** 1.6 * win(140, 148, 246, 256))
def lap(s, d=.5): n = int(d * SR); e = np.arange(n) / SR; q = rng(s); x = bp(q.standard_normal(n + 400), 260, 1500, 1)[400:]; k = np.sin(np.pi * np.minimum(e / d, 1)) ** 2 * (1 + .8 * np.sin(2 * np.pi * q.uniform(7, 13) * e)); return (x / x.std() * k).astype(np.float32)
def drop(s): q = rng(s); f = q.uniform(620, 1900); n = int(.25 * SR); e = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.minimum(e / .035, 1))) / SR) * np.exp(-e / .032) * (1 - np.exp(-e / .001))).astype(np.float32)
b = bus(); q = rng(43); T_ = 14.
while T_ < 82: put(b, lap(int(T_ * 100), q.uniform(.35, .9)), T_, q.uniform(.2, .8), q.uniform(-.8, .8)); T_ += q.exponential(.55) + .12                       # against the bed
add(b, db(-37)); add(wet(b, HALL), db(-43)); b = bus()
for _ in range(120): T_ = q.uniform(4, 128); put(b, drop(int(q.integers(1e6))), T_, q.uniform(.1, .8), q.uniform(-.9, .9))
add(wet(b, HALL), db(-37)); b = bus(); [put(b, drop(int(q.integers(1e6))), q.uniform(140, 300), q.uniform(.1, .9), q.uniform(-.9, .9)) for _ in range(170)]; add(b, db(-45)); add(wet(b, COR), db(-37)); b = bus(); [put(b, drop(int(q.integers(1e6))), q.uniform(384.6, 404), q.uniform(.2, 1), q.uniform(-.9, .9)) for _ in range(46)]; add(b, db(-39)); add(wet(b, POOL), db(-31))
# the bed goes in; it touches the stair
b = bus(); put(b, slower(burst(1.2, 120, 900, .5, 50, .15), 1.4), 11.9, .55, -.2); put(b, slower(groan(1.0, 130, 90, 51), 1.4), 11.6, .25, -.2); put(b, burst(1.4, 160, 2600, .34, 52, .05), 13.5, 1.1, 0); put(b, lap(53, 1.1), 13.9, 1.2, .1); put(b, modes([96, 171, 260], [.12, .08, .05], [1, .6, .3], .6, 54) + burst(.6, 80, 500, .05, 55) * .6, EV['bump'], 1.1, 0); put(b, lap(56, .8), 82.8, 1., 0); add(b, db(-26)); add(wet(b, HALL), db(-31))
# ---------------------------------------------- nine thousand drops of glass
ch = Q['chand']; cv = np.abs(np.gradient(ch, axis=0) * 24).mean(1); cv = np.where(TT < SWAP, cv, 0); b = bus(); q = rng(60); lamb = np.clip(cv / .10, 0, 3.) * 4.2; K = q.poisson(lamb / 24)
for i in np.flatnonzero(K):
    if TT[i] > 306: break
    for _ in range(min(K[i], 3)): f = q.choice([2093, 2349, 2637, 3136, 3520, 4186, 4699, 5274]) * q.uniform(.985, 1.015); put(b, modes([f, f * 2.41, f * 3.9], [.30, .14, .06], [1, .4, .2], .8, int(q.integers(1e6)), .0015), TT[i] + q.random() / 24, q.uniform(.03, .5) ** 1.4, q.uniform(-.9, .9))
gl = 1 - .93 * cor * (1 - np.clip(hall, 0, 1)); add(b, db(-45) * gl); add(wet((b * gl).astype(np.float32), HALL), db(-37)); b2 = lp(b, 700); add(b2, db(-30) * under); del b2
# the wine glass: one thin note, at the beginning and at the end
def note(d=5.): return modes([1318.5, 1319.7, 2641, 3955], [2.2, 2.1, .8, .4], [1, .8, .14, .05], d, 61, .25)
b = bus(); put(b, note(), 6.2, .8, .1); put(b, note(), EV['glass2'] + .6, 1.0, 0); put(b, note(6.), OFF1 + .5, 1.0, 0); put(b, modes([1318.5, 2960, 5100], [.6, .2, .1], [1, .3, .2], 1.2, 62), 4.3, .3, .1); add(b, db(-39)); add(wet(b, HALL), db(-41) * (t < 30))
# ---------------------------------------------- lamps: a buzz, and what they do when they fail
bz = sum(a * osc(50. * k, 70 + k) for k, a in ((2, 1.), (4, .5), (6, .3), (10, .14), (14, .08))); lzz = at(Q['lz']); add(bz, db(-47) * cor * (.25 + .75 * lzz)); b = bus()
def crackle(s, d): n = int(d * SR); q = rng(s); x = np.zeros(n); i = (q.random(int(34 * d)) * n).astype(int); x[i] = q.uniform(-1, 1, len(i)); return (bp(np.convolve(x, np.exp(-np.arange(200) / 26.), 'same'), 900, 9000, 1) * 6).astype(np.float32)
for T_, d in ((44.0, 1.0), (68.5, .7), (98.1, .8), (105., .2), (138.3, 1.1), (161., .3), (182., .8), (230., .4), (285.5, .3), (299.6, .3)): put(b, crackle(int(T_ * 10), d), T_, .8, .2); put(b, burst(.3, 90, 700, .03, int(T_ * 3)), T_, .5, .2); put(b, burst(.3, 90, 700, .03, int(T_ * 3) + 1), T_ + d * .8, .6, .2)
for k, T_ in enumerate((158.65, 159.4, 160.4, 161.5, 162.8, 164.4)): put(b, modes([92, 151, 268, 640], [.10, .07, .04, .015], [1, .8, .5, .3], .5, 80 + k), T_, 1.6 * .74 ** abs(k - 3), 0)          # the lamps behind me, one after another
add(b, db(-30)); add(wet(b * (t < 128), HALL), db(-33)); add(wet(b * (t > 128), COR), db(-31))
# ---------------------------------------------- steps
G = Q['gait']; ft = Q['foot']; idx = np.flatnonzero(np.floor(G[1:]) > np.floor(G[:-1])); bh, bc, bl = bus(), bus(), bus(); q = rng(90); wtr = (Q['wat'] if 'wat' in Q.files else None)
rug = lambda s: burst(.25, 60, 330, .030, s, .004) * .8 + burst(.25, 400, 1700, .016, s + 1, .004) * .16
splash = lambda s, a: burst(.5, 300, 3600, .09, s + 2, .012) * .55 * a + slower(drop(s + 3), 1.3)[:int(.25 * SR)].sum() * 0 + burst(.5, 90, 420, .05, s + 1) * .5
steel = lambda s: modes(np.array([88, 143, 233, 391, 702]) * rng(s).uniform(.94, 1.07), [.32, .24, .16, .09, .04], [1, .8, .6, .4, .2], .9, s) * .8 + burst(.9, 200, 2500, .012, s + 1) * .3
wood = lambda s: modes(np.array([118, 204, 330]) * rng(s).uniform(.93, 1.08), [.06, .045, .03], [1, .7, .4], .4, s) + burst(.4, 90, 900, .02, s + 1) * .5
HY = np.array([2.6 + 5.2 * k for k in range(11)])
for n, i in enumerate(idx):
    T_ = float(TT[i]); s = 1000 + n * 5; a = float(np.clip(np.interp(T_, TT, Q['cad']) / 1.2, .3, 1.15) * q.uniform(.8, 1.1)); p = .16 * (-1) ** n
    if T_ < 128: put(bh, rug(s), T_, a, p)
    elif T_ < 254: w = float(np.clip(np.interp(T_, TT, np.abs(Q['phi'])) / 26, .15, 1)) * (T_ > 142); put(bc, rug(s), T_, a * .8, p); put(bc, splash(s, 1.), T_ + .02, a * w * .9, p)
    elif T_ < 303: y = float(np.interp(T_, TT, pos[:, 1])); put(bc, steel(s) if np.min(abs(HY - y)) < .52 else wood(s), T_, a * 1.15, p)
    elif T_ > 476: put(bl, rug(s), T_, a, p)
add(bh, db(-32)); add(wet(bh, HALL), db(-43)); add(bc, db(-28)); add(wet(bc, COR), db(-34)); add(bl, db(-31)); add(wet(bl, LOUNGE), db(-37)); del bh, bc, bl
# breath: mine, and only when it is quiet
b = bus()
def breath(T_, d, a, lo=300, hi=1900, s=0): n = int(d * SR); e = np.arange(n) / n; x = bp(rng(s + int(T_ * 10)).standard_normal((2, n + 400)), lo, hi, 1)[:, 400:]; b[:, int(T_ * SR):int(T_ * SR) + n] += (x / x.std() * np.sin(np.pi * e) ** 1.5 * a).astype(np.float32)
T_ = 130.2
while T_ < 300: k = 1.25 if T_ < 150 or 176 < T_ < 188 or T_ > 279 else .8; breath(T_, .95, .5 * k, 420, 2600); breath(T_ + 1.25, 1.25, .62 * k); T_ += 3.3 if k > 1 else 4.1
breath(384.5, .8, 2.3, 500, 4200); breath(385.5, 1.2, 1.6); T_ = 387.
while T_ < 402.5: breath(T_, .8, 1.1, 450, 3000); breath(T_ + 1., 1.1, 1.1); T_ += 2.6
breath(402.7, 1.0, 1.9, 500, 3800); T_ = 459.
while T_ < 545: breath(T_, 1., .45, 420, 2400); breath(T_ + 1.4, 1.4, .5); T_ += 4.6
add(b, db(-46)); add(wet(b, POOL), db(-49) * basin)
# ---------------------------------------------- the piano
def strings(s, F=(65.4, 77.8, 98., 116.5, 155.6, 196., 233.1, 311.1), d=5.): q = rng(s); return sum(modes(np.array([f, 2 * f * 1.001, 3 * f * 1.003, 4.02 * f]) * q.uniform(.992, 1.008), [2.4, 1.7, 1.1, .7], [1, .6, .35, .2], d, s + i, .004) * q.uniform(.3, 1) for i, f in enumerate(F))
pi = EV['piano']; b = bus(); put(b, slower(groan(1.6, 88, 60, 100), 1.6), 97.4, .5, -.4); n = int(2.9 * SR); e = np.arange(n) / SR; x = bp(rng(101).standard_normal(n), 70, 620, 1); put(b, x / x.std() * np.clip(e / 2.2, 0, 1) ** 1.5 * (1 + .6 * np.sin(2 * np.pi * np.cumsum(6 + 9 * e) / SR)), pi - 2.9, .9, -.3); put(b, strings(102, d=4.) * .25, pi - 2.6, .5, -.3); put(b, strings(103), pi - .25, 1.0, -.1); put(b, burst(3.5, 60, 1400, .62, 104, .03), pi, 2.4, 0); put(b, burst(2.5, 900, 7000, .42, 105, .06), pi + .06, .8, 0); put(b, modes([29, 44, 67], [1.4, 1., .6], [1, .7, .4], 5., 106, .01), pi, 2.2, 0); put(b, lp(strings(107, d=7.), 420), pi + .9, 1.4, 0); [put(b, lap(110 + k, 1.2), pi + 1.2 + k * .7, 1.2 * .85 ** k, (-1) ** k * .5) for k in range(9)]; add(b, db(-26)); add(wet(b, HALL), db(-24))
# ---------------------------------------------- the door
b = bus(); put(b, slower(groan(1.3, 210, 150, 120, .6), 2.2), 117.3, .32, .4); put(b, burst(.5, 200, 2400, .03, 121), 117.1, .5, .3); put(b, modes([68, 113, 181, 322, 610, 1150], [.9, .7, .5, .28, .14, .06], [1, .9, .7, .5, .3, .15], 3., 122) + burst(3., 60, 1800, .05, 123) * .9, EV['doorshut'], 2.6, -.2); put(b, modes([720, 1310, 2650], [.12, .08, .04], [1, .6, .3], .5, 124), EV['doorshut'] + .16, .5, -.2); add(b, db(-23)); add(wet(b, COR), db(-24)); add(wet(b, HALL), db(-31) * (1 - sm(129.5, 131)))
# ---------------------------------------------- she goes over: 250 to 269 degrees that should not be
b = bus(); q = rng(130)
for k in range(26): T_ = 246 + 24 * (k / 26) ** .9 + q.uniform(-.3, .3); put(b, slower(groan(q.uniform(1.4, 2.6), q.uniform(36, 70), q.uniform(28, 54), 131 + k, 1.1), q.uniform(1.3, 2.4)), T_, q.uniform(.4, 1.1), q.uniform(-.8, .8))
for k in range(34): T_ = 250 + 19 * q.random(); put(b, modes(np.array([180, 420, 910, 1700]) * q.uniform(.6, 1.7), [.12, .07, .04, .02], [1, .6, .4, .2], .5, int(q.integers(1e6))) + burst(.5, 200, 3000, .03, int(q.integers(1e6))) * .5, T_, q.uniform(.1, .7), q.uniform(-.9, .9))                      # everything that was loose
x = coloured(N, 1.5, 165) * win(248, 262, 270, 280); add(lp(x, 300), db(-29)); put(b, modes([24, 37, 55], [2.2, 1.6, 1.], [1, .8, .5], 7., 166, .1), 268.2, 2.4, 0); add(b, db(-29)); add(wet(b, COR), db(-29)); add(wet(b, HALL), db(-34))
b = bus(); [put(b, steel(170 + k), T_, a, 0) for k, (T_, a) in enumerate(((296.9, .8), (299.9, 1.2)))]; put(b, modes([1420, 2630, 4100], [.05, .03, .02], [1, .6, .3], .3, 175), 299.95, .7, 0); put(b, slower(groan(.9, 160, 110, 176), 1.6), 300.2, .5, 0); put(b, steel(178) * 1.5 + burst(.9, 300, 6000, .03, 179), FALL, 2.2, 0); put(b, slower(groan(.6, 240, 170, 180), 1.), FALL + .05, .7, 0); add(b, db(-25)); add(wet(b, HALL), db(-28)); n = int(2.2 * SR); e = np.arange(n) / SR; x = bp(rng(181).standard_normal((2, n)), 180, 1700, 1); x = x / x.std() * (e / 2.08) ** 1.8 * (e < 2.08); b = bus(); b[:, int(FALL * SR):int(FALL * SR) + n] = x; add(b, db(-23))
# ---------------------------------------------- under water
b = bus(); put(b, burst(3., 40, 1500, .40, 190, .004), HIT, 3.2, 0); put(b, modes([26, 41, 63], [1.4, 1., .6], [1, .8, .5], 5., 191, .01), HIT, 3., 0); add(b, db(-20)); add(wet(b, DEEP), db(-24)); q = rng(192); b = bus()
def bub(s, k=1.): q = rng(s); f = q.uniform(190, 900) * k; n = int(.12 * SR); e = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * e / .12)) / SR) * np.exp(-e / .028)).astype(np.float32)
for _ in range(420): T_ = HIT + .1 + q.exponential(1.5); put(b, bub(int(q.integers(1e6)), 1.2), T_, q.uniform(.1, .8), q.uniform(-.9, .9))
for _ in range(260): T_ = q.uniform(307, 383) if q.random() < .62 else q.uniform(404.2, 455); put(b, bub(int(q.integers(1e6))), T_, q.uniform(.05, .35), q.uniform(-.9, .9))
for T0 in (312., 324., 336., 349., 361., 372., 404.4, 414., 426., 438., 449.): [put(b, bub(int(q.integers(1e6)), .9), T0 + q.exponential(.5), q.uniform(.2, .7), q.uniform(-.3, .3)) for _ in range(26)]                                         # what I let out
add(lp(b, 1400), db(-34) * np.clip(under, 0, 1)); m = coloured(N, 1.9, 200); add(lp(m, 320) * (1 + .35 * slow(201, .2)), db(-31) * under); pr = sum(a * osc(f * (1 + .006 * slow(210 + i, .1)), 210 + i) for i, (f, a) in enumerate(((43., 1.), (57.5, .7), (86.3, .5), (129.7, .25), (172.4, .18)))); add(pr, db(-37) * under * (1 + .4 * slow(215, .12))); b = bus(); q = rng(220)
for k in range(30): T_ = 309 + 38 * k / 30 + q.uniform(-.5, .5); put(b, slower(groan(q.uniform(1.6, 2.8), q.uniform(24, 52), q.uniform(19, 40), 221 + k, 1.2), q.uniform(1.8, 3.2)), T_, q.uniform(.5, 1.3), q.uniform(-.8, .8))                                                        # she turns right over
for k in range(12): T_ = q.uniform(350, 452); put(b, slower(groan(2., q.uniform(26, 44), q.uniform(20, 36), 260 + k, 1.), 2.6), T_, q.uniform(.2, .5), q.uniform(-.8, .8))
b = lp(b, 520); add(b, db(-30) * (1 - dry)); add(wet(b, DEEP), db(-25) * (1 - sm(DRY - 1, DRY))); hb = bus(); T_ = 305.
while T_ < 455: g_ = .9 if T_ < 330 or T_ > 402 else .4; d = .86 if T_ < 316 else 1.05; x = modes([46, 71], [.09, .06], [1, .5], .4, 5, .008); put(hb, x, T_, g_, 0); put(hb, x, T_ + .29, g_ * .6, 0); T_ += d                            # a heart
add(hb, db(-29) * under)
# I come up where the bottom of the pool is the roof; later I let go again
b = bus(); put(b, burst(1.6, 220, 5200, .30, 280, .01), 384.32, 1.6, 0); [put(b, lap(281 + k, .8), 384.8 + k * 1.1, .9 * .93 ** k, (-1) ** k * .5) for k in range(17)]; put(b, burst(1.2, 120, 2400, .26, 299, .02), 403.95, 1.3, 0); add(b, db(-28)); add(wet(b, POOL), db(-28))
# ---------------------------------------------- the other ship: lamps, felt, no water anywhere
fl = sum(a * osc(60. * k, 300 + k) for k, a in ((2, 1.), (4, .55), (6, .28), (8, .16), (12, .10), (20, .05))); fl = fl * (1 + .05 * slow(310, 4.)); near = sm(408, DRY) ** 2; add(lp(fl, 420), db(-36) * under * near); rows = np.clip((at(np.minimum(Q['dark'], 900.)) - 129) / 300, 0, 1) ** .5; on = np.where(t < OFF0, 1., .25 + .75 * rows) * (t < OFF1 + .06); add(fl, db(-41) * dry * on); add(bp(coloured(N, .6, 311), 300, 2600, 1), db(-53) * dry * on)
b = bus(); put(b, slower(burst(.9, 200, 4200, .14, 320, .10)[::-1].copy(), 1.6), DRY - 1.4, 1.2, 0); put(b, modes([188, 402, 871], [.4, .3, .15], [1, .5, .3], 1.4, 321), DRY, .8, 0); n = int(20 * SR); e = np.arange(n) / SR; x = bp(rng(322).standard_normal((2, n)), 130, 900, 1); b[:, int(DRY * SR):int(DRY * SR) + n] += (x / x.std() * np.clip(e / 5, 0, 1) * (1 - np.clip((e - 13) / 7, 0, 1)) * .30).astype(np.float32); q = rng(323); [put(b, burst(.12, 200, 1300, .02, 330 + k), DRY + .5 + q.exponential(5.), q.uniform(.1, .4), q.uniform(-.6, .6)) for k in range(60)]; put(b, rug(340) * 1.5, 477.2, 1.6, 0); add(b, db(-31)); add(wet(b, LOUNGE), db(-35))
b = bus(); put(b, burst(.4, 150, 2200, .03, 350), 491.0, .7, 0); put(b, slower(groan(1.2, 120, 84, 351, .5), 2.), 491.3, .30, 0); put(b, burst(.8, 60, 500, .10, 352), 493.8, .8, 0); add(b, db(-29)); add(wet(b, LOUNGE), db(-31))
# the carpet heaves: surf with the water taken out of it
hv = coloured(N, 1.5, 360); k = .5 + .5 * np.sin(2 * np.pi * .083 * t + 1.2 * slow(361, .05)); add(lp(hv, 260) * (.35 + .9 * k ** 2), db(-31) * seaO); add(bp(coloured(N, .7, 362), 500, 2300, 1) * k ** 4, db(-45) * seaO); b = bus(); q = rng(363)
for k in range(10): put(b, slower(groan(2.2, q.uniform(26, 40), q.uniform(22, 34), 364 + k, .8), 2.4), 506 + k * 4.1 + q.uniform(-.8, .8), q.uniform(.3, .7), q.uniform(-.7, .7))                                                                                                      # the ship out there, on her side
add(lp(b, 400), db(-33)); add(wet(b, OPEN), db(-29)); b = bus(); D = Q['dark']; T_ = OFF0 + .8
while T_ < OFF1 - .35: d = max(float(np.interp(T_, TT, np.minimum(D, 3000.))) - 129, 4.); a = min(22. / d ** .85, 1.6); x = modes([74, 119, 233, 540], [.16, .11, .06, .02], [1, .8, .5, .3], .7, int(T_ * 100)); x = lp(x, float(np.clip(60000 / d, 300, 9000))); put(b, x, min(T_ + d / 343, OFF1 - .2), a, q.uniform(-.7, .7) * min(d / 60, 1)); T_ += .36
put(b, modes([58, 93, 171, 402], [.5, .35, .18, .06], [1, .8, .5, .3], 2., 380), OFF1 + .05, 1.8, 0); add(b, db(-23)); add(wet(b, OPEN), db(-24)); b = bus(); put(b, lap(390, 1.1), OFF1 + 1.0, 1.3, -.2); put(b, drop(391), OFF1 + 2.0, .8, .2); add(b, db(-33)); add(wet(b, HALL), db(-34))
# ---------------------------------------------- level
out *= still.astype(np.float32); out *= np.minimum(t / 1.0, 1) * (1 - sm(END - 1.3, END - .1)); out = hp(out, 22).astype(np.float32); pk = maximum_filter1d(np.abs(out).max(0), 960); gr = uniform_filter1d(np.minimum(1, .80 / np.maximum(pk, 1e-6)), 1400); out = np.clip(out * gr, -.97, .97); (R / 'audio').mkdir(exist_ok=True); wavfile.write(R / 'audio/liner.wav', SR, (out[:, :int(END * SR)].T * 32767).astype(np.int16))
rms = [20 * np.log10(np.sqrt((out[:, int(a * SR):int((a + 10) * SR)] ** 2).mean()) + 1e-9) for a in np.arange(0, END - 10, 10)]; print('level every 10 s', np.round(rms).astype(int).tolist(), 'peak', float(np.abs(out).max().round(3)), 'rolls', [round(x) for x in ext_])
