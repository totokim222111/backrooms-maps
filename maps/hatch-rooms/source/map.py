"""How gamekit/convert.py turns scene.py into the map: parts, textures, collision, moving parts, scene.json"""
import os, math, numpy as np
FILE = 'hatch_rooms'; LM = (2048, 2048); S, P, G, HO, ZC = 3.4, 4.3, .45, .48, 1.7; h = S / 2; N = 4
SPEC = dict(panel0=dict(name='light_panel', mode='localbox', size=(S, S), res=(2048, 2048), at=(-h, -h, -h), wrap=(0, 0), spp=16), metal=dict(name='worn_metal', size=(1.5, 1.5)))
COLOURS = dict(white=((.78, .90, 1.), 1.5), red=((1., .075, .03), 2.6), amber=((1., .42, .05), 2.2), green=((.10, .95, .28), 1.8), blue=((.06, .22, 1.), 3.4))
MAP = ['amber white red blue'.split(), 'green amber white red'.split(), 'white blue green amber'.split(), 'red green amber white'.split()]      # MAP[y][x]
colour = lambda x, y: MAP[y % N][x % N]; light = lambda c: np.array(COLOURS[c][0]) * COLOURS[c][1]
def pose(ns): n = ns['MATS'][0].node_tree.nodes; n['tint'].outputs[0].default_value = (1, 1, 1, 1); n['power'].outputs[0].default_value = 1.
def face(o):
    while o and not o.name.startswith('face'): o = o.parent
    return int(o.name[5:] or 0)
def part(n, o, up):
    if 'hatch' in up and face(o) in (0, 2): return ('hatch_x' if face(o) == 0 else 'hatch_y'), 'small'
    return 'room', 'shell' if n in ('wall', 'tunnel') else 'small'
def solid(n, o, up): return False
def eyes(gk, ns): return gk.grid([(-1.3, -1.3, 1.3, 1.3)], .4, (.3, .9, 1.6, 2.2, 3.0)) + [(s * (h + .2), y, z) for s in (-1, 1) for y in (-.3, 0, .3) for z in (1.4, 1.7, 2.)] + [(x, s * (h + .2), z) for s in (-1, 1) for x in (-.3, 0, .3) for z in (1.4, 1.7, 2.)]
BAKE_COPIES = [(-P, 0., 0.), (0., -P, 0.), (P, 0., 0.), (0., P, 0.)]
def cell(i): return divmod(i, N)[::-1]
def movers(ns):
    import gk; M = {}
    for y in range(N):
        for x in range(N): M[f'hatch_x_{x}_{y}'] = dict(kind='slide', open=gk.g3((0, -1., 0)), seconds=1.2, pivot=(x * P + P / 2, y * P, ZC)); M[f'hatch_y_{x}_{y}'] = dict(kind='slide', open=gk.g3((1., 0, 0)), seconds=1.2, pivot=(x * P, y * P + P / 2, ZC))
    return M
def assemble(gk, ns, OBJ, root, OUT):
    """sixteen rooms in five colours out of one: the light of the white room times the colour. A ring of copies around them hides the seam."""
    import bpy; from mathutils import Matrix
    TMP = OUT[:-3] + 'tmp'; a = np.load(TMP + '/lightmap.npy').astype('f4'); sc = gk.sc; nodes = [root]; glow = next(m for m in bpy.data.materials if m.name == 'light_panel'); X, Y = OBJ['hatch_x_small'], OBJ['hatch_y_small']
    for o, v in ((X, (P / 2, 0, ZC)), (Y, (0, P / 2, ZC))): o.parent = None; o.data.transform(Matrix.Translation(v)) if o.data.vertices[0].co.length < 2 else None
    for c in COLOURS: b = a.copy(); b[..., :3] *= light(c); np.save(f'{TMP}/light_{c}.npy', b.astype('f2'))
    for f in ('lightmap.npy', 'lightmap_grime.npy'): os.path.exists(f'{TMP}/{f}') and os.remove(f'{TMP}/{f}')
    def tinted(o, name, f):                                   # f(points) -> colour per corner
        me = o.data.copy(); me.name = name; q = me.color_attributes['_LIGHT']; n = len(me.loops); b = np.empty(n * 4, 'f4'); q.data.foreach_get('color', b); b = b.reshape(-1, 4); v = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', v); b[:, :3] *= f(gk.coords(me)[v], me); q.data.foreach_set('color', b.ravel()); return me
    def add(name, me, par, at=(0, 0, 0)): o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = par; o.location = at; nodes.append(o); return o
    ROOM, FIT = {}, {}
    for c in COLOURS:
        me = ROOM[c] = OBJ['room_shell'].data.copy(); me.name = f'room_{c}'; m = glow.copy(); m.name = f'light_panel_{c}'; [me.materials.__setitem__(i, m) for i, q in enumerate(me.materials) if q is glow]; FIT[c] = tinted(OBJ['room_small'], f'fittings_{c}', lambda p, me, c=c: light(c))
    def side(ax, a_, b_):
        def f(p, me):
            n = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3)[:, ax]; d = p[:, ax] + np.where(abs(n) > .3, n * .2, 0); return np.where((d < P / 2)[:, None], light(a_), light(b_))
        return f
    HX = {(x, y): tinted(X, f'hatch_x_{x}_{y}_mesh', side(0, colour(x, y), colour(x + 1, y))) for x in range(N) for y in range(N)}; HY = {(x, y): tinted(Y, f'hatch_y_{x}_{y}_mesh', side(1, colour(x, y), colour(x, y + 1))) for x in range(N) for y in range(N)}
    for me, v in [(m, (-P / 2, 0, -ZC)) for m in HX.values()] + [(m, (0, -P / 2, -ZC)) for m in HY.values()]: me.transform(Matrix.Translation(v))
    k = 0
    for y in range(-1, N + 1):
        for x in range(-1, N + 1):
            out = not (0 <= x < N and 0 <= y < N); k += out; t = f'_c{k}' if out else ''; i, j = x % N, y % N; c = colour(x, y); at = (x * P, y * P, 0); add(f'room_{c}_{i}_{j}{t}', ROOM[c], root, at); add(f'fittings_{i}_{j}{t}', FIT[c], root, at)
            e = gk.empty(f'hatch_x_{i}_{j}{t}', root, (x * P + P / 2, y * P, ZC)); nodes.append(e); add(f'hatch_x_{i}_{j}_slab{t}', HX[i, j], e); e = gk.empty(f'hatch_y_{i}_{j}{t}', root, (x * P, y * P + P / 2, ZC)); nodes.append(e); add(f'hatch_y_{i}_{j}_slab{t}', HY[i, j], e)
    return nodes
