"""python sound.py   data/track.json -> audio/hum.wav   (48 kHz stereo; nothing is recorded, all of it is computed)
The rule of the place: what can be heard is real, what is silent is only drawn. So the room tone itself is the light of the sound: it goes with the lamps, comes back for a moment with every step, and is gone with the last line."""
import json, pathlib, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
R = pathlib.Path(__file__).resolve().parent; SR = 48000; J = json.load(open(R / 'data/track.json')); DUR = J['dur']; N = int(DUR * SR); t = np.arange(N) / SR; K = np.array(J['track'], np.float32); TT = np.arange(len(K)) / J['fps']
tr = lambda k: np.interp(t, TT, K[:, k]).astype(np.float32); sm = lambda a, b, x=t: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); db = lambda x: 10 ** (x / 20); win = lambda a, b, c, d: sm(a, b) * (1 - sm(c, d)); X, Y, YAW = tr(0), tr(1), tr(2)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x, axis=-1)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def coloured(n, slope, seed, chn=2):
    f = np.fft.rfftfreq(n, 1 / SR); w = np.maximum(f, 18.) ** (-slope / 2); w[f < 12] = 0; q = np.random.default_rng(seed); x = np.stack([np.fft.irfft(np.fft.rfft(q.standard_normal(n)) * w, n) for _ in range(chn)]); return (x / x.std()).astype(np.float32)
def slow(seed, f0, n=N): k = np.random.default_rng(seed).standard_normal(int(n / SR * f0 * 2) + 8); return np.interp(np.arange(n) / SR * f0 * 2, np.arange(len(k)), k).astype(np.float32)
def ir(lo, hi, n_s, seed, pre=.012, bright=6000):
    n = int(n_s * SR); x = np.zeros((2, n), np.float32); q = np.random.default_rng(seed); e = np.arange(n) / SR; F = [60, 160, 420, 1100, 2800, 7000, 16000]
    for i in range(6): r = lo * (hi / lo) ** (i / 5); x += (bp(q.standard_normal((2, n)), F[i], F[i + 1]) * np.exp(-6.91 * e / r) * (1. if F[i] < bright else .45)).astype(np.float32)
    x *= 1 - np.exp(-e / .02); p = int(pre * SR); x = np.pad(x, ((0, 0), (p, 0)))[:, :n]; return x / np.sqrt((x ** 2).sum() / 2)
ROOM, COR, VOID = ir(1.1, .35, 1.6, 7, .015, 2500), ir(.8, .3, 1.1, 6, .004), ir(9., 2.4, 8., 8, .05, 2500)
wet = lambda x, h: np.stack([fftconvolve(x[i], h[i])[:x.shape[1]] for i in (0, 1)]).astype(np.float32); bus = lambda n=N: np.zeros((2, n), np.float32)
def put(b, x, at, gain=1., pan=0.):
    i = int(at * SR); x = np.atleast_2d(np.asarray(x)); x = np.repeat(x, 2, 0) if len(x) == 1 else x; a = np.array([np.cos((np.clip(pan, -1, 1) + 1) * np.pi / 4), np.sin((np.clip(pan, -1, 1) + 1) * np.pi / 4)]) * 1.414; j0 = max(0, -i); n = min(x.shape[1] - j0, b.shape[1] - max(i, 0))
    if n > 0: b[:, max(i, 0):max(i, 0) + n] += (x[:, j0:j0 + n] * a[:, None] * gain).astype(np.float32)
class Snd(np.ndarray):
    """sounds of different length can be added"""
    def __add__(a, b):
        a = np.asarray(a); b = np.asarray(b)
        if b.ndim and a.shape[-1] != b.shape[-1]: n = max(a.shape[-1], b.shape[-1]); a, b = [np.pad(x, [(0, 0)] * (x.ndim - 1) + [(0, n - x.shape[-1])]) for x in (a, b)]
        return np.add(a, b).view(Snd)
