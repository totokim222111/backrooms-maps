"""python make.py <room>...    everything for one room of rooms.py: model, body to bump into, scene.json, a look at the files
python make.py connector         the throat"""
import subprocess, sys, time; from packs import *; from rooms import ROOMS
run = lambda f, *a: subprocess.run([sys.executable, str(TOOLS / f), *map(str, a)], check=True)
for n in sys.argv[1:]:
    t = time.time(); D = ROOMS.get(n); need = {MATERIALS['layers'][m['layer']] for m in json.load(open(pathlib.Path(D.get('src', SHOOT)) / 'web/pack' / D['piece'] / 'pack.json'))['mats']} if D else set(); miss = [k for k in need if not (MAP / f'textures/{k}_color.jpg').exists() and k not in ('maps2', 'marbled')]
    if miss: print('pictures that are not there yet:', miss, '-> python textures.py')
    run('export.py', n); run('collide.py', n); f = MAP / ('connector' if n == 'connector' else 'rooms/' + n); run('check.py', *f.glob('*.glb')); print(n, round(time.time() - t), 's')
run('scene.py')
