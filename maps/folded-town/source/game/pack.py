"""pack.py: scene.json (start, places, views, lamps, boxes, materials) and the sounds -> game/out.  python game/pack.py scene | sound"""
import sys, os, json, subprocess, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; ARGS = sys.argv[1:] or ['scene', 'sound']; sys.argv = sys.argv[:1]; sys.path[:0] = [str(HERE), str(ROOT)]; os.chdir(ROOT)
import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
r3 = lambda a, n=3: [round(float(v), n) + 0. for v in np.asarray(a, float).ravel()]
PROPS = ('car_sedan', 'car_wagon', 'car_red', 'hydrant', 'mailbox', 'armchair', 'sofa', 'umbrella')
def scene():
    import story as St; from mats import M as MT, NAMES, TEX; T = OUT / 'textures'; mats = {}; pic = lambda t: next((t + x for x in ('.png', '.jpg') if (T / (t + x)).exists()), None)
    for k in NAMES:
        q = MT[k]
        if k[:2] == 'a_': continue
        c = np.array(q['c'], float); mats[k] = dict(texture=pic(TEX[q['tex']]) if q['tex'] >= 0 else None, normal=(TEX[q['nrm']] + '_normal.jpg') if q['nrm'] >= 0 else None, rough=q['rough'], f0=q['f0'], mirror=int(q['refl'] > .5), metal=int(q['metal']), emission=[round(float(v) * q['gain'], 3) for v in q['emis']], lamp=int(not q['area']), kind={0: 'solid', 1: 'glass', 3: 'cutout'}[q['kind']])
    P = dict(rough=1., f0=.04, metal=0, emission=[0, 0, 0], lamp=1)
    for n in PROPS: mats['prop_' + n] = dict(P, texture=n + '.jpg', normal=n + '_normal.jpg', roughness=n + '_rough.jpg', mirror=int(n.startswith('car')), kind='solid')
    mats['prop_far'] = dict(P, texture=None, normal=None, rough=.45, mirror=1, kind='solid'); mats['prop_shade'] = dict(P, texture=None, normal=None, mirror=0, kind='shade')
    lamps, boxes, parked = {}, {}, {}
    for n in St.PIECES:
        L, C = St.info(n)[:2]; v = np.load(f'data/{n}.npz')['v']; boxes[n] = r3([*v.min(0), *v.max(0)], 2); lamps[n] = [r3([*q[:3], q[7], *q[4:7]]) for q in L]; parked[n] = [dict(what=c[0], x=round(float(c[1][0, 3]), 2), y=round(float(c[1][1, 3]), 2), tint=int(c[3]) if c[0].startswith('car') else 0, matrix=[r3(r) for r in c[1][:3]]) for c in C]
    view = lambda folds, place, at, dir, pitch, **k: dict(folds=folds, place=place, at=at, dir=dir, pitch=pitch, **k)
    cfg = dict(title='The Folded Town', walker='folded-town', files=dict(fold='fold.js', walls='walls.json', far='far.glb', things='things.glb', pieces={n: f'piece_{n}.glb' for n in St.PIECES}, textures='textures/', sound='sound/'), bytes=0, units='metres', up='Y',
      note='The town is a flat sheet, z up: x across the street, y along it. fold.js says where every piece lies for any state of the folds; toGltf() turns its matrices to the y-up space of the GLB files. All numbers in this file are on the sheet.',
      light=dict(code='value ^ 3 * 8', _LIGHT='rgb: windows and rooms, a: street lamps, straight, times 1.66 0.80 0.24', _LIGHT2='rgb: street lamps, second-hand, a: how open the place is, 0 to 1', cold_lamps=[.5, 1.32, 4.], sky_top=[.030, .055, .135], sky_low=[.105, .130, .200], sun=[-.9, .43, 0.]),
      start=dict(place='left', at=[-6.2, 7.], dir=[.12, 1.], pitch=10.), by_itself=[[1, 14.], [2, 27.], [3, 41.], [4, 57.]],
      starts={'1': dict(place='left', at=[-6.2, 7.], dir=[.12, 1.]), '2': dict(place='right', at=[6.3, 30.], dir=[.9, .3]), '3': dict(place='roof', at=[24., 10.], dir=[.5, 1.]), '4': dict(place='leg1', at=[-6.2, 8.], dir=[0., 1.]), '5': dict(place='leg2', at=[0., 14.], dir=[0., 1.]), '6': dict(place='leg3', at=[-.5, 5.], dir=[0., 1.]), '7': dict(place='leg4', at=[0., 4.], dir=[0., 1.])},
      views=dict(street=view(0, 'left', [-6.2, 8.], [.16, 1.], 6.), first=view(.52, 'left', [-6.2, 16.], [.55, 1.], 14.), closed=view(4, 'leg1', [-6.2, 20.], [.10, 1.], 14.), ceiling=view(4, 'over1', [6.3, 22.], [-.25, 1.], 10.), crossing=view(3.55, 'left', [-6.2, 50.], [.10, 1.], 14.), block=view(4, 'leg2', [-.6, 24.], [.18, 1.], 8.), lane=view(4, 'leg3', [-.5, 7.], [.04, 1.], 6.), level0=view(4, 'leg4', [0., 38.], [.12, 1.], -3.)),
      lamps=lamps, boxes=boxes, parked=parked, tints=[list(t) for t in St.TINT],
      people=[dict(place='right', at=[6.3, 36.5, .17], turn=150), dict(place='leg1', at=[-6.6, 74., .17], turn=185), dict(place='over3', at=[3.75, 26., .12], turn=160), dict(place='leg4', at=[-5.4, 30.5, .125], turn=170)],
      red_car=dict(drive=dict(x=-1.75, start=-78., corner=78., speed=9., every=55.), stand=dict(place='leg4', at=[1.5, 14.6, .10], turn=28)), materials=mats)
    p = OUT / 'scene.json'; f = [OUT / 'far.glb', OUT / 'things.glb', *OUT.glob('piece_*.glb'), *T.iterdir()]; cfg['bytes'] = int(sum(q.stat().st_size for q in f)); json.dump(cfg, open(p, 'w', encoding='utf-8'), separators=(',', ':')); print('scene.json', p.stat().st_size >> 10, 'KB', len(mats), 'materials', cfg['bytes'] >> 20, 'MB to load')
