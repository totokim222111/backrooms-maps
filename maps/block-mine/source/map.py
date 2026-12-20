"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math, numpy as np
WORLD = ((.2, .25, .4), .0006); FILE = 'block_mine'; LM = (2048, 2048); CX = 22; IMAGES = {}; SPEC = {}
def pose(ns):
    """one small texture per kind of block instead of an atlas, so that far tiles can be filtered"""
    import bpy, bl
    for b, l, e in ns['TC']: l.data.color = (1., .66, .36)
    o = next(o for o in bpy.data.objects if o.name == 'world'); me = o.data; names = ns['names']; n = len(names); uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); tile = np.clip(np.floor(uv[:, 0] * n).astype(int), 0, n - 1); uv[:, 0] = uv[:, 0] * n - tile; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
    first = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('loop_start', first); t = tile[first]; me.materials.clear()
    for i, k in enumerate(names):
        im = bpy.data.images.new('tile_' + k, 16, 16, float_buffer=True, is_data=True); a = np.ones((16, 16, 4), 'f4'); a[::-1, :, :3] = (ns['TL'][k] / 255) ** 2.2; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); me.materials.append(bl.pbr('block_' + k, lambda g: dict(col=g.image(im, g.uv(), 'Closest'), rough=.88)))
    me.polygons.foreach_set('material_index', t.astype('i4')); me.update(); ns['TILES'] = {k: ns['TL'][k] / 255 for k in names}
def images(gk, ns, out):
    """16 x 16 pictures, enlarged to 256 so that mip levels and the raised pixels have room"""
    for k, a in ns['TILES'].items():
        big = np.kron(a[::-1], np.ones((16, 16, 1))); gk.save(f'{out}/block_{k}.png', big, False); z = a[::-1] @ np.array([.30, .59, .11]); H = np.kron(z, np.ones((16, 16)))
        for ax in (0, 1): H = (np.roll(H, 1, ax) + H * 2 + np.roll(H, -1, ax)) / 4
        s = .035 * 256 * .42; dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * s; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * s; N = np.stack([-dx, -dy, np.ones_like(H)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); gk.save(f'{out}/block_{k}_normal.png', N * .5 + .5, False); IMAGES['block_' + k] = dict(name='block_' + k, mode='keep', color=f'block_{k}.png', normal=f'block_{k}_normal.png', rough=.88)
def part(n, o, up): return dict(world=('blocks', 'shell'), rails=('rails', 'small'), ties=('ties', 'small'), stk=('torches', 'small'), ember='embers')[n]
def solid(n, o, up): return False
def eyes(gk, ns): return gk.grid([(x + .15, y + .15, x + .85, y + .85) for x, y, z in ns['air'] if z == 0], .7)
def collision(gk, ns):
    """rock around the tunnels, as few boxes as a greedy search finds; posts, beams, bench and chest"""
    air = ns['air']; todo = {(x + a, y + b, z + c) for x, y, z in air for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))} - air; rock = lambda c: c not in air; R = []
    for c in sorted(todo, key=lambda c: (c[2], c[1], c[0])):
        if c not in todo: continue
        lo, hi = list(c), list(c); grow = True
        while grow:
            grow = False
            for ax in range(3):
                for d in (1, -1):
                    a, b = lo[:], hi[:]; a[ax] = b[ax] = (hi if d > 0 else lo)[ax] + d; L = [(x, y, z) for x in range(a[0], b[0] + 1) for y in range(a[1], b[1] + 1) for z in range(a[2], b[2] + 1)]
                    if all(rock(q) for q in L) and any(q in todo for q in L): (hi if d > 0 else lo)[ax] += d; grow = True
        todo -= {(x, y, z) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1)}; R.append((*lo, *[v + 1 for v in hi]))
    p = .125; F = [(x + .5 - p, y, 0, x + .5 + p, y + .25, 2.) for x in (3, 8, 13, 18) for y in (.1, 2.65)] + [(x, 0, 2., x + 1, 3, 3) for x in (3, 8, 13, 18)] + [(x, y + .5 - p, 0, x + .25, y + .5 + p, 2.) for y in range(5, 41, 5) for x in (CX + .1, CX + 2.65)] + [(CX, y, 2., CX + 3, y + 1, 3) for y in range(5, 41, 5)] + [(12., 4.9, 0, 13., 5.9, 1.), (10.07, 5., 0, 10.93, 5.86, .88)]
    return dict(rock=R, timber=F)
def props(ns):
    import bpy, gk
    f = lambda n: next(o for o in bpy.data.objects if gk.base(o.name) == n); t = f('torch'); return dict(torch=([o for o in t.children if o.type == 'MESH'], t.matrix_world.copy()))
def scene(gk, ns, info):
    v = gk.view; h = 1.62
    return dict(title='Block Mine', note='A dug tunnel of one metre blocks with a side room and a long shaft that runs into the dark.', size=dict(block=1., tunnel=[3, 3], length=[CX + 10, 60]), spawn=gk.g3((1., 1.5, 0)), look=gk.yaw((1, 0)), exposure=3.6, far=90, fog=dict(color=[.004, .005, .008], density=.012), probe=gk.g3((11.5, 1.6, 1.7)), probe_box=dict(min=[-7, 0, -3], max=[CX, 3, 0]),
        views=dict(tunnel=v((1., 1.5, h), (12., 1.5, 1.2), 72), side_room=v((10.6, 1.0, h), (12.2, 5.6, .7), 74), turn=v((18.6, .8, h), (CX + 2.2, 4.5, 1.3), 74), shaft=v((CX + 1.5, 4.2, h), (CX + 1.5, 20, 1.3), 70), end=v((CX + 1.2, 33.5, h), (CX + 1.6, 50, 1.2), 70)))
