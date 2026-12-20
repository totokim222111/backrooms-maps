"""blender -b data/fifth.blend -P look.py -- name[,name]  [spp]     quick Cycles previews on the CPU -> edit/look_<name>.jpg"""
import bpy, sys, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ROOT)); import light, dim; from mathutils import Vector
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
A = sys.argv[sys.argv.index('--') + 1:]; Z = dim.Z_E; V = dict(start=((1.5, 0, 1.6), (20, 0, 1.45), 74, -.4), b=((19.5, -2.5, 1.6), (19.5, -20, 1.4), 74, -.4), hall=((17, -28.2, 1.6), (15.2, -50, 3.), 78, -.4), red=((-1.5, -21.8, 1.6), (-1.5, -13, 1.4), 78, .0), redc=((-2.2, -19.6, 1.6), (-5.6, -17.5, .7), 70, .6), blue=((-1.5, -12., 1.6), (-1.5, -3, 1.4), 78, .6), e=((-1.2, .3, Z + 1.6), (9, 0, Z + 1.3), 74, .6), top=((9, -68, 62), (9, -67.9, 0), 78, .0), tile=((2.0, .2, Z + 1.6), (4.6, -.6, Z + 2.6), 74, 1.), clock=((18.4, .2, 1.6), (21, 0, 1.9), 50, -.4))
light.materials(); light.lamps(); light.ghost(); light.cycles(int(A[1]) if len(A) > 1 else 32); sc = bpy.context.scene; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu = False; r = sc.render; r.resolution_x, r.resolution_y = 960, 540; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name == 'r.glass': o.hide_render = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; cam.data.clip_end = 400
for n in (A[0].split(',') if A[0] != 'all' else V):
    p, t, f, ex = V[n]; cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(f); sc.view_settings.exposure = ex - 2.; r.filepath = str(ROOT / f'edit/look_{n}.jpg'); bpy.ops.render.render(write_still=True); print('LOOK', n, flush=True)
