"""the shared pictures of the map, at game size, from the picture stack of the film: <name>_color.jpg, _normal.jpg, _orm.jpg (R hollows, G roughness, B metal = 0)"""
import json, numpy as np, cv2, sys; from packs import *; from rooms import ROOMS; OUT = MAP / 'textures'; OUT.mkdir(parents=True, exist_ok=True); P = SHOOT / 'web/pack'; n = 2048
PIECES = sorted({r['piece'] for r in ROOMS.values()} | {'C'}); LAY = MATERIALS['layers']; USED = {m['layer'] for X in PIECES for m in json.load(open(P / X / 'pack.json'))['mats']} if len(sys.argv) < 2 else set(map(int, sys.argv[1:]))
K = {}
for X in PIECES:
    for m in json.load(open(P / X / 'pack.json'))['mats']: K[m['layer']] = np.maximum(K.get(m['layer'], np.zeros(3)), m['col'])
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
tot = 0; gain = {}
for l in sorted(USED):
    c = np.fromfile(P / 'color.bin', 'u1', n * n * 4, offset=l * n * n * 4).reshape(n, n, 4); q = np.fromfile(P / 'normal.bin', 'u1', n * n * 4, offset=l * n * n * 4).reshape(n, n, 4)
    S = 1024; r = lambda a: cv2.resize(a.astype(np.float32), (S, S), interpolation=cv2.INTER_AREA); C = r(lin(c[..., :3] / 255.)) ; C = np.minimum(C * K[l], 1e9); g = max(1e-6, float(np.percentile(C, 99.7))); g = max(g, 1.) if g > 1 else 1.; gain[LAY[l]] = g; C = srgb(np.clip(C / g, 0, 1)); N = r(q[..., :2] / 127.5 - 1); z = np.sqrt(np.clip(1 - (N ** 2).sum(2), .05, 1)); N = np.dstack([N[..., 0], N[..., 1], z]); N /= np.linalg.norm(N, axis=2, keepdims=True); N[..., 1] *= -1;      # green points to the top of the picture, as the glTF format wants it
    o = r(q[..., 3] / 255.); ro = r(c[..., 3] / 255.)
    for k, a, Q in (('color', C, 86), ('normal', N * .5 + .5, 88), ('orm', np.dstack([o, ro, 0 * o]), 82)): f = OUT / f'{LAY[l]}_{k}.jpg'; cv2.imwrite(str(f), np.round(a[..., ::-1] * 255).astype('u1'), [cv2.IMWRITE_JPEG_QUALITY, Q]); tot += f.stat().st_size
print({k: round(v, 2) for k, v in gain.items()}, f'{tot / 1e6:.1f} MB'); json.dump(dict(layers=LAY, gain={**MATERIALS['gain'], **gain}, mats=json.load(open(P / 'C/pack.json'))['mats']), open(TOOLS / 'materials.json', 'w'), indent=0)
