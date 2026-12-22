"""python sound.py    data/story.npz + data/events.json -> audio/duck.wav (48 kHz stereo, everything computed)
The larger the duck, the lower and longer it squeaks. The ring rubs, the joints of the slides knock past at the speed of the ride, and every hall answers in its own size."""
import json, numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt, fftconvolve; from scipy.ndimage import gaussian_filter1d as gs, uniform_filter1d
import os; DIR = os.environ.get('DIR', 'data'); SR = 48000; Q = np.load(f'{DIR}/story.npz'); E = json.load(open(f'{DIR}/events.json')); J = json.load(open(f'{DIR}/story.json')); FPS = 24; END = E['end']; N = int((END + .5) * SR); T = np.arange(N, dtype=np.float32) / SR; TR, RA, HA = Q['track'], Q['raft'], Q['hall']; NF = len(TR); TF = np.arange(NF) / FPS; CH = J['ch']; rng = np.random.default_rng; db = lambda x: 10 ** (x / 20)
out = np.zeros((2, N), np.float32); at = lambda a: np.interp(T, TF, a).astype(np.float32); sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def add(x, g=1.): global out; out[:, :x.shape[-1]] += (x * g).astype(np.float32)[..., :N]
def filt(x, lo, hi, o=2): s = butter(o, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band', output='sos') if lo and hi else butter(o, hi / (SR / 2), 'low', output='sos') if hi else butter(o, lo / (SR / 2), 'high', output='sos'); return sosfilt(s, x, axis=-1).astype(np.float32)
def coloured(n, a, seed, ch=2):
    """noise with a slope of 1 / f^a"""
    m = 1 << 19; q = rng(seed); f = np.fft.rfftfreq(m, 1 / SR); f[0] = 20; w = np.maximum(f, 18) ** (-a / 2); o = []
    for c in range(ch): x = np.fft.irfft(w * (q.normal(size=len(f)) + 1j * q.normal(size=len(f))), m).astype(np.float32); x /= x.std(); k = 4096; r = np.linspace(0, 1, k, dtype=np.float32); y = x[:m - k].copy(); y[:k] = y[:k] * r ** .5 + x[m - k:] * (1 - r) ** .5; o.append(np.resize(np.roll(y, c * 7919), n))
    return np.stack(o)
def ir(rt, bright, seed, pre=.01, low=1.):
    """a room: rt in seconds, bright: how much longer the low end stays"""
    n = int(rt * 1.15 * SR); q = rng(seed); t = np.arange(n) / SR; o = np.zeros((2, n), np.float32)
    for lo, hi, k in ((60, 250, low), (250, 900, 1.), (900, 3200, .72), (3200, 9000, .38 * bright)): x = filt(q.normal(size=(2, n)), lo, hi, 1); o += (x / x.std() * np.exp(-6.9 * t / (rt * k)) * (1.4 if lo < 250 else 1 if lo < 900 else .7 if lo < 3200 else .4 * bright)).astype(np.float32)
    o *= np.minimum(t / .02, 1); p = int(pre * SR); o = np.pad(o, ((0, 0), (p, 0))); return o / np.sqrt((o ** 2).sum(1, keepdims=True))
ROOM = dict(h0=(1.0, 1.1, .006, 1.1), h1=(2.3, 1., .02, 1.2), h2=(4.2, .8, .035, 1.2), h3=(6.5, .55, .05, 1.35), h4=(5.2, .8, .05, 1.2), h5=(10., .45, .12, 1.4), h6=(14., .32, .2, 1.5), h7=(.45, .5, .004, .8)); IR = {k: ir(a, b, i + 5, c, d) for i, (k, (a, b, c, d)) in enumerate(ROOM.items())}
SPAN = [(n, a, a + d) for n, a, d in E['halls']]; hall = lambda t: next((n for n, a, b in SPAN if a <= t < b), 'h0')
BUS = {}                                                                                        # what sounds in each stay, before the room answers
def bus(t): i = next((k for k, (_, a, b) in enumerate(SPAN) if a <= t < b), len(SPAN) - 1); n, a, b = SPAN[i]; return BUS.setdefault(i, np.zeros((2, int((b - a + 16) * SR)), np.float32)), int((t - a) * SR), i
def put(x, t, g=1., pan=0., wet=1., dry=1.):
    """a sound at t. pan -1 .. 1"""
    x = np.asarray(x, np.float32); l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414; i = int(t * SR); a = max(-i, 0); n = min(len(x), N - i)
    if n <= a: return
    s = x[a:n] * g; out[0, i + a:i + n] += s * l * dry; out[1, i + a:i + n] += s * r * dry
    if wet: B, k, _ = bus(t); m = min(len(s), B.shape[1] - k - a); B[0, k + a:k + a + m] += s[:m] * l * wet; B[1, k + a:k + a + m] += s[:m] * r * wet
def burst(d, lo, hi, tau, seed, att=.002): n = int(d * SR); e = np.arange(n) / SR; x = filt(rng(seed).normal(size=n + 600), lo, hi, 1)[600:]; return (x / x.std() * np.exp(-e / tau) * (1 - np.exp(-e / att))).astype(np.float32)
def modes(f, tau, a, d, seed=0, att=.0008): e = np.arange(int(d * SR)) / SR; q = rng(seed); return (sum(k * np.sin(2 * np.pi * g * e + q.uniform(0, 6.28)) * np.exp(-e / u) for g, u, k in zip(f, tau, a)) * (1 - np.exp(-e / att))).astype(np.float32)
def plus(*x): n = max(map(len, x)); o = np.zeros(n, np.float32); [o.__setitem__(slice(0, len(y)), o[:len(y)] + y) for y in x]; return o
def drop(s, big=1.): q = rng(s); f = q.uniform(620, 1900) / big; n = int(.3 * big ** .5 * SR); e = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.minimum(e / .035, 1))) / SR) * np.exp(-e / (.032 * big ** .5)) * (1 - np.exp(-e / .001))).astype(np.float32)
def lap(s, d=.5): n = int(d * SR); e = np.arange(n) / SR; q = rng(s); x = filt(q.normal(size=n + 400), 240, 1700, 1)[400:]; return (x / x.std() * np.sin(np.pi * np.minimum(e / d, 1)) ** 2 * (1 + .8 * np.sin(2 * np.pi * q.uniform(7, 13) * e))).astype(np.float32)
def squeak(size, seed=0, short=1.):
    """a rubber duck: a reed blown by the air inside it, in and out. pitch goes with the square root of the size"""
    k = (size / .10) ** .5; d1, d2 = .17 * k ** .92 * short, .26 * k ** .92 * short; f0 = 1180. / k * (1.6 if short < 1 else 1.); q = rng(seed + int(size * 10)); o = []
    for d, a, b, g in ((d1, .80, 1.22, 1.), (d2, 1.12, .74, .8)):
        n = int(d * SR); e = np.linspace(0, 1, n); f = f0 * (a + (b - a) * np.sin(e * np.pi / 2) ** .8) * (1 + .010 * np.sin(2 * np.pi * 23 / k ** .3 * e * d) + .012 * gs(q.normal(size=n), SR * .004 * k) * (SR * .004 * k) ** .5); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(h * p + .3 * h) / h ** 1.05 * np.exp(-((h * f - 2300 / k ** .45) / (2600 / k ** .35)) ** 2 * .35) for h in range(1, int(min(26, 9000 / f0)) + 1)); x = np.tanh(1.9 * x); air = filt(q.normal(size=n), 900 / k ** .5, 7000 / k ** .4, 1); x = x + air / air.std() * .16 * k ** .25; env = np.minimum(e / .10, 1) ** .7 * np.minimum((1 - e) / .28, 1) ** 1.2; o += [x * env * g, np.zeros(int(.035 * k ** .92 * short * SR))]
    x = np.concatenate(o); x = x / np.abs(x).max()
    if size > 20: n = len(x); e = np.arange(n) / SR; b = coloured(n, 1.8, 77, 1)[0]; w = np.sin(np.pi * np.arange(n) / n) ** 1.2; x = x * .85 + filt(b, 22, 130, 1) * w * .28      # the skin of it, moving
    return x.astype(np.float32)