def modes(F, D, A, dur, seed=0, hit=.001): n = int(dur * SR); e = np.arange(n) / SR; q = np.random.default_rng(seed); return (sum(a * np.exp(-e / d) * np.sin(2 * np.pi * f * e + q.uniform(0, 6)) for f, d, a in zip(F, D, A)) * (1 - np.exp(-e / hit))).astype(np.float32).view(Snd)
def burst(dur, lo, hi, dec, seed, at=.001): n = int(dur * SR); e = np.arange(n) / SR; x = bp(np.random.default_rng(seed).standard_normal(n + 400), lo, hi)[400:]; return (x / x.std() * np.exp(-e / dec) * (1 - np.exp(-e / at))).astype(np.float32).view(Snd)
def groan(dur, f0, f1, seed, rough=1.):
    n = int(dur * SR); e = np.arange(n) / SR; q = np.random.default_rng(seed); f = np.interp(e, np.linspace(0, dur, 9), np.linspace(f0, f1, 9) * q.uniform(.86, 1.16, 9)); s = np.cumsum(f) / SR % 1; x = np.exp(-s * 7) * (1 + rough * .5 * q.standard_normal(n)); x -= x.mean(); y = 0
    for c, w in ((5.3, 1.), (9.1, .7), (14.7, .5), (23., .32)): y = y + bp(x, max(f0 * c * .9, 25), min(f0 * c * 1.12, 18000), 1) * w
    return (y / y.std() * np.sin(np.pi * np.arange(n) / n) ** .5).astype(np.float32)
def scratch(dur, seed, rate=7., lo=1400, hi=7200):
    """a pencil: short strokes of noise over the tooth of the paper"""
    n = int(dur * SR); q = np.random.default_rng(seed); x = np.zeros(n, np.float32); at = 0.
    while at < dur - .05:
        L = q.uniform(.45, 1.1) / rate; m = int(L * SR); e = np.arange(m) / m; c = q.uniform(.75, 1.3); g = bp(q.standard_normal(m + 600), lo * c, hi * c, 1)[600:]; g *= np.sin(np.pi * e) ** .7 * (1 + .6 * np.sign(np.sin(2 * np.pi * q.uniform(90, 190) * np.arange(m) / SR)) * q.uniform(.2, .6)); i = int(at * SR); k = min(m, n - i); x[i:i + k] += (g[:k] / g.std() * q.uniform(.45, 1)).astype(np.float32); at += L * q.uniform(.8, 1.25) + (q.uniform(.1, .5) if q.random() < .10 else 0)
    return x
pan_of = lambda px, py, i: float(np.clip(np.sin(np.arctan2(px - X[i], py - Y[i]) - YAW[i]), -.9, .9)); at_ = lambda T: min(int(T * SR), N - 1)
# ================================================================ how much of the world can be heard at my ear: the same number the picture uses
steps = J['steps']; near = np.zeros(N, np.float32)
for s in steps:
    T = s['t']; hold, f = (3.4 / 3.2, 1.3 / 3.2) if T < 19 else (1.5 / 3.2, 1.5 / 3.2)
    if 13.5 < T < 38: q = .35 if T < 19 else -.30; near = np.maximum(near, sm(T, T + .07) * (1 - sm(T + hold + q, T + hold + q + (f * 2.2 if T < 19 else .62))) * (1. if T < 19 else .82))
