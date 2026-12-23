"""tape.py first last [spp] : the picture on the tube, 68 s at 24 frames, 640 x 480 -> data/tape/raw_00000.npy ... ; tape.py vhs -> data/tape2.npy with the look of an old cassette
tape.py look u ... : single pictures -> log/tp_<u>.jpg"""
import sys, os, time, numpy as np; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
W, H, FPS, LEN = 640, 480, 24, 68.
def vhs(im, u, k, v, g, hour):
    """one picture as uint8 -> what the machine makes of it. u seconds, k piece, v seconds into the piece"""
    a = im.astype('f4') / 255; y = a @ np.array([.30, .59, .11], 'f4'); cb = a[..., 2] - y; cr = a[..., 0] - y; n = int(u * 24)
    y = nd.gaussian_filter1d(y, 1.15, axis=1); y = y + .55 * (y - nd.gaussian_filter1d(y, 2.4, axis=1)); y = np.roll(y, 1, 1) * .12 + y * .88
    cb = nd.gaussian_filter(np.roll(cb, 5, 1), (1.6, 6.)); cr = nd.gaussian_filter(np.roll(cr, 5, 1), (1.6, 6.)); ln = g.normal(0, .010, (H, 1)).astype('f4')
    y = y + nd.gaussian_filter1d(g.normal(0, .075, (H, W)).astype('f4'), 1.1, axis=1) * (1.1 - y) + ln * .6; cn = nd.gaussian_filter(g.normal(0, 1, (H // 4, W // 8)).astype('f4'), .8); cb = cb + nd.zoom(cn, (4, 8), order=1) * .022; cr = cr + nd.zoom(cn[::-1], (4, 8), order=1) * .022
    o = np.stack([y + cr * 1.12, y - .51 * cr * 1.12 - .19 * cb * 1.05, y + cb * 1.05], -1); o = .055 + .90 * o
    sh = (1.1 * np.sin(np.arange(H) / 37. + u * 3) + g.normal(0, .35, H)).astype('f4') + np.where(np.arange(H) > H - 13, (np.arange(H) - H + 13) * 4. + g.normal(0, 7, H), 0)          # lines that do not start in the same place; the head switches at the bottom
    cut = np.exp(-v / .16) if k else 0.; band = (u * 61) % 900 - 150
    sh = sh + cut * 70 * np.sin(np.arange(H) / 21. + n) + 9 * np.exp(-((np.arange(H) - band) / 9.) ** 2) * g.normal(0, 1, H); X = (np.arange(W)[None] - sh[:, None]); i = np.clip(np.floor(X).astype(int), 0, W - 2); f = np.clip(X - i, 0, 1)[..., None]; r = np.arange(H)[:, None]; o = o[r, i] * (1 - f) + o[r, i + 1] * f
    for _ in range(g.poisson(.9 + 26 * cut)): yy, x0, L = g.integers(0, H - 1), g.integers(0, W), g.integers(20, 170); o[yy:yy + 1 + (g.random() < .3), x0:x0 + L] += np.linspace(1, .1, min(L, W - x0))[None, :, None] * g.uniform(.35, .9)
    im = Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); F = ImageFont.truetype('C:/Windows/Fonts/consolab.ttf', 30); m = int(hour * 60 + u / 60); hh, mm = (m // 60) % 24, m % 60; tx = f"{'PM' if hh >= 12 else 'AM'} {(hh - 1) % 12 + 1:2d}:{mm:02d}"; dt = 'DEC.24' if hour > 13 else 'DEC.25'
    t1 = Image.new('L', (W, H), 0); e = ImageDraw.Draw(t1); e.text((44, H - 96), tx, font=F, fill=235); e.text((44, H - 64), dt, font=F, fill=235)
    if u < 5.5: e.text((44, 34), 'PLAY', font=F, fill=235); e.polygon([(126, 40), (126, 60), (143, 50)], fill=235)
    q = nd.gaussian_filter1d(np.asarray(t1).astype('f4') / 255, .9, axis=1); q = np.maximum(q, 0); o = np.asarray(im).astype('f4') / 255; s = np.roll(np.roll(q, 2, 1), 2, 0); o = o * (1 - s[..., None] * .75); o = o * (1 - q[..., None]) + q[..., None] * np.array([.90, .92, .88]); return (np.clip(o, 0, 1) * 255).astype('u1')
def raw(S, u, spp, f):
    import scene, light
    A = [scene.tape(S, u + (i + .5) / spp * .5 / FPS) for i in range(spp)]; L = A[spp // 2][2]; fl = light.fire(u + 900); G = light.groups(u + 900, tubes=L['tubes'], f=fl['k']); return S.frame(lambda i: A[i][0], lambda i: A[i][1], G, fl, spp=spp, f=f, group=1, time_=u + 900, fov=L['fov'], expo=L['expo'], cups=L['cups'], grain=0.), L
def back(S, t, spp=4):
    """the room in the glass of the dark tube, as the mirror shows it"""
    import scene, light, story as St
    c, L = scene.mirror(S, t); fl = St.state(t)[2]; G = light.groups(t, tubes=St.tubes(t), f=fl['k']); im = S.frame(lambda i: c, lambda i: L, G, fl, spp=spp, f=int(t * 24), group=2, time_=t, fov=50., expo=2.9, grain=0.); a = nd.gaussian_filter(im[:, ::-1].astype('f4'), (1.1, 1.1, 0)); y = a @ np.array([.3, .59, .11], 'f4'); a = a * .72 + y[..., None] * np.array([.24, .29, .31], 'f4'); return np.clip(a, 0, 255).astype('u1')
if __name__ == '__main__':
    if sys.argv[1] == 'vhs':
        import scene, psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS); N = int(LEN * FPS); O = np.lib.format.open_memmap('data/tape2.npy', 'w+', 'u1', (N, H, W, 3)); g = np.random.default_rng(1)
        class D: dyn = {}
        for n in range(N):
            u = n / FPS; k = next((i for i, (a, b) in enumerate(scene.SEG) if u < b), 5); O[n] = vhs(np.load(f'data/tape/raw_{n:05d}.npy'), u, k, u - scene.SEG[k][0], g, scene.tape(D, u)[2]['hour'])[::-1]
        O.flush(); print('tape', N)
    else:
        import rt, scene; S = rt.Scene(W, H); scene.load(S); os.makedirs('data/tape', exist_ok=True)
        if sys.argv[1] == 'back':
            if len(sys.argv) > 2: [Image.fromarray(back(S, float(q))).save(f'log/bk_{q}.jpg', quality=92) for q in sys.argv[2:]]; sys.exit()
            N = int((scene.MIR1 - scene.MIR0) * FPS); O = np.lib.format.open_memmap('data/mirror2.npy', 'w+', 'u1', (N, H, W, 3))
            for n in range(N): O[n] = back(S, scene.MIR0 + n / FPS)[::-1]
            O.flush(); print('mirror', N); sys.exit()
        if sys.argv[1] == 'look':
            g = np.random.default_rng(1)
            for q in sys.argv[2:]: u = float(q); im, L = raw(S, u, 8, 0); Image.fromarray(vhs(im, u, L['k'], L['v'], g, L['hour'])).save(f'log/tp_{q}.jpg', quality=92); print(q, im.mean().round(1), flush=True)
        else:
            a, b, spp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6; t = time.time()
            for n in range(a, min(b, int(LEN * FPS))):
                f = f'data/tape/raw_{n:05d}.npy'
                if not os.path.exists(f): np.save(f, raw(S, n / FPS, spp, n)[0])
                if n % 100 == 0: print(n, round(time.time() - t), 's', flush=True)
