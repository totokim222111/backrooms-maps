"""python gamekit/lightmap.py IN.npy OUT_PREFIX : baked light -> OUT.png (sRGB, with a multiplier), OUT.exr (linear, half float), OUT.json.
Fills the gaps between charts and removes sampling noise (Open Image Denoise in Blender), keeps contact shadows."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, json, sys, subprocess, pathlib, numpy as np
from scipy.ndimage import distance_transform_edt
src, O = sys.argv[1:3]; HERE = pathlib.Path(__file__).resolve().parent; B = os.environ.get('BLENDER', 'blender')
a = np.load(src).astype('f4')[::-1]; rgb, m = a[..., :3].copy(), (a[..., 3] > .5).astype('f4'); rgb[m < .5] = 0
hot = cv2.medianBlur(rgb.mean(2), 5); bad = (rgb.mean(2) > 2.5 * hot + .02) & (m > .5) & (hot > 0); m[bad] = 0; rgb[bad] = 0
near = lambda x: x[tuple(distance_transform_edt(m < .5, return_distances=False, return_indices=True))]      # afterwards every empty texel takes the light of the nearest chart, so that no chart bleeds into its neighbour
P = [(rgb, m)]                                                              # push-pull for the denoiser: every empty texel takes a smooth mean of what is around it
while min(P[-1][1].shape) > 4: c, k = P[-1]; h, w = k.shape; P.append((cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.resize(k, (w // 2, h // 2), interpolation=cv2.INTER_AREA)))
c, k = P[-1]; f = c / np.maximum(k, 1e-6)[..., None]
for c, k in P[-2::-1]: up = cv2.resize(f, k.shape[::-1], interpolation=cv2.INTER_LINEAR); f = np.where(k[..., None] > .02, c / np.maximum(k, 1e-6)[..., None], up)
t, q = O + '_in.exr', O + '_dn.exr'; cv2.imwrite(t, f[..., ::-1].astype('f4')); r = subprocess.run([B, '-b', '--factory-startup', '-t', '8', '-P', str(HERE / 'oidn.py'), '--', t, q], capture_output=True, text=True, errors='replace')
if not os.path.exists(q): print(r.stdout[-1500:], r.stderr[-1500:]); sys.exit(1)
d = np.maximum(cv2.imread(q, -1)[..., 2::-1], 0); noise = float((np.log2(f + 1e-3) - np.log2(d + 1e-3)).std()); f = near(d); os.remove(t); os.remove(q); dirt = src[:-4] + '_grime.npy'
if os.path.exists(dirt): f = near(f * np.load(dirt).astype('f4')[::-1][..., None] if np.load(dirt).ndim == 2 else f * np.load(dirt).astype('f4')[::-1])      # large stains
s = min(float(np.percentile(f[m > .5], 99.95)), float(os.environ.get('CAP', 1e9))); g = np.random.default_rng(2); v = np.clip(f / s, 0, 1); v = np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055)
cv2.imwrite(O + '.png', np.clip(v[..., ::-1] * 255 + g.random(v.shape[:2] + (1,)), 0, 255).astype('u1'), [cv2.IMWRITE_PNG_COMPRESSION, 9]); cv2.imwrite(O + '.exr', f[..., ::-1].astype('f4'), [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_PIZ])
L = f[m > .5] @ np.float32([.2126, .7152, .0722]); json.dump(dict(scale=s, median=float(np.median(L)), p90=float(np.percentile(L, 90)), noise=noise), open(O + '.json', 'w'))
print('LM', os.path.basename(O), 'scale', round(s, 3), 'median', round(float(np.median(L)), 4), 'noise', round(noise, 3), 'covered', round(float(m.mean()), 3), [round(os.path.getsize(O + e) / 1e6, 1) for e in ('.png', '.exr')])
