"""python short.py    an upright film of half a minute: the same duck, four times as large after every slide -> data_s/"""
import json, sys, numpy as np; from story import *; import story as S; import h01, h2, h34, h567; from story import W, SPL, RING, LENS, SND
OLD = list(S.W); S.W.clear(); S.SPL.clear(); S.RING.clear(); S.LENS.clear(); S.SND.clear(); FPSN = lambda s: np.arange(int(round(s * FPS))) / FPS; D3 = lambda *a: (lambda t: np.broadcast_to(vec(*a), (len(t), 3)))
class H(S.Hall):
    pass
def whoosh(name, P, s, F, a, b, v, **k):
    """the last piece of a slide"""
    h = H(name); R = slide(P, s, F, a, b, v, **k); h.add(R); h.say(k.get('snd', 'rush') if False else 'rush', 0, h.now); return h
def still(name, sec, p, yaw, duck, size, look, seed, up=0., level=0., g=-Zu, A0=np.eye(3), lean=0., dy=None, bob=.7, drift=(0, 0)):
    """afloat, looking at the duck"""
    h = H(name); t = FPSN(sec); h.add(swim(t, [(0, p[0], p[1]), (sec, p[0] + drift[0], p[1] + drift[1])], [(0, yaw), (sec, yaw)], seed=seed, bob=bob, level=level, g=g)); R = np.concatenate(h.R)
    if duck is not None: P_ = np.broadcast_to(vec(*duck), (len(t), 3)).copy(); z, r, q = bobbing(t, size, seed + 3, .8); y = np.full(len(t), dy) if dy is not None else face(np.zeros((len(t), 3)), (R[:, :3] - P_) @ A0, .5); P_ += A0[:, 2] * (z + up)[:, None]; h.obj['duck'] = mats(P_, y, size, r, q + lean * np.ones(len(t)), A0)
    h.look = [(-1., 99, .01, D3(*look))]; h.fv = 1.; return h
