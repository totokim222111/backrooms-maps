"""blender -b -P cell.py -- build | bake | look     one 3 m piece of the endless corridors, seen from inside and out -> data/cell.blend, data/cell_light.npz
open: both walls are bare studs.  shut: plasterboard outside, paper inside.  skin: studs on one side, paper alone on the other.  far: a light copy for the distance"""
import bpy, sys, math, json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['build']; import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
if A[0] == 'build':
    bpy.ops.wm.read_factory_settings(use_empty=True); from kit import *; import kit
    G = np.random.default_rng(12); ST = [.0, .375, .75, 1.125, 1.5, 1.875, 2.25, 2.625]                # studs, local x 0..3 along, y across, z up, floor at 0
    def shell(n, far=False):
        # floor: carpet on board on joists
        quads(f'{n}.in', [([(0, -1.487, 0), (3, -1.487, 0), (3, 1.487, 0), (0, 1.487, 0)], None, None)], 'carpet'); boxes(f'{n}.out', [((3, 3.4, .02), (1.5, 0, -.022), 'z+ x- x+', None)], 'ply')
        J = [k for k in ST if not far or ST.index(k) % 2 == 0]; boxes(f'{n}.out', [((.045, 3.4, .20), (x + .19, 0, -.132), 'z+', None) for x in J] + [((3, .04, .23), (1.5, s * 1.70, -.117), 'x- x+', None) for s in (-1, 1)] + [((3, .04, .20), (1.5, s * 1.70, 3.16), 'x- x+', None) for s in (-1, 1)] + [((.045, 3.4, .16), (x + .19, 0, 3.17), '', None) for x in J], 'pine', grain=None)
        if far: quads(f'{n}.in', [([(0, -1.5, 3), (0, 1.5, 3), (3, 1.5, 3), (3, -1.5, 3)], None, None)], 'ctile'); quads(f'{n}.out', [([(0, -1.7, 3.08), (3, -1.7, 3.08), (3, 1.7, 3.08), (0, 1.7, 3.08)], None, None)], 'ply')
        else:
            V = [-1.5, -.9, -.3, .3, .9, 1.5]; U = [0, .3, .9, 1.5, 2.1, 2.7, 3.]; T, B = [], []; inl = lambda u, v: abs(u - 1.5) < .59 and abs(v) < .29
            for u0, u1 in zip(U, U[1:]):
                for v0, v1 in zip(V, V[1:]):
                    if inl((u0 + u1) / 2, (v0 + v1) / 2): continue
                    s = G.uniform(.95, 1.02); T.append(([(u0, v0, 3.006), (u0, v1, 3.006), (u1, v1, 3.006), (u1, v0, 3.006)], tuple(G.random(2)), (s, s, s * .985)))
                for i, v in enumerate(V):
                    if not inl((u0 + u1) / 2, v): a, b = (v, v + .02) if i == 0 else (v - .02, v) if i == 5 else (v - .012, v + .012); B.append(((u1 - u0, b - a, .010), ((u0 + u1) / 2, (a + b) / 2, 2.999), 'z+ x- x+', None))
            for u in U[1:-1]:
                for v0, v1 in zip(V, V[1:]):
                    if not inl(u, (v0 + v1) / 2): B.append(((.024, v1 - v0 - .024, .0095), (u, (v0 + v1) / 2, 2.99925), 'z+ y- y+', None))
            quads(f'{n}.in', T, 'ctile'); boxes(f'{n}.in', B, 'enamel'); boxes(f'{n}.out', [((3, 3.4, .02), (1.5, 0, 3.08), 'x- x+', None)], 'ply'); boxes(f'{n}.in', [((1.2, .022, .022), (1.5, s * .289, 3.001), 'z+', None) for s in (-1, 1)] + [((.022, .556, .022), (1.5 + s * .589, 0, 3.001), 'z+', None) for s in (-1, 1)], 'enamel')
        z = 3.004 if not far else 2.995; bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); f = bm.faces.new([bm.verts.new(q) for q in ((.922, -.278, z), (.922, .278, z), (2.078, .278, z), (2.078, -.278, z))]); [setattr(l[L], 'uv', c) for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]; emit(f'{n}.lens', bm, 'lens', uv=True)
        boxes(f'{n}.out', [((1.2, .6, .07), (1.5, 0, 3.125), 'z-', None)], 'steel')
    def side(n, s, kind, far=False):
        X = [x for x in ST if not far or ST.index(x) % 2 == 0]; w = .045 if not far else .075
        if kind == 'none': X = [ST[0], 2.83]
        boxes(f'{n}.out', [((w, .14, 2.92), (x + .0225 + .10, s * 1.585, 1.5), 'z- z+', (lambda q: (q, q, q))(G.uniform(.88, 1.05))) for x in X] + [((3, .14, .045), (1.5, s * 1.585, z), 'x- x+', None) for z in (.0225, 2.9575)], 'pine', grain=2)
        if kind == 'none': return
        if kind == 'shut':
            q = [(0, s * 1.5, .106), (3, s * 1.5, .106), (3, s * 1.5, 2.985), (0, s * 1.5, 2.985)]; quads(f'{n}.in', [(q if s > 0 else [q[k] for k in (1, 0, 3, 2)], None, None)], 'wallpaper'); q = [(x, s * 1.513, z - (.06 if z < 1 else 0)) for x, y, z in q]; quads(f'{n}.out', [(q if s < 0 else [q[k] for k in (1, 0, 3, 2)], None, None)], 'drywall'); b = s * 1.494; boxes(f'{n}.in', [((3, .012, .105), (1.5, b, .0525), 'x- x+ z- ' + ('y+' if s > 0 else 'y-'), None)], 'vinyl')
        if kind == 'skin':
            q = [(0, s * 1.505, .045), (3, s * 1.505, .045), (3, s * 1.505, 2.99), (0, s * 1.505, 2.99)]; quads(f'{n}.skin', [(q if s > 0 else [q[k] for k in (1, 0, 3, 2)], None, None)], 'wallpaper')
    for n, (a, b) in dict(open=('open', 'open'), shut=('shut', 'shut'), half=('open', 'shut'), skin=('open', 'skin'), door=('none', 'shut')).items(): shell(n); side(n, -1, a); side(n, 1, b)
    shell('far', True); side('far', -1, 'open', True); side('far', 1, 'open', True); shell('farshut', True); side('farshut', -1, 'shut', True); side('farshut', 1, 'shut', True)
    boxes('tiny.out', [((3, 3.4, .23), (1.5, 0, -.117), 'z+ x- x+', None), ((3, 3.4, .25), (1.5, 0, 3.125), 'z- x- x+', None)], 'ply'); quads('tiny.in', [([(0, -1.7, 0), (3, -1.7, 0), (3, 1.7, 0), (0, 1.7, 0)], None, None)], 'carpet'); quads('tiny.in', [([(0, -1.7, 3), (0, 1.7, 3), (3, 1.7, 3), (3, -1.7, 3)], None, None)], 'ctile'); boxes('tiny.out', [((.11, .14, 3.), (x, s * 1.585, 1.5), 'z- z+', None) for x in (.2, .95, 1.7, 2.45) for s in (-1, 1)], 'pine', grain=2)
    bm = bmesh.new(); L = bm.loops.layers.uv.new('uv0'); f = bm.faces.new([bm.verts.new(q) for q in ((.922, -.278, 2.99), (.922, .278, 2.99), (2.078, .278, 2.99), (2.078, -.278, 2.99))]); [setattr(l[L], 'uv', c) for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]; emit('tiny.lens', bm, 'lens', uv=True)
    def cuts(c): k = .375 if not c.startswith(('far', 'tiny')) else 1.5; return [(0, np.arange(k, 3, k)), (1, np.arange(-1.5 + k, 1.5, k) if k < 1 else [-.5, .5]), (2, np.arange(k, 3, k))]
    out = finish(cuts)
    for n, o in sorted(out.items()): print(f'{n:14s} {len(o.data.vertices):6d} verts {sum(len(p.vertices) - 2 for p in o.data.polygons):6d} tris  {[m.name for m in o.data.materials]}')
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'data/cell.blend'), compress=True); print('BUILT'); raise SystemExit
# ------------------------------------------------------------------ light: the piece in the middle of a small lattice of its own kind
import light, dim; bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'data/cell.blend')); from mathutils import Matrix; sc = bpy.context.scene; OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
light.materials(emission=A[0] == 'look'); light.cycles(int(A[1]) if len(A) > 1 else 64, threads=10 if A[0] != 'look' else 26); P = dim.PITCH; g = np.random.default_rng(3); kinds = ['open', 'open', 'open', 'shut', 'half']
R = dict(x=Matrix(), y=Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), z=Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))))
def place(fam, i, j, k): c = Matrix.Translation((3 * k, 0, -1.5)); o = dict(x=(0, P * i, P * j), y=(P * i + P / 2, 0, P * j + P / 2), z=(P * i, P * j + P / 2, 0))[fam]; return Matrix.Translation(o) @ R[fam] @ c          # see web/film.js: the same rule
lm = bpy.data.lights.new('L', 'AREA'); lm.energy = light.WATT; lm.color = light.TUBE; lm.shape = 'RECTANGLE'; lm.size = 1.16; lm.size_y = .56; lm.spread = math.radians(165)
def lampat(M): o = bpy.data.objects.new('L', lm); sc.collection.objects.link(o); o.matrix_world = M @ Matrix.Translation((1.5, 0, 2.985)); o.visible_camera = False; return o
def fill(center, rng):
    for fam in 'xyz':
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in range(-rng, rng + 1):
                    M = place(fam, i, j, k); lampat(M)
                    if fam == 'x' and i == j == 0 and k in center: continue
                    n = kinds[g.integers(5)]
                    for p in ('in', 'out'): o = bpy.data.objects.new('c', OB[f'{n}.{p}'].data); sc.collection.objects.link(o); o.matrix_world = M
