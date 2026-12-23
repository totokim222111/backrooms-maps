"""pack.py: collision, scene.json, the two pictures for the television (what the tape shows, what the dark glass gives back) -> game/out"""
import sys, os, json, subprocess, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT); import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from glb import Glb; import story as St, scene; from mats import M as MT, NAMES, TEX; from export import C3, tints; SP = St.SP; f = lambda p: [round(float(v), 4) for v in np.asarray(p, float) @ C3.T]
def merge(W):
    """filled cells -> few rectangles"""
    W = W.copy(); O = []
    for j in range(W.shape[1]):
        i = 0
        while i < W.shape[0]:
            if not W[i, j]: i += 1; continue
            a = i
            while i < W.shape[0] and W[i, j]: i += 1
            b = j + 1
            while b < W.shape[1] and W[a:i, b].all(): b += 1
            W[a:i, j:b] = False; O.append((a, j, i, b))
    return O
def collision():
    s = open('place.py', encoding='utf-8').read(); G = {'__name__': 'x'}; exec(compile(s[:s.index('# ---- walls: runs')], 'place.py', 'exec'), G); W, X0, Y0, C = G['W'], G['X0'], G['Y0'], G['CELL']; B = [((X0 + a * C, Y0 + b * C, 0), (X0 + c * C, Y0 + d * C, 2.7)) for a, b, c, d in merge(W)]; n0 = len(B)
    d = dict(np.load('data/static.npz')); nm = np.array(NAMES)[d['m']]; t = d['v'][d['i']]; c = t.mean(1); k = (np.abs(c[:, 0]) < 2.98) & (c[:, 1] > .02) & (c[:, 1] < 5.48) & (c[:, 2] < 1.25) & ~np.isin(nm, ['wall', 'ceil', 'trim', 'carpet', 'cord', 'needle', 'rug', 'rugedge', 'prints']); q = .08; nx, ny = 75, 69; H = np.zeros((nx, ny)); LO = np.full((nx, ny), 9.)
    for r in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.33, .33, .34), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)):
        p = np.tensordot(np.array(r), t[k], (0, 1)); i = np.clip(((p[:, 0] + 3) / q).astype(int), 0, nx - 1), np.clip((p[:, 1] / q).astype(int), 0, ny - 1); np.maximum.at(H, i, p[:, 2]); np.minimum.at(LO, i, p[:, 2])
    T = SP['tree']; X, Y = np.meshgrid(-3 + (np.arange(nx) + .5) * q, (np.arange(ny) + .5) * q, indexing='ij'); H[np.hypot(X - T[0], Y - T[1]) < .72] = 1.7; H[(LO > .9) | (H < .12)] = 0; H[(np.abs(X) < .8) & (Y > 4.86)] = 2.2; h = np.ceil(H / .15) * .15
    for v in np.unique(h[h > 0]): B += [((-3 + a * q, b * q, 0), (-3 + c * q, e * q, float(v))) for a, b, c, e in merge(h == v)]
    B += [((-24, -40, -.3), (24, 16, 0)), ((-24, -40, 2.7), (24, 16, 3.))]; V, I = [], []
    for lo, hi in B:
        o = len(V) * 1; p = np.array([[(lo, hi)[i >> a & 1][a] for a in range(3)] for i in range(8)]); V += list(p @ C3.T); I += [[o + e for e in t] for t in ((0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5))]
    g = Glb('Merry Christmas, Level 0'); g.J.pop('samplers', None); V = np.array(V, 'f4'); I = np.array(I); g.node(True, name='collision-colonly', mesh=g.mesh('collision', [dict(attributes=dict(POSITION=g.acc(V, 'VEC3', mm=True)), indices=g.index(I, len(V)))])); g.save(OUT / 'merry_christmas_collision.glb'); print(n0, 'walls', len(B) - n0 - 2, 'boxes for the furniture', len(I), 'triangles')
