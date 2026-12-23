"""shoot.py first last [WxHxSPP] [outdir] : pieces of ten seconds -> film/p_000.mp4 ... ; a finished piece is skipped, a file film/PAUSE makes it wait.
Helper processes work out where everything stands, the graphics card only draws."""
import sys, os, time, subprocess, pickle, numpy as np
from concurrent.futures import ProcessPoolExecutor
import story as St
FPS, PIECE, GR, SHUT = St.FPS, 240, 4, .42; TOTAL = int(St.END * FPS); NARROW = float(os.environ.get('NARROW', 1))   # 0.62 for an upright picture
class Lists:                                                                     # stands in for the scene in a helper
    def __init__(s, dyn): s.dyn = dyn; s.names = set(); s.add = lambda n, d: s.names.add(n)
def init(dyn):
    global S_, things, rt; import things, rt; S_ = Lists(dyn); a = things.asset; m = {}; things.load(S_)
def prep(f, spp):
    t = f / FPS; T = [t + (g + .5) / GR * SHUT / FPS for g in range(GR)]; ride = St.KIND[St.ix(t)] in (2, 3); cams = [St.cam(T[i * GR // spp] if ride else t + (i + .5) / spp * SHUT / FPS) for i in range(spp)]; return f, cams, [rt.packi(things.at(S_, q), S_.dyn) for q in T], dict(fov=float(np.degrees(2 * np.arctan(np.tan(np.radians(St.fov(t) / 2)) * NARROW))), time_=t, clock=St.clock(t), lamp=St.LAMP(t), always=St.ALWAYS(t), lf=St.faces(t), keys=St.keys(t), expo=St.expo(t)), St.levels(t)
if __name__ == '__main__':
    import rt, things, psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    a, b = int(sys.argv[1]), int(sys.argv[2]); W, H, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080x8').split('x')); out = sys.argv[4] if len(sys.argv) > 4 else 'film'; os.makedirs(out, exist_ok=True); S = rt.Scene(W, H); things.load(S); print('ready', flush=True)
    with ProcessPoolExecutor(4, initializer=init, initargs=(S.dyn,)) as X:
        for p in range(a, b + 1):
            F = range(p * PIECE, min((p + 1) * PIECE, TOTAL)); name = f'{out}/p_{p:03d}.mp4'
            if not len(F) or os.path.exists(name): continue
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '4', f'{out}/_{p:03d}.mp4'], stdin=subprocess.PIPE); t0 = time.time(); Q = [X.submit(prep, f, spp) for f in F[:6]]; k = 6
            for n, f in enumerate(F):
                while os.path.exists('film/PAUSE'): time.sleep(3)
                g, cams, L, kw, lv = Q.pop(0).result()
                if k < len(F): Q.append(X.submit(prep, F[k], spp)); k += 1
                ff.stdin.write(S.frame(lambda i: cams[i], lambda i: L[i * GR // spp], lv, spp=spp, f=f, group=max(spp // GR, 1), **kw).tobytes())
                if n % 24 == 23: print(p, n + 1, round((time.time() - t0) / (n + 1), 2), 's/frame', time.strftime('%H:%M:%S'), flush=True)
            ff.stdin.close(); ff.wait(); os.replace(f'{out}/_{p:03d}.mp4', name) if ff.returncode == 0 else print('coding failed', p); print('piece', p, round(time.time() - t0), 's', flush=True)
