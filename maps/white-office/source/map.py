"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math, shutil, numpy as np
FILE = 'white_office'; LM = (4096, 4096); H, RH = 2.42, 2.75
C1 = [(-7, 0), (9, 0), (9, 6), (17, 6), (17, -3), (26, -3)]; W1 = [.80] * 6; C2 = [(38, -6), (45, -6), (45, 3), (54, 3), (54, -4), (62, -4)]; W2 = [.80, .78, .70, .58, .47, .45]; R1 = (26., -9., 38., 3.); R2 = (62., -10., 74., 2.)
SPEC = dict(wall=dict(name='scuffed_wall', size=(4., 2.75), res=(2048, 1408), wrap=(1, 0)), vinyl=dict(name='grey_vinyl', size=(2.4, 2.4), res=(2048, 2048), plane='xy'), green=dict(name='green_carpet', size=(2., 2.), res=(2048, 2048), plane='xy'))
IMAGES = {k: dict(name=n, glow=f, power=1.6, mode='keep', rough=.12, base=(.01, .012, .015, 1)) for k, n, f in (('screena', 'screen_numbers', 'screen_numbers_00.png'), ('screenb', 'screen_camera', 'screen_camera.png'))}
def images(gk, ns, out):
    D = os.path.dirname(os.path.abspath(__file__)) + '/screens/'; [shutil.copyfile(D + f'num{i:02d}.png', f'{out}/screen_numbers_{i:02d}.png') for i in range(12)]; shutil.copyfile(D + 'live0.png', out + '/screen_camera.png')
def pose(ns): ns['hingeb'].rotation_euler = (0, 0, 0); ns['ha'].rotation_euler = (0, 0, 0)
ORIENT = ('corridor_walls', 'corridor_floor', 'corridor_ceiling', 'corridor_skirting')
def part(n, o, up):
    if 'extra' in up: return None
    if 'hinge' in up: return 'door_a' if o.matrix_world.translation.x < 50 else 'door_b'
    if n in ('led', 'bank'): return 'lamps'
    if n == 'scr': return 'screens', 'small'
    if n in ('cs', 'cb', 'cbar', 'post', 'leg', 'cast'): return 'chairs', 'small'
    if 'term' in up: return 'terminals', 'small'
    k = dict(hallwall='corridor_walls', hallskirt='corridor_skirting', hallfloor='corridor_floor', hallceil='corridor_ceiling', room='office_walls', rskirt='office_skirting', rfloor='office_floor', rceil='office_ceiling', grid='office_ceiling', desk='desks', div='desks', cap='lift', lift='lift', fd='doors', shut='doors').get(n)
    return (k, 'shell') if k else (dict(ped='desks', fdg='doors', fdp='doors', ledrim='corridor_ceiling')[n], 'small')
def solid(n, o, up): return n in ('room', 'leaf', 'shut', 'cap', 'desk', 'div')
def weight(n): return .6 if 'ceiling' in n else 1.
def along(C, W, step=.45):
    R = []
    for (a, wa), (b, wb) in zip(zip(C, W), zip(C[1:], W[1:])):
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; n = np.array([-d[1], d[0]])
        for t in np.arange(step / 2, L, step): w = (wa + (wb - wa) * t / L) * .6; R += [(*(a + d * t + n * s * w), z) for s in (-1, 1) for z in (.4, 1.6, 2.1)]
    return R
def eyes(gk, ns): return along(C1, W1) + along(C2, W2) + gk.grid([(R[0] + .3, R[1] + .3, R[2] - .3, R[3] - .3) for R in (R1, R2)], 1.1, (.4, 1.6, 2.3))
def movers(ns):
    import gk
    return {k: dict(kind='turn', open=1.66, seconds=1.4, start=s, pivot=(R[0], R[1] + 6.45, 0), at=gk.g3((R[0], R[1] + 6, 1.1))) for k, R, s in (('door_a', R1, 1.), ('door_b', R2, 0.))}
def collision(gk, ns):
    """every stretch of corridor wall becomes a thin slab behind the wall you see"""
    import bpy
    v, f = [], []; mid = {}
    for a, b in ns['SEGS']:
        a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]); m = (a + b) / 2; C = np.array(C1 if m[0] < 30 else C2, float); near = min((np.hypot(*(np.clip(((m - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1) * (q - p) + p - m)), tuple(np.clip(((m - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1) * (q - p) + p)) for p, q in zip(C, C[1:]))[1]
        if (m - np.array(near)) @ n < 0: n = -n
        a, b = a - d * .1, b + d * .1; i = len(v); P = [a, b, b + n * .2, a + n * .2]; P = P if np.cross(P[1] - P[0], P[2] - P[1]) > 0 else P[::-1]; v += [(*p, z) for z in (0., H) for p in P]; f += [tuple(i + k for k in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new('halls'); me.from_pydata(v, [], f); top = []
    for C in (C1, C2): top += [(min(a[0], b[0]) - .8, min(a[1], b[1]) - .8, H, max(a[0], b[0]) + .8, max(a[1], b[1]) + .8, H + .1) for a, b in zip(C, C[1:])]
    def cut(b):                                               # corridor ceilings stop at the offices
        x0, y0, z0, x1, y1, z1 = b
        for R in (R1, R2):
            if x1 > R[0] and x0 < R[0] and y1 > R[1] and y0 < R[3]: x1 = R[0] - .12
            if x0 < R[2] and x1 > R[2] and y1 > R[1] and y0 < R[3]: x0 = R[2] + .12
        return x0, y0, z0, x1, y1, z1
    ch = [(o.matrix_world.translation.x, o.matrix_world.translation.y) for o in gk.sc.objects if o.type == 'EMPTY' and gk.base(o.name) == 'chair']
    return dict(corridor_walls=me, floor=[(-7.2, -10.2, -.1, 74.2, 7.2, 0)], ceilings=[cut(b) for b in top] + [(R[0], R[1], RH, R[2], R[3], RH + .1) for R in (R1, R2)], chairs=[(x - .24, y - .24, 0, x + .24, y + .24, .9) for x, y in ch])
def props(ns):
    import bpy, gk
    f = lambda n: next(o for o in bpy.data.objects if gk.base(o.name) == n); ms = lambda e: [o for o in e.children_recursive if o.type == 'MESH']; t, c = f('term'), f('chair'); return dict(terminal=(ms(t), t.matrix_world.copy()), office_chair=(ms(c), c.matrix_world.copy()))
def scene(gk, ns, info):
    v = gk.view; h = 1.58
    return dict(title='White Office', note='A lift, a white corridor, an office; then a corridor that closes in and the same office again.', size=dict(corridor_height=H, office=[12, 12], office_height=RH, corridor_width=[1.6, .9]), flipbook=[dict(material='screen_numbers', files=[f'textures/screen_numbers_{i:02d}.png' for i in range(12)], fps=4.8)],
        spawn=gk.g3((-5.6, 0, 0)), look=gk.yaw((1, 0)), exposure=1., far=90, fog=dict(color=[.6, .62, .6], density=.0006), probe=gk.g3((32, -3, 1.6)), probe_box=dict(min=[26, 0, -3], max=[38, RH, 9]),
        views=dict(corridor=v((-4.5, 0, h), (9, 0, 1.3), 74), corner=v((9, 1.4, h), (10.4, 6.8, 1.3), 74), office=v((27.2, -7.8, h), (34, -1.5, 1.0), 78), desk=v((30.6, -4.6, 1.5), (32.4, -2.2, .95), 66), narrow=v((54, 1.4, h), (54.1, -4, 1.2), 74), second_office=v((73, 1., h), (66, -5.5, .9), 78)))