if A[0] == 'look':
    for o in OB.values(): o.hide_render = True
    fill((), 6); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu = False; r = sc.render; r.resolution_x, r.resolution_y = 1120, 630; r.image_settings.file_format = 'JPEG'; from mathutils import Vector; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; cam.data.angle = math.radians(78); sc.view_settings.exposure = -2.2
    for n, p, t in (('l1', (7.5, 5.6, .4), (12, 9, -2)), ('l2', (3., 6., 4.), (16, 4.5, -2)), ('l3', (7., 5.2, 1.), (7.5, 0, 0))): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); r.filepath = str(ROOT / f'edit/look_{n}.jpg'); bpy.ops.render.render(write_still=True); print('LOOK', n)
    raise SystemExit
fill((0,), 3); sc.render.bake.target = 'VERTEX_COLORS'; bk = sc.render.bake; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; out = {}
for m in bpy.data.materials: nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; o_ = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); real = o_.inputs[0].links[0].from_node; mix = N('ShaderNodeMixShader'); lp = N('ShaderNodeLightPath'); d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(real.outputs[0], mix.inputs[1]); L(d.outputs[0], mix.inputs[2]); L(mix.outputs[0], o_.inputs[0])
for n, o in OB.items(): o.hide_render = True; o.data = o.data.copy()
for n in ('open', 'shut', 'half', 'skin', 'door', 'far', 'farshut', 'tiny'):
    P_ = [o for k, o in OB.items() if k.split('.')[0] == n and k.split('.')[1] != 'lens']; [setattr(o, 'hide_render', False) for o in P_]; [setattr(o, 'matrix_world', place('x', 0, 0, 0)) for o in P_]; bpy.context.view_layer.update()      # all of it has to be in place before the first part is lit
    for o in P_:
        c = o.data.color_attributes.new('lit', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = c; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); v = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes['lit'].data.foreach_get('color', v); out[o.name] = v.reshape(-1, 4)[:, :3]; print('BAKED', o.name, out[o.name].mean(0).round(2), flush=True)
    [setattr(o, 'hide_render', True) for o in P_]
np.savez(ROOT / 'data/cell_light.npz', **out); print('DONE')
