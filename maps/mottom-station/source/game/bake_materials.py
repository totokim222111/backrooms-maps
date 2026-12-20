"""blender -b --factory-startup -t 10 -P game/bake_materials.py [-- slug ...]
Turns the film's procedural Cycles materials into tiling PBR sets any engine can read:
  <slug>_color.png (sRGB)   <slug>_orm.png (R = 1, G = roughness, B = metallic)   <slug>_normal.png (OpenGL, tangent space)
Flat patches are baked 25 % too large and cross-faded at the edges so they repeat; tiles, studs and ballast are baked from real geometry."""
import bpy, bmesh, sys, os, math, time, json, numpy as np
sys.path.insert(0, os.getcwd())
from st import mats as Q, kit as K, shell as H, build as B, props as X
from st.dim import *
from st.shell import Q_
OUT = os.path.abspath('game/tex'); os.makedirs(OUT, exist_ok=True); TMP = os.path.abspath('game/tmp'); os.makedirs(TMP, exist_ok=True); want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.render.bake.margin = 0; sc.render.bake.use_clear = True
    K.COL[0] = K.coll('work'); B.materials(); X.Q_ = Q_; w = bpy.data.worlds.new('w'); sc.world = w; return sc

def plane(name, o, u, v, seg=1):
    """rectangle from corner o along u and v (metres), uv 0..1"""
    o, u, v = map(np.array, (o, u, v)); P = np.array([o, o + u, o + u + v, o + v], float); return K.mesh(name, P, np.array([[0, 1, 2, 3]]), None, uv={'UVMap': np.array([[0, 0], [1, 0], [1, 1], [0, 1]], 'f4')})

def image(name, w, h, data): im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); return im

def feed(m, what):
    """swap the surface for an emission that carries colour or (1, roughness, metallic); returns an undo."""
    t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); em = t.nodes.new('ShaderNodeEmission'); extra = [em]
    def wire(sock, dst): t.links.new(sock.links[0].from_socket, dst) if sock.links else setattr(dst, 'default_value', tuple(sock.default_value) if dst.type == 'RGBA' else sock.default_value)
    if what == 'color': wire(p.inputs['Base Color'], em.inputs[0])
    else: cc = t.nodes.new('ShaderNodeCombineColor'); extra.append(cc); cc.inputs[0].default_value = 1.; wire(p.inputs['Roughness'], cc.inputs[1]); wire(p.inputs['Metallic'], cc.inputs[2]); t.links.new(cc.outputs[0], em.inputs[0])
    t.links.new(em.outputs[0], out.inputs[0])
    def undo(): t.links.new(src, out.inputs[0]); [t.nodes.remove(n) for n in extra]
    return undo

def bake(target, mats, w, h, high=None, ext=.03, spp=4):
    """three float arrays (h, w, 3), row 0 at the bottom. `target` receives; `high` are the detailed objects, if any."""
    sc = bpy.context.scene; R = {}
    for what in ('color', 'orm', 'normal'):
        im = image('bake', w, h, True); dummy = None; use = [target.data.materials[0]] if high is None else []
        if high is not None: dummy = bpy.data.materials.new('target'); dummy.use_nodes = True; target.data.materials.clear(); target.data.materials.append(dummy); use = [dummy]
        tex = []
        for m in use: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; tex.append((m, n))
        undo = [feed(m, what) for m in mats] if what != 'normal' else []
        bpy.ops.object.select_all(action='DESELECT')
        for o in high or []: o.select_set(True)
        target.select_set(True); bpy.context.view_layer.objects.active = target; sc.cycles.samples = spp if what != 'normal' else max(spp, 8)
        bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', use_selected_to_active=high is not None, cage_extrusion=ext, max_ray_distance=ext * 2 + .05, normal_space='TANGENT', margin=0)
        a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); R[what] = a.reshape(h, w, 4)[..., :3].copy(); [u() for u in undo]; [m.node_tree.nodes.remove(n) for m, n in tex]; bpy.data.images.remove(im)
    return R