st = K[:, 4]; stS = [np.interp(t, TT, (np.round(st) == k).astype(np.float32)) for k in range(4)]; stS = [uniform_filter1d(x.astype(np.float64), int(.09 * SR)).astype(np.float32) for x in stS]
rows = np.ones(N, np.float32)
for r in J['rows']: rows -= sm(r['t'], r['t'] + .03) / len(J['rows']) * .985
hall0 = rows * (1 - sm(13.0, 13.35)); corr = win(45.6, 46.2, 75., 77.)
REAL = np.clip(hall0 + near * win(13.5, 14, 37.4, 38.4) + .80 * win(40.2, 41.6, 45.2, 46.2) + corr * (stS[1] + .75 * stS[2]), 0, 1.1) + .0 * t
# ================================================================ the hum of the lamps: mains and its partials. When it thins out the partials go from the top
def mains(det, seed, lv, bright): return sum(a * np.sin(2 * np.pi * 60 * m * det * t + p + .5 * slow(seed + m, .3)) * np.clip(lv * (1 + bright * 3) - m * .045, 0, 1) for m, a, p in ((1, .30, 0), (2, 1., .4), (3, .16, 1.), (4, .46, 2.), (6, .24, .3), (8, .13, 1.1), (10, .08, 2.2), (14, .05, .7), (20, .03, 1.9), (28, .018, .2)))
hum = np.stack([mains(1., 10, REAL, .3), mains(1.0007, 60, REAL, .3)]); air = coloured(N, 1.0, 1) * .30 + bp(coloured(N, .35, 2), 160, 5200, 1) * (.30 + .04 * slow(6, .23)) + lp(coloured(N, 1.9, 3), 130) * .55
breath_l = np.interp(t, TT, K[:, 12]) / .34; lv = REAL ** 1.35 * (1 + .25 * breath_l * (t < 13)); mix = hum * lv * db(-27) + air * REAL ** 1.6 * db(-27.5); buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * np.clip(slow(21, 9.), 0, 3); mix += bp(buzz, 400, 6000, 1) * stS[2] * corr * db(-33)
mix += lp(coloured(N, 2.2, 31), 70) * stS[3] * corr * db(-17) + np.stack([np.sin(2 * np.pi * 36 * t + slow(32, .2)), np.sin(2 * np.pi * 36.4 * t + slow(33, .2))]) * stS[3] * corr * db(-21)
# the inside of my own head, when nothing else is left
quiet = np.clip(1 - REAL * 2.2, 0, 1) * np.clip(win(13.2, 14.4, 46, 47) + corr + win(143.1, 145, 162.8, 163.6), 0, 1); hb = bus()
for i, T in enumerate(np.arange(13.9, 47, .94)): put(hb, modes([46, 71], [.07, .05], [1, .5], .5, 1, .012), T, .9); put(hb, modes([52, 80], [.05, .04], [1, .4], .4, 2, .012), T + .27, .55)
for i, T in enumerate(np.arange(143.9, 162.6, 1.02)): put(hb, modes([46, 71], [.07, .05], [1, .5], .5, 1, .012), T, .9 * (1 - .5 * (T - 143.9) / 19)); put(hb, modes([52, 80], [.05, .04], [1, .4], .4, 2, .012), T + .29, .5)
mix += hb * quiet * db(-20) + np.stack([np.sin(2 * np.pi * 7350 * t), np.sin(2 * np.pi * 7362 * t)]) * quiet * db(-62) + lp(coloured(N, 1.6, 34), 900) * quiet * db(-50)
# ================================================================ the rows of lamps go out
b = bus()
for r in J['rows']:
    d = max(r['y'] + 10, 2.); g = np.clip(7 / d, .10, 1.2); i = r['i']; put(b, modes([58, 91, 143], [.16, .11, .06], [1, .7, .4], .8, i) * 1.3 + burst(.5, 90, 900, .05, i) * .25, r['t'], g); put(b, burst(.12, 1200, 8000, .006, 40 + i) * .30 + modes([1900, 3100, 4700], [.03, .02, .012], [.5, .4, .3], .2, i), r['t'] + .004, g * .5, .25 * (-1) ** i)
