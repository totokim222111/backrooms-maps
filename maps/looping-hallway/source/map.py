"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math
FILE = 'looping_hallway'; LM = (2048, 2048); PX, PY, BX, h, H, T = 8.2, 3.6, 4., .68, 2.5, .1
SPEC = dict(wall=dict(name='striped_wallpaper', size=(2.1, 2.5), res=(1720, 2048), wrap=(1, 0)), planks=dict(name='dark_planks', size=(2.6, 1.76), res=(2048, 1386), plane='xy'), paint=dict(name='old_paint', size=(1.5, 1.5)), ceil=dict(name='stained_ceiling', size=(2.6, 2.6), plane='xy'),
    photo=dict(name='old_photograph', mode='bbox', axes=(0, 2), size=(.4, .4), res=(256, 256), at=(-.2, 0., -.2), wrap=(0, 0)))
def pose(ns):                                            # a small cold lamp in every bathroom, which has no other light
    bl = __import__('bl')
    for k in range(3): o = __import__('bpy').data.objects['copy' + ('.%03d' % k if k else '')]; m, e = bl.glow('washlight', (.80, 1., .92), 7.); bl.shade_only(bl.lathe('washlight', [(0, 0), (.07, .012), (.085, .05), (.085, .07)], (BX + .1, h + 1.1, 2.33), m, 24, o)); bl.point('wash', (BX + .1, h + 1.1, 2.22), (7., 5., 2.2)[k], (.80, 1., .92), .07, o)
def state(o):
    while o.parent: o = o.parent
    return int(o.name[5:] or 0)
def part(n, o, up):
    if 'hinge' in up: return ('bathroom_door_%d' if 'bdoor' in up else 'door_%d') % state(o)
    if n in ('walls', 'ceil', 'floor'): return dict(walls='walls', ceil='ceiling', floor='floor')[n], 'shell'
    if n in ('skirt', 'case'): return 'trim'
    if n in ('bathroom', 'basin'): return 'bathroom'
    if n == 'washlight': return 'bathroom_lights'
    if 'pic' in up: return ('photographs', 'shell') if n == 'ph' else ('picture_frames', 'small')
    if 'lamp' in up: return 'bulbs' if n == 'bulb' else ('lamps', 'small')
    return 'clock' if n == 'dig' else ('console', 'small')
def solid(n, o, up): return n in ('walls', 'floor', 'ceil', 'leaf', 'table', 'bathroom')
def weight(n): return .5 if 'ceiling' in n or 'bathroom' in n else 1.
def eyes(gk, ns): return gk.grid([r for k in range(3) for x, y in [(k * PX, k * PY)] for r in ((x + .1, y - .5, x + 7.0, y + .5), (x + 5.95, y + .5, x + 7.05, y + PY + .5), (x + 7., y + PY - .5, x + PX - .15, y + PY + .5), (x + BX - .7, y + h + .25, x + BX + 1.1, y + h + 2.1))], .5)
COPIES = BAKE_COPIES = [(-3 * PX, -3 * PY, 0.), (3 * PX, 3 * PY, 0.)]
def movers(ns):
    import gk; M = {}
    for k in range(3):
        x, y = k * PX, k * PY; M[f'door_{k}'] = dict(kind='turn', open=1.72, seconds=1.3, pivot=(x + PX - T / 2, y + PY + .45, 0), at=gk.g3((x + PX - T / 2, y + PY, 1.1))); M[f'bathroom_door_{k}'] = dict(kind='turn', open=1.75, seconds=1.8, start=(0., .12, .05)[k], pivot=(x + BX - .42, y + h + T * .5, 0), at=gk.g3((x + BX, y + h + T * .5, 1.1)))
    return M
def collision(gk, ns): return dict(basins=[(k * PX + BX + .1, k * PY + h + 1.65, 0, k * PX + BX + .6, k * PY + h + 2.15, .84) for k in range(3)])
def props(ns):
    import bpy, gk
    root = bpy.data.objects['copy']; f = lambda n: [o for o in root.children_recursive if o.type == 'MESH' and (gk.base(o.name) == n or n in [gk.base(q.name) for q in up(o)])]
    def up(o):
        while o: yield o; o = o.parent
    c = root.children_recursive; door = [e for e in c if gk.base(e.name) == 'hinge' and e.parent is root][0]; lamp = [e for e in c if gk.base(e.name) == 'lamp'][0]; pic = [e for e in c if gk.base(e.name) == 'pic'][0]; ms = lambda e: [o for o in e.children_recursive if o.type == 'MESH']
    return dict(console_with_radio=(ms(next(e for e in c if gk.base(e.name) == 'console')), (7.18, 0, 0)), panel_door=(ms(door), tuple(door.matrix_world.translation)), hanging_lamp=(ms(lamp), tuple(lamp.matrix_world.translation)), framed_photograph=(ms(pic), tuple(pic.matrix_world.translation)), wash_basin=(f('basin'), (BX + .35, h + 1.9, 0)))
def scene(gk, ns, info):
    v = gk.view
    return dict(title='Looping Hallway', note='One hallway three times: as it was, as it is, and under red lamps. Then it starts again.', size=dict(period=[3 * PX, 3 * PY], pass_=[PX, PY], width=2 * h, height=H),
        loop=[dict(axis=[1, 0, 0], min=-.5, max=3 * PX + .5, shift=gk.g3((3 * PX, 3 * PY, 0)))], spawn=gk.g3((.9, 0, 0)), look=gk.yaw((1, 0)), exposure=2.0, far=60, fog=dict(color=[.012, .010, .008], density=.004), probe=gk.g3((6.5, .4, 1.5)), probe_box=dict(min=[0, 0, -PY - h], max=[7.18, H, h]),
        views=dict(corridor=v((.7, 0, 1.6), (7., 0, 1.3), 74), corner=v((4.9, -.1, 1.6), (7.2, .2, 1.05), 74), second_leg=v((6.5, .1, 1.6), (6.5, 3.6, 1.3), 74), red=v((2 * PX + .7, 2 * PY, 1.6), (2 * PX + 7., 2 * PY, 1.3), 74), bathroom=dict(v((2 * PX + BX - .1, 2 * PY - .45, 1.6), (2 * PX + BX + .25, 2 * PY + 2.6, 1.0), 74), open=['bathroom_door_2'])))
