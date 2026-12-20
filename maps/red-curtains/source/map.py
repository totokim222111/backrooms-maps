"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math
FILE = 'red_curtains'; LM = (2048, 2048); PX, PY, H = 14., 1.8, 3.5
SPEC = dict(cloth=dict(name='red_cloth', size=(2.8, 3.5), res=(2048, 2048), wrap=(1, 0), at=(3., 0., 0.)), floor=dict(name='zigzag_floor', size=(3.5, 3.6), res=(2048, 2048), plane='xy'))
def part(n, o, up):
    if n == 'curtain': return 'curtains', 'small'
    if n == 'top': return 'ceiling', 'shell'
    if n == 'floor': return 'floor'
    return 'furniture' if n in ('seat', 'back', 'arms', 'feet', 'lamp', 'table') else 'shades'
def solid(n, o, up): return n in ('floor', 'top', 'seat', 'back', 'arms')
def weight(n): return .15 if 'ceiling' in n else 1.
def eyes(gk, ns): return gk.grid([(k * PX + .3, k * PY - .7, k * PX + 6.9, k * PY + .7) for k in (0, 1)] + [(k * PX + 7.2, k * PY - 2.8, k * PX + 13.8, k * PY + 4.2) for k in (0, 1)], .7)
COPIES = BAKE_COPIES = [(-28., -3.6, 0.), (28., 3.6, 0.)]
def collision(gk, ns):
    w = list(ns['solid']); f = []
    for k in (0, 1):
        x, y = k * PX, k * PY; w += [(x + 7, y - 3.1, 0, x + 14, y - 3., H), (x + 7, y + 4.4, 0, x + 14, y + 4.5, H)]; f += [(x + 12.0, y - 2.1, 0, x + 12.4, y - 1.7, 1.7), (x + 10.11, y - 1.89, 0, x + 10.59, y - 1.41, .55)]
    return dict(curtains=w, lamps_and_tables=f)
def objs(ns, *names):
    import bpy, gk
    seen = {}; [seen.setdefault(gk.base(o.name), o) for o in bpy.data.objects]; return [seen[n] for n in names]
def props(ns):
    from mathutils import Matrix
    c = Matrix.Translation((10.3, -.75, 0)) @ Matrix.Rotation(math.radians(20), 4, 'Z')
    return dict(armchair=(objs(ns, 'seat', 'back', 'arms', 'feet'), c), floor_lamp=(objs(ns, 'lamp', 'shade'), (12.2, -1.9, 0)), side_table=(objs(ns, 'table'), (10.35, -1.65, 0)))
def scene(gk, ns, info):
    v = gk.view
    return dict(title='Red Curtains', note='Two corridors and two rooms, then the same again. Leaving at one end brings you in at the other.', size=dict(period=[28.0, 3.6], corridor=[1.9, 7.0], room=[7.0, 7.4], height=H),
        loop=[dict(axis=[1, 0, 0], min=-.5, max=28.5, shift=gk.g3((28., 3.6, 0)))], spawn=gk.g3((1.2, 0, 0)), look=gk.yaw((1, 0)), exposure=2.4, far=90, mirror_objects=['floor_shell', 'floor_shell_c1', 'floor_shell_c2'], fog=dict(color=[.012, .002, .002], density=.004),
        probe=gk.g3((10.5, .7, 1.7)), probe_box=dict(min=[7, 0, -4.4], max=[14, 3.5, 3.0]),
        views=dict(corridor=v((.8, 0, 1.58), (9, .1, 1.35), 70), room=v((7.4, -.1, 1.58), (12.4, -.6, 1.15), 72), lamp=v((9.2, 2.6, 1.58), (11.8, -1.8, 1.0), 66), second=v((21.4, 1.9, 1.58), (25.2, .7, 1.0), 72), curtain=v((3.2, .25, 1.5), (4.6, -.95, 1.4), 60)))
