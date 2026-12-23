"""shot.py WxHxS t|name ... : single pictures. a number is a moment of the film, a name one of the VIEWS"""
import sys, time, numpy as np, rt, things, story as St; from PIL import Image
VIEWS = dict(wide=((-16, 1.5, -30), (10, 0, -8), (0, 0, 1), 88), plaza=((-9, -5, -34.3), (6, 1, -31), (0, 0, 1), 78), shops=((-11, -3.5, -34.35), (-10.4, -8, -34.4), (0, 0, 1), 70), esc=((15, -1.2, -34.3), (30, -1.2, -24), (0, 0, 1), 78), ball=((7.6, -9, 0), (0, 0, 0), (0, 1, 0), 80), f2=((34.35, -14, -14), (36, 3, 2), (-1, 0, 0), 80), f4=((13, 34.3, -4), (0, 34.6, 1), (0, -1, 0), 80), f5=((6, -34.3, -.4), (-2, -34.6, 0), (0, 1, 0), 78), f6=((12, 2, 34.3), (-4, 0, 34.8), (0, 0, -1), 80), f3=((-34.3, -12, 3), (-35, 3, 0), (1, 0, 0), 80), pit=((-16.4, -.95, -38.2), (-9, -.6, -33.5), (0, 0, 1), 78), corner=((8, 8, -34.3), (30, 30, -28), (0, 0, 1), 70))
W, H, spp = (int(q) for q in sys.argv[1].split('x')); t0 = time.time(); S = rt.Scene(W, H); things.load(S); print('scene', round(time.time() - t0, 1), flush=True); tag = ''
for n in sys.argv[2:]:
    if n.startswith('tag='): tag = n[4:]; continue
    t0 = time.time()
    if n in VIEWS: p, a, u, f = VIEWS[n]; c = rt.look(p, a, u); t = 24.; I = things.at(S, t, p)
    else: t = float(n); c = St.cam(t); f = St.fov(t); I = things.at(S, t)
    a = S.frame(lambda i: c, lambda i: I, St.levels(t), spp=spp, fov=f, time_=t, clock=St.clock(t), lamp=St.LAMP(t), always=St.ALWAYS(t), still=True, lf=St.faces(t), keys=St.keys(t), expo=St.expo(t) if n not in VIEWS else 1.); Image.fromarray(a).save(f'log/v_{tag}{n}.jpg', quality=92); print(n, round(time.time() - t0, 2), 's', a.mean().round(1), flush=True)