def sound():
    S = OUT / 'sound'; S.mkdir(exist_ok=True); R = 48000; mx = json.load(open('audio/parts.json')); g = lambda n, a, b: np.asarray(np.load(f'audio/part_{n}.npy', mmap_mode='r')[int(a * R):int(b * R)], 'f4').copy()
    def save(n, x, peak):
        x = x * peak / max(np.abs(x).max(), 1e-9); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', str(S / f'{n}.mp3')], stdin=subprocess.PIPE); p.communicate(x.astype('<f4').tobytes()); print(n, round(len(x) / R, 1), 's', (S / f'{n}.mp3').stat().st_size >> 10, 'KB')
    def loop(n, a, b, peak, k=2.):
        x = g(n, a, b + k); m = int(k * R); w = np.sqrt(np.linspace(0, 1, m, dtype='f4'))[:, None]; y = x[:-m].copy(); y[:m] = y[:m] * w + x[-m:] * w[::-1]; save(n, y, peak)
    loop('wind', 1., 21., .55); loop('weight', 120., 140., .5); loop('hum', 312., 328., .30)
    f = g('fold', 37.4, 50.5); e = np.ones(len(f)); e[:R] = np.linspace(0, 1, R) ** 2; e[-2 * R:] = np.linspace(1, 0, 2 * R); save('fold', f * e[:, None], .85); f = g('fold', 359.8, 370.8); e = np.ones(len(f)); e[-3 * R:] = np.linspace(1, 0, 3 * R) ** 1.5; save('open', f * e[:, None], .9)
if __name__ == '__main__':
    if 'scene' in ARGS: scene()
    if 'sound' in ARGS: sound()
