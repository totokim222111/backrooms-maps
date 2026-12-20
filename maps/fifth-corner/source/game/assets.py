"""python game/assets.py      game textures and light maps -> game/out/{textures,lightmap_*.png,lightmap_*.exr,lightmaps/*.exr}, game/tmp/vl.npz
Four lamp groups were baked apart: yellow, red, blue and what shines in through the fifth corner. lightmap_* is their sum, lightmaps/ holds them one by one.
Noise is removed with the OpenImageDenoise that ships with Blender: set BLENDER to the Blender program."""
import os, sys, json, ctypes, pathlib, shutil; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]; D, O, T = R / 'data', R / 'game/out', R / 'game/tmp'; [p.mkdir(parents=True, exist_ok=True) for p in (O / 'textures', O / 'lightmaps', O / 'props', T)]; SHEET = dict(corr='corridors', hall='hall')
RED, BLUE, LATT = np.float32((1., .22, .10)), np.float32((.16, .42, 1.)), np.float32((1., .80, .46))                          # the same colours as in light.py
def oidn(threads=12):
    b = os.environ.get('BLENDER') or shutil.which('blender') or sys.exit('set BLENDER to the Blender program'); dll = next(pathlib.Path(b).resolve().parent.rglob('*OpenImageDenoise.dll')); os.add_dll_directory(str(dll.parent)); os.environ['PATH'] = f"{dll.parent};{os.environ['PATH']}"; L = ctypes.CDLL(str(dll)); P = ctypes.c_void_p
    for n, r in (('oidnNewDevice', P), ('oidnNewFilter', P), ('oidnGetDeviceError', ctypes.c_int)): getattr(L, n).restype = r
    L.oidnNewFilter.argtypes = [P, ctypes.c_char_p]; L.oidnSetSharedFilterImage.argtypes = [P, ctypes.c_char_p, P, ctypes.c_int] + [ctypes.c_size_t] * 5; L.oidnSetFilterBool.argtypes = [P, ctypes.c_char_p, ctypes.c_bool]; L.oidnSetDeviceInt.argtypes = [P, ctypes.c_char_p, ctypes.c_int]
    for n in ('oidnCommitDevice', 'oidnCommitFilter', 'oidnExecuteFilter', 'oidnReleaseFilter'): getattr(L, n).argtypes = [P]
    L.oidnGetDeviceError.argtypes = [P, ctypes.POINTER(ctypes.c_char_p)]; dev = L.oidnNewDevice(1); L.oidnSetDeviceInt(dev, b'numThreads', threads); L.oidnCommitDevice(dev)
    def run(a):
        a = np.ascontiguousarray(a, np.float32); o = np.empty_like(a); h, w = a.shape[:2]; f = L.oidnNewFilter(dev, b'RT'); L.oidnSetFilterBool(f, b'hdr', True); L.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, 3, w, h, 0, 0, 0); L.oidnSetSharedFilterImage(f, b'output', o.ctypes.data, 3, w, h, 0, 0, 0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = ctypes.c_char_p(); c = L.oidnGetDeviceError(dev, ctypes.byref(e)); L.oidnReleaseFilter(f)
        if c: raise RuntimeError(e.value)
        return o
    return run
def fill(a, m):
    """grow the islands outwards so that neither the filter nor the mip maps see black gaps"""
    a = a * m[..., None]; pyr = [(a, m.astype(np.float32))]
    while min(pyr[-1][0].shape[:2]) > 8: x, v = pyr[-1]; pyr.append(tuple(cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for q in (x, v)))
    up = pyr[-1][0] / np.maximum(pyr[-1][1], 1e-6)[..., None]
    for x, v in pyr[-2::-1]: up = cv2.resize(up, x.shape[1::-1], interpolation=cv2.INTER_LINEAR); k = np.minimum(v, 1)[..., None]; up = np.where(k > 0, x / np.maximum(v, 1e-6)[..., None] * k + up * (1 - k), up)
    return up
def exr(p, a): assert cv2.imwrite(str(p), a[..., ::-1].astype(np.float32), [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_PIZ]); return round(p.stat().st_size / 1e6, 1)
for f in sorted((R / 'tex').iterdir()):
    n = f.stem
    if n.endswith('_normal'): i = cv2.imread(str(f)); assert cv2.imwrite(str(O / 'textures' / f'{n}.jpg'), i, [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    elif n.endswith(('_color', '_orm')): shutil.copyfile(f, O / 'textures' / f.name)
dn = oidn(); scales = {}; small = lambda a: cv2.resize(a, (2048, 2048), interpolation=cv2.INTER_AREA)
for sh, nm in SHEET.items():
    if not (D / f'yellow_{sh}.npy').exists(): print('not baked yet:', sh); continue
    a = np.load(D / f'dirt_{sh}.npy').astype(np.float32); d = fill(np.nan_to_num(a[..., :3]), a[..., 3] > 0)[..., 1:2]; d = cv2.bilateralFilter(d, 5, .1, 2)[..., None]; tint = 1 + (np.array([.50, .43, .34], np.float32) - 1) * np.clip(d * .85, 0, 1)          # grime is drawn into the light, so that the tiling textures stay clean
    a = np.load(D / f'yellow_{sh}.npy').astype(np.float32); m = a[..., 3] > 0; q = fill(np.clip(np.nan_to_num(a[..., :3], posinf=0, neginf=0), 0, 60), m); q = np.maximum(fill(dn(q), m), 0); G = {'yellow': q * tint}
    if (D / f'mix_{sh}.npy').exists():
        a = np.load(D / f'mix_{sh}.npy').astype(np.float32); m = a[..., 3] > 0; q = fill(np.clip(np.nan_to_num(a[..., :3], posinf=0, neginf=0), 0, 60), m); q = np.stack([dn(np.repeat(q[..., c:c + 1], 3, 2))[..., 0] for c in range(3)], -1); q = np.maximum(fill(q, m), 0); q = cv2.resize(q, tint.shape[1::-1], interpolation=cv2.INTER_LINEAR)
        for c, (g, col) in enumerate((('red', RED), ('fifth_corner', LATT), ('blue', BLUE))): G[g] = q[..., c:c + 1] * col * tint
    tot = sum(G.values()); [print(nm, g, x.mean((0, 1)).round(4), exr(O / 'lightmaps' / f'{nm}_{g}.exr', small(x)), 'MB', flush=True) for g, x in G.items()]
    s = float(np.percentile(tot, 99.9)); v = np.clip(tot / s, 0, 1); v = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055); r = np.random.default_rng(2).random(v.shape[:2] + (1,), np.float32); assert cv2.imwrite(str(O / f'lightmap_{nm}.png'), np.clip(v[..., ::-1] * 255 + r, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9]); scales[nm] = s
    print(nm, 'scale', round(s, 3), 'exr', exr(O / f'lightmap_{nm}.exr', tot), 'MB, png', round((O / f'lightmap_{nm}.png').stat().st_size / 1e6, 1), 'MB', flush=True)
json.dump(scales, open(T / 'lightmap.json', 'w')); z = [np.load(D / f'{k}_vert.npz') for k in ('yellow', 'mix')]; i = [np.argsort(q['src']) for q in z]; src = z[0]['src'][i[0]]; assert all((q['src'][j] == src).all() for q, j in zip(z, i)); y, x = (np.clip(np.nan_to_num(q['lit'][j][:, :3]), 0, 60) for q, j in zip(z, i)); lit = y + x[:, :1] * RED + x[:, 1:2] * LATT + x[:, 2:3] * BLUE; np.savez(T / 'vl.npz', src=src, lit=lit.astype(np.float32)); print('vertex light', lit.shape, lit.mean(0).round(3))
