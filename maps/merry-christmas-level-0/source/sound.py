"""sound.py: every sound of the film, computed from the same story as the picture -> audio/mix.wav (48 kHz, stereo). parts are kept in audio/part_*.npy"""
import numpy as np, soundfile as sf, sys, story as St, light
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
R = 48000; N = int(St.END * R); T = np.arange(N) / R; g = np.random.default_rng(12); K = np.arange(0, St.END + 1 / 50, 1 / 50); sm = St.sm
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=R, output='sos'), x, axis=0); lp = lambda x, a, o=2: sosfilt(butter(o, a, 'low', fs=R, output='sos'), x, axis=0); hp = lambda x, a, o=2: sosfilt(butter(o, a, 'high', fs=R, output='sos'), x, axis=0)
up = lambda y: np.interp(T, K, y).astype('f4'); noise = lambda n: g.standard_normal(n).astype('f4')
C = [St.cam(t) for t in K]; EYE = np.array([c[0] for c in C]); RIGHT = np.array([c[1] for c in C]); FWD = np.array([c[3] for c in C])
def place(src):
    """-> loudness by distance, left, right for a sound that stands somewhere"""
    d = np.asarray(src, float) - EYE; r = np.linalg.norm(d, axis=1); p = np.einsum('ij,ij->i', d / r[:, None], RIGHT); f = np.einsum('ij,ij->i', d / r[:, None], FWD); a = (p * .62 + 1) * np.pi / 4; dull = .82 + .18 * np.clip(f, -.5, 1); return r, up(np.cos(a) * dull * 1.35), up(np.sin(a) * dull * 1.35)
def room(x, sec=.45, wet=.25, dark=3500, seed=1):
    q = np.random.default_rng(seed); n = int(sec * R); h = q.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; h = lp(h, dark); h[:int(.004 * R)] *= .2; h /= np.sqrt((h ** 2).sum(0)); x = x if x.ndim == 2 else np.stack([x, x], 1); return x + wet * np.stack([fftconvolve(x[:, i], h[:, i])[:len(x)] for i in (0, 1)], 1)
out = np.zeros((N, 2), 'f4'); PART = {}
def put(x, t, gain=1., pan=0., to=None):
    x = np.asarray(x, 'f4'); x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414 if x.ndim == 1 else x; i = int(t * R); a = max(0, -i); n = min(len(x) - a, N - max(i, 0))
    if n > 0: (out if to is None else to)[max(i, 0):max(i, 0) + n] += x[a:a + n] * gain
def env(n, a, d): t = np.arange(n) / R; return np.clip(t / a, 0, 1) * np.exp(-np.maximum(t - a, 0) / d)
# ---- the hall: tubes and air
tb = np.array([St.tubes(t) for t in K]); y = EYE[:, 1]; near = tb[:, 0] * np.exp(-((y + 26) / 9) ** 2) * .8 + tb[:, 1] * np.exp(-((y + 17) / 6) ** 2) + tb[:, 3] * .34; near = near + (K > 306) * (tb[:, 2] * .50 + tb[:, 1] * .30 + tb[:, 0] * .16); near = np.convolve(near, np.ones(5) / 5, 'same'); inside = np.array([sm(-3.5, 1.0, q) for q in y])
ph = 2 * np.pi * np.cumsum(120 + .15 * np.sin(2 * np.pi * T * .07)) / R; hum = sum(a * np.sin(ph * k + s) for k, a, s in ((1, 1., 0), (2, .55, 1), (3, .30, 2), (4, .22, .5), (6, .12, 1.7), (9, .07, .2), (14, .04, 1.2), (22, .02, .9))).astype('f4'); bz = bp(noise(N), 1800, 5200) * (.5 + .5 * np.sin(ph)) ** 6 * .5
h_ = (hum * .030 + bz * .020) * up(near * (1 - .75 * inside)); PART['hum'] = np.stack([h_, np.roll(h_, 31)], 1)
air = np.stack([lp(noise(N), 180, 2) * 1.1 + bp(noise(N), 250, 900) * .10 for _ in (0, 1)], 1) * .085; PART['air'] = air * up(.85 - .50 * inside)[:, None] * (1 + .22 * np.sin(2 * np.pi * T * .043))[:, None].astype('f4')
for t0 in (10., 17., 26.):                                                                                  # a row of tubes gives up
    for k in range(5): n = int(.05 * R); put(bp(noise(n), 900, 5000) * env(n, .0005, .006), t0 + g.uniform(0, .85), .22, g.uniform(-.4, .4))
    n = int(.6 * R); put(room(bp(noise(n), 120, 900) * env(n, .001, .03), .9, .5, 1800), t0 + .9, .50, g.uniform(-.3, .3))
