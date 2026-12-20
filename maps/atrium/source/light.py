"""materials and lamps of the atrium for Cycles (preview and bake)"""
import bpy, math, json, pathlib, numpy as np
import dim
ROOT = pathlib.Path(__file__).resolve().parent; TEX = ROOT / 'tex'
WARM, WARM2, GLOBE, SKY = (1., .66, .36), (1., .72, .44), (1., .60, .29), (.62, .72, .86)
EMIT = dict(lamp1=(WARM, 26.), lamp2=(WARM2, 26.), lamp3=(GLOBE, 9.), lampdim=(WARM, 6.), lampoff=((1, .95, .85), .0), exitsign=((1, 1, 1), 1.6), indicator=((1, 1, 1), 1.4))
PLAIN = dict(plastic=((.9, .9, .9), .34, 0), bark=((.16, .115, .06), .9, 0), lampoff=((.62, .56, .46), .5, 0), glass=((.5, .6, .6), .05, 0))
GROUP = {'lamp1': 1, 'lampdim': 1, 'lamp2': 2, 'lamp3': 3, 'exitsign': 1, 'indicator': 2}
def img(n, srgb): p = str(TEX / n); i = bpy.data.images.get(n) or bpy.data.images.load(p); i.name = n; i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
def materials(emission=True):
    for m in bpy.data.materials:
        k = m.name; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv0'; vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Color'
        if k in EMIT and k not in ('exitsign', 'indicator'):
            c, s = EMIT[k]
            if k == 'lampoff': b.inputs['Base Color'].default_value = (*PLAIN[k][0], 1); continue
            e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s if emission else 0; L(e.outputs[0], out.inputs[0]); continue
        if k in PLAIN: c, r, me = PLAIN[k]; mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[0].default_value = c; L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = r; continue
        t = 'signs' if k in ('exitsign', 'indicator') else k; c = N('ShaderNodeTexImage'); c.image = img(t + '_color.jpg', 1); o = N('ShaderNodeTexImage'); o.image = img(t + '_orm.jpg', 0); n = N('ShaderNodeTexImage'); n.image = img(t + '_normal.png', 0); [L(uv.outputs[0], x.inputs[0]) for x in (c, o, n)]
        mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L(c.outputs[0], mx.inputs[0]); L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color']); sp = N('ShaderNodeSeparateColor'); L(o.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic']); nm = N('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; L(n.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
        if k in EMIT: L(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = EMIT[k][1]
def lamps():
    """real light sources, one collection per group; the visible lamp meshes do not light the bake"""
    sc = bpy.context.scene; out = {g: [] for g in range(4)}; col = json.load(open(ROOT / 'data/collision.json'))
    def add(kind, g, loc, power, color, rot=(0, 0, 0), **k):
        l = bpy.data.lights.new('L', kind); l.energy = power; l.color = color; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new('L', l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); o.visible_camera = False; out[g].append(o); return o
    for kind, x, y, z, g, lv in dim.lamps():
        if lv <= 0: continue
        if kind == 'can': add('AREA', g, (x, y, z - .004), 46 * lv, WARM if g == 1 else WARM2, shape='DISK', size=.17, spread=math.radians(122))
        if kind == 'cor': add('AREA', g, (x, y, z - .06), 26 * lv, WARM, shape='SQUARE', size=.54, spread=math.radians(170))
        if kind == 'globe': add('POINT', g, (x, y, z), 34 * lv, GLOBE, shadow_soft_size=.185)            # a little larger than the glass, or the glass would keep the light in
    for x, y, z, nx, ny, on in col['sconces']:
        if not on: continue
        add('AREA', 1, (x, y, z - .155), 7.5, WARM, shape='DISK', size=.09, spread=math.radians(105)); add('AREA', 1, (x, y, z + .155), 7.5, WARM, (math.pi, 0, 0), shape='DISK', size=.09, spread=math.radians(105))
    for y in (-4.9, .5): add('POINT', 2, (dim.WX - 2.27, y, 1.40), 7, WARM2, shadow_soft_size=.03)
    add('AREA', 0, (0, 0, dim.ZL + 3.5), 420., SKY, shape='RECTANGLE', size=2 * dim.OX, size_y=2 * dim.OY, spread=math.radians(150))
    for o in bpy.data.objects:
        if o.name == 'lid.globes' or o.name.startswith('lid.glass'): o.visible_shadow = False
    return out
def cycles(spp, dev='CPU', threads=26):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = dev; c.samples = spp; c.use_adaptive_sampling = False; c.max_bounces = 7; c.diffuse_bounces = 6; c.glossy_bounces = 2; c.transmission_bounces = 2; c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.view_settings.view_transform = 'AgX'