def occlusion(target, high, w, h, dist=.06):
    """how much of the sky each point of the detailed surface sees, as one channel."""
    sc = bpy.context.scene; im = image('ao', w, h, True); m = bpy.data.materials.new('ao'); m.use_nodes = True; target.data.materials.clear(); target.data.materials.append(m); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; sc.world.light_settings.distance = dist; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in high]; target.select_set(True); bpy.context.view_layer.objects.active = target; sc.cycles.samples = 48; bpy.ops.object.bake(type='AO', use_selected_to_active=True, cage_extrusion=.09, max_ray_distance=.23, margin=0); a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., :1].copy()

def wrap(a, n, axis, normal=False):
    """cross-fade the surplus beyond n back over the start so the patch repeats."""
    a = np.moveaxis(a, axis, 0); m = a.shape[0] - n; k = np.linspace(0, 1, m + 2)[1:-1]; k = (k * k * (3 - 2 * k)).reshape(-1, *[1] * (a.ndim - 1)); o = a[:n].copy(); b = np.sqrt(k ** 2 + (1 - k) ** 2) if not normal else 1.; mean = a.mean((0, 1), keepdims=True); o[:m] = mean + ((a[:m] - mean) * k + (a[n:] - mean) * (1 - k)) / b; return np.moveaxis(o, 0, axis)

def save(slug, R):
    """float arrays -> png, dithered."""
    import zlib, struct; g = np.random.default_rng(1)
    for what, a in R.items():
        if what == 'normal': v = a * 2 - 1; v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9; a = v * .5 + .5
        a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055) if what == 'color' else a; b = np.clip(a * 255 + g.random(a.shape[:2] + (1,)), 0, 255).astype('u1')[::-1]; h, w = b.shape[:2]
        raw = b''.join(b'\0' + b[y].tobytes() for y in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); open(f'{OUT}/{slug}_{what}.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(raw, 6)) + c(b'IEND', b''))
    print('BAKED', slug, w, h, {k: np.round(v.mean((0, 1)), 3).tolist() for k, v in R.items()}, flush=True)

def flat(slug, m, size, res, o=(0, 0, .6), axes='xy'):
    """repeatable square patch of `size` metres."""
    e = {'x': np.array([1., 0, 0]), 'y': np.array([0, 1., 0]), 'z': np.array([0, 0, 1.])}; s = size * 1.25; n = res * 5 // 4; p = plane('patch', o, e[axes[0]] * s, e[axes[1]] * s); p.data.materials.append(m); R = bake(p, [m], n, n); R = {k: wrap(wrap(a, res, 0, k == 'normal'), res, 1, k == 'normal') for k, a in R.items()}; save(slug, R); bpy.data.objects.remove(p)

def once(slug, m, o, u, v, w, h): p = plane('patch', o, u, v); p.data.materials.append(m); save(slug, bake(p, [m], w, h)); bpy.data.objects.remove(p)

def floor_dry():
    """the platform asphalt without its maps: those become a separate overlay (tone, cracks, damp, water)."""
    m = Q.M('floor dry'); k = dict(box=False); A, Ar, Ad = [m.scan('tarred_gravel', s, **k) for s in ('Diffuse', 'Rough', 'Displacement')]; b, Bd = [m.scan('asphalt_02', s, 1.1, off=(.31, .17, 0), **k) for s in ('Diffuse', 'Displacement')]; bl = m.rng(m.noise(.7, 5.), .5, .72); c = m.mix(m.mul(bl, .55), A, m.hsv(b, sat=.7, v=.8)); n = m.noise(5., 5.); c = m.mix(m.rng(n, .35, .7, .12, .42), c, '2a2622', 'MIX'); d = m.fmix(m.mul(bl, .55), Ad, Bd)
    return m.bs(Base_Color=c, Roughness=m.ma(Ar, .5, .38), Normal=m.bump(d, .0075)).m

def tile_atlas(slug='tiles', cols=8, rows=16, res=2048):
    """128 different glazed tiles with their joints, 8 x 16. The wall mesh picks one per quad, so nothing ever repeats visibly."""
    w, h = cols * PY, rows * PS; c, r = [a.ravel() for a in np.meshgrid(np.arange(-1, cols + 1), np.arange(-1, rows + 1), indexing='ij')]; n = len(c); C = np.stack([(c + .5) * PY, (r + .5) * PS, np.full(n, .005)], 1); I = lambda v: np.tile(np.array(v, float), (n, 1)); t = H.tiles('high tiles', C, I([1, 0, 0]), I([0, 1, 0]), I([0, 0, 1]), .0745, .0372, Q_['tile2']); s = plane('high joint', (-.3, -.3, .0012), (w + .6, 0, 0), (0, h + .6, 0)); s.data.materials.append(Q_['mortar']); p = plane('low', (0, 0, .004), (w, 0, 0), (0, h, 0)); save(slug, bake(p, [Q_['tile2'], Q_['mortar']], res, res, [t, s], .03, 8)); [bpy.data.objects.remove(o) for o in (t, s, p)]

def studs(slug='tactile'):
    """four warning pads, 0.40 x 1.68 m."""
    COLS = K.COL[0]; m = Q_['tact']; hi = []
    for k in range(-1, 5): hi.append(H.baked(K.box('pad', (.40, .414, .010), (.20, (k + .5) * .42, -.0015), m, .002, rnd=H.g.random())))
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False); dv = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(20, h)], 1) for r, h in [(.0125, 0.), (.0117, .0030), (.0092, .0046), (.005, .0052)]]); i = np.arange(80).reshape(4, 20); j = np.roll(i, -1, 1); dq = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    cx, cy = np.meshgrid(.20 + (np.arange(6) - 2.5) * .0625, np.concatenate([(k + .5) * .42 + (np.arange(6) - 2.5) * .0665 for k in range(4)])); cc = np.stack([cx.ravel(), cy.ravel(), np.full(cx.size, .0033)], 1); n = len(cc); off = (np.arange(n) * 80)[:, None, None]; hi.append(K.mesh('studs', (cc[:, None] + dv[None]).reshape(-1, 3), [(dq[None] + off).reshape(-1, 4), (i[-1:][None] + off).reshape(-1, 20)], m, True, attrs=dict(rnd=np.repeat(H.g.random(n), 80))))
    b = plane('under', (-.1, -.2, -.004), (.6, 0, 0), (0, 2.1, 0)); b.data.materials.append(Q_['dark']); p = plane('low', (0, 0, .004), (.40, 0, 0), (0, 1.68, 0)); save(slug, bake(p, [m, Q_['dark']], 512, 2048, hi + [b], .03, 8)); [bpy.data.objects.remove(o) for o in hi + [b, p]]

