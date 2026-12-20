"""blender -b -P bake.py -- prep|run [spp] [only=group,...]
light that reaches every point of the place, path traced. four groups:
  inside the refrigerator   0 bulb (bounced only)  1 kitchen through the open door  2 the disc  3 windows and lamps of the town
  kitchen and door          0 bulb (bounced only)  1 corridor lamps                2 night window  3 -
python bake.py prep   writes data/bake_in.npz first (colours), since Blender has no scipy"""
import sys, json, time, math, pathlib, numpy as np
RT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(RT)); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
from dim import *
K0 = 3000.                                                                              # bulb: light on a white wall at distance d is K0 / d^2
DISCL = (30., 16.5, 7.2); ROOML = 2.6; HALLL = 6.; NIGHTL = 1.0
def prep():
    from PIL import Image; import mats, os; os.chdir(RT); D = np.load('data/geo.npz'); J = json.load(open('data/geo.json')); P, U, M, C = D['P'], D['U'], D['M'], D['C'] / 255.; A = np.zeros((len(P), 3), np.float32); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    for o in J['objects']:
        s = slice(o['v'][0], sum(o['v'])); k = o['look']
        if k.startswith(('carton_', 'label_')): a = np.asarray(Image.open(f'tex/{k}.jpg').convert('RGB').resize((128, 180))) / 255.; u = U[s]; A[s] = lin(a[np.clip(((1 - u[:, 1]) * 180).astype(int), 0, 179), np.clip((u[:, 0] * 128).astype(int), 0, 127)])
        elif k.startswith('prop_') and os.path.exists(f'data/skin_{k[5:]}.npz'): A[s] = C[s][:, :3]
        elif k.startswith('prop_'): from kit import glb; im = glb(f'ref/{k[5:]}.glb')[1].convert('RGB').resize((512, 512), Image.BOX); a = np.asarray(im) / 255.; u = U[s]; A[s] = lin(a[np.clip((u[:, 1] * 512).astype(int), 0, 511), np.clip((u[:, 0] * 512).astype(int), 0, 511)])
        elif k == 'std': A[s] = mats.albedo(M[s], C[s])
        elif k in ('room', 'glow'): e = C[s]; A[s] = e[:, :3] * e[:, 3:4] * (ROOML * np.where(e[:, 3:4] > .99, 3.2, 1.) if k == 'room' else np.where(e[:, 2:3] > .55, NIGHTL, HALLL * (5.5 if o['name'] == 'hallpendant' else 1)))
        elif k == 'jar': A[s] = np.array([[.30, .33, .10], [.30, .02, .03], [.85, .83, .78]])[M[s]]
        elif k == 'galaxy': A[s] = (.02, .015, .03)
        elif k == 'floor': A[s] = C[s][:, 3:4] * np.array([.62, .70, .80])
    np.savez('data/bake_in.npz', P=D['P'], N=D['N'], F=D['F'], A=A); print('prepared', len(P))
