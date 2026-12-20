"""read an image inside Blender without OpenCV: float array, row 0 at the top, raw values."""
import bpy, numpy as np
def read(p):
    im = bpy.data.images.load(str(p), check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); return a
