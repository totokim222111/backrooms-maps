"""blender -b data/atrium.blend -P look.py -- name[,name]  [spp]     quick Cycles previews on the CPU -> edit/look_<name>.png"""
import bpy, sys, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); import light; from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; V = dict(
    corridor=((-18.5, -4.5, 5.45), (-9, -4.5, 5.2), 62, 1.), over=((-9.5, -4.6, 5.55), (2, 3.5, .2), 72, .6), gallery=((-10.8, -3., 5.5), (-10.6, -12, 5.0), 66, .8), stair=((-9.3, -11.1, 5.55), (-1, -10.9, .6), 72, .6), lobby=((-.6, -10.4, 1.6), (.2, 0, 1.7), 70, .6), case=((.0, -1.9, 1.62), (0, -.2, .75), 62, .6),
    up=((0, -.6, 1.6), (0, -9, 11.7), 80, .8), lounge=((-2.8, 3.2, 1.6), (.6, 9, .1), 70, .8), desk=((3.5, -5.5, 1.6), (11, -1.6, 1.4), 60, .8), south=((2, 2, 1.6), (-1, -16, 2.4), 70, .8), west=((-4, 1, 1.6), (-12, 3, 1.5), 66, .8), top=((0, -2, 26), (0, .5, 0), 60, .6), hole=((-10.6, -3., 5.5), (-12.4, -5.2, 5.3), 66, 1.2), hole2=((-14.2, -4.5, 5.5), (-9, -4.9, 5.2), 66, 1.2), doorz=((-10.3, -8.2, 5.3), (-12, -9.2, 4.8), 50, 1.2), model=((1.25, -1.7, 1.5), (0, -.1, .75), 50, 1.2), phones=((-9.6, 3.2, 1.6), (-12, 4.6, 1.5), 50, 1.2), read=((0.02, -1.12, 1.18), (.02, -.82, .55), 50, .8))
light.materials(); light.lamps(); light.cycles(int(A[1]) if len(A) > 1 else 24); sc = bpy.context.scene; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu = False; r = sc.render; r.resolution_x, r.resolution_y = 1120, 630; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
g = bpy.data.objects.get('lid.glass'); g.hide_render = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
for n in (A[0].split(',') if A[0] != 'all' else V):
    p, t, f, ex = V[n]; cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(f); sc.view_settings.exposure = ex; r.filepath = str(ROOT / f'edit/look_{n}.jpg'); bpy.ops.render.render(write_still=True); print('LOOK', n, flush=True)