mix += b * db(-13) + wet(b, VOID) * db(-15) * (1 - sm(13.25, 13.5))
# ================================================================ my steps. On the carpet of the photograph they are soft; in the drawing each one lets the sound of the room out again
b, v = bus(), bus(); NOTE = [0, 3, 7, 10, 14]; hue = lambda k: NOTE[k % 5]
for s in steps:
    T, k, p = s['t'], s['k'], .16 * s['side']; a = np.random.default_rng(k).uniform(.85, 1.15); drawn = 13.4 < T < 38 or 103 < T < 113; put(b, burst(.16, 70, 420, .030, k) * .55 + modes([62, 88, 131], [.045, .035, .02], [1, .6, .3], .3, k) + burst(.10, 900, 4200, .016, k + 400, .004) * .10, T - .004, a, p); put(b, burst(.12, 700, 3600, .03, k + 800, .012) * .07, T - .09, a, p)
    if drawn:
        first = T < 19; L = 2.6 if first else 1.7; n = int(L * SR); e = np.arange(n) / SR; env = (1 - np.exp(-e / .05)) * np.exp(-e / (L * .30)) * np.clip((L - e) / .3, 0, 1); f0 = 120 * 2 ** (-(k % 3) / 12 * 0); x = np.stack([sum(q * np.sin(2 * np.pi * f0 * m * d * e + m) for m, q in ((1, 1.), (1.5, .38), (2, .42), (3, .24), (4, .16), (6, .10), (9, .05))) for d in (1., 1.0016)]) * env; put(v, x, T, .9 if first else .55, p * .5); put(v, modes([60, 90], [.35, .2], [1, .5], 1.4, k), T, 1.2 if first else .55)
        sh = bp(np.random.default_rng(k).standard_normal((2, n)), 2200, 9000, 1) * np.exp(-((e - .22) / .16) ** 2); put(v, sh, T, .10)                        # the ring, as it runs away over the floor
        m = int(.5 * SR); br = bp(np.random.default_rng(k + 50).standard_normal((2, m)), 1800, 6500, 1) * np.sin(np.pi * np.arange(m) / m) ** 2 * (1 + .8 * np.sign(np.sin(2 * np.pi * 37 * np.arange(m) / SR))); put(v, br, T + (1.55 if first else .95), .07)      # and the brush that takes it back
    if J['peak'][0] < T < J['implo'][0]:
        z = sm(114, 122, np.array([T]))[0]; f = 120 * 2 ** (hue(k) / 12); L = 2.4; n = int(L * SR); e = np.arange(n) / SR; x = np.stack([sum(q * np.sin(2 * np.pi * f * m * d * e + m + 1.1 * np.sin(2 * np.pi * f * m * .5 * e) * np.exp(-e / .25)) for m, q in ((1, 1.), (2, .5), (3, .3), (5, .12))) for d in (1., 1.003)]) * (1 - np.exp(-e / .012)) * np.exp(-e / .55); put(v, x, T, .8 * z, p * 2.5)
mix += b * db(-21.5) + wet(b, ROOM) * db(-25) * np.clip(REAL + .2, 0, 1) + v * db(-20) + wet(v, VOID) * db(-31)
# ================================================================ water: a small round sound, and its ring
def plip(n): q = np.random.default_rng(n); f = q.uniform(880, 1180); m = int(.13 * SR); e = np.arange(m) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * e / .13)) / SR) * np.exp(-e / .024) * (1 - np.exp(-e / .002))
b = bus()
for D, tune in ((J['drip'], 0), (J['drip2'], 1)):
    for n, T in enumerate(D['t']):
        i = at_(T); d = np.hypot(D['p'][0] - X[i], D['p'][1] - Y[i]); p = pan_of(D['p'][0], D['p'][1], i); g = 1 / (1 + d / 4); put(b, plip(n), T + .01, g * 1.1, p); f = 960 * (1 if not tune else 2 ** (NOTE[n % 5] / 12)); put(b, modes([f, f * 1.505, f * 2.76], [.9, .6, .25], [.22, .12, .06], 2.6, n, .006), T + .02, g, p)
