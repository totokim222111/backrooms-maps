"""shoot.py first last [WxHxSPP] [outdir] [plan] : pieces of ten seconds -> film/p_000.mp4 ... ; a finished piece is skipped, a file film/PAUSE makes it wait.
plan: film (default) or one of the lists in shorts.py. Helper processes work out where everything stands, the graphics card only draws."""
import sys, os, time, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
import story as St
FPS, PIECE, GR, SHUT = St.FPS, 240, 4, .42; NARROW = float(os.environ.get('NARROW', 1))
def plan(n):
    if n == 'film': return int(St.END * FPS), lambda f: dict(s=f / FPS)
    import shorts; return shorts.PLANS[n]
def samples(name, f, spp):
    """half as many where nothing is out of focus"""
    return spp if name != 'film' or 131 < f / FPS < 184 else max(GR, spp // 2)
class Lists:
    def __init__(s, dyn): s.dyn = dyn; s.add = lambda n, d: None
def init(dyn, name):
    global S_, things, rt, TIME, NAME; import things, rt; NAME = name; S_ = Lists(dyn); TIME = plan(name)[1]
def lids(im, k):
    """my eyelids close over the picture"""
    if k > .999: return im
    H, W = im.shape[:2]; x = (np.arange(W) / W * 2 - 1); e = 1 - .55 * x ** 2; k2 = k ** 1.3 * 1.75; up, lo = -e * k2, e * k2 * .78; y = (np.arange(H) / H * 2 - 1)[:, None]; b = .10 + .16 * (1 - k); a = np.clip((y - up) / b + .5, 0, 1) * np.clip((lo - y) / b + .5, 0, 1); a = a * a * (3 - 2 * a) * min(1, k * 3 + (k > .02) * .1); return (im * a[..., None]).astype('u1')
def prep(f, spp):
    spp = samples(NAME, f, spp)
    q = TIME(f); s = q['s']; still = q.get('still'); cf = q.get('cam', St.cam); sp = q.get('speed', 1.); T = [s + sp * (g + .5) / GR * SHUT / FPS for g in range(GR)]; C = [cf(T[i * GR // spp]) for i in range(spp)]; c = C[spp // 2]; fov = q.get('fov', 1.) * c[4]; fov = float(np.degrees(2 * np.arctan(np.tan(np.radians(fov / 2)) * NARROW)))
    return f, [x[:4] for x in C], [rt.packl(things.at(t, still), S_.dyn) for t in T], St.world(s, still), dict(time_=s, fov=fov, expo=q.get('expo', St.expo)(s), aperture=c[5], focus=c[6], beam=St.beam(s) if still is None else (0, 1)), q.get('lid', St.lidmask)(s)
if __name__ == '__main__':
    import rt, things, psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    a, b = int(sys.argv[1]), int(sys.argv[2]); W, H, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080x8').split('x')); out = sys.argv[4] if len(sys.argv) > 4 else 'film'; name = sys.argv[5] if len(sys.argv) > 5 else 'film'; os.makedirs(out, exist_ok=True); TOTAL = plan(name)[0]; S = rt.Scene(W, H); things.load(S); print('ready', flush=True)
    with ProcessPoolExecutor(4, initializer=init, initargs=(S.dyn, name)) as X:
        for p in ([int(x) for x in os.environ['ORDER'].split(',')] if 'ORDER' in os.environ else range(a, b + 1)):
            F = range(p * PIECE, min((p + 1) * PIECE, TOTAL)); fn = f'{out}/p_{p:03d}.mp4'
            if not len(F) or os.path.exists(fn): continue
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '4', f'{out}/_{p:03d}.mp4'], stdin=subprocess.PIPE); t0 = time.time(); Q = [X.submit(prep, f, spp) for f in F[:8]]; k = 8
            for n, f in enumerate(F):
                while os.path.exists('film/PAUSE'): time.sleep(3)
                g, cams, L, st, kw, lid = Q.pop(0).result()
                if k < len(F): Q.append(X.submit(prep, F[k], spp)); k += 1
                m = len(cams); ff.stdin.write(lids(S.frame(lambda i: cams[i], lambda i: L[i * GR // m], st, spp=m, f=f, group=max(m // GR, 1), **kw), lid).tobytes())
                if n % 24 == 23 or n == 5: print(p, n + 1, round((time.time() - t0) / (n + 1), 2), 's/frame', time.strftime('%H:%M:%S'), flush=True)
            ff.stdin.close(); ff.wait(); os.replace(f'{out}/_{p:03d}.mp4', fn) if ff.returncode == 0 else print('coding failed', p); print('piece', p, round(time.time() - t0), 's', flush=True)