# ---------------------------------------------------------------- where the ear is
z = TR[:, 2]; level = np.zeros(NF); up = np.ones(NF); h4 = HA == 4; import h34; level[h4] = h34.WL; ceil = h4 & (z > 0); under = np.where(h4, np.where(z < 0, z < h34.WL, z > -h34.WL), np.where(HA == 7, z < 0, z < 0)) & (HA != 1000); swirl = (HA == 3) & (RA[:, 1] > 143) | (HA == 6) & (TR[:, CH['hole']] > 1) & (RA[:, 9] < 60) & (z > -90) & (TR[:, 1] < 200); tube = np.zeros(NF, bool); tube |= TR[:, CH['kw']] > .5; under &= ~swirl; UW = at(gs(under.astype(float), .6)); v = at(gs(RA[:, 9], 2)); W0 = {}
def spans(name): return [(a, b, i) for i, (n, a, b) in enumerate(SPAN) if n == name]
def on(a, b, f=.3, g=None): return (sm(a - f, a + f, T) - sm(b - (g or f), b + (g or f), T)).astype(np.float32)
HW = [on(a, b, .25) for _, a, b in SPAN]; fast = at((RA[:, 10] > 0) * 1.) * 0
ev = E['events']; get = lambda n: [e[1:] for e in ev if e[0] == n]
# ---------------------------------------------------------------- the air of the halls
pink, brown, white = coloured(N, 1., 1), coloured(N, 1.9, 2), coloured(N, .3, 3); hum = lambda f, s: np.stack([np.sin(2 * np.pi * f * (1 + .0004 * c) * T + s + c) for c in range(2)])
for (n, a, b), w in zip(SPAN, HW):
    lowg = dict(h0=-50, h1=-47, h2=-43, h3=-41, h4=-43, h5=-36, h6=-31, h7=-54)[n]; hig = dict(h0=-54, h1=-52, h2=-47, h3=-53, h4=-49, h5=-47, h6=-46, h7=-58)[n]; i, j = max(int((a - 1) * SR), 0), min(int((b + 1) * SR), N); s = slice(i, j); out[:, s] += filt(brown[:, s], 28, 160, 1) * w[s] * db(lowg) + filt(pink[:, s], 180, dict(h5=1200, h6=700, h3=1500).get(n, 3200), 1) * w[s] * db(hig)
