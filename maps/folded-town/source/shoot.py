"""shoot.py first last [WxHxSPP] [outdir] : pieces of ten seconds -> film/p_000.mp4 ... ; a finished piece is skipped, a file film/PAUSE makes it wait. helpers work out where everything stands, the graphics card only draws
shoot.py look t t ... [WxHxSPP] : single pictures -> log/s_<t>.jpg"""
import sys, os, time, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
import story as St, scene
FPS, PIECE, GR, SHUT = St.FPS, 240, 4, .42; TOTAL = int(round(St.END * FPS)); NARROW = float(os.environ.get('NARROW', 1))
class Lists: dyn = {}
def init(dyn):
    global S_, rt; import rt; S_ = Lists(); S_.dyn = dyn
T_ = R_ = 0
def put(a, b):                                                                    # another program may hold a fresh file for a moment
    for n in range(60):
        try: return os.replace(a, b)
        except PermissionError: time.sleep(1)
    os.replace(a, b)
def shared():                                                                    # is the shared picture/film queue (ComfyUI) working? only the number of running jobs is read
    global T_, R_
    if time.time() - T_ > 6:
        import json, urllib.request; T_ = time.time()
        try: R_ = len(json.load(urllib.request.urlopen('http://127.0.0.1:8188/queue', timeout=3))['queue_running'])
        except Exception: R_ = 0
    return R_ > 0
def samples(t, spp): return spp * 4 if 344.1 < t < 348.6 else spp * 2 if St.REW + .4 < t < 362. else spp       # the way back is fast, the car behind us is close
def prep(f, spp):
    t = f / FPS; spp = samples(t, spp); TH = [St.things(t + (g + .5) / GR * SHUT / FPS) for g in range(GR)]; k = St.look(t); k['fov'] = float(np.degrees(2 * np.arctan(np.tan(np.radians(k['fov'] / 2)) * NARROW)))
    return f, spp, [St.cam(t + (i + .5) / spp * SHUT / FPS) for i in range(spp)], [(rt.packi(I, S_.dyn), L) for I, L in TH], k
def draw(S, job): f, spp, cams, L, k = job; return S.frame(lambda i: cams[i], lambda i: L[i * GR // spp], spp=spp, f=f, group=max(spp // GR, 1), **k)
if __name__ == '__main__':
    import rt, psutil
    if sys.argv[1] == 'look':
        from PIL import Image; A = sys.argv[2:]; Z_ = A.pop() if 'x' in A[-1] else '960x540x8'; W, H, spp = (int(q) for q in Z_.split('x')); S = rt.Scene(W, H); scene.load(S, sorted({n for a in A for n in St.names(float(a))})); init(S.dyn); globals()['rt'] = rt
        for a in A: t0 = time.time(); im = draw(S, prep(int(float(a) * FPS), spp)); Image.fromarray(np.ascontiguousarray(im)).save(f'log/s_{a}.jpg', quality=91); print(a, im.mean((0, 1)).round(1), round(time.time() - t0, 2), 's', flush=True)
        sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2]); W, H, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080x8').split('x')); out = sys.argv[4] if len(sys.argv) > 4 else 'film'; os.makedirs(out, exist_ok=True); S = rt.Scene(W, H); scene.load(S); print('ready', flush=True)
    with ProcessPoolExecutor(4, initializer=init, initargs=(S.dyn,)) as X:
        for p in range(a, b + 1):
            F = range(p * PIECE, min((p + 1) * PIECE, TOTAL)); name = f'{out}/p_{p:03d}.mp4'
            if not len(F) or os.path.exists(name): continue
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '4', f'{out}/_{p:03d}.mp4'], stdin=subprocess.PIPE)
            Q = [X.submit(prep, f, spp) for f in F[:10]]; k = 10; t0 = time.time()
            for n, f in enumerate(F):
                while os.path.exists(f'{out}/PAUSE') or shared(): time.sleep(3)
                job = Q.pop(0).result()
                if k < len(F): Q.append(X.submit(prep, F[k], spp)); k += 1
                ff.stdin.write(np.ascontiguousarray(draw(S, job)).tobytes())
                if n % 24 == 23: print(p, n + 1, round((time.time() - t0) / (n + 1), 2), 's/frame', time.strftime('%H:%M:%S'), flush=True)
            ff.stdin.close(); ff.wait(); put(f'{out}/_{p:03d}.mp4', name) if ff.returncode == 0 else print('coding failed', p); print('piece', p, round(time.time() - t0), 's', flush=True)
