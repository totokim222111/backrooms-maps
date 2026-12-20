"""Poly Haven (CC0) scans used by the station. `list` prints sizes, `fetch` downloads with md5 checks."""
import json, sys, hashlib, urllib.request, concurrent.futures as cf
from pathlib import Path
R = Path(__file__).resolve().parents[1] / 'assets'
UA = {'User-Agent': 'asset-import/1.0'}
TEX = {'tarred_gravel': '4k', 'asphalt_02': '4k', 'brushed_concrete': '4k', 'concrete_floor_worn_001': '4k', 'concrete_wall_006': '4k', 'gravel_stones': '4k',
       'granite_tile_04': '2k', 'damaged_plaster': '2k', 'peeling_painted_wall': '2k', 'rust_coarse_01': '2k', 'rusty_metal_02': '2k', 'rusty_metal_04': '2k', 'green_metal_rust': '2k'}
MAPS = {'Diffuse': 'jpg', 'Rough': 'jpg', 'nor_gl': 'jpg', 'Displacement': 'png'}
MOD = {k: '2k' for k in 'security_camera_01 metal_trash_can power_box_01 utility_box_01 fire_alarm WetFloorSign_01 industrial_caged_sconce cardboard_box_01 trashbag plastic_broom vintage_suitcase modular_industrial_pipes_01 modular_electric_cables hand_truck'.split()}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def plan():
    out = []
    def one(k):
        f = json.loads(get(f'https://api.polyhaven.com/files/{k}')); r = []
        if k in TEX:
            for m, ext in MAPS.items():
                m2 = next((x for x in f if x.lower() == m.lower()), None)
                if not m2: continue
                d = f[m2][TEX[k]]; e = ext if ext in d else 'jpg'; r.append((k, f'tex/{k}/{m}.{e}', d[e]))
        else:
            g = f['gltf'][MOD[k]]['gltf']; r.append((k, f'mod/{k}/{k}.gltf', g)); r += [(k, f'mod/{k}/{p}', v) for p, v in g['include'].items()]
        return r
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, [*TEX, *MOD]): out += r
    return out
def main():
    P = plan(); tot = {}
    for k, p, v in P: tot[k] = tot.get(k, 0) + v['size']
    if sys.argv[1:] == ['list']:
        for k, s in tot.items(): print(f'{k:32s}{s/1e6:8.1f} MB')
        print(len(P), 'files', round(sum(tot.values()) / 1e6), 'MB'); return
    def one(x):
        k, p, v = x; q = (R / p).resolve(); assert str(q).startswith(str(R.resolve())); 
        if q.exists() and hashlib.md5(q.read_bytes()).hexdigest() == v['md5']: return
        b = get(v['url']); assert v['url'].startswith('https://dl.polyhaven.org/') and hashlib.md5(b).hexdigest() == v['md5'], p
        q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(b)
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, P))
    (R / 'SOURCES.json').write_text(json.dumps([{'asset': k, 'file': p, 'url': v['url'], 'md5': v['md5'], 'license': 'CC0-1.0'} for k, p, v in P], indent=1)); print('ok', len(P))
main()