pump = sum(hum(f, i) * a for i, (f, a) in enumerate(((49.8, 1.), (99.6, .5), (149.4, .18)))); WO = lambda n: sum((HW[i] for a, b, i in spans(n)), np.zeros(N, np.float32)); add(pump * (WO('h0') + WO('h1') + WO('h2') * .5), db(-49)); bz = sum(hum(100. * k, k) * a for k, a in ((1, 1.), (2, .8), (3, .35), (4, .3), (6, .16), (9, .08), (12, .05))); g0 = at(TR[:, CH['g0']]) / 1.7; add(bz * WO('h3') * np.clip(g0, 0, 1), db(-45)); flick = 1 + .12 * at(gs(rng(9).normal(size=NF), 2)); add(bz * WO('h7') * flick, db(-33)); add(filt(white, 3000, 8000, 1) * WO('h7'), db(-60))
# ---------------------------------------------------------------- riding
def ride(kind, a, b, big=0.):
    i, j = max(int((a - .3) * SR), 0), min(int((b + .5) * SR), N); s = slice(i, j); t = T[s]; w = (sm(a - .15, a + .5, t) - sm(b - .05, b + .30, t)); q = np.clip(v[s] / 9., 0, 1.8); n1, n2 = pink[:, s], white[:, s]
    if kind == 'rush': body = filt(n1, 90, 420, 2) * 1.0 + filt(n1, 480, 760, 2) * .75 + filt(n1, 980, 1500, 2) * .42 + filt(n2, 2200, 6500, 1) * .16; am = 1 + .25 * np.interp(t, TF, gs(rng(int(a * 7)).normal(size=NF), 1.5)) * 1.; add_ = body * w * q ** 1.35 * am; g = db(-19.5)
    else: body = filt(n1, 140, 900, 1) * .75 + filt(n2, 1500, 9000, 1) * .42; am = 1 + .22 * np.interp(t, TF, gs(rng(int(a * 7)).normal(size=NF), 1.2)); add_ = body * w * q ** 1.4 * am; g = db(-21.5)
    y = (add_ * g).astype(np.float32); out[:, s] += y; B, k, _ = bus(a + .01); m = min(y.shape[1], B.shape[1] - max(k, 0)); B[:, max(k, 0):max(k, 0) + m] += y[:, :m] * (.30 if kind == 'rush' else .55)
    x = np.interp(np.arange(int(a * FPS), int(b * FPS)) / FPS, TF, RA[:, 10]); jt = np.floor((x + 1.2) / 2.4)                               # over the joints
    for f in np.flatnonzero(np.diff(jt) > 0):
        t_ = a + f / FPS; sp = float(np.interp(t_, TF, RA[:, 9])); s_ = int(t_ * 97); put(modes([74 + 14 * (s_ % 3), 152, 233], [.05, .035, .02], [1, .6, .3], .3, s_) * .9 + burst(.3, 200, 1500, .018, s_) * .3, t_, db(-21) * min(sp / 9, 1.5), 0, .5)
    q = rng(int(a * 13)); t_ = a + q.uniform(1, 2.5)
    while t_ < b - .5:                                                                             # wet plastic on plastic
        d = q.uniform(.12, .42); e = np.arange(int(d * SR)) / SR; f0 = q.uniform(260, 620); f = f0 * (1 + q.uniform(-.25, .35) * e / d) * (1 + .03 * np.sin(2 * np.pi * 31 * e)); x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * e / d) ** .6 * (.6 + .4 * np.sign(np.sin(2 * np.pi * q.uniform(40, 80) * e))); put(filt(x, 200, 3500, 1), t_, db(-33 + q.uniform(-5, 3)), q.uniform(-.5, .5), .5); t_ += q.exponential(2.2) + .7
