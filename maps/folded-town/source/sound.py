"""sound.py: every sound of the film, computed from the same story as the picture -> audio/mix.wav (48 kHz, stereo). No music. python sound.py [from to] also writes a cut"""
import numpy as np, soundfile as sf, sys, story as St, dim
from scipy.signal import butter, sosfilt, lfilter, oaconvolve as fftconvolve; from scipy.ndimage import maximum_filter1d, uniform_filter1d
R = 48000; END = St.END; N = int(END * R); T = np.arange(N) / R; g = np.random.default_rng(7); H = 50; K = np.arange(0, END + 1 / H, 1 / H); sm = lambda a, b, x: dim.sm((np.asarray(x, float) - a) / (b - a))
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=R, output='sos'), x, axis=0); lp = lambda x, a, o=2: sosfilt(butter(o, a, 'low', fs=R, output='sos'), x, axis=0); hp = lambda x, a, o=2: sosfilt(butter(o, a, 'high', fs=R, output='sos'), x, axis=0)
up = lambda y: np.interp(T, K, y).astype('f4'); noise = lambda n: g.standard_normal(int(n)).astype('f4'); two = lambda f: np.stack([f(), f()], 1)
C = [St.cam(t) for t in K]; EYE = np.array([c[0] for c in C]); RIGHT = np.array([c[1] for c in C]); FWD = np.array([c[3] for c in C]); W_ = np.array([St.walk(t) for t in K]); LEG = np.array([St.leg(t) for t in K]); AN = [St.angles(t) for t in K]; REW = St.REW
def place(src):
    d = np.asarray(src, float) - EYE; r = np.linalg.norm(d, axis=1) + 1e-6; p = np.einsum('ij,ij->i', d / r[:, None], RIGHT); a = (p * .7 + 1) * np.pi / 4; return r, up(np.cos(a) * 1.414), up(np.sin(a) * 1.414)
def room(x, sec=.45, wet=.25, dark=3500, seed=1, pre=.004):
    q = np.random.default_rng(seed); n = int(sec * R); h = q.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; h = lp(h, dark); h[:int(pre * R)] = 0; h /= np.sqrt((h ** 2).sum(0)); x = x if x.ndim == 2 else np.stack([x, x], 1); return (x + wet * fftconvolve(x, h, axes=0)[:len(x)]).astype('f4')
out = np.zeros((N, 2), 'f4'); PART = {}
def put(x, t, gain=1., pan=0., to=None):
    x = np.asarray(x, 'f4'); x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414 if x.ndim == 1 else x; i = int(t * R); a = max(0, -i); n = min(len(x) - a, N - max(i, 0))
    if n > 0: (out if to is None else to)[max(i, 0):max(i, 0) + n] += x[a:a + n] * gain