for n in range(16): T = 47 + n * 1.83; i = at_(T); put(b, plip(80 + n), T, .7 * float(stS[2][i] + .25 * stS[3][i]), .5 * (-1) ** n)
mix += b * db(-18) + wet(b, VOID) * db(-23)
# ================================================================ the figure made of ink: a pencil that never stops. Louder the nearer it stands, only where the world is drawn
ink = np.where(K[:, 6] > -900, 1., 0.); di = np.hypot(K[:, 5] - K[:, 0], K[:, 6] - K[:, 1]); near_ = np.interp(t, TT, uniform_filter1d(np.where(ink > 0, 1 / (1 + (di / 5.) ** 1.5), 0), 5)).astype(np.float32); b = np.stack([scratch(DUR, 5), scratch(DUR, 6)]) * .5 + scratch(DUR, 7) * .8; b = b + .6 * lp(scratch(DUR, 9, 5., 300, 1500), 1600); vis = np.clip(1 - .8 * REAL * (t < 47), 0, 1) * (1 - sm(161, 162.8)); mix += b * near_ * vis * db(-19) * np.where(t > 143, .9, np.where(t > 46, 2.0, 2.6)) + lp(b, 700) * near_ * vis * db(-12) * (t > 46)
# ================================================================ the door: a warm low tone under the hand, and a hinge
T = J['touch']['t']; e = t - T; w = np.clip(e, 0, 99); rose = win(T, T + 1.4, 45.6, 48.); mix += np.stack([sum(a * np.sin(2 * np.pi * f * d * t + slow(70 + i, .15)) for i, (f, a) in enumerate(((60, 1.), (90, .6), (120, .5), (151, .34), (180, .3), (226.5, .22), (302, .12)))) for d in (1., 1.0014)]) * rose * db(-26) * (1 + .35 * np.sin(2 * np.pi * .55 * w)); b = bus(); put(b, modes([52, 78, 131, 210], [.5, .3, .14, .07], [1, .7, .5, .3], 1.6, 3, .004) + burst(.2, 120, 1200, .03, 5) * .3, T, 1.1, .1); put(b, scratch(1.2, 77, 3., 500, 2500) * .10, T - 1.0)
n0, n1 = J['open']; put(b, groan(n1 - n0 + .5, 19, 41, 91, .7) * .16, n0 - .1, 1., .3); put(b, modes([410, 870, 1660], [.03, .02, .01], [1, .6, .4], .2, 6) * .5 + burst(.08, 800, 5000, .008, 7) * .3, n0 - .25, .9, .4); mix += b * db(-13) + wet(b, ROOM) * db(-17)
# ================================================================ the corridor: every front that passes is a page of time
b = bus(); P = [f for f in J['fr']]
for j, f in enumerate(P):
    T0 = f['t']; i0 = at_(T0); far = 'far' in f; d = abs(f['p'][1] - Y[i0]); arr = T0 + d / (J['C'] + (.97 if far else 0)) if d > .6 else T0; L = 1.3; n = int(L * SR); e = np.arange(n) / SR - .62; x = bp(np.random.default_rng(600 + j).standard_normal((2, n)), 240, 3800, 1); x = x / x.std() * np.where(e < 0, np.exp(e / .22), np.exp(-e / .10)); x += modes([48, 73], [.22, .15], [1, .6], L, j)[None] * 1.6 * (e > 0) if far else 0
    if arr < 75.5: put(b, x, arr - .62, (.50 if far else .16), 0)
mix += b * corr * db(-17) + wet(b, COR) * corr * db(-22); b = bus()
for L_, off, v_, g in ((4.6, .2, 1.45, .5), (9.5, .9, 1.45, .3), (6.5, .6, 1.45, .4)):                                      # the others, walking
    for n, T in enumerate(np.arange(46.6 + off * .5, 75.4, .73 / v_ * 1.02)): put(b, burst(.14, 90, 900, .028, 1200 + n) + modes([70, 104], [.04, .03], [1, .5], .25, n) * .8, T, g / (1 + L_ / 5) * 2.2, .28 * (-1) ** n)
mix += (b * .4 + wet(b, COR)) * db(-25) * corr * np.clip(stS[1] + stS[2] + .5 * stS[3], 0, 1)
def shepard(s, f0, K_, seed, width=1.25, det=1.):
    out = np.zeros(len(s)); q = np.random.default_rng(seed)
    for k in range(K_): o = (k + s) % K_; f = f0 * 2. ** o * det; out += np.exp(-((o - K_ / 2) / width) ** 2 / 2) * np.sin(2 * np.pi * np.cumsum(f) / SR + q.uniform(0, 6))
    return out
