"""python game/package.py <repo map folder>  -- collects the shipped files and completes scene.json."""
import sys, json, shutil, math, os, glob; from pathlib import Path
sys.path.insert(0, '.'); O = Path('game/out'); D = Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True); (D / 'props').mkdir(exist_ok=True); (D / 'textures').mkdir(exist_ok=True)
s = json.load(open(O / 'scene.json')); lm = O / 'lightmap.json'
s = dict(title='MOTTOM station', files=dict(map='station.glb', collision='station_collision.glb', **({'lightmap': 'lightmap.png'} if lm.exists() else {})), **s); s['lightmap_scale'] = json.load(open(lm))['scale'] if lm.exists() else 1; s['lamp'].update(half_length=.58, radiance=34, color=[.95, 1., .86]); s['spawn'] = [12.2, 0., -9.]; s['look'] = round(math.pi / 2, 4); s['exposure'] = 4.2; s['reference_light'] = .35; s['probe'] = [4.4, 1.6, -27.9]; s['probe_floor'] = -1.1; s['passage_lamp'] = [8.75, 2.26, -9., 34.]; s['fog'] = dict(color=[.0062, .0064, .0052], density=.012)
s['train'].update(cab='props/train_cab.glb', car='props/train_car.glb', speed=12.)
s['views'] = json.load(open('game/views.json')); json.dump(s, open(D / 'scene.json', 'w', newline='\n'), indent=1)
for f in ['station.glb', 'station_collision.glb', 'lightmap.png', 'lightmap.exr']:
    if (O / f).exists(): shutil.copy2(O / f, D / f)
for f in glob.glob('game/out/props/*.glb'): shutil.copy2(f, D / 'props')
for f in glob.glob('game/tex/*.jpg') + ['game/tex/floor_overlay_color.png']: shutil.copy2(f, D / 'textures')
(D / 'textures/pictures').mkdir(exist_ok=True); [shutil.copy2(f, D / 'textures/pictures') for f in glob.glob('game/pic/*.jpg')]
print(round(sum(f.stat().st_size for f in D.rglob('*') if f.is_file()) / 1e6, 1), 'MB', max((f.stat().st_size, f.name) for f in D.rglob('*') if f.is_file()))
