"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math, numpy as np
FILE = 'hotel_corridors'; LM = (4096, 4096); HW, H, LX, LY, D2 = 1.1, 2.7, 14., 7., 9.2; R_ = .36
SPEC = dict(carpet=dict(name='hotel_carpet', size=(6 * R_, 4 * R_ * math.sqrt(3)), res=(1774, 2048), plane='xy'), paper=dict(name='flower_wallpaper', size=(2.04, 2.7), res=(1548, 2048), wrap=(1, 0)), doorwood=dict(name='door_wood', size=(1.5, 2.1), res=(1024, 1434)), trim=dict(name='trim_wood', size=(1.5, 1.5)), trimlong=dict(name='trim_wood_long', size=(3., .75), res=(2048, 512), wrap=(1, 1)), parquet=dict(name='parquet', size=(2.56, 2.56), res=(2048, 2048), plane='xy'), plaster=dict(name='plaster_ceiling', size=(3., 3.), plane='xy'),
    liftred=dict(name='red_lacquer', size=(1.5, 1.5), res=(512, 512)), roomgreen=dict(name='green_tiles', size=(1.5, 1.5), res=(512, 512)))
APART = dict(hall_e=(60., 0., 0.))
def pose(ns):
    for k, L in ns['OBJ'].items():
        for o in L: o['hall'] = 'hall_' + k.lower(); o['part'] = o['hall']
    ns['K2'][0]['mover'] = 'room_door'; ns['LD'][0]['mover'] = 'lift_door_left'; ns['LD'][1]['mover'] = 'lift_door_right'
def part(n, o, up):
    q = o
    while q:
        if q.get('mover'): return q['mover'], 'shell' if n in ('leaf', 'liftdoor') else 'small'
        q = q.parent
    if 'trike' in up: return 'tricycle', 'small'
    if 'lift' in up: return 'hall_x' if n != 'callb' else ('hall_x', 'lamp')
    h = o.get('hall')
    if n in ('room', 'tub', 'rail'): return 'green_room', 'shell' if n == 'room' else 'small'
    if n in ('bowl', 'scshade'): return h
    return h, 'shell' if n[:4] in ('wall', 'trim', 'floo', 'ceil') or n in ('wood', 'leaf') else 'small'
def solid(n, o, up): return n[:4] == 'wall' or n in ('room', 'leaf', 'liftdoor', 'tub')
def weight(n): return .7 if 'hall_e' in n else 1.
def eyes(gk, ns): return gk.grid([(-11.7, -.8, 26.9, .8), (25.2, .8, 26.8, 18.8), (5.1, 17.2, 25.2, 18.8), (3.2, .8, 4.8, 18.8), (13.2, .8, 14.8, 6.9), (73.2, 7.4, 74.8, 47.7), (5.5, D2 - 1.4, 7.2, D2 + 1.4)], .8)
def movers(ns):
    import gk; a = gk.g3((LX, LY + .1, 1.1))
    return dict(room_door=dict(kind='turn', open=1.75, seconds=1.8, pivot=(5.1, D2 + .44, 0), at=gk.g3((5.1, D2, 1.1))), lift_door_left=dict(kind='slide', open=gk.g3((-.79, 0, 0)), seconds=3., pivot=(LX, LY + .1, 0), at=a) | {'with': ['lift_door_right']}, lift_door_right=dict(kind='slide', open=gk.g3((.79, 0, 0)), seconds=3., pivot=(LX, LY + .1, 0), at=a) | {'with': ['lift_door_left']})
def collision(gk, ns):
    f = [(-12.2, -1.3, -.1, 27.3, 19.3, 0)]; rad = [(11.45, HW - .14, 0, 12.35, HW, .72), (26.96, 16.75, 0, 27.1, 17.65, .72), (5.75, 16.9, 0, 6.65, 17.04, .72)]
    return dict(floor=f, ceiling=[(-12.2, -1.3, H, 27.3, 19.3, H + .1)], hall_e=[(12.8, 7.2, -.1, 15.2, 48, 0.), (12.8, 7.2, H, 15.2, 48, H + .1)], radiators=rad, tricycle=[(26.62 - .28, 13.5 - .4, 0, 26.62 + .28, 13.5 + .42, .6)])
def props(ns):
    import bpy, gk
    f = lambda n: next(o for o in bpy.data.objects if gk.base(o.name) == n); ms = lambda e: [o for o in e.children_recursive if o.type in ('MESH', 'FONT')]; t, s, d, r = f('trike'), f('sconce'), f('door'), f('rad'); return dict(tricycle=(ms(t), t.matrix_world.copy()), wall_lamp=(ms(s), s.matrix_world.copy()), hotel_door=(ms(d), d.matrix_world.copy()), radiator=(ms(r), r.matrix_world.copy()))
def scene(gk, ns, info):
    v = gk.view; h = 1.58; b = lambda x0, y0, x1, y1: dict(min=[x0, -1, -y1], max=[x1, 3, -y0])
    return dict(title='Hotel Corridors', note='Four halls around a square, a short hall to a lift, and behind the lift doors another corridor that runs through the place where a hall already is. It is shown and solid only while it can be reached.', size=dict(hall_width=2 * HW, height=H, square=[24.2, 20.2], behind_the_lift=40.8),
        zones=[dict(enter=[b(5.55, -1.2, 24.5, 7.15), b(12.9, 7.2, 15.1, 10)], leave=[b(24.6, -1.2, 27.2, 19.2), b(2.8, -1.2, 5.45, 19.2)], inside=['hall_e'], outside=['hall_c'], start=False)], spawn=gk.g3((1.5, 0, 0)), look=gk.yaw((1, 0)), exposure=1.9, far=80, fog=dict(color=[.02, .014, .008], density=.004), probe=gk.g3((9.5, 0, 1.6)), probe_box=dict(min=[-12, 0, -HW], max=[27.1, H, HW]),
        views=dict(hall=v((1.2, 0, h), (14., 0, 1.2), 72), crossing=v((11.4, -.5, h), (14.6, 4.4, 1.2), 74), side_hall=v((26, 8.6, h), (26.3, 18, 1.0), 72), far_hall=v((21.4, 18, h), (9, 18, 1.1), 72), room=dict(v((3.6, D2 - 1.0, h), (5.9, D2 + .5, 1.1), 74), open=['room_door']), lift=dict(v((LX, 3.4, h), (LX, 12, 1.25), 66), open=['lift_door_left', 'lift_door_right']), behind=dict(v((LX, 9.4, h), (LX, 30, 1.3), 70), open=['lift_door_left', 'lift_door_right'])))
