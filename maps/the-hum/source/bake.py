"""blender -b -P bake.py -- GROUP SPP [threads]     light and contact of one group -> data/light_<group>.npy (irradiance), data/ao_<group>.npy
The surfaces answer with one flat colour each: pictures come in later, so they can be changed without baking again."""
import bpy, sys, json, time, math, pathlib, numpy as np, ctypes
ROOT = pathlib.Path(__file__).resolve().parent; D = ROOT / 'data'; A = sys.argv[sys.argv.index('--') + 1:]; G, SPP = A[0], int(A[1]); TH = int(A[2]) if len(A) > 2 else 24; t0 = time.time()
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
Z = np.load(D / 'geo.npz'); J = json.load(open(D / 'geo.json')); N = J['sheet'][G]
ALB = dict(wall=(.60, .46, .19), carpet=(.17, .125, .085), ceil=(.72, .64, .47), lens=(.6, .55, .45), base=(.14, .08, .04), metal=(.5, .46, .36), door=(.32, .18, .08), frame=(.18, .10, .05), paper=(.70, .63, .50), dark=(.01, .01, .01), plate=(.5, .46, .36), peel=(.60, .46, .19))
TUBE, WATT, SX, SY = (1., .92, .72), 60., .55, 1.15
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mesh(g, name, off=(0, 0, 0)):
    P, W, F, M = (Z[f'{g}_{k}'] for k in 'PWFM'); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', (P + np.array(off, np.float32)).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 3, np.int32)); me.polygons.foreach_set('material_index', M)
    u = me.uv_layers.new(name='W'); u.data.foreach_set('uv', W[F.ravel()].ravel()); me.update(); me.normals_split_custom_set_from_vertices(Z[f'{g}_N'].tolist())
    for k in J['mat']:
        m = bpy.data.materials.get(k) or bpy.data.materials.new(k); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def lamps(g, off=(0, 0, 0)):
    for q in J['lamps']:
        if q[0] != g or q[5] <= 0: continue
        l = bpy.data.lights.new('L', 'AREA'); l.energy = WATT * q[5]; l.color = TUBE; l.shape = 'RECTANGLE'; l.size, l.size_y = SX, SY; l.spread = math.radians(168); o = bpy.data.objects.new('L', l); o.location = (q[2] + off[0], q[3] + off[1], q[4] - .006 + off[2]); sc.collection.objects.link(o)
if G == 'door': ob = mesh('door', 'door', (2.4, 13.5, 0)); mesh('hall', 'hall'); lamps('hall')
else: ob = mesh(G, G); lamps(G)
im = bpy.data.images.new('B', N, N, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
for m in bpy.data.materials:
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*ALB[m.name], 1); nt.links.new(b.outputs[0], o.inputs[0]); n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1., .74, .30, 1); b.inputs[1].default_value = dict(slab=.06, room=.03).get(G, 0.)
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_adaptive_sampling = False; c.max_bounces = c.diffuse_bounces = 8; c.sample_clamp_indirect = 10; c.use_light_tree = True; c.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = TH; bk = sc.render.bake; bk.margin = 4; bk.margin_type = 'EXTEND'
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
def go(kind, spp, name):
    t = time.time(); c.samples = spp; bk.use_pass_direct = bk.use_pass_indirect = True; bk.use_pass_color = False; bpy.ops.object.bake(type=kind, **(dict(pass_filter={'DIRECT', 'INDIRECT'}) if kind == 'DIFFUSE' else {})); a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(N, N, 4); np.save(D / f'{name}_{G}.npy', a.astype(np.float16)); k = a[..., 3] > 0; print(f'BAKED {name} {G} {N} mean {a[k][:, :3].mean(0).round(3)} covered {k.mean():.2f}  {time.time() - t:.0f} s', flush=True)
go('DIFFUSE', SPP, 'light'); w.light_settings.distance = .6; go('AO', 64, 'ao'); print(f'DONE {time.time() - t0:.0f} s')
