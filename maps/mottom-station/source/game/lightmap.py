"""python game/lightmap.py  -- game/tmp/light.npy -> lightmap.png (sRGB, 8 bit, with a multiplier) and lightmap.exr (linear, half float).
Fills the gaps between tiles, removes sampling noise in log space, keeps contact shadows."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, json, numpy as np
a = np.load('game/tmp/light.npy').astype('f4')[::-1]; rgb, m = a[..., :3].copy(), (a[..., 3] > .5).astype('f4'); h, w = m.shape; rgb[m < .5] = 0; hot = cv2.medianBlur(rgb.mean(2), 5); bad = (rgb.mean(2) > 2.5 * hot + .02) & (m > .5); m[bad] = 0; rgb[bad] = 0; print('covered', m.mean(), 'fireflies', int(bad.sum()))
P = [(rgb, m)]                                                              # push-pull: every empty texel takes the nearest light
while min(P[-1][1].shape) > 4: c, k = P[-1]; hh, ww = k.shape; P.append((cv2.resize(c, (ww // 2, hh // 2), interpolation=cv2.INTER_AREA), cv2.resize(k, (ww // 2, hh // 2), interpolation=cv2.INTER_AREA)))
c, k = P[-1]; f = c / np.maximum(k, 1e-6)[..., None]
for c, k in P[-2::-1]: up = cv2.resize(f, k.shape[::-1], interpolation=cv2.INTER_LINEAR); f = np.where(k[..., None] > .02, c / np.maximum(k, 1e-6)[..., None], up)
import subprocess; B = os.environ.get('BLENDER', 'blender'); cv2.imwrite('game/tmp/lm_in.exr', f[..., ::-1].astype('f4')); r = subprocess.run([B, '-b', '--factory-startup', '-t', '16', '-P', 'game/oidn.py', '--', 'game/tmp/lm_in.exr', 'game/tmp/lm_out.exr'], capture_output=True, text=True, errors='replace'); print([l for l in r.stdout.splitlines() if 'WROTE' in l or 'rror' in l])
q = cv2.imread('game/tmp/lm_out.exr', -1)[..., 2::-1]; print('noise removed (stops, rms)', float((np.log2(f + 1e-3) - np.log2(np.maximum(q, 0) + 1e-3)).std())); f = np.maximum(q, 0)
s = float(np.percentile(f, 99.97)); g = np.random.default_rng(2); v = np.clip(f / s, 0, 1); v = np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055); O = 'game/out/lightmap'; cv2.imwrite(O + '.png', np.clip(v[..., ::-1] * 255 + g.random(v.shape[:2] + (1,)) - .5 + .5, 0, 255).astype('u1'), [cv2.IMWRITE_PNG_COMPRESSION, 9]); cv2.imwrite(O + '.exr', f[..., ::-1].astype('f4'), [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_PIZ])
json.dump(dict(scale=s, mean=float(f.mean())), open(O + '.json', 'w')); print('scale', s, 'mean', f.mean((0, 1)), [round(os.path.getsize(O + e) / 1e6, 1) for e in ('.png', '.exr')]); cv2.imwrite('game/tmp/lm.jpg', cv2.resize((np.clip(v[..., ::-1], 0, 1) * 255).astype('u1'), (2048, 1024), interpolation=cv2.INTER_AREA))
