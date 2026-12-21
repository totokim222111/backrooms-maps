"""python bake.py prep   then   blender -b -P bake.py -- run spp [air] [only=h0,...]
light that reaches every point of the ship, path traced, one picture for each group of lamps
  h0 wall lamps and lamps under the balconies   h1 pool lamps   h2 h3 h4 chandeliers hanging straight, 35 to starboard, 35 to port   h5 office lamps of the second ship
  c0 corridors and cabin   s0 lounge and terrace   e0 lit windows on the outside"""
import sys, json, time, math, pathlib, numpy as np
RT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(RT)); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
from dim import *
SKIPL = ('emit', 'pane', 'roofglass', 'crystal', 'wine')
def prep():
    import mats, os; os.chdir(RT); D = np.load('data/geo.npz'); C = D['C'] / 255.; J = json.load(open('data/geo.json')); A = [mats.albedo(D['M'], C, y).astype(np.float32) for y in (0, 1)]
    for o in J['objects']:
        if o['look'] == 'emit': s = slice(o['v'][0], sum(o['v'])); e = (C[s][:, :3] * C[s][:, 3:4]).astype(np.float32); A[0][s] = e; A[1][s] = e
    np.savez('data/bake_in.npz', P=D['P'], N=D['N'], F=D['F'], A=A[0], B=A[1]); print('prepared', len(C))