for k in ('rush', 'chute'): [ride(k, *e[:2]) for e in get(k)]
# ---------------------------------------------------------------- afloat: laps, drops from the ceiling, falling water far away
q = rng(5); t_ = .4; riding = np.zeros(NF, bool)
for k in ('rush', 'chute', 'fall', 'wind'):
    for e in get(k): riding |= (TF > e[0] - .3) & (TF < e[1] + .2)
while t_ < END - 1:
    i = min(int(t_ * FPS), NF - 1)
    if not riding[i] and not under[i]: put(lap(int(t_ * 100), q.uniform(.35, 1.0)), t_, db(-33 + q.uniform(-7, 3) + min(RA[i, 9], 4) * 1.4), q.uniform(-.8, .8), .5)
    t_ += q.exponential(.62) + .14
for n, a, b in SPAN:
    k = dict(h0=1., h1=1.5, h2=2.4, h3=3.4, h4=2.6, h5=7., h6=12., h7=1.)[n]; r = dict(h0=1.7, h1=1.5, h2=.8, h3=1.1, h4=1.1, h5=1.4, h6=2.2, h7=2.6)[n]; t_ = a + q.uniform(.5, 2)
    while t_ < b: put(drop(int(t_ * 91), k ** .6), t_, db(-29 + q.uniform(-12, 2)), q.uniform(-1, 1), 1.3, .10); t_ += q.exponential(r) + .1
for n in ('h2', 'h4'):
    for a, b, i in spans(n): w = HW[i]; add(filt(white, 700, 5200, 1) * w * (1 + .2 * at(gs(q.normal(size=NF), 12) * 6)), db(-46)); add(filt(pink, 160, 700, 1) * w, db(-44))
# ---------------------------------------------------------------- into the water
for t_, pw in get('splash'):
    k = (pw / 3.5) ** .5; s_ = int(t_ * 50); g = db(-9 + 7 * np.log2(max(pw, .3) / 3.5)); i = int(t_ * FPS) + 8; dive = under[min(i, NF - 1)]
    put(burst(2.2 * k + .4, 60, 380, .16 * k, s_, .004) * 1.0 + burst(2.2 * k + .4, 300, 2600, .26 * k, s_ + 1, .003) * .75 + burst(2.2 * k + .4, 2200, 11000, .34 * k, s_ + 2, .006) * .42, t_, g, 0, .8)
    [put(drop(s_ + 9 * j, 1.3 * k), t_ + .5 * k + q.exponential(.7 * k), g * db(-16 + q.uniform(-9, 0)), q.uniform(-.8, .8), .8) for j in range(int(26 * min(k, 2)))]
    if dive: [put(drop(s_ + 7 * j, q.uniform(1.6, 5)), t_ + .1 + q.exponential(.45), db(-19 + q.uniform(-10, 0)), q.uniform(-.7, .7), .2) for j in range(70)]
