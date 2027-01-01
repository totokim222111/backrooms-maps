"""build.py [names]: every mesh of the film -> data/mesh_*.npz. x along the lanes (they run to -x, the west), y from lane to lane, z up; a lane is 1 m wide and number n lies round y = n"""
import sys, numpy as np, mats; from kit import *; sys.path.append('../signature')
out = {}
def save(n, m): d = m.done(); np.savez(f'data/mesh_{n}.npz', **d); print(f'{n}: {len(d["i"]):,}', flush=True)
P0 = 24.                                                                          # the yellow room repeats
def room():
    m = Mesh(); H = 2.75; Y0, Y1 = -2.5, 41.5; m.panel((0, Y0, 0), X * P0, Y * (Y1 - Y0), 'lane', step=.30)
    m.panel((0, Y1, H), X * P0, -Y * (Y1 - Y0), 'ceil', step=.40, uv=(0, Y1, P0, Y0))
    for i in range(6):                                                              # lamps: 1.2 x .6 in the grid of the ceiling
        for j in range(13):
            x, y = .6 + i * 4.2 + (j % 2) * 1.8, -1.5 + j * 3.3; x = round(x / .6) * .6 % P0; y = round((y - Y1) / .6) * .6 + Y1
            if x + 1.2 > P0: x = 0.
            dead = (i, j) in ((3, 4), (1, 7), (4, 9)); m.panel((x + .03, y + .57, H - .006), X * 1.14, -Y * .54, 'paneld' if dead else 'panel', step=.30); [m.box((x + a, y + b, H - .012), (x + c, y + d, H + .001), 'grid', drop='z+') for a, b, c, d in ((0, 0, 1.2, .03), (0, .57, 1.2, .6), (0, .03, .03, .57), (1.17, .03, 1.2, .57))]
    def wall(x0, x1, y, th=.28, front=True, back=True, ends=True):                 # a wall along the lanes stands on a seam
        a, b = y - th / 2, y + th / 2
        if front: m.panel((x0, a, 0), X * (x1 - x0), Z * H, 'wall', step=.30); m.box((x0 - .012 * ends, a - .014, 0), (x1 + .012 * ends, a, .11), 'trim', step=.6, drop='z-y+')
        if back: m.panel((x1, b, 0), -X * (x1 - x0), Z * H, 'wall', step=.30); m.box((x0 - .012 * ends, b, 0), (x1 + .012 * ends, b + .014, .11), 'trim', step=.6, drop='z-y-')
        if ends: m.panel((x0, b, 0), -Y * th, Z * H, 'wall', step=.15); m.panel((x1, a, 0), Y * th, Z * H, 'wall', step=.15)
    wall(0, P0, Y0, back=True, front=False, ends=False); wall(0, P0, Y1, front=True, back=False, ends=False)
    for y, S in ((12.5, ((1.2, 7.8), (12.6, 21.0))), (18.5, ((4.2, 14.4), (18.0, 22.2))), (24.5, ((0.6, 4.8), (9.0, 19.8))), (30.5, ((3.0, 12.0), (15.0, 21.6))), (36.5, ((0.6, 9.6), (13.8, 23.4)))): [wall(a, b, y) for a, b in S]
    save('r_room', m)