s_ = np.interp(t, [0, 46, 76, 92, 104, 113, 139, 143, 173], [0, 0, 2.2, 2.2, -.2, 0, 3.6, 7.5, 7.5]); lev = np.interp(t, [0, 46, 50, 60, 72, 76, 84, 92, 100, 104.4, 106, 113, 120, 130, 138, 139.2, 142.2, 142.95, 143.05, 173], [-90, -70, -46, -38, -31, -42, -48, -37, -30, -30, -70, -56, -42, -33, -27, -26, -19, -18, -90, -90]); mix += np.stack([shepard(s_, 30, 8, 1), shepard(s_, 30, 8, 2, det=1.0035)]) * 10 ** (lev / 20)
# ================================================================ the room and the window: rose tone, glass, then the walls lie down
rm = win(75.5, 77.5, 103.5, 105.2); roomt = win(75.6, 77., 110.5, 112.5); mix += np.stack([sum(a * np.sin(2 * np.pi * f * d * t + slow(90 + i, .18)) for i, (f, a) in enumerate(((60, .8), (120, 1.), (180, .25), (240, .35), (360, .14)))) for d in (1., 1.001)]) * roomt * (1 - .75 * win(101.5, 103, 109, 111)) * db(-35) + air * roomt * db(-36) * (1 - .6 * win(101.5, 103, 109, 111)); b = bus(); put(b, modes([1240, 2110, 3390, 5200], [.7, .5, .3, .15], [.5, .35, .2, .1], 2., 2, .003), 79.6, .35, .15); put(b, groan(5.4, 13, 24, 31, .8) * .5, 84.0, 1.); put(b, groan(4.6, 21, 15, 32, .6) * .35, 86.0, 1., -.4); put(b, groan(5., 17, 30, 33, .6) * .35, 85.4, 1., .4)
for i, T in enumerate(J['thud']): put(b, modes([31, 44, 67, 109], [.9, .6, .3, .12], [1, .9, .6, .35], 3., i, .004) * 1.25 + burst(1.2, 60, 900, .12, 300 + i) * .35, T, 1.15, [0, .6, -.6, 0][i]); put(b, burst(1.6, 1500, 7000, .25, 330 + i, .02) * .05, T + .03, 1., [0, .6, -.6, 0][i])
mix += b * db(-18.5) + wet(b, VOID) * db(-20.5)
# ================================================================ the hollow: an accordion as large as a town. It breathes, and it is being closed
hol = win(84.5, 91, 102.8, 105.0); press = sm(91.5, 104.2); f = 60 * 2. ** (-press * 5 / 12 + .02 * slow(41, .4)); reeds = np.stack([sum(a * np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f * m * d) / SR + m)) * (.6 + .4 * np.clip(1 + slow(130 + i, .35), 0, 2)) for i, (m, a) in enumerate(((1, .9), (1.5, .5), (2, .55), (2.4, .3), (3, .32), (4, .16), (4.8, .1)))) for d in (1., 1.0045)]); reeds = lp(reeds, 900, 1); wind = bp(coloured(N, .9, 42), 120, 2600, 1) * (.6 + .4 * np.sin(2 * np.pi * .19 * t)); fold = scratch(DUR, 44, 2.2, 250, 1900) * .5 + scratch(DUR, 45, 3.1, 600, 3800) * .3; mix += (reeds * db(-21) * (.45 + .9 * press) + wind * db(-24) * (.6 + .8 * press) + fold * db(-25) * press * (1 - press) * 3.2) * hol
far_l = np.stack([sum(np.sin(2 * np.pi * 120 * 2 ** (c / 1200) * m * t + c + m) * a for c in (-31, -13, 4, 17, 38) for m, a in ((1, .3), (2, .18), (4, .06))) for _ in (0, 1)]); mix += far_l * win(78, 88, 100, 104) * db(-36) * (1 + .3 * slow(47, .3))
# I meet myself: all the air goes out, one heart, two breaths at once
b = bus(); T = J['meet']; put(b, burst(1.6, 300, 2400, .5, 61, .5) * .5, T - 1.5, 1., 0); put(b, modes([41, 62], [.5, .3], [1, .6], 2., 5, .01) * 1.5, T - .35, 1.); n = int(1.2 * SR); x = bp(np.random.default_rng(64).standard_normal((2, n)), 400, 3400, 1); put(b, x / x.std() * np.sin(np.pi * np.arange(n) / n) ** 2 * .22, T + .4, 1.); hush = 1 - .93 * win(T - .5, T - .05, T + 1.1, T + 3.2); mix = mix * hush + b * db(-14) + wet(b, VOID) * db(-20)
# ================================================================ where every sound is visible: the same partials as the first minute, now each one a colour
pk = win(112.5, 121, 139.0, 139.6); z = np.interp(t, TT, K[:, 7]); org = 0
for i, (m, a, T) in enumerate(((1, .8, 112), (2, 1., 112.5), (3, .6, 114), (4, .55, 116), (5, .40, 118.5), (6, .42, 121), (7, .28, 123), (9, .26, 125), (10, .22, 127.5), (11, .16, 129.5), (14, .14, 131.5), (15, .14, 133), (18, .10, 135), (22, .08, 136.5))): v = np.clip(1 + .6 * slow(200 + i, .16), .15, 2.2) * sm(T, T + 4); org = org + np.stack([np.sin(2 * np.pi * 60 * m * d * t + .9 * slow(220 + i, .3) + o) for d, o in ((1., 0.), (1.0011 + .0004 * i, 1.3))]) * a * v
beat = 1 + .35 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 113, 139], [.3, .33, 3.4])) / SR); mix += org * win(112, 115, 139.1, 139.5) * db(-24.5) * beat * (1 + .5 * sm(130, 138)) + wet(np.asarray(org, np.float32) * win(113, 118, 139.0, 139.3), VOID) * db(-32)
ah = 0                                                                                                       # the paper on the walls opens: it has been holding its breath
for i, (f, q) in enumerate(((320, 1.), (720, .8), (1150, .6), (2500, .3))): ah = ah + bp(coloured(N, .4, 50 + i), f * .9, f * 1.1, 1) * q
mix += ah * win(116, 127, 139, 139.4) * np.clip(np.sin(2 * np.pi * .23 * t), -.25, 1) ** 1 * db(-23); mix += bp(coloured(N, .1, 57), 2500, 11000, 1) * win(117, 130, 139.1, 139.5) * db(-40) * (1 + .8 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 113, 139], [.5, .6, 7.])) / SR))
# ================================================================ it all goes back into one point, and then there is nothing
a, c = J['implo']; ia, ic = int(a * SR), int(c * SR); L = ic - ia; e = np.linspace(0, 1, L); src = mix[:, ia - int(3.2 * SR):ia][:, ::-1]; pos = np.clip((1 - (1 - e) ** 2.4 * 1.0) * (src.shape[1] - 2), 0, src.shape[1] - 2); rev = np.stack([np.interp(pos, np.arange(src.shape[1]), src[k]) for k in (0, 1)]) * (1.25 * e ** 1.3 + .15); suck = bp(np.random.default_rng(71).standard_normal((2, L)), 200, 6000, 1); suck = suck / suck.std() * (e ** 3.2) * db(-17); tail = np.ones(L); tail[-int(.012 * SR):] = np.linspace(1, 0, int(.012 * SR)); mix[:, ia:ic] = mix[:, ia:ic] * (1 - .9 * sm(0, .35, e)) + (rev + suck) * tail * (1 - .0 * e); mix[:, ic:ic + int(.35 * SR)] *= np.linspace(0, 0, int(.35 * SR)); b = bus(); put(b, modes([1650, 2900], [.008, .005], [1, .6], .06, 8) * .5 + modes([38], [.35], [1.], 1.4, 9, .004) * 1.2, c, .9); mix += b * db(-15)
# ================================================================ paper
pe = win(143.8, 146.5, 160.5, 163.0); lines = scratch(DUR, 91, 3.4, 1800, 8200); hands = scratch(DUR, 92, 9., 1100, 5200); mix += np.stack([lines * .8, np.roll(lines, 4000) * .5]) * win(144.2, 147, 150.5, 153.5) * db(-33) + np.stack([hands, hands * .75]) * win(153.6, 154.4, 159.4, 160.6) * db(-28) + np.stack([np.roll(hands, 9000) * .6, hands]) * win(155., 156, 162.0, 162.9) * db(-34); rub = bp(coloured(N, .6, 93), 500, 3000, 1) * np.clip(np.sin(2 * np.pi * 3.3 * t) + .2, 0, 1) ** .6; mix += rub * win(155.5, 157, 161.8, 162.8) * db(-31); b = bus()
for k, T in enumerate((147.8, 150.2, 152.7, 155.3)): n = int(1.5 * SR); x = bp(np.random.default_rng(840 + k).standard_normal((2, n)), 350 if k % 2 else 600, 2600 if k % 2 else 3900, 1); put(b, x / x.std() * np.sin(np.pi * np.arange(n) / n) ** 2, T, .5 - .07 * k)
for k, T in enumerate(np.arange(146.6, 157, 1.16)): put(b, burst(.09, 900, 5200, .010, 870 + k) * .8 + modes([240, 390], [.02, .014], [.6, .4], .1, k), T, .22 + .05 * k, .05 * (-1) ** k)
mix += b * db(-27); dead = 1 - win(162.9, 163.5, J['tick'] - .02, J['tick']); mix *= dead
# ================================================================ a starter ticks. The hum comes back, and with it the first picture
T = J['tick']; b = bus()
for d, g in ((0, 1.), (.085, .5), (.21, .75)): put(b, modes([1830, 2960, 4420, 6900], [.035, .022, .014, .006], [1, .7, .5, .3], .3, 4) + burst(.05, 1500, 9000, .003, 3) * .4, T + d, g * .55, .04); put(b, modes([62, 95], [.10, .06], [1, .5], .5, 3) * .5, T + d, g)
mix += b * db(-13) + wet(b, VOID) * db(-18); up = sm(T + .3, T + 3.6); R2 = up * (t > T); hum2 = np.stack([mains(1., 10, R2, .3), mains(1.0007, 60, R2, .3)]); mix += hum2 * R2 * db(-27) + air * R2 ** 1.3 * db(-27.5); n = int(3.2 * SR); e = np.arange(n) / n; x = bp(np.random.default_rng(99).standard_normal((2, n)), 150, 2400, 1); tmp = bus(); put(tmp, x / x.std() * np.sin(np.pi * e) ** 2 * e, T + .3); mix += tmp * db(-24)
# ================================================================ master: the end runs into the beginning, so a small overlap of the first bars is folded over the last ones
fade = int(.5 * SR); u = np.linspace(0, 1, fade); tail = mix[:, -fade:].copy(); lead = mix[:, :fade].copy(); mix[:, -fade:] = tail * (1 - u) ** .5 + (lead[:, ::1] * 0 + tail) * (1 - (1 - u) ** .5); mix[:, :int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR)); mix = hp(mix, 24); g = db(float(sys.argv[1]) if len(sys.argv) > 1 else 0); mix = mix * g
pk_ = maximum_filter1d(np.abs(mix).max(0), int(.004 * SR)); red = np.minimum(1, db(-1.6) / np.maximum(pk_, 1e-6)); red = uniform_filter1d(red, int(.004 * SR)); mix = np.clip(mix * red, -db(-1.2), db(-1.2)); (R / 'audio').mkdir(exist_ok=True); wavfile.write(R / 'audio/hum.wav', SR, (mix.T * 8388607 * 256).astype(np.int32))
for a in range(0, int(DUR), 8): s = mix[:, a * SR:(a + 8) * SR]; print(a, round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1), round(20 * np.log10(np.abs(s).max() + 1e-9), 1), end=' | ')
print('least gain', round(float(red.min()), 2))