def env(n, a, d): t = np.arange(int(n)) / R; return np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) / d)
def knock(f0, d=.05, b=.4): n = int(.5 * R); t = np.arange(n) / R; return (np.sin(2 * np.pi * f0 * t) * np.exp(-t / d) + b * bp(noise(n), f0 * 1.5, min(f0 * 9, 18000), 1) * np.exp(-t / (d * .35)) + .4 * np.sin(2 * np.pi * f0 * 2.7 * t) * np.exp(-t / (d * .5))).astype('f4')
slow = lambda step, seed: np.interp(T, np.arange(0, END + 2 * step, step), np.random.default_rng(seed).random(int(END / step) + 3)[:len(np.arange(0, END + 2 * step, step))]).astype('f4')
sky = 1 - np.array([St.look(t)['skyK'] < .5 for t in K]) * 1.; sky = np.array([1 - (dim.ramp(t, 14., 46.) - dim.ramp(t, 362.5, 371.)) for t in K]); inn = np.where(LEG == 1, sm(St.at(1, 131.), St.at(1, 134.), W_), 0) + np.where(LEG == 2, 1 - sm(St.at(2, 5.5), St.at(2, 8.5), W_), 0)      # sky: 1 open. inn: inside the house on the crease
l3 = sm(St.at(2, 68.), St.at(3, 6.), W_); l4 = sm(St.at(3, 42.), St.at(4, 5.), W_); l5 = sm(St.at(4, 12.), St.at(5, 2.), W_); lit = np.array([St.levels(t)('x')[0] for t in K])
# ---- the air: wind while there is a sky, then the held breath of a closed place, then the room tone of Level 0
gust = (.35 + .65 * slow(2.7, 3) ** 1.5) * (.6 + .4 * slow(.8, 4)); wind = two(lambda: bp(noise(N), 180, 720, 1) * .55 + bp(noise(N), 700, 2600, 1) * .13 + lp(noise(N), 140) * .9); PART['wind'] = wind * (gust * up(.030 + .125 * sky ** 1.3))[:, None] * up(1 - .82 * np.clip(inn + l4, 0, 1))[:, None]
tw = two(lambda: bp(noise(N), 240, 520, 2)) * (np.exp(6 * (slow(1.9, 5) - 1)) * up(sky))[:, None]; PART['twigs'] = tw * .10
low = two(lambda: lp(noise(N), 85, 3)) * 2.2; PART['weight'] = low * up(.05 + .11 * (1 - sky) * (1 - .6 * l5))[:, None] * (1 + .35 * np.sin(2 * np.pi * T * .061))[:, None].astype('f4')      # the town overhead
ph = 2 * np.pi * np.cumsum(120 + .12 * np.sin(2 * np.pi * T * .09)) / R; hum = sum(a * np.sin(ph * k + s) for k, a, s in ((1, 1., 0), (2, .6, 1), (3, .34, 2), (4, .22, .5), (6, .13, 1.7), (9, .08, .2), (14, .05, 1.2), (22, .025, .9))).astype('f4'); bz = bp(noise(N), 3000, 9000, 1) * (.5 + .5 * np.sin(ph)) ** 4
PART['hum'] = np.stack([hum, np.roll(hum, 37)], 1) * (up((.0028 * (1 - sky) * (1 - inn) + .006 * l3 + .017 * l4 + .021 * l5) * lit))[:, None] + np.stack([bz, np.roll(bz, 911)], 1) * up((.0025 * l3 + .012 * l5) * lit)[:, None]
# ---- the sheet that folds: ground that groans, paper that crackles, a lock at the end
def bend(w, seed, f=1., cr=1.):
    """w: turning speed in degrees per second at 50 Hz -> stereo sound"""
    q = np.random.default_rng(seed); a = up(np.clip(np.abs(w) / 5., 0, 2.5)); on = a > .004
    if not on.any(): return np.zeros((N, 2), 'f4')
    i0, i1 = np.flatnonzero(on)[[0, -1]]; n = i1 - i0 + 1; A_ = a[i0:i1 + 1]; t = np.arange(n) / R; o = np.zeros((n, 2), 'f4')
    for ch in (0, 1):
        x = np.zeros(n, 'f4'); rate = 5 + 16 * A_; p = np.cumsum(rate) / R; hits = np.flatnonzero(np.diff(np.floor(p + .35 * np.interp(t, np.arange(0, t[-1] + 1, .09), q.random(len(np.arange(0, t[-1] + 1, .09))))))); x[hits] = q.uniform(.3, 1., len(hits)) * q.choice([-1, 1], len(hits)); dr = 1 + .22 * np.interp(t, np.arange(0, t[-1] + 2, 1.3), q.uniform(-1, 1, len(np.arange(0, t[-1] + 2, 1.3))))
        gr = np.zeros(n, 'f4')
        for f0, d, k_ in ((41, .30, 1.), (63, .24, .8), (97, .16, .55), (151, .10, .34), (233, .07, .20), (371, .045, .11)): r_ = np.exp(-1 / (d * R)); w0 = 2 * np.pi * f0 * f / R; gr += (lfilter([0, r_ * np.sin(w0)], [1, -2 * r_ * np.cos(w0), r_ * r_], x.astype('f8')) * k_).astype('f4')      # the ground rings
        c = np.zeros(n, 'f4'); m = q.poisson(.0016 * np.clip(A_, 0, 2)); j = np.flatnonzero(m); c[j] = q.pareto(1.9, len(j)).clip(0, 9) * q.choice([-1, 1], len(j)) * .16; pa = bp(c, 700, 5200, 1) * 1.0 + bp(noise(n), 900, 3800, 1) * .020 * A_
        o[:, ch] = gr * .16 * A_ ** .7 * dr + pa * .9 * cr * A_ ** .5 + lp(noise(n), 60, 2) * 1.1 * A_
    z = np.zeros((N, 2), 'f4'); z[i0:i1 + 1] = o; return z
sp = lambda key, i=None: np.gradient(np.array([a[key] if i is None else a[key][i] for a in AN]), 1 / H)
fo = bend(sp('a1'), 1, 1.0) * .62 + bend(sp('a2'), 2, .84) * .72 + bend(sp('a3'), 3, 1.12) * .42 + bend(sp('A', 0), 4, .93) * .95
def lock(k=1.):                                                              # a kilometre of street falls into its place
    n = int(5.5 * R); t = np.arange(n) / R; x = np.sin(2 * np.pi * np.cumsum(26 + 30 * np.exp(-t / .10)) / R) * np.exp(-t / .75) * 1.0 + lp(noise(n), 150) * np.exp(-t / .5) * 1.6 + bp(noise(n), 200, 1400, 1) * np.exp(-t / .09) * .5
    s = np.stack([x, x], 1).astype('f4')
    for j in range(46): u = int((.12 + g.exponential(.55)) * R); q = knock(g.uniform(700, 2600), .012, .7) * g.uniform(.01, .055); p = g.uniform(-1, 1); e = min(n, u + len(q)); s[u:e, 0] += q[:e - u] * (1 - p) * .7; s[u:e, 1] += q[:e - u] * (1 + p) * .7      # panes and shutters answer
    return room(s, 2.6, .55, 1400, 4) * k
