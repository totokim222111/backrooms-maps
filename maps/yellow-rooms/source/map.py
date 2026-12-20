"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math, numpy as np
FILE = 'yellow_rooms'; LM = (4096, 4096); C, H = 3.6, 2.65; CHAIR = (22.68, 24.192)
SPEC = dict(wall=dict(name='yellow_wallpaper', size=(3.8, 2.65), res=(2048, 1428), wrap=(1, 0)), carpet=dict(name='damp_carpet', size=(3., 3.), res=(2048, 2048), plane='xy'), ceil=dict(name='ceiling_tiles', size=(2.4, 2.4), res=(2048, 2048), plane='xy'))
IMAGES = dict(on=dict(name='lamp_panel', glow='lamp_panel_glow.jpg', power=7.8, mode='bbox', axes=(0, 1), rough=.4))
def images(gk, ns, out):
    x = (np.arange(256) + .5) / 256; t = np.clip((np.sin(6 * np.pi * x) + 1) / 2, 0, 1); t = t * t * (3 - 2 * t); gk.save(out + '/lamp_panel_glow.jpg', np.tile(((.62 + .5 * t) / 1.12)[None, :, None] * np.array([1., .93, .70]), (64, 1, 1)), True)
def pose(ns): ns['ch'].location = (*CHAIR, 0); ns['ch'].rotation_euler = (0, 0, 0)
def part(n, o, up): return 'chair' if 'chair' in up else dict(walls=('walls', 'shell'), skirts=('skirting', 'shell'), plates=('sockets', 'small'), holes=('sockets', 'small'), floor=('floor', 'shell'), ceil=('ceiling', 'shell'), panel=('lamps' if o.data.materials[0].name == 'on' else 'dead_lamps', 'lamp' if o.data.materials[0].name == 'on' else 'small'), frame=('lamp_frames', 'small'))[n]
def solid(n, o, up): return n in ('walls', 'floor', 'ceil')
SHEETS = [('light_walls', lambda n: n.startswith(('walls', 'skirting'))), ('light_level', lambda n: n.startswith(('floor', 'ceiling')))]
def weight(n): return .25 if n.startswith('skirting') else .5 if n.startswith('ceiling') else 1.
def eyes(gk, ns):
    W = np.array([w for w in ns['walls'] if w[2] < 1.6]); P = [(x, y) for x in np.arange(-4 * C + .45, 18 * C, .9) for y in np.arange(-5 * C + .45, 11 * C, .9)]; P = [p for p in P if not ((W[:, 0] - .1 < p[0]) & (p[0] < W[:, 3] + .1) & (W[:, 1] - .1 < p[1]) & (p[1] < W[:, 4] + .1)).any()]; return [(x, y, z) for x, y in P for z in (.5, 1.6, 2.3)]
def movers(ns): return dict(chair=dict(kind='watch', front=round(math.pi / 2, 5), pivot=(*CHAIR, 0)))
def collision(gk, ns): x, y = CHAIR; return dict(chair=[(x - .22, y - .22, 0, x + .22, y + .22, .86)])
def props(ns): return dict(chair=([o for o in ns['ch'].children if o.type == 'MESH'], (*CHAIR, 0)))
def scene(gk, ns, info):
    v = gk.view; h = 1.6
    return dict(title='The Yellow Rooms', note='Twenty-two by sixteen cells of 3.6 m: yellow paper, damp carpet, ceiling tiles and the hum of the lamps. One chair, and it faces you whenever you look.', size=dict(cell=C, cells=[22, 16], height=H), sheets=dict(light_walls=['walls', 'skirting', 'chair'], light_level=['floor', 'ceiling']),
        spawn=gk.g3((1.8, 1.8, 0)), look=-1.1958, exposure=1.5, far=95, fog=dict(color=[.30, .25, .12], density=.004), probe=gk.g3((1.8, 1.8, 1.6)), probe_box=dict(min=[-1.8, 0, -5.4], max=[5.4, H, 1.8]),
        views=dict(start=v((1.8, 1.8, h), (6., 3.4, 1.35), 74), lamps=v((19.8, 5.4, h), (28., 9.4, 1.5), 74), chair=v((26.2, 19.8, h), (CHAIR[0], CHAIR[1], .6), 70), far=v((41.4, 12.6, h), (52., 16., 1.4), 74), corner=v((9., 27., h), (3., 21., 1.4), 74)))
