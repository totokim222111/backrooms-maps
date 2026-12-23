"""assets.py names... : TRELLIS files -> npz in metres, standing on z = 0, front to -y"""
import sys, os, numpy as np, rt; from PIL import Image
SIZE = dict(santa=('h', 2.02))
def fill(c, uv, F):
    """colours of the pieces spread over the unused parts of the picture, so that small versions of it stay clean"""
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt, binary_erosion
    h, w = c.shape[:2]; m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); T = (uv[F] * (w, h)).reshape(-1, 6)
    for t in T.tolist(): d.polygon(t, fill=255)
    m = np.asarray(m) > 0; e = binary_erosion(m); e = np.where(e.any(), e, m); i = distance_transform_edt(~e, return_distances=False, return_indices=True); return c[i[0], i[1]]
for n in sys.argv[1:] or SIZE:
    f = f'assets/{n}.glb'
    if not os.path.exists(f): continue
    v, nr, uv, F, m = rt.glb(f); lo, hi = v.min(0), v.max(0); ex = hi - lo; how, s = SIZE[n]; k = s / (ex[2] if how == 'h' else max(ex[0], ex[1])); v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k
    im = m.baseColorTexture.convert('RGB').resize((2048, 2048), Image.LANCZOS); mr = m.metallicRoughnessTexture; mr = mr.convert('RGB').resize((1024, 1024)) if mr is not None else Image.new('RGB', (1024, 1024), (255, 140, 0)); a = np.dstack([np.asarray(im)[::-1], np.full((2048, 2048), 255, 'u1')]); b = np.dstack([np.asarray(mr)[::-1], np.full((1024, 1024), 255, 'u1')])
    a[..., :3] = fill(a[..., :3], uv, F); b[..., :3] = fill(b[..., :3], uv, F)
    b[..., 2] = np.where(b[..., 1] > 128, 0, b[..., 2])
    np.savez(f'assets/{n}.npz', v=v.astype('f4'), n=nr.astype('f4'), u=uv.astype('f4'), i=F.astype('i4'), col=np.ascontiguousarray(a), mr=np.ascontiguousarray(b)); print(n, len(F), 'faces', (ex * k).round(2))