def film(name, src, fps, wav=None, crf=23):
    a = np.load(src, mmap_mode='r'); N, h, w = a.shape[:3]; c = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-'] + (['-i', wav, '-c:a', 'aac', '-b:a', '128k', '-shortest'] if wav else []) + ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', '48', '-threads', '4', '-movflags', '+faststart', str(OUT / name)]; p = subprocess.Popen(c, stdin=subprocess.PIPE); [p.stdin.write(np.asarray(a[i])[::-1].tobytes()) for i in range(N)]; p.stdin.close(); p.wait(); print(name, N, 'pictures', (OUT / name).stat().st_size >> 10, 'KB')
def table():
    mats = {}
    for k in NAMES:
        q = MT[k]
        if k[:2] == 'a_': continue
        t = TEX[q['tex']] if q['tex'] >= 0 else None; mats[k] = dict(texture=(t + ('.png' if t in ('flake', 'prints') else '.jpg')) if t else None, normal=(TEX[q['nrm']] + '_normal.jpg') if q['nrm'] >= 0 else None, rough=q['rough'], f0=q['f0'], mirror=int(q['refl'] > .5), metal=int(q['metal']), emission=[round(float(v) * q['gain'], 3) for v in q['emis']], kind={0: 'solid', 1: 'glass', 3: 'cutout'}[q['kind']])
    TV = SP['tv']; M = np.array(TV['M']); cam = lambda t: (lambda p, x, y, z: dict(at=f(p), look=f(z), up=f(y), fov=round(St.fov(t), 1), film_second=t))(*St.cam(t)); s0 = np.array([-.3, -30.5, 0.])
    cfg = dict(title='Merry Christmas, Level 0', walker='merry-christmas-level-0', files=dict(map=['hall.glb', 'room.glb', 'tree.glb'], things='things.glb', collision='merry_christmas_collision.glb', textures='textures/', sound='sound/', tape='tape.mp4', reflection='reflection.mp4'), units='metres', up='Y', note='Blender x, y, z -> glTF x, z, -y. The open side of the living room is z = 0, the fire is at z = -5.5, the hall lies on the +z side.',
     light=dict(code='value ^ 3 * 16', _LIGHT='rgb: string of lights, tree, window, candles and floor lamp; a: television', _LIGHT2='x: fire, y: tubes farther than 22 m, z: tubes from 12 to 22 m, w: the other tubes', colours=tints()), start=dict(at=f(s0 + (0, 0, .02)), look=f((.02, 1, 0))), string_of_lights=[f(p) for p in SP['cord']],
     seat=dict(eye=f(St.SIT), look=f(np.array([0, 5., .72]) - St.SIT), step_out=f((-.37, 3.0, .02))), television=dict(centre=f(TV['c']), normal=f(TV['n']), width=TV['w'], height=TV['h'], view=dict(at=f(St.Q), look=f(np.array(TV['c']) - St.Q))), reach=dict(box=f(St.BOX), recorder=f(SP['vcr']), clock=f(SP['clock']), fire=f(SP['fire']), tree=f(SP['tree']), cups=[f(c) for c in SP['cups']]), way_he_went=[f(M_[:3, 3]) for _, M_, *_ in scene.PRINTS],
     views=dict(hall=cam(1.), lights=cam(20.), room=cam(46.), tree=cam(62.), table=cam(78.), seat=cam(112.), box=cam(209.), away=cam(317.5)), materials=mats)
    json.dump(cfg, open(OUT / 'scene.json', 'w', encoding='utf-8'), indent=1); print('scene.json', len(mats), 'materials')
if __name__ == '__main__':
    a = sys.argv[1:] or ['collision', 'table', 'film']
    if 'collision' in a: collision()
    if 'table' in a: table()
    if 'film' in a: film('tape.mp4', 'data/tape2.npy', 24, 'game/work/tape.wav', 31); film('reflection.mp4', 'data/mirror2.npy', 24, None, 20)
