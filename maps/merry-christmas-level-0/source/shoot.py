"""shoot.py first last [WxHxSPP] [outdir] : pieces of ten seconds -> film/p_000.mp4 ... ; a finished piece is skipped, a file film/PAUSE makes it wait. helpers work out where everything stands, the graphics card only draws
shoot.py look t t ... [WxHxSPP] : single pictures -> log/s_<t>.jpg"""
import sys, os, time, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
import story as St, light, scene
FPS, PIECE, GR, SHUT = St.FPS, 240, 4, .42; TOTAL = int(St.END * FPS); NARROW = float(os.environ.get('NARROW', 1)); sm = St.sm; CAP0, CAP1 = 334.6, 340.6
class Lists: dyn = {}
def init(dyn):
    global S_, rt; import rt; S_ = Lists(); S_.dyn = dyn
def prep(f, spp):
    t = f / FPS; T = [t + (g + .5) / GR * SHUT / FPS for g in range(GR)]; cams = [St.cam(t + (i + .5) / spp * SHUT / FPS) for i in range(spp)]; fl = St.state(t)[2]
    return f, cams, [rt.packi(scene.at(S_, q), S_.dyn) for q in T], dict(fov=float(np.degrees(2 * np.arctan(np.tan(np.radians(St.fov(t) / 2)) * NARROW))), time_=t, expo=St.expo(t), cups=scene.cups(t), puff=scene.puffs(t)), dict(t=t, fire=fl, tubes=St.tubes(t), lid=St.lids(t))
