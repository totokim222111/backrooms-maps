"""python gamekit/package.py MAP [MAP ...] : turns the raw light into lightmaps and collects everything from build/MAP into maps/MAP"""
import sys, json, os, shutil, subprocess, pathlib
H = pathlib.Path(__file__).resolve().parent; BUILD, REPO = H.parent / 'build', H.parent / 'maps'
for n in sys.argv[1:]:
    T, O, D = BUILD / n / 'tmp', BUILD / n / 'out', REPO / n; info = json.load(open(T / 'info.json')); s = json.load(open(T / 'scene_part.json')); glb = [p.stem for p in O.glob('*.glb') if not p.stem.endswith('_collision')]; assert len(glb) == 1, glb; files = dict(map=glb[0] + '.glb', collision=glb[0] + '_collision.glb'); sheets = []; D.mkdir(exist_ok=True)
    for f in sorted(f for f in T.glob('*.npy') if not f.stem.endswith('_grime')):
        o = O / f.stem
        if not o.with_suffix('.json').exists() or o.with_suffix('.json').stat().st_mtime < f.stat().st_mtime: subprocess.run([sys.executable, str(H / 'lightmap.py'), str(f), str(o)], check=True, env=os.environ | dict(CAP=str(7 / s['exposure'])))      # what is brighter than that is white on any screen
        sheets.append((f.stem, json.load(open(o.with_suffix('.json')))))
    q = s.pop('sheets', None); L = dict(sheets)
    if q: files['lightmaps'] = [dict(file=k + '.png', exr=k + '.exr', scale=round(L[k]['scale'], 5), nodes=v) for k, v in q.items()]
    else: files['lightmap'] = 'lightmap.png'; s['lightmap_scale'] = round(L['lightmap']['scale'], 5)
    s.setdefault('reference_light', round(max(v['median'] for v in L.values()), 4)); mv = {k: {a: b for a, b in v.items()} for k, v in info['movers'].items()}; S = dict(title=s.pop('title'), files=files, units='metres', up='Y (glTF)', note='Blender x, y, z -> glTF x, z, -y. ' + s.pop('note', ''))
    if mv: S['movers'] = mv
    S |= s; S['triangles'] = info['triangles']; S['lamps'] = info['lights']; json.dump(S, open(D / 'scene.json', 'w', newline='\n'), indent=1)
    for p in ('props', 'textures'):
        shutil.rmtree(D / p, ignore_errors=True); (D / p).mkdir(); [shutil.copyfile(f, D / p / f.name) for f in (O / p).iterdir()]
        if not any((D / p).iterdir()): (D / p).rmdir()
    for f in [files['map'], files['collision']] + [k + e for k, _ in sheets for e in ('.png', '.exr')]: shutil.copyfile(O / f, D / f)
    F = [f for f in D.rglob('*') if f.is_file()]; print(n, len(F), 'files', round(sum(f.stat().st_size for f in F) / 1e6, 1), 'MB, largest', max((round(f.stat().st_size / 1e6, 1), f.name) for f in F), 'triangles', info['triangles'], 'collision', info['collision'], 'reference', S['reference_light'])
