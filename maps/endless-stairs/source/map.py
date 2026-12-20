"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math
WORLD = ((.35, .42, .6), .012); FILE = 'endless_stairs'; LM = (2048, 2048); RUN, RISE, NS, W, HT = .32, .16, 14, 1.75, 4.3; PX, PZ = RUN * NS, RISE * NS
SPEC = dict(stone=dict(name='coursed_stone', size=(3.72, 3.), res=(2048, 1652), at=(3.72, 0., 0.)), step=dict(name='worn_step', size=(2., 2.), plane='xy'), rug=dict(name='red_rug', mode='rug', size=(1.64, 1.64), plane='xy', at=(0., -.82, 0.), wrap=(1, 0)), wood=dict(name='dark_wood', size=(1.6, 1.6)),
    liquid0=dict(name='picture', mode='localplane', size=(1.04, 1.32), res=(512, 650), at=(-.52, 0., -.66), wrap=(0, 0)), liquid1=dict(same='liquid0'))
DOORS = dict(top_door=1.28, bottom_door=1.28 + PX); GROUPS = {k: (x, 0., x / RUN * RISE) for k, x in DOORS.items()}; LATE = NOCOPY = tuple(DOORS); ORIENT = ('pictures',); z = lambda x: x / RUN * RISE
def pose(ns):
    for e, k in ((ns['TOP'], 'top_door'), (ns['BOT'], 'bottom_door')): e.location = GROUPS[k]
def part(n, o, up):
    for k in ('top', 'bottom'):
        if k in up: return k + '_door'
    if n == 'paint': return 'pictures', 'shell'
    return dict(steps='steps', rug='rug', rib='ribs', roof='roof', wall='walls', string='trim', rail='trim', flame='flames', frame=('frames', 'small')).get(n, 'torches')
def solid(n, o, up): return n in ('leafb', 'wallabove')
def weight(n): return .5 if 'roof' in n else 1.
def eyes(gk, ns): return gk.grid([(x, -1.3, x + .64, 1.3, z(x + .32)) for x in (i * .64 for i in range(14))], .64)
COPIES = [(k * 2 * PX, 0., k * 2 * PZ) for k in (-2, -1, 1, 2)]; BAKE_COPIES = COPIES[1:3]
def slab(gk, y0, y1, h0, h1):
    import bpy
    x0, x1 = 0., 2 * PX; v = [(x, y, z(x) + h) for x in (x0, x1) for y in (y0, y1) for h in (h0, h1)]; me = bpy.data.meshes.new('slab'); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]); return me
def collision(gk, ns): return dict(steps=slab(gk, -2.1, 2.1, -.6, -.06), roof=slab(gk, -2.1, 2.1, HT, HT + .4), wall_left=slab(gk, W - .06, W + .4, -1., HT + .4), wall_right=slab(gk, -W - .4, -W + .06, -1., HT + .4), ribs=[(k * PX - .16, s * W, k * PZ - .5, k * PX + .16, s * (W - .2), k * PZ + HT) for k in (0, 1) for s in (-1, 1)])
def props(ns):
    import bpy, gk
    f = lambda n, i=0: [o for o in bpy.data.objects if gk.base(o.name) == n][i]; t = (PX * .5, -W, PZ * .5 + 1.9); p = f('paint').matrix_world.translation
    return dict(torch=([f('arm'), f('cup'), f('flame')], t), framed_picture=([f('paint')] + [f('frame', i) for i in range(4)], tuple(p)))
def scene(gk, ns, info):
    v = gk.view; h = 1.6
    return dict(title='Endless Stairs', note='Two flights, then the same again, up and down without end. The doors at the top and the bottom keep their distance whenever nobody looks.', size=dict(period=[2 * PX, 2 * PZ], width=2 * W, height=HT, step=[RUN, RISE]),
        loop=[dict(axis=[1, 0, 0], min=-.3, max=2 * PX + .3, shift=gk.g3((2 * PX, 0, 2 * PZ)))], follow=[dict(node=k, base=gk.g3(GROUPS[k]), period=gk.g3((PX, 0, PZ)), ahead=a, keep=9.) for k, a in (('top_door', 3), ('bottom_door', -3))],
        spawn=gk.g3((.8, 0, z(.8))), look=gk.yaw((1, 0)), exposure=2.0, far=80, fog=dict(color=[.010, .009, .008], density=.006), probe=gk.g3((3.2, 0, z(3.2) + 1.9)), probe_box=dict(min=[0, 0, -W], max=[2 * PX, z(2 * PX) + HT, W]),
        views=dict(up=v((.8, 0, z(.8) + h), (6., 0, z(6.) + 2.6), 72), down=v((7.6, 0, z(7.6) + h), (1., 0, z(1.) + 1.2), 72), picture=v((2.2, .9, z(2.2) + h), (3.45, -1.7, z(3.4) + 2.15), 66), torch=v((1.3, -.5, z(1.3) + h), (2.4, 1.6, z(2.24) + 2.1), 60)))
