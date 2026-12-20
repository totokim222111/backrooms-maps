"""python game/scene.py    light/ (the baked grids turned to glTF axes) and scene.json -> game/out"""
import json, sys, numpy as np
from export import *
import hall as H_
def turn(a):
    """film axes (x, y, z up) -> glTF axes (x, y up, z = -y).  a: (slab, z, y, x, 4)"""
    b = a.transpose(0, 2, 1, 3, 4)[:, ::-1]                                             # now (slab, new z, new y, x); new z runs against y
    return b[[0, 1, 4, 5, 3, 2, 6]]                                                  # +x -x +y(up) -y +z(= -y) -z(= +y) mean
def light():
    V = json.load(open(RT / 'web/pack/vol.json')); out = []
    for k, n in (('0', 'city'), ('1', 'hall'), ('2', 'house')):
        v = V[k]; nx, ny, nz = v['n']; o, s = v['o'], v['s']; a = np.fromfile(RT / f'web/pack/vol{k}.bin', '<f2').reshape(7, nz, ny, nx, 4); b = turn(a); b.astype('<f2').tofile(OUT / f'light/{n}.bin'); M = np.array(v['m']).reshape(4, 4).T                                    # world -> grid's own axes
        W = C4 @ M @ C4.T; out.append(dict(name=n, file=f'light/{n}.bin', size=[nx, nz, ny], origin=[round(q, 4) for q in (o[0], o[2], -(o[1] + (ny - 1) * s))], step=s, world_to_grid=np.round(W.T.ravel(), 5).tolist(), blend=[None, .4, .3][int(k)], offset=[1.6, .34, .16][int(k)]))
    print('light', round(sum(f.stat().st_size for f in (OUT / 'light').iterdir()) / 1e6, 1), 'MB'); return out
g = lambda p: np.round(C3 @ np.asarray(p, float), 3).tolist()
def views(Mh):
    """named places for pictures: ?view=<name>"""
    def at(s, y, h, ds, dy, dh, fov=68, **k): p, q = ring_xyz(s, y, h)[0], ring_xyz(s + ds, y + dy, h + dh)[0]; a = ring_xyz(s, y, h)[1]; u = np.array([-np.sin(a), 0, np.cos(a)]); e = np.array([np.cos(a), 0, np.sin(a)]); return dict(position=g(p), forward=g(e * ds + np.array([0, dy, 0]) + u * dh), up=g(u), fov=fov, **k)
    def hall(p, f, u, fov=74): W = Mh[:3, :3]; return dict(position=g(W @ np.array(p, float) + Mh[:3, 3]), forward=g(W @ np.array(f, float)), up=g(W @ np.array(u, float)), fov=fov)
    return dict(out_of_the_corridor=at(80., -25.6, 1.75, 0, 1, .18), street=at(46, -10.5, 1.7, 1, .12, .42, 76), overhead=at(20, -14.4, 1.7, .5, .5, .9, 78), canal=at(-24, -1.3, 1.9, -1, .62, .10, 74), edge=at(96., -13.4, 1.65, 1, .22, .12, 72), hall=hall((16, 28, 7.6), (0, -1, .28), (0, 0, 1), 80), hall_second=hall((7.6, 16, 28), (.28, 0, -1), (1, 0, 0), 80), stair=hall((15.2, 23.6, 7.6), (-1, -.42, .32), (0, 0, 1), 76), sill=dict(position=g((8, H - 2.6, 41.3)), forward=g((-.25, -.10, -1)), up=g((0, -1, 0)), fov=80), estate=dict(position=g((14, -H + 1.8, -16)), forward=g((-.5, .16, .86)), up=g((0, 1, 0)), fov=76), ceiling_sea=at(2 * SIDE - LIFT['x'] + 20, -14.4, 1.8, 1, .55, .22, 74, time=34.), middle=dict(position=[4, -6, 3], forward=[-.3, .05, -1], up=[0, 1, 0], fov=84, time=20.))