for t0, t1, d in ((313.4, 318.2, 1.), (315.0, 320.6, .60), (319.4, 325.4, .32)):                              # end tubes: they wake over somebody who is walking away, and go out behind him
    for k in range(6): n = int(.05 * R); put(bp(noise(n), 900, 5000) * env(n, .0005, .006), t0 + g.uniform(0, .8), .20 * d, g.uniform(-.2, .2))
    n = int(.9 * R); put(room(bp(noise(n), 120, 900) * env(n, .001, .03), 1.3, .7, 1500), t1, .42 * d, 0.)
# ---- the fire
r, L_, R_ = place(light.FIRE['P']); fl = np.array([light.flick(t) for t in K]); f_ = up(np.clip(2.3 / np.maximum(r, 1.0), 0, 1.7) ** 1.25 * np.where(EYE[:, 1] < 0, .8, 1.) * fl)
roar = lp(noise(N), 160, 2) * 1.5 + bp(noise(N), 160, 700, 1) * .22 + bp(noise(N), 1500, 7000, 1) * .030; roar *= .55 + .45 * np.interp(T, np.arange(0, St.END + 1, .11), .5 + g.random(int(St.END / .11) + 12)[:len(np.arange(0, St.END + 1, .11))]).astype('f4'); cr = np.zeros(N + R, 'f4')
for t in np.cumsum(g.exponential(1 / 9., int(St.END * 10))):
    if t < St.END: n = int(g.uniform(.002, .012) * R) + 40; f0 = g.uniform(1200, 6500); a = g.pareto(2.2) * .05 + .02; i = int(t * R); cr[i:i + n] += bp(noise(n), f0 * .6, min(f0 * 1.6, 20000), 1) * np.exp(-np.arange(n) / (n * .22)) * min(a, .5)
for t in np.cumsum(g.exponential(1 / .55, int(St.END * .7))):                                                # a log cracks
    if t < St.END:
        i = int(t * R)
        for k in range(g.integers(1, 5)): n = int(.05 * R); j = i + int(g.exponential(.035) * R); f0 = g.uniform(500, 1500); x = (bp(noise(n), f0, f0 * 3, 1) * np.exp(-np.arange(n) / (.0045 * R)) + .35 * np.sin(2 * np.pi * f0 * .5 * np.arange(n) / R) * np.exp(-np.arange(n) / (.007 * R))) * g.uniform(.25, .95); e = min(j + n, len(cr)); cr[j:e] += x[:max(e - j, 0)] if e > j else 0
fire = roar * .27 * f_ + np.tanh(cr[:N] * 1.30 * f_ * 1.9) / 1.9; PART['fire'] = room(np.stack([fire * L_, fire * R_], 1), .40, .22, 3800, 3)
# ---- steps on the carpet
P_ = np.array([St.phase(t) for t in K]); k0 = 0
for a in range(1, len(K)):
    if int(P_[a, 0]) != int(P_[a - 1, 0]) and P_[a, 1] > .12:
        t = K[a]; k0 += 1; soft = .55 if t > 100 else 1.; n = int(.34 * R); x = lp(noise(n), 130 + 40 * (k0 % 2)) * env(n, .006, .045) * 2.6 + bp(noise(n), 300, 1500, 1) * env(n, .012, .05) * .20 + np.r_[np.zeros(int(.09 * R)), bp(noise(n - int(.09 * R)), 1200, 4500, 1) * env(n - int(.09 * R), .03, .05) * .075]; put(x * g.uniform(.8, 1.1), t - .02, .42 * soft * P_[a, 1], .13 * (-1) ** k0)
