"""python game/scene.py    light/ (the baked grids, turned to glTF axes), film path and scene.json -> game/out"""
import json, shutil, sys, numpy as np
from export import *; import dim, mats
g = lambda p: np.round(C3 @ np.asarray(p, float), 4).tolist()
GR = dict(shelf=['bulb', 'kitchen_and_night', 'black_hole', 'lamps_and_windows'], kitchen=['bulb', 'hall_lamps', 'night'], hall=['bulb', 'hall_lamps'])
def light():
    J = json.load(open(W / 'pack.json')); wx, hy, _ = J['air']; A = np.memmap(W / 'air.bin', '<f2', 'r').reshape(-1, hy, wx, 4); out = []
    for v, (name, gs) in zip(J['vol'], GR.items()):
        nx, ny, nz = v['n']; o, s = v['o'], v['s']; a = np.array(A[v['z']:v['z'] + nz * 7 * len(gs), :ny, :nx, :3]).reshape(len(gs), 7, nz, ny, nx, 3); b = a.transpose(0, 1, 3, 2, 4, 5)[:, :, ::-1]; b = b[:, [0, 1, 4, 5, 3, 2, 6]]; b.astype('<f2').tofile(DST / f'light/{name}.bin')          # film axes -> y up: new z runs against y
        out.append(dict(name=name, file=f'light/{name}.bin', size=[nx, nz, ny], origin=[round(float(q), 3) for q in (o[0], o[2], -(o[1] + (ny - 1) * s))], step=s, groups=gs))
    print('light', round(sum(f.stat().st_size for f in (DST / 'light').glob('*.bin')) / 1e6, 1), 'MB'); return out
def film():
    S = json.load(open(RT / 'data/story.json')); (DST / 'film').mkdir(exist_ok=True); shutil.copy(RT / 'data/track.bin', DST / 'film/track.bin'); json.dump(S, open(DST / 'film/track.json', 'w')); return S
def scene():
    J = json.load(open(W / 'pack.json')); E = json.load(open(W / 'ex.json')); film(); eye = lambda x, y: [x, y, float(dim.sag(x, y))]; at = lambda p, f, size, **k: dict(position=g(p), forward=g(f), size=size, **k)
    sp = [at((10, -300, dim.FLOOR), (-.05, 1, -.05), 150, name='The kitchen', map='kitchen'), at(eye(0, 34), (0, 1, .10), 1, name='The shelf', map='shelf'), at(eye(4, 268), (-.04, 1, .04), 1, name='Where the floor starts to lean', map='shelf'), dict(name='Outside, among the others', map='far', size=150), at((200, 46, 60.9), (0, 1, 0), 1, name='The drop on the tap', map='kitchen')]
    D = dict(title='The Cold Shelf', walker='cold-shelf', files=dict(shelf='shelf.glb', kitchen='kitchen.glb', shelf_collision='shelf_collision.glb', kitchen_collision='kitchen_collision.glb'), units='1 unit is 1 metre for somebody who has shrunk to fit on the shelf, and 1/150 metre in the kitchen. Scale everything by 1/150 to use the kitchen at its normal size',
        up='Y', note='Origin: front edge of the glass shelf, in the middle. -Z leads into the refrigerator. Blender x, y, z -> glTF x, z, -y', scale=dict(module='scale/scale.js', kitchen=150, shelf=1), gravity=dict(comment='scale/scale.js: gravityAt', black_hole=g(dim.HOLE), radius=dim.RS),
        sizes=dict(opening=dict(x=[-43, 43], y=[-95, 95], z=8), inside=dict(x=[-43, 43], y=[-95, 95], z=[-400, 0]), kitchen_floor=dim.FLOOR, kitchen_ceiling=dim.CEIL), door=dict(node='door', map='kitchen', origin=g((*dim.HINGE, 0)), axis=[0, 1, 0], open=-1.82, comment='radians about +Y, closed at 0'),
        bulb=dict(position=g(dim.BULB), radius=dim.BULB_R, color=[1, .93, .80], strength=3000, comment='irradiance = color * strength / distance^2. goes out when the door is shut'), lamps=[g(p) for p in J['lamps']], hall_lamps=[g(p) for p in J['hall']],
        hole=dict(position=g(dim.HOLE), radius=dim.RS, reach=44, disc=dict(inner=dim.DISC[0], outer=dim.DISC[1], axis=g(np.array([.10, -.10, 1]) / np.linalg.norm([.10, -.10, 1]))), shader='hole/black_hole.glsl'), tap=g(dim.TAP),
        light=dict(volumes=light(), layout='half float RGB, x fastest, then y, then z. for every light source (groups) seven slabs: light arriving on a surface that faces +x -x +y -y +z -z, and the mean', vertex='_LIGHT0.. are RGBE bytes per vertex, one attribute for each light source in the same order: colour = rgb / 255 * 2^(e - 128)'),
        far=dict(near='far/refrigerator_near.glb', mid='far/refrigerator_mid.glb', far='far/refrigerator_far.glb', strut='far/ice_strut.glb', sites='far/sites.bin', count=E['sites'], bond=E['bond'], crystal='far/crystal_relief.bin', relief=E['relief'], extent=E['ext'], layout='float32 x, y, z and the kind of place 0..3 (kinds 2 and 3 hang upside down)'),
        layers=mats.LAYERS, surfaces=[dict(layer=m['layer'], tile=m['tile'], color=m['col'], rough=m['rough'], metal=m['metal'], bump=m['bump']) for m in J['mats']],
        film=dict(path='film/track.bin', keys='film/track.json'), spawn=sp, views=VIEWS)
    json.dump(D, open(DST / 'scene.json', 'w'), indent=1); print('scene', round((DST / 'scene.json').stat().st_size / 1e3), 'kB')
VIEWS = dict(kitchen=dict(t=14.6), opened=dict(t=17.), street=dict(t=45.4), hole=dict(t=108.), lattice=dict(t=154.4), crystal=dict(t=166.), drop=dict(t=186.), night=dict(t=76.5))
if __name__ == '__main__': scene()
