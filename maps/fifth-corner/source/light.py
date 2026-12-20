"""materials and lamps of The Fifth Corner for Cycles (preview and bake)"""
import bpy, math, json, pathlib, numpy as np
import dim
ROOT = pathlib.Path(__file__).resolve().parent; TEX = ROOT / 'tex'
TUBE = (1., .925, .72); RED, BLUE = (1., .22, .10), (.16, .42, 1.); LATT = (1., .80, .46); AREA = .56 * 1.16; WATT = 60.; RAD = WATT / math.pi / AREA                # radiance of a lens
PLAIN = dict(enamel=((.70, .67, .57), .42, 0), vinyl=((.16, .115, .055), .46, 0), cream=((.60, .54, .37), .40, 0), black=((.018, .017, .016), .5, 0), plastic=((.50, .44, .31), .36, 0), glass=((.5, .6, .6), .05, 0), lensoff=((.55, .52, .44), .35, 0))
EMIT = dict(lens=(TUBE, RAD), lensred=(RED, RAD), lensblue=(BLUE, RAD), lensup=(TUBE, RAD * .30))
def img(n, srgb): p = str(TEX / n); i = bpy.data.images.get(n) or bpy.data.images.load(p); i.name = n; i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
def materials(emission=True):
    for m in bpy.data.materials:
        k = m.name; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0]); uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv0'; vc = N('ShaderNodeVertexColor'); vc.layer_name = 'Color'
        if k in EMIT: c, s = EMIT[k]; e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s if emission else 0; L(e.outputs[0], out.inputs[0]); continue
        if k in PLAIN: c, r, me = PLAIN[k]; mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[0].default_value = c; L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = r; continue
        c = N('ShaderNodeTexImage'); c.image = img(k + '_color.jpg', 1); o = N('ShaderNodeTexImage'); o.image = img(k + '_orm.jpg', 0); n = N('ShaderNodeTexImage'); n.image = img(k + '_normal.png', 0); [L(uv.outputs[0], x.inputs[0]) for x in (c, o, n)]
        mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L(c.outputs[0], mx.inputs[0]); L(vc.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color']); sp = N('ShaderNodeSeparateColor'); L(o.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Metallic']); nm = N('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; L(n.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
def lamps(pure=False):
    """group 0: the yellow lamps. 1 red, 2 blue, 3 what comes in through the fifth corner.  pure: groups 1..3 as plain R, B, G so that one bake keeps them apart"""
    sc = bpy.context.scene; out = {g: [] for g in range(4)}; L = json.load(open(ROOT / 'data/lamps.json'))['lamps']
    def add(g, loc, power, color, rot, sx, sy, spread): l = bpy.data.lights.new('L', 'AREA'); l.energy = power; l.color = color; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.spread = math.radians(spread); o = bpy.data.objects.new('L', l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); o.visible_camera = False; out[g].append(o)
    col = {0: TUBE, 1: (1, 0, 0) if pure else RED, 2: (0, 0, 1) if pure else BLUE, 3: (0, 1, 0) if pure else LATT}
    for x, y, z, ax, g, lv in L:
        if lv == 0: continue
        r = (math.pi if lv < 0 else 0, 0, math.pi / 2 if ax == 'x' else 0); add(g, (x, y, z + (.012 if lv < 0 else -.012)), WATT * abs(lv), col[g], r, .56, 1.16, 165)
        if g == 2: add(2, (x, y, z - .012 + dim.Z_E), WATT, col[2], r, .56, 1.16, 165)                                # the blue half shines into the changed corridor as well
    add(3, (7.5, dim.STUB + .05, dim.Z_E + 1.5), 150., col[3], (-math.pi / 2, 0, 0), 2.9, 2.9, 150); return out
def ghost():
    """the room once more beside the changed corridor, only there to pass its light on"""
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('r.') and o.name != 'r.glass']: c = bpy.data.objects.new('ghost.' + o.name, o.data); c.location = (0, 0, dim.Z_E); bpy.context.scene.collection.objects.link(c)
def cycles(spp, dev='CPU', threads=26):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = dev; c.samples = spp; c.use_adaptive_sampling = False; c.max_bounces = 10; c.diffuse_bounces = 9; c.glossy_bounces = 2; c.transmission_bounces = 2; c.sample_clamp_indirect = 10; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; sc.view_settings.view_transform = 'AgX'
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[-1] in ('lens', 'glass'): o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