NOCOPY = ('',)
def after(gk, path, J):                                       # the colour of the glow, which Blender does not write as a factor
    for m in J['materials']:
        c = m['name'].removeprefix('light_panel_')
        if c in COLOURS: m['emissiveFactor'] = list(COLOURS[c][0]); e = m['extensions']['KHR_materials_emissive_strength']; e['emissiveStrength'] = round(e.get('emissiveStrength', 1.) * COLOURS[c][1], 4)
def collision(gk, ns):
    R = []; a, b = h + .06, P / 2
    for y in range(-1, N + 1):
        for x in range(-1, N + 1):
            def q(x0, y0, z0, x1, y1, z1): R.append((x * P + x0, y * P + y0, z0, x * P + x1, y * P + y1, z1))
            q(-b, -b, -.1, b, b, 0); q(-b, -b, S, b, b, S + .1)
            for s in (-1, 1):
                for u0, z0, u1, z1 in ((-h, 0, h, ZC - HO), (-h, ZC + HO, h, S), (-h, ZC - HO, -HO, ZC + HO), (HO, ZC - HO, h, ZC + HO)): q(s * h, u0, z0, s * b, u1, z1); q(u0, s * h, z0, u1, s * b, z1)
    M = {}
    for y in range(N):
        for x in range(N): M[f'hatch_x_{x}_{y}'] = [(x * P + b - .05, y * P - HO, ZC - HO, x * P + b + .05, y * P + HO, ZC + HO)]; M[f'hatch_y_{x}_{y}'] = [(x * P - HO, y * P + b - .05, ZC - HO, x * P + HO, y * P + b + .05, ZC + HO)]
    return dict(rooms=R) | M
def props(ns):
    import bpy, gk
    f = [o for o in bpy.data.objects if gk.base(o.name) == 'hatch'][0]; return dict(hatch=([o for o in f.children if o.type == 'MESH'], (P / 2, 0, ZC)))
def scene(gk, ns, info):
    v = gk.view; info['triangles'] = info['triangles'] * N * N; pas = []
    for y in range(-1, N):
        for x in range(-1, N):
            for ax in 'xy':
                i = (1, 0) if ax == 'x' else (0, 1); g = lambda d, z: gk.g3((x * P + i[0] * (P / 2 + d), y * P + i[1] * (P / 2 + d), z)); pas.append(dict(mover=f'hatch_{ax}_{x % N}_{y % N}', path=[g(-1.15, 1.6), g(-.6, 1.72), g(0, 1.72), g(.6, 1.72), g(1.15, 1.6)], seconds=3.4))
    return dict(title='Hatch Rooms', note='Sixteen rooms in five colours. Walking on in any direction brings you back to the first.', size=dict(room=S, pitch=P, rooms=[N, N], hatch=2 * HO), sheets={f'light_{c}': [f'room_{c}'] for c in COLOURS}, passages=pas,
        loop=[dict(axis=[1, 0, 0], min=-P / 2 - .3, max=(N - .5) * P + .3, shift=gk.g3((N * P, 0, 0))), dict(axis=[0, 0, -1], min=-P / 2 - .3, max=(N - .5) * P + .3, shift=gk.g3((0, N * P, 0)))], spawn=gk.g3((-.6, -.3, 0)), look=gk.yaw((1, .1)), exposure=.26, far=40, fog=dict(color=[0, 0, 0], density=0.), probe=gk.g3((0, 0, 1.7)), probe_box=dict(min=[-h, 0, -h], max=[h, S, h]),
        views=dict(amber=v((-1.2, -1.2, 1.6), (1.2, .5, 1.5), 80), white=v((P - 1.2, -1.1, 1.6), (P + 1.3, .6, 1.6), 80), red=v((2 * P - 1.2, -1.2, 1.6), (2 * P + 1.2, .5, 1.5), 80), through=dict(v((.75, 0, 1.6), (P, 0, 1.66), 74), open=['hatch_x_0_0']), green=v((-1.2, P + 1.2, 1.6), (1.2, P - .4, 1.5), 80), blue=v((P - 1.2, 2 * P + 1.2, 1.6), (P + 1.2, 2 * P - .4, 1.5), 80)))