ug = coloured(N, 2., 8); bub = filt(ug, 40, 420, 1); add(bub * UW, db(-22)); add(filt(pink, 200, 900, 1) * UW * (1 + .5 * at(gs(q.normal(size=NF), 2) * 2)), db(-33))
# ---------------------------------------------------------------- the duck
DP = Q['objs'][:, 1].reshape(NF, 3, 4)[:, :, 3]
for e in get('squeak'):
    t_, size = e[0], e[1]; g = e[2] if len(e) > 2 else 1.; i = min(int(t_ * FPS), NF - 1); d = DP[i] - TR[i, :3]; r = np.cross(TR[i, 3:6], TR[i, 6:9]); pan = float(np.clip(d @ r / (np.linalg.norm(d) + 1e-6), -1, 1)) * .8 if size < 1000 else 0; lv = -15.5 + 3.2 * np.log10(size / .1) ; x = squeak(size, int(t_), .20 if size > 1000 else .62 if size > 300 else 1.);
    if size > 1000: x = filt(x, None, 1100, 2) * 2.1
    put(x, t_, db(lv) * g, pan, .9 if size < 5 else 1.25, 1. if size < 5 else .75)
for t_, s_ in get('bump'): put(plus(modes([88, 163, 260], [.09, .05, .03], [1, .5, .3], .5, 4), burst(.4, 120, 900, .04, 5) * .4), t_, db(-15)); put(lap(6, .8), t_ + .1, db(-22))
[(put(drop(3, 1.), t_, db(-19), -.5), put(lap(9, .35), t_ + .02, db(-26), -.5)) for t_, in get('drop')]
for a, b in get('tube'):                                                                          # something heavy slides along beside us
    s = slice(int(a * SR), int(b * SR)); t = T[s]; w = sm(a, a + 3, t) - sm(b - .4, b, t); y = (filt(brown[:, s], 50, 260, 2) * (1 + .5 * np.sin(2 * np.pi * 3.7 * t)) * w * db(-22)).astype(np.float32); out[:, s] += y * np.array([[.6], [1.]], np.float32); t_ = a + 2.6
    while t_ < b: put(modes([51, 97, 171], [.13, .08, .05], [1, .6, .3], .5, int(t_ * 9)), t_, db(-21) * float(np.interp(t_, [a, a + 5], [.2, 1])), .5, .9); t_ += .29
# ---------------------------------------------------------------- lamps
clunk = lambda s: plus(modes(np.array([118, 243, 517, 1190]) * rng(s).uniform(.95, 1.05), [.07, .05, .03, .012], [1, .7, .4, .25], .4, s), burst(.2, 800, 5000, .006, s + 1) * .5)
for t_, d in get('rows'): [put(clunk(k * 7), t_ + d * k / 14., db(-31 + 13 * (k / 13) ** 1.6), .25 * (-1) ** k, 1.4) for k in range(14)]
for t_, in get('back'): put(clunk(99), t_, db(-14), 0, 1.4); [put(burst(.05, 900, 9000, .012, int(t_ * 30) + k), t_ + .04 + .07 * k + .03 * (k % 3), db(-28), .1) for k in range(9)]; put(clunk(98), t_ + .55, db(-17), .1, 1.4)
for a, b in get('off'): [put(clunk(k * 5 + 3), t_, db(-30), .2 * (-1) ** k, .9) for k, t_ in enumerate(np.arange(a, b, 1.45))]
# ---------------------------------------------------------------- drains, falls, swells
for e in get('drain'):
    a, b = e[:2]; k = e[2] if len(e) > 2 else 1.; s = slice(int(a * SR), min(int((b + .6) * SR), N)); t = T[s]; w = sm(a, a + (b - a) * .7, t) ** 1.5 * (1 - sm(b + .1, b + .6, t)); ro = np.cumsum(.35 + 1.6 * w) / SR; am = 1 + .45 * np.sin(2 * np.pi * ro); y = (filt(brown[:, s], 30, 210, 1) * 1.1 + filt(pink[:, s], 160, 1100, 1) * .55 * am + filt(white[:, s], 1500, 6000, 1) * .13 * am) * w * db(-14 if k == 1 else -11.5); out[:, s] += y.astype(np.float32); t_ = a + 2
    while t_ < b: put(drop(int(t_ * 70), rng(int(t_ * 9)).uniform(2, 7)), t_, db(-27) * float(np.interp(t_, [a, b], [.2, 1.4])), 0, .8); t_ += .05 + .22 * (1 - (t_ - a) / (b - a))