def ballast(slug='ballast', s=1.6, res=2048):
    """a repeating patch of the film's crushed stone."""
    c = bpy.data.collections.new('stones'); old = K.COL[0]; K.COL[0] = c; g = np.random.default_rng(9); ms = []
    for i in range(14):
        bm = bmesh.new(); q = g.normal(0, 1, (17, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= np.array([1, g.uniform(.65, .95), g.uniform(.5, .8)]) * g.uniform(.82, 1., (17, 1)); [bm.verts.new(v) for v in q]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.07, segments=1, affect='EDGES'); o = K.frombm(f's{i}', bm, Q_['ballast'], True, 24); ms.append(o.data); bpy.data.objects.remove(o)
    K.COL[0] = old; m = int(s * s * 2300); P = g.uniform(0, s, (m, 2)); z = -.055 * (1 - g.random(m) ** .35); R = g.uniform(0, 6.28, (m, 3)); S = np.clip(g.lognormal(math.log(.0255), .30, m), .012, .046); col = g.random(m); mt = Q_['ballast']; t = mt.node_tree
    for n in [n for n in t.nodes if n.type == 'OBJECT_INFO']:                        # one joined mesh: the per-stone random number becomes an attribute
        at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'rnd'; [t.links.new(at.outputs['Fac'], l.to_socket) for l in list(n.outputs['Random'].links)]
    V, F, A, N_, off = [], {}, [], 0, 0; geo = [(np.array([v.co for v in q.vertices]), [np.array(f.vertices) for f in q.polygons]) for q in ms]; cnt = 0
    for k in range(m):
        M = np.array(K.Euler(R[k].tolist()).to_matrix()) * S[k]; v0, fs = geo[k % 14]; w0 = v0 @ M.T
        for dx in (-s, 0, s):
            for dy in (-s, 0, s):
                x, y = P[k] + (dx, dy)
                if -.07 < x < s + .07 and -.07 < y < s + .07:
                    V.append(w0 + np.array([x + 2.6, y, z[k]])); A.append(np.full(len(w0), col[k])); [F.setdefault(len(f), []).append(f + off) for f in fs]; off += len(w0); cnt += 1
    o = K.mesh('stones', np.concatenate(V), [np.array(f) for f in F.values()], mt, True, attrs=dict(rnd=np.concatenate(A))); o.data.set_sharp_from_angle(angle=math.radians(24)); hi = [o]
    b = plane('under', (2.4, -.2, -.07), (s + .4, 0, 0), (0, s + .4, 0)); b.data.materials.append(Q_['bed']); p = plane('low', (2.6, 0, .0), (s, 0, 0), (0, s, 0)); print('stones', cnt, flush=True); M3 = bake(p, [Q_['ballast'], Q_['bed']], res, res, hi + [b], .09, 8); ao = occlusion(p, hi + [b], res, res); print('ao', ao.mean()); M3['color'] *= np.clip(ao, 0, 1) ** 1.6 * np.array([.62, .55, .48]); M3['orm'][..., :1] = ao; save(slug, M3); [bpy.data.objects.remove(o) for o in hi + [b, p]]

SIZES = {}
def jobs():
    P, L_ = Q.painted, Q.lacquer; q = Q_; e = EDGE
    F = lambda slug, m, size, res=1024, o=(.3, .2, .7), axes='xy': (slug, size, lambda: flat(slug, m() if callable(m) else m, size, res, o, axes))
    return [('tiles', None, tile_atlas), ('tactile', None, studs), ('ballast', None, ballast), F('floor', floor_dry, 3., 2048, (3., 4., 0.)), ('passage_floor', None, lambda: once('passage_floor', q['pfloor'], (6.5, OPEN_Y - 1.3, 0), (6.7, 0, 0), (0, 2.6, 0), 2048, 1024)),
        F('mortar', q['mortar'], 1.5), F('coping', q['edge'], 1.2, 1024, (EDGE + .2, 3., 0.)), F('platform_side', q['concd'], 2., 1024, (3.4, 1., -1.2), 'yz'), F('tunnel', q['tunnel'], 2.8, 1024, (3.4, 60., 0.), 'yz'), F('skirting', q['skirt'], 1.4, 1024, (6.9, 3., 0.), 'yz'),
        F('sleeper', q['sleeper'], 1.2), F('guard_board', q['board'], 1.2), F('bench_paint', q['slat'], 1.), F('steel', q['steel'], .6, 512), F('rusty_iron', q['rust'], 1.), F('cast_iron', q['iron'], 1.), F('pipe', q['pipe'], 1.), F('conduit', q['conduit'], 1.), F('grey_box', q['enclosure'], 1.), F('enamel_white', q['enamel white'], 1.), F('frame_ceramic', q['frame'], .8),
        F('vending_body', lambda: L_('vending body', '8f1d17'), 1., 1024, (.3, .2, .7), 'yz'), F('hose_cabinet', lambda: P('hose cabinet', '8e1b15', rough=.32, rustiness=.35), 1.), F('train_green', lambda: P('train green', '1f3a2c', rough=.30, rustiness=.25, dirt=.6), 1.5, 1024, (1.2, 2., .3), 'yz'), F('train_cream', lambda: P('train cream', 'b7ab86', rough=.30, rustiness=.2, dirt=.6), 1.5, 1024, (1.2, 5., .3), 'yz'), F('train_inside', lambda: P('train inside', 'b9b596', rough=.35, rustiness=0., dirt=.35), 1.5), F('train_roof', lambda: P('roof', '3a3d3a', rough=.6, rustiness=.5), 1.5), F('train_seat', lambda: L_('train seat', '6e2a1c'), 1.)]

if __name__ == '__main__':
    sc = setup(); J = jobs(); json.dump({s: z for s, z, _ in J if z}, open('game/sizes.json', 'w'), indent=1)
    for slug, _, f in J:
        if want and slug not in want or (not want and os.path.exists(f'{OUT}/{slug}_normal.png')): continue
        t = time.time(); f(); print('   ', slug, round(time.time() - t, 1), 's', flush=True)