for t, k in ((9.0, .34), (40.0, .62), (46.9, .42), (70.9, .70)): put(lock(k), t - .15, .62, to=fo)
PART['fold'] = room(fo, 2.2, .40, 1700, 6)
# ---- the road under my feet
st = np.zeros((N, 2), 'f4'); PH = W_ / .725; k0 = 0
for a in range(1, len(K)):
    if K[a] < REW and int(PH[a]) != int(PH[a - 1]):
        v = (W_[a] - W_[a - 1]) * H; k0 += 1; l = float(np.clip(v / 1.2, .25, 1.1)); n = int(.42 * R); w = W_[a]; pan = .10 if k0 % 2 else -.10; y5 = l4[a]
        if inn[a] > .5: x = knock(92 + 9 * (k0 % 2), .05, .22) * .55 + bp(noise(int(.5 * R)), 250, 1400, 1) * env(.5 * R, .004, .03) * .30
        elif w > St.at(4, 14.): x = np.r_[lp(noise(n), 130) * env(n, .008, .045) * 1.7 + bp(noise(n), 400, 1700, 1) * env(n, .014, .05) * .11]
        else:
            x = lp(noise(n), 210) * env(n, .003, .028) * 1.25 + bp(noise(n), 900, 4200, 1) * env(n, .002, .016) * .42 + np.r_[np.zeros(int(.10 * R)), bp(noise(n - int(.10 * R)), 1500, 7000, 1) * env(n - int(.10 * R), .012, .055)] * .20      # heel, sole, wet
            if w < St.at(1, 60.) and g.random() < .55: u = np.zeros(n, 'f4'); j = g.integers(0, int(.16 * R), 60); u[j] = g.uniform(-1, 1, 60); x = x + bp(u, 1300, 6500, 1) * .9 * env(n, .02, .09)                     # old snow
        put(x * g.uniform(.8, 1.1), K[a], .165 * l * (1 - .25 * y5), pan, to=st)
wet = (st[:, 0] + st[:, 1]) * .5; a_ = st.copy(); far = np.zeros((N, 2), 'f4')
for d, k in ((.071, .22), (.142, .10)): q = int(d * R); a_[q:] += st[:-q, ::-1] * k * up(l3 * (1 - l4))[q:, None]                                  # the lane answers twice
PART['steps'] = a_ + room(st, .9, .55, 2600, 9) * up(.10 + .30 * np.clip(inn + l3, 0, 1) + .12 * l5)[:, None]
# ---- the red car: tyres on a wet road and a small engine, nearer and farther
CA = np.full((len(K), 3), np.nan); SC = np.ones(len(K))
for i, t in enumerate(K):
    c = [q for q in St.cars(t) if q[1] > 0]
    if c: CA[i] = c[0][0][:3, 3]; SC[i] = c[0][2]