# 1  the duck on the ring
h = H('h0'); t = FPSN(2.3); h.add(swim(t, [(0, .10, 2.10), (2.3, .12, 2.24)], [(0, np.pi / 2), (2.3, np.pi / 2 + .02)], seed=11, bob=.6)); R = np.concatenate(h.R); M = np.stack([R[:, 3:6], np.cross(R[:, 6:9], R[:, 3:6]), R[:, 6:9]], 2); D = R[:, :3] + np.einsum('nij,j->ni', M, vec(.47, 0, TOP)); h.obj['duck'] = mats(D, np.arctan2(R[:, 4], R[:, 3]) + np.pi, .10, .05 * noise(4, t, (.8, 1.7)), 0 * t); h.near = lambda t: 1.55 + 0 * t; h.look = [(-1, 99, .01, D3(.12, 2.75, .30))]; h.foc = [(0, .5), (3, .5)]; h.say('squeak', .7, .10)
FT = Q.frames(h01.T4, bank=.3); h = whoosh('h1', h01.T4, h01.T4s, FT, 35.5, h01.T4s[-1] - .3, 13, vlo=13, vhi=15)
h = still('h1', 2.35, (1.2, 21.0), .95, (2.1, 22.45, 0), .41, (2.1, 22.45, .30), 41, drift=(.10, .13)); h.say('squeak', .55, .41); h.ring(-.6, (2.1, 22.4), .12)
FJ = Q.frames(h2.J_, bank=.45, v=9.); h = whoosh('h2', h2.J_, h2.Js, FJ, h2.Js[-1] - 13., h2.Js[-1] - .4, 14, vlo=14, vhi=16, pm=.7)
h = still('h2', 2.5, (-13.4, 13.6), 2.2, (-16.2, 18.4, 0), 1.62, (-16.2, 18.4, 1.05), 42, drift=(-.12, .2)); h.say('squeak', .6, 1.62); h.ring(-.8, (-16.2, 18.4), .3, 2)
FO3 = Q.frames(h34.O3); h = whoosh('h3', h34.O3, h34.O3s, FO3, h34.O3s[-1] - 11., h34.O3s[-1] - .3, 13, vlo=13, vhi=15)
h = still('h3', 3.1, (.2, 96), np.pi / 2, (.1, 109.5, 0), 6.4, (.1, 109.5, 3.5), 43, drift=(0, .5)); t = h.t(); on_ = (t > .62) & ~((t > .74) & (t < .86)); h.kv.update(g0=lambda t, a=on_: a * 1.7, g1=lambda t, a=.03 + .39 * sm(.55, 1.0, t): a, r3=lambda t: 1 + 0 * t); h.say('back', .62); h.say('squeak', 1.05, 6.4); h.ring(-1.5, (.1, 109.5), .4, 4)
F4 = Q.frames(h34.C4, bank=.35, v=8., ups=h34.ups4(h34.C4)); h = whoosh('h4', h34.C4, h34.C4s, F4, h34.C4s[-1] - 13., h34.C4s[-1] - .4, 14, vlo=14, vhi=16, down=-h34.ups4(h34.C4) * .55)
A4 = np.diag([1., -1, -1]); h = still('h4', 2.7, (-19.5, -15.5), .6, (6., 2., -h34.WL), 25.6, (4., .4, 42.5), 44, g=Zu, level=h34.WL, A0=A4, drift=(.4, .3), lean=.30); h.kv['g1'] = lambda t: .75 + 0 * t; h.say('squeak', .5, 25.6)
F5 = Q.frames(h567.R5, bank=.35, v=11.); a = float(h567.R5s[np.argmin(abs(h567.R5[:, 1] - 146))]); h = whoosh('h5', h567.R5, h567.R5s, F5, a, a + 30, 16, vlo=16, vhi=17, pm=.3); h.lift = lambda t: .95 + 0 * t; h.look = [(-1, 99, .01, D3(-1., 287, 77))]
h = still('h5', 3.1, (0, 446), -np.pi / 2, (0, 330, 0), 102., (0, 372, 54), 45, up=6., lean=.36, dy=np.pi / 2, drift=(0, -.8)); o = np.zeros((len(h.t()), 12)); h.obj['over'] = o; h.say('squeak', .3, 102.)
h = still('h6', 3.7, (0, 24), np.pi / 2, (0, h567.Y6, 0), 410., (0, 300, 226), 46, dy=-np.pi / 2, bob=1.4, drift=(0, 1.2)); t = h.t(); le = .20 + .26 * sm(.1, 3.5, t); h.obj['duck'] = mats(np.stack([0 * t, h567.Y6 + 0 * t, 30 * le], 1), -np.pi / 2 + 0 * t, 410., 0 * t, le); h.say('squeak', .15, 410.); h.kv['ev'] = lambda t: .25 + 0 * t
# 9  and what looks in
h = H('h0'); t = FPSN(4.6); h.add(swim(t, [(0, .10, 2.10), (4.6, .10, 2.12)], [(0, np.pi / 2), (4.6, np.pi / 2)], seed=11, bob=.5)); R = np.concatenate(h.R); D = R[:, :3] + vec(0, .47, TOP); h.obj['duck'] = mats(D, np.arctan2(R[:, 4], R[:, 3]) + np.pi * (1 - sm(1.2, 2.0, t)), .10, 0 * t, -.55 * sm(1.2, 2.0, t)); ex = keys([(0, 3.4, 8.6), (.5, 2.6, 8.0), (2.1, .15, 6.25), (4.6, .08, 6.15)], t, .1); ec = sm(-.3, .9, t); h.kv.update(eyex=lambda t, a=ex[:, 0]: a, eyey=lambda t, a=ex[:, 1]: a, eye=lambda t, a=ec: a, sun=lambda t, a=ec: 1 - a, g2=lambda t, a=ec: 1 - a, g0=lambda t, a=ec: 1 - .52 * a, tg=lambda t, a=ec: 1 - .30 * a, tb=lambda t, a=ec: 1 - .78 * a, ev=lambda t: -.2 + 0 * t); h.near = lambda t: .8 + 0 * t
h.look = [(-1, .6, .3, D3(.1, 4.0, .5)), (.35, 99, .9, D3(.05, 5.35, 2.6))]; h.foc = [(0, 2), (5, 4)]; h.say('shade', 0.); h.say('squeak', 1.9, 1640.)
if __name__ == '__main__':
    TR, OB, HA, RA = [], [], [], []
    for h in S.W:
        K, R = S.camera(h); n = len(K); K[:, KEY.index('fov')] = np.radians(96 if R[:, 9].max() > 6 else 90); TR.append(K); RA.append(R); HA += [HL.index(h.name)] * n; o = np.zeros((n, len(OBJ), 12)); f, u = R[:, 3:6], R[:, 6:9]; o[:, 0] = np.concatenate([np.stack([f, np.cross(u, f), u], 2), R[:, :3, None]], 2).reshape(n, 12)
        for k, m in h.obj.items(): o[:, OBJ.index(k)] = m
        if h.name == 'h5' and 'over' not in h.obj: o[:, OBJ.index('over')] = np.eye(4)[:3].ravel(); o[:, 1] = mats(np.tile(vec(0, 330, 0), (n, 1)), np.full(n, -np.pi / 2), 102.)
        if h.name == 'h4' and 'duck' not in h.obj: o[:, 1] = mats(np.tile(vec(6., 2., -h34.WL), (n, 1)), np.full(n, 2.2), 25.6, 0 * f[:, 0], 0 * f[:, 0], A4)
        OB.append(o); print(f'{h.name}  {h.t0:6.2f} .. {h.t0 + n / FPS:6.2f}')
    TR, OB, RA = np.concatenate(TR), np.concatenate(OB), np.concatenate(RA); N = len(TR); assert np.isfinite(TR).all() and np.isfinite(OB).all(); TR.astype(np.float32).tofile('data_s/track.bin'); OB.astype(np.float32).tofile('data_s/objs.bin'); cuts = [int(sum(h.n for h in S.W[:i])) - 1 for i in range(1, len(S.W))]
    json.dump(dict(fps=FPS, n=N, keys=len(KEY), ch={k: i for i, k in enumerate(KEY)}, objs=OBJ, halls=HL, hall=HA, cuts=cuts, splash=SPL, rings=RING, lens=LENS), open('data_s/story.json', 'w')); json.dump(dict(end=N / FPS, halls=[(h.name, h.t0, h.n / FPS) for h in S.W], events=SND), open('data_s/events.json', 'w')); np.savez('data_s/story.npz', track=TR, raft=RA, objs=OB, hall=HA); print(N, 'pictures', round(N / FPS, 2), 's')