# ---- what is on the tube
_t = _m = None; BACK = .26; NG = np.random.default_rng(9); SN = [NG.integers(0, 255, (240, 320), 'u1').repeat(2, 0).repeat(2, 1) for _ in range(12)]
def tube(t):
    """-> picture (bottom row first) or None, how bright"""
    global _t
    if t < 226. and os.path.exists('data/mirror2.npy'):
        global _m
        if _m is None: _m = np.load('data/mirror2.npy', mmap_mode='r')
        return np.asarray(_m[int(np.clip((t - scene.MIR0) * FPS, 0, len(_m) - 1))]), BACK * float(sm(104., 108., t) * (1 - sm(185., 187.5, t)))
    if not 230.4 < t < St.TAPE1 + 1.4: return None, 0.
    if _t is None and os.path.exists('data/tape2.npy'): _t = np.load('data/tape2.npy', mmap_mode='r')
    n = int(t * FPS); warm = float(sm(230.4, 231.6, t)) * (1. if t < St.TAPE1 + 1.0 else max(0., 1 - (t - St.TAPE1 - 1.0) / .25)); q = SN[n % 12]
    if t < 231.9 or t > St.TAPE1 + .55: return np.dstack([q // 2] * 3), warm
    if t < St.TAPE0: a = np.zeros((480, 640, 3), 'u1'); a[:] = (22, 40, 165); k = 1 if t < St.TAPE0 - .5 else .3; return (a * k + (q[..., None] * (1 - k) * .5)).astype('u1'), 1.
    if _t is None: return np.dstack([q // 3] * 3), 1.
    return np.asarray(_t[min(int((t - St.TAPE0) * 24), len(_t) - 1)]), 1.
def glow(p, on): return (0, 0, 0) if p is None else tuple(((p[::16, ::16] / 255.) ** 2.2).mean((0, 1)) * on)
# ---- on the finished picture: lids and the one line of text
_c = {}
def lids(im, k):
    H, W, _ = im.shape
    if k <= .004: return im
    if 'g' not in _c or _c['g'][0].shape[1] != W: x = np.linspace(-1, 1, W, dtype='f4')[None]; _c['g'] = (x, np.linspace(1, -1, H, dtype='f4')[:, None])
    x, y = _c['g']; e = 1.35 * (1 - k); up = e * (1 - .30 * x * x) - .10 * k; lo = -e * .85 * (1 - .22 * x * x) - .10 * k; s = .10 + .10 * k; m = np.clip((up - y) / s + .5, 0, 1) * np.clip((y - lo) / s + .5, 0, 1); m = m * m * (3 - 2 * m); return (im * m[..., None] + np.array([5, 1.5, .8], 'f4') * (1 - m[..., None])).astype('u1')
def words(im, t):
    a = float(sm(CAP0, CAP0 + 1.3, t) * (1 - sm(CAP1 - 1.2, CAP1, t)))
    if a <= 0: return im
    H, W, _ = im.shape
    if 'w' not in _c:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
        F = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', int((.040 if W > H else .026) * H)); q = Image.new('L', (W, H), 0); d = ImageDraw.Draw(q); L = ['Even here, someone remembered you.'] if W > H else ['Even here,', 'someone remembered you.']
        for i, l in enumerate(L): w = d.textlength(l, font=F); d.text(((W - w) / 2, H * (.845 if W > H else .70) + i * F.size * 1.35), l, font=F, fill=255)
        b = np.asarray(q.filter(ImageFilter.GaussianBlur(H * .012))).astype('f4') / 255; _c['w'] = np.asarray(q).astype('f4') / 255, np.clip(b * 1.5, 0, 1)
    w, b = _c['w']; o = im * (1 - .62 * a * b[..., None]); return (o * (1 - a * w[..., None]) + np.array([255, 240, 214], 'f4') * (a * w[..., None])).astype('u1')
def draw(S, job, spp):
    f, cams, L, kw, q = job; t = q['t']; p, on = tube(t); g = light.groups(t, tubes=q['tubes'], tv=glow(p, on if t > 230. else 0.), f=q['fire']['k']); im = S.frame(lambda i: cams[i], lambda i: L[i * GR // spp], g, q['fire'], spp=spp, f=f, group=max(spp // GR, 1), scr=p, scrOn=on, **kw); return words(lids(im, q['lid']), t)
if __name__ == '__main__':
    import rt, psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if sys.argv[1] == 'look':
        from PIL import Image; A = sys.argv[2:]; Z_ = A.pop() if 'x' in A[-1] else '960x540x8'; W, H, spp = (int(q) for q in Z_.split('x')); S = rt.Scene(W, H); S.band = 64; scene.load(S); init(S.dyn); globals()['rt'] = rt
        for a in A: t0 = time.time(); im = draw(S, prep(int(float(a) * FPS), spp), spp); Image.fromarray(im).save(f'log/s_{a}.jpg', quality=90); print(a, im.mean((0, 1)).round(1), round(time.time() - t0, 2), 's', flush=True)
        sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2]); W, H, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080x8').split('x')); out = sys.argv[4] if len(sys.argv) > 4 else 'film'; os.makedirs(out, exist_ok=True); S = rt.Scene(W, H); scene.load(S); print('ready', flush=True)
    with ProcessPoolExecutor(4, initializer=init, initargs=(S.dyn,)) as X:
        for p in range(a, b + 1):
            F = range(p * PIECE, min((p + 1) * PIECE, TOTAL)); name = f'{out}/p_{p:03d}.mp4'
            if not len(F) or os.path.exists(name): continue
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '4', f'{out}/_{p:03d}.mp4'], stdin=subprocess.PIPE); t0 = time.time(); Q = [X.submit(prep, f, spp) for f in F[:6]]; k = 6
            for n, f in enumerate(F):
                while os.path.exists(f'{out}/PAUSE'): time.sleep(3)
                job = Q.pop(0).result()
                if k < len(F): Q.append(X.submit(prep, F[k], spp)); k += 1
                ff.stdin.write(draw(S, job, spp).tobytes())
                if n % 24 == 23: print(p, n + 1, round((time.time() - t0) / (n + 1), 2), 's/frame', time.strftime('%H:%M:%S'), flush=True)
            ff.stdin.close(); ff.wait(); os.replace(f'{out}/_{p:03d}.mp4', name) if ff.returncode == 0 else print('coding failed', p); print('piece', p, round(time.time() - t0), 's', flush=True)