ok = ~np.isnan(CA[:, 0]); r = np.where(ok, np.linalg.norm(np.nan_to_num(CA) - EYE, axis=1), 1e3); P_ = np.nan_to_num(CA); r2, L_, R_ = place(np.where(ok[:, None], P_, EYE + FWD)); amp = np.where(ok & (SC > .9), np.clip(4.2 / np.maximum(r, 3.2), 0, 1.3) ** 1.15, 0); amp = uniform_filter1d(amp, 13); vr = np.gradient(np.where(ok, r, np.nan), 1 / H); vr = np.clip(np.nan_to_num(vr), -30, 30); vr = uniform_filter1d(vr, 9)
rw = K >= REW; f0 = (31 + 7 * np.sin(K * .11)) * np.where(rw, 1.75, 1.) * (1 - vr / 340.); pe = 2 * np.pi * np.cumsum(up(f0)) / R; en = sum(np.sin(pe * k + k * 1.3) / k ** .75 for k in (1, 2, 3, 4, 6, 8, 11)).astype('f4'); en = np.tanh(en * .8) * (.85 + .15 * np.sin(pe / 2)); ty = bp(noise(N), 500, 3600, 1) * 1.0 + bp(noise(N), 3500, 9500, 1) * .30
near = up(np.exp(-r / 16.)); ca = (lp(en, 520, 1) * .16 + ty * (.10 + .30 * near)) * up(amp) * up(np.where(rw, .85, 1.)); PART['car'] = room(np.stack([ca * L_, ca * R_], 1), 1.4, .30, 2300, 11) * .62
toy = np.where(ok & (SC < .1), 1., 0); toy = uniform_filter1d(toy, 40); t_ = np.sin(pe * 9.3) * .5 + np.sin(pe * 18.6 + 1) * .3 + bp(noise(N), 2500, 8000, 1) * .30; PART['toy'] = np.stack([t_ * L_, t_ * R_], 1) * (up(toy * np.clip(1.5 / np.maximum(r, .9), 0, 1.4)) * .020)[:, None]                 # as small as a thumb
idle = uniform_filter1d(np.where(ok & (SC > .3) & (SC < .9), 1., 0), 60); id_ = lp(en, 260, 1); PART['stuck'] = room(np.stack([id_ * L_, id_ * R_], 1) * (up(idle * np.clip(3.2 / np.maximum(r, 2.), 0, 1.3)) * .085)[:, None], .8, .4, 900, 12)
# ---- the house on the crease: a television nobody watches, a clock
tv = bp(noise(N), 320, 2400, 1) * (np.interp(T, np.arange(0, END + 1, .13), g.random(len(np.arange(0, END + 1, .13))) ** 2.2) * (slow(1.7, 8) > .35)) ; tv = tv + np.sin(2 * np.pi * np.cumsum(170 + 60 * slow(.21, 9)) / R) * np.interp(T, np.arange(0, END + 1, .17), g.random(len(np.arange(0, END + 1, .17))) ** 2) * .5
TVP = (St.FR[1] @ np.r_[-3.2, 135.2, .9, 1])[:3]; r, L2, R2 = place(TVP); PART['tv'] = room(np.stack([bp(tv, 350, 3200, 1) * L2, bp(tv, 350, 3200, 1) * R2], 1) * (up(np.clip(2. / np.maximum(r, 1.4), 0, 1.2) ** 1.3 * np.where((LEG == 1) | (LEG == 2), .15 + .85 * np.clip(inn, 0, 1), 0) * (K < REW)) * .13)[:, None].astype('f4'), .35, .3, 3500, 13)
ck = np.zeros((N, 2), 'f4')
for i, t in enumerate(np.arange(156., 186., 1.)): n = int(.03 * R); put(bp(noise(n), 2300 if i % 2 else 2900, 6500, 1) * env(n, .0004, .004), t, .10 * float(np.interp(t, K, inn)), .3, to=ck)
PART['clock'] = room(ck, .35, .35, 5000, 5)
put(room(knock(130, .07, .5) + 0, .5, .3), 164.2, .10, .2)
# ---- the light goes, one row after another; then a moment of nothing
for k in range(9): n = int(.7 * R); put(room(bp(noise(n), 110, 1000) * env(n, .001, .03) + np.pad(knock(66, .06, .2), (0, n - int(.5 * R))) * .5, 1.5, .8, 1600, 20 + k), St.DARK + 1.25 * (k / 8) ** 1.2, .16 + .06 * k, (-1) ** k * (.8 - .09 * k))
# ---- the way back at full speed
v = np.abs(np.gradient(W_, 1 / H)) * (K > REW); rush = up(np.clip(v / 34., 0, 1.3) ** 1.2); x = two(lambda: bp(noise(N), 90, 900, 1) * .8 + bp(noise(N), 900, 6000, 1) * .35); lid = up(.35 + .65 * np.abs(np.sin(W_ / 5.1)) ** .6); PART['rush'] = x * (rush * lid)[:, None] * .22 + two(lambda: lp(noise(N), 70, 2)) * (rush * 1.0)[:, None] * .55
for n_, y in ((4, 1.), (3, 2.), (2, 2.5), (1, 136.)):                              # every crease I shoot through
    i = np.flatnonzero((K > REW + .3) & (LEG < n_))
    if len(i): put(lock(.5), K[i[0]] - .1, .50)
n = int(2.4 * R); e = (np.arange(n) / n) ** 3.2; put(np.stack([bp(noise(n), 200, 3500, 1) * e, bp(noise(n), 200, 3500, 1) * e], 1), REW - 1.0, .26)
PART['single'] = out
if __name__ == '__main__':
    import json; mx = {}
    for n_, p in PART.items(): m = float(np.abs(p).max()) + 1e-9; mx[n_] = m; np.save(f'audio/part_{n_}.npy', (p / m * 32767).astype('i2'))
    json.dump(mx, open('audio/parts.json', 'w')); print('parts', {k: round(v, 3) for k, v in mx.items()})
