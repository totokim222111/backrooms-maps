import bpy, math, sys
O = 'work/sky/'
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 4; S.cycles.use_denoising = False; S.render.threads_mode = 'FIXED'; S.render.threads = 6
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c = bpy.data.cameras.new('c'); c.type = 'PANO'
try: c.panorama_type = 'EQUIRECTANGULAR'
except Exception: c.cycles.panorama_type = 'EQUIRECTANGULAR'
o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, 0)
S.render.resolution_x, S.render.resolution_y = 2048, 1024; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '32'
w = S.world or bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes; k = n.new('ShaderNodeTexSky'); print([i.identifier for i in k.bl_rna.properties['sky_type'].enum_items])
for t in ('MULTIPLE_SCATTERING', 'NISHITA'):
    try: k.sky_type = t; print('sky', t); break
    except Exception as e: print(e)
k.sun_disc = False; k.sun_rotation = 0.
for a in ('aerosol_density', 'dust_density'):
    if hasattr(k, a): setattr(k, a, 1.6)
w.node_tree.links.new(k.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = 1.
for e in (10, 6, 3.5, 2, 1, 0, -2, -4.5, -8): k.sun_elevation = math.radians(e); S.render.filepath = O + f'sky_{e:+05.1f}.exr'; bpy.ops.render.render(write_still=True); print('done', e, flush=True)