def cloth(sec, lo=500, hi=4200, k=6): n = int(sec * R); e = np.interp(np.arange(n) / R, np.linspace(0, sec, k + 2), np.r_[0, g.uniform(.3, 1, k), 0]); return bp(noise(n), lo, hi, 1) * e
def knock(f0, d=.05, b=.4): n = int(.35 * R); t = np.arange(n) / R; return (np.sin(2 * np.pi * f0 * t) * np.exp(-t / d) + b * bp(noise(n), f0 * 1.5, min(f0 * 9, 18000), 1) * np.exp(-t / (d * .35)) + .4 * np.sin(2 * np.pi * f0 * 2.7 * t) * np.exp(-t / (d * .5)))
for i in range(12):                                                                                        # breath in the cold hall
    t0 = i * 3.7 + 1.1
    if t0 < 44: n = int(1.7 * R); e = np.sin(np.pi * np.clip(np.arange(n) / n, 0, 1)) ** 1.6; put(bp(noise(n), 500, 2600, 1) * e, t0, .030 * (1 - .75 * float(sm(30, 46, t0))))
# ---- the things I do
put(cloth(1.1), 101.6, .09); put(knock(62, .09, .1), 103.4, .30); put(cloth(.8), 103.5, .07); put(cloth(1.3, 300, 2600), 186.2, .10); put(knock(58, .08, .1), 188.0, .16)
put(cloth(.5, 1800, 9000), 197.0, .055); put(cloth(.6, 1800, 9000), 203.7, .045)
put(cloth(1.0, 700, 6000, 9), 206.2, .10); put(knock(240, .03, .5), 210.1, .13, -.35); put(knock(900, .012, .8), 211.3, .10); put(knock(700, .012, .8), 211.55, .07); put(cloth(.35, 900, 7000), 212.2, .05)
put(knock(520, .016, .8), 226.0, .13, .1); put(cloth(.9, 400, 3000, 4), 226.3, .06, .1); put(knock(180, .05, .5), 228.05, .30, .1); put(knock(120, .06, .4), 228.75, .26, .1)
n = int(2.6 * R); t = np.arange(n) / R; put((np.sin(2 * np.pi * np.cumsum(np.clip(t * 260, 0, 190)) / R) * .3 + bp(noise(n), 300, 1500, 1) * .4) * np.sin(np.pi * t / 2.6) ** .7, 228.5, .055, .1)
put(knock(95, .10, .2), 230.4, .30, .1); n = int(.8 * R); put(hp(noise(n), 4000) * env(n, .01, .12), 230.42, .05, .1); put(knock(140, .05, .6), St.TAPE1 + .1, .26, .1); put(knock(90, .08, .3), St.TAPE1 + 1.05, .26, .1); n = int(.5 * R); put(hp(noise(n), 3000) * env(n, .002, .06), St.TAPE1 + 1.05, .05, .1)
put(cloth(1.2), 330.8, .08); put(knock(62, .09, .1), 333.0, .26)
# the clock on the mantel; the wind at the window
r, L_, R_ = place(light.SP['clock']); w = np.clip(1.9 / np.maximum(r, .8), 0, 1.5) * sm(-1, 2.5, EYE[:, 1]); tick = np.zeros((N, 2), 'f4')
for i, t in enumerate(np.arange(44., St.END - .1, .5)):
    if 155.0 < t < 164.8: continue                                                                          # it stops while my eyes are shut
    j = int(t * 50); n = int(.03 * R); q = int(t * R); put((bp(noise(n), 2200 if i % 2 else 2900, 6500, 1) * env(n, .0004, .0035) + .3 * np.sin(2 * np.pi * (1500 if i % 2 else 1800) * np.arange(n) / R) * env(n, .0004, .004)), t, .11 * w[j], float((R_[q] - L_[q]) / 1.3), tick)
