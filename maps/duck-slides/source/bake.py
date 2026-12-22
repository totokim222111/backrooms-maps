"""python bake.py prep HALL   then   blender -b -P bake.py -- run HALL spp [GPU] [only=g0,g1]
light on every point and in the air, one picture per lamp group. g2: only what the sun throws back; the sun itself is drawn by the camera"""
import sys, json, time, math, pathlib, numpy as np
RT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(RT)); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def prep(h):
    import os; os.chdir(RT); import scene; D = np.load(f'data/{h}/geo.npz'); J = json.load(open(f'data/{h}/geo.json')); T = {n: (scene.LAY[t['layer']], t['tile'], t['col']) for n, t in zip(scene.MATS, J['mats'])}; A = scene.albedo(D['M'], D['C'] / 255., T).astype(np.float32); P, N = D['P'].astype(np.float32).copy(), D['N'].astype(np.float32).copy()
    for o in J['objects']:
        s = slice(o['v'][0], sum(o['v']))
        if o['look'] == 'duck': b = D['C'][s, 3:4] / 255.; A[s] = np.array([.90, .52, .03]) * (1 - b) + np.array([.85, .20, .02]) * b
        if o['base']: m = np.array(o['base']).reshape(4, 4).T; P[s] = P[s] @ m[:3, :3].T + m[:3, 3]; n = N[s] @ m[:3, :3].T; N[s] = n / np.linalg.norm(n, axis=1, keepdims=True)
    ob = [i for i, o in enumerate(J['objects']) if o['bake']]; ix = np.concatenate([np.arange(J['objects'][i]['v'][0], sum(J['objects'][i]['v'])) for i in ob]); F = D['F']; back = np.full(len(P), -1, np.int64); back[ix] = np.arange(len(ix)); f = back[F]; f = f[(f >= 0).all(1)].astype(np.int32)
    np.savez(f'data/{h}/bake_in.npz', P=P[ix], N=N[ix], F=f, A=A[ix], ix=ix); print(h, 'prepared', len(ix), 'points', len(f), 'faces')
def run(h, spp, only, gpu):
    import bpy; from mathutils import Vector; D = np.load(RT / f'data/{h}/bake_in.npz'); J = json.load(open(RT / f'data/{h}/geo.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles
    if gpu: pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; cy.device = 'GPU'
    else: cy.device = 'CPU'
    cy.use_denoising = False; cy.max_bounces = cy.diffuse_bounces = 12; cy.glossy_bounces = cy.transmission_bounces = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 10; cy.use_adaptive_sampling = False; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    m0 = bpy.data.materials.new('std'); m0.use_nodes = True; t = m0.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'alb'; b = t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(a.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0])
    def mesh(name, p, n, f, a):
        me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel()); k = len(f); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype=np.int32)); me.update(); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.normals_split_custom_set_from_vertices(n.tolist())
        c = me.color_attributes.new('alb', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.hstack([a, np.ones((len(a), 1), np.float32)]).astype(np.float32).ravel()); c = me.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c; me.materials.append(m0); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    t0 = time.time(); ob = {'mesh': mesh('mesh', D['P'], D['N'], D['F'], D['A'])}; DR = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    for i, v in enumerate(J['vol']):
        st = v['s']; gd = np.stack(np.meshgrid(*[np.arange(k) for k in v['n']], indexing='ij'), -1).reshape(-1, 3) * st + np.array(v['o']); a = np.where(abs(DR[:, :1]) > .5, [[0, 1., 0]], [[1., 0, 0]]); b = np.cross(DR, a); tri = np.stack([-a - b, a - b, b], 1) * st * .004; p = (gd[:, None, None] + tri[None] + DR[None, :, None] * st * .004).reshape(-1, 3)
        q = mesh(f'air{i}', p, np.repeat(np.tile(DR, (len(gd), 1)), 3, 0).astype(np.float32), np.arange(len(p)).reshape(-1, 3), np.full((len(p), 3), .5)); ob[f'air{i}'] = q
        for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(q, k, False)
    LG = {}
    def put(g, L, e, p, aim): L.energy = e; o = bpy.data.objects.new(g, L); o.location = p; o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.hide_render = True; LG.setdefault(g, []).append(o)
    for l in J['lamps']:
        L = bpy.data.lights.new(l['g'], l['kind']); L.color = l['col']
        if l['kind'] == 'AREA': L.shape = 'RECTANGLE'; L.size, L.size_y = l['size']; e = l['L'] * math.pi * l['size'][0] * l['size'][1]           # L: how bright the panel itself is
        else: L.shadow_soft_size = l['r']; e = l['L'] * 4 * math.pi ** 2                                    # L: on a white wall one metre away
        if l['kind'] == 'SPOT': L.spot_size = l['cone']; L.spot_blend = .5
        put(l['g'], L, e, l['p'], l['aim'])
    S = J['par'].get('sun')
    if S: L = bpy.data.lights.new('g2', 'SUN'); q = max(S['e']); L.color = [x / q for x in S['e']]; L.angle = .02; put('g2', L, q * math.pi, (0, 0, 0), [-x for x in S['dir']])
    print('scene ready', round(time.time() - t0), 's', len(D['P']), sorted(LG), flush=True)
    for g in sorted(LG):
        if only and g not in only: continue
        t = time.time(); [setattr(o, 'hide_render', k != g) for k, v in LG.items() for o in v]; R = {}
        for q, o in ob.items():
            [setattr(x, 'hide_render', n != q and n != 'mesh') for n, x in ob.items()]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; n = len(o.data.vertices); cy.samples = spp * (2 if q != 'mesh' else 1)
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if g == 'g2' and S else {'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', margin=0); c = np.empty(n * 4, np.float32); o.data.color_attributes['bk'].data.foreach_get('color', c); R[q] = c.reshape(-1, 4)[:, :3].astype(np.float16)
        np.savez(RT / f'data/{h}/bk_{g}.npz', **R); print(g, round(time.time() - t), 's mean', {x: round(float(np.nanmean(y.astype(np.float32))), 4) for x, y in R.items()}, flush=True)
if arg and arg[0] == 'prep': [prep(h) for h in arg[1:]]
elif arg and arg[0] == 'run': run(arg[1], int(arg[2]), [a for x in arg[3:] if x.startswith('only=') for a in x[5:].split(',')], 'GPU' in arg)