def scene():
    def spawn(k, u, w, yaw, name, look=None, h=.2):
        M = ground(k, u, w, h, yaw); return dict(floor=k, name=name, position=g(M[:3, 3]), up=g(M[:3, 2]), forward=g(look if look is not None else M[:3, 1]))
    s2 = lambda s, y, h=.2: ring_xyz(s, y, h)[0]
    sp = [dict(floor=1, name='The corridor that has been cut open', position=g(s2(80, -36., .4)), up=[0, 1, 0], forward=g((0, 1, 0))), spawn(2, S2 + 40. - SIDE, -8., 60, 'In front of the concourse'), spawn(3, 20., -8., -90, 'The terraces'), spawn(4, 8., 41.3, 180, 'On the sill of the window with the sun in it', h=1.), spawn(5, 14., -16., 30, 'The estate in the sun'), spawn(6, -LIFT['x'] - 4., -17.2, 0, 'The landing on the ceiling')]
    sp[1] = dict(floor=2, name='In front of the concourse', position=g(s2(HALL['s0'] + 16, -14.2)), up=g((-1, 0, 0)), forward=g((0, -1, 0))); Mh = works.hall_world(Part())[1]; W = lambda p: Mh[:3, :3] @ np.asarray(p, float) + Mh[:3, 3]; I = layout.build(); L = []
    for n in ('lamp', 'lamp_old'):
        for r in I[n]: M = r[:12].reshape(3, 4); u = M[:, 2] / np.linalg.norm(M[:, 2]); f = -M[:, 1] / np.linalg.norm(M[:, 1]); L.append([*g(M[:, 3] + (u * 7.3 + f * 1.8 if n == 'lamp' else u * 3.6)), *g(-u), 15 if n == 'lamp' else 9])
    J = dict(title='The Sixth Floor', files=dict(map='sixth_floor.glb', collision='sixth_floor_collision.glb', props=sorted(f.name for f in (OUT / 'props').glob('*.gltf'))), units='metres', up='Y (glTF) on floor 1; every floor has its own, see gravity',
        note='The place is the inside of a cube, origin in its middle. Blender x, y, z -> glTF x, z, -y.',
        size=dict(half_side=H, flat_half=F, edge_radius=R, ring_length=round(RING, 2)), gravity=dict(module='gravity/gravity.js', weightless_radius=GAP, floors={str(k): dict(down=g(-FACE[k][2]), name=n) for k, n in ((1, 'the city'), (2, 'the wall with the concourse'), (3, 'the wall with the terraces'), (4, 'the wall with the window'), (5, 'the estate in the sun'), (6, 'the sea on the ceiling'))},
        hall=dict(comment='inside this cube gravity is not decided by the place: it stays as it was when you came in, and one of three directions holds', to_hall=np.round((C4 @ np.linalg.inv(Mh) @ C4.T).T.ravel(), 5).tolist(), low=[0, 0, -H_.L], high=[H_.L, H_.L, 0], downs=[g(Mh[:3, :3] @ np.array(v, float)) for v in ((0, 0, -1), (-1, 0, 0), (0, -1, 0))])),
        light=dict(volumes=light(), layout='half float RGBA, x fastest, then y, then z, seven slabs one after the other along z: light arriving on a surface that faces +x -x +y -y +z -z, and the mean', sun=dict(towards=np.round(C3 @ SUN, 5).tolist(), irradiance=[11.5, 8.6, 5.3]), window=dict(z=-H, x=[WIN['x0'], WIN['x1']], y=[WIN['z0'], WIN['z1']]), exposure=.6, street_lamps=dict(layout='x y z, direction x y z, reach', list=np.round(L, 2).tolist())),
        views=views(Mh), water=dict(height=WATER, floors=[1, 2, 3, 6], y=dict(canal=[-12, 0])), spawn=sp, hall_views=[dict(position=g(W(p)), up=g(Mh[:3, :3] @ np.array(u, float)), forward=g(Mh[:3, :3] @ np.array(f, float))) for p, u, f in (((16, 27, 6.1), (0, 0, 1), (0, -1, .1)), ((6.1, 16, 27), (1, 0, 0), (.1, 0, -1)), ((27, 6.1, 16), (0, 1, 0), (-1, .1, 0)))],
        lift=dict(node='lift_cab', doors=['lift_door_a1', 'lift_door_a2', 'lift_door_b1', 'lift_door_b2'], from_=g((LIFT['x'], LIFT['y'], -H + .15)), to=g((LIFT['x'], LIFT['y'], H - .15))), tram=dict(node='tram', axis='runs along the ring at y = -8 (z = 8), speed 9 m/s in the film'))
    J['lift']['from'] = J['lift'].pop('from_'); json.dump(J, open(OUT / 'scene.json', 'w'), indent=1); print('scene', round((OUT / 'scene.json').stat().st_size / 1e3), 'kB', len(L), 'lamps')
if __name__ == '__main__': scene()