PART['tick'] = room(tick, .35, .35, 5000, 5); wi = bp(noise(N), 260, 640, 2) * (.35 + .65 * np.interp(T, np.arange(0, St.END + 4, 3.1), g.random(len(np.arange(0, St.END + 4, 3.1)))).astype('f4')) ** 2; PART['wind'] = np.stack([wi * .7, wi * 1.1], 1) * .050 * up(sm(0, 4, EYE[:, 1]))[:, None]
# ---- the song and the bells
song, _ = sf.read('xmas/music/no-address.wav', dtype='f4'); near_b, _ = sf.read('xmas/bells.wav', dtype='f4'); far_b, _ = sf.read('xmas/bells-far.wav', dtype='f4'); mus = np.zeros((N, 2), 'f4')
def cut(a, b, fi=.02, fo=.5): x = song[int(a * R):int(b * R)].copy(); e = np.minimum(np.clip(np.arange(len(x)) / (fi * R), 0, 1), np.clip((len(x) - np.arange(len(x))) / (fo * R), 0, 1)); return x * e[:, None]
s0 = np.zeros((N, 2), 'f4'); put(cut(0, 102.2, .02, 3.), 1.2, 1., to=s0); dark = lp(s0, 420, 2) * .62; dark = room(dark, 1.8, .55, 1200, 8); mid = lp(s0, 1700, 1); w1 = up(sm(16, 36, K)); w2 = up(sm(34, 50, K)); lv = up(np.interp(K, [0, 12, 34, 47, 62, 80, 98, 104], [.30, .36, .46, .66, .56, .44, .30, .0]))
mus += ((dark * (1 - w1)[:, None] + mid * (w1 * (1 - w2))[:, None] + room(s0, .6, .12) * w2[:, None])) * lv[:, None]
put(room(cut(55.0, 63.2, .4, 1.6), .7, .25), 176.0, .16, to=mus); put(room(cut(0., 6.6, .02, 1.4), .7, .25), 190.4, .34, to=mus); put(room(cut(55.0, 63.4, .3, 1.8), .7, .25), 212.6, .34, to=mus)
put(room(cut(64.0, 91.0, .6, 5.5), .8, .16), 325.6, .62, to=mus); PART['music'] = mus
put(far_b, 32.0, .16, .0); put(far_b, 146.5, .10); put(near_b, 158.9, .62, .35); put(far_b, 317.6, .55); put(far_b, 324.0, .16)
put(room(cloth(1.6, 250, 2200), .5, .3), 162.0, .10, .2); put(knock(48, .12, .1), 161.4, .20, .35)                      # something soft is laid over me
put(knock(70, .10, .15), 131.4, .10, -.2); put(knock(66, .10, .15), 132.9, .07, -.25)                                     # somebody stands behind the sofa for a moment
# ---- the tape: narrow, a little out of tune, heavy steps
D = St.TAPE1 - St.TAPE0; n = int(D * R); t = np.arange(n) / R; tp = np.zeros((n, 2), 'f4'); q = cut(0, min(D, 101), .05, 2.); i = np.clip(t + .0016 * np.sin(2 * np.pi * .7 * t) + .0005 * np.sin(2 * np.pi * 6.1 * t), 0, D - .01) * R; a = np.clip(i.astype(int), 0, len(q) - 2); w = (i - a)[:, None]; tp += (q[a] * (1 - w) + q[a + 1] * w) * .42
step_ = lambda f: lp(noise(int(.45 * R)), f) * env(int(.45 * R), .01, .08)
for a, b, sp, l in ((0, 13, 1.5, .8), (13, 21, 1.1, .75), (62, 68, 1.4, .8)): [put(step_(95), u, l, to=tp) for u in np.arange(a + .3, b, 1 / sp)]
for u, x, l in ((8.2, cloth(1.6, 900, 6000), .10), (10.0, knock(900, .01, .8), .16), (25.0, cloth(3.0, 300, 2600), .26), (29.4, cloth(2.4, 300, 2600), .22), (34.6, knock(55, .12, .1), .8), (35.0, cloth(1.2, 300, 2400), .3), (39.4, knock(420, .03, .4), .10), (52.6, knock(210, .04, .4), .3), (53.6, cloth(1.2, 900, 6000), .14)): put(x, u, l, to=tp)
breath = lambda s: bp(noise(int(s * R)), 160, 900, 1) * np.sin(np.pi * np.linspace(0, 1, int(s * R))) ** 1.5; [put(breath(1.9), u, .16 if 34 < u < 50 else .08, to=tp) for u in np.arange(1., 66, 3.9)]
put(near_b * .8, 60.8, .5, to=tp); put(near_b[:int(1.5 * R)], 21.6, .16, to=tp); tp = tp + (noise(n) * .010)[:, None] + (np.sin(2 * np.pi * 60 * t) * .012)[:, None]; tp = hp(lp(tp, 4200, 2), 170, 2); tp = np.tanh(tp * 1.7) / 1.7
for c_ in (13., 24., 34., 50., 62.): e = np.exp(-((t - c_ - .06) / .07) ** 2); tp = tp * (1 - .8 * e[:, None]) + (hp(noise(n), 900) * e * .10)[:, None]
r, L_, R_ = place(St.TV); i0 = int(St.TAPE0 * R); tv = np.zeros((N, 2), 'f4'); tv[i0:i0 + n] = tp.mean(1)[:, None] * .95; st = np.zeros(N, 'f4'); k = (T > 230.5) & (T < St.TAPE0) & (T < 231.9) | (T > St.TAPE1 + .55) & (T < St.TAPE1 + 1.05); st[k] = noise(int(k.sum())) * .05; tv += lp(st, 6000)[:, None]; tv += (np.sin(2 * np.pi * 14900 * T) * .0016 * ((T > 230.4) & (T < St.TAPE1 + 1.05)))[:, None].astype('f4'); PART['tv'] = room(np.stack([tv[:, 0] * L_, tv[:, 1] * R_], 1), .35, .16, 4000, 6)
# ---- together: the fire steps back for the tape and for the dark
shut = up(np.interp(K, [156.4, 158.2, 163.6, 165.5], [1., .30, .30, 1.])); tape = up(np.interp(K, [230, 235, 301, 306], [1., .50, .50, 1.])); hall = up(np.interp(K, [306, 312, 324, 329], [1., .55, .45, 1.])); PART['fire'] *= (shut * tape * hall)[:, None]; PART['air'] *= (1 + 1.1 * up(np.interp(K, [308, 314, 323, 328], [0, 1, 1, 0])))[:, None]; PART['foley'] = out
mix = sum(PART.values()); mix = hp(mix, 28); mix *= np.minimum(np.clip(T / .25, 0, 1), np.clip((St.END - T) / 3.0, 0, 1))[:, None]
if __name__ == '__main__':
    import subprocess, re
    def lufs(f): e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='ignore').stderr; e = e[e.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1]), float(re.search(r'LRA:\s+(-?[\d.]+)', e)[1])
    sf.write('audio/_raw.wav', mix * .5, R, subtype='FLOAT'); a = lufs('audio/_raw.wav'); k = 10 ** ((-18.5 - a[0]) / 20) * .5; x = mix * k; c = 10 ** (-2 / 20); y = np.abs(x).max(1); from scipy.ndimage import maximum_filter1d, uniform_filter1d; e = maximum_filter1d(y, 481); e = np.minimum(1, c / np.maximum(e, 1e-9)); e = uniform_filter1d(e, 481); x *= e[:, None].astype('f4'); sf.write('audio/mix.wav', x, R, subtype='PCM_24'); print('mix', a, '->', lufs('audio/mix.wav'), 'turned down by the limiter at most', round(float(20 * np.log10(e.min())), 1), 'dB')
    for n, p in PART.items(): v = p * k; print(n, 'dB per 20 s:', [int(20 * np.log10(np.sqrt((v[i:i + 20 * R] ** 2).mean()) + 1e-6)) for i in range(0, N, 20 * R)])