def run(spp, only, part=''):
    import bpy; from mathutils import Vector
    D = np.load(RT / 'data/bake_in.npz'); J = json.load(open(RT / 'data/geo.json')); LI = json.load(open(RT / 'data/lights.json')); P, N, F, A, A2 = (D[k] for k in 'PNFAB'); OB = J['objects']; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; cy.device = 'GPU'
    cy.use_denoising = False; cy.max_bounces = cy.diffuse_bounces = 7; cy.glossy_bounces = 0; cy.transmission_bounces = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 8; cy.samples = spp; cy.use_adaptive_sampling = False; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    def mat(n, k, s=1.): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'alb'; b = t.nodes.new(k); t.links.new(a.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0]); k == 'ShaderNodeEmission' and setattr(b.inputs[1], 'default_value', s); return m
    STD, EMI = mat('std', 'ShaderNodeBsdfDiffuse'), mat('emit', 'ShaderNodeEmission', 5.)
    def mesh(name, p, n, f, a, m):
        me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.ravel()); k = len(f); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype=np.int32)); me.update(); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.normals_split_custom_set_from_vertices(n.tolist()); c = me.color_attributes.new('alb', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.hstack([a, np.ones((len(a), 1), np.float32)]).astype(np.float32).ravel()); c = me.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c; me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
    want = lambda t: not only or any(x.startswith(t) for x in only); t0 = time.time(); GR = {}
    for i, o in enumerate(OB):
        if o['zone'] in ('dyn', 'own') or o['move']: continue
        if o['look'] in SKIPL and not (o['zone'] == 'ext' and o['look'] == 'emit'): continue
        k = 'extlamp' if o['zone'] == 'ext' and o['look'] == 'emit' else 'troffer' if o['name'] == 'troffer' else o['zone']; GR.setdefault(k, []).append(i)
    json.dump(GR, open(RT / 'data/groups.json', 'w')); ob = {}; need = dict(hall='h', troffer='h5', cor='c', stern='s', ext='e', extlamp='e')
    for g, L_ in GR.items():
        if not want(need[g]) and not (g == 'troffer' and want('h')): continue
        S = [slice(OB[i]['v'][0], sum(OB[i]['v'])) for i in L_]; f = []; off = 0
        for i in L_: o = OB[i]; f.append(F[o['i'][0] // 3:sum(o['i']) // 3] - o['v'][0] + off); off += o['v'][1]
        yel = g in ('stern', 'troffer'); ob[g] = mesh(g, np.concatenate([P[s] for s in S]), np.concatenate([N[s] for s in S]), np.concatenate(f), np.concatenate([(A2 if yel else A)[s] for s in S]), EMI if g == 'extlamp' else STD); ob[g]['ix'] = 0
    G = dict(hall=((-21.5, .8, -4.2), 2.15, (21, 49, 18)), corS=((22.75, -4.45, 4.25), .7, (4, 127, 4)), corX=((-24.7, -4.45, 4.25), .7, (72, 4, 4)), corP=((-24.7, -4.45, 4.25), .7, (4, 93, 4)), cabin=((25.15, 44.4, 4.2), .7, (6, 7, 4)), stern=((-13.2, 105., 4.3), 1.65, (17, 20, 6))); DR = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); json.dump({k: [list(v[0]), v[1], list(v[2])] for k, v in G.items()}, open(RT / 'data/air.json', 'w'))
    for n, (o, st, c) in G.items():
        if not want(n[0]): continue
        gd = np.stack(np.meshgrid(*[np.arange(k) for k in c], indexing='ij'), -1).reshape(-1, 3) * st + np.array(o); a = np.where(abs(DR[:, :1]) > .5, [[0, 1., 0]], [[1., 0, 0]]); b = np.cross(DR, a); tri = np.stack([-a - b, a - b, b], 1) * st * .004; p = (gd[:, None, None] + tri[None] + DR[None, :, None] * st * .004).reshape(-1, 3); q = mesh('air/' + n, p.astype(np.float32), np.repeat(np.tile(DR, (len(gd), 1)), 3, 0).astype(np.float32), np.arange(len(p)).reshape(-1, 3), np.full((len(p), 3), .5), STD); ob['air/' + n] = q
        for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(q, k, False)
    # lamps. K: light on a white wall one metre away
    LG = {}
    def lampo(g, kind, p, K, col, r=.05, aim=None, cone=2.9, size=None):
        L = bpy.data.lights.new(g, kind); L.color = col; L.energy = K * 4 * math.pi ** 2 * (1. if kind != 'AREA' else .5)
        if kind == 'AREA': L.shape = 'RECTANGLE'; L.size, L.size_y = size
        else: L.shadow_soft_size = r
        if kind == 'SPOT': L.spot_size = cone; L.spot_blend = .5
        o = bpy.data.objects.new(g, L); o.location = p; o.rotation_euler = Vector(aim or (0, 0, -1)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.hide_render = True; LG.setdefault(g, []).append(o)
    W1, W2, CH, PC, OF = (1., .66, .34), (1., .70, .40), (1., .76, .48), (.42, 1., .90), (1., .93, .66)
    if want('h'):
        for x, y, z, _ in LI['wall']: lampo('h0', 'POINT', (x, y, z), .30, W1)
        for p in LI['down']: lampo('h0', 'SPOT', p, .55, W2, .08)
        for x, y, z, s in LI['pool']: lampo('h1', 'SPOT', (x, y, z), 3.2, PC, .12, (s, 0, 0), 2.8)
        for g, a in (('h2', 0.), ('h3', math.radians(35)), ('h4', -math.radians(35))):
            for y in CHY:
                for r, z, n in ((.88, .56, 3), (1.68, -.56, 5), (2.80, -1.84, 8), (1.68, -2.96, 5), (.72, -3.76, 3)):
                    for k in range(n): f = k * 6.2832 / n + r; q = np.array([r * math.cos(f), r * math.sin(f), z + .40 - ROD]); lampo(g, 'POINT', (q[0] * math.cos(a) - q[2] * math.sin(a), y + q[1], 34 + q[0] * math.sin(a) + q[2] * math.cos(a)), 1.05, CH, .09)
        for p in LI['troff']: lampo('h5', 'AREA', (p[0], p[1], p[2] - .02), 5.0, OF, size=(.74, 2.5))
    if want('c'): [lampo('c0', 'POINT', p, .85, (1., .74, .44), .09) for p in LI['cor']]; lampo('c0', 'POINT', LI['cabin'][0], .5, W1, .08)
    if want('s'): [lampo('s0', 'AREA', p, 1.5, OF, size=(1.2, .6)) for p in LI['lounge']]; [lampo('s0', 'SPOT', p, .8, W2, .08) for p in LI['terrace']]; lampo('s1', 'AREA', (0, 220, 44), 8200., OF, size=(260, 260))
    print('scene ready', round(time.time() - t0), 's', {k: len(v.data.vertices) for k, v in ob.items()}, flush=True)
    for tag, what, show in (('h0', ['hall', 'air/hall'], []), ('h1', ['hall', 'air/hall'], []), ('h2', ['hall', 'air/hall'], []), ('h3', ['hall', 'air/hall'], []), ('h4', ['hall', 'air/hall'], []), ('c0', ['cor', 'air/corS', 'air/corX', 'air/corP', 'air/cabin'], []), ('s0', ['stern', 'air/stern'], []), ('s1', ['stern', 'air/stern'], []), ('e0', ['ext'], ['extlamp']), ('h5', ['hall', 'troffer', 'air/hall'], ['troffer'])):
        if not want(tag): continue
        t = time.time(); [setattr(o, 'hide_render', o.name not in what + show) for o in ob.values()]; [setattr(o, 'hide_render', k != tag) for k, v in LG.items() for o in v]; R = {}
        if tag == 'h5': a = np.concatenate([A2[slice(OB[i]['v'][0], sum(OB[i]['v']))] for i in GR['hall']]); ob['hall'].data.color_attributes['alb'].data.foreach_set('color', np.hstack([a, np.ones((len(a), 1), np.float32)]).astype(np.float32).ravel()); ob['hall'].data.update()
        for q in what:
            if part and q.startswith('air/') != (part == 'air'): continue
            bpy.ops.object.select_all(action='DESELECT'); o = ob[q]; o.select_set(True); bpy.context.view_layer.objects.active = o; big = len(o.data.vertices); cy.samples = spp if big > 4e5 else spp * 2; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', margin=0); c = np.empty(big * 4, np.float32); o.data.color_attributes['bk'].data.foreach_get('color', c); R[q] = c.reshape(-1, 4)[:, :3].astype(np.float16)
        np.savez(RT / f"data/{'ba' if part == 'air' else 'bk'}_{tag}.npz", **{x.replace('/', '__'): y for x, y in R.items()}); print(tag, round(time.time() - t), 's', 'mean', {x: round(float(np.nanmean(y.astype(np.float32))), 5) for x, y in R.items()}, flush=True)
if arg and arg[0] == 'prep': prep()
elif arg and arg[0] == 'run': run(int(arg[1]), [a for x in arg[2:] if x.startswith('only=') for a in x[5:].split(',')], 'air' if 'air' in arg else 'mesh')