for a, b in get('fall'): s = slice(int(a * SR), int((b + .4) * SR)); t = T[s]; w = sm(a, a + 1.6, t) * (1 - sm(b + .05, b + .35, t)); out[:, s] += ((filt(pink[:, s], 120, 900, 1) + filt(brown[:, s], 30, 160, 1) * 1.1) * w * db(-13)).astype(np.float32)
for a, b in get('wind'): s = slice(int(a * SR), int((b + .1) * SR)); t = T[s]; w = sm(a, a + .5, t) * (1 - sm(b - .02, b + .05, t)); g = np.clip((t - a) / (b - a), 0, 1); out[:, s] += ((filt(pink[:, s], 260, 1300, 1) * (.35 + .9 * g ** 2) + filt(white[:, s], 1800, 5000, 1) * .16 * g ** 2) * w * db(-20)).astype(np.float32)
for e in get('swell') + get('surge'):
    a = e[0]; d = (e[1] - a) if len(e) > 1 else 4.; s = slice(int(a * SR), min(int((a + d) * SR), N)); t = T[s]; w = np.maximum(np.sin(np.pi * np.clip((t - a) / d, 0, 1)), 0) ** 1.4; out[:, s] += ((filt(brown[:, s], 26, 140, 1) + filt(pink[:, s], 140, 800, 1) * .35) * w * db(-18)).astype(np.float32)
for a, b in get('roll'): s = slice(int(a * SR), int(b * SR)); t = T[s]; w = np.maximum(np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)), 0) ** .8; f = 31 * (1 + .35 * (t - a) / (b - a)); p = 2 * np.pi * np.cumsum(f) / SR; out[:, s] += ((np.sin(p) + .5 * np.sin(2.01 * p) + .3 * np.sin(3.03 * p)) * w * db(-31)).astype(np.float32)
for a, b in get('under'): s = slice(int(a * SR), int(b * SR)); t = T[s]; w = np.maximum(np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)), 0) ** .6; p = 2 * np.pi * np.cumsum(23.5 + 2 * np.sin(2 * np.pi * .13 * t)) / SR; out[:, s] += ((np.tanh(2 * np.sin(p)) + .4 * np.sin(2 * p + .4)) * w * db(-25)).astype(np.float32)
for a, in get('shade'):
    s = slice(int(a * SR), N); t = T[s]; w = sm(a, a + 3.2, t); out[:, s] += (filt(brown[:, s], 24, 110, 1) * w * db(-20)).astype(np.float32); [put(filt(modes([310 * c, 742 * c, 1290 * c], [.5, .3, .2], [1, .5, .3], 1.4, k, .03), 200, 4000, 1), a + .8 + k * .83, db(-30), .3 * (-1) ** k, 1.) for k, c in enumerate((1., .8, 1.2, .9))]
# ---------------------------------------------------------------- the rooms answer, the water closes over the ear
for i, B in BUS.items():
    n, a, b = SPAN[i]; g = dict(h0=.20, h1=.26, h2=.30, h3=.40, h4=.34, h5=.42, h6=.46, h7=.14)[n]; k = int(a * SR); L = np.stack([fftconvolve(B[c], IR[n][c])[:B.shape[1]] for c in range(2)]).astype(np.float32); m = min(L.shape[1], N - k); f = np.ones(m, np.float32); e = int((b - a) * SR); f[e:] = np.exp(-np.arange(max(m - e, 0)) / (SR * .5))[:max(m - e, 0)] if m > e else 1.; out[:, k:k + m] += L[:, :m] * f * g
wet = filt(out, None, 520, 2) * 1.5; k = np.clip(UW, 0, 1); out = out * (1 - k * .97) + wet * k; fd = at(TR[:, CH['fade']]); out *= np.maximum(np.where(T > END - 4, fd, 1.), 0); out = filt(out, 22, None, 2) if False else out; pk = np.abs(out).max(); print('peak', round(float(pk), 2)); sf.write('audio/duck.wav' if DIR == 'data' else 'audio/short.wav', (out / max(pk, 1.) * .98).T, SR, subtype='FLOAT')