def run(spp, only):
    import bpy; from mathutils import Matrix, Vector
    D = np.load(RT / 'data/bake_in.npz'); J = json.load(open(RT / 'data/geo.json')); P, N, F, A = (D[k] for k in 'PNFA'); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; cy.device = 'GPU'
    cy.use_denoising = False; cy.max_bounces = cy.diffuse_bounces = 8; cy.glossy_bounces = 0; cy.transmission_bounces = 0; cy.transparent_max_bounces = 12; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 12; cy.samples = spp; cy.use_adaptive_sampling = False; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    def mat(n, f): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'alb'; t.links.new(f(t, a.outputs[0]), o.inputs[0]); return m
    def dif(t, a): b = t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(a, b.inputs[0]); return b.outputs[0]
    def emi(t, a): b = t.nodes.new('ShaderNodeEmission'); t.links.new(a, b.inputs[0]); b.inputs[1].default_value = 1; return b.outputs[0]
    def veil(k):
        def f(t, a): m = t.nodes.new('ShaderNodeMixShader'); m.inputs[0].default_value = k; x = t.nodes.new('ShaderNodeBsdfTransparent'); x.inputs[0].default_value = (.93, .97, .96, 1); t.links.new(x.outputs[0], m.inputs[1]); t.links.new(dif(t, a), m.inputs[2]); return m.outputs[0]
        return f
    MT = dict(std=mat('std', dif), emit=mat('emit', emi), floor=mat('floor', veil(.45)), jar=mat('jar', veil(.6)), dark=mat('dark', lambda t, a: dif(t, a))); ob = {}
    def mesh(name, p, n, f, a, m):
        me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.ravel()); k = len(f); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype=np.int32)); me.update(); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.normals_split_custom_set_from_vertices(n.tolist()); c = me.color_attributes.new('alb', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.hstack([a, np.ones((len(a), 1), np.float32)]).astype(np.float32).ravel()); c = me.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c; me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    t0 = time.time(); SKIP = ('drop', 'feather', 'bulb'); SLOT = dict(std=0, floor=1, jar=2); GROUP = {}; ob = {}
    for i, o in enumerate(J['objects']):
        if o['look'] in SKIP: continue
        k = o['look']; GROUP.setdefault(('town' if k == 'room' else 'hall' if 'hall' in o['name'] else 'night') if k in ('room', 'glow') else o['zone'], []).append(i)
    for g, L_ in GROUP.items():
        p = np.concatenate([P[slice(J['objects'][i]['v'][0], sum(J['objects'][i]['v']))] for i in L_]); n = np.concatenate([N[slice(J['objects'][i]['v'][0], sum(J['objects'][i]['v']))] for i in L_]); a = np.concatenate([A[slice(J['objects'][i]['v'][0], sum(J['objects'][i]['v']))] for i in L_]); f = []; mi = []; off = 0
        for i in L_: o = J['objects'][i]; q = F[o['i'][0] // 3:sum(o['i']) // 3] - o['v'][0] + off; off += o['v'][1]; f.append(q); mi.append(np.full(len(q), SLOT.get(o['look'], 0), np.int32))
        ob[g] = mesh(g, p, n, np.concatenate(f), a, MT['emit' if g in ('town', 'hall', 'night') else 'std'])
        if g in ('in', 'out', 'door'): ob[g].data.materials.append(MT['floor']); ob[g].data.materials.append(MT['jar']); ob[g].data.polygons.foreach_set('material_index', np.concatenate(mi))
    json.dump(GROUP, open(RT / 'data/groups.json', 'w'))
    # points in the air: six specks each
    G = dict(inside=((-42., 1., -46.), 3.5, (25, 114, 41)), kitchen=((-256., -416., -113.), 14., (43, 37, 26)), hall=((-108., -3300., -110.), 38., (6, 76, 10))); DR = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    for n, (o, st, c) in G.items():
        g = np.stack(np.meshgrid(*[np.arange(k) for k in c], indexing='ij'), -1).reshape(-1, 3) * st + np.array(o); a = np.where(abs(DR[:, :1]) > .5, [[0, 1., 0]], [[1., 0, 0]]); b = np.cross(DR, a); tri = np.stack([-a - b, a - b, b], 1) * st * .004; p = (g[:, None, None] + tri[None] + DR[None, :, None] * st * .004).reshape(-1, 3); q = mesh('air/' + n, p.astype(np.float32), np.repeat(np.tile(DR, (len(g), 1)), 3, 0).astype(np.float32), np.arange(len(p)).reshape(-1, 3), np.zeros((len(p), 3)), MT['std']); ob['air/' + n] = q
        for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(q, k, False)
    json.dump({k: [list(v[0]), v[1], list(v[2])] for k, v in G.items()}, open(RT / 'data/air.json', 'w'))
    # lights
    L = bpy.data.lights.new('bulb', 'POINT'); L.energy = K0 * 4 * math.pi ** 2; L.shadow_soft_size = BULB_R; L.color = (1., .93, .80); B = bpy.data.objects.new('bulb', L); B.location = BULB; sc.collection.objects.link(B)
    n = 96; th = np.linspace(0, 2 * np.pi, n + 1); r = np.linspace(DISC[0], DISC[1], 8); nn = np.array([.10, -.10, 1.]); nn /= np.linalg.norm(nn); X = np.cross(nn, [0, 1, 0]); X /= np.linalg.norm(X); Y = np.cross(nn, X); p = (HOLE + (np.cos(th)[:, None, None] * X + np.sin(th)[:, None, None] * Y) * r[None, :, None]).reshape(-1, 3); i = np.arange(n)[:, None] * 8 + np.arange(7)[None]; f = np.stack([np.stack([i, i + 8, i + 9], -1), np.stack([i, i + 9, i + 1], -1)], -2).reshape(-1, 3); fall = np.tile((DISC[0] / r) ** 2.2, n + 1)[:, None]; disc = mesh('disc', p.astype(np.float32), np.tile(nn, (len(p), 1)), f, (fall * np.array(DISCL)).astype(np.float32), MT['emit']); bpy.ops.mesh.primitive_uv_sphere_add(radius=RS * 1.3, location=HOLE); hs = bpy.context.object; hs.data.materials.append(MT['dark'])
    print('scene ready', round(time.time() - t0), 's', {k: len(v.data.vertices) for k, v in ob.items()}, flush=True); swing = [ob['door']]
    def door(a): m = Matrix.Translation((HINGE[0], HINGE[1], 0)) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((-HINGE[0], -HINGE[1], 0)); [setattr(q, 'matrix_world', m) for q in swing]
    def setup(bulb=0, disc_=0, town=0, hall=0, night=0):
        B.hide_render = not bulb; disc.hide_render = not disc_; hs.hide_render = not disc_
        ob['town'].hide_render = not town; ob['hall'].hide_render = not hall; ob['night'].hide_render = not night
    out = {}; IN = ['in']; OUTZ = ['out', 'door']; GR = [('in0', IN + ['air/inside'], 0., dict(bulb=1), {'INDIRECT'}), ('in1', IN + ['air/inside'], 1.75, dict(hall=1, night=1), {'DIRECT', 'INDIRECT'}), ('in2', IN + ['air/inside'], 0., dict(disc_=1), {'DIRECT', 'INDIRECT'}), ('in3', IN + ['air/inside'], 0., dict(town=1), {'DIRECT', 'INDIRECT'}), ('out0', OUTZ + ['air/kitchen', 'air/hall'], 1.75, dict(bulb=1), {'INDIRECT'}), ('out1', OUTZ + ['air/kitchen', 'air/hall'], 1.75, dict(hall=1), {'DIRECT', 'INDIRECT'}), ('out2', OUTZ + ['air/kitchen'], 1.75, dict(night=1), {'DIRECT', 'INDIRECT'})]
    for tag, what, a, lights, filt in GR:
        if only and tag not in only: continue
        t = time.time(); door(a); setup(**lights); R = {}; k = {}
        for q in what:
            bpy.ops.object.select_all(action='DESELECT'); o = ob[q]; o.select_set(True); bpy.context.view_layer.objects.active = o; big = len(o.data.vertices); cy.samples = spp if big < 600000 else max(spp * 2 // 3, 16); bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt, target='VERTEX_COLORS', margin=0); c = np.empty(big * 4, np.float32); o.data.color_attributes['bk'].data.foreach_get('color', c); R[str(q)] = c.reshape(-1, 4)[:, :3].astype(np.float16)
        np.savez(RT / f'data/bk_{tag}.npz', **{x.replace('/', '__'): y for x, y in R.items()}); print(tag, round(time.time() - t), 's', 'mean', float(np.mean([y.astype(np.float32).mean() for y in R.values()])), flush=True)
if arg and arg[0] == 'prep': prep()
elif arg and arg[0] == 'run': run(int(arg[1]), [a for x in arg[2:] if x.startswith('only=') for a in x[5:].split(',')])