def ground(): m = Mesh(); m.panel((-1, -1, 0), X * 2, Y * 2, 'lane', step=1.); save('ground', m)
def stone(n=900):
    """half a metre or half a mile: 1 = half its length. At z = 0 it is exactly an ellipse, so that the lanes fit to it"""
    A = np.array([1., .78, .60]); u = np.linspace(0, 2 * np.pi, n + 1); v = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); U, W = np.meshgrid(u, v); D = np.stack([np.cos(W) * np.cos(U), np.cos(W) * np.sin(U), np.sin(W)], -1)
    def lump(D): x, y, z = D[..., 0], D[..., 1], D[..., 2]; k = np.clip(np.abs(z) / .5, 0, 1) ** 1.5 * np.sign(z + 1e-9); return 1 + k * (.045 * np.sin(2.1 * x + 1.3 * y + .6) + .035 * np.cos(3.0 * y - 1.7 * x + 1.) + .02 * np.sin(5.1 * x + 2.) * np.cos(4.3 * y)) - .02 * np.clip(-z, 0, 1)
    sq = lambda D: D * (np.abs(D) ** 2.35).sum(-1, keepdims=True) ** (-1 / 2.35)      # a little fuller than an egg
    f = lambda D: np.where(np.abs(D[..., 2:]) < 0, D, D * (1 + ((np.linalg.norm(sq(D), axis=-1, keepdims=True) - 1) * np.clip(np.abs(D[..., 2:]) * 3, 0, 1)))) * lump(D)[..., None] * A
    P = f(D); m = Mesh(); k = (np.arange(n // 2)[:, None] * (n + 1) + np.arange(n)).ravel(); I = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]); Q = P.reshape(-1, 3); fn = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]]); N = np.zeros_like(Q); [np.add.at(N, I[:, j], fn) for j in range(3)]; N = N.reshape(P.shape); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]; N[0], N[-1] = -Z, Z; ok = np.linalg.norm(fn, axis=1) > 1e-14; m.raw(Q, unit(N.reshape(-1, 3)), np.stack([U, W], -1).reshape(-1, 2), I[ok], 'stone'); save('stone', m)
def cup(m, o=(0, 0, 0), glaze='china', c=(1, 1, 1)):
    o = np.array(o, float); pr = [(.021, 0), (.024, .003), (.024, .006), (.030, .012), (.038, .028), (.0425, .046), (.0440, .058), (.0432, .0592), (.0420, .058), (.0405, .046), (.036, .028), (.026, .012), (0, .009)]; m.lathe(pr, glaze, 48, o + Z * .012, c, hard=60); m.disc(o + Z * (.012 + .048), .0410, 'tea', 40)
    a = np.linspace(-1.25, 1.25, 15); m.tube(np.stack([.0415 + .024 * np.cos(a) * 1.05, 0 * a, .036 + .019 * np.sin(a) + .012 * 0], 1) + o + Z * .006, .0032, glaze, 10, c); m.lathe([(.020, 0), (.030, .001), (.052, .006), (.072, .0135), (.0735, .0145), (.072, .0155), (.050, .0085), (.028, .0040), (0, .0036)], glaze, 56, o, c, hard=60)
def table():
    m = Mesh(); h = .62; m.lathe([(0, h - .030), (.275, h - .030), (.292, h - .024), (.300, h - .012), (.296, h - .002), (.285, h)], 'woodd', 64, hard=30); m.disc((0, 0, h), .285, 'woodd', 64); m.lathe([(.030, .10), (.024, .16), (.034, .22), (.020, .30), (.019, .42), (.030, .52), (.034, .56), (.090, h - .032), (.10, h - .030)], 'woodd', 28)
    for i in range(3): a = i * 2 * np.pi / 3 + .5; d = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, 12)[:, None]; m.tube((1 - t) ** 2 * (Z * .17) + 2 * t * (1 - t) * (d * .14 + Z * .19) + t * t * (d * .25 + Z * .016), np.linspace(.021, .013, 12), 'woodd', 12); m.lathe([(0, 0), (.016, 0), (.019, .008), (.015, .018), (0, .02)], 'woodd', 14, d * .25)
    cup(m, (.05, -.06, h)); save('table', m)
def steam():
    m = Mesh(); m.panel((-.13, 0, 0), X * .26, Z * .46, 'steam', uv=(0, 0, 1, 1)); save('steam', m)
def orb():
    m = Mesh(); m.lathe([(0, -1), (.5, -.866), (.866, -.5), (1, 0), (.866, .5), (.5, .866), (0, 1)], 'orb', 10, hard=90); save('orb', m)
ALL = dict(orb=orb, room=room, ground=ground, stone=stone, table=table, steam=steam)
if __name__ == '__main__':
    try: import build2; ALL.update(build2.ALL)
    except ImportError: pass
    for n in sys.argv[1:] or ALL: ALL[n]()
